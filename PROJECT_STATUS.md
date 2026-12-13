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

Custom `islands:` ocean biome copies preserve the original Atoll biome data and feature chains, set `carvers.air` to an empty list and do not include any post-generation terrain overlay.

## Terrain: recovered island density profile, strongly reduced scale

All three presets use `islands:ocean_overworld` as the active terrain settings. Its custom `continents` function clamps continentalness to `-0.205..-0.155`, replacing vanilla continentalness so large vanilla continents are not mixed into the island terrain.

The original `continents → factor/offset → depth → sloped_cheese → final_density` chain is retained. The only terrain-shape change is `continents.json` horizontal `xz_scale: 0.75 → 4.0`. Compared with alpha.3 (`1.0`), the same continentalness noise is sampled four times more frequently, so broad horizontal features should be roughly one quarter as wide. No amplitude, clamp, spline, vertical density or surface parameters are changed. The original amplitude, clamp, spline values, vertical density and surface rules remain untouched.

The experimental Java overlay, periodic 400-block tile, and source-column copying have been removed.

## Test status

Resource validation and a Windows Java build are required. Fresh-world testing is still needed to verify island dimensions, dry-land frequency, ocean spacing, chunk seams, biome transitions and generation performance.

## Caves
Custom ocean biome copies keep biome air carvers disabled.
