# Project status

## Target

- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge `lowcodefml` data/resource-pack mod

## Atoll data parity

Copied byte-for-byte from `atoll.jar`:

- 10 configured features.
- 11 placed features.
- 9 original vanilla ocean biome definitions.
- Original `pack.mcmeta`.

The Atoll feature chains and original `minecraft:` ocean biome files are not edited.

## World types

- **Basic:** all 9 ocean biome variants.
- **Tropical:** deep lukewarm, lukewarm and warm ocean.
- **Tiki:** warm ocean only.

The presets use custom `islands:` ocean biome copies that retain the original Atoll features, spawners, effects and settings. Their air carver lists are empty.

## Sparse archipelago terrain

The shared `islands:ocean_overworld` density router combines:

- Low-frequency continentalness group envelope (`xz_scale 0.30`, broad base wavelength around 1,700 blocks).
- Medium-frequency ridge field for one or two larger main islands.
- Higher-frequency ridge field for smaller satellite islands.

The thresholded group envelope is tuned for around 600+ blocks of open water between groups. This is a noise-based target, not a strict minimum-distance guarantee; the nearest group spacing can vary by seed. A hard guaranteed exclusion radius would need deterministic grid/structure placement.

The original Atoll configured/placed features remain byte-identical and continue to decorate the generated island surfaces.

## Surface caves and underwater canyons

- Custom island ocean biomes set `carvers.air` to an empty list, disabling underwater cave and canyon carvers.
- The custom noise router replaces `minecraft:overworld/caves/entrances` with `0.0`, suppressing noise-based surface cave entrances.
- Other underground cave density functions remain available for enclosed cave pockets.

## Validation

- Atoll donor SHA-256: `3bb2641f41015a148d005f7b9947c89053d6879caa7b3dadcaa26b1d4ec985d7`
- The importer preserves both the original Atoll files and the custom ocean biome variants.
- The validator checks donor byte parity, the three preset biome selections, sparse group/core/satellite density references, no-air-carver variants, and disabled surface entrances.
- CI verifies JSON/resource packaging. A fresh in-game world is still needed to judge actual island distribution and cave behaviour.
