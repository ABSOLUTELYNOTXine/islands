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
    "cold_ocean.json", "deep_cold_ocean.json", "deep_frozen_ocean.json",
    "deep_lukewarm_ocean.json", "deep_ocean.json", "frozen_ocean.json",
    "lukewarm_ocean.json", "ocean.json", "warm_ocean.json",
}
EXPECTED_PRESET_BIOMES = {
    "basic": {
        "islands:cold_ocean", "islands:deep_cold_ocean", "islands:deep_frozen_ocean",
        "islands:deep_lukewarm_ocean", "islands:deep_ocean", "islands:frozen_ocean",
        "islands:lukewarm_ocean", "islands:ocean", "islands:warm_ocean",
    },
    "tropical": {
        "islands:deep_lukewarm_ocean", "islands:lukewarm_ocean", "islands:warm_ocean",
    },
    "tiki": {"islands:warm_ocean"},
}
EXPECTED_PROFILE_BLOBS = {
    "density_function/overworld/depth.json": "dde969cd1beffb646919dff2c13587f8afb14671",
    "density_function/overworld/factor.json": "1391317a14adeced8aa4035b9590b578bbe7ee0c",
    "density_function/overworld/initial_density_without_jaggedness.json": "7f15eb1a2e7faf6053e14924ecbd799473d28035",
    "density_function/overworld/offset.json": "42c28d6aa2ad7cb76bd4b74e471dfffe3d95c0cc",
    "density_function/overworld/sloped_cheese.json": "78b398a44607b01021a9ccafd7adc83a8ecbab10",
}
EXPECTED_PROFILE_FILES = set(EXPECTED_PROFILE_BLOBS) | {
    "noise_settings/ocean_overworld.json",
    "density_function/overworld/final_density.json",
    "density_function/overworld/continents.json",
    "density_function/overworld/archipelago_presence.json"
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
    if actual_files != {f"{name}.json" for name in EXPECTED_PRESET_BIOMES}:
        errors.append("World-preset files must be exactly basic.json, tropical.json and tiki.json")

    for name, expected_biomes in EXPECTED_PRESET_BIOMES.items():
        preset = read_json(preset_dir / f"{name}.json", f"{name} world preset")
        if preset is None:
            continue
        dimensions = preset.get("dimensions", {})
        if set(dimensions) != {"minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"}:
            errors.append(f"{name}: preset must define Overworld, Nether and End")

        overworld = dimensions.get("minecraft:overworld", {})
        generator = overworld.get("generator", {})
        if overworld.get("type") != "minecraft:overworld" or generator.get("type") != "minecraft:noise":
            errors.append(f"{name}: invalid Overworld noise generator")
        if generator.get("settings") != "islands:ocean_overworld":
            errors.append(f"{name}: active terrain must use islands:ocean_overworld")

        biome_source = generator.get("biome_source", {})
        if biome_source.get("type") != "minecraft:multi_noise":
            errors.append(f"{name}: biome source must be minecraft:multi_noise")
        entries = biome_source.get("biomes", [])
        actual_biomes = {
            item.get("biome") for item in entries
            if isinstance(item, dict) and isinstance(item.get("biome"), str)
        }
        if actual_biomes != expected_biomes:
            errors.append(f"{name}: ocean biome list mismatch")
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
        nether_gen = nether.get("generator", {})
        if (
            nether.get("type") != "minecraft:the_nether"
            or nether_gen.get("type") != "minecraft:noise"
            or nether_gen.get("settings") != "minecraft:nether"
            or nether_gen.get("biome_source", {}).get("preset") != "minecraft:nether"
        ):
            errors.append(f"{name}: Nether must retain the vanilla generator")

        end = dimensions.get("minecraft:the_end", {})
        end_gen = end.get("generator", {})
        if (
            end.get("type") != "minecraft:the_end"
            or end_gen.get("type") != "minecraft:noise"
            or end_gen.get("settings") != "minecraft:end"
            or end_gen.get("biome_source", {}).get("type") != "minecraft:the_end"
        ):
            errors.append(f"{name}: End must retain the vanilla generator")


def validate_legacy_profile():
    worldgen = RES / "data" / "islands" / "worldgen"
    for relative, expected_sha in EXPECTED_PROFILE_BLOBS.items():
        path = worldgen / relative
        if not path.is_file():
            errors.append(f"Missing original legacy profile file: {relative}")
            continue
        if git_blob_sha(path) != expected_sha:
            errors.append(f"{relative} differs from the recovered legacy profile")
        read_json(path, f"legacy profile file {relative}")

    settings = read_json(worldgen / "noise_settings" / "ocean_overworld.json", "legacy ocean noise settings")
    if settings is not None:
        expected_router = {
            "continents": "islands:overworld/continents",
            "depth": "islands:overworld/depth",
            "final_density": "islands:overworld/final_density",
            "initial_density_without_jaggedness": "islands:overworld/initial_density_without_jaggedness",
        }
        for key, value in expected_router.items():
            if settings.get("noise_router", {}).get(key) != value:
                errors.append(f"Legacy noise_router.{key} must reference {value}")

        if settings.get("noise_router", {}).get("lava") != 0:
            errors.append("Aquifer lava density must be constant zero")

    final_density = read_json(
        worldgen / "density_function" / "overworld" / "final_density.json",
        "cave-free final density function",
    )
    def collect_density_references(value):
        if isinstance(value, str):
            return {value}
        if isinstance(value, list):
            return set().union(*(collect_density_references(item) for item in value))
        if isinstance(value, dict):
            return set().union(*(collect_density_references(item) for item in value.values()))
        return set()

    if final_density is not None:
        references = collect_density_references(final_density)
        if final_density.get("type") != "minecraft:squeeze":
            errors.append("Final density must preserve the original 1.0.9 squeeze/blend terrain chain")
        if "islands:overworld/sloped_cheese" not in references:
            errors.append("Final density must retain the original sloped-cheese island terrain")
        forbidden_density_refs = {
            reference for reference in references
            if "/caves/" in reference or reference in {"minecraft:cave_layer", "minecraft:cave_cheese"}
        }
        if forbidden_density_refs:
            errors.append(f"Final density still references cave systems: {sorted(forbidden_density_refs)}")

    continents = read_json(
        worldgen / "density_function" / "overworld" / "continents.json",
        "legacy continents density function",
    )
    if continents is not None:
        try:
            if continents["type"] != "minecraft:clamp":
                raise ValueError("continents root must be clamp")
            if continents["min"] != -0.205 or continents["max"] != -0.155:
                raise ValueError("outer clamp must remain [-0.205, -0.155]")
            outer_add = continents["input"]
            if outer_add["type"] != "minecraft:add" or outer_add["argument1"] != -0.205:
                raise ValueError("group gate baseline must remain -0.205")
            outer_mul = outer_add["argument2"]
            if outer_mul["type"] != "minecraft:mul" or outer_mul["argument1"] != "islands:overworld/archipelago_presence":
                raise ValueError("continents must be gated by archipelago_presence")
            legacy_add = outer_mul["argument2"]
            if legacy_add["type"] != "minecraft:add" or legacy_add["argument1"] != 0.205:
                raise ValueError("legacy profile blend must add 0.205")
            legacy_clamp = legacy_add["argument2"]
            if legacy_clamp["type"] != "minecraft:clamp" or legacy_clamp["min"] != -0.205 or legacy_clamp["max"] != -0.155:
                raise ValueError("legacy local continents clamp must remain [-0.205, -0.155]")
            local_add = legacy_clamp["input"]
            if local_add["type"] != "minecraft:add" or local_add["argument1"] != -0.18:
                raise ValueError("original 1.0.9 continents offset must remain -0.18")
            local_mul = local_add["argument2"]
            if local_mul["type"] != "minecraft:mul" or local_mul["argument1"] != 0.025:
                raise ValueError("original 1.0.9 continents amplitude must remain 0.025")
            shifted = local_mul["argument2"]["argument"]
            if shifted["type"] != "minecraft:shifted_noise":
                raise ValueError("original 1.0.9 profile must use shifted continentalness noise")
            if shifted["noise"] != "minecraft:continentalness" or shifted["xz_scale"] != 0.75 or shifted["y_scale"] != 0:
                raise ValueError("original 1.0.9 island-form noise must remain at xz_scale 0.75")
        except (KeyError, TypeError, ValueError) as exc:
            errors.append(f"Invalid 1.0.9 continents profile or group gate: {exc}")

    presence = read_json(
        worldgen / "density_function" / "overworld" / "archipelago_presence.json",
        "sparse archipelago presence mask",
    )
    if presence is not None:
        try:
            if presence["type"] != "minecraft:range_choice":
                raise ValueError("presence selector must be a binary range_choice, not a smooth amplitude multiplier")
            if (
                presence["min_inclusive"] != -1000000
                or presence["max_exclusive"] != 0.8
                or presence["when_in_range"] != 0
                or presence["when_out_of_range"] != 1
            ):
                raise ValueError("presence selector must switch cleanly between absent groups and full-strength original island groups")
            shifted = presence["input"]
            if (
                shifted["type"] != "minecraft:shifted_noise"
                or shifted["noise"] != "minecraft:continentalness"
                or shifted["xz_scale"] != 0.25
                or shifted["y_scale"] != 0
            ):
                raise ValueError("presence selector must use broad continentalness noise at xz_scale 0.25")
        except (KeyError, TypeError, ValueError) as exc:
            errors.append(f"Invalid sparse archipelago presence mask: {exc}")

    actual_files = {
        path.relative_to(worldgen).as_posix()
        for root in (worldgen / "noise_settings", worldgen / "density_function")
        for path in root.rglob("*.json")
    }
    if actual_files != EXPECTED_PROFILE_FILES:
        errors.append("Legacy terrain profile must contain exactly one noise setting and eight density functions")

    importer = (ROOT / "tools" / "import_atoll_worldgen.py").read_text(encoding="utf-8")
    if "LEGACY_GENERATION_PATHS" in importer or "remove_path(legacy_path)" in importer:
        errors.append("Atoll import must preserve the active legacy terrain profile")


def validate_custom_biomes():
    original_dir = RES / "data" / "minecraft" / "worldgen" / "biome"
    custom_dir = RES / "data" / "islands" / "worldgen" / "biome"
    actual_files = {path.name for path in custom_dir.glob("*.json")} if custom_dir.is_dir() else set()
    if actual_files != EXPECTED_BIOME_NAMES:
        errors.append("Custom ocean biome copies must contain exactly nine ocean biomes")

    for filename in EXPECTED_BIOME_NAMES:
        original_path = original_dir / filename
        custom_path = custom_dir / filename
        if not original_path.is_file() or not custom_path.is_file():
            errors.append(f"Missing original/custom biome pair for {filename}")
            continue
        try:
            original_text = re.sub(r",\s*([}\]])", r"\1", original_path.read_text(encoding="utf-8"))
            original = json.loads(original_text)
            custom = json.loads(custom_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"Could not parse {filename}: {exc}")
            continue

        original["carvers"] = {"air": [], "liquid": []}
        blocked_lava_features = {
            "minecraft:lake_lava_underground",
            "minecraft:lake_lava_surface",
            "minecraft:spring_lava",
        }
        original["features"] = [
            [feature for feature in step if feature not in blocked_lava_features]
            for step in original.get("features", [])
        ]
        if custom.get("carvers") != {"air": [], "liquid": []}:
            errors.append(f"{filename}: both air and liquid carver lists must be empty")
        for step in custom.get("features", []):
            if any(feature in blocked_lava_features for feature in step):
                errors.append(f"{filename}: lava lakes and lava springs must not be placed")
        if custom != original:
            errors.append(f"{filename}: biome must preserve Atoll data except disabled carvers and lava features")
        if "islands:legacy_island_overlay" in json.dumps(custom):
            errors.append(f"{filename}: obsolete overlay reference remains")


def validate_underwater_ruin_exclusions():
    tag_dir = RES / "data" / "minecraft" / "tags" / "worldgen" / "biome" / "has_structure"
    expected = {
        "ocean_ruin_cold": [
            "minecraft:frozen_ocean",
            "minecraft:cold_ocean",
            "minecraft:ocean",
            "minecraft:deep_frozen_ocean",
            "minecraft:deep_cold_ocean",
            "minecraft:deep_ocean",
        ],
        "ocean_ruin_warm": [
            "minecraft:lukewarm_ocean",
            "minecraft:warm_ocean",
            "minecraft:deep_lukewarm_ocean",
        ],
    }
    for name, vanilla_biomes in expected.items():
        tag = read_json(tag_dir / f"{name}.json", f"{name} biome eligibility tag")
        if tag is None:
            continue
        if tag.get("replace") is not True or tag.get("values") != vanilla_biomes:
            errors.append(f"{name}: only the original vanilla ocean biomes may remain eligible")
        if any(value.startswith("islands:") for value in tag.get("values", [])):
            errors.append(f"{name}: custom Islands biomes must never allow underwater ruins")


def validate_atoll_resources():
    if not SOURCE_JAR.is_file():
        errors.append("Missing original atoll.jar source archive")
        return

    digest = hashlib.sha256(SOURCE_JAR.read_bytes()).hexdigest()
    if digest != EXPECTED_SOURCE_SHA256:
        errors.append(f"Unexpected Atoll donor SHA-256: {digest}")

    with zipfile.ZipFile(SOURCE_JAR) as archive:
        names = set(archive.namelist())
        features = sorted(
            name for name in names
            if name.startswith("data/atoll/worldgen/") and name.endswith(".json")
        )
        biomes = sorted(
            name for name in names
            if name.startswith("data/minecraft/worldgen/biome/") and name.endswith(".json")
        )
        if len(features) != EXPECTED_FEATURE_COUNT:
            errors.append(f"Expected 21 Atoll feature files, found {len(features)}")
        if len(biomes) != 9 or {Path(name).name for name in biomes} != EXPECTED_BIOME_NAMES:
            errors.append("Original Atoll ocean biome set differs from expected nine biomes")

        for name in features + biomes + ["pack.mcmeta"]:
            destination = RES / name
            if not destination.is_file():
                errors.append(f"Missing original Atoll resource: {name}")
            elif destination.read_bytes() != archive.read(name):
                errors.append(f"{name} is not byte-identical to atoll.jar")

        actual_features = {
            path.relative_to(RES).as_posix()
            for path in (RES / "data" / "atoll" / "worldgen").rglob("*.json")
        }
        if actual_features != set(features):
            errors.append("Atoll feature resources differ from donor file set")

        actual_biomes = {
            path.relative_to(RES).as_posix()
            for path in (RES / "data" / "minecraft" / "worldgen" / "biome").glob("*.json")
        }
        if actual_biomes != set(biomes):
            errors.append("Original Minecraft ocean biome resources differ from donor file set")


def validate_packaging():
    metadata_path = RES / "META-INF" / "neoforge.mods.toml"
    if not metadata_path.is_file():
        errors.append("Missing META-INF/neoforge.mods.toml")
    else:
        metadata = metadata_path.read_text(encoding="utf-8")
        for required in (
            'modLoader="javafml"',
            'loaderVersion="[4,)"',
            'modId="islands"',
            'version="1.1.3-alpha.7"',
            'versionRange="[1.21.1,1.21.2)"',
            'modId="neoforge"',
        ):
            if required not in metadata:
                errors.append(f"NeoForge metadata missing {required}")

    workflow_path = ROOT / ".github" / "workflows" / "build.yml"
    workflow = workflow_path.read_text(encoding="utf-8") if workflow_path.is_file() else ""
    for required in (
        "runs-on: windows-2022",
        'java-version: "21"',
        "python tools/validate_worldgen.py",
        "gradle build --no-daemon",
        "islands-1.21.1-1.1.3-alpha.7.jar",
    ):
        if required not in workflow:
            errors.append(f"Build workflow is missing {required}")

    if (RES / "data" / "islands" / "worldgen" / "configured_feature" / "legacy_island_overlay.json").exists():
        errors.append("Obsolete configured overlay feature remains")
    if (RES / "data" / "islands" / "worldgen" / "placed_feature" / "legacy_island_overlay.json").exists():
        errors.append("Obsolete placed overlay feature remains")
    if (
        ROOT / "src" / "main" / "java" / "com" / "absolutelynotxine" / "islands" / "worldgen" / "LegacyIslandOverlayFeature.java"
    ).exists():
        errors.append("Obsolete Java overlay implementation remains")


def validate_world_preset_registration():
    tag = read_json(
        RES / "data" / "minecraft" / "tags" / "worldgen" / "world_preset" / "normal.json",
        "normal world-preset tag",
    )
    if tag is not None and tag.get("values") != ["islands:basic", "islands:tropical", "islands:tiki"]:
        errors.append("Normal world-preset tag must register Basic, Tropical and Tiki")

    for language_file in ("en_us.json", "ru_ru.json"):
        lang = read_json(RES / "assets" / "islands" / "lang" / language_file, language_file)
        if lang is not None:
            for name in EXPECTED_PRESET_BIOMES:
                key = f"generator.islands.{name}"
                if not isinstance(lang.get(key), str) or not lang[key]:
                    errors.append(f"{language_file}: missing translation {key}")


def main():
    validate_atoll_resources()
    validate_presets()
    validate_legacy_profile()
    validate_custom_biomes()
    validate_underwater_ruin_exclusions()
    validate_world_preset_registration()
    validate_packaging()

    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors))
        sys.exit(1)

    print("Validated all 21 original Atoll features and all nine ocean biomes.")
    print("Validated the original 1.0.9 island-form noise at xz_scale = 0.75 and the binary sparse group-presence gate.")
    print("Validated the original island terrain density chain with only cave branches removed.")
    print("Validated empty air/liquid carvers, cave-free final density, and disabled lava sources.")
    print("Validated cold and warm underwater ruin biome tags exclude all Islands biomes.")
    print("All three presets use islands:ocean_overworld; vanilla continentalness is not active.")
    print("Validated resource parity, biome data, metadata and Windows Gradle packaging.")


if __name__ == "__main__":
    main()
