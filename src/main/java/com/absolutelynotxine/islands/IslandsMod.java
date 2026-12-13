package com.absolutelynotxine.islands;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import com.absolutelynotxine.islands.worldgen.LegacyIslandOverlayFeature;

@Mod(IslandsMod.MOD_ID)
public final class IslandsMod {
    public static final String MOD_ID = "islands";

    public static final DeferredRegister<Feature<?>> FEATURES =
            DeferredRegister.create(BuiltInRegistries.FEATURE, MOD_ID);

    public static final DeferredHolder<Feature<?>, Feature<NoneFeatureConfiguration>> LEGACY_ISLAND_OVERLAY =
            FEATURES.register("legacy_island_overlay",
                    () -> new LegacyIslandOverlayFeature(NoneFeatureConfiguration.CODEC));

    public IslandsMod(IEventBus modEventBus) {
        FEATURES.register(modEventBus);
    }
}
