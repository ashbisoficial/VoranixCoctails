package com.cocteleria.bar;

import com.google.gson.Gson;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimpleJsonResourceReloadListener;
import net.minecraft.util.profiling.ProfilerFiller;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** Recetas de cócteles cargadas desde data/&lt;namespace&gt;/cocktail_recipes/*.json (se pueden agregar con un datapack). */
public class CocktailRecipes extends SimpleJsonResourceReloadListener {
    public static final CocktailRecipes INSTANCE = new CocktailRecipes();

    public record Recipe(ResourceLocation id, List<ResourceLocation> ingredients, ResourceLocation result) {
    }

    private volatile List<Recipe> recipes = List.of();

    private CocktailRecipes() {
        super(new Gson(), "cocktail_recipes");
    }

    @Override
    protected void apply(Map<ResourceLocation, JsonElement> map, ResourceManager manager, ProfilerFiller profiler) {
        List<Recipe> out = new ArrayList<>();
        for (Map.Entry<ResourceLocation, JsonElement> e : map.entrySet()) {
            try {
                JsonObject o = e.getValue().getAsJsonObject();
                List<ResourceLocation> ings = new ArrayList<>();
                o.getAsJsonArray("ingredients").forEach(x -> ings.add(new ResourceLocation(x.getAsString())));
                out.add(new Recipe(e.getKey(), ings, new ResourceLocation(o.get("result").getAsString())));
            } catch (Exception ex) {
                System.err.println("[cocteleria] receta invalida " + e.getKey() + ": " + ex);
            }
        }
        out.sort(Comparator.comparing(r -> r.id().toString()));
        recipes = out;
    }

    public List<Recipe> all() {
        return recipes;
    }

    /** Busca una receta cuyos ingredientes coincidan exactamente (sin importar el orden). */
    public Optional<Recipe> find(List<ResourceLocation> contents) {
        List<ResourceLocation> a = new ArrayList<>(contents);
        Collections.sort(a);
        for (Recipe r : recipes) {
            List<ResourceLocation> b = new ArrayList<>(r.ingredients());
            Collections.sort(b);
            if (a.equals(b)) {
                return Optional.of(r);
            }
        }
        return Optional.empty();
    }
}
