package com.cocteleria.farm;

import com.cocteleria.bar.ModBar;
import com.cocteleria.registry.ModBlocks;
import com.cocteleria.registry.ModItems;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemNameBlockItem;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraftforge.registries.RegistryObject;

/** Cultivos, árboles frutales, freidora y herramientas de cocina. */
public class ModFarm {
    public static void init() {
    }

    public static final RegistryObject<Block> MENTA_CULTIVO = ModBlocks.BLOCKS.register("menta_cultivo",
            () -> new BarCropBlock(BlockBehaviour.Properties.copy(Blocks.WHEAT), () -> ModFarm.SEMILLA_MENTA.get()));
    public static final RegistryObject<Item> SEMILLA_MENTA = ModItems.ITEMS.register("semilla_menta",
            () -> new ItemNameBlockItem(MENTA_CULTIVO.get(), new Item.Properties()));

    public static final RegistryObject<Block> GIRASOL_CULTIVO = ModBlocks.BLOCKS.register("girasol_cultivo",
            () -> new BarCropBlock(BlockBehaviour.Properties.copy(Blocks.WHEAT), () -> ModFarm.SEMILLA_GIRASOL.get()));
    public static final RegistryObject<Item> SEMILLA_GIRASOL = ModItems.ITEMS.register("semilla_girasol",
            () -> new ItemNameBlockItem(GIRASOL_CULTIVO.get(), new Item.Properties()));

    public static final RegistryObject<Item> CUCHILLO = ModItems.ITEMS.register("cuchillo",
            () -> new KnifeItem(new Item.Properties().durability(64)));
    public static final RegistryObject<Item> PAPAS_CORTADAS = ModItems.ITEMS.register("papas_cortadas",
            () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> PAPAS_FRITAS = ModItems.ITEMS.register("papas_fritas",
            () -> new Item(new Item.Properties().food(new FoodProperties.Builder().nutrition(5).saturationMod(0.5F).build())));

    public static final RegistryObject<Block> FREIDORA = ModBlocks.BLOCKS.register("freidora",
            () -> new FryerBlock(BlockBehaviour.Properties.of().strength(1.5F).sound(SoundType.METAL).noOcclusion()));
    static {
        ModItems.ITEMS.register("freidora", () -> new BlockItem(FREIDORA.get(), new Item.Properties()));
        tree("limonero", "limon", 1, 3);
        tree("limero", "lima", 1, 3);
        tree("naranjo", "naranja", 1, 3);
        tree("arandano_arbusto", "arandano", 2, 4);
        tree("pinera", "pina", 1, 2);
    }

    private static void tree(String id, String fruit, int min, int max) {
        RegistryObject<Block> block = ModBlocks.BLOCKS.register(id, () -> new FruitTreeBlock(
                BlockBehaviour.Properties.of().strength(0.4F).sound(SoundType.GRASS).noOcclusion().randomTicks(),
                () -> ModBar.INGREDIENTS.get(fruit).get(), min, max));
        ModItems.ITEMS.register(id, () -> new BlockItem(block.get(), new Item.Properties()));
    }
}
