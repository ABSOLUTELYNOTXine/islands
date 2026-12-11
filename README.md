# Islands

A Forge 1.20.1 low-code world-generation mod adapted from the supplied Atoll JAR.

## World types

- **Basic**: a continuous ocean with scattered cool, temperate and warm archipelagos.
- **Tropical**: only two biome IDs, `islands:lukewarm_ocean` and `islands:warm_ocean`.
- **Tiki**: two Polynesian-inspired lagoon and reef biomes with denser tropical vegetation.

All three world types use their own ocean-only density profile and island-mask noise. The seabed remains submerged, while stronger parts of the mask lift parts of the ocean floor above sea level. The original Atoll disk and beach features are retained, namespaced under `islands`, and adapted for 1.20.1.

The world types are added to the normal World Type selector. Choose **Basic**, **Tropical** or **Tiki** when creating a new world. The Nether and End keep their vanilla generators.

## Target

- Minecraft Java Edition 1.20.1
- Minecraft Forge 47.x
- Java 17
- No external library dependencies

## Build / package

This is a low-code FML mod. World presets, biomes, noise settings and features are data-driven JSON resources; no Java entrypoint is required.

Run `python tools/validate_worldgen.py` to check JSON syntax and internal references. Actual terrain appearance and spawn placement still need an in-game Forge test.
