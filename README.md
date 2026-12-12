# Islands

NeoForge 1.21.1 mod that ports the original Atoll island features into three ocean world presets.

## World types

- **Basic:** all nine ocean biomes.
- **Tropical:** deep lukewarm, lukewarm and warm ocean.
- **Tiki:** warm ocean only.

The presets use custom `islands:` ocean biome copies. They preserve the original Atoll biome features, spawners and effects, with air carvers disabled.

## Terrain setting

The custom terrain experiments in versions 1.1.0 and 1.1.1 did not produce dry islands in actual world testing. Version 1.1.2 therefore restores the vanilla `minecraft:overworld` noise settings for all three presets and removes the experimental custom noise settings and density functions.

This is a deliberate fallback. The mod keeps the Atoll biome-decoration features and world presets, but no longer attempts to generate sparse archipelago landforms through the experimental density functions. Terrain is whatever vanilla Overworld generation produces.

## Caves and canyons

The custom ocean biome copies keep `carvers.air` empty, so biome air carvers such as underwater caves and canyons remain disabled. Vanilla Overworld noise terrain is restored, including its normal noise-based underground cave behaviour.

## Donor and validation

The donor archive is `atoll.jar`. The importer and validator ensure that all 21 original Atoll configured/placed feature files, all nine original Minecraft ocean biome files, and `pack.mcmeta` remain byte-identical to the donor.

- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21

Run locally:

```powershell
python tools/import_atoll_worldgen.py
python tools/validate_worldgen.py
```

GitHub Actions validates resource parity, all three presets and the vanilla terrain fallback, then packages the JAR on Windows. CI validates data and packaging; it does not test visual terrain generation.
