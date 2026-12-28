package com.cocteleria.farm;

import com.cocteleria.bar.ModBar;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Freidora: se llena con aceite (4 cargas); las papas cortadas van al canasto (hasta 4), se bajan al aceite con la mano
 * vacia, burbujean unos segundos y se sacan doradas. Cada tanda gasta una carga de aceite.
 */
public class FryerBlock extends Block {
    public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;
    public static final IntegerProperty OIL = IntegerProperty.create("oil", 0, 4);
    /** 0 = canasto arriba, 1 = friendo, 2 = lista. */
    public static final IntegerProperty FRY = IntegerProperty.create("fry", 0, 2);
    public static final IntegerProperty COUNT = IntegerProperty.create("count", 0, 4);
    private static final VoxelShape SHAPE = Block.box(0, 0, 0, 16, 10, 16);
    private static final int FRY_TICKS = 100;

    public FryerBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(OIL, 0).setValue(FRY, 0).setValue(COUNT, 0));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, OIL, FRY, COUNT);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        return defaultBlockState().setValue(FACING, ctx.getHorizontalDirection().getOpposite());
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return SHAPE;
    }

    private static void msg(Level level, Player p, String key, Object... args) {
        if (!level.isClientSide) p.displayClientMessage(Component.translatable(key, args), true);
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (hand != InteractionHand.MAIN_HAND) return InteractionResult.PASS;
        ItemStack held = player.getItemInHand(hand);
        Item oil = ModBar.INGREDIENTS.get("aceite").get();
        boolean creative = player.getAbilities().instabuild;
        int oilLvl = state.getValue(OIL), fry = state.getValue(FRY), count = state.getValue(COUNT);

        if (held.is(oil)) {
            if (oilLvl >= 4) { msg(level, player, "cocteleria.msg.fryer_full"); return InteractionResult.sidedSuccess(level.isClientSide); }
            if (!level.isClientSide) {
                level.setBlock(pos, state.setValue(OIL, 4), 3);
                if (!creative) ModBar.useBottle(player, held);
                level.playSound(null, pos, SoundEvents.BOTTLE_EMPTY, SoundSource.BLOCKS, 1.0F, 1.0F);
                msg(level, player, "cocteleria.msg.fryer_filled");
            }
            return InteractionResult.sidedSuccess(level.isClientSide);
        }

        if (held.is(ModFarm.PAPAS_CORTADAS.get())) {
            if (level.isClientSide) return InteractionResult.SUCCESS;
            if (oilLvl == 0) msg(level, player, "cocteleria.msg.fryer_nooil");
            else if (fry != 0) msg(level, player, "cocteleria.msg.fryer_wait");
            else if (count >= 4) msg(level, player, "cocteleria.msg.fryer_full_basket");
            else {
                if (!creative) held.shrink(1);
                level.setBlock(pos, state.setValue(COUNT, count + 1), 3);
                level.playSound(null, pos, SoundEvents.SAND_PLACE, SoundSource.BLOCKS, 0.8F, 1.4F);
                msg(level, player, "cocteleria.msg.fryer_added", count + 1);
            }
            return InteractionResult.CONSUME;
        }

        if (held.isEmpty()) {
            if (level.isClientSide) return InteractionResult.SUCCESS;
            if (fry == 0) {
                if (count == 0) { msg(level, player, "cocteleria.msg.fryer_empty"); return InteractionResult.CONSUME; }
                if (oilLvl == 0) { msg(level, player, "cocteleria.msg.fryer_nooil"); return InteractionResult.CONSUME; }
                level.setBlock(pos, state.setValue(FRY, 1), 3);
                level.scheduleTick(pos, this, FRY_TICKS);
                level.playSound(null, pos, SoundEvents.LAVA_POP, SoundSource.BLOCKS, 1.0F, 0.8F);
                level.playSound(null, pos, SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 0.8F, 1.6F);
                msg(level, player, "cocteleria.msg.fryer_start");
            } else if (fry == 1) {
                msg(level, player, "cocteleria.msg.fryer_wait");
            } else {
                ItemStack out = new ItemStack(net.minecraftforge.registries.ForgeRegistries.ITEMS.getValue(new net.minecraft.resources.ResourceLocation("cocteleria", "french_fries")), count);
                if (!player.getInventory().add(out)) player.drop(out, false);
                level.setBlock(pos, state.setValue(FRY, 0).setValue(COUNT, 0).setValue(OIL, Math.max(0, oilLvl - 1)), 3);
                level.playSound(null, pos, SoundEvents.ITEM_PICKUP, SoundSource.BLOCKS, 0.8F, 1.2F);
                msg(level, player, "cocteleria.msg.fryer_collect");
            }
            return InteractionResult.CONSUME;
        }

        msg(level, player, "cocteleria.msg.fryer_hint");
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    public void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (state.getValue(FRY) != 1) return;
        level.setBlock(pos, state.setValue(FRY, 2), 3);
        level.playSound(null, pos, SoundEvents.NOTE_BLOCK_BELL.get(), SoundSource.BLOCKS, 1.0F, 1.6F);
        level.sendParticles(ParticleTypes.HAPPY_VILLAGER, pos.getX() + 0.5, pos.getY() + 1.1, pos.getZ() + 0.5, 5, 0.25, 0.1, 0.25, 0.0);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource r) {
        int fry = state.getValue(FRY);
        if (fry == 1) {
            for (int i = 0; i < 2; i++) {
                level.addParticle(ParticleTypes.BUBBLE_POP, pos.getX() + 0.2 + r.nextDouble() * 0.6, pos.getY() + 0.62, pos.getZ() + 0.2 + r.nextDouble() * 0.6, 0, 0.02, 0);
            }
            if (r.nextInt(2) == 0) level.addParticle(ParticleTypes.SMOKE, pos.getX() + 0.3 + r.nextDouble() * 0.4, pos.getY() + 0.85, pos.getZ() + 0.3 + r.nextDouble() * 0.4, 0, 0.04, 0);
            if (r.nextInt(5) == 0) level.playLocalSound(pos.getX() + 0.5, pos.getY() + 0.7, pos.getZ() + 0.5, SoundEvents.LAVA_POP, SoundSource.BLOCKS, 0.5F, 1.2F + r.nextFloat() * 0.4F, false);
            if (r.nextInt(6) == 0) level.playLocalSound(pos.getX() + 0.5, pos.getY() + 0.7, pos.getZ() + 0.5, SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 0.3F, 1.8F, false);
        } else if (fry == 2 && r.nextInt(6) == 0) {
            level.addParticle(ParticleTypes.SMOKE, pos.getX() + 0.5, pos.getY() + 0.9, pos.getZ() + 0.5, 0, 0.03, 0);
        }
    }
}
