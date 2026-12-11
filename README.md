# Islands — NeoForge 1.21.1

A data-only NeoForge mod based on the supplied **Atoll 1.21.1** JAR. It adds three ocean-only world presets to the world-type selector. The Nether and End use their vanilla generators.

## World types

- **Basic** — cold, temperate and tropical ocean regions, including deep-ocean variants.
- **Tropical** — exactly `islands:lukewarm_ocean` and `islands:warm_ocean`.
- **Tiki** — exactly `islands:tiki_lagoon` and `islands:tiki_reef`, with a closer-spaced archipelago layout and a dedicated tropical vegetation profile.

## Terrain shape

Tiki uses a tighter two-scale layout so the islands form connected, readable groups instead of a few oversized landmasses:

1. The archipelago mask uses **firstOctave = -7**, bringing group centres closer together than the previous -9 setting.
2. The local island mask uses **firstOctave = -6**, giving each group several distinct island shapes instead of one enormous island footprint.

The underwater shelf is deliberately **Minecraft-stepped**, not smooth or geological. Its maximum uplift remains about **24 blocks**, split into nine density levels. Each level changes the predicted seabed height by roughly **3 blocks**, creating clear ledges and drops while nearby islands still share shallow water. Distant group gaps remain deeper.

All three presets now use proper land surface layers: **grass inland, dirt beneath the surface, and sand on beaches and underwater seabeds**. This replaces the old sand-only surface rule, which left exposed islands without soil and prevented normal vegetation from taking hold. The shapes remain intentionally simplified for Minecraft rather than photorealistic.

Both terrain contributions are part of the same 3D density field and are applied at every height. Island land therefore remains physically connected through the submerged rise to the original ocean floor; it is not a floating island or a detached structure.

The supplied Atoll configured/placed features are retained for the presets that use them, moved into the `islands` namespace, and its edited ocean biome definitions are copied into `data/islands/worldgen/biome`. Tiki no longer runs the legacy Lukewarm/Warm island-patch features: its landforms come from the dedicated Tiki density terrain instead. The underwater canyon carver is disabled across all Islands ocean biomes, while cave carvers remain enabled. Vanilla biome files are not replaced globally.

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

The editable worldgen payload is in `resources/worldgen-resources.tar.gz`. Gradle expands it into the root of the final JAR; the source archive itself is not nested inside the mod.

## Provenance and compatibility notes

- Original source: user-supplied `atoll.jar` (Minecraft 1.21.1 data resources).
- `pack_format` is 48 for Minecraft 1.21.1.
- `META-INF/neoforge.mods.toml` uses NeoForge's documented `lowcodefml` loader for data-only mods.
- This branch is for NeoForge 1.21.1 only. It is separate from the Forge 1.20.1 line.

## Validation scope

CI checks JSON syntax, required paths, pack format, world preset biome selections, custom references, Tiki group spacing, the nine-level stepped shelf, land/soil/sand surface layers, removal of legacy Tiki island patches and canyon carvers across all Islands ocean biomes, vegetation placement, and the two-scale terrain model. It does not replace an in-game world-generation test: island silhouettes, group spacing, terrace heights, shallow-water width, shoreline slope, and island-to-seafloor continuity still need visual inspection in a newly generated 1.21.1 world.
