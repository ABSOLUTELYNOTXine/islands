# Islands

A NeoForge 1.21.1 mod combining the original Atoll island features with three sparse ocean-archipelago presets.

## Original Atoll resources

The donor is `atoll.jar` in this repository. The importer copies these files without changing their bytes:

- 10 configured features and 11 placed features under `data/atoll/worldgen`.
- All 9 original ocean biome definitions under `data/minecraft/worldgen/biome`.
- The original `pack.mcmeta`.

The validator compares every imported resource byte-for-byte against the donor archive.

## World types

- **Basic:** all 9 ocean biome variants.
- **Tropical:** deep lukewarm, lukewarm and warm ocean only.
- **Tiki:** warm ocean only.

The presets now use `islands:` ocean biome copies. These retain the original Atoll biome features, spawners, effects and settings, but have air carvers disabled.

## Sparse archipelago layout

The terrain density function now combines three scales:

- A low-frequency group envelope decides where an archipelago can exist.
- A medium-scale field shapes one or two larger main islands.
- A smaller field adds several lower satellite islands around the main landmass.

The group envelope uses Minecraft's continentalness noise at `xz_scale: 0.30`, corresponding to a broad spatial wavelength of roughly 1,700 blocks in the source noise. Thresholding that field aims for archipelago groups with roughly 600+ blocks of open ocean between group centers, while keeping each group locally connected.

**Spacing caveat:** this is a continuous noise field, not a hard geometric exclusion grid. Its exact nearest-neighbour distance can vary with world seed; it is tuned around the requested 600-block spacing, but it cannot mathematically guarantee that no two groups will ever appear closer. A strict guaranteed radius would require deterministic region/structure placement rather than density noise alone.

The original Atoll feature files are unchanged. They continue to handle their original surface dressing and vegetation on generated island terrain.

## Caves and canyons

The custom ocean biome variants have an empty `carvers.air` list, disabling underwater cave/canyon carvers, including ravines. The ocean noise settings also redirect the cave-entrance density function to a constant zero, preventing noise-based cave entrances from opening onto the surface.

The remaining underground cave density functions are retained, so enclosed underground cave pockets can still form without surface entrances. The original `minecraft:` Atoll biome files remain untouched and byte-identical to the donor.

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

GitHub Actions validates the Atoll resource parity, sparse terrain references, custom biome variants and preset registration, then packages the JAR on `windows-2022`. CI does not replace an in-game terrain test.
