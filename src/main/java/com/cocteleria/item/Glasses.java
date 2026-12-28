package com.cocteleria.item;

import com.cocteleria.CocteleriaMod;
import com.cocteleria.registry.ModItems;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

import static java.util.Map.entry;

/** Cada coctel se sirve en su propio vaso o copa. */
public final class Glasses {
    private Glasses() {
    }

    private static Map<String, Supplier<Item>> map() {
        return Map.ofEntries(
            entry("mojito", ModItems.EMPTY_GLASS::get),
            entry("margarita", ModItems.COPA_COCTEL::get),
            entry("pina_colada", ModItems.COPA_HURACAN::get),
            entry("blue_lagoon", ModItems.COPA_HURACAN::get),
            entry("tequila_sunrise", ModItems.EMPTY_GLASS::get),
            entry("cosmopolitan", ModItems.COPA_COCTEL::get),
            entry("whisky_sour", ModItems.VASO_CORTO::get),
            entry("black_russian", ModItems.VASO_CORTO::get),
            entry("green_fairy", ModItems.COPA_COCTEL::get),
            entry("mai_tai", ModItems.VASO_TIKI::get),
            entry("sangria", ModItems.COPA_VINO::get),
            entry("long_island", ModItems.EMPTY_GLASS::get),
            entry("jugo_naranja", ModItems.EMPTY_GLASS::get),
            entry("limonada", ModItems.EMPTY_GLASS::get),
            entry("jugo_frambuesa", ModItems.EMPTY_GLASS::get),
            entry("jugo_melon", ModItems.COPA_HURACAN::get),
            entry("jugo_pina", ModItems.COPA_HURACAN::get),
            entry("jugo_arandano", ModItems.COPA_VINO::get),
            entry("agua_coco", ModItems.COPA_HURACAN::get));
    }

    private static final class Holder {
        static final Map<String, Supplier<Item>> MAP = map();
    }

    /** Todos los tipos de vaso y copa. */
    public static List<RegistryObject<Item>> all() {
        return List.of(ModItems.EMPTY_GLASS, ModItems.VASO_CORTO, ModItems.COPA_COCTEL, ModItems.COPA_HURACAN, ModItems.COPA_VINO, ModItems.VASO_TIKI);
    }

    public static boolean isGlass(Item item) {
        for (RegistryObject<Item> g : all()) if (g.get() == item) return true;
        return false;
    }

    /** Vaso que corresponde a un coctel (por el id de su item). */
    public static Item forCocktail(ResourceLocation id) {
        if (id != null && id.getNamespace().equals(CocteleriaMod.MODID)) {
            Supplier<Item> s = Holder.MAP.get(id.getPath());
            if (s != null) return s.get();
        }
        return ModItems.EMPTY_GLASS.get();
    }

    public static Item forCocktail(Item cocktail) {
        return forCocktail(ForgeRegistries.ITEMS.getKey(cocktail));
    }
}
