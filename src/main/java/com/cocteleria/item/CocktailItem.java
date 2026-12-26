package com.cocteleria.item;

import com.cocteleria.block.PlacedDrinkBlock;
import com.cocteleria.registry.ModItems;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.advancements.CriteriaTriggers;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.stats.Stats;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUtils;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.gameevent.GameEvent;
import org.jetbrains.annotations.Nullable;

import java.util.List;
import java.util.function.Supplier;

/** Un trago: se bebe como una poción, aplica sus efectos y devuelve un vaso vacío. */
public class CocktailItem extends Item {
    private static final int DRINK_TIME = 32;
    public static final int MAX_SIPS = 3;
    private static final String SIPS_TAG = "Sips";

    public static int sips(ItemStack stack) {
        return stack.hasTag() ? stack.getTag().getInt(SIPS_TAG) : 0;
    }

    public static void setSips(ItemStack stack, int sips) {
        if (sips <= 0) {
            if (stack.hasTag()) { stack.getTag().remove(SIPS_TAG); if (stack.getTag().isEmpty()) stack.setTag(null); }
        } else {
            stack.getOrCreateTag().putInt(SIPS_TAG, sips);
        }
    }

    public void applyEffects(LivingEntity entity) {
        for (Supplier<MobEffectInstance> effect : effects) entity.addEffect(effect.get());
    }

    /** Agachado + clic en una mesa o posavasos: deja el trago servido para tomarlo con bombilla. */
    @Override
    public InteractionResult useOn(UseOnContext ctx) {
        if (ctx.getPlayer() != null && ctx.getPlayer().isShiftKeyDown()) {
            return PlacedDrinkBlock.tryPlace(ctx.getLevel(), ctx.getClickedPos(), ctx.getClickedFace(), ctx.getPlayer(),
                    ctx.getItemInHand(), PlacedDrinkBlock.indexOf(this));
        }
        return InteractionResult.PASS;
    }

    @Override
    public boolean isBarVisible(ItemStack stack) {
        return sips(stack) > 0;
    }

    @Override
    public int getBarWidth(ItemStack stack) {
        return Math.round(13.0F * (MAX_SIPS - sips(stack)) / MAX_SIPS);
    }

    @Override
    public int getBarColor(ItemStack stack) {
        return 0x3FB6E8;
    }

    private final List<Supplier<MobEffectInstance>> effects;

    public CocktailItem(Properties properties, List<Supplier<MobEffectInstance>> effects) {
        super(properties);
        this.effects = effects;
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        Player player = entity instanceof Player p ? p : null;

        if (player instanceof ServerPlayer serverPlayer) {
            CriteriaTriggers.CONSUME_ITEM.trigger(serverPlayer, stack);
        }

        boolean creativeSip = player != null && player.getAbilities().instabuild;
        int sip = sips(stack) + 1;
        if (!creativeSip && sip < MAX_SIPS) {
            // sorbo intermedio: sin efectos, queda menos trago
            level.playSound(null, entity.blockPosition(), SoundEvents.GENERIC_DRINK, SoundSource.PLAYERS, 0.7F, 1.0F);
            if (player instanceof ServerPlayer sp) {
                sp.displayClientMessage(Component.translatable("cocteleria.msg.sip", sip, MAX_SIPS), true);
            }
            if (stack.getCount() > 1 && player != null) {
                ItemStack one = stack.split(1);
                setSips(one, sip);
                if (!player.getInventory().add(one)) player.drop(one, false);
            } else {
                setSips(stack, sip);
            }
            return stack;
        }

        if (!level.isClientSide) {
            applyEffects(entity);
        }
        setSips(stack, 0);

        if (player != null) {
            player.awardStat(Stats.ITEM_USED.get(this));
        }

        boolean creative = player != null && player.getAbilities().instabuild;
        if (!creative) {
            stack.shrink(1);
            ItemStack glass = new ItemStack(ModItems.EMPTY_GLASS.get());
            if (stack.isEmpty()) {
                entity.gameEvent(GameEvent.DRINK);
                return glass;
            }
            if (player != null && !player.getInventory().add(glass)) {
                player.drop(glass, false);
            }
        }

        entity.gameEvent(GameEvent.DRINK);
        return stack;
    }

    @Override
    public int getUseDuration(ItemStack stack) {
        return DRINK_TIME;
    }

    @Override
    public UseAnim getUseAnimation(ItemStack stack) {
        return UseAnim.DRINK;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        return ItemUtils.startUsingInstantly(level, player, hand);
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable(this.getDescriptionId() + ".desc")
                .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
        if (sips(stack) > 0) {
            tooltip.add(Component.translatable("cocteleria.tooltip.sips", MAX_SIPS - sips(stack)).withStyle(ChatFormatting.AQUA));
        }
        tooltip.add(Component.translatable("cocteleria.tooltip.drink_hint").withStyle(ChatFormatting.DARK_GRAY));
    }
}
