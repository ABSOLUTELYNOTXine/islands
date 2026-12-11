from __future__ import annotations

import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "resources" / "worldgen-resources.tar.gz"
errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def walk(node):
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk(value)


def has_multiplier(node, amount: float) -> bool:
    return any(
        item.get("type") == "minecraft:mul" and item.get("argument1") == amount
        for item in walk(node)
        if isinstance(item, dict)
    )


def main() -> int:
    if not ARCHIVE.is_file():
        print(f"Missing resource archive: {ARCHIVE}")
        return 1

    with tarfile.open(ARCHIVE, "r:gz") as archive:
        members = {m.name: m for m in archive.getmembers() if m.isfile()}
        names = set(members)
        json_names = sorted(n for n in names if n.endswith(".json"))
        data: dict[str, object] = {}

        for name in json_names:
            try:
                data[name] = json.loads(archive.extractfile(name).read().decode("utf-8"))
            except Exception as exc:
                fail(f"{name}: invalid JSON: {exc}")

        try:
            pack = json.loads(archive.extractfile("pack.mcmeta").read().decode("utf-8"))
            if pack.get("pack", {}).get("pack_format") != 48:
                fail("pack.mcmeta: Minecraft 1.21.1 requires pack_format 48")
        except Exception as exc:
            fail(f"pack.mcmeta: invalid or missing: {exc}")

        toml_path = "META-INF/neoforge.mods.toml"
        if toml_path not in names:
            fail("Missing META-INF/neoforge.mods.toml")
        else:
            toml = archive.extractfile(toml_path).read().decode("utf-8")
            for required in (
                'modLoader="lowcodefml"',
                'loaderVersion="[1,)"',
                'modId="islands"',
                'version="1.0.0"',
                'versionRange="[1.21.1]"',
            ):
                if required not in toml:
                    fail(f"neoforge.mods.toml: missing {required}")

        for name in names:
            if name.startswith("data/minecraft/worldgen/biome/"):
                fail(f"Vanilla biome override is forbidden: {name}")

        placed_names = {
            Path(name).stem for name in names
            if name.startswith("data/islands/worldgen/placed_feature/") and name.endswith(".json")
        }
        configured_names = {
            Path(name).stem for name in names
            if name.startswith("data/islands/worldgen/configured_feature/") and name.endswith(".json")
        }
        biome_names = {
            Path(name).stem for name in names
            if name.startswith("data/islands/worldgen/biome/") and name.endswith(".json")
        }
        noise_names = {
            Path(name).stem for name in names
            if name.startswith("data/islands/worldgen/noise/") and name.endswith(".json")
        }
        settings_names = {
            Path(name).stem for name in names
            if name.startswith("data/islands/worldgen/noise_settings/") and name.endswith(".json")
        }

        for name, obj in data.items():
            if not name.startswith("data/islands/worldgen/biome/") or not isinstance(obj, dict):
                continue
            for index, stage in enumerate(obj.get("features", [])):
                for ref in stage:
                    if isinstance(ref, str) and ref.startswith("islands:") and ref.split(":", 1)[1] not in placed_names:
                        fail(f"{name}: feature step {index} references missing placed feature {ref}")

        for name, obj in data.items():
            if not name.startswith("data/islands/worldgen/placed_feature/") or not isinstance(obj, dict):
                continue
            ref = obj.get("feature", "")
            if isinstance(ref, str) and ref.startswith("islands:") and ref.split(":", 1)[1] not in configured_names:
                fail(f"{name}: missing configured feature {ref}")

        # Tiki's vegetation is already selected by both Tiki biome feature lists.
        # A second biome placement filter crashes in the 1.21.1 feature decorator.
        tiki_vegetation_path = "data/islands/worldgen/placed_feature/vegetation_tiki.json"
        tiki_vegetation = data.get(tiki_vegetation_path)
        if not isinstance(tiki_vegetation, dict):
            fail(f"Missing or invalid placed feature: {tiki_vegetation_path}")
        else:
            if any(item.get("type") == "minecraft:biome" for item in tiki_vegetation.get("placement", []) if isinstance(item, dict)):
                fail("vegetation_tiki must not use minecraft:biome; its Tiki biomes already gate the feature")

        for biome in ("tiki_lagoon", "tiki_reef"):
            path = f"data/islands/worldgen/biome/{biome}.json"
            obj = data.get(path)
            if not isinstance(obj, dict) or not any(
                "islands:vegetation_tiki" in stage for stage in obj.get("features", [])
            ):
                fail(f"{path}: must include islands:vegetation_tiki in its biome feature list")

        selector_requirements = {
            "vegetation_cold": {"islands:nested_patch_grass_jungle"},
            "vegetation_lukewarm": {"islands:nested_patch_grass"},
            "vegetation_tropical": {"islands:nested_patch_grass_jungle"},
            "vegetation_tiki": {
                "islands:nested_patch_grass_jungle",
                "islands:nested_patch_melon",
            },
        }
        unsafe_nested_features = {
            "minecraft:patch_grass_jungle",
            "minecraft:patch_grass",
            "minecraft:patch_melon",
        }
        for selector, required in selector_requirements.items():
            path = f"data/islands/worldgen/configured_feature/{selector}.json"
            obj = data.get(path)
            if not isinstance(obj, dict):
                fail(f"{path}: missing vegetation selector")
                continue
            config = obj.get("config", {})
            refs = {config.get("default", {}).get("feature")}
            refs.update(
                item.get("feature")
                for item in config.get("features", [])
                if isinstance(item, dict)
            )
            missing = required - refs
            if missing:
                fail(f"{path}: missing safe nested placed features {sorted(missing)}")
            unsafe = unsafe_nested_features & refs
            if unsafe:
                fail(f"{path}: unsafe nested placed features remain: {sorted(unsafe)}")

        nested_wrapper_rules = {
            "nested_patch_grass_jungle": {
                "feature": "minecraft:patch_grass_jungle",
                "modifier_types": [
                    "minecraft:count",
                    "minecraft:in_square",
                    "minecraft:heightmap",
                ],
                "first_key": "count",
                "first_value": 25,
                "heightmap": "WORLD_SURFACE_WG",
            },
            "nested_patch_grass": {
                "feature": "minecraft:patch_grass",
                "modifier_types": [
                    "minecraft:count",
                    "minecraft:in_square",
                    "minecraft:heightmap",
                ],
                "first_key": "count",
                "first_value": 5,
                "heightmap": "WORLD_SURFACE_WG",
            },
            "nested_patch_melon": {
                "feature": "minecraft:patch_melon",
                "modifier_types": [
                    "minecraft:rarity_filter",
                    "minecraft:in_square",
                    "minecraft:heightmap",
                ],
                "first_key": "chance",
                "first_value": 6,
                "heightmap": "MOTION_BLOCKING",
            },
        }
        for wrapper, expected in nested_wrapper_rules.items():
            path = f"data/islands/worldgen/placed_feature/{wrapper}.json"
            obj = data.get(path)
            if not isinstance(obj, dict):
                fail(f"{path}: missing safe nested placed-feature wrapper")
                continue
            modifiers = obj.get("placement", [])
            if obj.get("feature") != expected["feature"]:
                fail(f"{path}: wrong configured feature reference")
            actual_types = [
                item.get("type") for item in modifiers if isinstance(item, dict)
            ]
            if actual_types != expected["modifier_types"]:
                fail(f"{path}: placement modifiers do not match the original safe placement rules")
            if modifiers and modifiers[0].get(expected["first_key"]) != expected["first_value"]:
                fail(f"{path}: original count/chance was not preserved")
            if not modifiers or modifiers[-1].get("heightmap") != expected["heightmap"]:
                fail(f"{path}: original heightmap placement was not preserved")
            if any(
                isinstance(item, dict) and item.get("type") == "minecraft:biome"
                for item in modifiers
            ):
                fail(f"{path}: nested placed feature must not apply its own minecraft:biome filter")

        for name, obj in data.items():
            if not name.startswith("data/islands/worldgen/noise_settings/") or not isinstance(obj, dict):
                continue
            router = obj.get("noise_router", {})
            for item in walk(router):
                ref = item.get("noise") if isinstance(item, dict) else None
                if isinstance(ref, str) and ref.startswith("islands:") and ref.split(":", 1)[1] not in noise_names:
                    fail(f"{name}: missing noise parameter {ref}")

        for preset in ("basic", "tropical", "tiki"):
            path = f"data/islands/worldgen/world_preset/{preset}.json"
            obj = data.get(path)
            if not isinstance(obj, dict):
                fail(f"Missing or invalid world preset: {path}")
                continue

            dimensions = obj.get("dimensions", {})
            if set(dimensions) != {"minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"}:
                fail(f"{path}: must preserve overworld, nether and end")

            generator = dimensions.get("minecraft:overworld", {}).get("generator", {})
            setting = generator.get("settings", "")
            if setting.startswith("islands:") and setting.split(":", 1)[1] not in settings_names:
                fail(f"{path}: missing noise settings {setting}")

            biome_ids = {entry.get("biome") for entry in generator.get("biome_source", {}).get("biomes", [])}
            if not biome_ids:
                fail(f"{path}: no biome entries")

            for ref in biome_ids:
                if isinstance(ref, str) and ref.startswith("islands:") and ref.split(":", 1)[1] not in biome_names:
                    fail(f"{path}: missing biome {ref}")

            if preset == "tropical" and biome_ids != {"islands:lukewarm_ocean", "islands:warm_ocean"}:
                fail(f"{path}: Tropical must contain only Lukewarm Ocean and Warm Ocean")

            if preset == "tiki" and biome_ids != {"islands:tiki_lagoon", "islands:tiki_reef"}:
                fail(f"{path}: Tiki must contain only Tiki Lagoon and Tiki Reef")

        for preset in ("basic", "tropical", "tiki"):
            path = f"data/islands/worldgen/noise_settings/{preset}.json"
            settings = data.get(path)
            if not isinstance(settings, dict):
                fail(f"Missing or invalid noise settings: {path}")
                continue

            router = settings.get("noise_router", {})
            expected_group = f"islands:{preset}_archipelago_mask"
            expected_islands = f"islands:{preset}_island_mask"
            continents = router.get("continents", {})

            if continents.get("noise") != expected_group:
                fail(f"{path}: continents must use the low-frequency archipelago mask")

            density = router.get("initial_density_without_jaggedness")
            final_density = router.get("final_density")
            if density != final_density:
                fail(f"{path}: initial and final density fields must match")

            density_refs = {
                item.get("noise")
                for item in walk(density)
                if isinstance(item, dict) and isinstance(item.get("noise"), str)
            }
            if expected_group not in density_refs or expected_islands not in density_refs:
                fail(f"{path}: density must combine group and local island masks")

            expected_shelf_multiplier = 2.4 if preset == "tiki" else 2.0
            if not has_multiplier(density, expected_shelf_multiplier):
                rise = "~24-block shallow Tiki shelf" if preset == "tiki" else "~20-block seamount uplift"
                fail(f"{path}: missing the broad {rise} contribution")
            if not has_multiplier(density, 4.0):
                fail(f"{path}: missing the separate island uplift contribution")

            group_path = f"data/islands/worldgen/noise/{preset}_archipelago_mask.json"
            island_path = f"data/islands/worldgen/noise/{preset}_island_mask.json"
            group_noise = data.get(group_path)
            island_noise = data.get(island_path)

            if not isinstance(group_noise, dict) or not isinstance(island_noise, dict):
                fail(f"{path}: missing archipelago or island noise definition")
            else:
                if group_noise.get("firstOctave", 0) >= island_noise.get("firstOctave", 0):
                    fail(f"{path}: archipelago mask must be lower frequency than local island mask")
                if preset == "tiki" and island_noise.get("firstOctave") > -6:
                    fail(f"{path}: Tiki local island mask must use firstOctave -6 or lower for large islands")

            if preset == "tiki":
                surface = settings.get("surface_rule", {})
                has_sand = any(
                    item.get("Name") == "minecraft:sand"
                    for item in walk(surface)
                    if isinstance(item, dict)
                )
                if not has_sand:
                    fail(f"{path}: Tiki shallow seabed must retain a sand surface")

        tag = data.get("data/minecraft/tags/worldgen/world_preset/normal.json")
        required = {"islands:basic", "islands:tropical", "islands:tiki"}
        if not isinstance(tag, dict) or not required.issubset(set(tag.get("values", []))):
            fail("normal world_preset tag must include Basic, Tropical and Tiki")

        for name in json_names:
            raw = archive.extractfile(name).read().decode("utf-8")
            if "atoll:" in raw:
                fail(f"{name}: stale atoll namespace reference")

    if errors:
        print("\n".join(errors))
        return 1

    print(
        f"Validated {len(json_names)} JSON resources; pack format 48; world preset references, "
        "Tiki vegetation placement, large-island scale, and sand-shelf terrain are valid."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
