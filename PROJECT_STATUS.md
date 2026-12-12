# Project status

## Target

- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge `lowcodefml` data/resource-pack mod

## World-generation port

The project now mirrors the original `atoll.jar` world-generation resources exactly.

- 10 original Atoll configured features.
- 11 original Atoll placed features.
- 9 original vanilla ocean biome definitions.
- Original `pack.mcmeta`.
- All copied world-generation resources are byte-identical to the donor archive.

## Removed project-specific generation

The Basic, Tropical and Tiki custom presets and all custom `islands:` world-generation resources were removed. Those presets, density functions, noise settings, biome variants and noise layers did not exist in the original Atoll archive, so keeping them would violate the 1:1 requirement.

The resulting mod uses normal Minecraft Overworld terrain and biome selection. Atoll adds its original features to the nine ocean biome definitions. It does not create an ocean-only world or replace the base terrain generator.

Original biome carvers, surface settings, effects and spawners are retained exactly, including the original ocean cave and canyon carver configuration.

## Source

Donor: `atoll.jar`

SHA-256: `3bb2641f41015a148d005f7b9947c89053d6879caa7b3dadcaa26b1d4ec985d7`

Run `python tools/import_atoll_worldgen.py` to re-copy the resources and `python tools/validate_worldgen.py` to verify every resource byte-for-byte.

A successful CI build verifies resource parity and JAR packaging. An in-game test is still required to observe the generated world.
