package com.cocteleria.registry;

import com.cocteleria.CocteleriaMod;
import com.cocteleria.farm.PalmFeature;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;

public class ModFeatures {
    public static final DeferredRegister<Feature<?>> FEATURES = DeferredRegister.create(Registries.FEATURE, CocteleriaMod.MODID);
    public static final RegistryObject<Feature<NoneFeatureConfiguration>> PALM = FEATURES.register("palm", () -> new PalmFeature(NoneFeatureConfiguration.CODEC));
}
