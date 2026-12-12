# Project status

## Target
- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge lowcodefml data/resource-pack mod

## Original Atoll donor
The importer copies the following resources byte-for-byte from `atoll.jar`:
- 10 configured features and 11 placed features.
- All 9 original Minecraft ocean biome JSONs.
- Original `pack.mcmeta`.

## Presets
- Basic: all 9 ocean biomes.
- Tropical: deep lukewarm, lukewarm and warm ocean.
- Tiki: warm ocean only.

The presets use custom `islands:` ocean biome copies which preserve Atoll feature lists and biome effects while setting `carvers.air` to an empty list.

## Terrain correction: 1.1.1
Version 1.1.0 used a broken continents density range (-0.225 to -0.15), which remained in the underwater/coast band and could not produce the intended island heights. The in-game result was shallow underwater terrain with original Atoll gravel/coral decorations appearing across the seabed.

Version 1.1.1 removes that custom continents/factor/offset coupling. The noise router now uses vanilla continentalness/depth for biome sampling, while two custom density functions directly build the terrain:
- Deep-ocean baseline below sea level.
- Low-frequency continentalness mask for sparse archipelago groups.
- Medium-scale ridge profile for main islands.
- Smaller-scale ridge profile for satellite islands.
- Main island tops targeted near Y=70–75, compatible with original Atoll surface-feature placement around Y=65–76.
- Sea level remains Y=63.

Group spacing is tuned toward 600+ blocks of open water, but this is a noise target rather than a hard per-seed guarantee. A guaranteed minimum needs deterministic region/structure placement.

## Cave handling
Custom ocean biomes disable air carvers. The direct terrain density profile does not include vanilla noise-cave functions, so underwater caverns and surface-open noise caves are suppressed; enclosed vanilla noise caves are also absent.

## Validation
CI checks donor byte parity, custom biome copies, preset registration and the new direct vertical density profile, then packages the resource JAR on Windows 2022. A fresh in-game world remains necessary to verify the generated shapes and spacing.
