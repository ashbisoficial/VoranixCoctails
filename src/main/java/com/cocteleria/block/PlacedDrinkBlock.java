package com.cocteleria.block;

import com.cocteleria.CocteleriaMod;
import com.cocteleria.item.CocktailItem;
import com.cocteleria.registry.ModBlocks;
import com.cocteleria.registry.ModItems;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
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
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * Trago servido sobre una mesa o un posavasos. Se toma con bombilla (clic derecho, 3 sorbos y baja el nivel).
 * Si se deja sobre un posavasos, ocupa su mismo bloque y lo dibuja debajo, asi el vaso queda apoyado.
 */
public class PlacedDrinkBlock extends Block {
    /** Mismo orden que tools/gen_drinks.py */
    public static final String[] IDS = {"mojito", "margarita", "pina_colada", "blue_lagoon", "tequila_sunrise", "cosmopolitan",
            "whisky_sour", "black_russian", "green_fairy", "mai_tai", "sangria", "long_island",
            "jugo_naranja", "limonada", "jugo_frambuesa", "jugo_melon", "jugo_pina", "jugo_arandano", "agua_coco"};
    public static final IntegerProperty DRINK = IntegerProperty.create("drink", 0, IDS.length - 1);
    public static final IntegerProperty SIPS = IntegerProperty.create("sips", 0, CocktailItem.MAX_SIPS - 1);
    public static final BooleanProperty COASTER = BooleanProperty.create("coaster");
    private static final VoxelShape SHAPE = Block.box(2, 0, 2, 14, 15, 14);

    public PlacedDrinkBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(DRINK, 0).setValue(SIPS, 0).setValue(COASTER, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(DRINK, SIPS, COASTER);
    }

    public static int indexOf(Item item) {
        ResourceLocation key = ForgeRegistries.ITEMS.getKey(item);
        if (key == null || !key.getNamespace().equals(CocteleriaMod.MODID)) return -1;
        for (int i = 0; i < IDS.length; i++) if (IDS[i].equals(key.getPath())) return i;
        return -1;
    }

    private static Item itemOf(BlockState state) {
        return ForgeRegistries.ITEMS.getValue(new ResourceLocation(CocteleriaMod.MODID, IDS[state.getValue(DRINK)]));
    }

    private static ItemStack stackOf(BlockState state) {
        ItemStack st = new ItemStack(itemOf(state));
        CocktailItem.setSips(st, state.getValue(SIPS));
        return st;
    }

    private static BlockState remains(BlockState state) {
        return state.getValue(COASTER) ? ModBlocks.COASTER.get().defaultBlockState() : Blocks.AIR.defaultBlockState();
    }

    /** Intenta dejar el trago en el bloque clicado (tope). */
    public static InteractionResult tryPlace(Level level, BlockPos clicked, Direction face, Player player, ItemStack stack, int idx) {
        if (idx < 0 || face != Direction.UP) return InteractionResult.PASS;
        BlockState at = level.getBlockState(clicked);
        BlockPos target;
        boolean coaster;
        if (at.is(ModBlocks.COASTER.get())) {
            target = clicked;
            coaster = true;
        } else {
            target = clicked.above();
            coaster = false;
            if (!level.getBlockState(target).canBeReplaced() || !at.isFaceSturdy(level, clicked, Direction.UP)) return InteractionResult.PASS;
        }
        if (!level.isClientSide) {
            BlockState st = com.cocteleria.farm.ModFarm.PLACED_DRINK.get().defaultBlockState()
                    .setValue(DRINK, idx).setValue(SIPS, Math.min(CocktailItem.MAX_SIPS - 1, CocktailItem.sips(stack))).setValue(COASTER, coaster);
            level.setBlock(target, st, 3);
            level.playSound(null, target, SoundEvents.GLASS_PLACE, SoundSource.BLOCKS, 0.8F, 1.1F);
            if (!player.getAbilities().instabuild) stack.shrink(1);
            player.displayClientMessage(Component.translatable("cocteleria.msg.drink_placed"), true);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (hand != InteractionHand.MAIN_HAND) return InteractionResult.PASS;
        if (level.isClientSide) return InteractionResult.SUCCESS;
        // agachado y con la mano vacia: recoger el trago
        if (player.isShiftKeyDown() && player.getItemInHand(hand).isEmpty()) {
            ItemStack back = stackOf(state);
            if (!player.getInventory().add(back)) player.drop(back, false);
            level.setBlock(pos, remains(state), 3);
            level.playSound(null, pos, SoundEvents.GLASS_PLACE, SoundSource.BLOCKS, 0.6F, 1.0F);
            return InteractionResult.CONSUME;
        }
        // un sorbo con bombilla
        int sip = state.getValue(SIPS) + 1;
        level.playSound(null, pos, SoundEvents.GENERIC_DRINK, SoundSource.PLAYERS, 0.6F, 0.8F + level.random.nextFloat() * 0.3F);
        level.playSound(null, pos, SoundEvents.BUBBLE_COLUMN_UPWARDS_AMBIENT, SoundSource.PLAYERS, 0.5F, 1.4F);
        if (level.isClientSide == false && level instanceof ServerLevel sl) {
            for (int i = 0; i < 6; i++) {
                sl.sendParticles(ParticleTypes.BUBBLE_POP, pos.getX() + 0.72, pos.getY() + 0.3 + i * 0.12, pos.getZ() + 0.44, 1, 0.02, 0.02, 0.02, 0.0);
            }
            sl.sendParticles(ParticleTypes.SPLASH, pos.getX() + 0.5, pos.getY() + 0.55, pos.getZ() + 0.5, 4, 0.1, 0.05, 0.1, 0.0);
        }
        if (sip >= CocktailItem.MAX_SIPS) {
            if (itemOf(state) instanceof CocktailItem ck) ck.applyEffects(player);
            ItemStack glass = new ItemStack(com.cocteleria.item.Glasses.forCocktail(itemOf(state)));
            if (!player.getInventory().add(glass)) player.drop(glass, false);
            level.setBlock(pos, remains(state), 3);
        } else {
            level.setBlock(pos, state.setValue(SIPS, sip), 3);
            player.displayClientMessage(Component.translatable("cocteleria.msg.sip", sip, CocktailItem.MAX_SIPS), true);
        }
        return InteractionResult.CONSUME;
    }

    @Override
    public void playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        if (!level.isClientSide && !player.getAbilities().instabuild) {
            popResource(level, pos, stackOf(state));
            if (state.getValue(COASTER)) popResource(level, pos, new ItemStack(ModBlocks.COASTER.get()));
        }
        super.playerWillDestroy(level, pos, state, player);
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
