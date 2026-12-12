package io.github.absolutelynotxine.islands;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.levelgen.DensityFunction;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.registries.DeferredRegister;

@Mod(IslandsMod.MOD_ID)
public final class IslandsMod {
    public static final String MOD_ID = "islands";
    private static final DeferredRegister<MapCodec<? extends DensityFunction>> DENSITY_FUNCTION_TYPES =
            DeferredRegister.create(BuiltInRegistries.DENSITY_FUNCTION_TYPE, MOD_ID);

    static {
        DENSITY_FUNCTION_TYPES.register("atoll_surface", () -> AtollDensityFunction.CODEC.codec());
        DENSITY_FUNCTION_TYPES.register("atoll_continents", () -> AtollContinentsFunction.CODEC.codec());
    }

    public IslandsMod(IEventBus modEventBus) {
        DENSITY_FUNCTION_TYPES.register(modEventBus);
    }
}
