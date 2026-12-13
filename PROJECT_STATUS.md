# Project status

## Target
- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge ModDevGradle

## Original Atoll donor
Copied byte-for-byte from `atoll.jar`:
- 10 configured features and 11 placed features.
- All 9 original Minecraft ocean biome definitions.
- Original `pack.mcmeta`.

## Presets
- Basic: all 9 ocean biomes.
- Tropical: deep lukewarm, lukewarm and warm ocean.
- Tiki: warm ocean only.

Custom `islands:` ocean biome copies preserve original Atoll decoration data except for the explicit exclusions: `carvers.air` and `carvers.liquid` are empty, and lava lake/spring features are removed.

## Terrain: original 1.0.9 profile restored

The original 1.0.9 `ocean_overworld.json` is restored byte-for-byte (Git blob `448f037645b6785111995deaac74f02e7de7c7bf`). The local island-forming continentalness profile retains the exact 1.0.9 values: `xz_scale: 0.75`, offset `-0.18`, amplitude `0.025`, clamp `-0.205..-0.155`. The original squeeze/blend/sloped-cheese density chain is retained; only its cave branches are removed.

A separate binary `archipelago_presence` field now reduces the frequency of whole archipelago regions. Its horizontal scale is `0.20` (broader than the local island-form field at `0.75`) and its selection threshold remains `0.8`. This widens ocean gaps between active groups without changing the 1.0.9 local island noise inside them. An island that lies directly across an outer group boundary can still be cut off; that needs an in-game check.

The alpha.3/alpha.4 high-frequency experiments are discarded. There is no Java overlay, periodic 400-block tile, source-column copy, or vanilla-continent overlay.

## Disabled generation

- Cold and warm underwater ruin tags are restricted to the original vanilla ocean biome IDs; none of the custom `islands:` biomes are eligible.
- Both air and liquid carvers are disabled for every custom ocean biome, so cave and canyon carvers cannot run.
- The original final-density shaping chain remains intact except for its cave branches; cave entrances, cheese/spaghetti caves, pillars and noodle caves are not connected.
- Surface/underground lava lake features and lava springs are removed from all nine Islands ocean biomes. The original 1.0.9 aquifer noise router remains byte-identical.

## Test status

Resource validation and a Windows Java build are required. A fresh-world test is still needed to confirm the new group spacing and check that boundary placement does not cut through too many islands.


