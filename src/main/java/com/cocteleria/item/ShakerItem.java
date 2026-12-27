package com.cocteleria.item;

import com.cocteleria.bar.CocktailRecipes;
import com.cocteleria.registry.ModItems;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;
import net.minecraftforge.registries.ForgeRegistries;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.function.Consumer;

/**
 * La coctelera como objeto de mano: se llena sobre la mesa, se recoge agachado con la mano vacia
 * y se bate en la mano manteniendo el clic derecho. Al terminar sirve el trago en un vaso vacio del inventario.
 */
public class ShakerItem extends BlockItem {
    public static final String MIX = "Mix";
    public static final int SHAKE_TICKS = 60;

    public ShakerItem(Block block, Properties props) {
        super(block, props.stacksTo(1));
    }

    public static List<String> mix(ItemStack s) {
        List<String> out = new ArrayList<>();
        if (s.hasTag()) s.getTag().getList(MIX, Tag.TAG_STRING).forEach(t -> out.add(t.getAsString()));
        return out;
    }

    public static void setMix(ItemStack s, List<String> mix) {
        if (mix.isEmpty()) {
            if (s.hasTag()) { s.getTag().remove(MIX); if (s.getTag().isEmpty()) s.setTag(null); }
            return;
        }
        ListTag l = new ListTag();
        mix.forEach(x -> l.add(StringTag.valueOf(x)));
        s.getOrCreateTag().put(MIX, l);
    }

    private static Optional<CocktailRecipes.Recipe> recipe(Level level, List<String> mix) {
        List<ResourceLocation> ids = new ArrayList<>();
        mix.forEach(x -> ids.add(new ResourceLocation(x)));
        return CocktailRecipes.find(level.getRecipeManager(), ids);
    }

    private static int glassSlot(Player p) {
        for (int i = 0; i < p.getInventory().items.size(); i++) {
            if (p.getInventory().items.get(i).is(ModItems.EMPTY_GLASS.get())) return i;
        }
        return -1;
    }

    /** Agachado + clic en un bloque: la deja en el suelo. Sin agacharse no se coloca, para poder batirla. */
    @Override
    public InteractionResult useOn(UseOnContext ctx) {
        if (ctx.getPlayer() != null && ctx.getPlayer().isShiftKeyDown()) return super.useOn(ctx);
        return InteractionResult.PASS;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player p, InteractionHand hand) {
        ItemStack st = p.getItemInHand(hand);
        List<String> mix = mix(st);
        if (p.isShiftKeyDown()) {
            if (!level.isClientSide && !mix.isEmpty()) {
                setMix(st, new ArrayList<>());
                p.displayClientMessage(Component.translatable("cocteleria.msg.cleared"), true);
            }
            return InteractionResultHolder.sidedSuccess(st, level.isClientSide);
        }
        if (mix.isEmpty()) {
            if (!level.isClientSide) p.displayClientMessage(Component.translatable("cocteleria.msg.shaker_empty_hand"), true);
            return InteractionResultHolder.fail(st);
        }
        if (recipe(level, mix).isEmpty()) {
            if (!level.isClientSide) p.displayClientMessage(Component.translatable("cocteleria.msg.unknown"), true);
            return InteractionResultHolder.fail(st);
        }
        if (!p.getAbilities().instabuild && glassSlot(p) < 0) {
            if (!level.isClientSide) p.displayClientMessage(Component.translatable("cocteleria.msg.noglass"), true);
            return InteractionResultHolder.fail(st);
        }
        p.startUsingItem(hand);
        return InteractionResultHolder.consume(st);
    }

    @Override
    public int getUseDuration(ItemStack stack) {
        return SHAKE_TICKS;
    }

    @Override
    public UseAnim getUseAnimation(ItemStack stack) {
        return UseAnim.NONE;
    }

