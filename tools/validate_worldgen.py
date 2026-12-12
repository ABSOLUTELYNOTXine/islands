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

def registry_path(kind, resource_id):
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

metadata_path = RES / "META-INF" / "neoforge.mods.toml"
legacy_metadata = RES / "META-INF" / "mods.toml"
if not metadata_path.exists():
    errors.append("Missing META-INF/neoforge.mods.toml")
else:
    metadata = metadata_path.read_text(encoding="utf-8")
    for required in (
        'modLoader="lowcodefml"',
        'loaderVersion="[1,)"',
        'modId="islands"',
        'version="1.21.1-1.0.3"',
        'versionRange="[1.21.1,1.21.2)"',
        'modId="neoforge"',
    ):
        if required not in metadata:
            errors.append(f"NeoForge metadata missing {required}")
if legacy_metadata.exists():
    errors.append("Remove Forge-only META-INF/mods.toml")

feature_dir = RES / "data" / "islands" / "worldgen" / "configured_feature"
placed_dir = RES / "data" / "islands" / "worldgen" / "placed_feature"
biome_dir = RES / "data" / "islands" / "worldgen" / "biome"
preset_dir = RES / "data" / "islands" / "worldgen" / "world_preset"
settings_dir = RES / "data" / "islands" / "worldgen" / "noise_settings"
density_dir = RES / "data" / "islands" / "worldgen" / "density_function"
noise_dir = RES / "data" / "islands" / "worldgen" / "noise"

if len(list(feature_dir.glob("*.json"))) != 10:
    errors.append("Expected 10 Atoll configured features")
if len(list(placed_dir.glob("*.json"))) != 11:
    errors.append("Expected 11 Atoll placed features")
if len(list(biome_dir.glob("*.json"))) != 11:
    errors.append("Expected 11 custom ocean, lagoon and reef biomes")

for path in json_files:
    if "atoll:" in path.read_text(encoding="utf-8"):
        errors.append(f"{path.relative_to(ROOT)} still contains an atoll: reference")

biomes = {}
for path in sorted(biome_dir.glob("*.json")):
    biome = load(path)
    if not biome:
        continue
    biomes[path.stem] = biome
    stages = biome.get("features", [])
    if len(stages) != 11:
        errors.append(f"{path.name} must contain 11 Minecraft 1.21.1 feature steps")
        continue
    if biome.get("carvers", {}).get("air", []) != []:
        errors.append(f"{path.name} must have no air carvers; cave openings are disabled")
    for stage in stages:
        for feature_id in stage:
            if feature_id.startswith("islands:") and not registry_path("placed_feature", feature_id).exists():
                errors.append(f"{path.name} references missing placed feature {feature_id}")

for path in sorted(placed_dir.glob("*.json")):
    placed = load(path)
    if not placed:
        continue
    feature_id = placed.get("feature", "")
    if feature_id.startswith("islands:") and not registry_path("configured_feature", feature_id).exists():
        errors.append(f"{path.name} references missing configured feature {feature_id}")

feature_graphs = {}
for biome_name, biome in biomes.items():
    for step_index, stage in enumerate(biome.get("features", [])):
        graph = feature_graphs.setdefault(step_index, {})
        for index, earlier in enumerate(stage):
            graph.setdefault(earlier, set())
            for later in stage[index + 1:]:
                graph[earlier].add(later)
                graph.setdefault(later, set())

def find_cycle(graph):
    state = {}
    stack = []
    def visit(node):
        state[node] = 1
        stack.append(node)
        for following in graph.get(node, set()):
            if state.get(following) == 1:
                start = stack.index(following)
                return stack[start:] + [following]
            if state.get(following, 0) == 0:
                found = visit(following)
                if found:
                    return found
        stack.pop()
        state[node] = 2
        return None
    for node in graph:
        if state.get(node, 0) == 0:
            found = visit(node)
            if found:
                return found
    return None

for step_index, graph in feature_graphs.items():
    cycle = find_cycle(graph)
    if cycle:
        errors.append(f"Feature order cycle in feature step {step_index}: {' -> '.join(cycle)}")

