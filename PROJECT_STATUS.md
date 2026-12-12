# Project status

## Current implementation

- Target: Minecraft 1.20.1, Forge 47.x, Java 17.
- Forge low-code mod metadata and pack format 15 added.
- Three normal-selector world presets added: Basic, Tropical and Tiki.
- Nether and End remain on the vanilla generators.
- Eleven custom ocean, lagoon and reef biomes added under the `islands` namespace.
- Ten configured features and eleven placed features ported from `atoll.jar`.
- Three project-owned ocean noise settings, density functions and noise profiles added.
- English and Russian names added for presets and biomes.
- A static resource/reference validator and Windows 2022 packaging workflow added.

## Source audit

Donor: `ABSOLUTELYNOTXine/islands/atoll.jar`, fetched from `main`.

- JAR blob SHA: `67a983875b731a4bd132106064a0eeae3cf1a038`.
- The donor is a data-only Minecraft 1.21 JAR; it contains no custom world presets, noise settings, density functions or Java classes.
- Its 21 configured/placed feature resources are retained under the `islands` namespace and adapted to Minecraft 1.20.1.
- The donor's `cold_ocean.json` and `lukewarm_ocean.json` biome files contain trailing commas. They are not copied directly.
- Donor biome feature additions are merged into Minecraft 1.20.1 ocean biome definitions without replacing vanilla biome IDs.
- Invalid `snowy=false` properties are removed from block states that do not support the property.
- `minecraft:ore_diamond_medium`, absent in 1.20.1, is not imported.

## Verification

The validator checks JSON syntax, resource paths, custom registry references, feature counts, the three world presets, all three dimensions and the normal world-preset tag. GitHub Actions packages the low-code mod JAR on `windows-2022` with Java 17.

**Still required:** launch the packaged JAR in Forge 1.20.1 and inspect fresh Basic, Tropical and Tiki worlds. In-game terrain appearance, island frequency, spawn safety, biome transitions, and underwater feature placement have not yet been accepted.
