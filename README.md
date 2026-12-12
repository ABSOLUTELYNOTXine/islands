# Islands

A data-driven **NeoForge 1.21.1** world-generation mod. It adds three presets to the normal World Type selector:

- **Basic** — ocean-only generation with cold, temperate and warm archipelago regions.
- **Tropical** — warm and lukewarm ocean biomes with tropical island vegetation.
- **Tiki** — lagoon and reef biomes with a denser mix of tropical vegetation.

The Nether and End retain their vanilla generators in all three presets.

## Atoll generation port

The donor `atoll.jar` from the `main` branch was inspected directly. It is a data-only JAR with data pack format 48. It contains 10 configured features, 11 placed features and modified vanilla ocean biome definitions. It does **not** contain custom world presets, noise settings or an island-mask density function.

The 21 feature resources are retained under the `islands` namespace. Their disk sizes, counts, height ranges, block filters, water-depth filters and vegetation selectors are preserved. The 1.21.1 vanilla ocean biome definitions are used as the base, and the donor's Atoll feature references are merged into those custom biome entries. Vanilla biome registry entries are not replaced.

Each custom world preset has its own ocean noise settings and island-mask density function. These are world-type infrastructure; they are not claimed to come from the Atoll JAR.

## Target and loader

- Minecraft Java Edition 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge `lowcodefml` data/resource-pack mod, with no Java entrypoint

Run the static compatibility and registry-reference validation:

```powershell
python tools/validate_worldgen.py
```

GitHub Actions validates the resources and packages the NeoForge JAR on `windows-2022` with Java 21. The packaged JAR still requires an in-game test on NeoForge 1.21.1. Inspect fresh Basic, Tropical and Tiki worlds for island shape/frequency, spawn safety, biome transitions and underwater feature placement.
