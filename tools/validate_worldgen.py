import json
import re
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

def local_registry_path(kind, resource_id):
    namespace, name = resource_id.split(":", 1) if ":" in resource_id else ("minecraft", resource_id)
    return RES / "data" / namespace / "worldgen" / kind / f"{name}.json"

json_files = sorted(RES.rglob("*.json"))
documents = {}
for path in json_files:
    value = load(path)
    if value is not None:
        documents[path] = value

pack = load(RES / "pack.mcmeta")
if not pack or pack.get("pack", {}).get("pack_format") != 48:
    errors.append("pack.mcmeta must use data pack format 48 for Minecraft 1.21.1")

neo_toml = RES / "META-INF" / "neoforge.mods.toml"
legacy_toml = RES / "META-INF" / "mods.toml"
if not neo_toml.exists():
    errors.append("Missing META-INF/neoforge.mods.toml")
else:
    metadata = neo_toml.read_text(encoding="utf-8")
    for required in ('modLoader="lowcodefml"', 'loaderVersion="[1,)"', 'modId="islands"', 'versionRange="[1.21.1,1.21.2)"', 'modId="neoforge"'):
        if required not in metadata:
            errors.append(f"NeoForge metadata missing {required}")
if legacy_toml.exists():
    errors.append("Remove Forge-only META-INF/mods.toml from the NeoForge build")

feature_dir = RES / "data" / "islands" / "worldgen" / "configured_feature"
placed_dir = RES / "data" / "islands" / "worldgen" / "placed_feature"
biome_dir = RES / "data" / "islands" / "worldgen" / "biome"
preset_dir = RES / "data" / "islands" / "worldgen" / "world_preset"
noise_dir = RES / "data" / "islands" / "worldgen" / "noise"
density_dir = RES / "data" / "islands" / "worldgen" / "density_function"
settings_dir = RES / "data" / "islands" / "worldgen" / "noise_settings"

if len(list(feature_dir.glob("*.json"))) != 10:
    errors.append("Expected 10 Atoll configured features")
if len(list(placed_dir.glob("*.json"))) != 11:
    errors.append("Expected 11 Atoll placed features")
if len(list(biome_dir.glob("*.json"))) != 11:
    errors.append("Expected 11 custom ocean, lagoon and reef biomes")

for path, document in documents.items():
    if "atoll:" in path.read_text(encoding="utf-8"):
        errors.append(f"{path.relative_to(ROOT)} still contains an atoll: reference")

for path in sorted(biome_dir.glob("*.json")):
    biome = load(path)
    if not biome:
        continue
    stages = biome.get("features", [])
    if len(stages) != 11:
        errors.append(f"{path.name} must contain 11 Minecraft 1.21.1 feature steps")
        continue
    for stage in stages:
        for feature_id in stage:
            if feature_id.startswith("islands:") and not local_registry_path("placed_feature", feature_id).exists():
                errors.append(f"{path.name} references missing placed feature {feature_id}")

for path in sorted(placed_dir.glob("*.json")):
    placed = load(path)
    if not placed:
        continue
    feature_id = placed.get("feature", "")
    if feature_id.startswith("islands:") and not local_registry_path("configured_feature", feature_id).exists():
        errors.append(f"{path.name} references missing configured feature {feature_id}")

tag_path = RES / "data" / "minecraft" / "tags" / "worldgen" / "world_preset" / "normal.json"
tag = load(tag_path) or {}
tag_values = set(tag.get("values", []))
for name in ("basic", "tropical", "tiki"):
    preset_id = f"islands:{name}"
    if preset_id not in tag_values:
        errors.append(f"{preset_id} is missing from the normal world-preset tag")
    preset_path = preset_dir / f"{name}.json"
    settings_path = settings_dir / f"{name}.json"
    if not preset_path.exists():
        errors.append(f"Missing {preset_id}")
        continue
    if not settings_path.exists():
        errors.append(f"Missing noise settings islands:{name}")
    preset = load(preset_path)
    if not preset:
        continue
    dimensions = preset.get("dimensions", {})
    for dimension in ("minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"):
        if dimension not in dimensions:
            errors.append(f"{preset_id} is missing dimension {dimension}")
    overworld = dimensions.get("minecraft:overworld", {}).get("generator", {})
    setting_id = overworld.get("settings", "")
    if setting_id.startswith("islands:") and not local_registry_path("noise_settings", setting_id).exists():
        errors.append(f"{preset_id} references missing noise settings {setting_id}")
    for biome_entry in overworld.get("biome_source", {}).get("biomes", []):
        biome_id = biome_entry.get("biome", "")
        if biome_id.startswith("islands:") and not local_registry_path("biome", biome_id).exists():
            errors.append(f"{preset_id} references missing biome {biome_id}")

