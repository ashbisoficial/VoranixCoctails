package com.cocteleria.farm;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Parte de arriba del girasol (tallo y cabeza): solo existe sobre un cultivo maduro; al romperla se rompe todo el girasol. */
public class CropTopBlock extends Block {
    private static final VoxelShape SHAPE = Block.box(2, 0, 2, 14, 16, 14);

    public CropTopBlock(Properties p) {
        super(p);
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
        return SHAPE;
    }

    @Override
    public BlockState updateShape(BlockState state, Direction dir, BlockState nb, LevelAccessor level, BlockPos pos, BlockPos np) {
        if (dir == Direction.DOWN) {
            return nb.getBlock() instanceof BarCropBlock && nb.getValue(BlockStateProperties.AGE_3) >= 3 ? state : Blocks.AIR.defaultBlockState();
        }
        return super.updateShape(state, dir, nb, level, pos, np);
    }

    @Override
    public void playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        if (!level.isClientSide) {
            BlockState below = level.getBlockState(pos.below());
            if (below.getBlock() instanceof BarCropBlock) level.destroyBlock(pos.below(), !player.isCreative());
        }
        super.playerWillDestroy(level, pos, state, player);
    }
}
