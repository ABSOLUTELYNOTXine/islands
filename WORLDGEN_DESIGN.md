# World generation design

## Desired landform

Islands appear as separated groups in an otherwise continuous ocean. Each group sits on a broad, gently rising underwater highland. Individual islands emerge from the upper part of that highland, and all land is continuously connected to the original seabed.

For Tiki, islands inside each group are deliberately larger, and the shared highland forms a shallow sandy shelf in the water between nearby islands. This shelf belongs to the local archipelago group; it does not extend across the deep-ocean gaps separating distant groups.

## Density composition

The terrain uses two independent horizontal noise fields per preset.

- Archipelago mask: low-frequency field with `firstOctave = -8`. It controls both the broad seafloor uplift and the large-scale spacing between groups.
- Local island mask: higher-frequency field, constrained to the positive core of the archipelago mask. It creates several separate island forms within one group.

The broad seafloor contribution is:

`uplift × clamp(archipelagoNoise + 0.40, 0, 1)`

The island contribution is:

`4.0 × min(clamp(archipelagoNoise - 0.10, 0, 1), clamp(islandNoise - 0.22, 0, 1))`

The broad uplift is 2.0 for Basic and Tropical (approximately 20 blocks), and 2.4 for Tiki (approximately 24 blocks). With sea level at Y=63 and the existing vertical density gradient, the Tiki group core therefore rises into shallow water while its shoulders slope gradually toward deeper ocean. The Tiki surface rule uses sand for the exposed floor, including the underwater shelf.

Tiki's local island mask uses `firstOctave = -6`, compared with `-5` for Basic and Tropical. This reduces the local noise frequency so individual Tiki islands occupy larger areas, without increasing the frequency of archipelago groups.

Both uplift contributions are independent of Y and are added to the same density gradient in both `initial_density_without_jaggedness` and `final_density`. This is what guarantees a connected terrain mass from the island surface through the seamount/shelf to the seabed.

## Tiki vegetation placement

`islands:vegetation_tiki` is included in the vegetation feature list of both `tiki_lagoon` and `tiki_reef`. It therefore does not need a second `minecraft:biome` placement filter. That filter caused a runtime `IllegalStateException` during 1.21.1 Tiki chunk decoration; removing the redundant filter preserves biome-scoped placement through the biome feature lists.

The random-selector subfeatures that use grass and melon patches are embedded as inline PlacedFeatures. Their inner `feature` fields reference the vanilla ConfiguredFeatures (`patch_grass_jungle`, `patch_grass`, and `patch_melon`), while the inline placement modifiers preserve vanilla counts, melon rarity, and heightmaps but omit the nested `minecraft:biome` filter. The parent biome feature list already scopes each selector. This also avoids treating a PlacedFeature ID as a ConfiguredFeature ID, which otherwise leaves an unbound configured-feature registry entry and prevents the Create World screen from loading.

## Validation boundary

The JSON validator checks the density composition, Tiki scale, sand surface rule, biome feature references, and absence of the crashing Tiki biome filter. These checks do not replace a new-world test in a NeoForge 1.21.1 client. Island outlines, distances, shallow-water width, and underwater slope still require visual inspection in-game.
