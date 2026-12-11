# World generation design

## Desired Tiki landform

Tiki is built from separated archipelago groups with a Minecraft-style silhouette: broad, readable landmasses, irregular noise-shaped coastlines, and a limited number of larger islands inside each group. It should not look like a collection of tiny dots, nor should it imitate real-world coastlines with excessive detail.

Each group sits on a raised underwater shelf. Nearby islands share shallow sandy water across that shelf; the shelf edge drops more decisively toward the deep ocean. The wider group-scale noise leaves larger deep-water gaps between distant archipelagos.

## Density composition

The terrain uses two independent horizontal noise fields per preset.

- Archipelago mask: low-frequency field. Basic and Tropical retain `firstOctave = -8`; Tiki uses `firstOctave = -9` so its groups are larger and less frequent.
- Local island mask: Basic and Tropical retain `firstOctave = -5`; Tiki uses `firstOctave = -7` to form larger island masses inside a group.
- The Tiki masks retain the four-octave amplitude profile `[1.0, 0.5, 0.25, 0.125]`. This gives the large shapes visible variation without introducing a separate high-detail coastline system.

The broad Tiki seafloor contribution is:

`2.4 × clamp(2.0 × (tiki_archipelago_noise + 0.40), 0, 1)`

The 2x response sharpens the underwater rise while preserving the same approximate maximum uplift of 24 blocks. The shallows begin around the outer group mask and reach their broad raised core sooner, rather than fading through an overly long gentle slope.

Individual island land is restricted to stronger parts of a group and stronger local peaks:

`4.0 × min(clamp(tiki_archipelago_noise - 0.15, 0, 1), clamp(tiki_island_noise - 0.05, 0, 1))`

The stricter thresholds reduce scattered small islands. The lower-frequency local mask makes the remaining landmasses broader. Together, these changes aim for fewer, larger islands arranged in more widely separated groups. The exact silhouettes and spacing still need visual inspection in a generated world.

Basic and Tropical retain their existing terrain equations and scales.

Both uplift contributions are independent of Y and are added to the same density gradient in both `initial_density_without_jaggedness` and `final_density`. This keeps islands physically connected through the submerged rise to the seabed rather than making them float.

## Tiki biome feature cleanup

The Tiki preset selects only `islands:tiki_lagoon` and `islands:tiki_reef`. The Lagoon and Reef biomes were adapted from the source Lukewarm and Warm ocean biomes, which included legacy disk features such as `island_dirt`, `island_terracotta`, `island_grass`, and related filler/beach patches. Those features are removed from the Tiki biome feature lists so they cannot stamp extra legacy island fragments into the new density-generated terrain. Other presets retain their source features.

The `minecraft:canyon` carver is removed from every custom Islands ocean biome, including Basic, Tropical and Tiki. This prevents the underwater canyon/ravine carver from cutting through any of these ocean worlds; the cave and cave-extra carvers remain enabled.

## Tiki vegetation placement

`islands:vegetation_tiki` is included in the vegetation feature list of both `tiki_lagoon` and `tiki_reef`. It therefore does not need a second `minecraft:biome` placement filter. That filter caused a runtime `IllegalStateException` during 1.21.1 Tiki chunk decoration; removing the redundant filter preserves biome-scoped placement through the biome feature lists.

The random-selector subfeatures that use grass and melon patches are embedded as inline PlacedFeatures. Their inner `feature` fields reference the vanilla ConfiguredFeatures (`patch_grass_jungle`, `patch_grass`, and `patch_melon`), while the inline placement modifiers preserve vanilla counts, melon rarity, and heightmaps but omit the nested `minecraft:biome` filter. The parent biome feature list already scopes each selector. This avoids unbound configured-feature registry entries and prevents the Create World screen registry error.

## Validation boundary

The JSON validator checks the density composition, Tiki group and island scales, sharper shelf transition, land thresholds, sand surface rule, Tiki biome selection, absence of legacy Tiki island patches and canyon carvers in all Islands ocean biomes, and vegetation feature references. These checks do not replace a new-world test in a NeoForge 1.21.1 client. Island silhouettes, archipelago spacing, shallow-water width, underwater slopes, and island-to-seafloor continuity still require visual inspection in-game.
