# World generation design

## Tiki archipelago layout

Tiki should read as groups of islands, not isolated islands and not one continuous mega-island. The archipelago mask uses `firstOctave = -6`, while the local island mask uses `firstOctave = -5`. The closer group scale increases the number of groups; the slightly finer local mask allows several separate island forms within each group.

Both masks keep amplitudes `[1.0, 0.5, 0.25, 0.125]`. The island density thresholds remain `-0.1` for the group core and `-0.22` for the local island mask.

## Mostly smooth seabed with occasional block steps

The broad shelf is primarily a continuous rise:

`1.8 × clamp(tiki_archipelago_noise + 0.40, 0, 1)`

Two optional steps are added only at selected contours of the group mask:

- At normalized group-mask value `0.32`, add `0.3` density.
- At normalized group-mask value `0.72`, add another `0.3` density.

Each `0.3` increment is roughly 3 vertical blocks with the current density gradient. Most of the shelf remains smooth; the occasional contour transitions produce Minecraft-style ledges. The combined maximum remains approximately `2.4` density, or 24 blocks of uplift.

Basic and Tropical retain their previous density composition and group scales.

## Sandy tropical beaches

Tiki Lagoon and Tiki Reef keep sand across the underwater shelf. The inland grass cutoff is raised from Y=65 to Y=68, and the dirt cutoff from Y=62 to Y=65. This extends the sandy band several blocks higher along the shoreline, making a wider tropical beach without painting the whole island sand. Dry land still receives grass above the beach band and dirt underneath.

## Tiki Lagoon vegetation and colors

Tiki Lagoon was adapted from an ocean biome that still had savanna vegetation references. The remaining `minecraft:trees_savanna` and `minecraft:patch_grass_savanna` entries are replaced with `minecraft:trees_jungle` and `minecraft:patch_grass_jungle`. The lagoon's grass tint is set to jungle green (`0x59C93C`) and its foliage tint to `0x30BB0B`. The water vegetation remains warm-ocean themed.

Tiki Reef keeps its existing warm-ocean underwater vegetation and jungle ground-cover profile.

## Consistent feature ordering across Tiki biomes

Minecraft builds a shared feature-placement order from the features used by each biome in a generation step. The Tiki Lagoon and Tiki Reef lists must therefore preserve the same relative order for features they share. Both now place `islands:vegetation_tiki` before `minecraft:patch_grass_jungle`. Previously, Lagoon used the opposite order from Reef, creating a `FeatureSorter` cycle and crashing chunk decoration with `Feature order cycle found`. The validator now constructs the ordering graph for all Islands biome feature lists and rejects cycles before the JAR is built.

## Resource layering and compatibility

The baseline worldgen archive is retained unchanged. A small overlay archive contains the four Tiki-specific replacements: Lagoon biome, Tiki noise settings, and the two Tiki masks. Gradle expands the baseline before the overlay; the CI validator loads the same merged resource view.

The Tiki shelf and island uplift remain Y-independent and identical in `initial_density_without_jaggedness` and `final_density`, keeping the land connected to the seabed. The Tiki biomes do not run the old disk island-patch features. Canyon carvers remain disabled in all custom Islands ocean biomes, while cave carvers are retained.

## Validation boundary

The CI validator checks the two Tiki noise scales, the mostly smooth shelf with exactly two optional 3-block steps, grass/dirt/sand surface layers and beach cutoffs, jungle vegetation and color tints in Tiki Lagoon, absence of inherited savanna features and legacy island patches, and canyon carvers disabled across all Islands ocean biomes. In-game inspection is still required to confirm actual group spacing, beach width, vegetation density and terrain silhouettes.
