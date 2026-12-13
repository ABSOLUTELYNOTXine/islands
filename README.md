# Islands

NeoForge 1.21.1 island world presets using the recovered ocean density profile with smaller horizontal island forms.

## World types

- **Basic:** all nine ocean biomes.
- **Tropical:** deep lukewarm, lukewarm and warm ocean.
- **Tiki:** warm ocean only.

All three presets use `islands:ocean_overworld` as their active terrain settings. They do not use the vanilla `minecraft:overworld` terrain router.

## Terrain generation

The legacy island density chain is the actual terrain generator, not a second generator placed over vanilla continents. Its narrow custom continentalness range (`-0.205` to `-0.155`) replaces the vanilla continentalness field, so ordinary vanilla continent terrain is not mixed into the islands.

The original density chain remains intact: `continents → factor/offset → depth → sloped_cheese → final_density`. Only the horizontal sampling scale in `continents.json` changes: `xz_scale` goes from `0.75` to `4.0`. This samples the same noise at four times the previous frequency. Broad horizontal features should therefore be roughly one quarter of their previous width, rather than the slight reduction in alpha.3. The amplitude, clamp range, splines, vertical density and surface rules remain unchanged.

Island placement is continuous and deterministic from the original noise field. There is no copied-column overlay, no second vanilla terrain pass and no artificial 400-block tile boundary.

## Original Atoll resources

The donor is `atoll.jar`. The importer and validator preserve all 21 original Atoll configured/placed feature files, all nine original Minecraft ocean biome files and `pack.mcmeta` byte-for-byte. Custom ocean biome variants only disable air carvers.

## Build

- Minecraft Java 1.21.1
- NeoForge 21.1.x
- Java 21
- Gradle 8.14.3

Run:

```powershell
python tools/import_atoll_worldgen.py
python tools/validate_worldgen.py
gradle build --no-daemon
```

GitHub Actions validates resources and builds on `windows-2022`. A successful build confirms validation and compilation, not the final in-game island shape.
