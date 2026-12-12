# Islands project status

## Active rewrite branch

- Branch: `feature/tiki-atoll-rewrite`
- Target: Minecraft 1.21.1 / NeoForge 21.1.x / Java 21
- Distribution: JavaFML mod with a custom registered density function
- Current presets: Basic, Tropical, Tiki
- CI: GitHub Actions on `windows-2022`

## Generator architecture

The former Tiki two-scale island-group density field is retained only as legacy source material. Tiki Atolls uses `islands:atoll_surface`, registered in `BuiltInRegistries.DENSITY_FUNCTION_TYPE`.

The function:
- chooses a deterministic jittered grid cell for each horizontal position, with per-world variation sampled from the Minecraft noise system;
- varies outer radius and ring width per cell; the outer diameter is usually 190–256 blocks with a 42-block default rim;
- adds broad and fine world-seeded noise to the ring edges;
- builds a lagoon floor near Y=58, a one-block-deep passage floor near Y=62, an outer ocean floor near Y=20 and a land ring around Y=76;
- creates one outlet or two near-opposite outlets with about 32 blocks of clear passage core plus softened banks;
- bends the outlets slightly instead of producing perfectly straight cuts;
- blends the inner shore, outer shore and surrounding shelf;
- keeps two softened external-shelf ledges of about 1.25 and 1.0 blocks with widened transitions.

The existing `islands:tiki` world preset now uses the new `islands:tiki_atolls` noise settings. A separate `islands:atoll_continents` density type samples and normalizes the terrain profile at the fixed Y=30 reference height, keeping the Lagoon and Reef biome boundary aligned with the generated atoll and reef shelf. The spawn target favours the high continentalness values of the dry ring. It uses the existing Tiki Lagoon and Tiki Reef biome definitions, while preserving the existing Tiki entry in the normal world-preset selector. The old island-group density field remains unused by this preset.

## Retained source material

- `resources/worldgen-resources.tar.gz` remains the original Atoll-derived resource baseline.
- `resources/worldgen-overrides.tar.gz` remains the last verified Tiki vegetation and biome overlay.
- `src/main/resources` is merged after both archives and supplies the new noise settings, world preset, preset tag and JavaFML metadata.
- Basic and Tropical keep their previous noise settings and biome resources.

## Vegetation provenance

The supplied `atoll.jar` tropical selector uses `minecraft:jungle_tree` and `minecraft:jungle_bush`, with `minecraft:patch_grass_jungle` as its default. Lukewarm Ocean separately uses `minecraft:trees_savanna` and the lukewarm bush selector. Tiki keeps its jungle-oriented biome setup rather than reintroducing the savanna tree set.

## Validation boundary

CI validates the original resource baseline, new preset and noise settings, custom density codec configuration, biome references, lagoon depth range, ring dimensions, passage settings and preserved Nether/End dimensions. In-game inspection is still required for actual appearance, including the number and placement of openings, ring continuity, sand coverage, beach width, shelf smoothing and vegetation density.
