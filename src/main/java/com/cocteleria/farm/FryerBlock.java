package com.cocteleria.farm;

import com.cocteleria.bar.ModBar;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Freidora: se llena con aceite (4 usos) y fríe papas cortadas en papas fritas. */
public class FryerBlock extends Block {
    public static final IntegerProperty OIL = IntegerProperty.create("oil", 0, 4);
    private static final VoxelShape SHAPE = Block.box(1, 0, 1, 15, 7, 15);

    public FryerBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(OIL, 0));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(OIL);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return SHAPE;
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (hand != InteractionHand.MAIN_HAND) return InteractionResult.PASS;
        ItemStack held = player.getItemInHand(hand);
        Item oil = ModBar.INGREDIENTS.get("aceite").get();
        boolean creative = player.getAbilities().instabuild;
        int level0 = state.getValue(OIL);

        if (held.is(oil)) {
            if (level0 >= 4) {
                if (!level.isClientSide) player.displayClientMessage(Component.translatable("cocteleria.msg.fryer_full"), true);
                return InteractionResult.sidedSuccess(level.isClientSide);
            }
            if (!level.isClientSide) {
                level.setBlock(pos, state.setValue(OIL, 4), 3);
                if (!creative) ModBar.useBottle(player, held);
                level.playSound(null, pos, SoundEvents.BOTTLE_EMPTY, SoundSource.BLOCKS, 1.0F, 1.0F);
                player.displayClientMessage(Component.translatable("cocteleria.msg.fryer_filled"), true);
            }
            return InteractionResult.sidedSuccess(level.isClientSide);
        }

        if (held.is(ModFarm.PAPAS_CORTADAS.get())) {
            if (!level.isClientSide) {
                if (level0 == 0) {
                    player.displayClientMessage(Component.translatable("cocteleria.msg.fryer_nooil"), true);
                } else {
                    if (!creative) held.shrink(1);
                    level.setBlock(pos, state.setValue(OIL, level0 - 1), 3);
                    ItemStack out = new ItemStack(ModFarm.PAPAS_FRITAS.get());
                    if (!player.getInventory().add(out)) player.drop(out, false);
                    level.playSound(null, pos, SoundEvents.LAVA_POP, SoundSource.BLOCKS, 0.8F, 1.0F);
                    level.playSound(null, pos, SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 0.4F, 1.4F);
                    player.displayClientMessage(Component.translatable("cocteleria.msg.fryer_done"), true);
                }
            }
            return InteractionResult.sidedSuccess(level.isClientSide);
        }

        if (!level.isClientSide) player.displayClientMessage(Component.translatable("cocteleria.msg.fryer_hint"), true);
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
