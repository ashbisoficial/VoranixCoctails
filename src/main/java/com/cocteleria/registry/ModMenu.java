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

    /** id -> mordiscos (comida de plato o tazon: se deja con clic derecho y se come a mordiscos). */
    public static final java.util.Map<String, Integer> BITES = new java.util.HashMap<>();
    public static final java.util.Set<String> PLATE = new java.util.HashSet<>();

    private static final java.util.Map<String, Item> CONTAINERS = new java.util.HashMap<>();

    public static void init() {
    }

    /** Envase que se devuelve al terminar (botella, tazon), o vacio. */
    public static ItemStack containerOf(Item item) {
        net.minecraft.resources.ResourceLocation k = net.minecraftforge.registries.ForgeRegistries.ITEMS.getKey(item);
        Item c = k == null ? null : CONTAINERS.get(k.getPath());
        return c == null ? ItemStack.EMPTY : new ItemStack(c);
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

        /** Agachado + clic en una mesa: lo deja servido en 3D. */
        @Override
        public net.minecraft.world.InteractionResult useOn(net.minecraft.world.item.context.UseOnContext ctx) {
            if (ctx.getPlayer() != null && ctx.getPlayer().isShiftKeyDown()) {
                return com.cocteleria.block.PlacedFoodBlock.tryPlace(ctx.getLevel(), ctx.getClickedPos(), ctx.getClickedFace(), ctx.getPlayer(),
                        ctx.getItemInHand(), com.cocteleria.block.PlacedFoodBlock.indexOf(this));
            }
            return net.minecraft.world.InteractionResult.PASS;
        }

        @Override
        public net.minecraft.sounds.SoundEvent getEatingSound() {
            return drink ? net.minecraft.sounds.SoundEvents.GENERIC_DRINK : net.minecraft.sounds.SoundEvents.GENERIC_EAT;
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

    /** Comida de plato: clic derecho en una superficie la deja servida; no se come en la mano. */
    private static class PlatedItem extends Item {
        PlatedItem(Properties p) {
            super(p);
        }

        @Override
        public net.minecraft.world.InteractionResult useOn(net.minecraft.world.item.context.UseOnContext ctx) {
            if (ctx.getPlayer() == null) return net.minecraft.world.InteractionResult.PASS;
            return com.cocteleria.block.PlacedFoodBlock.tryPlace(ctx.getLevel(), ctx.getClickedPos(), ctx.getClickedFace(), ctx.getPlayer(),
                    ctx.getItemInHand(), com.cocteleria.block.PlacedFoodBlock.indexOf(this));
        }

        @Override
        public net.minecraft.world.InteractionResultHolder<ItemStack> use(Level level, Player player, net.minecraft.world.InteractionHand hand) {
            return net.minecraft.world.InteractionResultHolder.pass(player.getItemInHand(hand));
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
        try (Reader r = new InputStreamReader(ModMenu.class.getResourceAsStream("/data/cocteleria/menu/modes.json"), StandardCharsets.UTF_8)) {
            JsonObject modes = new Gson().fromJson(r, JsonObject.class);
            for (String k : modes.keySet()) {
                BITES.put(k, modes.getAsJsonObject(k).get("bites").getAsInt());
                if (modes.getAsJsonObject(k).get("plate").getAsBoolean()) PLATE.add(k);
            }
        } catch (Exception e) {
            throw new IllegalStateException("No se pudo leer menu/modes.json", e);
        }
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
                if (cont != null) CONTAINERS.put(id, cont);
                int stack = o.get("stack").getAsInt();
                RegistryObject<Item> ro = BITES.containsKey(id)
                        ? ModItems.ITEMS.register(id, () -> new PlatedItem(new Item.Properties().stacksTo(16).food(fb.build())))
                        : ModItems.ITEMS.register(id, () -> new MenuItem(new Item.Properties().stacksTo(cont != null ? 16 : stack).food(fb.build()), drink, cont));
                IDS.add(id);
            }
        } catch (Exception e) {
            throw new IllegalStateException("No se pudo leer menu/items.json", e);
        }
    }
}
