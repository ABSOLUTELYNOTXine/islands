# Islands

A data-driven **NeoForge 1.21.1** world-generation mod with Basic, Tropical and Tiki ocean presets.

## Tiki island form

The source `atoll.jar` does not contain a Tiki world preset or a separate Tiki terrain generator. The closest original source for tropical islands is its `warm_ocean` feature set:

- `island_grass` is a Minecraft disk with radius 4–8 and half-height 2.
- Tropical vegetation uses jungle trees (45%), jungle bushes (25%) and jungle grass as the default result.
- Both Tiki biomes now use that same Atoll tropical feature-stage layout.
- The Tiki-only placement reuses the original disk, makes three attempts per chunk and accepts sand only. It cannot produce the white-terracotta island type.
- The Tiki terrain mask is project-authored and uses a smaller, higher-threshold island field. It has no rare-large-island or separate coastline-detail layer.

The custom Tiki biome IDs are included in the warm-ocean floor surface rule so their raised surfaces receive the correct sand base before the Atoll disk runs.

## Other presets

- **Basic** — compact ocean islands with larger landforms allowed only as rare outliers.
- **Tropical** — compact warm-ocean islands with a separate rare-large layer.
- **Tiki** — sparse tropical islands with the original Atoll disk silhouette and no white-terracotta islands.

Air carvers remain disabled in all eleven custom ocean, lagoon and reef biomes. Custom terrain density functions do not call vanilla cave, cave entrance, noodle, cheese or canyon functions.

## Atoll resource port

The donor is `ABSOLUTELYNOTXine/islands/main/atoll.jar`. Its original configured and placed feature parameters are retained. The Tiki-only placed feature is an additional low-frequency wrapper around the original `island_grass` configured feature.

## Target and build

- Minecraft Java Edition 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge `lowcodefml` data/resource-pack mod

Run validation:

```powershell
python tools/validate_worldgen.py
```

GitHub Actions validates the resources and packages the NeoForge JAR on `windows-2022`. Actual island rarity and footprint still need fresh in-game verification.
