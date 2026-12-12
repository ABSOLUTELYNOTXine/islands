# Tiki Atolls world-generation design

## Terrain field

Tiki Atolls no longer uses the old archipelago mask plus local island mask as its terrain equation. The preset uses one registered density function, `islands:atoll_surface`, which evaluates a target surface height for each X/Z position and converts it into a vertical density.

Three world-seeded Minecraft noise fields control per-cell variation, broad coastline shape and finer edge detail. The layout sample is deliberately offset from the exact grid lattice so different world seeds produce different cell positions and atoll parameters. A separate `islands:atoll_continents` function samples the same atoll at the fixed Y=30 reference height and normalizes that value, making the Lagoon/Reef biome boundary follow the atoll and outer shelf without changing with vertical biome sampling. Lagoon water remains positive but lower than the dry ring, allowing the world preset's spawn target to prefer the raised land rim. This prevents unrelated biome noise from cutting across the lagoon and ring.

## Atoll placement and shape

A jittered grid places one atoll centre per large cell. The cell noise gives each atoll a repeatable radius, ring width, orientation, passage count and noise phases. Neighbouring atolls are separated by deeper ocean gaps while their outer shelves remain broad.

The outer and inner ring edges combine low-frequency and fine noise. This avoids a perfect circle without turning the atoll into unrelated blobs. The ring width varies from cell to cell around an 88-block default. Inner and outer shore transitions each span roughly one quarter of the local ring width, leaving a broad but clearly defined land rim between them.

## Lagoon

Sea level is Y=63. The lagoon target floor is Y=58 with only small horizontal variation. The outer deep-ocean floor is around Y=20, roughly 43 blocks below sea level. This keeps the open water in the centre shallow instead of creating a deep central basin.

The inner shore rises gradually from the lagoon floor to the land ring. The same surface profile controls the full vertical mass, so the floor and ring do not float independently.

## Passages

Each atoll chooses one passage or two passages. The two-passage case points the openings in approximately opposite directions, with a small angular offset. Each passage has a broad, slightly meandering corridor with a 22-block half-width (about 44 blocks of clear core) and softened edges. The land ring is removed along that corridor and its floor gradually descends from the lagoon into the surrounding ocean.

## Reef shelf

The shelf starts outside the outer beach and descends toward the deep-ocean floor over a broad horizontal distance. The previous hard density terraces are replaced by two much smaller and wider transitions. Their contributions are about 1.5 and 1.2 blocks, with wider gradients rather than abrupt steps.

The shelf remains local to an atoll. It does not turn the entire world into one continuous shallow platform.

## Surfaces and vegetation

The Tiki Atolls surface rule places grass on elevated land, dirt below dry land, and sand on beaches and underwater floors. Existing Tiki Lagoon and Tiki Reef biome features remain the vegetation and decoration source.

The supplied Atoll JAR uses the tropical selector entries `minecraft:jungle_tree` and `minecraft:jungle_bush`. It uses `minecraft:trees_savanna` in Lukewarm Ocean, so Tiki Lagoon keeps its jungle adaptation rather than inheriting savanna trees.

## Verification

The JSON validator checks the new preset, router and density parameters. The Java build verifies that the custom codec and mod registration compile. The final shape still needs a fresh in-game world test: visual review must confirm ring continuity, one/two outlet frequency, channel width, lagoon depth, shoreline smoothness, sand layers, shelf transitions and tree density.
