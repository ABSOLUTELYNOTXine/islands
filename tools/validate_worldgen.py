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
        'version="1.21.1-1.0.6"',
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

if len(list(feature_dir.glob("*.json"))) != 11:
    errors.append("Expected 10 original Atoll configured features plus the Tiki sand-only grass clone")
if len(list(placed_dir.glob("*.json"))) != 12:
    errors.append("Expected 11 original Atoll placed features plus the Tiki sand-only placement")
if len(list(biome_dir.glob("*.json"))) != 11:
    errors.append("Expected 11 custom ocean, lagoon and reef biomes")

atoll_configured_dir = RES / "data" / "atoll" / "worldgen" / "configured_feature"
atoll_placed_dir = RES / "data" / "atoll" / "worldgen" / "placed_feature"
if len(list(atoll_configured_dir.glob("*.json"))) != 10:
    errors.append("Expected all 10 configured features copied from the original Atoll JAR")
if len(list(atoll_placed_dir.glob("*.json"))) != 11:
    errors.append("Expected all 11 placed features copied from the original Atoll JAR")

for path in sorted(atoll_placed_dir.glob("*.json")):
    placed = load(path)
    if placed:
        feature_id = placed.get("feature", "")
        if feature_id.startswith("atoll:") and not registry_path("configured_feature", feature_id).exists():
            errors.append(f"{path.name} references missing Atoll configured feature {feature_id}")

biomes = {}
for path in sorted(biome_dir.glob("*.json")):
    biome = load(path)
    if not biome:
        continue
    biomes[path.stem] = biome
    if biome.get("carvers", {}).get("air", []) != []:
        errors.append(f"{path.name} must have no air carvers")
    stages = biome.get("features", [])
    if len(stages) != 11:
        errors.append(f"{path.name} must contain 11 feature steps")
        continue
    for stage in stages:
        for feature_id in stage:
            if feature_id.startswith(("islands:", "atoll:")) and not registry_path("placed_feature", feature_id).exists():
                errors.append(f"{path.name} references missing placed feature {feature_id}")

for path in sorted(placed_dir.glob("*.json")):
    placed = load(path)
    if placed:
        feature_id = placed.get("feature", "")
        if feature_id.startswith(("islands:", "atoll:")) and not registry_path("configured_feature", feature_id).exists():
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
        errors.append(f"Feature order cycle in step {step_index}: {' -> '.join(cycle)}")

warm_biome = load(biome_dir / "warm_ocean.json")
for name in ("tiki_lagoon", "tiki_reef"):
    biome = biomes.get(name)
    if not biome or not warm_biome:
        continue
    if biome["features"][6] != warm_biome["features"][6]:
        errors.append(f"{name} ground features must match original Atoll warm-ocean stage")
    if biome["features"][9] != warm_biome["features"][9]:
        errors.append(f"{name} vegetation must match original Atoll tropical vegetation stage")
    if "atoll:island_grass" not in biome["features"][6]:
        errors.append(f"{name} must use the original Atoll island_grass placed feature")
    if "atoll:vegetation_tropical" not in biome["features"][9]:
        errors.append(f"{name} must use the original Atoll tropical vegetation feature")
    tiki_features = biome["features"][6] + biome["features"][9]
    if any("terracotta" in feature or feature == "atoll:island_dirt" for feature in tiki_features):
        errors.append(f"{name} must not use lukewarm island materials or filler features")
    if "atoll:vegetation_lukewarm" in biome["features"][9]:
        errors.append(f"{name} must use tropical vegetation only")

tiki_placed = load(placed_dir / "tiki_island_grass.json")
original_placed = load(placed_dir / "island_grass.json")
tiki_grass = load(feature_dir / "tiki_island_grass.json")
island_grass = load(feature_dir / "island_grass.json")
if not tiki_placed or not original_placed or not tiki_grass or not island_grass:
    errors.append("Missing original Atoll or Tiki-specific island grass features")
else:
    if tiki_placed.get("feature") != "islands:tiki_island_grass":
        errors.append("Tiki placement must use its sand-only configured feature")
    expected_placement = json.loads(json.dumps(original_placed.get("placement", [])))
    if len(expected_placement) != 7:
        errors.append("Original Atoll island_grass placement chain must contain seven modifiers")
    else:
        expected_placement[4]["predicate"]["blocks"] = ["minecraft:sand"]
        if tiki_placed.get("placement") != expected_placement:
            errors.append("Tiki must preserve Atoll's 50 placement attempts and placement chain, changing only the block predicate to sand")
    expected_config = json.loads(json.dumps(island_grass))
    expected_config["config"]["target"]["blocks"] = [
        block for block in expected_config["config"]["target"]["blocks"]
        if block != "minecraft:white_terracotta"
    ]
    if tiki_grass != expected_config:
        errors.append("Tiki grass disk must match Atoll geometry/state provider and target only dirt and sand")

if island_grass:
    config = island_grass.get("config", {})
    radius = config.get("radius", {})
    if config.get("half_height") != 2 or radius.get("min_inclusive") != 4 or radius.get("max_inclusive") != 8:
        errors.append("Original Atoll island_grass disk geometry must remain radius 4–8 and half_height 2")

