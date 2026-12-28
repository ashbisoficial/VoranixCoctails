package com.cocteleria.registry;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.level.Level;
import net.minecraftforge.registries.RegistryObject;

import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashSet;
import java.util.Set;

/** Menu de comida y bebida para cafeterias, restaurantes, supermercados y tiendas (lista en data/cocteleria/menu/items.json). */
public class ModMenu {
    public static final Set<String> IDS = new LinkedHashSet<>();

    public static void init() {
    }

    /** Bebida o plato: bebe/come, aplica efectos y devuelve el envase (botella, tazon). */
    private static class MenuItem extends Item {
        private final boolean drink;
        private final Item container;

        MenuItem(Properties p, boolean drink, Item container) {
            super(p);
            this.drink = drink;
            this.container = container;
        }

        @Override
        public UseAnim getUseAnimation(ItemStack stack) {
            return drink ? UseAnim.DRINK : UseAnim.EAT;
        }

        @Override
        public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity e) {
            ItemStack r = super.finishUsingItem(stack, level, e);
            if (container != null && e instanceof Player p && !p.getAbilities().instabuild) {
                ItemStack c = new ItemStack(container);
                if (r.isEmpty()) return c;
                if (!p.getInventory().add(c)) p.drop(c, false);
            }
            return r;
        }
    }

    private static MobEffect effect(String n) {
        return switch (n) {
            case "speed" -> MobEffects.MOVEMENT_SPEED;
            case "haste" -> MobEffects.DIG_SPEED;
            case "regeneration" -> MobEffects.REGENERATION;
            case "jump" -> MobEffects.JUMP;
            case "resistance" -> MobEffects.DAMAGE_RESISTANCE;
            case "absorption" -> MobEffects.ABSORPTION;
            default -> MobEffects.MOVEMENT_SPEED;
        };
    }

    static {
        try (Reader r = new InputStreamReader(ModMenu.class.getResourceAsStream("/data/cocteleria/menu/items.json"), StandardCharsets.UTF_8)) {
            JsonArray arr = new Gson().fromJson(r, JsonArray.class);
            for (JsonElement el : arr) {
                JsonObject o = el.getAsJsonObject();
                String id = o.get("id").getAsString();
                boolean drink = o.get("kind").getAsString().equals("drink");
                boolean snack = o.get("kind").getAsString().equals("snack");
                FoodProperties.Builder fb = new FoodProperties.Builder().nutrition(o.get("nutrition").getAsInt())
                        .saturationMod(o.get("sat").getAsFloat());
                if (snack || drink) fb.fast();
                if (o.has("always") && o.get("always").getAsBoolean()) fb.alwaysEat();
                if (o.has("fx")) {
                    for (JsonElement f : o.getAsJsonArray("fx")) {
                        JsonArray a = f.getAsJsonArray();
                        MobEffect me = effect(a.get(0).getAsString());
                        int dur = a.get(1).getAsInt(), amp = a.get(2).getAsInt();
                        fb.effect(() -> new MobEffectInstance(me, dur, amp), 1.0F);
                    }
                }
                Item container = null;
                if (o.has("container")) container = o.get("container").getAsString().equals("bowl") ? Items.BOWL : Items.GLASS_BOTTLE;
                final Item cont = container;
                int stack = o.get("stack").getAsInt();
                RegistryObject<Item> ro = ModItems.ITEMS.register(id, () -> new MenuItem(new Item.Properties().stacksTo(cont != null ? 16 : stack).food(fb.build()), drink, cont));
                IDS.add(id);
            }
        } catch (Exception e) {
            throw new IllegalStateException("No se pudo leer menu/items.json", e);
        }
    }
}
