# Project status

## Target

- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge lowcodefml data/resource-pack mod

## Tiki island frequency correction

The previous Tiki wrapper incorrectly changed the original Atoll placed-feature count from 50 to 3, and changed its block filter. This reduced the number of overlapping disk placements and made islands appear as tiny patches. That was the wrong way to make islands rare.

The new Tiki placement restores the original Atoll tropical island chain in full:

- Original `island_grass` configured disk: radius 4–8, half-height 2.
- Original placed-feature count: 50 attempts.
- Original in-square, ocean-floor heightmap, Y offset, block filter, absolute height range Y=65–76 and biome check.
- No changes to the original placement chain.

The only additional Tiki modifier is `minecraft:rarity_filter` with chance 8, inserted before the original chain. It gates the island group by chunk; it does not change the island size or the number of placements in an eligible chunk. Approximately one in eight chunks passes this filter.

Tiki biomes continue to use the Atoll tropical vegetation stage and do not include the separate white-terracotta or lukewarm island features.

## Other generation

- Basic and Tropical retain their compact island masks and rare-large-island layers.
- All eleven custom biomes have empty air-carver lists.
- The three terrain density functions avoid vanilla cave and continental density-function references.

## Atoll port and validation

- Donor: `ABSOLUTELYNOTXine/islands/main/atoll.jar`.
- Ten original configured features and eleven original placed features remain intact.
- The Tiki wrapper is validated against the original Atoll `island_grass` placement chain; the only allowed difference is the first 1-in-8 chunk rarity filter.
- Validation checks original disk radius, half-height, count 50, and all original placement modifiers.

A successful CI build verifies static resources and packaging. A fresh in-game Tiki world is required to verify the final island frequency.
