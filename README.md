# Islands

NeoForge 1.21.1 island world presets using the original Islands 1.0.9 terrain profile, with rarer archipelago groups.

## World types

- **Basic:** all nine ocean biomes.
- **Tropical:** deep lukewarm, lukewarm and warm ocean.
- **Tiki:** warm ocean only.

All three presets use `islands:ocean_overworld` as their active terrain settings. Vanilla Overworld continent generation is not mixed into the island terrain.

## Terrain generation

The local island-forming noise uses the exact 1.0.9 values: `xz_scale: 0.75`, offset `-0.18`, amplitude `0.025`, and clamp `-0.205..-0.155`. The original 1.0.9 density chain is retained, including its squeeze/blend/sloped-cheese terrain shaping. Only the cave-carving branches have been removed from final density.

Island size is not reduced or enlarged by changing that noise scale.

A separate binary archipelago-presence gate controls how often groups appear. It samples broad continentalness at `xz_scale: 0.25`: below `0.80`, the terrain remains deep ocean; at or above `0.80`, the original island profile is enabled at full strength. There is no partial multiplier, so the rarity gate cannot shrink an island group.

There is no Java overlay, copied source column, periodic tile, or vanilla-continent blend.

## Original Atoll resources

The donor is `atoll.jar`. The importer and validator preserve all 21 original Atoll configured/placed feature files, all nine original Minecraft ocean biome files and `pack.mcmeta` byte-for-byte. Custom ocean biomes keep the original Atoll decoration data except that both carver types are disabled and all lava lake/spring features are removed.

## Disabled world generation

- Cold and warm underwater ruins are excluded from the Islands presets. Their vanilla biome-eligibility tags are locked to the original `minecraft:` ocean biomes; the presets use only `islands:` biome copies.
- Both `air` and `liquid` carver lists are empty in every Islands ocean biome, disabling cave and canyon carvers.
- The active final-density function keeps the original island terrain shaping while removing cave entrances, spaghetti caves, cheese caves, pillars and noodle caves.
- Underground/surface lava lakes and lava springs are removed from all nine ocean biome feature lists. Aquifer lava noise is fixed at zero.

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

GitHub Actions validates resources and builds on `windows-2022`. A successful build does not replace a fresh-world visual test.