for path in sorted(settings_dir.glob("*.json")):
    settings = load(path)
    if not settings:
        continue
    router = settings.get("noise_router", {})
    for key in ("final_density", "initial_density_without_jaggedness"):
        value = router.get(key)
        if isinstance(value, str) and value.startswith("islands:") and not local_registry_path("density_function", value).exists():
            errors.append(f"{path.name} references missing density function {value}")

for path in sorted(density_dir.glob("*.json")):
    density = load(path)
    if not density:
        continue
    def inspect(node):
        if isinstance(node, dict):
            noise_id = node.get("noise")
            if isinstance(noise_id, str) and noise_id.startswith("islands:") and not local_registry_path("noise", noise_id).exists():
                errors.append(f"{path.name} references missing noise {noise_id}")
            for child in node.values():
                inspect(child)
        elif isinstance(node, list):
            for child in node:
                inspect(child)
    inspect(density)


for name in ("basic", "tropical", "tiki"):
    noise_path = noise_dir / f"{name}_archipelago.json"
    noise = load(noise_path) if noise_path.exists() else None
    if not noise:
        errors.append(f"Missing {name} block-scale seabed noise")
    else:
        if noise.get("firstOctave") != 0:
            errors.append(f"{noise_path.name} must use firstOctave 0; lower octaves expand the feature into kilometre-scale terrain")
        if noise.get("amplitudes") != [1, 0.35, 0.12, 0.02]:
            errors.append(f"{noise_path.name} must retain the broad platform and weak irregular detail octaves")

    density_path = density_dir / f"{name}_archipelago.json"
    density = load(density_path) if density_path.exists() else None
    if not density:
        errors.append(f"Missing {name} seabed density profile")
        continue
    used_scales = []
    def collect_scales(node):
        if isinstance(node, dict):
            if node.get("type") == "minecraft:noise":
                used_scales.append((node.get("noise"), node.get("xz_scale")))
            for child in node.values():
                collect_scales(child)
        elif isinstance(node, list):
            for child in node:
                collect_scales(child)
    collect_scales(density)
    edge_term = density.get("argument2", {}).get("argument2", {})
    if edge_term.get("type") != "minecraft:mul" or edge_term.get("argument1", 1) > 0.02:
        errors.append(f"{density_path.name} edge variation must stay weak to keep 2–3 block rises uncommon")
    expected = [
        (f"islands:{name}_archipelago", 0.0067),
        (f"islands:{name}_archipelago", 0.035),
    ]
    for noise_id, expected_scale in expected:
        if (noise_id, expected_scale) not in used_scales:
            errors.append(f"{density_path.name} must use {noise_id} at xz_scale {expected_scale}")
    if any(scale is not None and (scale < 0.005 or scale > 0.05) for _, scale in used_scales):
        errors.append(f"{density_path.name} contains a terrain scale outside the compact seabed profile")

for path in sorted(biome_dir.glob("*.json")):
    biome = load(path)
    if biome and "minecraft:canyon" in biome.get("carvers", {}).get("air", []):
        errors.append(f"{path.name} must not carve underwater canyons into the rebuilt seabed")

normal_world_preset = RES / "data" / "minecraft" / "worldgen" / "world_preset" / "normal.json"
if normal_world_preset.exists():
    errors.append("Do not replace minecraft:normal; register custom presets via the normal preset tag")

workflow = ROOT / ".github" / "workflows" / "build.yml"
if workflow.exists():
    wf = workflow.read_text(encoding="utf-8")
    if 'java-version: "21"' not in wf:
        errors.append("Build workflow must use Java 21 for Minecraft 1.21.1")
    if "windows-2022" not in wf:
        errors.append("Build workflow must use the project's Windows runner")
    if "islands-1.21.1-" not in wf:
        errors.append("Build artifact must be versioned for Minecraft 1.21.1")

if errors:
    print("\n".join(f"ERROR: {error}" for error in errors))
    sys.exit(1)

print(f"Validated {len(json_files)} JSON resources for Minecraft 1.21.1.")
print("NeoForge lowcode metadata, 11 biomes, 21 donor features and 3 world presets are internally connected.")
