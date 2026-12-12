# Project status

## Target

- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge lowcodefml data/resource-pack mod

## Terrain-generation reset

- Removed all project-authored `noise_settings`, `density_function` and `noise` resources.
- Basic, Tropical and Tiki now all use the vanilla `minecraft:overworld` terrain generator.
- There is no synthetic raised seabed platform or separate island-mask noise profile.
- The terrain shape now comes from the same vanilla Overworld noise system used by the original Atoll data-only mod.

## Atoll port

- Donor: `ABSOLUTELYNOTXine/islands/main/atoll.jar`.
- Ten configured features and eleven placed features are retained under the `islands` namespace.
- Disk radii, heights, placement counts, block predicates, water-depth filters and vegetation selectors are retained from the donor resources.
- Eleven ocean, lagoon and reef biome definitions use Minecraft 1.21.1 biome data as their base.
- The donor does not contain custom terrain noise settings, world presets, or Tiki biomes.
- The Tiki Lagoon and Tiki Reef biomes remain project-specific variants using the same Atoll feature-placement approach.

## Tiki loading fix

The latest log showed a fatal `Feature order cycle found` during the first chunk generation. The cycle came from the Tiki Lagoon and Tiki Reef biomes listing the shared vegetation features in opposite orders. Their stage-9 feature order is now aligned, and the validator checks all biome feature stages for ordering cycles.

## Verification

Static validation checks the 1.21.1 data pack format, NeoForge metadata, configured/placed feature references, biome feature ordering, all three presets and their use of vanilla Overworld terrain settings.

A successful GitHub Actions build verifies resource validation and JAR packaging. A fresh in-game test is still required to confirm Tiki world creation and actual island distribution.
