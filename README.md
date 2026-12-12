# Islands

A data-driven **NeoForge 1.21.1** world-generation mod with three ocean-biome presets: Basic, Tropical and Tiki.

## Island terrain

The three presets use ocean-focused terrain profiles rather than the vanilla continent-scale terrain shape.

- **Basic** — scattered islands with larger landforms possible but deliberately rare.
- **Tropical** — scattered warm-ocean islands, also with a very rare larger-island layer.
- **Tiki** — smaller, lower atoll-style islands only. It has no large-island noise layer.

The profiles use a vertical seabed baseline with compact two-dimensional island masks. Separate high-frequency detail perturbs shorelines. Basic and Tropical include a high-threshold, low-frequency term that can enlarge only a small number of island groups. Tiki omits that term completely.

## Cave removal

Air carvers are disabled in all eleven custom ocean biomes. The custom terrain density functions also avoid vanilla cave, cave-entrance, noodle, cheese and canyon density functions. This removes the large exposed cave openings shown in the recent test screenshots instead of merely hiding them with surface decoration.

## Atoll resource port

The source is `ABSOLUTELYNOTXine/islands/main/atoll.jar`. Its ten configured features and eleven placed features are retained, including disk sizes, placement counts, height ranges, block predicates, water-depth filters and vegetation selectors.

The donor is a data-only feature/biome-decoration mod. It does not supply the separate island-world terrain profile, so the compact terrain mask is project-authored while the island surface features remain ported from the donor.

## Target and build

- Minecraft Java Edition 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge `lowcodefml` data/resource-pack mod

Run validation:

```powershell
python tools/validate_worldgen.py
```

GitHub Actions validates the resources and packages the NeoForge JAR on `windows-2022`. Fresh in-game worlds are still needed to tune actual island spacing, maximum footprint and the lack of large Tiki landmasses.
