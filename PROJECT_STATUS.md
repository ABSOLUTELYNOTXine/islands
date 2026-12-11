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

## Terrain model

- A low-frequency archipelago noise field groups islands into widely separated clusters.
- A broader contribution from that same field raises the seafloor smoothly by up to approximately 20 blocks beneath each cluster.
- A separate, higher-frequency island mask creates individual islands only within the raised archipelago core.
- The Tiki preset uses finer island-scale noise for more varied island chains, without making the archipelago groups themselves more frequent.
- Both seamount and island uplift are y-independent density contributions in the full 3D terrain field. This makes the landmass continuous down to the natural ocean floor instead of floating.
- The initial and final density routers use the same terrain field so the underlying support is consistent.

## Validation boundary

The new resource model and internal references are checked in CI. GitHub Actions still needs to compile/package the JAR, and an actual NeoForge 1.21.1 client test must verify registry loading, world preset visibility, player spawn, terrain spacing, smooth underwater slopes, and island-to-seafloor continuity.
