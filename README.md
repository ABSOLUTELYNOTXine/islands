# Islands

Experimental NeoForge 1.21.1 port of the Atoll island features with a vanilla Overworld base and a separate island terrain overlay.

## World types

- **Basic:** all nine ocean biomes.
- **Tropical:** deep lukewarm, lukewarm and warm ocean.
- **Tiki:** warm ocean only.

All three presets keep the active Overworld terrain setting at `minecraft:overworld`. The custom `islands:` ocean biome copies preserve the original Atoll feature chains and biome effects while keeping biome air carvers disabled.

## Terrain generation

The vanilla Overworld generator creates the underlying terrain first. The mod does not replace the active noise settings or clamp vanilla continentalness.

The island overlay runs in the first biome feature stage, `raw_generation`. It samples the original Islands 1.0.9 terrain profile from a separate reference generator, then adds only the parts of that profile that rise above the already-generated vanilla ocean floor. Existing solid vanilla blocks are not replaced.

The eight reference files are restored byte-for-byte from the 1.0.9 profile. They are not assigned to the active world preset: the active setting remains `minecraft:overworld`.

The original Atoll biome-decoration features remain in their later stages. They can decorate the new land after the overlay has created its base terrain.

## Important test status

This is an experimental implementation, version `1.1.3-alpha.1`. The reference profile is exact, but the new transfer layer has not yet been accepted through an in-game test. Visual island shape, dry land frequency, group spacing, chunk seams, and world-generation performance still need testing in a fresh world.

The previous 1.1.0 and 1.1.1 density experiments are not reused. Their failed active noise settings remain out of the world presets.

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
