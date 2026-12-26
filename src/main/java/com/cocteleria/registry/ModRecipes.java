package com.cocteleria.registry;

import com.cocteleria.CocteleriaMod;
import com.cocteleria.bar.CocktailRecipe;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;

public class ModRecipes {
    public static final DeferredRegister<RecipeType<?>> TYPES = DeferredRegister.create(Registries.RECIPE_TYPE, CocteleriaMod.MODID);
    public static final DeferredRegister<RecipeSerializer<?>> SERIALIZERS = DeferredRegister.create(Registries.RECIPE_SERIALIZER, CocteleriaMod.MODID);

    public static final RegistryObject<RecipeType<CocktailRecipe>> COCKTAIL_TYPE = TYPES.register("cocktail",
            () -> RecipeType.simple(new ResourceLocation(CocteleriaMod.MODID, "cocktail")));
    public static final RegistryObject<RecipeSerializer<CocktailRecipe>> COCKTAIL_SERIALIZER = SERIALIZERS.register("cocktail", CocktailRecipe.Serializer::new);
}
