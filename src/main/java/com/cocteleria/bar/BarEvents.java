package com.cocteleria.bar;

import com.cocteleria.CocteleriaMod;
import com.cocteleria.registry.ModBlocks;
import com.cocteleria.registry.ModItems;
import com.mojang.brigadier.arguments.StringArgumentType;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraftforge.event.AddReloadListenerEvent;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/** Coctelera funcional (se carga con ingredientes y se sirve en un vaso), recetas y comando /receta. */
@Mod.EventBusSubscriber(modid = CocteleriaMod.MODID)
public class BarEvents {
    public static final int MAX_INGREDIENTS = 6;

    @SubscribeEvent
    public static void onReload(AddReloadListenerEvent e) {
        e.addListener(CocktailRecipes.INSTANCE);
    }

    @SubscribeEvent
    public static void onCommands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("receta")
                .executes(ctx -> send(ctx.getSource(), null))
                .then(Commands.argument("nombre", StringArgumentType.word())
                        .executes(ctx -> send(ctx.getSource(), StringArgumentType.getString(ctx, "nombre")))));
    }

    private static int send(CommandSourceStack src, String filter) {
        for (Component c : recipeLines(filter)) {
            src.sendSuccess(() -> c, false);
        }
        return 1;
    }

    private static Component nameOf(ResourceLocation id) {
        Item item = ForgeRegistries.ITEMS.getValue(id);
        return item == null || item == Items.AIR ? Component.literal(id.getPath()) : item.getDescription();
    }

    /** Líneas del libro de recetas; con filtro, solo las recetas cuyo resultado contiene el texto. */
    public static List<Component> recipeLines(String filter) {
        List<Component> out = new ArrayList<>();
        out.add(Component.translatable("cocteleria.book.title"));
        boolean any = false;
        for (CocktailRecipes.Recipe r : CocktailRecipes.INSTANCE.all()) {
            if (filter != null && !r.result().getPath().contains(filter.toLowerCase())) continue;
            Component line = Component.empty().append(nameOf(r.result())).append(": ");
            for (int i = 0; i < r.ingredients().size(); i++) {
                if (i > 0) line = line.copy().append(", ");
                line = line.copy().append(nameOf(r.ingredients().get(i)));
            }
            out.add(line);
            any = true;
        }
        if (!any) out.add(Component.translatable("cocteleria.cmd.none"));
        return out;
    }

    @SubscribeEvent
    public static void onBreak(BlockEvent.BreakEvent e) {
        if (e.getLevel() instanceof ServerLevel sl && e.getState().is(ModBlocks.SHAKER.get())) {
            ShakerData.get(sl).clear(ShakerData.key(sl, e.getPos()));
        }
    }

    @SubscribeEvent
    public static void onUse(PlayerInteractEvent.RightClickBlock e) {
        if (e.getHand() != InteractionHand.MAIN_HAND) return;
        Level level = e.getLevel();
        if (!level.getBlockState(e.getPos()).is(ModBlocks.SHAKER.get())) return;
        e.setCanceled(true);
        e.setCancellationResult(InteractionResult.SUCCESS);
        if (level.isClientSide || !(level instanceof ServerLevel sl)) return;

        Player p = e.getEntity();
        ItemStack held = p.getItemInHand(InteractionHand.MAIN_HAND);
        ShakerData data = ShakerData.get(sl);
        String key = ShakerData.key(sl, e.getPos());
        List<String> contents = data.list(key);
        boolean creative = p.getAbilities().instabuild;

        if (held.isEmpty()) {
            if (p.isShiftKeyDown()) {
                data.clear(key);
                p.displayClientMessage(Component.translatable("cocteleria.msg.cleared"), true);
            } else if (contents.isEmpty()) {
                p.displayClientMessage(Component.translatable("cocteleria.msg.empty"), true);
            } else {
                p.displayClientMessage(Component.translatable("cocteleria.msg.contents", names(contents)), true);
            }
            return;
        }

        if (held.is(ModItems.EMPTY_GLASS.get())) {
            if (contents.isEmpty()) {
                p.displayClientMessage(Component.translatable("cocteleria.msg.empty"), true);
                return;
            }
            List<ResourceLocation> ids = new ArrayList<>();
            contents.forEach(s -> ids.add(new ResourceLocation(s)));
            Optional<CocktailRecipes.Recipe> r = CocktailRecipes.INSTANCE.find(ids);
            if (r.isEmpty()) {
                p.displayClientMessage(Component.translatable("cocteleria.msg.unknown"), true);
                return;
            }
            Item result = ForgeRegistries.ITEMS.getValue(r.get().result());
            if (result == null || result == Items.AIR) return;
            if (!creative) held.shrink(1);
            ItemStack out = new ItemStack(result);
            if (!p.getInventory().add(out)) p.drop(out, false);
            data.clear(key);
            level.playSound(null, e.getPos(), SoundEvents.BOTTLE_FILL, SoundSource.BLOCKS, 1.0F, 1.0F);
            p.displayClientMessage(Component.translatable("cocteleria.msg.made", result.getDescription()), true);
            return;
        }

        ResourceLocation hid = ForgeRegistries.ITEMS.getKey(held.getItem());
        if (!ModBar.isIngredient(hid)) {
            p.displayClientMessage(Component.translatable("cocteleria.msg.noingredient"), true);
            return;
        }
        if (contents.size() >= MAX_INGREDIENTS) {
            p.displayClientMessage(Component.translatable("cocteleria.msg.full", MAX_INGREDIENTS), true);
            return;
        }
        contents.add(hid.toString());
        data.changed();
        boolean bottle = held.getItem() instanceof IngredientItem ing && ing.isBottle();
        if (!creative) {
            if (bottle) {
                if (held.getDamageValue() + 1 >= held.getMaxDamage()) {
                    held.shrink(1);
                    ItemStack glass = new ItemStack(Items.GLASS_BOTTLE);
                    if (!p.getInventory().add(glass)) p.drop(glass, false);
                } else {
                    held.setDamageValue(held.getDamageValue() + 1);
                }
            } else {
                held.shrink(1);
            }
        }
        level.playSound(null, e.getPos(), bottle ? SoundEvents.BOTTLE_EMPTY : SoundEvents.ITEM_PICKUP, SoundSource.BLOCKS, 0.8F, 1.0F);
        p.displayClientMessage(Component.translatable("cocteleria.msg.added", held.isEmpty() ? nameOf(hid) : held.getHoverName(), contents.size(), MAX_INGREDIENTS), true);
    }

    private static Component names(List<String> contents) {
        Component out = Component.empty();
        for (int i = 0; i < contents.size(); i++) {
            if (i > 0) out = out.copy().append(", ");
            out = out.copy().append(nameOf(new ResourceLocation(contents.get(i))));
        }
        return out;
    }
}
