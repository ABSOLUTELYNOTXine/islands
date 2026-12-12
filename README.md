# Islands

A NeoForge 1.21.1 wrapper around the original Atoll 1.21 world-generation resources.

## Exact Atoll generation

The donor is `atoll.jar` in this repository. The world-generation data is copied directly from that archive:

- All **10 configured features** and **11 placed features** under `data/atoll/worldgen`.
- All **9 original vanilla ocean biome definitions** under `data/minecraft/worldgen/biome`.
- The original `pack.mcmeta`.

The importer copies the source resource bytes without editing them. The validator checks every copied file byte-for-byte against `atoll.jar`.

## What this means in-game

Atoll is not an independent terrain generator and does not ship a custom world preset, noise settings, noise definitions or density functions. It uses the normal Minecraft Overworld terrain and biome source, then adds its island and vegetation features to the nine ocean biomes.

For a strict 1:1 port, the previous Basic, Tropical and Tiki custom presets, biome variants, terrain masks, noise layers and density functions have been removed. Keeping those would make the result different from the original Atoll generator.

This also means this mod does **not** create an ocean-only world. It applies Atoll's original island generation to ocean biomes in a normal Overworld. Ocean cave and canyon carvers, biome effects, spawners and all other settings remain exactly as defined by the original Atoll biome files.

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

Validate exact source parity:

```powershell
python tools/validate_worldgen.py
```

GitHub Actions validates the resource copy and packages the NeoForge JAR on `windows-2022`.
