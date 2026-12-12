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
    for required in (
        'modLoader="lowcodefml"',
        'loaderVersion="[1,)"',
        'modId="islands"',
        'version="1.21.1-1.0.2"',
        'versionRange="[1.21.1,1.21.2)"',
        'modId="neoforge"',
    ):
        if required not in metadata:
            errors.append(f"NeoForge metadata missing {required}")
if legacy_toml.exists():
    errors.append("Remove Forge-only META-INF/mods.toml from the NeoForge build")

feature_dir = RES / "data" / "islands" / "worldgen" / "configured_feature"
placed_dir = RES / "data" / "islands" / "worldgen" / "placed_feature"
biome_dir = RES / "data" / "islands" / "worldgen" / "biome"
preset_dir = RES / "data" / "islands" / "worldgen" / "world_preset"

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
for name in ("basic", "tropical", "tiki"):
    preset_id = f"islands:{name}"
    if preset_id not in tag_values:
        errors.append(f"{preset_id} is missing from the normal world-preset tag")
    preset_path = preset_dir / f"{name}.json"
    if not preset_path.exists():
        errors.append(f"Missing {preset_id}")
        continue
    preset = load(preset_path)
    if not preset:
        continue
    dimensions = preset.get("dimensions", {})
    for dimension in ("minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"):
        if dimension not in dimensions:
            errors.append(f"{preset_id} is missing dimension {dimension}")
    overworld = dimensions.get("minecraft:overworld", {}).get("generator", {})
    setting_id = overworld.get("settings", "")
    if setting_id != "minecraft:overworld":
        errors.append(f"{preset_id} must use the vanilla minecraft:overworld terrain generator, not custom noise settings")
    for biome_entry in overworld.get("biome_source", {}).get("biomes", []):
        biome_id = biome_entry.get("biome", "")
        if biome_id.startswith("islands:") and not local_registry_path("biome", biome_id).exists():
            errors.append(f"{preset_id} references missing biome {biome_id}")

for folder_name in ("noise", "density_function", "noise_settings"):
    folder = RES / "data" / "islands" / "worldgen" / folder_name
    if folder.exists() and any(folder.rglob("*.json")):
        errors.append(f"Remove project-authored world-shape resources from worldgen/{folder_name}; the Atoll donor uses vanilla terrain noise")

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
    if "islands-1.21.1-1.0.2" not in wf:
        errors.append("Build artifact must be versioned as islands-1.21.1-1.0.2")

if errors:
    print("\n".join(f"ERROR: {error}" for error in errors))
    sys.exit(1)

print(f"Validated {len(json_files)} JSON resources for Minecraft 1.21.1.")
print("Atoll features, 11 biome definitions, feature ordering and 3 presets using vanilla overworld terrain are connected.")
