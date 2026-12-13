# Project status

## Target
- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge ModDevGradle

## Original Atoll donor
Copied byte-for-byte from `atoll.jar`:
- 10 configured features and 11 placed features.
- All 9 original Minecraft ocean biome definitions.
- Original `pack.mcmeta`.

## Presets
- Basic: all 9 ocean biomes.
- Tropical: deep lukewarm, lukewarm and warm ocean.
- Tiki: warm ocean only.

Custom `islands:` ocean biome copies preserve original Atoll decoration data except for the explicit exclusions: `carvers.air` and `carvers.liquid` are empty, and lava lake/spring features are removed.

## Terrain: original 1.0.9 profile with rare group placement

The original 1.0.9 local island-form noise is restored unchanged: `xz_scale: 0.75`, offset `-0.18`, amplitude `0.025`, and clamp `-0.205..-0.155`. The other original density functions remain byte-identical to their recovered Git blobs.

A separate `archipelago_presence` density function gates how frequently the groups appear. It samples the continentalness field at a broader `xz_scale: 0.25`, with a smooth active range from `0.55` to `0.80`. It blends the original profile back to the deep-ocean baseline outside selected broad regions. This changes group occurrence, not the local island-form noise scale.

The alpha.3/alpha.4 high-frequency experiments are discarded. There is no Java overlay, periodic 400-block tile, source-column copy, or vanilla-continent overlay.

## Disabled generation

- Cold and warm underwater ruin tags are restricted to the original vanilla ocean biome IDs; none of the custom `islands:` biomes are eligible.
- Both air and liquid carvers are disabled for every custom ocean biome, so cave and canyon carvers cannot run.
- The final-density function is the cave-free terrain formula; vanilla cave entrances, cheese/spaghetti caves, pillars and noodle caves are not connected.
- Surface/underground lava lake features and lava springs are removed; aquifer lava density is constant zero.

## Test status

Resource validation and a Windows Java build are required. Fresh-world testing remains necessary to judge the actual number and spacing of groups and confirm that the individual islands retain the 1.0.9 shape.

## Caves
Custom ocean biome copies keep biome air carvers disabled.
