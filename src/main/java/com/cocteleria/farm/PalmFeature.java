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

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> ctx) {
        WorldGenLevel level = ctx.level();
        RandomSource r = ctx.random();
        BlockPos origin = ctx.origin();
        Block frond = ForgeRegistries.BLOCKS.getValue(new ResourceLocation(CocteleriaMod.MODID, "palmera_fronda"));
        Block cluster = ForgeRegistries.BLOCKS.getValue(new ResourceLocation(CocteleriaMod.MODID, "palmera_leaves"));
        if (frond == null || cluster == null || frond == Blocks.AIR) return false;
        BlockState ground = level.getBlockState(origin.below());
        if (!(ground.is(BlockTags.SAND) || ground.is(BlockTags.DIRT))) return false;

        int h = 6 + r.nextInt(3);
        Direction lean = Direction.Plane.HORIZONTAL.getRandomDirection(r);
        boolean leaning = r.nextInt(3) > 0;
        List<BlockPos> trunk = new ArrayList<>();
        BlockPos cur = origin;
        for (int i = 0; i < h; i++) {
            if (leaning && (i == h / 3 || i == (2 * h) / 3)) cur = cur.relative(lean);
            trunk.add(cur);
            cur = cur.above();
        }
        for (BlockPos p : trunk) if (!free(level, p)) return false;
        BlockState log = Blocks.JUNGLE_LOG.defaultBlockState();
        for (BlockPos p : trunk) setBlock(level, p, log);

        BlockPos top = trunk.get(trunk.size() - 1);
        // racimos de cocos colgando bajo la copa
        for (int[] d : CARD) {
            if (r.nextInt(4) == 0) continue;
            BlockPos p = top.offset(d[0], 0, d[1]);
            if (free(level, p)) {
                setBlock(level, p, cluster.defaultBlockState()
                        .setValue(FruitLeavesBlock.AGE, r.nextInt(3) < 2 ? 2 : 1).setValue(LeavesBlock.DISTANCE, 1));
            }
        }
        // corona de frondas: sube y luego cuelga hacia afuera
        frond(level, frond, top.above(), 1);
        frond(level, frond, top.above(2), 2);
        int[] cardY = {1, 1, 0, -1};
        for (int[] d : CARD) {
            for (int i = 1; i <= 4; i++) {
                BlockPos p = top.offset(d[0] * i, cardY[i - 1], d[1] * i);
                frond(level, frond, p, i + 1);
                if (i == 2 || i == 3) {
                    int py = i == 2 ? 0 : -1;
                    frond(level, frond, top.offset(d[0] * i + d[1], py, d[1] * i + d[0]), i + 2);
                    frond(level, frond, top.offset(d[0] * i - d[1], py, d[1] * i - d[0]), i + 2);
                }
            }
        }
        int[] diagY = {1, 0, -1};
        for (int[] d : DIAG) {
            for (int i = 1; i <= 3; i++) {
                frond(level, frond, top.offset(d[0] * i, diagY[i - 1], d[1] * i), i + 2);
            }
        }
        return true;
    }
}
