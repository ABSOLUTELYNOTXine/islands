# Islands

NeoForge 1.21.1 mod that ports the original Atoll island features into three ocean world presets.

## World types

- **Basic:** all nine ocean biomes.
- **Tropical:** deep lukewarm, lukewarm and warm ocean.
- **Tiki:** warm ocean only.

Presets use custom `islands:` ocean biome copies. They preserve original Atoll features, spawners and effects, while disabling all air carvers.

## Terrain profile (1.1.1)

Version 1.1.0 had a broken terrain profile: its custom continentalness output stayed between -0.225 and -0.15, which is still the ocean/coast band. It could not create the intended land elevation, leaving shallow underwater terrain. The original Atoll features then appeared on the seabed, producing the gravel/coral patches instead of islands.

Version 1.1.1 replaces that setup with a direct vertical density profile:

- Open ocean floor sits well below sea level.
- A low-frequency continentalness mask limits archipelago group locations.
- A medium-scale ridge spline forms the main islands.
- A smaller-scale ridge spline adds satellite islands.
- The elevation curve is calibrated so main island tops form near Y=70–75, close to the Y=65–76 band used by original Atoll surface features. Sea level remains Y=63.

The field is tuned for sparse groups and around 600+ blocks of open water between group centers. Noise generation cannot guarantee that exact minimum for every seed; a strict exclusion radius requires deterministic region/structure placement.

## Caves and canyons

The custom ocean biome variants have an empty `carvers.air` list. The direct terrain density profile also excludes the vanilla noise-cave functions. This prevents underwater cave/canyon carving and surface-open noise caves, but it also means enclosed vanilla noise caves are absent in these presets.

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

GitHub Actions validates the resource data and packages the JAR on Windows. Passing CI proves JSON/resource packaging, not the visual result; a fresh in-game world is still required for terrain verification.
