package io.github.absolutelynotxine.islands;

import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

public final class TikiSpheroidTreeFeature extends Feature<NoneFeatureConfiguration> {
    public TikiSpheroidTreeFeature() {
        super(NoneFeatureConfiguration.CODEC);
    }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        WorldGenLevel level = context.level();
        BlockPos origin = context.origin();
        if (!level.getBlockState(origin.below()).is(BlockTags.DIRT)) {
            return false;
        }

        int trunkHeight = 8 + context.random().nextInt(4);
        BlockState trunk = Blocks.JUNGLE_LOG.defaultBlockState();
        for (int y = 0; y < trunkHeight; y++) {
            BlockPos trunkPos = origin.above(y);
            if (!canReplace(level.getBlockState(trunkPos))) {
                return false;
            }
        }

        for (int y = 0; y < trunkHeight; y++) {
            level.setBlock(origin.above(y), trunk, 2);
        }

        BlockState leaves = Blocks.JUNGLE_LEAVES.defaultBlockState().setValue(LeavesBlock.PERSISTENT, true);
        int cx = origin.getX();
        int cy = origin.getY() + trunkHeight - 1;
        int cz = origin.getZ();

        for (int y = -1; y <= 1; y++) {
            int r = (y == 0) ? 3 : 2;
            for (int x = -r; x <= r; x++) {
                for (int z = -r; z <= r; z++) {
                    int ax = Math.abs(x);
                    int az = Math.abs(z);
                    if (y == 0 ? (ax == 3 && az == 3 || ax + az > 4) : (ax == 2 && az == 2)) {
                        continue;
                    }
                    if (x == 0 && z == 0 && y <= 0) {
                        continue;
                    }
                    BlockPos pos = new BlockPos(cx + x, cy + y, cz + z);
                    if (canReplace(level.getBlockState(pos))) {
                        level.setBlock(pos, leaves, 2);
                    }
                }
            }
        }

        return true;
    }

    private static boolean canReplace(BlockState state) {
        return state.isAir() || state.canBeReplaced() || state.is(BlockTags.LEAVES);
    }
}
