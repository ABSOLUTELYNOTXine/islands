# Project status

## Target

- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge lowcodefml data/resource-pack mod

## Atoll port

- The donor source is `ABSOLUTELYNOTXine/islands/main/atoll.jar`.
- Ten configured features and eleven placed features are ported into the `islands` namespace.
- Feature disk radii, heights, placement counts, filters, water-depth rules and vegetation selectors are retained.
- Eleven custom ocean, lagoon and reef biome files use 1.21.1 vanilla biome data as their base.
- Donor Atoll does not include custom world presets, noise settings or an island-mask density function.

## Seabed generator profile

The previous broad noise scales were incorrect and could make the raised terrain cover far more than the requested area. They have been replaced with a project-authored block-scale profile:

- Main raised platform target: approximately 100×100 blocks.
- Irregular transition around the platform: total raised footprint targeted at approximately 150×150 blocks.
- Main shape: cubic spline driven by a two-dimensional noise field at block scale. The spline creates a raised central shelf and gradually fades toward the surrounding seabed.
- Edge variation: the same field is sampled at a smaller scale to break up the transition.
- Small surface variation: progressively weaker noise octaves produce occasional uneven 2–3-block changes instead of regular one-block terraces.
- Approximate surrounding seabed level: Y=32; the raised shelf can approach the waterline at Y=63.
- Underwater canyon carvers are removed from all custom ocean biomes.

The horizontal dimensions are tuned noise-profile targets rather than a hard geometric boundary. A fresh in-game test is needed to verify the 150×150 maximum in actual terrain.

## Verification

Static validation checks Minecraft 1.21.1 metadata, data pack format 48, feature counts, registry references, profile noise scales, all three world presets and the absence of underwater canyon carvers.

GitHub Actions packages the JAR using Java 21 on `windows-2022`.

**Still required:** launch a fresh Basic, Tropical and Tiki world in NeoForge 1.21.1 and inspect the platform footprint, irregular seabed transition, island generation, biome transitions and underwater placement.
