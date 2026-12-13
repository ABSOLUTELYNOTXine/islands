# Project status

## Target
- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- Java mod built with ModDevGradle

## Original Atoll donor
Copied byte-for-byte from `atoll.jar`:
- 10 configured features and 11 placed features.
- All 9 original Minecraft ocean biome definitions.
- Original `pack.mcmeta`.

## Presets
- Basic: all 9 ocean biomes.
- Tropical: deep lukewarm, lukewarm and warm ocean.
- Tiki: warm ocean only.

The custom `islands:` ocean biome copies preserve the original Atoll biome data and feature chains, set `carvers.air` to an empty list, and add the island feature to the first generation stage.

## Terrain architecture: experimental 1.1.3-alpha.2

The active world preset for all three world types continues to use vanilla `minecraft:overworld` noise settings. Vanilla ocean terrain and its seabed generate first.

The exact eight-file terrain profile from Islands 1.0.9 is retained byte-for-byte. The feature samples its terrain surface height through the old profile's `NoiseBasedChunkGenerator.getBaseHeight()`. It does not call `getBaseColumn()`, create a `NoiseColumn`, or copy source block states.

The calculated height is converted into new terrain above the existing vanilla ocean floor. The new volume is generated with stone, dirt, and sand or grass surface blocks.

The old profile repeats every 400 blocks in X and Z. Coordinates are wrapped into 400-block tiles, the local profile coordinates are scaled by 4/3 to reduce the horizontal pattern size by approximately 25%, and the outer 48 blocks of each tile smoothly fade back to the vanilla seabed.

## Test status

The implementation is a prototype. Resource validation and a successful Java build are required, but in-game tests are still needed for island shape, dry-land frequency, group appearance, edge transitions, chunk seams, biome transitions, and world-generation performance.

The active terrain profile is deliberately not merged into `main` until these checks pass.

## Caves

Custom ocean biome copies keep biome air carvers disabled. Vanilla Overworld noise-based cave generation remains part of the active terrain generator.
