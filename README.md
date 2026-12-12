# Islands

A data-driven **NeoForge 1.21.1** world-generation mod with Basic, Tropical and Tiki ocean presets.

## Tiki island generation

Tiki uses the original Atoll tropical warm-ocean island feature without shrinking the island shape:

- The original `island_grass` configured disk remains radius **4–8** with half-height **2**.
- Its original placed-feature chain is preserved: **50 placement attempts**, in-square distribution, ocean-floor heightmap, original vertical offset, original block filter, original Y=65–76 range and biome check.
- The only Tiki-specific change is a `minecraft:rarity_filter` with chance `8`, placed before the original chain. This makes only about one in eight chunks eligible for an island group; in an eligible chunk, the original 50 attempts and original disk geometry are unchanged.
- Tropical vegetation remains the original Atoll selector: 45% jungle trees, 25% jungle bushes and default jungle grass.
- Tiki uses no `island_terracotta`, `island_terracotta_filler`, or lukewarm island features, so the separate white-terracotta island type is not generated.

The Atoll source has no Tiki preset or separate Tiki terrain generator. Tiki uses its original tropical island feature layout with a frequency-only wrapper.

## Other presets

- **Basic** — compact ocean islands with larger landforms allowed only as rare outliers.
- **Tropical** — compact warm-ocean islands with a separate rare-large layer.
- **Tiki** — original Atoll tropical island geometry and distribution inside eligible chunks, with island groups appearing less often.

Air carvers remain disabled in all eleven custom ocean, lagoon and reef biomes. Custom terrain density functions do not call vanilla cave, cave entrance, noodle, cheese or canyon functions.

## Atoll resource port

The donor is `ABSOLUTELYNOTXine/islands/main/atoll.jar`. Its original configured and placed feature parameters are retained. The Tiki-only placement wrapper adds only the chunk rarity filter; the original placement chain remains identical.

## Target and build

- Minecraft Java Edition 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge `lowcodefml` data/resource-pack mod

Run validation:

```powershell
python tools/validate_worldgen.py
```

GitHub Actions validates the resources and packages the NeoForge JAR on `windows-2022`. Actual island group frequency still needs fresh in-game verification.
