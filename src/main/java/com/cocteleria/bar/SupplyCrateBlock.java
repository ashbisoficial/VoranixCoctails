package com.cocteleria.bar;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import org.jetbrains.annotations.Nullable;

import java.util.List;
import java.util.function.Supplier;

/** Caja de ingredientes: clic derecho con la mano vacía entrega uno (suministro infinito, para bares y eventos). */
public class SupplyCrateBlock extends Block {
    private final Supplier<Item> item;

    public SupplyCrateBlock(Properties properties, Supplier<Item> item) {
        super(properties);
        this.item = item;
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (hand != InteractionHand.MAIN_HAND || !player.getItemInHand(hand).isEmpty()) {
            return InteractionResult.PASS;
        }
        Item it = item.get();
        if (player.getCooldowns().isOnCooldown(it)) {
            return InteractionResult.CONSUME;
        }
        if (!level.isClientSide) {
            ItemStack stack = new ItemStack(it);
            if (!player.getInventory().add(stack)) {
                player.drop(stack, false);
            }
            player.getCooldowns().addCooldown(it, 8);
            level.playSound(null, pos, SoundEvents.ITEM_PICKUP, SoundSource.BLOCKS, 0.5F, 1.0F);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable BlockGetter level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("cocteleria.tooltip.crate"));
    }
}
