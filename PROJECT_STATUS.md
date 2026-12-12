# Project status

## Target
- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge lowcodefml data/resource-pack mod

## Original Atoll donor
Copied byte-for-byte from `atoll.jar`:
- 10 configured features and 11 placed features.
- All 9 original Minecraft ocean biome definitions.
- Original `pack.mcmeta`.

## Presets
- Basic: all 9 ocean biomes.
- Tropical: deep lukewarm, lukewarm and warm ocean.
- Tiki: warm ocean only.

The presets use custom `islands:` ocean biome copies which preserve Atoll feature lists and biome effects while setting `carvers.air` to an empty list.

## Terrain fallback: 1.1.2
The custom terrain experiments in 1.1.0 and 1.1.1 failed in-game: they produced only underwater hills and no dry islands after extensive exploration. The experimental density functions and custom noise settings have therefore been removed.

All three presets now use vanilla `minecraft:overworld` noise settings. The project retains the three ocean world presets and original Atoll biome-decoration features, but no longer attempts custom sparse archipelago generation.

## Caves
Custom ocean biomes still disable biome air carvers, including underwater cave/canyon carvers. Vanilla Overworld noise-based underground caves return with the vanilla terrain setting.

## Validation
CI checks donor byte parity, custom biome copies, preset registration and vanilla terrain settings, then packages the resource JAR on Windows 2022. It does not replace an in-game test.
