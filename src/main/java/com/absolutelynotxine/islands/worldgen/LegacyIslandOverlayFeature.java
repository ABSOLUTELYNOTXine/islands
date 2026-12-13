package com.absolutelynotxine.islands.worldgen;

import com.mojang.serialization.Codec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.level.ChunkPos;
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

    private static final int GROUP_SPACING = 400;
    private static final int GROUP_HALF_SPACING = GROUP_SPACING / 2;
    private static final int GROUP_EDGE_FADE = 48;
    private static final int PROFILE_SCALE_NUMERATOR = 4;
    private static final int PROFILE_SCALE_DENOMINATOR = 3;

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

        NoiseBasedChunkGenerator profileGenerator = new NoiseBasedChunkGenerator(
                context.chunkGenerator().getBiomeSource(),
                settings);

        ChunkPos chunkPos = new ChunkPos(context.origin());
        BlockPos.MutableBlockPos position = new BlockPos.MutableBlockPos();
        boolean changed = false;

        for (int x = chunkPos.getMinBlockX(); x <= chunkPos.getMaxBlockX(); x++) {
            int localX = toLocalCoordinate(x);
            int edgeX = GROUP_HALF_SPACING - Math.abs(localX);

            for (int z = chunkPos.getMinBlockZ(); z <= chunkPos.getMaxBlockZ(); z++) {
                int localZ = toLocalCoordinate(z);
                int edgeZ = GROUP_HALF_SPACING - Math.abs(localZ);
                int edgeDistance = Math.min(edgeX, edgeZ);

                if (edgeDistance <= 0) {
                    continue;
                }

                if (!level.getFluidState(position.set(x, seaLevel - 1, z)).is(FluidTags.WATER)) {
                    continue;
                }

                int vanillaFloorExclusive = level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z);
                int sourceX = scaleProfileCoordinate(localX);
                int sourceZ = scaleProfileCoordinate(localZ);
                int profileHeightExclusive = profileGenerator.getBaseHeight(
                        sourceX,
                        sourceZ,
                        Heightmap.Types.OCEAN_FLOOR_WG,
                        level,
                        randomState);

                if (profileHeightExclusive <= vanillaFloorExclusive) {
                    continue;
                }

                float fade = smoothstep(edgeDistance / (float) GROUP_EDGE_FADE);
                int islandHeightExclusive = vanillaFloorExclusive
                        + Math.round((profileHeightExclusive - vanillaFloorExclusive) * fade);
                islandHeightExclusive = Math.min(islandHeightExclusive, maxBuildHeight);

                if (islandHeightExclusive <= vanillaFloorExclusive) {
                    continue;
                }

                int surfaceY = islandHeightExclusive - 1;
                int firstBlockY = Math.max(vanillaFloorExclusive, minBuildHeight);

                for (int y = firstBlockY; y <= surfaceY; y++) {
                    position.set(x, y, z);

                    BlockState currentState = level.getBlockState(position);
                    if (!currentState.isAir() && !currentState.getFluidState().is(FluidTags.WATER)) {
                        continue;
                    }

                    BlockState islandState;
                    if (y == surfaceY) {
                        islandState = y >= seaLevel
                                ? Blocks.GRASS_BLOCK.defaultBlockState()
                                : Blocks.SAND.defaultBlockState();
                    } else if (y >= surfaceY - 3) {
                        islandState = Blocks.DIRT.defaultBlockState();
                    } else {
                        islandState = Blocks.STONE.defaultBlockState();
                    }

                    if (level.setBlock(position, islandState, 2)) {
                        changed = true;
                    }
                }
            }
        }

        return changed;
    }

    private static int toLocalCoordinate(int coordinate) {
        return Math.floorMod(coordinate + GROUP_HALF_SPACING, GROUP_SPACING) - GROUP_HALF_SPACING;
    }

    private static int scaleProfileCoordinate(int localCoordinate) {
        return (int) Math.round(
                localCoordinate * (double) PROFILE_SCALE_NUMERATOR / PROFILE_SCALE_DENOMINATOR);
    }

    private static float smoothstep(float value) {
        float clamped = Math.max(0.0F, Math.min(1.0F, value));
        return clamped * clamped * (3.0F - 2.0F * clamped);
    }
}
