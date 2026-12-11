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

            if not has_multiplier(density, 2.0):
                fail(f"{path}: missing the broad ~20-block seamount uplift contribution")
            if not has_multiplier(density, 4.0):
                fail(f"{path}: missing the separate island uplift contribution")

            group_path = f"data/islands/worldgen/noise/{preset}_archipelago_mask.json"
            island_path = f"data/islands/worldgen/noise/{preset}_island_mask.json"
            group_noise = data.get(group_path)
            island_noise = data.get(island_path)

            if not isinstance(group_noise, dict) or not isinstance(island_noise, dict):
                fail(f"{path}: missing archipelago or island noise definition")
            elif group_noise.get("firstOctave", 0) >= island_noise.get("firstOctave", 0):
                fail(f"{path}: archipelago mask must be lower frequency than local island mask")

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
        f"Validated {len(json_names)} JSON resources; pack format 48; "
        "world preset references and two-scale archipelago/seamount terrain are valid."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