tag_path = RES / "data" / "minecraft" / "tags" / "worldgen" / "world_preset" / "normal.json"
tag = load(tag_path) or {}
tag_values = set(tag.get("values", []))

expected_noise_scales = {
    "basic": {"islands:basic_islands": 0.018, "islands:basic_coast_detail": 0.065, "islands:basic_rare_large": 0.0055},
    "tropical": {"islands:tropical_islands": 0.019, "islands:tropical_coast_detail": 0.065, "islands:tropical_rare_large": 0.0055},
    "tiki": {"islands:tiki_islands": 0.012},
}
for name in ("basic", "tropical", "tiki"):
    preset_id = f"islands:{name}"
    if preset_id not in tag_values:
        errors.append(f"{preset_id} missing from normal world-preset tag")
    preset_path = preset_dir / f"{name}.json"
    settings_path = settings_dir / f"{name}.json"
    density_path = density_dir / f"{name}_terrain.json"
    if not preset_path.exists() or not settings_path.exists() or not density_path.exists():
        errors.append(f"{name} preset is missing its worldgen resources")
        continue

    preset = load(preset_path)
    settings = load(settings_path)
    density = load(density_path)
    if not preset or not settings or not density:
        continue

    dimensions = preset.get("dimensions", {})
    for dimension in ("minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"):
        if dimension not in dimensions:
            errors.append(f"{preset_id} missing dimension {dimension}")

    overworld = dimensions.get("minecraft:overworld", {}).get("generator", {})
    if overworld.get("settings") != preset_id:
        errors.append(f"{preset_id} must reference its own noise settings")
    for entry in overworld.get("biome_source", {}).get("biomes", []):
        biome_id = entry.get("biome", "")
        if biome_id.startswith("islands:") and not registry_path("biome", biome_id).exists():
            errors.append(f"{preset_id} references missing biome {biome_id}")

    router = settings.get("noise_router", {})
    density_id = f"islands:{name}_terrain"
    if router.get("final_density") != density_id or router.get("initial_density_without_jaggedness") != density_id:
        errors.append(f"{name} noise router must reference {density_id}")

    encoded = json.dumps(density)
    if "cave" in encoded or "canyon" in encoded or "minecraft:overworld/" in encoded:
        errors.append(f"{density_path.name} must not reference vanilla continental or cave density functions")

    found_scales = {}
    def inspect(node):
        if isinstance(node, dict):
            noise_id = node.get("noise")
            if isinstance(noise_id, str) and noise_id.startswith("islands:"):
                if not registry_path("noise", noise_id).exists():
                    errors.append(f"{density_path.name} references missing noise {noise_id}")
                found_scales[noise_id] = node.get("xz_scale")
            for child in node.values():
                inspect(child)
        elif isinstance(node, list):
            for child in node:
                inspect(child)
    inspect(density)

    for noise_id, scale in expected_noise_scales[name].items():
        if found_scales.get(noise_id) != scale:
            errors.append(f"{density_path.name} must use {noise_id} at scale {scale}")
    if name == "tiki" and any("rare_large" in noise_id for noise_id in found_scales):
        errors.append("Tiki must not reference a rare-large noise layer")

    ocean_surface_groups = []
    def find_ocean_surface_groups(node):
        if isinstance(node, dict):
            if node.get("type") == "minecraft:biome":
                ids = node.get("biome_is", [])
                if "minecraft:warm_ocean" in ids and "minecraft:lukewarm_ocean" in ids and "minecraft:deep_lukewarm_ocean" in ids and "minecraft:beach" not in ids:
                    ocean_surface_groups.append(set(ids))
            for child in node.values():
                find_ocean_surface_groups(child)
        elif isinstance(node, list):
            for child in node:
                find_ocean_surface_groups(child)
    find_ocean_surface_groups(settings.get("surface_rule", {}))
    if len(ocean_surface_groups) != 1:
        errors.append(f"{name} must have one ocean-floor sand surface rule")
    else:
        required = {"islands:tiki_lagoon", "islands:tiki_reef"} if name == "tiki" else {"islands:warm_ocean", "islands:lukewarm_ocean", "islands:deep_lukewarm_ocean"}
        if not required.issubset(ocean_surface_groups[0]):
            errors.append(f"{name} ocean-floor surface rule is missing its custom ocean biomes")

for path in sorted(noise_dir.glob("*.json")):
    noise = load(path)
    if not noise or noise.get("firstOctave") != 0 or not noise.get("amplitudes"):
        errors.append(f"{path.name} must define a block-scale noise profile")
if (noise_dir / "tiki_coast_detail.json").exists():
    errors.append("Tiki must not use a separate coast-noise layer")

workflow = ROOT / ".github" / "workflows" / "build.yml"
if workflow.exists():
    wf = workflow.read_text(encoding="utf-8")
    if 'java-version: "21"' not in wf or "windows-2022" not in wf or "islands-1.21.1-1.0.6" not in wf:
        errors.append("Build workflow must use Windows, Java 21 and artifact version 1.0.4")

if errors:
    print("\n".join(f"ERROR: {error}" for error in errors))
    sys.exit(1)

print(f"Validated {len(json_files)} JSON resources for Minecraft 1.21.1.")
print("Tiki uses the original Atoll warm-ocean island and tropical-vegetation feature chain.")
