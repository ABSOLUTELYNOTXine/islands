# Project status

## Target

- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge lowcodefml data/resource-pack mod

## Tiki tropical island revision

- Original Atoll has no Tiki world preset or separate Tiki terrain generator.
- Its tropical `warm_ocean` feature flow uses `island_grass`, a disk with radius 4–8 and half-height 2, plus tropical vegetation: 45% jungle tree, 25% jungle bush, default jungle grass.
- Both Tiki biomes now use the same stage-6 and stage-9 feature layout as the Atoll tropical warm-ocean biome.
- A Tiki-only placed-feature wrapper reuses the original `island_grass` configured feature, makes 3 attempts per chunk, and filters to sand only.
- Tiki no longer references `island_dirt`, `island_terracotta`, `island_terracotta_filler`, `beach_sand` or lukewarm vegetation.
- Its island mask uses a higher threshold and smaller scale to make islands smaller and rarer; it has no rare-large or coastline-detail noise layer.
- Tiki Lagoon/Reef biome IDs were added to the warm-ocean surface rule so their raised surfaces use sand before the Atoll disk feature runs.

## Other generation

- Basic and Tropical retain their current compact island masks and rare-large-island layers.
- All eleven custom biomes have empty air-carver lists.
- The three terrain density functions avoid vanilla cave and continental density-function references.

## Atoll port and validation

- Donor: `ABSOLUTELYNOTXine/islands/main/atoll.jar`.
- Ten original configured features and eleven original placed features remain intact.
- One extra Tiki-specific placed feature controls rarity while reusing the donor's original configured island disk.
- Static validation checks the Tiki feature stages against the Atoll tropical warm-ocean stages, verifies the disk geometry, excludes white terracotta from Tiki placement and checks surface-rule coverage.

A successful CI build verifies static resources and packaging. A fresh in-game test is still required to verify actual Tiki island frequency and footprint.
