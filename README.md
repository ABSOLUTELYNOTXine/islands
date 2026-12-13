# Islands

Experimental NeoForge 1.21.1 port of the Atoll island features with vanilla Overworld terrain and a repeated island-density profile.

## World types

- **Basic:** all nine ocean biomes.
- **Tropical:** deep lukewarm, lukewarm and warm ocean.
- **Tiki:** warm ocean only.

All three presets keep the active Overworld terrain setting at `minecraft:overworld`. The custom `islands:` ocean biome copies preserve the original Atoll feature chains and biome effects while keeping biome air carvers disabled.

## Terrain generation

The vanilla Overworld generator creates the underlying ocean and seabed first. The island feature then samples the exact retained Islands 1.0.9 terrain profile through its generated surface height. It does not copy a `NoiseColumn` or transfer old block states into the new chunk.

The sampled height is used as a procedural target above the existing vanilla ocean floor. New land is filled with stone, a dirt layer, and a sand or grass surface. The vanilla seabed remains underneath it.

The profile repeats on a 400 by 400 block grid. Coordinates are wrapped into each 400-block tile, so each tile uses the same deterministic noise pattern. The profile coordinates are scaled by 4/3, making the horizontal pattern approximately 25% smaller. A 48-block smooth fade at each tile edge brings the island height back to the local vanilla seabed and hides the tile boundary.

The original eight-file 1.0.9 terrain profile is preserved byte-for-byte and validated against its original Git blob IDs. The active world preset still uses vanilla `minecraft:overworld` terrain settings.

## Test status

This is an experimental implementation, version `1.1.3-alpha.2`. Resource validation and a successful Java build do not prove the final in-game island shape, group spacing, chunk seams, biome transitions, or generation performance. Those still require a fresh-world test.

The previous 1.1.0 and 1.1.1 active density experiments are not reused.

## Original Atoll resources

The donor is `atoll.jar`. The importer and validator preserve all 21 original Atoll configured/placed feature files, all nine original Minecraft ocean biome files, and `pack.mcmeta` byte-for-byte.

## Build

- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- Gradle 8.14.3

Run:

```powershell
python tools/import_atoll_worldgen.py
python tools/validate_worldgen.py
gradle build --no-daemon
```

GitHub Actions runs validation and the Java build on `windows-2022`. A successful build confirms compilation and packaging, not the final in-game terrain shape.
