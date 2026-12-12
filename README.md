# Islands

Islands is a NeoForge 1.21.1 world-generation mod. It keeps the Basic and Tropical ocean presets and replaces the old Tiki island-group terrain with a dedicated procedural atoll generator.

## World presets

- **Basic** — cool, temperate and tropical ocean regions, including deep-ocean variants.
- **Tropical** — Lukewarm Ocean and Warm Ocean.
- **Tiki** — irregular, near-circular jungle atolls with a broad shallow lagoon and one or two natural openings to the surrounding ocean.

The Nether and End retain their vanilla generators.

## Tiki atoll terrain

The old two-mask island-group density composition is no longer used by the Tiki preset. A registered Java `DensityFunction` generates the whole terrain profile from horizontal position:

- Atolls are placed on a deterministic, jittered grid with world-seed variation in cell positions and dimensions.
- The ring is irregular at both broad and local scales.
- Each atoll has one opening or two approximately opposite openings. The islands are now about 190–256 blocks across rather than roughly 500. The passages have a shallow sand floor with one water block at sea level, plus occasional small raised sandbars.
- The lagoon floor stays around Y=58 with sea level at Y=63, so the centre remains about five blocks deep. Passage floors stay near Y=62, leaving one water block above the sand. Outside the reef shelf, the ocean floor descends to about Y=20.
- Inner and outer shorelines blend smoothly into the ring and lagoon.
- The surrounding reef shelf descends over about 110 blocks. Two softened ledges remain in the shelf profile, about 1.25 and 1.0 blocks high with wider transitions.
- Each passage cuts through the ring as a shallow, sand-bottomed opening, then gradually descends into the deeper ocean beyond the atoll.

The custom density type is registered as `islands:atoll_surface` and is referenced directly by the Tiki noise settings. Three world-seeded Minecraft noise fields control cell variation and coastline irregularity. A second registered function, `islands:atoll_continents`, samples and normalizes the same atoll field at a fixed reference height, so Lagoon and Reef biome boundaries follow the atoll and its shelf instead of an unrelated noise map. Spawn search targets the higher continentalness values of the dry ring. The terrain density remains vertical while biome continentalness is horizontal.

## Original Atoll vegetation

The supplied Atoll JAR was inspected before the rewrite. Its tropical selector uses `minecraft:jungle_tree` and `minecraft:jungle_bush`, with jungle grass as the default. The current Tiki biome resources retain the jungle palette and the existing Tiki vegetation selector while the terrain system changes.

## Build

- Minecraft Java Edition 1.21.1
- NeoForge 21.1.268
- Java 21
- ModDevGradle 2.0.150

The original Atoll-derived resources remain in `resources/worldgen-resources.tar.gz`. The verified Tiki-specific overlay remains in `resources/worldgen-overrides.tar.gz`. Gradle merges both archives and then applies `src/main/resources`, so the new Tiki Atolls resources take priority without rewriting the source archives.

Run:

```powershell
python tools/validate_worldgen.py
python tools/validate_atoll_rewrite.py
.\gradlew.bat clean build
```

The validator checks resource references and the new generator configuration. A successful build does not replace an in-game inspection of coastlines, passage widths, lagoon depth, shelf transitions, and vegetation density.
