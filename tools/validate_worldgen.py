from __future__ import annotations

import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE_ARCHIVE = ROOT / "resources" / "worldgen-resources.tar.gz"
OVERLAY_ARCHIVE = ROOT / "resources" / "worldgen-overrides.tar.gz"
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


def contains_noise(node, noise_name: str) -> bool:
    return any(
        isinstance(item, dict)
        and item.get("type") == "minecraft:noise"
        and item.get("noise") == noise_name
        for item in walk(node)
    )


def has_noise_offset(node, noise_name: str, offset: float) -> bool:
    return any(
        isinstance(item, dict)
        and item.get("type") == "minecraft:add"
        and item.get("argument2") == offset
        and contains_noise(item.get("argument1"), noise_name)
        for item in walk(node)
    )


def has_intermittent_tiki_steps(node) -> bool:
    steps = [
        item
        for item in walk(node)
        if isinstance(item, dict)
        and item.get("type") == "minecraft:range_choice"
        and item.get("when_in_range") == 0.3
        and item.get("max_exclusive") == 1.000001
        and contains_noise(item.get("input"), "islands:tiki_archipelago_mask")
    ]
    thresholds = sorted(item.get("min_inclusive") for item in steps)
    return thresholds == [0.32, 0.72] and has_multiplier(node, 1.8)


def find_feature_order_cycle(data, biome_ids) -> list[tuple[int, str]]:
    edges: dict[tuple[int, str], set[tuple[int, str]]] = {}
    indegree: dict[tuple[int, str], int] = {}

    for biome_id in biome_ids:
        if not isinstance(biome_id, str) or ":" not in biome_id:
            continue
        namespace, path = biome_id.split(":", 1)
        name = f"data/{namespace}/worldgen/biome/{path}.json"
        obj = data.get(name)
        if not isinstance(obj, dict):
            continue
        for step_index, stage in enumerate(obj.get("features", [])):
            nodes = [
                (step_index, ref)
                for ref in stage
                if isinstance(ref, str)
            ]
            for node in nodes:
                edges.setdefault(node, set())
                indegree.setdefault(node, 0)
            for source, target in zip(nodes, nodes[1:]):
                if source == target or target in edges[source]:
                    continue
                edges[source].add(target)
                indegree[target] += 1

    ready = [node for node, degree in indegree.items() if degree == 0]
    processed = 0
    while ready:
        node = ready.pop()
        processed += 1
        for target in edges[node]:
            indegree[target] -= 1
            if indegree[target] == 0:
                ready.append(target)

    if processed == len(indegree):
        return []
    return sorted(
        (node for node, degree in indegree.items() if degree > 0),
        key=lambda node: (node[0], node[1]),
    )


def surface_block_names(surface) -> set[str]:
    return {
        item.get("Name")
        for item in walk(surface)
        if isinstance(item, dict) and isinstance(item.get("Name"), str)
    }


