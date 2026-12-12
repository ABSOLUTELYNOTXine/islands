package io.github.absolutelynotxine.islands;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.util.KeyDispatchDataCodec;
import net.minecraft.world.level.levelgen.DensityFunction;

public record AtollContinentsFunction(DensityFunction atoll) implements DensityFunction {
    public static final MapCodec<AtollContinentsFunction> MAP_CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            DensityFunction.DIRECT_CODEC.fieldOf("atoll").forGetter(AtollContinentsFunction::atoll)
    ).apply(instance, AtollContinentsFunction::new));

    public static final KeyDispatchDataCodec<AtollContinentsFunction> CODEC = KeyDispatchDataCodec.of(MAP_CODEC);

    @Override
    public double compute(FunctionContext context) {
        double value = atoll.compute(new SinglePointContext(context.blockX(), 30, context.blockZ()));
        return Math.max(-1.0, Math.min(1.0, value / 6.0));
    }

    @Override
    public void fillArray(double[] values, ContextProvider contextProvider) {
        for (int i = 0; i < values.length; i++) {
            values[i] = compute(contextProvider.forIndex(i));
        }
    }

    @Override
    public DensityFunction mapAll(Visitor visitor) {
        return visitor.apply(new AtollContinentsFunction(atoll.mapAll(visitor)));
    }

    @Override
    public double minValue() {
        return -1.0;
    }

    @Override
    public double maxValue() {
        return 1.0;
    }

    @Override
    public KeyDispatchDataCodec<? extends DensityFunction> codec() {
        return CODEC;
    }
}
