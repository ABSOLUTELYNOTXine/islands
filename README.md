# Islands — NeoForge 1.21.1

A data-only NeoForge mod based on the supplied **Atoll 1.21.1** JAR. It adds three ocean-only world presets to the world-type selector. The Nether and End use their vanilla generators.

## World types

- **Basic** — cold, temperate and tropical ocean regions, including deep-ocean variants.
- **Tropical** — exactly `islands:lukewarm_ocean` and `islands:warm_ocean`.
- **Tiki** — exactly `islands:tiki_lagoon` and `islands:tiki_reef`, with a dedicated tropical vegetation profile and larger islands.

## Terrain shape

The terrain is generated as **widely separated archipelago groups**, not a continuous field of tiny islands.

Each preset uses two spatial noise scales:

1. A low-frequency archipelago mask establishes broad underwater highlands. Its density contribution raises the seafloor gradually by up to about **20 blocks** around Basic and Tropical island groups, and about **24 blocks** around Tiki groups.
2. A local island mask creates separate islands only on the upper part of each highland. Tiki uses a lower-frequency local mask, producing larger islands while retaining the same broad spacing between groups.

The Tiki highland forms a **shallow sandy shelf between nearby islands**. Its smooth shoulders descend toward deep water, while the ocean gaps between distant archipelago groups remain deep. The Tiki surface rule uses sand on the seabed, so the shallow shelf has a sandy floor.

Both terrain contributions are part of the same 3D density field and are applied at every height. Island land therefore remains physically connected through the submerged rise to the original ocean floor; it is not a floating island or a detached structure.

The supplied Atoll configured/placed features are retained, moved into the `islands` namespace, and its edited ocean biome definitions are copied into `data/islands/worldgen/biome`. Vanilla biome files are not replaced globally.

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

CI checks JSON syntax, required paths, pack format, world preset biome selections, custom references, Tiki vegetation placement, and the two-scale terrain model. It does not replace an in-game world-creation test: the Tiki island size, shallow-water width, shoreline slope, and island-to-seafloor continuity still need visual inspection in a newly generated 1.21.1 world.
