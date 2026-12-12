# Project status

## Target

- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge `lowcodefml` data/resource-pack mod

## Atoll world-generation data

The following resources are copied byte-for-byte from the original `atoll.jar`:

- 10 configured features.
- 11 placed features.
- 9 original vanilla ocean biome definitions.
- Original `pack.mcmeta`.

The custom presets reference the original `minecraft:` ocean biomes, so the original Atoll feature chains are used directly. No second copy of the biome definitions or feature data is maintained under the `islands:` namespace.

## Restored world types

- **Basic:** all 9 original ocean biomes.
- **Tropical:** deep lukewarm, lukewarm and warm ocean only.
- **Tiki:** warm ocean only; lukewarm-ocean generation is excluded.

All three world presets use `minecraft:overworld` noise settings. No custom density functions, noise layers or project-specific noise settings are involved.

The world-preset wrappers are project-authored because the original Atoll archive does not define custom world types. The Atoll island-generation resources themselves remain unmodified.

## Terrain limitation

The original Atoll generator uses normal Minecraft Overworld terrain. The restored presets retain that exact terrain generator and restrict biome selection to the ocean biomes listed above. They are not ocean-only terrain generators; adding custom ocean-only terrain would change the original terrain generation and would no longer be a strict Atoll 1:1 port.

## Source

Donor: `atoll.jar`

SHA-256: `3bb2641f41015a148d005f7b9947c89053d6879caa7b3dadcaa26b1d4ec985d7`

Run `python tools/import_atoll_worldgen.py` to re-copy the donor resources and `python tools/validate_worldgen.py` to verify byte parity, preset registration and biome selections.

CI validates resource parity and JAR packaging. An in-game test is still required to confirm the presets appear in the world-creation menu and generate correctly.
