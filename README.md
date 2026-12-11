# Islands — NeoForge 1.21.1

A data-only NeoForge mod based on the supplied **Atoll 1.21.1** JAR. It adds three ocean-only world presets to the world-type selector. The Nether and End use their vanilla generators.

## World types

- **Basic** — cold, temperate and tropical ocean regions, including deep-ocean variants.
- **Tropical** — exactly `islands:lukewarm_ocean` and `islands:warm_ocean`.
- **Tiki** — exactly `islands:tiki_lagoon` and `islands:tiki_reef`, with closer-spaced island groups and tropical jungle vegetation in Tiki Lagoon.

## Terrain shape

Tiki uses a tighter two-scale layout so islands appear as groups rather than isolated landmasses:
1. The archipelago mask uses **firstOctave = -6**, bringing group centres closer together.
2. The local island mask uses **firstOctave = -5**, creating several distinct island shapes within each group.

The underwater shelf keeps a mostly smooth broad rise with **two occasional 0.3-density steps**. Each step is about **3 blocks** high, but they occur only at selected parts of the group mask, not at every height interval. Maximum shelf uplift remains about **24 blocks**.

Tiki beaches extend a little farther inland: the sand-to-grass cutoff is raised by **3 blocks**, while dirt remains beneath dry land. Tiki Lagoon also uses a jungle-green grass/foliage palette and jungle trees/ground cover instead of the inherited savanna vegetation. This removes the stray acacia-tree source from the lagoon while keeping the remaining warm-ocean water vegetation.

All three presets use proper land surface layers: **grass inland, dirt beneath the surface, and sand on beaches and underwater seabeds**. This replaces the old sand-only surface rule, which left exposed islands without soil and prevented normal vegetation from taking hold. The shapes remain intentionally simplified for Minecraft rather than photorealistic.

Both terrain contributions are part of the same 3D density field and are applied at every height. Island land therefore remains physically connected through the submerged rise to the original ocean floor; it is not a floating island or a detached structure.

The supplied Atoll configured/placed features are retained for the presets that use them, moved into the `islands` namespace, and its edited ocean biome definitions are copied into `data/islands/worldgen/biome`. Tiki no longer runs legacy Lukewarm/Warm island-patch features; its landforms come from the dedicated Tiki density terrain. The underwater canyon carver is disabled across all Islands ocean biomes, while cave carvers remain enabled. Vanilla biome files are not replaced globally.

Tiki Lagoon's inherited savanna vegetation is explicitly replaced: `minecraft:trees_savanna` and `minecraft:patch_grass_savanna` are not used there; `minecraft:trees_jungle` and `minecraft:patch_grass_jungle` are used instead. The lagoon's grass tint is jungle green (`0x59C93C`), and its foliage tint is `0x30BB0B`. Both Tiki biomes keep a consistent relative order for shared features: `islands:vegetation_tiki` precedes `minecraft:patch_grass_jungle`, avoiding a Minecraft `FeatureSorter` cycle during chunk decoration.

Random-selector vegetation embeds the grass and melon patches as inline placed features. Their inner `feature` fields point to the vanilla configured features, and their placement rules retain the original counts, rarity and heightmaps while omitting only the redundant nested `minecraft:biome` filter. Each selector is already scoped by its parent biome's feature list. This avoids adding extra registry entries or crossing configured/placed-feature registry types.

## Target

- Minecraft Java Edition 1.21.1
- NeoForge 21.1.x
- Java 21
- LowCodeFML / data-only mod, no Java entrypoint required

## Build

GitHub Actions runs `tools/validate_worldgen.py`, builds with Gradle, and uploads the JAR as the `Islands-NeoForge-1.21.1` workflow artifact.

Local build:

```bash
./gradlew clean build
```

The baseline resource pack is in `resources/worldgen-resources.tar.gz`. The small `resources/worldgen-overrides.tar.gz` archive replaces the two Tiki biomes, Tiki noise-mask and Tiki noise-settings resources. Gradle expands the baseline first and then applies the overrides into the final JAR.

## Provenance and compatibility notes

- Original source: user-supplied `atoll.jar` (Minecraft 1.21.1 data resources).
- `pack_format` is 48 for Minecraft 1.21.1.
- `META-INF/neoforge.mods.toml` uses NeoForge's documented `lowcodefml` loader for data-only mods.
- This branch is for NeoForge 1.21.1 only. It is separate from the Forge 1.20.1 line.

## Validation scope

CI checks JSON syntax, required paths, pack format, world preset biome selections, custom references, Tiki group spacing, the mostly smooth shelf with two occasional block steps, Tiki Lagoon jungle vegetation and tint, the extended sandy beach band, land/soil/sand surface layers, removal of legacy Tiki island patches and canyon carvers across all Islands ocean biomes, vegetation placement, and the two-scale terrain model. It does not replace an in-game world-generation test: island silhouettes, group spacing, occasional ledges, beach width, shoreline slope, and island-to-seafloor continuity still need visual inspection in a newly generated 1.21.1 world.
