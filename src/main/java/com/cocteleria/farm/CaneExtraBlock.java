package com.cocteleria.farm;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Segmento extra del frambueso (se apila sobre la base). Cosechar en cualquier segmento cosecha la planta. */
public class CaneExtraBlock extends Block {
    public static final IntegerProperty AGE = BlockStateProperties.AGE_2;
    private static final VoxelShape SHAPE = Block.box(1, 0, 1, 15, 16, 15);

    public CaneExtraBlock(Properties p) {
        super(p);
        registerDefaultState(stateDefinition.any().setValue(AGE, 1));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(AGE);
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
        return SHAPE;
    }

    @Override
    public BlockState updateShape(BlockState state, Direction dir, BlockState nb, LevelAccessor level, BlockPos pos, BlockPos np) {
        if (dir == Direction.DOWN) return nb.getBlock() instanceof FruitTreeBlock || nb.getBlock() instanceof CaneExtraBlock ? state : Blocks.AIR.defaultBlockState();
        return super.updateShape(state, dir, nb, level, pos, np);
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        BlockPos p = pos.below();
        BlockState s = level.getBlockState(p);
        while (s.getBlock() instanceof CaneExtraBlock) {
            p = p.below();
            s = level.getBlockState(p);
        }
        if (s.getBlock() instanceof FruitTreeBlock f) return f.use(s, level, p, player, hand, hit);
        return InteractionResult.PASS;
    }
}
