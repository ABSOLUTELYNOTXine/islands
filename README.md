# Islands

A NeoForge 1.21.1 mod that combines the original Atoll island-generation data with three selectable ocean-biome world presets.

## Original Atoll generation

The donor is `atoll.jar` in this repository. The importer copies these source resources without changing their bytes:

- 10 configured features and 11 placed features under `data/atoll/worldgen`.
- All 9 original vanilla ocean biome definitions under `data/minecraft/worldgen/biome`.
- The original `pack.mcmeta`.

The validator compares every imported resource byte-for-byte against the donor archive.

## World types

The mod provides three selectable presets:

- **Basic** uses all 9 original Atoll ocean biome definitions.
- **Tropical** uses only deep lukewarm, lukewarm and warm ocean biomes.
- **Tiki** uses only the original warm ocean biome, so lukewarm-ocean generation cannot appear in this preset.

All three presets use Minecraft's original `minecraft:overworld` noise settings. Island shapes, placement attempts, block filters, height limits, vegetation features, biome settings, carvers and spawners therefore come from the original Atoll/Minecraft resources rather than project-authored replacements.

The preset definitions are small wrappers around those exact resources. They are not copied from Atoll, because the original Atoll archive does not contain Basic, Tropical or Tiki world presets.

## Important terrain distinction

Atoll itself keeps the normal Overworld terrain generator. These presets keep that same terrain generator and change the biome source to the selected ocean biomes. They do not add a separate ocean-only noise generator. Adding an ocean-only terrain profile would require custom noise settings and would no longer be a 1:1 copy of Atoll's terrain generation, because Atoll does not ship such settings.

## Source and validation

- Source archive: `atoll.jar`
- Source SHA-256: `3bb2641f41015a148d005f7b9947c89053d6879caa7b3dadcaa26b1d4ec985d7`
- Minecraft Java Edition 1.21.1
- NeoForge 21.1.x
- Java 21
- NeoForge `lowcodefml` data/resource-pack mod

Re-import the original resources:

```powershell
python tools/import_atoll_worldgen.py
```

Validate source parity and all three presets:

```powershell
python tools/validate_worldgen.py
```

GitHub Actions validates the resource copy and packages the NeoForge JAR on `windows-2022`.
