from __future__ import annotations

import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "resources" / "worldgen-resources.tar.gz"
errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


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
            for required in ('modLoader="lowcodefml"', 'loaderVersion="[1,)"', 'modId="islands"', 'version="1.0.0"', 'versionRange="[1.21.1]"'):
                if required not in toml:
                    fail(f"neoforge.mods.toml: missing {required}")

        for n in names:
            if n.startswith("data/minecraft/worldgen/biome/"):
                fail(f"Vanilla biome override is forbidden: {n}")

        placed_names = {
            Path(n).stem for n in names
            if n.startswith("data/islands/worldgen/placed_feature/") and n.endswith(".json")
        }
        configured_names = {
            Path(n).stem for n in names
            if n.startswith("data/islands/worldgen/configured_feature/") and n.endswith(".json")
        }
        biome_names = {
            Path(n).stem for n in names
            if n.startswith("data/islands/worldgen/biome/") and n.endswith(".json")
        }
        noise_names = {
            Path(n).stem for n in names
            if n.startswith("data/islands/worldgen/noise/") and n.endswith(".json")
        }
        settings_names = {
            Path(n).stem for n in names
            if n.startswith("data/islands/worldgen/noise_settings/") and n.endswith(".json")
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
            stack = [obj.get("noise_router", {})]
            while stack:
                node = stack.pop()
                if isinstance(node, dict):
                    ref = node.get("noise")
                    if isinstance(ref, str) and ref.startswith("islands:") and ref.split(":", 1)[1] not in noise_names:
                        fail(f"{name}: missing noise parameter {ref}")
                    stack.extend(node.values())
                elif isinstance(node, list):
                    stack.extend(node)

        for preset in ("basic", "tropical", "tiki"):
            path = f"data/islands/worldgen/world_preset/{preset}.json"
            obj = data.get(path)
            if not isinstance(obj, dict):
                fail(f"Missing or invalid world preset: {path}")
                continue
            dims = obj.get("dimensions", {})
            if set(dims) != {"minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"}:
                fail(f"{path}: must preserve overworld, nether and end")
            gen = dims.get("minecraft:overworld", {}).get("generator", {})
            setting = gen.get("settings", "")
            if setting.startswith("islands:") and setting.split(":", 1)[1] not in settings_names:
                fail(f"{path}: missing noise settings {setting}")
            ids = {entry.get("biome") for entry in gen.get("biome_source", {}).get("biomes", [])}
            if not ids:
                fail(f"{path}: no biome entries")
            for ref in ids:
                if isinstance(ref, str) and ref.startswith("islands:") and ref.split(":", 1)[1] not in biome_names:
                    fail(f"{path}: missing biome {ref}")
            if preset == "tropical" and ids != {"islands:lukewarm_ocean", "islands:warm_ocean"}:
                fail(f"{path}: Tropical must contain only Lukewarm Ocean and Warm Ocean")
            if preset == "tiki" and ids != {"islands:tiki_lagoon", "islands:tiki_reef"}:
                fail(f"{path}: Tiki must contain only Tiki Lagoon and Tiki Reef")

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

    print(f"Validated {len(json_names)} JSON resources; pack format 48; all three world presets and custom references are present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
