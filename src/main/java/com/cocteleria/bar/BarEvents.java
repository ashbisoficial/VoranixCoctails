package com.cocteleria.bar;

import com.cocteleria.CocteleriaMod;
import com.cocteleria.registry.ModBlocks;
import com.cocteleria.registry.ModItems;
import com.mojang.brigadier.arguments.StringArgumentType;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.event.TickEvent;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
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

    /** Al entrar, desbloquea todas las recetas de crafteo del mod (alcohol, cuchillo, freidora...) en el libro de recetas. */
    @SubscribeEvent
    public static void onLogin(net.minecraftforge.event.entity.player.PlayerEvent.PlayerLoggedInEvent e) {
        if (e.getEntity() instanceof ServerPlayer sp) {
            var list = sp.getServer().getRecipeManager().getRecipes().stream()
                    .filter(r -> r.getId().getNamespace().equals(CocteleriaMod.MODID) && r.getType() == net.minecraft.world.item.crafting.RecipeType.CRAFTING).toList();
            sp.awardRecipes(list);
        }
    }

    @SubscribeEvent
    public static void onCommands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("receta")
                .executes(ctx -> send(ctx.getSource(), null))
                .then(Commands.argument("nombre", StringArgumentType.word())
                        .executes(ctx -> send(ctx.getSource(), StringArgumentType.getString(ctx, "nombre")))));
    }

    private static int send(CommandSourceStack src, String filter) {
        for (Component c : recipeLines(src.getServer().getRecipeManager(), filter)) {
            src.sendSuccess(() -> c, false);
        }
        return 1;
    }

    private static Component nameOf(ResourceLocation id) {
        Item item = ForgeRegistries.ITEMS.getValue(id);
        return item == null || item == Items.AIR ? Component.literal(id.getPath()) : item.getDescription();
    }

    /** Líneas del libro de recetas; con filtro, solo las recetas cuyo resultado contiene el texto. */
    public static List<Component> recipeLines(net.minecraft.world.item.crafting.RecipeManager rm, String filter) {
        List<Component> out = new ArrayList<>();
        out.add(Component.translatable("cocteleria.book.title"));
        boolean any = false;
        for (CocktailRecipes.Recipe r : CocktailRecipes.all(rm)) {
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
    public static void onPlace(BlockEvent.EntityPlaceEvent e) {
        if (!(e.getLevel() instanceof ServerLevel sl) || !e.getPlacedBlock().is(ModBlocks.SHAKER.get())) return;
        if (!(e.getEntity() instanceof Player p)) return;
        ItemStack held = p.getMainHandItem().getItem() instanceof com.cocteleria.item.ShakerItem ? p.getMainHandItem() : p.getOffhandItem();
        List<String> mix = com.cocteleria.item.ShakerItem.mix(held);
        ShakerData data = ShakerData.get(sl);
        String key = ShakerData.key(sl, e.getPos());
        data.clear(key);
        data.list(key).addAll(mix);
        data.changed();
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
                ItemStack item = new ItemStack(ModBlocks.SHAKER.get().asItem());
                com.cocteleria.item.ShakerItem.setMix(item, new ArrayList<>(contents));
                data.clear(key);
                sl.removeBlock(e.getPos(), false);
                if (!p.getInventory().add(item)) p.drop(item, false);
                sl.playSound(null, e.getPos(), SoundEvents.ITEM_PICKUP, SoundSource.BLOCKS, 0.8F, 1.0F);
                p.displayClientMessage(Component.translatable("cocteleria.msg.pickup"), true);
            } else if (contents.isEmpty()) {
                p.displayClientMessage(Component.translatable("cocteleria.msg.empty"), true);
            } else {
                p.displayClientMessage(Component.translatable("cocteleria.msg.contents", names(contents)), true);
            }
            return;
        }

        if (held.is(ModItems.EMPTY_GLASS.get())) {
            p.displayClientMessage(Component.translatable("cocteleria.msg.shake_in_hand"), true);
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

    // ---------- batido animado: sonido, salpicaduras y el brazo del jugador moviéndose ----------
    public static final int SHAKE_TICKS = 60;
    private static final Map<String, Shake> SHAKES = new HashMap<>();

    private record Shake(ServerLevel level, BlockPos pos, UUID player, long end) {
    }

    @SubscribeEvent
    public static void onTick(TickEvent.LevelTickEvent e) {
        if (e.phase != TickEvent.Phase.END || !(e.level instanceof ServerLevel sl) || SHAKES.isEmpty()) return;
        var it = SHAKES.entrySet().iterator();
        while (it.hasNext()) {
            var en = it.next();
            Shake sh = en.getValue();
            if (sh.level() != sl) continue;
            ServerPlayer p = sl.getServer().getPlayerList().getPlayer(sh.player());
            ShakerData data = ShakerData.get(sl);
            List<ResourceLocation> ids = new ArrayList<>();
            data.list(en.getKey()).forEach(s -> ids.add(new ResourceLocation(s)));
            Optional<CocktailRecipes.Recipe> r = CocktailRecipes.find(sl.getRecipeManager(), ids);
            boolean ok = p != null && r.isPresent() && p.distanceToSqr(sh.pos().getX() + 0.5, sh.pos().getY(), sh.pos().getZ() + 0.5) < 36
                    && p.getMainHandItem().is(ModItems.EMPTY_GLASS.get()) && sl.getBlockState(sh.pos()).is(ModBlocks.SHAKER.get());
            if (!ok) {
                if (p != null) p.displayClientMessage(Component.translatable("cocteleria.msg.shake_cancel"), true);
                it.remove();
                continue;
            }
            long left = sh.end() - sl.getGameTime();
            double x = sh.pos().getX() + 0.5, y = sh.pos().getY() + 0.8, z = sh.pos().getZ() + 0.5;
            if (left > 0) {
                if (left % 2 == 0) sl.sendParticles(ParticleTypes.SPLASH, x, y, z, 4, 0.12, 0.1, 0.12, 0.05);
                if (left % 4 == 0) {
                    sl.playSound(null, sh.pos(), SoundEvents.AMETHYST_CLUSTER_HIT, SoundSource.BLOCKS, 0.8F, 1.6F + sl.random.nextFloat() * 0.4F);
                    sl.sendParticles(ParticleTypes.CRIT, x, y + 0.2, z, 2, 0.1, 0.1, 0.1, 0.02);
                }
                if (left % 6 == 0) p.swing(InteractionHand.MAIN_HAND, true);
                int done = (int) ((SHAKE_TICKS - left) * 10 / SHAKE_TICKS);
                p.displayClientMessage(Component.translatable("cocteleria.msg.shaking").append(" " + "█".repeat(done) + "░".repeat(10 - done)), true);
                continue;
            }
            Item result = ForgeRegistries.ITEMS.getValue(r.get().result());
            if (result != null && result != Items.AIR) {
                if (!p.getAbilities().instabuild) p.getMainHandItem().shrink(1);
                ItemStack out = new ItemStack(result);
                if (!p.getInventory().add(out)) p.drop(out, false);
                data.clear(en.getKey());
                sl.playSound(null, sh.pos(), SoundEvents.BOTTLE_FILL, SoundSource.BLOCKS, 1.0F, 1.0F);
                sl.sendParticles(ParticleTypes.HAPPY_VILLAGER, x, y + 0.3, z, 6, 0.2, 0.2, 0.2, 0.0);
                p.displayClientMessage(Component.translatable("cocteleria.msg.made", result.getDescription()), true);
            }
            it.remove();
        }
    }
}
