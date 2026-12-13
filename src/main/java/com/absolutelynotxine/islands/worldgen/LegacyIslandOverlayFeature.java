package com.absolutelynotxine.islands.worldgen;

import com.mojang.serialization.Codec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.NoiseColumn;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

public final class LegacyIslandOverlayFeature extends Feature<NoneFeatureConfiguration> {
    private static final ResourceKey<NoiseGeneratorSettings> LEGACY_SETTINGS_KEY =
            ResourceKey.create(
                    Registries.NOISE_SETTINGS,
                    ResourceLocation.fromNamespaceAndPath("islands", "ocean_overworld"));

    public LegacyIslandOverlayFeature(Codec<NoneFeatureConfiguration> codec) {
        super(codec);
    }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        WorldGenLevel level = context.level();
        int seaLevel = level.getSeaLevel();
        int minBuildHeight = level.getMinBuildHeight();
        int maxBuildHeight = level.getMaxBuildHeight();

        if (seaLevel <= minBuildHeight || maxBuildHeight <= minBuildHeight) {
            return false;
        }

        Holder<NoiseGeneratorSettings> settings = level.registryAccess()
                .lookupOrThrow(Registries.NOISE_SETTINGS)
                .getOrThrow(LEGACY_SETTINGS_KEY);

        RandomState randomState = RandomState.create(
                settings.value(),
                level.registryAccess().lookupOrThrow(Registries.NOISE),
                level.getSeed());

        NoiseBasedChunkGenerator legacyGenerator = new NoiseBasedChunkGenerator(
                context.chunkGenerator().getBiomeSource(),
                settings);

        ChunkPos chunkPos = new ChunkPos(context.origin());
        BlockPos.MutableBlockPos position = new BlockPos.MutableBlockPos();
        boolean changed = false;

        for (int x = chunkPos.getMinBlockX(); x <= chunkPos.getMaxBlockX(); x++) {
            for (int z = chunkPos.getMinBlockZ(); z <= chunkPos.getMaxBlockZ(); z++) {
                if (!level.getFluidState(position.set(x, seaLevel - 1, z)).is(FluidTags.WATER)) {
                    continue;
                }

                int vanillaFloorExclusive = level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z);
                NoiseColumn sourceColumn = legacyGenerator.getBaseColumn(
                        x,
                        z,
                        level,
                        randomState);

                int sourceTop = findHighestSolidBlock(sourceColumn, minBuildHeight, maxBuildHeight);
                if (sourceTop < vanillaFloorExclusive) {
                    continue;
                }

                int firstBlockY = Math.max(vanillaFloorExclusive, minBuildHeight);
                int lastBlockY = Math.min(sourceTop, maxBuildHeight - 1);

                for (int y = firstBlockY; y <= lastBlockY; y++) {
                    BlockState sourceState = sourceColumn.getBlock(y);
                    if (sourceState.isAir() || !sourceState.getFluidState().isEmpty()) {
                        continue;
                    }

                    position.set(x, y, z);
                    BlockState currentState = level.getBlockState(position);
                    if (!currentState.isAir() && !currentState.getFluidState().is(FluidTags.WATER)) {
                        continue;
                    }

                    BlockState placedState = sourceState;
                    if (y == sourceTop) {
                        placedState = Blocks.SAND.defaultBlockState();
                    } else if (y >= sourceTop - 3) {
                        placedState = Blocks.DIRT.defaultBlockState();
                    }

                    if (level.setBlock(position, placedState, 2)) {
                        changed = true;
                    }
                }
            }
        }

        return changed;
    }

    private static int findHighestSolidBlock(NoiseColumn column, int minBuildHeight, int maxBuildHeight) {
        for (int y = maxBuildHeight - 1; y >= minBuildHeight; y--) {
            BlockState state = column.getBlock(y);
            if (!state.isAir() && state.getFluidState().isEmpty()) {
                return y;
            }
        }

        return minBuildHeight - 1;
    }
}
