# Islands

A data-driven **NeoForge 1.21.1** world-generation mod. It adds three presets to the normal World Type selector:

- **Basic** — ocean-only generation with cold, temperate and warm archipelago regions.
- **Tropical** — warm and lukewarm ocean biomes with tropical island vegetation.
- **Tiki** — lagoon and reef biomes with tropical vegetation.

The Nether and End retain their vanilla generators.

## Atoll resource port

The donor `atoll.jar` from `ABSOLUTELYNOTXine/islands/main` is the source for the island surface features. Its configured and placed features, biome feature references, disk sizes, counts, height ranges, block filters, water-depth filters and vegetation selectors are ported under the `islands` namespace.

The donor does not contain its own world noise settings or an island-mask density function. Those are project-authored world-shape resources, not copied from Atoll.

## Seabed shape

The previous kilometre-scale noise profile has been replaced with a block-scale profile.

The intended shape is a broad raised seabed platform around **100×100 blocks**, followed by an irregular transition, with the full rise targeted at roughly **150×150 blocks**. A smooth cubic spline driven by a two-dimensional noise field forms the higher central shelf and fades it toward the normal ocean floor. The same field is sampled at a second, smaller scale to disturb the transition. Its octave amplitudes fall off sharply, keeping the finest variation weak. This avoids regularly spaced one-block terraces; occasional 2–3-block local changes can occur without turning the whole seabed into steps.

The profile starts from an ocean floor around Y=32 and can rise toward the waterline near Y=63. The 100×100 platform and 150×150 transition are noise-scale targets, not a mathematically hard square boundary; the final footprint must be checked in a fresh in-game world.

Underwater canyon carving is disabled in the custom ocean biomes so it does not cut through the rebuilt seabed profile.

## Target and build

- Minecraft Java Edition 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge `lowcodefml` data/resource-pack mod

Run validation:

```powershell
python tools/validate_worldgen.py
```

GitHub Actions validates the data and packages the NeoForge JAR on `windows-2022`. A fresh in-game test is still required to accept the resulting footprint, transitions and island frequency.
