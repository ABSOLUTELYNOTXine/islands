package io.github.absolutelynotxine.islands;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.util.KeyDispatchDataCodec;
import net.minecraft.world.level.levelgen.DensityFunction;

public record AtollDensityFunction(
        int spacing,
        double baseRadius,
        double radiusVariation,
        double ringWidth,
        double ringWidthVariation,
        double landHeight,
        double lagoonFloor,
        double oceanFloor,
        double shelfWidth,
        double channelWidth,
        long seed
) implements DensityFunction {
    private static final long X_SALT = 0x9E3779B97F4A7C15L;
    private static final long Z_SALT = 0xC2B2AE3D27D4EB4FL;
    private static final double TWO_PI = Math.PI * 2.0;

    public static final MapCodec<AtollDensityFunction> MAP_CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            Codec.intRange(1024, 4096).optionalFieldOf("spacing", 1408).forGetter(AtollDensityFunction::spacing),
            Codec.doubleRange(160.0, 320.0).optionalFieldOf("base_radius", 218.0).forGetter(AtollDensityFunction::baseRadius),
            Codec.doubleRange(4.0, 48.0).optionalFieldOf("radius_variation", 26.0).forGetter(AtollDensityFunction::radiusVariation),
            Codec.doubleRange(48.0, 112.0).optionalFieldOf("ring_width", 74.0).forGetter(AtollDensityFunction::ringWidth),
            Codec.doubleRange(2.0, 20.0).optionalFieldOf("ring_width_variation", 12.0).forGetter(AtollDensityFunction::ringWidthVariation),
            Codec.doubleRange(68.0, 88.0).optionalFieldOf("land_height", 76.0).forGetter(AtollDensityFunction::landHeight),
            Codec.doubleRange(56.0, 60.0).optionalFieldOf("lagoon_floor", 58.0).forGetter(AtollDensityFunction::lagoonFloor),
            Codec.doubleRange(-48.0, -8.0).optionalFieldOf("ocean_floor", -34.0).forGetter(AtollDensityFunction::oceanFloor),
            Codec.doubleRange(180.0, 420.0).optionalFieldOf("shelf_width", 280.0).forGetter(AtollDensityFunction::shelfWidth),
            Codec.doubleRange(12.0, 36.0).optionalFieldOf("channel_width", 19.0).forGetter(AtollDensityFunction::channelWidth),
            Codec.LONG.optionalFieldOf("seed", 913746251L).forGetter(AtollDensityFunction::seed)
    ).apply(instance, AtollDensityFunction::new));

    public static final KeyDispatchDataCodec<AtollDensityFunction> CODEC = KeyDispatchDataCodec.of(MAP_CODEC);

    @Override
    public double compute(FunctionContext context) {
        double surface = surfaceHeight(context.blockX(), context.blockZ());
        return (surface - context.blockY()) * 0.125;
    }

    @Override
    public void fillArray(double[] values, ContextProvider contextProvider) {
        for (int i = 0; i < values.length; i++) {
            values[i] = compute(contextProvider.forIndex(i));
        }
    }

    @Override
    public DensityFunction mapAll(Visitor visitor) {
        return this;
    }

    @Override
    public double minValue() {
        return -48.0;
    }

    @Override
    public double maxValue() {
        return 20.0;
    }

    @Override
    public KeyDispatchDataCodec<? extends DensityFunction> codec() {
        return CODEC;
    }

    private double surfaceHeight(int blockX, int blockZ) {
        AtollCell cell = nearestCell(blockX, blockZ);
        double dx = blockX - cell.centerX;
        double dz = blockZ - cell.centerZ;
        double distance = Math.hypot(dx, dz);
        long cellSeed = cell.seed;

        double coarseEdge = centered(valueNoise(dx * 0.010, dz * 0.010, cellSeed ^ 0x6A09E667F3BCC909L));
        double fineEdge = centered(valueNoise(dx * 0.031, dz * 0.031, cellSeed ^ 0xBB67AE8584CAA73BL));
        double outerRadius = baseRadius
                + centered(random(cellSeed ^ 0x3C6EF372FE94F82BL)) * radiusVariation
                + coarseEdge * 10.0
                + fineEdge * 4.0;

        double widthNoise = centered(random(cellSeed ^ 0xA54FF53A5F1D36F1L));
        double localRingWidth = ringWidth + widthNoise * ringWidthVariation;
        double innerEdgeNoise = centered(valueNoise(dx * 0.013, dz * 0.013, cellSeed ^ 0x510E527FADE682D1L));
        double innerEdge = outerRadius - localRingWidth + innerEdgeNoise * 5.0;

        double shoreWidth = Math.max(10.0, localRingWidth * 0.18);
        double lagoonVariation = centered(valueNoise(dx * 0.008, dz * 0.008, cellSeed ^ 0x1F83D9ABFB41BD6BL));
        double lagoonSurface = lagoonFloor + lagoonVariation * 0.45;

        double landVariation = centered(valueNoise(dx * 0.016, dz * 0.016, cellSeed ^ 0x5BE0CD19137E2179L)) * 1.7
                + centered(valueNoise(dx * 0.052, dz * 0.052, cellSeed ^ 0x243F6A8885A308D3L)) * 0.7;
        double landSurface = landHeight + landVariation;

        double innerTransition = smoothstep(innerEdge - shoreWidth, innerEdge + shoreWidth, distance);
        double outerTransition = smoothstep(outerRadius - shoreWidth, outerRadius + shoreWidth, distance);
        double shelfTransition = smoothstep(outerRadius + 4.0, outerRadius + shelfWidth, distance);

        double shelfSurface = lerp(lagoonSurface, oceanFloor, shelfTransition);
        double firstLedge = smoothstep(outerRadius + shelfWidth * 0.18, outerRadius + shelfWidth * 0.27, distance) * 0.9;
        double secondLedge = smoothstep(outerRadius + shelfWidth * 0.54, outerRadius + shelfWidth * 0.66, distance) * 0.7;
        shelfSurface -= firstLedge + secondLedge;

        double surface = lerp(lagoonSurface, landSurface, innerTransition);
        surface = lerp(surface, shelfSurface, outerTransition);

        double channelMask = channelMask(dx, dz, distance, innerEdge, outerRadius, shoreWidth, cellSeed);
        if (channelMask > 0.0) {
            double channelTransition = smoothstep(innerEdge - shoreWidth, outerRadius + shelfWidth * 0.80, distance);
            double channelSurface = lerp(lagoonSurface, oceanFloor, channelTransition);
            surface = lerp(surface, channelSurface, channelMask);
        }

        return surface;
    }

    private double channelMask(double dx, double dz, double distance, double innerEdge, double outerRadius, double shoreWidth, long cellSeed) {
        double exitAngle = random(cellSeed ^ 0x13198A2E03707344L) * TWO_PI;
        boolean hasOppositeExit = random(cellSeed ^ 0xA4093822299F31D0L) < 0.78;
        double oppositeSkew = (random(cellSeed ^ 0x082EFA98EC4E6C89L) - 0.5) * 0.12;
        double phase = random(cellSeed ^ 0x452821E638D01377L) * TWO_PI;
        double widthJitter = random(cellSeed ^ 0xBE5466CF34E90C6CL) * 5.0 - 2.5;
        double startRadius = innerEdge - shoreWidth;
        if (distance < startRadius) {
            return 0.0;
        }

        double mask = channelRayMask(dx, dz, exitAngle, phase, channelWidth + widthJitter, startRadius);
        if (hasOppositeExit) {
            mask = Math.max(mask, channelRayMask(dx, dz, exitAngle + Math.PI + oppositeSkew, phase + 1.7, channelWidth - widthJitter, startRadius));
        }
        return mask;
    }

    private double channelRayMask(double dx, double dz, double angle, double phase, double halfWidth, double startRadius) {
        double cos = Math.cos(angle);
        double sin = Math.sin(angle);
        double along = dx * cos + dz * sin;
        if (along < startRadius) {
            return 0.0;
        }

        double centerline = Math.sin(along * 0.014 + phase) * 3.0
                + centered(valueNoise(along * 0.012, phase * 1.7, seed ^ 0x9E3779B97F4A7C15L)) * 2.0;
        double crossTrack = Math.abs(-dx * sin + dz * cos - centerline);
        double corridor = 1.0 - smoothstep(halfWidth, halfWidth + 8.0, crossTrack);
        return corridor * smoothstep(startRadius, startRadius + 5.0, along);
    }

    private AtollCell nearestCell(int x, int z) {
        long cellX = Math.floorDiv((long) x, spacing);
        long cellZ = Math.floorDiv((long) z, spacing);
        AtollCell closest = null;
        double closestDistance = Double.POSITIVE_INFINITY;

        for (long gx = cellX - 1; gx <= cellX + 1; gx++) {
            for (long gz = cellZ - 1; gz <= cellZ + 1; gz++) {
                long key = mix64(seed ^ (gx * X_SALT) ^ (gz * Z_SALT));
                double jitter = spacing * 0.08;
                double centerX = gx * (double) spacing + (random(key ^ 0xD6E8FEB86659FD93L) - 0.5) * jitter;
                double centerZ = gz * (double) spacing + (random(key ^ 0xA5A3564E27F8862BL) - 0.5) * jitter;
                double ox = x - centerX;
                double oz = z - centerZ;
                double distance = ox * ox + oz * oz;
                if (distance < closestDistance) {
                    closestDistance = distance;
                    closest = new AtollCell(centerX, centerZ, key);
                }
            }
        }

        return closest;
    }

    private static double valueNoise(double x, double z, long key) {
        long x0 = (long) Math.floor(x);
        long z0 = (long) Math.floor(z);
        double fx = fade(x - x0);
        double fz = fade(z - z0);

        double a = random(mix64(key ^ (x0 * X_SALT) ^ (z0 * Z_SALT)));
        double b = random(mix64(key ^ ((x0 + 1L) * X_SALT) ^ (z0 * Z_SALT)));
        double c = random(mix64(key ^ (x0 * X_SALT) ^ ((z0 + 1L) * Z_SALT)));
        double d = random(mix64(key ^ ((x0 + 1L) * X_SALT) ^ ((z0 + 1L) * Z_SALT)));

        return lerp(lerp(a, b, fx), lerp(c, d, fx), fz);
    }

    private static double random(long value) {
        return (mix64(value) >>> 11) * 0x1.0p-53;
    }

    private static long mix64(long value) {
        long z = value;
        z = (z ^ (z >>> 30)) * 0xBF58476D1CE4E5B9L;
        z = (z ^ (z >>> 27)) * 0x94D049BB133111EBL;
        return z ^ (z >>> 31);
    }

    private static double centered(double value) {
        return value * 2.0 - 1.0;
    }

    private static double fade(double value) {
        return value * value * (3.0 - 2.0 * value);
    }

    private static double smoothstep(double edge0, double edge1, double value) {
        double t = Math.max(0.0, Math.min(1.0, (value - edge0) / (edge1 - edge0)));
        return t * t * (3.0 - 2.0 * t);
    }

    private static double lerp(double from, double to, double amount) {
        return from + (to - from) * amount;
    }

    private record AtollCell(double centerX, double centerZ, long seed) {
    }
}
