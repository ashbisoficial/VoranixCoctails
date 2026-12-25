package com.cocteleria.farm;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** Cuchillo de cocina: en la mesa de crafteo no se consume, solo pierde un uso. */
public class KnifeItem extends Item {
    public KnifeItem(Properties properties) {
        super(properties);
    }

    @Override
    public boolean hasCraftingRemainingItem(ItemStack stack) {
        return true;
    }

    @Override
    public ItemStack getCraftingRemainingItem(ItemStack stack) {
        ItemStack copy = stack.copy();
        copy.setDamageValue(copy.getDamageValue() + 1);
        return copy.getDamageValue() >= copy.getMaxDamage() ? ItemStack.EMPTY : copy;
    }
}
