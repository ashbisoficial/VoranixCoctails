package com.cocteleria.farm;

import com.cocteleria.CocteleriaMod;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.registries.ForgeRegistries;

/** Fronda de palmera: se seca y cae sola cuando ya no hay tronco de palmera cerca (como las hojas normales). */
public class PalmFrondBlock extends LeavesBlock {
    public PalmFrondBlock(Properties properties) {
        super(properties);
    }

    /** Hay algun tronco de palmera cerca? Las frondas cuelgan hasta ~8 bloques del tronco. */
    public static boolean trunkNear(Level level, BlockPos pos) {
        Block trunk = ForgeRegistries.BLOCKS.getValue(new ResourceLocation(CocteleriaMod.MODID, "palmera_tronco"));
        if (trunk == null) return true;
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int dy = -16; dy <= 3; dy++) {
            for (int dx = -8; dx <= 8; dx++) {
                for (int dz = -8; dz <= 8; dz++) {
                    m.set(pos.getX() + dx, pos.getY() + dy, pos.getZ() + dz);
                    if (level.getBlockState(m).is(trunk)) return true;
                }
            }
        }
        return false;
    }

    public static boolean decay(BlockState state, ServerLevel level, BlockPos pos) {
        if (state.getValue(PERSISTENT) || trunkNear(level, pos)) return false;
        dropResources(state, level, pos);
        level.removeBlock(pos, false);
        return true;
    }

    @Override
    public boolean isRandomlyTicking(BlockState state) {
        return !state.getValue(PERSISTENT);
    }

    @Override
    public void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        decay(state, level, pos);
    }
}
