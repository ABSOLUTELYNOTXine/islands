import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "src" / "main" / "resources"
SOURCE_JAR = ROOT / "atoll.jar"
EXPECTED_SOURCE_SHA256 = "3bb2641f41015a148d005f7b9947c89053d6879caa7b3dadcaa26b1d4ec985d7"
EXPECTED_FEATURE_COUNT = 21
EXPECTED_BIOME_NAMES = {
    "cold_ocean.json",
    "deep_cold_ocean.json",
    "deep_frozen_ocean.json",
    "deep_lukewarm_ocean.json",
    "deep_ocean.json",
    "frozen_ocean.json",
    "lukewarm_ocean.json",
    "ocean.json",
    "warm_ocean.json",
}
EXPECTED_PRESET_BIOMES = {
    "basic": {
        "islands:cold_ocean",
        "islands:deep_cold_ocean",
        "islands:deep_frozen_ocean",
        "islands:deep_lukewarm_ocean",
        "islands:deep_ocean",
        "islands:frozen_ocean",
        "islands:lukewarm_ocean",
        "islands:ocean",
        "islands:warm_ocean",
    },
    "tropical": {
        "islands:deep_lukewarm_ocean",
        "islands:lukewarm_ocean",
        "islands:warm_ocean",
    },
    "tiki": {
        "islands:warm_ocean",
    },
}
EXPECTED_PRESET_FILES = {f"{name}.json" for name in EXPECTED_PRESET_BIOMES}
EXPECTED_LEGACY_PROFILE_BLOBS = {
    "noise_settings/ocean_overworld.json": "448f037645b6785111995deaac74f02e7de7c7bf",
    "density_function/overworld/continents.json": "d45dbedc5ea5a7bd71c29ccf20798b7d10450cb1",
    "density_function/overworld/depth.json": "dde969cd1beffb646919dff2c13587f8afb14671",
    "density_function/overworld/factor.json": "1391317a14adeced8aa4035b9590b578bbe7ee0c",
    "density_function/overworld/final_density.json": "d215fc3fb3a52494ae5741d81d8f84d30b5ab177",
    "density_function/overworld/initial_density_without_jaggedness.json": "7f15eb1a2e7faf6053e14924ecbd799473d28035",
    "density_function/overworld/offset.json": "42c28d6aa2ad7cb76bd4b74e471dfffe3d95c0cc",
    "density_function/overworld/sloped_cheese.json": "78b398a44607b01021a9ccafd7adc83a8ecbab10",
}
errors = []


def read_json(path, description):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"Missing {description}: {path.relative_to(RES)}")
    except json.JSONDecodeError as exc:
        errors.append(f"Invalid JSON in {path.relative_to(RES)}: {exc}")
    return None


def git_blob_sha(path):
    data = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + bytes([0]) + data).hexdigest()


