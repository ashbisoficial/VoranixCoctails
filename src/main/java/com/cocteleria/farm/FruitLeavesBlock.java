package com.cocteleria.farm;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;

import java.util.function.Supplier;

/** Hojas de un árbol frutal: dan fruta cuando maduran (clic derecho) y sueltan brotes al romperse o caer. */
public class FruitLeavesBlock extends LeavesBlock {
    public static final IntegerProperty AGE = BlockStateProperties.AGE_2;
    private final Supplier<Item> fruit;

    private final boolean palm;

    public FruitLeavesBlock(Properties properties, Supplier<Item> fruit) {
        this(properties, fruit, false);
    }

    public FruitLeavesBlock(Properties properties, Supplier<Item> fruit, boolean palm) {
        super(properties);
        this.fruit = fruit;
        this.palm = palm;
        registerDefaultState(defaultBlockState().setValue(AGE, 0));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(AGE);
    }

    @Override
    public boolean isRandomlyTicking(BlockState state) {
        if (palm && !state.getValue(PERSISTENT)) return true;
        return super.isRandomlyTicking(state) || state.getValue(AGE) < 2;
    }

    @Override
    public void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (palm) {
            if (PalmFrondBlock.decay(state, level, pos)) return;
        } else {
            super.randomTick(state, level, pos, random);
        }
        BlockState now = level.getBlockState(pos);
        if (now.is(this) && now.getValue(AGE) < 2 && random.nextInt(12) == 0 && level.getRawBrightness(pos.above(), 0) >= 9) {
            level.setBlock(pos, now.setValue(AGE, now.getValue(AGE) + 1), 2);
        }
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (state.getValue(AGE) < 2 || hand != InteractionHand.MAIN_HAND) {
            return InteractionResult.PASS;
        }
        if (!level.isClientSide) {
            Block.popResource(level, pos, new ItemStack(fruit.get(), 1 + level.random.nextInt(2)));
            level.playSound(null, pos, SoundEvents.SWEET_BERRY_BUSH_PICK_BERRIES, SoundSource.BLOCKS, 1.0F, 0.9F + level.random.nextFloat() * 0.2F);
            level.setBlock(pos, state.setValue(AGE, 0), 2);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
