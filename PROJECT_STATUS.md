# Islands project status

## NeoForge 1.21.1 branch

- Branch: `neoforge-1.21.1`
- Target: Minecraft 1.21.1 / NeoForge 21.1.x / Java 21
- Distribution model: LowCodeFML data-only mod
- Three world presets: Basic, Tropical, Tiki
- CI: GitHub Actions validates worldgen JSON and builds the JAR
- Artifact name: `Islands-NeoForge-1.21.1`

## Source adaptation

- The supplied Atoll 1.21.1 worldgen features are preserved.
- Ocean biome definitions are moved out of the `minecraft` namespace into `islands`, preventing global vanilla biome overrides.
- Atoll's feature namespace is renamed to `islands`.
- Tiki Lagoon and Tiki Reef are independent copies of the source warm-ocean biomes with their own vegetation selector.
- Tropical is constrained to Lukewarm Ocean and Warm Ocean.
- Tiki is constrained to Tiki Lagoon and Tiki Reef.
- Nether and End retain vanilla generators.
- Grass and melon patches are embedded as inline PlacedFeatures inside random selectors. They point to vanilla ConfiguredFeatures and preserve vanilla placement counts, rarity and heightmaps while omitting nested biome filters. No extra wrapper registry entries are created.
- Removed the redundant `minecraft:biome` placement filter from Tiki vegetation. The user log showed that this filter caused a `Feature placement` crash with `IllegalStateException` during Tiki chunk decoration; the two Tiki biomes already gate the feature through their feature lists.

## Terrain model

- A low-frequency archipelago noise field groups islands into widely separated clusters.
- A broad contribution from that same field raises the seafloor smoothly by approximately 20 blocks for Basic and Tropical, and 24 blocks for Tiki.
- The Tiki archipelago uplift creates shallow water and a continuous sandy seabed between nearby islands; distant groups remain separated by deep ocean.
- Tiki uses a larger local island scale (`firstOctave = -6`) while keeping the same group spacing.
- A separate local island mask creates individual islands only within the raised archipelago core.
- Both seamount and island uplift are y-independent density contributions in the full 3D terrain field. This makes the landmass continuous down to the natural ocean floor instead of floating.
- The initial and final density routers use the same terrain field so the underlying support is consistent.

## Validation boundary

The CI validator checks JSON syntax, registry references, Tiki vegetation placement, Tiki island scale, the sandy shallow-shelf surface rule, and the density model. A new in-game NeoForge 1.21.1 test is still required to verify that world creation no longer crashes and to visually inspect island sizes, shallow-water width, shoreline slopes, and island-to-seafloor continuity. A successful CI build alone is not an in-game test.
