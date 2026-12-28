package com.cocteleria.registry;

import com.cocteleria.CocteleriaMod;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.Set;

public class ModTabs {
    public static final DeferredRegister<CreativeModeTab> TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, CocteleriaMod.MODID);

    /** Ítems de comida (van en la pestaña "Comida"). Todo lo demás va en "Cócteles". */
    private static final Set<String> FOOD_IDS = Set.of(
            "hamburger", "french_fries", "completo", "salchipapas", "plate",
            "empanada", "sopaipilla", "sopaipilla_pebre",
            "papas_cortadas", "papas_fritas", "freidora", "cuchillo", "aceite", "semilla_menta", "semilla_girasol",
            "limon", "lima", "naranja", "arandano", "frambuesa", "pina", "melon", "coco", "menta",
            "crate_limon", "crate_lima", "crate_naranja", "crate_arandano", "crate_frambuesa", "crate_pina", "crate_melon", "crate_coco", "crate_menta",
            "limonero", "limero", "naranjo", "arandano_arbusto", "pinera", "frambuesa_enredadera", "semilla_arandano", "semilla_frambuesa", "corona_pina", "palmera_tronco", "palmera_fronda",
            "limonero_leaves", "limero_leaves", "naranjo_leaves", "palmera_leaves",
            "brote_limonero", "brote_limero", "brote_naranjo", "brote_palmera");

    public static final RegistryObject<CreativeModeTab> COCTELES = TABS.register("cocteles",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.cocteleria.cocteles"))
                    .icon(() -> new ItemStack(ModItems.MOJITO.get()))
                    .displayItems((params, output) ->
                            ModItems.ITEMS.getEntries().forEach(item -> {
                                if (!isFood(item.get())) output.accept(item.get());
                            }))
                    .build());

    public static final RegistryObject<CreativeModeTab> COMIDA = TABS.register("comida",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.cocteleria.comida"))
                    .icon(() -> new ItemStack(ModFoods.HAMBURGER.get()))
                    .displayItems((params, output) ->
                            ModItems.ITEMS.getEntries().forEach(item -> {
                                if (isFood(item.get())) output.accept(item.get());
                            }))
                    .build());

    private static boolean isFood(Item item) {
        var key = ForgeRegistries.ITEMS.getKey(item);
        return key != null && key.getNamespace().equals(CocteleriaMod.MODID) && (FOOD_IDS.contains(key.getPath()) || ModMenu.IDS.contains(key.getPath()));
    }
}
