package com.cocteleria.bar;

import com.cocteleria.registry.ModRecipes;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import net.minecraft.core.RegistryAccess;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.GsonHelper;
import net.minecraft.world.Container;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.Level;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.ArrayList;
import java.util.List;

/** Receta de cóctel (tipo "cocteleria:cocktail"): se sincroniza al cliente y la muestra JEI. Se prepara en la coctelera. */
public class CocktailRecipe implements Recipe<Container> {
    private final ResourceLocation id;
    private final List<ResourceLocation> ingredients;
    private final ResourceLocation result;

    public CocktailRecipe(ResourceLocation id, List<ResourceLocation> ingredients, ResourceLocation result) {
        this.id = id;
        this.ingredients = ingredients;
        this.result = result;
    }

    public List<ResourceLocation> ingredientIds() {
        return ingredients;
    }

    public ResourceLocation resultId() {
        return result;
    }

    public List<ItemStack> ingredientStacks() {
        List<ItemStack> out = new ArrayList<>();
        for (ResourceLocation rl : ingredients) {
            Item item = ForgeRegistries.ITEMS.getValue(rl);
            if (item != null) out.add(new ItemStack(item));
        }
        return out;
    }

    @Override
    public boolean matches(Container container, Level level) {
        return false;
    }

    @Override
    public ItemStack assemble(Container container, RegistryAccess access) {
        return getResultItem(access).copy();
    }

    @Override
    public boolean canCraftInDimensions(int w, int h) {
        return false;
    }

    @Override
    public ItemStack getResultItem(RegistryAccess access) {
        Item item = ForgeRegistries.ITEMS.getValue(result);
        return item == null ? ItemStack.EMPTY : new ItemStack(item);
    }

    @Override
    public ResourceLocation getId() {
        return id;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return ModRecipes.COCKTAIL_SERIALIZER.get();
    }

    @Override
    public RecipeType<?> getType() {
        return ModRecipes.COCKTAIL_TYPE.get();
    }

    @Override
    public boolean isSpecial() {
        return true;
    }

    public static class Serializer implements RecipeSerializer<CocktailRecipe> {
        @Override
        public CocktailRecipe fromJson(ResourceLocation id, JsonObject json) {
            JsonArray arr = GsonHelper.getAsJsonArray(json, "ingredients");
            List<ResourceLocation> list = new ArrayList<>();
            for (JsonElement el : arr) list.add(new ResourceLocation(el.getAsString()));
            return new CocktailRecipe(id, list, new ResourceLocation(GsonHelper.getAsString(json, "result")));
        }

        @Override
        public CocktailRecipe fromNetwork(ResourceLocation id, FriendlyByteBuf buf) {
            int n = buf.readVarInt();
            List<ResourceLocation> list = new ArrayList<>();
            for (int i = 0; i < n; i++) list.add(buf.readResourceLocation());
            return new CocktailRecipe(id, list, buf.readResourceLocation());
        }

        @Override
        public void toNetwork(FriendlyByteBuf buf, CocktailRecipe r) {
            buf.writeVarInt(r.ingredients.size());
            r.ingredients.forEach(buf::writeResourceLocation);
            buf.writeResourceLocation(r.result);
        }
    }
}
