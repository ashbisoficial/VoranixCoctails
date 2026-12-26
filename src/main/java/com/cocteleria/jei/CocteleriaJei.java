package com.cocteleria.jei;

import com.cocteleria.CocteleriaMod;
import com.cocteleria.bar.CocktailRecipe;
import com.cocteleria.registry.ModBlocks;
import com.cocteleria.registry.ModRecipes;
import mezz.jei.api.IModPlugin;
import mezz.jei.api.JeiPlugin;
import mezz.jei.api.recipe.RecipeType;
import mezz.jei.api.registration.IRecipeCatalystRegistration;
import mezz.jei.api.registration.IRecipeCategoryRegistration;
import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;

/** Muestra las recetas de cócteles en JEI (categoría "Cóctel", con la coctelera como catalizador). */
@JeiPlugin
public class CocteleriaJei implements IModPlugin {
    public static final RecipeType<CocktailRecipe> COCKTAIL = RecipeType.create(CocteleriaMod.MODID, "cocktail", CocktailRecipe.class);

    @Override
    public ResourceLocation getPluginUid() {
        return new ResourceLocation(CocteleriaMod.MODID, "jei");
    }

    @Override
    public void registerCategories(IRecipeCategoryRegistration registration) {
        registration.addRecipeCategories(new CocktailCategory(registration.getJeiHelpers().getGuiHelper()));
    }

    @Override
    public void registerRecipes(IRecipeRegistration registration) {
        var level = Minecraft.getInstance().level;
        if (level != null) {
            registration.addRecipes(COCKTAIL, level.getRecipeManager().getAllRecipesFor(ModRecipes.COCKTAIL_TYPE.get()));
        }
    }

    @Override
    public void registerRecipeCatalysts(IRecipeCatalystRegistration registration) {
        registration.addRecipeCatalyst(new ItemStack(ModBlocks.SHAKER.get()), COCKTAIL);
    }
}