def main() -> int:
    for archive_path in (BASE_ARCHIVE, OVERLAY_ARCHIVE):
        if not archive_path.is_file():
            print(f"Missing resource archive: {archive_path}")
            return 1

    with tarfile.open(BASE_ARCHIVE, "r:gz") as base_archive, tarfile.open(OVERLAY_ARCHIVE, "r:gz") as overlay_archive:
        members = {
            member.name: (base_archive, member)
            for member in base_archive.getmembers() if member.isfile()
        }
        for member in overlay_archive.getmembers():
            if member.isfile():
                members[member.name] = (overlay_archive, member)

        source_resources = ROOT / "src" / "main" / "resources"
        source_files = {
            path.relative_to(source_resources).as_posix(): path
            for path in source_resources.rglob("*")
            if path.is_file()
        }
        names = set(members) | set(source_files)

        def read_resource(name: str):
            source_path = source_files.get(name)
            if source_path is not None:
                return source_path.open("rb")
            source_archive, member = members[name]
            return source_archive.extractfile(member)
        json_names = sorted(n for n in names if n.endswith(".json"))
        data: dict[str, object] = {}

        for name in json_names:
            try:
                data[name] = json.loads(read_resource(name).read().decode("utf-8"))
            except Exception as exc:
                fail(f"{name}: invalid JSON: {exc}")

        for preset in ("basic", "tropical", "tiki"):
            preset_path = f"data/islands/worldgen/world_preset/{preset}.json"
            preset_obj = data.get(preset_path)
            if not isinstance(preset_obj, dict):
                continue
            generator = preset_obj.get("dimensions", {}).get("minecraft:overworld", {}).get("generator", {})
            biome_ids = {
                entry.get("biome")
                for entry in generator.get("biome_source", {}).get("biomes", [])
                if isinstance(entry, dict)
            }
            feature_cycle = find_feature_order_cycle(data, biome_ids)
            if feature_cycle:
                details = ", ".join(
                    f"step {step}: {feature}" for step, feature in feature_cycle[:20]
                )
                fail(f"{preset} preset has a Minecraft FeatureSorter cycle: {details}")

        try:
            pack = json.loads(read_resource("pack.mcmeta").read().decode("utf-8"))
            if pack.get("pack", {}).get("pack_format") != 48:
                fail("pack.mcmeta: Minecraft 1.21.1 requires pack_format 48")
        except Exception as exc:
            fail(f"pack.mcmeta: invalid or missing: {exc}")

        toml_path = "META-INF/neoforge.mods.toml"
        if toml_path not in names:
            fail("Missing META-INF/neoforge.mods.toml")
        else:
            toml = read_resource(toml_path).read().decode("utf-8")
            for required in (
                'modLoader="javafml"',
                'loaderVersion="[1,)"',
                'modId="islands"',
                'version="1.1.0"',
                'versionRange="[21.1.268,)"',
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

        for path, obj in data.items():
            if path.startswith("data/islands/worldgen/biome/") and isinstance(obj, dict):
                if "minecraft:canyon" in obj.get("carvers", {}).get("air", []):
                    fail(f"{path}: underwater canyon carver must be disabled in all Islands ocean biomes")

        legacy_tiki_island_features = {
            "islands:island_dirt",
            "islands:island_grass",
            "islands:island_terracotta",
            "islands:island_terracotta_filler",
            "islands:island_stone",
            "islands:island_stone_filler",
            "islands:beach_sand",
            "islands:beach_gravel",
        }
        for biome in ("tiki_lagoon", "tiki_reef"):
            path = f"data/islands/worldgen/biome/{biome}.json"
            obj = data.get(path)
            if not isinstance(obj, dict) or not any(
                "islands:vegetation_tiki" in stage for stage in obj.get("features", [])
            ):
                fail(f"{path}: must include islands:vegetation_tiki in its biome feature list")
                continue

            tiki_feature_refs = {
                ref for stage in obj.get("features", []) for ref in stage
                if isinstance(ref, str)
            }
            legacy_refs = tiki_feature_refs & legacy_tiki_island_features
            if legacy_refs:
                fail(f"{path}: legacy Lukewarm/Warm island patch features must not run in Tiki: {sorted(legacy_refs)}")

        lagoon = data.get("data/islands/worldgen/biome/tiki_lagoon.json")
        if isinstance(lagoon, dict):
            lagoon_refs = {
                ref for stage in lagoon.get("features", []) for ref in stage
                if isinstance(ref, str)
            }
            for forbidden in ("minecraft:trees_savanna", "minecraft:patch_grass_savanna"):
                if forbidden in lagoon_refs:
                    fail(f"tiki_lagoon: inherited Savanna/Lukewarm feature {forbidden} must be removed")
            for required in ("minecraft:trees_jungle", "minecraft:patch_grass_jungle"):
                if required not in lagoon_refs:
                    fail(f"tiki_lagoon: missing tropical jungle feature {required}")
            effects = lagoon.get("effects", {})
            if effects.get("grass_color") != 0x59C93C:
                fail("tiki_lagoon: grass tint must use the jungle-green palette")
            if effects.get("foliage_color") != 0x30BB0B:
                fail("tiki_lagoon: foliage tint must match the jungle-green palette")

        nested_selector_rules = {
            "vegetation_cold": {
                "default_feature": "minecraft:patch_grass_jungle",
                "modifier_types": ["minecraft:count", "minecraft:in_square", "minecraft:heightmap"],
                "first_key": "count",
                "first_value": 25,
                "heightmap": "WORLD_SURFACE_WG",
                "inline_candidates": set(),
            },
            "vegetation_lukewarm": {
                "default_feature": "minecraft:patch_grass",
                "modifier_types": ["minecraft:count", "minecraft:in_square", "minecraft:heightmap"],
                "first_key": "count",
                "first_value": 5,
                "heightmap": "WORLD_SURFACE_WG",
                "inline_candidates": set(),
            },
            "vegetation_tropical": {
                "default_feature": "minecraft:patch_grass_jungle",
                "modifier_types": ["minecraft:count", "minecraft:in_square", "minecraft:heightmap"],
                "first_key": "count",
                "first_value": 25,
                "heightmap": "WORLD_SURFACE_WG",
                "inline_candidates": set(),
            },
            "vegetation_tiki": {
                "default_feature": "minecraft:patch_grass_jungle",
                "modifier_types": ["minecraft:count", "minecraft:in_square", "minecraft:heightmap"],
                "first_key": "count",
                "first_value": 25,
                "heightmap": "WORLD_SURFACE_WG",
                "inline_candidates": {"minecraft:patch_melon"},
            },
        }
        for selector, expected in nested_selector_rules.items():
            path = f"data/islands/worldgen/configured_feature/{selector}.json"
            obj = data.get(path)
            if not isinstance(obj, dict) or obj.get("type") != "minecraft:random_selector":
                fail(f"{path}: missing random vegetation selector")
                continue
            config = obj.get("config", {})
            default = config.get("default")
            if not isinstance(default, dict):
                fail(f"{path}: default nested patch must be an inline PlacedFeature")
                continue
            if default.get("feature") != expected["default_feature"]:
                fail(f"{path}: default inline feature must reference configured feature {expected['default_feature']}")
            modifiers = default.get("placement", [])
            modifier_types = [item.get("type") for item in modifiers if isinstance(item, dict)]
            if modifier_types != expected["modifier_types"]:
                fail(f"{path}: default nested patch placement modifiers do not match vanilla")
            if not modifiers or modifiers[0].get(expected["first_key"]) != expected["first_value"]:
                fail(f"{path}: default nested patch count was not preserved")
            if not modifiers or modifiers[-1].get("heightmap") != expected["heightmap"]:
                fail(f"{path}: default nested patch heightmap was not preserved")
            if any(isinstance(item, dict) and item.get("type") == "minecraft:biome" for item in modifiers):
                fail(f"{path}: inline nested patch must not repeat the parent biome filter")

            inline_refs = set()
            for entry in config.get("features", []):
                if not isinstance(entry, dict):
                    fail(f"{path}: malformed random-selector candidate")
                    continue
                feature = entry.get("feature")
                if isinstance(feature, dict):
                    nested_ref = feature.get("feature")
                    inline_refs.add(nested_ref)
                    if nested_ref not in expected["inline_candidates"]:
                        fail(f"{path}: unexpected inline configured feature {nested_ref}")
                    nested_modifiers = feature.get("placement", [])
                    if any(isinstance(item, dict) and item.get("type") == "minecraft:biome" for item in nested_modifiers):
                        fail(f"{path}: inline nested candidate must not repeat the parent biome filter")
                    if nested_ref == "minecraft:patch_melon":
                        types = [item.get("type") for item in nested_modifiers if isinstance(item, dict)]
                        if types != ["minecraft:rarity_filter", "minecraft:in_square", "minecraft:heightmap"]:
                            fail(f"{path}: melon placement modifiers do not match vanilla")
                        if not nested_modifiers or nested_modifiers[0].get("chance") != 6:
                            fail(f"{path}: melon rarity was not preserved")
                        if not nested_modifiers or nested_modifiers[-1].get("heightmap") != "MOTION_BLOCKING":
                            fail(f"{path}: melon heightmap was not preserved")
                elif isinstance(feature, str):
                    if feature.startswith("islands:") and feature.split(":", 1)[1] not in placed_names:
                        fail(f"{path}: missing referenced placed feature {feature}")
                else:
                    fail(f"{path}: candidate feature must be a placed-feature reference or inline placed feature")

            if inline_refs != expected["inline_candidates"]:
                fail(f"{path}: inline candidate set mismatch; expected {sorted(expected['inline_candidates'])}, got {sorted(inline_refs)}")

        for obsolete in ("nested_patch_grass", "nested_patch_grass_jungle", "nested_patch_melon"):
            if obsolete in placed_names:
                fail(f"Obsolete {obsolete} placed feature must not be registered; nested patches are inline PlacedFeatures")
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

            if preset != "tiki" and not has_multiplier(density, 2.0):
                fail(f"{path}: missing the broad ~20-block seamount uplift contribution")
            if not has_multiplier(density, 4.0):
                fail(f"{path}: missing the separate island uplift contribution")

            surface = settings.get("surface_rule", {})
            blocks = surface_block_names(surface)
            for required_block in ("minecraft:grass_block", "minecraft:dirt", "minecraft:sand"):
                if required_block not in blocks:
                    fail(f"{path}: surface rule must include {required_block} for usable land and sandy seabed")
            if not any(
                isinstance(item, dict) and item.get("type") == "minecraft:above_preliminary_surface"
                for item in walk(surface)
            ):
                fail(f"{path}: surface rule must protect land layers with above_preliminary_surface")

            group_path = f"data/islands/worldgen/noise/{preset}_archipelago_mask.json"
            island_path = f"data/islands/worldgen/noise/{preset}_island_mask.json"
            group_noise = data.get(group_path)
            island_noise = data.get(island_path)

            if not isinstance(group_noise, dict) or not isinstance(island_noise, dict):
                fail(f"{path}: missing archipelago or island noise definition")
            else:
                if group_noise.get("firstOctave", 0) >= island_noise.get("firstOctave", 0):
                    fail(f"{path}: archipelago mask must be lower frequency than local island mask")
                if preset == "tiki":
                    if group_noise.get("firstOctave") != -6:
                        fail(f"{path}: Tiki archipelago mask must use firstOctave -6 for closer groups")
                    if island_noise.get("firstOctave") != -5:
                        fail(f"{path}: Tiki local island mask must use firstOctave -5 to form groups of islands")

            if preset == "tiki":
                if not has_intermittent_tiki_steps(density):
                    fail(f"{path}: Tiki shelf must retain a smooth base rise with only two occasional 0.3-density steps")
                if not has_noise_offset(density, "islands:tiki_archipelago_mask", -0.1):
                    fail(f"{path}: Tiki island land must use the original archipelago-core threshold")
                if not has_noise_offset(density, "islands:tiki_island_mask", -0.22):
                    fail(f"{path}: Tiki islands must use the original local-island threshold")

                surface = settings.get("surface_rule", {})
                y_anchors = {
                    item.get("anchor", {}).get("absolute")
                    for item in walk(surface)
                    if isinstance(item, dict) and item.get("type") == "minecraft:y_above"
                }
                if not {65, 68}.issubset(y_anchors):
                    fail(f"{path}: Tiki beach band must extend 3 blocks above the earlier shoreline cutoffs")

        tag = data.get("data/minecraft/tags/worldgen/world_preset/normal.json")
        required = {"islands:basic", "islands:tropical", "islands:tiki_atolls"}
        if not isinstance(tag, dict) or not required.issubset(set(tag.get("values", []))):
            fail("normal world_preset tag must include Basic, Tropical and Tiki")

        for name in json_names:
            raw = read_resource(name).read().decode("utf-8")
            if "atoll:" in raw:
                fail(f"{name}: stale atoll namespace reference")

    if errors:
        print("\n".join(errors))
        return 1

    print(
        f"Validated {len(json_names)} JSON resources; pack format 48; world preset references, "
        "legacy Basic/Tropical/Tiki data, merged Tiki Atolls resources, lagoon vegetation, "
        "land soil, canyon-free ocean biomes, and sandy seabeds are valid."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
