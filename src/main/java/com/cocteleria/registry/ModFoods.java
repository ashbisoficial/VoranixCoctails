package com.cocteleria.registry;

import com.cocteleria.block.PlateBlock;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraftforge.registries.RegistryObject;

/**
 * Comida. Con plato (se coloca como bloque y se come por mordiscos como la torta): hamburguesa, papas fritas, completo y
 * salchipapas. En la mano (se comen como cualquier comida): empanada, sopaipilla y sopaipilla con pebre.
 */
public class ModFoods {
    /** Llamar desde el constructor del mod para que los registros existan antes del evento de registro. */
    public static void init() {
    }

    private static BlockBehaviour.Properties props(SoundType sound) {
        return BlockBehaviour.Properties.of().strength(0.4F).sound(sound).noOcclusion();
    }

    public static final RegistryObject<Block> PLATE = ModBlocks.BLOCKS.register("plate", () -> new PlateBlock(props(SoundType.STONE)));
    static {
        ModItems.ITEMS.register("plate", () -> new BlockItem(PLATE.get(), new Item.Properties()));
    }
}
