import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "src" / "main" / "resources"
errors = []

def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{path.relative_to(ROOT)}: invalid JSON: {exc}")
        return None

def registry_file(kind, resource_id):
    namespace, name = resource_id.split(":", 1) if ":" in resource_id else ("minecraft", resource_id)
    return RES / "data" / namespace / "worldgen" / kind / f"{name}.json"

json_files = sorted(RES.rglob("*.json"))
documents = {}
for path in json_files:
    value = load(path)
    if value is not None:
        documents[path] = value

pack = load(RES / "pack.mcmeta")
if not pack or pack.get("pack", {}).get("pack_format") != 15:
    errors.append("pack.mcmeta must use data pack format 15 for Minecraft 1.20.1")

mods_toml = RES / "META-INF" / "mods.toml"
if not mods_toml.exists() or 'modLoader="lowcodefml"' not in mods_toml.read_text(encoding="utf-8"):
    errors.append("Missing Forge 1.20.1 lowcodefml mod metadata")

feature_dir = RES / "data" / "islands" / "worldgen" / "configured_feature"
placed_dir = RES / "data" / "islands" / "worldgen" / "placed_feature"
biome_dir = RES / "data" / "islands" / "worldgen" / "biome"
preset_dir = RES / "data" / "islands" / "worldgen" / "world_preset"
noise_dir = RES / "data" / "islands" / "worldgen" / "noise"
density_dir = RES / "data" / "islands" / "worldgen" / "density_function"
settings_dir = RES / "data" / "islands" / "worldgen" / "noise_settings"

if len(list(feature_dir.glob("*.json"))) != 10:
    errors.append("Expected 10 Atoll-derived configured features")
if len(list(placed_dir.glob("*.json"))) != 11:
    errors.append("Expected 11 Atoll-derived placed features")
if len(list(biome_dir.glob("*.json"))) != 11:
    errors.append("Expected 11 custom ocean/lagoon/reef biomes")

if (RES / "data" / "minecraft" / "worldgen" / "biome").exists():
    errors.append("Do not override vanilla biome registry entries; use islands namespace")

for path, doc in documents.items():
    text = path.read_text(encoding="utf-8")
    if "atoll:" in text:
        errors.append(f"{path.relative_to(ROOT)} still contains an atoll: reference")
    if "minecraft:ore_diamond_medium" in text:
        errors.append(f"{path.relative_to(ROOT)} references a feature absent from 1.20.1")

for path in sorted(biome_dir.glob("*.json")):
    biome = load(path)
    if not biome:
        continue
    stages = biome.get("features", [])
    if len(stages) != 11:
        errors.append(f"{path.name} must contain the 11 Minecraft 1.20.1 feature steps")
        continue
    for stage in stages:
        for feature_id in stage:
            if feature_id.startswith("islands:") and not registry_file("placed_feature", feature_id).exists():
                errors.append(f"{path.name} references missing placed feature {feature_id}")

for path in sorted(placed_dir.glob("*.json")):
    placed = load(path)
    if not placed:
        continue
    feature_id = placed.get("feature", "")
    if feature_id.startswith("islands:") and not registry_file("configured_feature", feature_id).exists():
        errors.append(f"{path.name} references missing configured feature {feature_id}")

presets = ["basic", "tropical", "tiki"]
tag = load(RES / "data" / "minecraft" / "tags" / "worldgen" / "world_preset" / "normal.json") or {}
tag_values = set(tag.get("values", []))
for name in presets:
    preset_id = f"islands:{name}"
    preset_path = preset_dir / f"{name}.json"
    settings_path = settings_dir / f"{name}.json"
    if not preset_path.exists():
        errors.append(f"Missing world preset {preset_id}")
        continue
    if not settings_path.exists():
        errors.append(f"Missing noise settings islands:{name}")
    if preset_id not in tag_values:
        errors.append(f"{preset_id} is not added to the normal world-preset tag")
    preset = load(preset_path)
    if not preset:
        continue
    dimensions = preset.get("dimensions", {})
    for dimension in ("minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"):
        if dimension not in dimensions:
            errors.append(f"{preset_id} is missing dimension {dimension}")
    overworld = dimensions.get("minecraft:overworld", {}).get("generator", {})
    settings_id = overworld.get("settings", "")
    if settings_id.startswith("islands:") and not registry_file("noise_settings", settings_id).exists():
        errors.append(f"{preset_id} references missing noise settings {settings_id}")
    for entry in overworld.get("biome_source", {}).get("biomes", []):
        biome_id = entry.get("biome", "")
        if biome_id.startswith("islands:") and not registry_file("biome", biome_id).exists():
            errors.append(f"{preset_id} references missing biome {biome_id}")

for path in sorted(settings_dir.glob("*.json")):
    setting = load(path)
    if not setting:
        continue
    for key in ("final_density", "initial_density_without_jaggedness"):
        ref = setting.get("noise_router", {}).get(key)
        if isinstance(ref, str) and ref.startswith("islands:") and not registry_file("density_function", ref).exists():
            errors.append(f"{path.name} references missing density function {ref}")

for path in sorted(density_dir.glob("*.json")):
    density = load(path)
    if not density:
        continue
    def inspect(node):
        if isinstance(node, dict):
            noise_id = node.get("noise")
            if isinstance(noise_id, str) and noise_id.startswith("islands:") and not registry_file("noise", noise_id).exists():
                errors.append(f"{path.name} references missing noise {noise_id}")
            for value in node.values():
                inspect(value)
        elif isinstance(node, list):
            for value in node:
                inspect(value)
    inspect(density)

if errors:
    print("\n".join(f"ERROR: {item}" for item in errors))
    sys.exit(1)

print(f"Validated {len(json_files)} JSON resources.")
print("11 custom biomes, 21 Atoll-derived features, 3 world presets and 3 ocean terrain profiles are internally connected.")
