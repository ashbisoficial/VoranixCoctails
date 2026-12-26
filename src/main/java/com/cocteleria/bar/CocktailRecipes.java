package com.cocteleria.bar;

import com.cocteleria.registry.ModRecipes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.crafting.RecipeManager;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;

/** Consulta las recetas de cóctel del RecipeManager (se pueden agregar o cambiar con un datapack). */
public class CocktailRecipes {
    public record Recipe(ResourceLocation id, List<ResourceLocation> ingredients, ResourceLocation result) {
    }

    private static Recipe view(CocktailRecipe r) {
        return new Recipe(r.getId(), r.ingredientIds(), r.resultId());
    }

    public static List<Recipe> all(RecipeManager rm) {
        List<Recipe> out = new ArrayList<>();
        for (CocktailRecipe r : rm.getAllRecipesFor(ModRecipes.COCKTAIL_TYPE.get())) out.add(view(r));
        out.sort(Comparator.comparing(r -> r.id().toString()));
        return out;
    }

    /** Busca una receta cuyos ingredientes coincidan exactamente (sin importar el orden). */
    public static Optional<Recipe> find(RecipeManager rm, List<ResourceLocation> contents) {
        List<ResourceLocation> a = new ArrayList<>(contents);
        Collections.sort(a);
        for (Recipe r : all(rm)) {
            List<ResourceLocation> b = new ArrayList<>(r.ingredients());
            Collections.sort(b);
            if (a.equals(b)) return Optional.of(r);
        }
        return Optional.empty();
    }
}
