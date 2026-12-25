package com.cocteleria.bar;

import com.cocteleria.CocteleriaMod;
import com.cocteleria.registry.ModBlocks;
import com.cocteleria.registry.ModItems;
import com.google.gson.Gson;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraftforge.registries.RegistryObject;

import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;

/** Ingredientes, cajas de suministro y libro de recetas. La lista sale de data/cocteleria/bar/ingredients.json. */
public class ModBar {
    public static final Map<String, RegistryObject<Item>> INGREDIENTS = new LinkedHashMap<>();
    public static final Map<String, Integer> USES = new LinkedHashMap<>();
    /** Ingredientes que entran en la coctelera (el aceite, por ejemplo, no). */
    public static final Set<String> COCKTAIL = new HashSet<>();

    public static final RegistryObject<Item> RECIPE_BOOK =
            ModItems.ITEMS.register("recipe_book", () -> new RecipeBookItem(new Item.Properties().stacksTo(1)));

    static {
        try (Reader r = new InputStreamReader(ModBar.class.getResourceAsStream("/data/cocteleria/bar/ingredients.json"), StandardCharsets.UTF_8)) {
            JsonObject root = new Gson().fromJson(r, JsonObject.class);
            for (JsonElement el : root.getAsJsonArray("ingredients")) {
                JsonObject o = el.getAsJsonObject();
                String id = o.get("id").getAsString();
                int uses = o.get("uses").getAsInt();
                register(id, uses);
                if (!o.has("cocktail") || o.get("cocktail").getAsBoolean()) COCKTAIL.add(id);
            }
        } catch (Exception e) {
            throw new IllegalStateException("No se pudo leer ingredients.json", e);
        }
    }

    /** Llamar desde el constructor del mod para que los registros existan antes del evento de registro. */
    public static void init() {
    }

    private static void register(String id, int uses) {
        RegistryObject<Item> item = ModItems.ITEMS.register(id, () -> {
            Item.Properties p = new Item.Properties();
            if (uses > 0) p.durability(uses); else p.stacksTo(64);
            return new IngredientItem(p, uses > 0);
        });
        INGREDIENTS.put(id, item);
        USES.put(id, uses);
        RegistryObject<Block> crate = ModBlocks.BLOCKS.register("crate_" + id, () -> new SupplyCrateBlock(
                BlockBehaviour.Properties.of().strength(1.0F).sound(SoundType.WOOD), item));
        ModItems.ITEMS.register("crate_" + id, () -> new BlockItem(crate.get(), new Item.Properties()));
    }

    public static boolean isIngredient(ResourceLocation id) {
        return id != null && id.getNamespace().equals(CocteleriaMod.MODID) && COCKTAIL.contains(id.getPath());
    }

    /** Gasta un uso de una botella; al terminarse devuelve una botella de vidrio vacía. */
    public static void useBottle(net.minecraft.world.entity.player.Player p, net.minecraft.world.item.ItemStack held) {
        if (held.getDamageValue() + 1 >= held.getMaxDamage()) {
            held.shrink(1);
            net.minecraft.world.item.ItemStack glass = new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.GLASS_BOTTLE);
            if (!p.getInventory().add(glass)) p.drop(glass, false);
        } else {
            held.setDamageValue(held.getDamageValue() + 1);
        }
    }
}
