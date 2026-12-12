# Islands project status

## Active rewrite branch

- Branch: `feature/tiki-atoll-rewrite`
- Target: Minecraft 1.21.1 / NeoForge 21.1.268 / Java 21
- Distribution: JavaFML mod with registered density functions and a custom tree feature
- Presets: Basic, Tropical, Tiki
- CI: GitHub Actions on `windows-2022`

## Tiki atoll generator

The old large-scale Tiki ring has been reduced to a compact geometry based on the PNG stored on `main`.

- Outer radius is approximately 45 blocks with small variation.
- Outer diameter is generally around 85-95 blocks.
- Land rim target is 25-35 blocks wide.
- With two opposite passages, each remaining land arc is approximately 70-80 blocks long between the passage edges.
- Atoll centres are about 320 blocks apart.
- Lagoon floor is near Y=58, land is near Y=76, sea level is Y=63 and deep ocean floor is near Y=20.
- The external reef shelf is about 75 blocks wide and its remaining two ledges are softened and reduced.

The density function creates one passage or two approximately opposite passages. Clear passage width varies around 10-20 blocks. The passage floor stays at Y=62, leaving exactly one block of water below sea level Y=63. Small isolated sand obstacles rise to the waterline without sealing the channel.

## Tiki vegetation

Tiki Lagoon uses a custom registered spheroid tree feature with jungle logs and persistent jungle leaves. Its three foliage layers follow the supplied 7-by-7 centre layer and 5-by-5 upper/lower layer trimming pattern.

The Tiki vegetation selector keeps jungle bushes, melon patches and jungle grass, but selects the custom spheroid tree instead of the vanilla jungle tree. The duplicate vanilla `minecraft:trees_jungle` biome feature is removed only from Tiki Lagoon during vegetal decoration.

## Preserved content

- Existing Basic and Tropical world generation remain unchanged.
- Existing Tiki preset ID and normal world-preset menu entry remain unchanged.
- The Nether and End keep vanilla generators.
- Original Atoll resource archives remain unchanged.

## Validation boundary

CI checks JSON and references, compact geometry limits, one-block-deep passages, sand obstacles, custom feature registration, custom foliage geometry and preserved dimensions. Build success does not prove the final world appearance. The new terrain and tree density still require a fresh in-game test against the PNG.