def validate_presets():
    preset_dir = RES / "data" / "islands" / "worldgen" / "world_preset"
    actual_files = {path.name for path in preset_dir.glob("*.json")} if preset_dir.is_dir() else set()
    if actual_files != EXPECTED_PRESET_FILES:
        errors.append("World-preset files must be exactly basic.json, tropical.json and tiki.json")

    for name, expected_biomes in EXPECTED_PRESET_BIOMES.items():
        preset_path = preset_dir / f"{name}.json"
        preset = read_json(preset_path, f"{name} world preset")
        if preset is None:
            continue

        dimensions = preset.get("dimensions", {})
        expected_dimensions = {
            "minecraft:overworld",
            "minecraft:the_nether",
            "minecraft:the_end",
        }
        if set(dimensions) != expected_dimensions:
            errors.append(f"{name}: preset must define Overworld, Nether and End")

        overworld = dimensions.get("minecraft:overworld", {})
        generator = overworld.get("generator", {})
        if overworld.get("type") != "minecraft:overworld":
            errors.append(f"{name}: Overworld must use minecraft:overworld dimension type")
        if generator.get("type") != "minecraft:noise":
            errors.append(f"{name}: Overworld generator must be minecraft:noise")
        if generator.get("settings") != "minecraft:overworld":
            errors.append(f"{name}: active terrain must remain vanilla minecraft:overworld")

        biome_source = generator.get("biome_source", {})
        if biome_source.get("type") != "minecraft:multi_noise":
            errors.append(f"{name}: biome source must be minecraft:multi_noise")

        entries = biome_source.get("biomes", [])
        actual_biomes = {
            entry.get("biome")
            for entry in entries
            if isinstance(entry, dict) and isinstance(entry.get("biome"), str)
        }
        if not entries:
            errors.append(f"{name}: multi-noise biome list is empty")
        if actual_biomes != expected_biomes:
            errors.append(
                f"{name}: biome list mismatch; expected {sorted(expected_biomes)}, got {sorted(actual_biomes)}"
            )
        if biome_source.get("preset") is not None:
            errors.append(f"{name}: biome source must use its explicit ocean biome list")

        for entry in entries:
            parameters = entry.get("parameters", {})
            for parameter in ("temperature", "humidity", "continentalness", "erosion", "weirdness"):
                value = parameters.get(parameter)
                if not isinstance(value, list) or len(value) != 2:
                    errors.append(f"{name}: malformed {parameter} interval")
            if "depth" not in parameters or "offset" not in parameters:
                errors.append(f"{name}: biome parameter point is missing depth or offset")

        nether = dimensions.get("minecraft:the_nether", {})
        nether_generator = nether.get("generator", {})
        if (
            nether.get("type") != "minecraft:the_nether"
            or nether_generator.get("type") != "minecraft:noise"
            or nether_generator.get("settings") != "minecraft:nether"
            or nether_generator.get("biome_source", {}).get("preset") != "minecraft:nether"
        ):
            errors.append(f"{name}: Nether must retain the vanilla generator")

        end = dimensions.get("minecraft:the_end", {})
        end_generator = end.get("generator", {})
        if (
            end.get("type") != "minecraft:the_end"
            or end_generator.get("type") != "minecraft:noise"
            or end_generator.get("settings") != "minecraft:end"
            or end_generator.get("biome_source", {}).get("type") != "minecraft:the_end"
        ):
            errors.append(f"{name}: End must retain the vanilla generator")


def validate_legacy_profile():
    worldgen_dir = RES / "data" / "islands" / "worldgen"
    expected_files = set(EXPECTED_LEGACY_PROFILE_BLOBS)

    for relative_path, expected_sha in EXPECTED_LEGACY_PROFILE_BLOBS.items():
        path = worldgen_dir / relative_path
        if not path.is_file():
            errors.append(f"Missing original 1.0.9 terrain profile file: {relative_path}")
            continue
        actual_sha = git_blob_sha(path)
        if actual_sha != expected_sha:
            errors.append(f"{relative_path} differs from the original 1.0.9 profile")

        read_json(path, f"1.0.9 terrain profile file {relative_path}")

    settings_path = worldgen_dir / "noise_settings" / "ocean_overworld.json"
    settings = read_json(settings_path, "1.0.9 ocean terrain settings")
    if settings is not None:
        router = settings.get("noise_router", {})
        expected_router_refs = {
            "continents": "islands:overworld/continents",
            "depth": "islands:overworld/depth",
            "final_density": "islands:overworld/final_density",
            "initial_density_without_jaggedness": "islands:overworld/initial_density_without_jaggedness",
        }
        for name, expected in expected_router_refs.items():
            if router.get(name) != expected:
                errors.append(f"1.0.9 profile noise_router.{name} must reference {expected}")

    actual_profile_files = {
        path.relative_to(worldgen_dir).as_posix()
        for root in (
            worldgen_dir / "noise_settings",
            worldgen_dir / "density_function",
        )
        for path in root.rglob("*.json")
    }
    if actual_profile_files != expected_files:
        errors.append("The retained 1.0.9 profile must contain only its original settings and seven density functions")

    importer_path = ROOT / "tools" / "import_atoll_worldgen.py"
    importer = importer_path.read_text(encoding="utf-8")
    if "LEGACY_GENERATION_PATHS" in importer or "remove_path(legacy_path)" in importer:
        errors.append("Atoll import must not delete the retained 1.0.9 terrain profile")


