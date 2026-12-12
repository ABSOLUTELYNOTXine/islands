# Project status

## Target

- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge lowcodefml data/resource-pack mod

## Current implementation

- Three custom world presets are registered in the normal World Type selector: Basic, Tropical and Tiki.
- Each preset has its own ocean-only noise settings and island-mask density profile.
- Nether and End use the vanilla generators.
- Eleven custom ocean, lagoon and reef biome definitions use the 1.21.1 vanilla biome data as their base.
- Ten configured features and eleven placed features are ported from the inspected Atoll JAR.
- Source island disk placement settings, beach settings, water-depth filters, counts and vegetation selectors are retained.
- Tiki uses custom lagoon and reef biome effects.
- English and Russian names are included.
- NeoForge metadata uses `META-INF/neoforge.mods.toml`, `lowcodefml` and Minecraft 1.21.1 dependency bounds.
- The pack metadata uses data pack format 48.
- The build workflow packages the NeoForge JAR with Java 21 on `windows-2022`.

## Donor audit

Donor: `ABSOLUTELYNOTXine/islands/atoll.jar`, fetched from `main`.

- JAR blob SHA: `67a983875b731a4bd132106064a0eeae3cf1a038`.
- The donor pack metadata uses data pack format 48.
- It contains 10 configured features and 11 placed features, plus modified vanilla ocean biome JSON.
- It does not contain custom world presets, noise settings or density functions.
- Two donor biome files contain trailing commas. They are not copied directly; their feature references are merged into clean 1.21.1 biome data.
- All custom resources are namespaced under `islands`; vanilla biome IDs are not replaced.
- The placed stone filler is wired to its matching configured feature.

## Verification state

The static validator checks JSON syntax, NeoForge metadata, pack format, feature counts, internal registry references, the three world presets and all three dimensions. GitHub Actions packages the JAR using Java 21.

**Still required:** launch the JAR in NeoForge 1.21.1 and inspect fresh Basic, Tropical and Tiki worlds. In-game terrain appearance, island frequency, spawn placement, biome transitions and underwater feature placement have not yet been accepted.
