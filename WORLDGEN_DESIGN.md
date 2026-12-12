# Tiki Atolls world-generation design

## Reference scale

The PNG on the repository `main` branch is the visual reference. The previous implementation was far too large: it used a 190-256 block outer diameter, a 42-block land rim and a 32-block clear passage. Those dimensions are retired.

The new target is a compact atoll:
- outer radius around 45 blocks, with small seed-based variation;
- outer diameter generally around 85-95 blocks;
- the full land rim is 25-35 blocks wide;
- in the common two-opposite-outlet layout, each remaining land arc is approximately 70-80 blocks long between the channel edges;
- centres are about 320 blocks apart, leaving open deep water between local reef shelves.

The segment length is derived from the middle of the rim: half its circumference, minus the width of the two radial openings. It is not guessed from the outer diameter. The ring is not a perfect circle. Broad and fine noise deform both shores, while each world seed changes the position and proportions of the atoll cells.

## Lagoon and land

Sea level is Y=63. The lagoon floor is near Y=58, keeping its open water shallow. The land ring rises around Y=76. Inner and outer banks use smooth transitions so the ring does not become a vertical wall or a broad flat disk.

The inner lagoon remains a single shallow basin. Its floor must not become a deep central pit.

## Ocean passages

Each atoll has one opening or two openings placed approximately opposite each other. Their direction bends slightly.

The clear water channel is intended to vary around 10, 15 and up to 20 blocks wide. The core width is controlled independently of the softened banks, so the old 32-block channel plus extra bank width cannot return.

The ordinary passage floor is exactly Y=62 under sea level Y=63: one block of water over sand. Sparse, small sand obstacles rise to the waterline inside the channel. They are isolated patches, mostly offset from the centre, rather than continuous bars that seal the passage. The channel blends into the shallow outer reef only after it has cleared the island rim.

## Reef shelf

The shelf extends roughly 75 blocks outward from the atoll edge, then descends to the deep ocean floor near Y=20. The two residual seabed ledges are less than one block high and use wide transitions. There must be no abrupt vertical terraces or a world-wide shallow platform.

## Vegetation

Tiki Lagoon keeps its jungle-oriented feature selector, including jungle bushes, melon patches and jungle grass. The duplicate vanilla `minecraft:trees_jungle` placed feature is removed from this biome so it cannot compete with the custom trees.

Tiki's tree uses jungle logs and persistent jungle leaves. The canopy uses the supplied three-layer spheroid profile: a 7-by-7 centre layer with the specified corner trimming, and two 5-by-5 outer layers with their corners trimmed. The trunk passes through the canopy centre. This is a compact custom tree, not a vanilla jungle tree with a different name.

## Presets and verification

Only the existing Basic, Tropical and Tiki presets remain. The existing Tiki preset ID and the vanilla Nether and End dimensions are preserved.

The validator checks resource references, density parameters, passage depth and width, the custom tree registry and foliage shape, vegetation selection, and the biome modifier. A fresh in-game world is still required to judge the final silhouette, channel placement, tree spacing and visual resemblance to the PNG.
