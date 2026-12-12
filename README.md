# Islands

A data-driven **NeoForge 1.21.1** world-generation mod with Basic, Tropical and Tiki ocean presets.

## Tiki terrain and islands

Tiki no longer uses the previous high-frequency mask that produced a broad underwater shelf and isolated vertical peaks.

- The island mask uses the low-frequency `islands:tiki_islands` noise at `xz_scale: 0.012`, with progressively weaker detail octaves.
- The density curve keeps the surrounding seabed deep through most of the noise range, then raises terrain near the upper range through an uneven continuous slope into the island surface.
- There is no separate rare-large-island layer and no 1-in-8 placed-feature filter. Island frequency is controlled by the terrain mask, not by randomly suppressing surface decoration.
- This terrain profile is authored for this project. The original Atoll JAR does **not** contain noise settings, density functions, noise definitions or a world preset, so this profile is not claimed to be copied from Atoll.
- The profile is intended for compact, infrequent islands around the requested scale. Noise does not enforce an absolute maximum diameter, so final dimensions still require in-game sampling.

## Atoll feature port

The donor is `ABSOLUTELYNOTXine/islands/main/atoll.jar`.

The original Atoll tropical grass disk geometry and state provider are retained for Tiki:

- Uniform radius **4–8** and half-height **2**.
- **50** placement attempts.
- Original in-square placement, ocean-floor heightmap, Y offset, Y=65–76 range and biome check.
- The Tiki-specific copy excludes `minecraft:white_terracotta` from the configured-feature target. Its placed-feature block predicate accepts sand only. This prevents white-terracotta terrain from being converted into Tiki grass while preserving the disk dimensions and placement logic.
- Tropical vegetation remains the original selector: 45% jungle trees, 25% jungle bushes and default jungle grass.

Atoll contains configured/placed features and nine ocean biome definitions, but no Tiki preset or terrain generator. The terrain profile is therefore separate from the exact Atoll feature port.

## Other presets

- **Basic** — compact ocean islands with larger landforms allowed only as rare outliers.
- **Tropical** — compact warm-ocean islands with a separate rare-large layer.
- **Tiki** — sparse tropical islands, with no separate large-island layer.

Air carvers remain disabled in all eleven custom ocean, lagoon and reef biomes.

## Target and build

- Minecraft Java Edition 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge `lowcodefml` data/resource-pack mod

Run validation:

```powershell
python tools/validate_worldgen.py
```

GitHub Actions validates the resources and packages the NeoForge JAR on `windows-2022`. A fresh in-game Tiki world is required to verify island size and frequency.
