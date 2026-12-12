# Islands

A NeoForge 1.21.1 mod combining the original Atoll island features with three dedicated ocean-world presets.

## Original Atoll resources

The donor is `atoll.jar` in this repository. The importer copies these files without changing their bytes:

- 10 configured features and 11 placed features under `data/atoll/worldgen`.
- All 9 original vanilla ocean biome definitions under `data/minecraft/worldgen/biome`.
- The original `pack.mcmeta`.

The validator compares every imported resource byte-for-byte against the donor archive.

## World types

- **Basic:** all 9 original ocean biomes.
- **Tropical:** deep lukewarm, lukewarm and warm ocean only.
- **Tiki:** warm ocean only, excluding lukewarm generation.

All three presets use the same dedicated `islands:ocean_overworld` noise settings. Their biome lists remain different.

## Ocean terrain

The earlier presets used `minecraft:overworld` noise settings directly. That meant the biome source selected ocean biomes, but the terrain generator still used the full vanilla continentalness range. The result was ordinary Overworld continents inside ocean biomes.

The new noise settings are based on the exact Minecraft 1.21.1 Overworld settings, including its aquifers, caves, surface rules and 3D terrain noise. Only the continentalness path is redirected through project-local density functions.

The custom continentalness value is clamped to **-0.205 through -0.155**. It stays in the deep-ocean/coastal transition band and can never reach the normal inland-continent range. The existing erosion and ridge functions are retained to keep natural variation in the seabed and raised ocean shelves.

This is intentionally a project-authored ocean terrain profile: the original Atoll archive has no standalone ocean-only terrain generator. The 21 Atoll feature files and 9 ocean biome files remain untouched and byte-identical to the donor.

## Source and validation

- Donor: `atoll.jar`
- Donor SHA-256: `3bb2641f41015a148d005f7b9947c89053d6879caa7b3dadcaa26b1d4ec985d7`
- Minecraft Java Edition 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge `lowcodefml` data/resource-pack mod

Run the importer and validator:

```powershell
python tools/import_atoll_worldgen.py
python tools/validate_worldgen.py
```

GitHub Actions validates the Atoll resource parity, ocean terrain references and preset registration, then packages the JAR on `windows-2022`. CI does not replace an in-game terrain test.
