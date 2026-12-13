# Islands

NeoForge 1.21.1 island world presets restoring the original Islands 1.0.9 island terrain profile.

## World types

- **Basic:** all nine ocean biomes.
- **Tropical:** deep lukewarm, lukewarm and warm ocean.
- **Tiki:** warm ocean only.

All three presets use `islands:ocean_overworld` as their active terrain settings. Vanilla Overworld continent generation is not mixed into the island terrain.

## Terrain generation

The original 1.0.9 `ocean_overworld.json` is restored byte-for-byte from the recovered 1.0.9 Git object. The island-forming `continents.json` and the other six non-cave density functions are also restored byte-for-byte. The local noise uses the original `xz_scale: 0.75`, offset `-0.18`, amplitude `0.025`, and clamp `-0.205..-0.155`. The original squeeze/blend/sloped-cheese terrain chain is retained; only the cave branches are removed from final density.

Island size is not reduced or enlarged by changing that noise scale.

No additional group-presence mask is applied. This restores the original 1.0.9 island placement as well as its individual island shapes. The previous alpha.5-alpha.7 archipelago mask was removed because it was clipping the original landform distribution.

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