def validate_custom_biomes():
    original_dir = RES / "data" / "minecraft" / "worldgen" / "biome"
    custom_dir = RES / "data" / "islands" / "worldgen" / "biome"

    actual_files = {path.name for path in custom_dir.glob("*.json")} if custom_dir.is_dir() else set()
    if actual_files != EXPECTED_BIOME_NAMES:
        errors.append("Custom ocean biome copies must contain exactly the nine ocean biomes")

    for filename in EXPECTED_BIOME_NAMES:
        original_path = original_dir / filename
        custom_path = custom_dir / filename
        if not original_path.is_file() or not custom_path.is_file():
            errors.append(f"Missing original/custom biome pair for {filename}")
            continue

        try:
            original_text = re.sub("," + r"\s*" + r"([}\]])", r"\1", original_path.read_text(encoding="utf-8"))
            original_biome = json.loads(original_text)
            custom_biome = json.loads(custom_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"Could not parse biome variant {filename}: {exc}")
            continue

        custom_features = custom_biome.get("features", [])
        if not custom_features or not isinstance(custom_features[0], list):
            errors.append(f"{filename}: missing raw_generation feature stage")
            continue

        overlay_count = custom_features[0].count("islands:legacy_island_overlay")
        if overlay_count != 1 or custom_features[0][0] != "islands:legacy_island_overlay":
            errors.append(f"{filename}: the legacy overlay must run exactly once at the start of raw_generation")

        custom_features[0] = [
            feature for feature in custom_features[0]
            if feature != "islands:legacy_island_overlay"
        ]
        original_biome["carvers"] = {"air": []}

        if custom_biome.get("carvers") != {"air": []}:
            errors.append(f"{filename}: air carvers must remain disabled")
        if custom_biome != original_biome:
            errors.append(f"{filename}: Atoll biome data must remain unchanged apart from carvers and the overlay feature")


def validate_overlay_feature():
    configured_path = RES / "data" / "islands" / "worldgen" / "configured_feature" / "legacy_island_overlay.json"
    placed_path = RES / "data" / "islands" / "worldgen" / "placed_feature" / "legacy_island_overlay.json"
    configured = read_json(configured_path, "configured island overlay feature")
    placed = read_json(placed_path, "placed island overlay feature")

    if configured is not None:
        if configured.get("type") != "islands:legacy_island_overlay" or configured.get("config") != {}:
            errors.append("Configured feature must reference islands:legacy_island_overlay with an empty config")

    if placed is not None:
        if placed.get("feature") != "islands:legacy_island_overlay":
            errors.append("Placed feature must reference the registered legacy overlay")
        placement = placed.get("placement", [])
        if not any(item.get("type") == "minecraft:count" and item.get("count") == 1 for item in placement):
            errors.append("Overlay must make one placement attempt per chunk")
        if not any(item.get("type") == "minecraft:in_square" for item in placement):
            errors.append("Overlay placement must resolve within the current chunk")
        if not any(item.get("type") == "minecraft:biome" for item in placement):
            errors.append("Overlay placement must be biome-checked")

    java_path = ROOT / "src" / "main" / "java" / "com" / "absolutelynotxine" / "islands" / "worldgen" / "LegacyIslandOverlayFeature.java"
    java_mod_path = ROOT / "src" / "main" / "java" / "com" / "absolutelynotxine" / "islands" / "IslandsMod.java"
    if not java_path.is_file() or not java_mod_path.is_file():
        errors.append("Java feature implementation or feature registration is missing")
    else:
        java = java_path.read_text(encoding="utf-8")
        mod_java = java_mod_path.read_text(encoding="utf-8")
        required_java_tokens = (
            'fromNamespaceAndPath("islands", "ocean_overworld")',
            "RandomState.create(",
            "new NoiseBasedChunkGenerator(",
            ".getBaseHeight(",
            "Heightmap.Types.OCEAN_FLOOR_WG",
            "GROUP_SPACING = 400",
            "GROUP_EDGE_FADE = 48",
            "PROFILE_SCALE_NUMERATOR = 4",
            "PROFILE_SCALE_DENOMINATOR = 3",
            "Blocks.STONE",
            "Blocks.DIRT",
            "Blocks.SAND",
            "Blocks.GRASS_BLOCK",
        )
        for token in required_java_tokens:
            if token not in java:
                errors.append(f"Overlay implementation is missing required operation: {token}")
        if ".getBaseColumn(" in java or "NoiseColumn" in java:
            errors.append("Island terrain must be generated from the sampled height, not copied from a source column")
        if "legacy_island_overlay" not in mod_java or "@Mod(IslandsMod.MOD_ID)" not in mod_java:
            errors.append("The Java mod must register the legacy overlay feature")



