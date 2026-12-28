package com.cocteleria.farm;

import com.cocteleria.CocteleriaMod;
import com.cocteleria.bar.ModBar;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.SaplingBlock;
import net.minecraft.world.level.block.grower.AbstractTreeGrower;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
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
            () -> new BarCropBlock(BlockBehaviour.Properties.copy(Blocks.WHEAT), () -> ModFarm.SEMILLA_GIRASOL.get()).withTop(() -> ModFarm.GIRASOL_TOP.get()));
    public static final RegistryObject<Block> GIRASOL_TOP = ModBlocks.BLOCKS.register("girasol_cultivo_top",
            () -> new CropTopBlock(BlockBehaviour.Properties.copy(Blocks.WHEAT).noOcclusion()));
    public static final RegistryObject<Item> SEMILLA_GIRASOL = ModItems.ITEMS.register("semilla_girasol",
            () -> new ItemNameBlockItem(GIRASOL_CULTIVO.get(), new Item.Properties()));

    public static final RegistryObject<Item> CUCHILLO = ModItems.ITEMS.register("cuchillo",
            () -> new KnifeItem(new Item.Properties().durability(64)));
    public static final RegistryObject<Item> PAPAS_CORTADAS = ModItems.ITEMS.register("papas_cortadas",
            () -> new Item(new Item.Properties()));

    public static final RegistryObject<Block> FREIDORA = ModBlocks.BLOCKS.register("freidora",
            () -> new FryerBlock(BlockBehaviour.Properties.of().strength(1.5F).sound(SoundType.METAL).noOcclusion()));
    public static final RegistryObject<Block> PLACED_DRINK = ModBlocks.BLOCKS.register("placed_drink",
            () -> new com.cocteleria.block.PlacedDrinkBlock(BlockBehaviour.Properties.of().strength(0.3F)
                    .sound(net.minecraft.world.level.block.SoundType.GLASS).noOcclusion().noLootTable()));
    public static final RegistryObject<Block> PLACED_FOOD = ModBlocks.BLOCKS.register("placed_food",
            () -> new com.cocteleria.block.PlacedFoodBlock(BlockBehaviour.Properties.of().strength(0.3F)
                    .sound(net.minecraft.world.level.block.SoundType.WOOL).noOcclusion().noLootTable()));
    static {
        ModItems.ITEMS.register("freidora", () -> new BlockItem(FREIDORA.get(), new Item.Properties()));
        bigTree("limonero", "limon");
        bigTree("limero", "lima");
        bigTree("naranjo", "naranja");
        bigTree("palmera", "coco");
        RegistryObject<Block> fronda = ModBlocks.BLOCKS.register("palmera_fronda",
                () -> new PalmFrondBlock(BlockBehaviour.Properties.copy(Blocks.OAK_LEAVES)));
        RegistryObject<Block> tronco = ModBlocks.BLOCKS.register("palmera_tronco",
                () -> new net.minecraft.world.level.block.RotatedPillarBlock(BlockBehaviour.Properties.copy(Blocks.OAK_LOG)));
        ModItems.ITEMS.register("palmera_tronco", () -> new BlockItem(tronco.get(), new Item.Properties()));
        ModItems.ITEMS.register("palmera_fronda", () -> new BlockItem(fronda.get(), new Item.Properties()));
        tree("arandano_arbusto", "arandano", 2, 4, "semilla_arandano");
        tree("pinera", "pina", 1, 2, "corona_pina");
        tree("frambuesa_enredadera", "frambuesa", 3, 6, "semilla_frambuesa", 2);
    }

    /** Árbol frutal real: brote -> (crece) -> tronco + hojas con fruta; las hojas sueltan brotes. */
    private static void bigTree(String id, String fruit) {
        RegistryObject<Block> leaves = ModBlocks.BLOCKS.register(id + "_leaves", () -> new FruitLeavesBlock(
                BlockBehaviour.Properties.copy(Blocks.OAK_LEAVES), () -> ModBar.INGREDIENTS.get(fruit).get(), id.equals("palmera")));
        ModItems.ITEMS.register(id + "_leaves", () -> new BlockItem(leaves.get(), new Item.Properties()));
        ResourceKey<ConfiguredFeature<?, ?>> key = ResourceKey.create(Registries.CONFIGURED_FEATURE, new ResourceLocation(CocteleriaMod.MODID, id));
        RegistryObject<Block> sapling = ModBlocks.BLOCKS.register("brote_" + id, () -> {
            AbstractTreeGrower grower = new AbstractTreeGrower() {
                @Override
                protected ResourceKey<ConfiguredFeature<?, ?>> getConfiguredFeature(RandomSource random, boolean flowers) {
                    return key;
                }
            };
            BlockBehaviour.Properties props = BlockBehaviour.Properties.copy(Blocks.OAK_SAPLING);
            return id.equals("palmera") ? new PalmSaplingBlock(grower, props) : new SaplingBlock(grower, props);
        });
        ModItems.ITEMS.register("brote_" + id, () -> new BlockItem(sapling.get(), new Item.Properties()));
    }

    private static void tree(String id, String fruit, int min, int max, String seedId) {
        tree(id, fruit, min, max, seedId, 0);
    }

    /** extra > 0: planta alta (base + extra bloques de segmentos). */
    private static void tree(String id, String fruit, int min, int max, String seedId, int extra) {
        RegistryObject<Block> extraBlock = extra > 0 ? ModBlocks.BLOCKS.register(id + "_alto",
                () -> new CaneExtraBlock(BlockBehaviour.Properties.of().strength(0.4F).sound(SoundType.GRASS).noOcclusion())) : null;
        RegistryObject<Block> block = ModBlocks.BLOCKS.register(id, () -> {
            FruitTreeBlock b = new FruitTreeBlock(
                    BlockBehaviour.Properties.of().strength(0.4F).sound(SoundType.GRASS).noOcclusion().randomTicks(),
                    () -> ModBar.INGREDIENTS.get(fruit).get(), min, max,
                    () -> net.minecraftforge.registries.ForgeRegistries.ITEMS.getValue(new ResourceLocation(CocteleriaMod.MODID, seedId)), false);
            return extraBlock != null ? b.tall(extraBlock::get, extra) : b;
        });
        ModItems.ITEMS.register(id, () -> new BlockItem(block.get(), new Item.Properties()));
        ModItems.ITEMS.register(seedId, () -> new net.minecraft.world.item.ItemNameBlockItem(block.get(), new Item.Properties()));
    }
}