tag_path = RES / "data" / "minecraft" / "tags" / "worldgen" / "world_preset" / "normal.json"
tag = load(tag_path) or {}
tag_values = set(tag.get("values", []))
expected_scales = {
    "basic": {"islands:basic_islands": 0.018, "islands:basic_coast_detail": 0.065, "islands:basic_rare_large": 0.0055},
    "tropical": {"islands:tropical_islands": 0.019, "islands:tropical_coast_detail": 0.065, "islands:tropical_rare_large": 0.0055},
    "tiki": {"islands:tiki_islands": 0.031, "islands:tiki_coast_detail": 0.065},
}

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
        errors.append(f"Missing noise settings {preset_id}")
        continue

    preset = load(preset_path)
    settings = load(settings_path)
    if not preset or not settings:
        continue

    dimensions = preset.get("dimensions", {})
    for dimension in ("minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"):
        if dimension not in dimensions:
            errors.append(f"{preset_id} is missing dimension {dimension}")

    overworld = dimensions.get("minecraft:overworld", {}).get("generator", {})
    if overworld.get("settings") != preset_id:
        errors.append(f"{preset_id} must reference its own noise settings")
    for biome_entry in overworld.get("biome_source", {}).get("biomes", []):
        biome_id = biome_entry.get("biome", "")
        if biome_id.startswith("islands:") and not registry_path("biome", biome_id).exists():
            errors.append(f"{preset_id} references missing biome {biome_id}")

    router = settings.get("noise_router", {})
    expected_density = f"islands:{name}_terrain"
    for key in ("final_density", "initial_density_without_jaggedness"):
        if router.get(key) != expected_density:
            errors.append(f"{name}.json noise_router.{key} must reference {expected_density}")

    density_path = density_dir / f"{name}_terrain.json"
    density = load(density_path) if density_path.exists() else None
    if not density:
        errors.append(f"Missing {expected_density}")
        continue

    encoded_density = json.dumps(density)
    if "cave" in encoded_density or "canyon" in encoded_density or "minecraft:overworld/" in encoded_density:
        errors.append(f"{density_path.name} must not use vanilla cave or continental terrain functions")

    found_scales = {}
    def inspect(node):
        if isinstance(node, dict):
            noise_id = node.get("noise")
            if isinstance(noise_id, str):
                if noise_id.startswith("islands:") and not registry_path("noise", noise_id).exists():
                    errors.append(f"{density_path.name} references missing noise {noise_id}")
                if noise_id.startswith("islands:"):
                    found_scales[noise_id] = node.get("xz_scale")
            for child in node.values():
                inspect(child)
        elif isinstance(node, list):
            for child in node:
                inspect(child)
    inspect(density)

    for noise_id, scale in expected_scales[name].items():
        if found_scales.get(noise_id) != scale:
            errors.append(f"{density_path.name} must use {noise_id} at xz_scale {scale}")

    if name == "tiki" and any("rare_large" in noise_id for noise_id in found_scales):
        errors.append("Tiki must not reference a rare-large-island noise layer")
    if name != "tiki" and not any("rare_large" in noise_id for noise_id in found_scales):
        errors.append(f"{name} must include its rare-large-island layer")

for path in sorted(placed_dir.glob("*.json")):
    placed = load(path)
    if placed and placed.get("feature", "").startswith("islands:"):
        configured_id = placed["feature"]
        if not registry_path("configured_feature", configured_id).exists():
            errors.append(f"{path.name} references missing configured feature {configured_id}")

for name in ("basic", "tropical", "tiki"):
    for layer in (f"{name}_islands", f"{name}_coast_detail"):
        path = noise_dir / f"{layer}.json"
        noise = load(path) if path.exists() else None
        if not noise or noise.get("firstOctave") != 0 or not noise.get("amplitudes"):
            errors.append(f"{layer}.json must define a block-scale island noise profile")
    if name != "tiki":
        path = noise_dir / f"{name}_rare_large.json"
        noise = load(path) if path.exists() else None
        if not noise or noise.get("firstOctave") != 0:
            errors.append(f"{name}_rare_large.json must define a block-scale rare-island profile")
    elif (noise_dir / "tiki_rare_large.json").exists():
        errors.append("Tiki must not have a rare-large-island noise profile")

normal_world_preset = RES / "data" / "minecraft" / "worldgen" / "world_preset" / "normal.json"
if normal_world_preset.exists():
    errors.append("Do not replace minecraft:normal; register custom presets via the normal preset tag")

workflow = ROOT / ".github" / "workflows" / "build.yml"
if workflow.exists():
    wf = workflow.read_text(encoding="utf-8")
    if 'java-version: "21"' not in wf:
        errors.append("Build workflow must use Java 21")
    if "windows-2022" not in wf:
        errors.append("Build workflow must use the project's Windows runner")
    if "islands-1.21.1-1.0.3" not in wf:
        errors.append("Build artifact must be versioned as islands-1.21.1-1.0.3")

if errors:
    print("\n".join(f"ERROR: {error}" for error in errors))
    sys.exit(1)

print(f"Validated {len(json_files)} JSON resources for Minecraft 1.21.1.")
print("All 11 biomes are cave-free, all 3 terrain profiles use island noise, and Tiki has no rare-large layer.")
