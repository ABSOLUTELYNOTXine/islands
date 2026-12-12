# Project status

## Target

- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge lowcodefml data/resource-pack mod

## Island terrain revision

The vanilla continental terrain profile produced continuous landmasses in the latest screenshots. The project now uses three purpose-built ocean terrain profiles:

- Basic uses compact island masks plus a high-threshold rare-large-island layer.
- Tropical uses a similar compact mask and its own rare-large-island layer.
- Tiki uses a smaller-scale and lower-height island mask and has no rare-large-island layer.
- All three use a seabed baseline around Y=32 with islands rising toward/above sea level at Y=63.
- Coastline detail is added by a weaker, higher-frequency noise layer.

These noise settings are project-authored terrain-shape controls; they are not claimed to be present in the Atoll donor.

## Cave removal

- All eleven ocean/lagoon/reef biomes have empty air-carver lists.
- The custom final and initial density functions do not call vanilla cave, cave entrance, noodle, cheese or canyon density functions.
- This addresses both biome air carvers and the noise-router cave system responsible for large exposed openings.

## Atoll port

- Donor: `ABSOLUTELYNOTXine/islands/main/atoll.jar`.
- Ten configured features and eleven placed features remain ported under `islands`.
- Feature disk radii, heights, counts, block predicates, water-depth rules and vegetation selectors are retained.
- Tiki Lagoon and Tiki Reef remain project-specific variants using the same ported feature placement system.

## Verification

Static validation checks JSON structure, NeoForge 1.21.1 metadata, all feature references and feature ordering, all three custom noise settings, the cave-free density functions, and the absence of a rare-large-island layer in Tiki.

A successful GitHub Actions build confirms validation and JAR packaging. Actual island distribution, spacing, large-island rarity and Tiki size limits still require a fresh in-game generation test.
