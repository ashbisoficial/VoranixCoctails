package com.cocteleria;

import com.cocteleria.net.ModNetwork;
import com.cocteleria.registry.ModBlockEntities;
import com.cocteleria.registry.ModBlocks;
import com.cocteleria.registry.ModEffects;
import com.cocteleria.registry.ModEntities;
import com.cocteleria.registry.ModFoods;
import com.cocteleria.registry.ModItems;
import com.cocteleria.registry.ModTabs;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

@Mod(CocteleriaMod.MODID)
public class CocteleriaMod {
    public static final String MODID = "cocteleria";

    public CocteleriaMod() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        ModEffects.EFFECTS.register(bus);
        ModFoods.init();
        com.cocteleria.registry.ModMenu.init();
        com.cocteleria.bar.ModBar.init();
        com.cocteleria.farm.ModFarm.init();
        com.cocteleria.registry.ModFeatures.FEATURES.register(bus);
        com.cocteleria.registry.ModRecipes.TYPES.register(bus);
        com.cocteleria.registry.ModRecipes.SERIALIZERS.register(bus);
        ModBlocks.BLOCKS.register(bus);
        ModBlockEntities.TYPES.register(bus);
        ModEntities.ENTITIES.register(bus);
        ModNetwork.register();
        ModItems.ITEMS.register(bus);
        ModTabs.TABS.register(bus);
    }
}
