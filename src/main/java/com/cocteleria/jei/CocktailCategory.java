package com.cocteleria.jei;

import com.cocteleria.bar.CocktailRecipe;
import com.cocteleria.registry.ModBlocks;
import mezz.jei.api.gui.builder.IRecipeLayoutBuilder;
import mezz.jei.api.gui.drawable.IDrawable;
import mezz.jei.api.gui.ingredient.IRecipeSlotsView;
import mezz.jei.api.helpers.IGuiHelper;
import mezz.jei.api.recipe.IFocusGroup;
import mezz.jei.api.recipe.RecipeIngredientRole;
import mezz.jei.api.recipe.RecipeType;
import mezz.jei.api.recipe.category.IRecipeCategory;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

import java.util.List;

public class CocktailCategory implements IRecipeCategory<CocktailRecipe> {
    private final IDrawable background;
    private final IDrawable icon;

    public CocktailCategory(IGuiHelper gui) {
        this.background = gui.createBlankDrawable(150, 26);
        this.icon = gui.createDrawableItemStack(new ItemStack(ModBlocks.SHAKER.get()));
    }

    @Override
    public RecipeType<CocktailRecipe> getRecipeType() {
        return CocteleriaJei.COCKTAIL;
    }

    @Override
    public Component getTitle() {
        return Component.translatable("cocteleria.jei.cocktail");
    }

    @Override
    public IDrawable getBackground() {
        return background;
    }

    @Override
    public IDrawable getIcon() {
        return icon;
    }

    @Override
    public void setRecipe(IRecipeLayoutBuilder builder, CocktailRecipe recipe, IFocusGroup focuses) {
        List<ItemStack> in = recipe.ingredientStacks();
        for (int i = 0; i < in.size(); i++) {
            builder.addSlot(RecipeIngredientRole.INPUT, 4 + i * 18, 4).addItemStack(in.get(i));
        }
        builder.addSlot(RecipeIngredientRole.OUTPUT, 130, 4).addItemStack(recipe.getResultItem(null));
    }

    @Override
    public void draw(CocktailRecipe recipe, IRecipeSlotsView slots, GuiGraphics g, double mouseX, double mouseY) {
        g.drawString(Minecraft.getInstance().font, "→", 114, 9, 0xFF808080, false);
    }
}
