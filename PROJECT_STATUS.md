# Project status

## Target

- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge lowcodefml data/resource-pack mod

## Tiki terrain correction

The previous Tiki density profile used a high-frequency noise at `xz_scale: 0.06` and raised the seabed over a broad range of noise values. This produced an oversized underwater shelf with narrow peaks.

The revised Tiki profile:

- Uses `islands:tiki_islands` at `xz_scale: 0.012`, with weaker detail octaves.
- Keeps the surrounding seabed at its deep-ocean baseline through most of the noise range.
- Starts the uneven rise near the upper part of the island mask, then transitions into the island surface.
- Has no independent rare-large-island layer.
- Uses the terrain mask itself for island rarity; the previous 1-in-8 placed-feature filter has been removed.

This Tiki terrain profile is authored for this project. The original Atoll JAR contains no noise settings, density functions, noise definitions or world presets, so its terrain shape cannot be copied from that archive.

## Tiki Atoll feature compatibility

- Original Atoll grass disk geometry is preserved: radius 4–8, half-height 2.
- Original count and placement chain are preserved: 50 attempts, in-square, ocean-floor heightmap, Y offset, Y=65–76 and biome check.
- A Tiki-specific configured-feature copy removes only `minecraft:white_terracotta` from the original target list.
- The Tiki placed-feature predicate accepts sand only; no white-terracotta or terracotta island feature is used in Tiki.
- Original tropical vegetation selector remains in use.

## Other generation

- Basic and Tropical retain their existing island masks and rare-large-island layers.
- All eleven custom biomes have empty air-carver lists.
- The three terrain density functions do not reference vanilla cave/canyon density functions.

## Atoll source facts

Donor: `ABSOLUTELYNOTXine/islands/main/atoll.jar`

- 10 configured features and 11 placed features.
- 9 ocean biome definitions.
- No Java classes, noise settings, density functions, noise definitions or world presets.
- Atoll features transform eligible pre-existing ocean-floor terrain; they do not create the base terrain from nothing.

A successful CI build verifies static resources and packaging. A fresh in-game Tiki world is required to confirm the final shape and frequency.
