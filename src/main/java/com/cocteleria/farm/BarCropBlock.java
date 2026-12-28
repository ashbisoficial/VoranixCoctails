package com.cocteleria.farm;

import net.minecraft.core.BlockPos;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.function.Supplier;

/** Cultivo de 4 etapas (menta, girasol): se planta con semillas sobre tierra labrada. */
public class BarCropBlock extends CropBlock {
    private static final VoxelShape[] SHAPES = {
            Block.box(0, 0, 0, 16, 3, 16), Block.box(0, 0, 0, 16, 7, 16),
            Block.box(0, 0, 0, 16, 11, 16), Block.box(0, 0, 0, 16, 15, 16)};
    private final Supplier<Item> seed;
    private Supplier<Block> top;

    public BarCropBlock(Properties properties, Supplier<Item> seed) {
        super(properties);
        this.seed = seed;
    }

    /** Cultivo alto: al madurar crece un bloque extra arriba (girasol con su cabeza). */
    public BarCropBlock withTop(Supplier<Block> top) {
        this.top = top;
        return this;
    }

    @Override
    public void onPlace(BlockState state, net.minecraft.world.level.Level level, BlockPos pos, BlockState old, boolean moving) {
        super.onPlace(state, level, pos, old, moving);
        if (top == null || level.isClientSide) return;
        BlockPos up = pos.above();
        if (state.getValue(BlockStateProperties.AGE_3) >= 3) {
            if (level.getBlockState(up).canBeReplaced()) level.setBlock(up, top.get().defaultBlockState(), 3);
        } else if (level.getBlockState(up).is(top.get())) {
            level.setBlock(up, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 3);
        }
    }

    @Override
    public IntegerProperty getAgeProperty() {
        return BlockStateProperties.AGE_3;
    }

    @Override
    public int getMaxAge() {
        return 3;
    }

    @Override
    protected ItemLike getBaseSeedId() {
        return seed.get();
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(BlockStateProperties.AGE_3);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return top != null && state.getValue(BlockStateProperties.AGE_3) >= 3 ? Block.box(5, 0, 5, 11, 16, 11) : SHAPES[state.getValue(BlockStateProperties.AGE_3)];
    }
}
