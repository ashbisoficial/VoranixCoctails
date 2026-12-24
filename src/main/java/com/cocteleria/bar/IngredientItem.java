package com.cocteleria.bar;

import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/** Ingrediente de cocteleria. Las botellas tienen usos (durabilidad); lo demás se consume de a uno. */
public class IngredientItem extends Item {
    private final boolean bottle;

    public IngredientItem(Properties properties, boolean bottle) {
        super(properties);
        this.bottle = bottle;
    }

    public boolean isBottle() {
        return bottle;
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        if (bottle) {
            tooltip.add(Component.translatable("cocteleria.tooltip.bottle"));
        }
    }
}
