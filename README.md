# Islands

NeoForge 1.21.1 island world presets restoring the original Islands 1.0.9 island terrain profile.

## World types

- **Basic:** all nine ocean biomes.
- **Tropical:** deep lukewarm, lukewarm and warm ocean.
- **Tiki:** warm ocean only.

All three presets use `islands:ocean_overworld` as their active terrain settings. Vanilla Overworld continent generation is not mixed into the island terrain.

## Terrain generation

The original 1.0.9 `ocean_overworld.json` and the six non-cave density functions are restored byte-for-byte. The local island-forming continentalness profile keeps its exact 1.0.9 values: `xz_scale: 0.75`, offset `-0.18`, amplitude `0.025`, clamp `-0.205..-0.155`. The original squeeze/blend/sloped-cheese terrain chain is retained; only cave branches are removed from final density.

Island size is not reduced or enlarged by changing that noise scale.

A separate binary group-presence field now controls where archipelago groups can appear. It uses a broader `xz_scale: 0.20` field and the same `0.8` selector threshold, making active groups less frequent and the ocean gaps between them wider. The local island-form noise inside active regions is unchanged at `xz_scale: 0.75`; no local size reduction is applied. As with any hard group boundary, an island exactly at the outer edge of an active region can be cut off, so fresh-world testing is still needed.

There is no Java overlay, copied source column, periodic tile, or vanilla-continent blend.

## Original Atoll resources

The donor is `atoll.jar`. The importer and validator preserve all 21 original Atoll configured/placed feature files, all nine original Minecraft ocean biome files and `pack.mcmeta` byte-for-byte. Custom ocean biomes keep the original Atoll decoration data except that both carver types are disabled and all lava lake/spring features are removed.

## Disabled world generation

- Cold and warm underwater ruins are excluded from the Islands presets. Their vanilla biome-eligibility tags are locked to the original `minecraft:` ocean biomes; the presets use only `islands:` biome copies.
- Both `air` and `liquid` carver lists are empty in every Islands ocean biome, disabling cave and canyon carvers. Cave-density branches are separately removed from `final_density`, including entrances, spaghetti, cheese, pillars and noodle systems.
- The active final-density function keeps the original island terrain shaping while removing cave entrances, spaghetti caves, cheese caves, pillars and noodle caves.
- Underground/surface lava lake features and lava springs are removed from all nine Islands ocean biome feature lists. The original 1.0.9 aquifer noise router is retained byte-for-byte; it is not used to place those removed lake/spring features.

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
