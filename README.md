# Islands

NeoForge 1.21.1 island world presets using the original Islands 1.0.9 terrain profile, with rarer archipelago groups.

## World types

- **Basic:** all nine ocean biomes.
- **Tropical:** deep lukewarm, lukewarm and warm ocean.
- **Tiki:** warm ocean only.

All three presets use `islands:ocean_overworld` as their active terrain settings. Vanilla Overworld continent generation is not mixed into the island terrain.

## Terrain generation

The island-forming density profile is restored to the original 1.0.9 values. Its local continentalness noise uses `xz_scale: 0.75`, with the original offset `-0.18`, amplitude `0.025`, clamp `-0.205..-0.155`, and unchanged factor, offset, depth, sloped-cheese and final-density functions.

Island size is not reduced or enlarged by changing that noise scale.

A separate, broad archipelago-presence mask controls how often groups are allowed to appear. It samples continentalness at `xz_scale: 0.25` and smoothly opens the original island profile only in selected regions. The mask is zero below a selector value of `0.55`, rises smoothly, and reaches full strength at `0.80`. Outside those regions the terrain stays at the original deep-ocean baseline. This makes groups less frequent without shrinking the islands inside a group.

There is no Java overlay, copied source column, periodic tile, or vanilla-continent blend.

## Original Atoll resources

The donor is `atoll.jar`. The importer and validator preserve all 21 original Atoll configured/placed feature files, all nine original Minecraft ocean biome files and `pack.mcmeta` byte-for-byte. Custom ocean biomes keep the original Atoll decoration data except that both carver types are disabled and all lava lake/spring features are removed.

## Disabled world generation

- Cold and warm underwater ruins are excluded from the Islands presets. Their vanilla biome-eligibility tags are locked to the original `minecraft:` ocean biomes; the presets use only `islands:` biome copies.
- Both `air` and `liquid` carver lists are empty in every Islands ocean biome, disabling cave and canyon carvers.
- The active final-density function no longer includes cave entrances, spaghetti caves, cheese caves, pillars or noodle caves.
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
