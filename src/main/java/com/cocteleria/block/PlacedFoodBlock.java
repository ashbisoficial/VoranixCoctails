package com.cocteleria.block;

import com.cocteleria.CocteleriaMod;
import com.cocteleria.registry.ModMenu;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.List;
import java.util.Set;

/** Comida del menu servida sobre una mesa: se ve en 3D, humea si esta caliente, se come con clic derecho. */
public class PlacedFoodBlock extends Block {
    public static final IntegerProperty ITEM = IntegerProperty.create("item", 0, Math.max(1, ModMenu.IDS.size() - 1));
    public static final IntegerProperty BITES = IntegerProperty.create("bites", 0, 4);
    public static final DirectionProperty FACING = DirectionProperty.create("facing", Direction.Plane.HORIZONTAL);
    private static final VoxelShape SHAPE = Block.box(3, 0, 3, 13, 9, 13);
    private static final Set<String> HOT = Set.of("cafe", "cafe_con_leche", "capuchino", "te", "chocolate_caliente", "cazuela", "porotos_granados",
            "lentejas", "sopa_de_pollo", "pastel_de_choclo", "lasana", "spaghetti", "arroz_con_pollo", "pizza", "pollo_frito", "nuggets",
            "humita", "churrasco_italiano", "hot_dog", "sandwich_barros_luco", "tacos", "panqueque_manjar");
    private static final List<String> LIST = List.copyOf(ModMenu.IDS);
    private static boolean plated(BlockState state) {
        return ModMenu.PLATE.contains(LIST.get(Math.min(LIST.size() - 1, state.getValue(ITEM))));
    }

    private static BlockState remains(BlockState state) {
        return plated(state) ? com.cocteleria.registry.ModFoods.PLATE.get().defaultBlockState() : Blocks.AIR.defaultBlockState();
    }

    public PlacedFoodBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(ITEM, 0).setValue(FACING, Direction.NORTH));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(ITEM, FACING, BITES);
    }

    public static int indexOf(Item item) {
        ResourceLocation key = ForgeRegistries.ITEMS.getKey(item);
        if (key == null || !key.getNamespace().equals(CocteleriaMod.MODID)) return -1;
        return LIST.indexOf(key.getPath());
    }

    private static Item itemOf(BlockState state) {
        return ForgeRegistries.ITEMS.getValue(new ResourceLocation(CocteleriaMod.MODID, LIST.get(Math.min(LIST.size() - 1, state.getValue(ITEM)))));
    }

    public static InteractionResult tryPlace(Level level, BlockPos clicked, Direction face, Player player, ItemStack stack, int idx) {
        if (idx < 0 || face != Direction.UP) return InteractionResult.PASS;
        BlockState at = level.getBlockState(clicked);
        BlockPos target = clicked.above();
        if (!level.getBlockState(target).canBeReplaced() || !at.isFaceSturdy(level, clicked, Direction.UP)) return InteractionResult.PASS;
        if (!level.isClientSide) {
            BlockState st = com.cocteleria.farm.ModFarm.PLACED_FOOD.get().defaultBlockState().setValue(ITEM, idx)
                    .setValue(FACING, player.getDirection().getOpposite());
            level.setBlock(target, st, 3);
            level.playSound(null, target, SoundEvents.WOOL_PLACE, SoundSource.BLOCKS, 0.8F, 1.2F);
            if (!player.getAbilities().instabuild) stack.shrink(1);
            player.displayClientMessage(Component.translatable("cocteleria.msg.food_placed"), true);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (hand != InteractionHand.MAIN_HAND) return InteractionResult.PASS;
        if (level.isClientSide) return InteractionResult.SUCCESS;
        Item item = itemOf(state);
        if (player.isShiftKeyDown() && player.getItemInHand(hand).isEmpty()) {
            ItemStack back = new ItemStack(item);
            if (!player.getInventory().add(back)) player.drop(back, false);
            level.setBlock(pos, remains(state), 3);
            level.playSound(null, pos, SoundEvents.WOOL_PLACE, SoundSource.BLOCKS, 0.6F, 1.0F);
            return InteractionResult.CONSUME;
        }
        FoodProperties fp = item.getFoodProperties(new ItemStack(item), player);
        if (fp != null && !player.canEat(fp.canAlwaysEat())) {
            player.displayClientMessage(Component.translatable("cocteleria.msg.not_hungry"), true);
            return InteractionResult.CONSUME;
        }
        int total = ModMenu.BITES.getOrDefault(LIST.get(Math.min(LIST.size() - 1, state.getValue(ITEM))), 0);
        if (total > 1) {
            int done = state.getValue(BITES) + 1;
            int nut = fp == null ? 0 : fp.getNutrition();
            float sat = fp == null ? 0F : fp.getSaturationModifier();
            player.getFoodData().eat(Math.max(1, Math.round(nut / (float) total)), sat);
            level.playSound(null, pos, SoundEvents.GENERIC_EAT, SoundSource.PLAYERS, 0.8F, 0.9F + level.random.nextFloat() * 0.2F);
            if (done < total) {
                level.setBlock(pos, state.setValue(BITES, done), 3);
                return InteractionResult.CONSUME;
            }
            level.setBlock(pos, remains(state), 3);
            return InteractionResult.CONSUME;
        }
        player.eat(level, new ItemStack(item));
        ItemStack cont = ModMenu.containerOf(item);
        if (!cont.isEmpty() && !player.getAbilities().instabuild && !player.getInventory().add(cont)) player.drop(cont, false);
        level.setBlock(pos, remains(state), 3);
        return InteractionResult.CONSUME;
    }

    @Override
    public void playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        if (!level.isClientSide && !player.getAbilities().instabuild) {
            popResource(level, pos, new ItemStack(itemOf(state)));
            if (plated(state)) popResource(level, pos, new ItemStack(com.cocteleria.registry.ModFoods.PLATE.get().asItem()));
        }
        super.playerWillDestroy(level, pos, state, player);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (HOT.contains(LIST.get(Math.min(LIST.size() - 1, state.getValue(ITEM)))) && random.nextInt(6) == 0) {
            level.addParticle(ParticleTypes.CAMPFIRE_COSY_SMOKE, pos.getX() + 0.5 + (random.nextDouble() - 0.5) * 0.2, pos.getY() + 0.5,
                    pos.getZ() + 0.5 + (random.nextDouble() - 0.5) * 0.2, 0.0, 0.015, 0.0);
        }
    }

    @Override
    public ItemStack getCloneItemStack(BlockGetter level, BlockPos pos, BlockState state) {
        return new ItemStack(itemOf(state));
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return SHAPE;
    }

    @Override
    public BlockState updateShape(BlockState state, Direction dir, BlockState neighbor, LevelAccessor level, BlockPos pos, BlockPos neighborPos) {
        return dir == Direction.DOWN && !canSurvive(state, level, pos) ? Blocks.AIR.defaultBlockState()
                : super.updateShape(state, dir, neighbor, level, pos, neighborPos);
    }

    @Override
    public boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        return !level.getBlockState(pos.below()).isAir();
    }
}
