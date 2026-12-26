package com.cocteleria.farm;

import com.cocteleria.CocteleriaMod;
import com.mojang.serialization.Codec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.ArrayList;
import java.util.List;

/**
 * Palmera de coco: tronco de jungla delgado y algo curvado (6-8 bloques), racimos de cocos bajo la copa y una corona de
 * frondas abiertas en estrella que suben y luego cuelgan hacia afuera (forma triangular vista de lado).
 */
public class PalmFeature extends Feature<NoneFeatureConfiguration> {
    private static final int[][] CARD = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    private static final int[][] DIAG = {{1, 1}, {1, -1}, {-1, 1}, {-1, -1}};

    public PalmFeature(Codec<NoneFeatureConfiguration> codec) {
        super(codec);
    }

    private static boolean free(WorldGenLevel level, BlockPos p) {
        return level.isStateAtPosition(p, s -> s.isAir() || s.canBeReplaced() || s.is(BlockTags.LEAVES) || s.is(BlockTags.SAPLINGS));
    }

    private void frond(WorldGenLevel level, Block frond, BlockPos p, int dist) {
        if (free(level, p)) {
            setBlock(level, p, frond.defaultBlockState().setValue(LeavesBlock.DISTANCE, Math.min(7, Math.max(1, dist))));
        }
    }

    /** Fronda persistente (las puntas cuelgan lejos del tronco y no deben decaer). */
    private void leaf(WorldGenLevel level, Block frond, BlockPos p) {
        if (free(level, p)) {
            setBlock(level, p, frond.defaultBlockState().setValue(LeavesBlock.DISTANCE, 1).setValue(LeavesBlock.PERSISTENT, true));
        }
    }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> ctx) {
        WorldGenLevel level = ctx.level();
        RandomSource r = ctx.random();
        BlockPos origin = ctx.origin();
        Block frond = ForgeRegistries.BLOCKS.getValue(new ResourceLocation(CocteleriaMod.MODID, "palmera_fronda"));
        Block cluster = ForgeRegistries.BLOCKS.getValue(new ResourceLocation(CocteleriaMod.MODID, "palmera_leaves"));
        Block logB = ForgeRegistries.BLOCKS.getValue(new ResourceLocation(CocteleriaMod.MODID, "palmera_tronco"));
        if (frond == null || cluster == null || logB == null || frond == Blocks.AIR || logB == Blocks.AIR) return false;
        BlockState ground = level.getBlockState(origin.below());
        if (!(ground.is(BlockTags.SAND) || ground.is(BlockTags.DIRT))) return false;

        // tronco alto que se inclina en escalera hacia un lado (palmera "foxtail")
        int h = 11 + r.nextInt(4);
        Direction lean = Direction.Plane.HORIZONTAL.getRandomDirection(r);
        Direction side = lean.getClockWise();
        int step = 2 + r.nextInt(2);
        List<BlockPos> trunk = new ArrayList<>();
        BlockPos cur = origin;
        for (int i = 0; i < h; i++) {
            if (i > 1 && i % step == 0) cur = cur.relative(lean);
            if (i == h / 2 && r.nextBoolean()) cur = cur.relative(side);
            trunk.add(cur);
            cur = cur.above();
        }
        for (BlockPos p : trunk) if (!free(level, p)) return false;
        BlockState log = logB.defaultBlockState();
        for (BlockPos p : trunk) setBlock(level, p, log);

        BlockPos top = trunk.get(trunk.size() - 1);
        // racimos de cocos colgando bajo la copa
        for (int[] d : CARD) {
            if (r.nextInt(6) == 0) continue;
            BlockPos p = top.offset(d[0], 0, d[1]);
            if (free(level, p)) {
                setBlock(level, p, cluster.defaultBlockState().setValue(FruitLeavesBlock.AGE, r.nextInt(5) == 0 ? 1 : 2)
                        .setValue(LeavesBlock.DISTANCE, 1).setValue(LeavesBlock.PERSISTENT, true));
            }
        }
        // masa central densa de la copa
        for (int dx = -1; dx <= 1; dx++) for (int dz = -1; dz <= 1; dz++) {
            leaf(level, frond, top.offset(dx, 1, dz));
            if (Math.abs(dx) + Math.abs(dz) <= 1) leaf(level, frond, top.offset(dx, 2, dz));
        }
        leaf(level, frond, top.above(3));
        // frondas largas: salen arqueadas y cuelgan hacia abajo como cortinas
        int arms = 6 + r.nextInt(2);
        double off = r.nextDouble() * Math.PI * 2;
        for (int a = 0; a < arms; a++) {
            double ang = off + a * (Math.PI * 2 / arms) + (r.nextDouble() - 0.5) * 0.4;
            double cx = Math.cos(ang), cz = Math.sin(ang);
            int reach = 5 + r.nextInt(3);
            int hang = 3 + r.nextInt(4);
            int lastX = 0, lastZ = 0, lastY = 0;
            for (int t = 1; t <= reach; t++) {
                int x = (int) Math.round(cx * t), z = (int) Math.round(cz * t);
                double dt = t - reach * 0.35;
                int y = (int) Math.round(2.6 - dt * dt * 0.24);
                leaf(level, frond, top.offset(x, y, z));
                if (t <= 2) leaf(level, frond, top.offset(x, y - 1, z));
                int px = (int) Math.round(-cz), pz = (int) Math.round(cx);
                if (t < reach && r.nextInt(2) > 0) leaf(level, frond, top.offset(x + px, y, z + pz));
                if (t < reach && r.nextInt(2) > 0) leaf(level, frond, top.offset(x - px, y, z - pz));
                lastX = x; lastZ = z; lastY = y;
            }
            // cortina colgante desde la punta
            for (int k = 1; k <= hang; k++) {
                leaf(level, frond, top.offset(lastX, lastY - 1 - k, lastZ));
                if (k <= hang - 1 && r.nextInt(3) > 0) {
                    leaf(level, frond, top.offset(lastX + (int) Math.round(-cz), lastY - 1 - k, lastZ + (int) Math.round(cx)));
                }
                if (k <= hang - 2) leaf(level, frond, top.offset(lastX - (int) Math.signum(cx), lastY - k, lastZ - (int) Math.signum(cz)));
            }
        }
        return true;
    }
}
