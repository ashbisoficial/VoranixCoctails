package com.cocteleria.farm;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.BonemealableBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jetbrains.annotations.Nullable;

import java.util.List;
import java.util.function.Supplier;

/** Arbolito frutal (limonero, limero, naranjo, arbusto de arándanos): crece solo y se cosecha con clic derecho. */
public class FruitTreeBlock extends Block implements BonemealableBlock {
    public static final IntegerProperty AGE = BlockStateProperties.AGE_2;
    private static final VoxelShape SHAPE = Block.box(1, 0, 1, 15, 15, 15);

    private final Supplier<Item> fruit;
    private final int min;
    private final int max;
    private final Supplier<Item> seed;
    private final boolean needsSupport;
    private Supplier<Block> extra;
    private int extraCount;

    public FruitTreeBlock(Properties properties, Supplier<Item> fruit, int min, int max) {
        this(properties, fruit, min, max, null, false);
    }

    public FruitTreeBlock(Properties properties, Supplier<Item> fruit, int min, int max, Supplier<Item> seed, boolean needsSupport) {
        super(properties);
        this.fruit = fruit;
        this.min = min;
        this.max = max;
        this.seed = seed;
        this.needsSupport = needsSupport;
        registerDefaultState(stateDefinition.any().setValue(AGE, 0));
    }

    /** Planta alta: sobre la base crecen `count` bloques extra (frambueso). */
    public FruitTreeBlock tall(Supplier<Block> extra, int count) {
        this.extra = extra;
        this.extraCount = count;
        return this;
    }

    @Override
    public void onPlace(BlockState state, Level level, BlockPos pos, BlockState old, boolean moving) {
        super.onPlace(state, level, pos, old, moving);
        if (extra == null || level.isClientSide) return;
        int age = state.getValue(AGE);
        for (int i = 1; i <= extraCount; i++) {
            BlockPos p = pos.above(i);
            BlockState cur = level.getBlockState(p);
            if (age >= 1) {
                if (cur.is(extra.get())) {
                    if (cur.getValue(AGE) != age) level.setBlock(p, cur.setValue(AGE, age), 2);
                } else if (cur.canBeReplaced()) {
                    level.setBlock(p, extra.get().defaultBlockState().setValue(AGE, age), 2);
                } else {
                    break;
                }
            } else if (cur.is(extra.get())) {
                level.setBlock(p, Blocks.AIR.defaultBlockState(), 2);
            }
        }
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(AGE);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return SHAPE;
    }

    @Override
    public boolean isRandomlyTicking(BlockState state) {
        return state.getValue(AGE) < 2;
    }

    @Override
    public void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (state.getValue(AGE) < 2 && level.getRawBrightness(pos.above(), 0) >= 9 && random.nextInt(6) == 0) {
            level.setBlock(pos, state.setValue(AGE, state.getValue(AGE) + 1), 3);
        }
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (state.getValue(AGE) < 2 || hand != InteractionHand.MAIN_HAND) {
            return InteractionResult.PASS;
        }
        if (!level.isClientSide) {
            int n = min + level.random.nextInt(max - min + 1);
            Block.popResource(level, pos, new ItemStack(fruit.get(), n));
            if (seed != null && level.random.nextInt(3) != 0) Block.popResource(level, pos, new ItemStack(seed.get(), 1 + level.random.nextInt(2)));
            level.playSound(null, pos, SoundEvents.SWEET_BERRY_BUSH_PICK_BERRIES, SoundSource.BLOCKS, 1.0F, 0.9F + level.random.nextFloat() * 0.2F);
            level.setBlock(pos, state.setValue(AGE, extra != null ? 1 : 0), 3);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    public boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        BlockState below = level.getBlockState(pos.below());
        return below.is(BlockTags.DIRT) || below.is(Blocks.FARMLAND);
    }

    @Override
    public BlockState updateShape(BlockState state, Direction dir, BlockState neighbor, LevelAccessor level, BlockPos pos, BlockPos neighborPos) {
        return dir == Direction.DOWN && !canSurvive(state, level, pos) ? Blocks.AIR.defaultBlockState()
                : super.updateShape(state, dir, neighbor, level, pos, neighborPos);
    }

    @Override
    public boolean isValidBonemealTarget(LevelReader level, BlockPos pos, BlockState state, boolean client) {
        return state.getValue(AGE) < 2;
    }

    @Override
    public boolean isBonemealSuccess(Level level, RandomSource random, BlockPos pos, BlockState state) {
        return true;
    }

    @Override
    public void performBonemeal(ServerLevel level, RandomSource random, BlockPos pos, BlockState state) {
        level.setBlock(pos, state.setValue(AGE, Math.min(2, state.getValue(AGE) + 1)), 3);
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable BlockGetter level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("cocteleria.tooltip.fruit"));
    }
}