    @Override
    public void onUseTick(Level level, LivingEntity e, ItemStack stack, int remaining) {
        if (!(level instanceof ServerLevel sl)) return;
        int done = SHAKE_TICKS - remaining;
        double x = e.getX(), y = e.getEyeY() - 0.35, z = e.getZ();
        if (done % 2 == 0) sl.sendParticles(ParticleTypes.SPLASH, x + e.getLookAngle().x * 0.6, y, z + e.getLookAngle().z * 0.6, 3, 0.1, 0.1, 0.1, 0.04);
        if (done % 4 == 0) sl.playSound(null, e.blockPosition(), SoundEvents.AMETHYST_CLUSTER_HIT, SoundSource.PLAYERS, 0.7F, 1.6F + sl.random.nextFloat() * 0.4F);
        if (done % 6 == 0) e.swing(e.getUsedItemHand(), true);
        if (e instanceof Player p) {
            int bars = done * 10 / SHAKE_TICKS;
            p.displayClientMessage(Component.translatable("cocteleria.msg.shaking").append(" " + "█".repeat(bars) + "░".repeat(10 - bars)), true);
        }
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity e) {
        if (!(level instanceof ServerLevel sl) || !(e instanceof Player p)) return stack;
        Optional<CocktailRecipes.Recipe> r = recipe(level, mix(stack));
        if (r.isEmpty()) return stack;
        int slot = glassSlot(p);
        if (!p.getAbilities().instabuild) {
            if (slot < 0) { p.displayClientMessage(Component.translatable("cocteleria.msg.noglass"), true); return stack; }
            p.getInventory().items.get(slot).shrink(1);
        }
        Item result = ForgeRegistries.ITEMS.getValue(r.get().result());
        if (result == null) return stack;
        ItemStack out = new ItemStack(result);
        if (!p.getInventory().add(out)) p.drop(out, false);
        setMix(stack, new ArrayList<>());
        sl.playSound(null, p.blockPosition(), SoundEvents.BOTTLE_FILL, SoundSource.PLAYERS, 1.0F, 1.0F);
        sl.sendParticles(ParticleTypes.HAPPY_VILLAGER, p.getX(), p.getEyeY(), p.getZ(), 6, 0.3, 0.3, 0.3, 0.0);
        p.displayClientMessage(Component.translatable("cocteleria.msg.made", result.getDescription()), true);
        return stack;
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tip, TooltipFlag flag) {
        List<String> mix = mix(stack);
        if (mix.isEmpty()) {
            tip.add(Component.translatable("cocteleria.tooltip.shaker_empty").withStyle(ChatFormatting.GRAY));
        } else {
            Component names = Component.empty();
            for (int i = 0; i < mix.size(); i++) {
                Item it = ForgeRegistries.ITEMS.getValue(new ResourceLocation(mix.get(i)));
                if (i > 0) names = names.copy().append(", ");
                names = names.copy().append(it == null ? Component.literal(mix.get(i)) : it.getDescription());
            }
            tip.add(Component.translatable("cocteleria.msg.contents", names).withStyle(ChatFormatting.AQUA));
        }
        tip.add(Component.translatable("cocteleria.tooltip.shaker_hint").withStyle(ChatFormatting.DARK_GRAY));
    }

    @Override
    public void initializeClient(Consumer<IClientItemExtensions> consumer) {
        consumer.accept(new IClientItemExtensions() {
            @Override
            public boolean applyForgeHandTransform(PoseStack pose, net.minecraft.client.player.LocalPlayer player, HumanoidArm arm, ItemStack stack,
                                                   float partial, float equip, float swing) {
                if (!player.isUsingItem() || player.getUseItem() != stack) return false;
                int side = arm == HumanoidArm.RIGHT ? 1 : -1;
                float t = player.getTicksUsingItem() + partial;
                float s = (float) Math.sin(t * 1.9f);
                pose.translate(side * 0.38F, -0.12F + s * 0.14F, -0.62F);
                pose.mulPose(Axis.XP.rotationDegrees(-35F + s * 22F));
                pose.mulPose(Axis.ZP.rotationDegrees(side * s * 8F));
                return true;
            }
        });
    }
}
