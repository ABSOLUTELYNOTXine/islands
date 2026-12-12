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
        double channelHalfWidth,
        long seed,
        DensityFunction layoutNoise,
        DensityFunction shapeNoise,
        DensityFunction detailNoise
) implements DensityFunction {
    private static final long X_SALT = 0x9E3779B97F4A7C15L;
    private static final long Z_SALT = 0xC2B2AE3D27D4EB4FL;
    private static final double TWO_PI = Math.PI * 2.0;
    private static final double SEA_LEVEL = 63.0;
    private static final double PASSAGE_FLOOR = 62.0;

    public static final MapCodec<AtollDensityFunction> MAP_CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            Codec.intRange(280, 400).optionalFieldOf("spacing", 320).forGetter(AtollDensityFunction::spacing),
            Codec.doubleRange(40.0, 50.0).optionalFieldOf("base_radius", 45.0).forGetter(AtollDensityFunction::baseRadius),
            Codec.doubleRange(0.5, 4.0).optionalFieldOf("radius_variation", 1.5).forGetter(AtollDensityFunction::radiusVariation),
            Codec.doubleRange(25.0, 35.0).optionalFieldOf("ring_width", 30.0).forGetter(AtollDensityFunction::ringWidth),
            Codec.doubleRange(0.0, 3.0).optionalFieldOf("ring_width_variation", 1.5).forGetter(AtollDensityFunction::ringWidthVariation),
            Codec.doubleRange(68.0, 88.0).optionalFieldOf("land_height", 76.0).forGetter(AtollDensityFunction::landHeight),
            Codec.doubleRange(56.0, 60.0).optionalFieldOf("lagoon_floor", 58.0).forGetter(AtollDensityFunction::lagoonFloor),
            Codec.doubleRange(0.0, 32.0).optionalFieldOf("ocean_floor", 20.0).forGetter(AtollDensityFunction::oceanFloor),
            Codec.doubleRange(60.0, 90.0).optionalFieldOf("shelf_width", 75.0).forGetter(AtollDensityFunction::shelfWidth),
            Codec.doubleRange(5.0, 10.0).optionalFieldOf("channel_half_width", 7.5).forGetter(AtollDensityFunction::channelHalfWidth),
            Codec.LONG.optionalFieldOf("seed", 913746251L).forGetter(AtollDensityFunction::seed),
            DensityFunction.DIRECT_CODEC.fieldOf("layout_noise").forGetter(AtollDensityFunction::layoutNoise),
            DensityFunction.DIRECT_CODEC.fieldOf("shape_noise").forGetter(AtollDensityFunction::shapeNoise),
            DensityFunction.DIRECT_CODEC.fieldOf("detail_noise").forGetter(AtollDensityFunction::detailNoise)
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
        return visitor.apply(new AtollDensityFunction(
                spacing,
                baseRadius,
                radiusVariation,
                ringWidth,
                ringWidthVariation,
                landHeight,
                lagoonFloor,
                oceanFloor,
                shelfWidth,
                channelHalfWidth,
                seed,
                layoutNoise.mapAll(visitor),
                shapeNoise.mapAll(visitor),
                detailNoise.mapAll(visitor)
        ));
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
        DensityFunction.FunctionContext noiseContext = new DensityFunction.SinglePointContext(blockX, 0, blockZ);
        double shape = clampNoise(shapeNoise.compute(noiseContext));
        double detail = clampNoise(detailNoise.compute(noiseContext));

        double outerRadius = baseRadius
                + centered(random(cell.seed ^ 0x3C6EF372FE94F82BL)) * radiusVariation
                + shape * 1.25
                + detail * 0.6;

        double widthNoise = centered(random(cell.seed ^ 0xA54FF53A5F1D36F1L));
        double localRingWidth = ringWidth + widthNoise * ringWidthVariation;
        double innerEdge = outerRadius - localRingWidth + shape * 0.5 + detail * 0.25;

        double shoreWidth = Math.max(4.0, localRingWidth * 0.16);
        double lagoonSurface = lagoonFloor + detail * 0.20;
        double landSurface = landHeight + shape * 0.9 + detail * 0.3;

        double innerTransition = smoothstep(innerEdge - shoreWidth, innerEdge + shoreWidth, distance);
        double outerTransition = smoothstep(outerRadius - shoreWidth, outerRadius + shoreWidth, distance);
        double shelfTransition = smoothstep(outerRadius + 3.0, outerRadius + shelfWidth, distance);

        double shelfSurface = lerp(lagoonSurface, oceanFloor, shelfTransition);
        double firstLedge = smoothstep(outerRadius + shelfWidth * 0.16, outerRadius + shelfWidth * 0.34, distance) * 0.75;
        double secondLedge = smoothstep(outerRadius + shelfWidth * 0.56, outerRadius + shelfWidth * 0.80, distance) * 0.60;
        shelfSurface -= firstLedge + secondLedge;

        double surface = lerp(lagoonSurface, landSurface, innerTransition);
        surface = lerp(surface, shelfSurface, outerTransition);

        double channelMask = channelMask(dx, dz, distance, innerEdge, shoreWidth, cell.seed, shape, detail);
        if (channelMask > 0.0) {
            double sandbarMask = channelSandbarMask(dx, dz, innerEdge, shoreWidth, cell.seed, shape, detail);
            double passageFloor = PASSAGE_FLOOR + sandbarMask * 1.0;
            double passageExit = smoothstep(outerRadius - 2.0, outerRadius + 22.0, distance);
            double channelSurface = lerp(passageFloor, shelfSurface, passageExit);
            surface = lerp(surface, channelSurface, channelMask);
        }

        return surface;
    }

    private double channelMask(double dx, double dz, double distance, double innerEdge, double shoreWidth, long cellSeed, double shape, double detail) {
        double exitAngle = random(cellSeed ^ 0x13198A2E03707344L) * TWO_PI;
        boolean hasOppositeExit = random(cellSeed ^ 0xA4093822299F31D0L) < 0.78;
        double oppositeSkew = (random(cellSeed ^ 0x082EFA98EC4E6C89L) - 0.5) * 0.12;
        double phase = random(cellSeed ^ 0x452821E638D01377L) * TWO_PI;
        double widthJitter = centered(random(cellSeed ^ 0xBE5466CF34E90C6CL)) * 2.5;
        double startRadius = innerEdge - shoreWidth;
        if (distance < startRadius) {
            return 0.0;
        }

        double firstHalfWidth = Math.max(5.0, Math.min(10.0, channelHalfWidth + widthJitter));
        double mask = channelRayMask(dx, dz, exitAngle, phase, firstHalfWidth, startRadius, shape, detail);
        if (hasOppositeExit) {
            double secondHalfWidth = Math.max(5.0, Math.min(10.0, channelHalfWidth - widthJitter));
            mask = Math.max(mask, channelRayMask(dx, dz, exitAngle + Math.PI + oppositeSkew, phase + 1.7, secondHalfWidth, startRadius, shape, detail));
        }
        return mask;
    }

    private double channelRayMask(double dx, double dz, double angle, double phase, double halfWidth, double startRadius, double shape, double detail) {
        double cos = Math.cos(angle);
        double sin = Math.sin(angle);
        double along = dx * cos + dz * sin;
        if (along < startRadius) {
            return 0.0;
        }

        double centerline = Math.sin(along * 0.035 + phase) * 1.2 + shape * 0.35 + detail * 0.2;
        double crossTrack = Math.abs(-dx * sin + dz * cos - centerline);
        double corridor = 1.0 - smoothstep(halfWidth, halfWidth + 2.0, crossTrack);
        return corridor * smoothstep(startRadius, startRadius + 3.0, along);
    }

    private double channelSandbarMask(double dx, double dz, double innerEdge, double shoreWidth, long cellSeed, double shape, double detail) {
        double exitAngle = random(cellSeed ^ 0x13198A2E03707344L) * TWO_PI;
        boolean hasOppositeExit = random(cellSeed ^ 0xA4093822299F31D0L) < 0.78;
        double oppositeSkew = (random(cellSeed ^ 0x082EFA98EC4E6C89L) - 0.5) * 0.12;
        double phase = random(cellSeed ^ 0x452821E638D01377L) * TWO_PI;
        double widthJitter = centered(random(cellSeed ^ 0xBE5466CF34E90C6CL)) * 2.5;
        double startRadius = innerEdge - shoreWidth;

        double firstHalfWidth = Math.max(5.0, Math.min(10.0, channelHalfWidth + widthJitter));
        double mask = channelSandbarRayMask(dx, dz, exitAngle, phase, firstHalfWidth, startRadius, cellSeed, 0L);
        if (hasOppositeExit) {
            double secondHalfWidth = Math.max(5.0, Math.min(10.0, channelHalfWidth - widthJitter));
            mask = Math.max(mask, channelSandbarRayMask(dx, dz, exitAngle + Math.PI + oppositeSkew, phase + 1.7, secondHalfWidth, startRadius, cellSeed, 1L));
        }
        return mask;
    }

    private double channelSandbarRayMask(double dx, double dz, double angle, double phase, double halfWidth, double startRadius, long cellSeed, long route) {
        double cos = Math.cos(angle);
        double sin = Math.sin(angle);
        double along = dx * cos + dz * sin;
        if (along < startRadius + 4.0) {
            return 0.0;
        }

        double centerline = Math.sin(along * 0.035 + phase) * 1.2;
        double crossTrack = -dx * sin + dz * cos - centerline;
        long segment = (long) Math.floor((along - startRadius - 5.0) / 13.0);
        double mask = 0.0;

        for (long index = segment - 1L; index <= segment + 1L; index++) {
            long key = mix64(cellSeed ^ (index * 0x9E3779B97F4A7C15L) ^ (route * 0xC2B2AE3D27D4EB4FL));
            if (random(key ^ 0x94D049BB133111EBL) > 0.28) {
                continue;
            }

            double barAlong = startRadius + 5.0 + index * 13.0 + random(key ^ 0xD6E8FEB86659FD93L) * 5.0;
            double barOffset = centered(random(key ^ 0xA5A3564E27F8862BL)) * halfWidth * 0.55;
            double alongRadius = 1.0 + random(key ^ 0x3C6EF372FE94F82BL) * 0.8;
            double crossRadius = 0.8 + random(key ^ 0x082EFA98EC4E6C89L) * 0.8;
            double alongDistance = (along - barAlong) / alongRadius;
            double crossDistance = (crossTrack - barOffset) / crossRadius;
            double ellipseDistance = alongDistance * alongDistance + crossDistance * crossDistance;
            mask = Math.max(mask, 1.0 - smoothstep(0.45, 1.30, ellipseDistance));
        }

        return mask;
    }

    private AtollCell nearestCell(int x, int z) {
        long cellX = Math.floorDiv((long) x, spacing);
        long cellZ = Math.floorDiv((long) z, spacing);
        long closestGridX = 0L;
        long closestGridZ = 0L;
        long closestKey = 0L;
        double closestDistance = Double.POSITIVE_INFINITY;
        double jitter = spacing * 0.08;

        for (long gx = cellX - 1; gx <= cellX + 1; gx++) {
            for (long gz = cellZ - 1; gz <= cellZ + 1; gz++) {
                long key = mix64(seed ^ (gx * X_SALT) ^ (gz * Z_SALT));
                double candidateX = gx * (double) spacing + (random(key ^ 0xD6E8FEB86659FD93L) - 0.5) * jitter;
                double candidateZ = gz * (double) spacing + (random(key ^ 0xA5A3564E27F8862BL) - 0.5) * jitter;
                double ox = x - candidateX;
                double oz = z - candidateZ;
                double distance = ox * ox + oz * oz;
                if (distance < closestDistance) {
                    closestDistance = distance;
                    closestGridX = gx;
                    closestGridZ = gz;
                    closestKey = key;
                }
            }
        }

        int sampleX = (int) (closestGridX * (long) spacing + spacing * 0.371);
        int sampleZ = (int) (closestGridZ * (long) spacing + spacing * 0.619);
        double layoutValue = layoutNoise.compute(new DensityFunction.SinglePointContext(sampleX, 0, sampleZ));
        long cellSeed = mix64(closestKey ^ Double.doubleToLongBits(layoutValue));
        double centerX = closestGridX * (double) spacing + (random(cellSeed ^ 0xD6E8FEB86659FD93L) - 0.5) * jitter;
        double centerZ = closestGridZ * (double) spacing + (random(cellSeed ^ 0xA5A3564E27F8862BL) - 0.5) * jitter;
        return new AtollCell(centerX, centerZ, cellSeed);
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

    private static double clampNoise(double value) {
        return Math.max(-1.0, Math.min(1.0, value));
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
