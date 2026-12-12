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

The Atoll feature chains and ocean biome definitions are not edited.

## World types

- **Basic:** all 9 original ocean biomes.
- **Tropical:** deep lukewarm, lukewarm and warm ocean.
- **Tiki:** warm ocean only.

The three presets share `islands:ocean_overworld` terrain settings.

## Vanilla continent suppression

The previous presets used vanilla Overworld noise settings without changing their terrain continentalness. Selecting only ocean biomes therefore did not prevent vanilla-sized landmasses.

The new terrain settings are copied from Minecraft 1.21.1 Overworld settings. Aquifers, cave functions, surface rules, 3D base noise, erosion and ridges are retained. The continentalness function and the dependent depth/factor/final-density references are routed through project-local density functions.

The custom continentalness function is clamped to [-0.205, -0.155]. This deliberately excludes the usual inland-continent range while retaining variation between deep-ocean and coastal-transition values. It is a custom ocean terrain profile, not a resource that existed in Atoll.

## Validation

- Atoll donor SHA-256: `3bb2641f41015a148d005f7b9947c89053d6879caa7b3dadcaa26b1d4ec985d7`
- The importer preserves the custom ocean terrain files.
- The validator checks all Atoll resources byte-for-byte, all 3 presets, custom density function references, and the continentalness clamp.
- CI verifies JSON/resource packaging. A fresh in-game world is still needed to judge terrain shape and island frequency.