def validate_world_preset_registration():
    tag_path = RES / "data" / "minecraft" / "tags" / "worldgen" / "world_preset" / "normal.json"
    tag = read_json(tag_path, "normal world-preset tag")
    if tag is not None:
        expected_values = [
            "islands:basic",
            "islands:tropical",
            "islands:tiki",
        ]
        if tag.get("values") != expected_values:
            errors.append("Normal world-preset tag must register Basic, Tropical and Tiki")

    for language_file in ("en_us.json", "ru_ru.json"):
        lang_path = RES / "assets" / "islands" / "lang" / language_file
        lang = read_json(lang_path, f"{language_file} translations")
        if lang is not None:
            for name in EXPECTED_PRESET_BIOMES:
                key = f"generator.islands.{name}"
                if not isinstance(lang.get(key), str) or not lang[key]:
                    errors.append(f"{language_file}: missing translation {key}")


def validate_metadata_and_workflow():
    metadata_path = RES / "META-INF" / "neoforge.mods.toml"
    if not metadata_path.is_file():
        errors.append("Missing META-INF/neoforge.mods.toml")
    else:
        metadata = metadata_path.read_text(encoding="utf-8")
        for required in (
            'modLoader="javafml"',
            'loaderVersion="[4,)"',
            'modId="islands"',
            'version="1.1.3-alpha.2"',
            'versionRange="[1.21.1,1.21.2)"',
            'modId="neoforge"',
        ):
            if required not in metadata:
                errors.append(f"NeoForge metadata missing {required}")

    workflow_path = ROOT / ".github" / "workflows" / "build.yml"
    if workflow_path.is_file():
        workflow = workflow_path.read_text(encoding="utf-8")
        required_workflow_tokens = (
            "runs-on: windows-2022",
            'java-version: "21"',
            "gradle-version: '8.14.3'",
            "gradle build --no-daemon",
            "islands-1.21.1-1.1.3-alpha.2.jar",
        )
        for token in required_workflow_tokens:
            if token not in workflow:
                errors.append(f"Build workflow is missing: {token}")
    else:
        errors.append("Missing GitHub Actions build workflow")


def main():
    if not SOURCE_JAR.is_file():
        errors.append("Missing original atoll.jar source archive")
    else:
        digest = hashlib.sha256(SOURCE_JAR.read_bytes()).hexdigest()
        if digest != EXPECTED_SOURCE_SHA256:
            errors.append(f"Unexpected Atoll donor SHA-256: {digest}")

        with zipfile.ZipFile(SOURCE_JAR) as archive:
            names = set(archive.namelist())
            feature_files = sorted(
                name
                for name in names
                if name.startswith("data/atoll/worldgen/") and name.endswith(".json")
            )
            biome_files = sorted(
                name
                for name in names
                if name.startswith("data/minecraft/worldgen/biome/") and name.endswith(".json")
            )

            if len(feature_files) != EXPECTED_FEATURE_COUNT:
                errors.append(
                    f"Expected {EXPECTED_FEATURE_COUNT} original Atoll feature files, found {len(feature_files)}"
                )
            if len(biome_files) != 9 or {Path(name).name for name in biome_files} != EXPECTED_BIOME_NAMES:
                errors.append("The original nine-ocean-biome set does not match the Atoll archive")

            for source_name in feature_files + biome_files + ["pack.mcmeta"]:
                destination = RES / source_name
                if not destination.is_file():
                    errors.append(f"Missing original Atoll resource: {source_name}")
                elif destination.read_bytes() != archive.read(source_name):
                    errors.append(f"{source_name} is not byte-identical to atoll.jar")

            actual_feature_files = {
                path.relative_to(RES).as_posix()
                for path in (RES / "data" / "atoll" / "worldgen").rglob("*.json")
            }
            if actual_feature_files != set(feature_files):
                errors.append("Atoll feature resources differ from the donor file set")

            actual_biome_files = {
                path.relative_to(RES).as_posix()
                for path in (RES / "data" / "minecraft" / "worldgen" / "biome").glob("*.json")
            }
            if actual_biome_files != set(biome_files):
                errors.append("Original Minecraft ocean biome resources differ from atoll.jar")

    validate_presets()
    validate_legacy_profile()
    validate_custom_biomes()
    validate_overlay_feature()
    validate_world_preset_registration()
    validate_metadata_and_workflow()

    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors))
        sys.exit(1)

    print("Validated all 21 original Atoll feature files and all 9 original ocean biomes.")
    print("Validated the exact 1.0.9 terrain profile against its original Git blobs.")
    print("Validated vanilla minecraft:overworld terrain presets and the repeated 1.0.9 noise-derived island feature.")
    print("Validated 400-block group repetition, 48-block edge fade, reduced profile scale and procedural terrain materials.")
    print("Validated all nine ocean biome copies, overlay placement order and NeoForge Java metadata.")


if __name__ == "__main__":
    main()
