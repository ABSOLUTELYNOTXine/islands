# Initial implementation status

## Target
- Minecraft Java 1.20.1
- Forge 47.x
- Java 17
- LowCodeFML data-only mod

## World presets
- `islands:basic`: ocean-only world with cold, temperate and warm ocean biomes (including their deep variants).
- `islands:tropical`: exactly `islands:lukewarm_ocean` and `islands:warm_ocean`.
- `islands:tiki`: exactly `islands:tiki_lagoon` and `islands:tiki_reef`.

Each preset has its own `noise_settings` and island-mask noise. All presets preserve vanilla Nether and End generators. Custom biomes/features use the `islands` namespace; vanilla ocean biome JSON files are not replaced.

## Porting notes
- Source material: supplied Atoll 1.21 data-only JAR.
- Adapted pack metadata to 1.20.1 (`pack_format: 15`).
- Adapted random-selector defaults to the 1.20.1 configured-feature codec.
- Removed `minecraft:ore_diamond_medium`, which is absent from the 1.20.1 placed-feature registry.
- Corrected the source stone-filler placed-feature reference.
- Added the three presets to the normal world-preset tag.

## Validation
The local validator checks JSON syntax, local feature/biome/noise references, world preset dimensions and the exact biome sets for Tropical and Tiki. It passes.

The bundled JAR and source ZIP are available as build artifacts from the initial implementation. In-game world creation, terrain appearance and spawn placement remain to be verified in a Forge 1.20.1 client.
