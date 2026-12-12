# Islands

A data-driven Forge world-generation mod for **Minecraft 1.20.1**, Forge 47.x and Java 17. It adds three presets to the normal World Type selector:

- **Basic** — continuous ocean with cool, temperate and warm archipelago regions.
- **Tropical** — warm and lukewarm ocean biomes with tropical island vegetation.
- **Tiki** — lagoon and reef biomes with a denser mix of tropical vegetation.

The Nether and End use their vanilla generators in all three presets.

## Atoll generation port

The donor `atoll.jar` from the `main` branch was inspected directly. It is a data-only 1.21 JAR and contains 10 configured features, 11 placed features and modified vanilla ocean biome JSONs. It does **not** contain world presets, custom noise settings or an island-mask density function.

The 21 Atoll feature resources are adapted under the `islands` namespace for 1.20.1. Their disk sizes, counts, height ranges, block filters, water-depth filters and vegetation selectors are retained. Invalid `snowy` block-state properties on non-snowy blocks are removed. The donor's two malformed biome JSON files are not copied; their Atoll feature references are merged into clean 1.20.1 ocean biome definitions instead. The 1.20.1 vanilla biome data is used as the base, so vanilla biome registry entries are not overwritten.

The three world types use project-owned ocean terrain profiles to form a continuous ocean with raised seamounts and exposed archipelago peaks. These noise profiles are necessary world-type infrastructure; they were not present in the donor JAR.

## Build and validation

Run:

```powershell
python tools/validate_worldgen.py
```

GitHub Actions validates the JSON and internal registry references, then packages the resources as a Forge low-code mod JAR. No Java source entrypoint or external library is required.

Static validation and packaging do not replace an in-game Forge test. Island density, spawn placement, biome transitions and the appearance of each preset still need to be checked in a fresh world.
