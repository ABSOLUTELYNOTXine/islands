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

## Validation boundary

JSON syntax and internal custom references pass the local validator. GitHub Actions must still compile/package the JAR, and an actual NeoForge 1.21.1 client test must verify datapack registry loading, world preset visibility, player spawn, and generated terrain.
