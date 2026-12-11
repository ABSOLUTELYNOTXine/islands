# World generation design

## Desired Tiki landform

Tiki should read like a Minecraft archipelago: several islands grouped within swimming distance of one another, with a visible shelf between them and deeper ocean between groups. Island silhouettes should be broad and irregular, but simplified enough to fit Minecraft's block terrain. Avoid single oversized sand platforms and photorealistic coastline shaping.

## Group and island scales

Tiki uses two horizontal noise masks:

- Archipelago mask: `firstOctave = -7`. This is a higher spatial frequency than the failed `-9` layout, so group centres are closer together and no single group dominates such a large area.
- Local island mask: `firstOctave = -6`. This creates distinct island masses inside each group.
- Both masks retain amplitudes `[1.0, 0.5, 0.25, 0.125]`.

The island land contribution retains the original thresholds:

`4.0 × min(clamp(tiki_archipelago_noise - 0.10, 0, 1), clamp(tiki_island_noise - 0.22, 0, 1))`

This avoids the permissive thresholds from the failed update and preserves separation between islands within a group.

## Block-stepped seafloor

The broad Tiki shelf remains capped at approximately 24 blocks of uplift. Instead of using a continuous ramp, it quantizes the normalized archipelago mask into nine levels:

`0.0, 0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1, 2.4`

Each density increment of `0.3` corresponds to approximately three vertical blocks with the current density gradient. That produces distinct Minecraft-style underwater ledges instead of a smooth geological slope. Nearby islands still share the shallow shelf; the gaps between distant groups remain deep.

Basic and Tropical retain their existing terrain-density composition and noise scales.

Both the shelf and island contributions remain independent of Y and are included identically in `initial_density_without_jaggedness` and `final_density`. The terrain therefore stays connected from the island through the underwater ledges to the original seabed.

## Land surfaces and vegetation

The inherited surface rule previously replaced every exposed floor with sand. That meant the islands did not receive grass or dirt, so normal tree and ground-cover features had no suitable land surface.

All three noise settings now use surface layers above the preliminary terrain surface:
- Grass block on higher, dry land.
- Dirt beneath the dry surface so vegetation has ordinary soil.
- Sand at low shorelines and on underwater seabeds, preserving the Tiki sandy shallows.

The surface rule is protected by `above_preliminary_surface` so it applies to terrain surfaces rather than painting the floors of deep noise caves.

Tiki Lagoon and Tiki Reef keep their existing vegetation feature lists and the dedicated `islands:vegetation_tiki` selector. The older Lukewarm/Warm disk island patches remain excluded from Tiki, because the density terrain now creates the islands directly.

## Ocean carvers

The `minecraft:canyon` carver is disabled in all custom Islands ocean biomes. Cave and cave-extra carvers remain enabled.

## Validation boundary

The CI validator checks density equivalence between the initial and final routers, Tiki mask scales and thresholds, all nine shelf levels, grass/dirt/sand surface layers, biome feature references, absence of legacy Tiki island patches, and canyon carvers disabled across all Islands ocean biomes. A new NeoForge 1.21.1 world still needs in-game inspection for actual island silhouettes, spacing, terrace height, vegetation, and shallow-water widths.
