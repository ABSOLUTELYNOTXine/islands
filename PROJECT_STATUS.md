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

The custom `islands:` ocean biome copies preserve the original Atoll biome data and feature chains, set `carvers.air` to an empty list, and add the overlay to the first feature stage.

## Terrain architecture: experimental 1.1.3-alpha.1

The active world preset for all three world types continues to use vanilla `minecraft:overworld` noise settings. Vanilla terrain generation runs normally; the project does not replace the active terrain generator, suppress vanilla continentalness, or apply a custom ocean density router to the world.

The exact eight-file terrain profile from Islands 1.0.9 is retained as a reference generator only. Its files are validated against their original Git blob IDs. They are not selected as the active world terrain setting.

A Java `legacy_island_overlay` feature runs during `raw_generation`, after the base terrain exists. It samples the 1.0.9 reference profile and copies only solid terrain above the existing vanilla ocean floor into water columns. Existing solid vanilla terrain is left untouched. Original Atoll biome-decoration features run in their normal later stages.

## Test status
The overlay code and data resources are a prototype. A Java build and resource validation are required before testing. Even after CI succeeds, in-game tests are still required for island shape, dry land frequency, groups, chunk seams, biome transitions, and generation performance.

The active terrain profile is deliberately not merged into `main` until these checks pass.

## Caves
Custom ocean biome copies keep biome air carvers disabled. Vanilla Overworld noise-based cave generation remains part of the active terrain generator.
