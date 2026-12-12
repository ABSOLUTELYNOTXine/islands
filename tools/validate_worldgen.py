import hashlib
import json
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
        "minecraft:cold_ocean",
        "minecraft:deep_cold_ocean",
        "minecraft:deep_frozen_ocean",
        "minecraft:deep_lukewarm_ocean",
        "minecraft:deep_ocean",
        "minecraft:frozen_ocean",
        "minecraft:lukewarm_ocean",
        "minecraft:ocean",
        "minecraft:warm_ocean",
    },
    "tropical": {
        "minecraft:deep_lukewarm_ocean",
        "minecraft:lukewarm_ocean",
        "minecraft:warm_ocean",
    },
    "tiki": {
        "minecraft:warm_ocean",
    },
}
EXPECTED_PRESET_FILES = {f"{name}.json" for name in EXPECTED_PRESET_BIOMES}
EXPECTED_DENSITY_FUNCTIONS = {
    "continents.json",
    "depth.json",
    "factor.json",
    "final_density.json",
    "initial_density_without_jaggedness.json",
    "offset.json",
    "sloped_cheese.json",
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


def validate_presets():
    preset_dir = RES / "data" / "islands" / "worldgen" / "world_preset"
    if not preset_dir.is_dir():
        errors.append("Missing custom world-preset directory")
        return

    actual_files = {path.name for path in preset_dir.glob("*.json")}
    if actual_files != EXPECTED_PRESET_FILES:
        errors.append(
            "World-preset files must be exactly basic.json, tropical.json and tiki.json"
        )

    for name, expected_biomes in EXPECTED_PRESET_BIOMES.items():
        preset_path = preset_dir / f"{name}.json"
        preset = read_json(preset_path, f"{name} world preset")
        if preset is None:
            continue

        dimensions = preset.get("dimensions", {})
        if set(dimensions) != {
            "minecraft:overworld",
            "minecraft:the_nether",
            "minecraft:the_end",
        }:
            errors.append(f"{name}: preset must define Overworld, Nether and End")

        overworld = dimensions.get("minecraft:overworld", {})
        generator = overworld.get("generator", {})
        if overworld.get("type") != "minecraft:overworld":
            errors.append(f"{name}: Overworld must use minecraft:overworld dimension type")
        if generator.get("type") != "minecraft:noise":
            errors.append(f"{name}: Overworld generator must be minecraft:noise")
        if generator.get("settings") != "islands:ocean_overworld":
            errors.append(f"{name}: must use islands:ocean_overworld noise settings")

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


def validate_ocean_noise_settings():
    settings_path = RES / "data" / "islands" / "worldgen" / "noise_settings" / "ocean_overworld.json"
    settings = read_json(settings_path, "ocean_overworld noise settings")
    if settings is None:
        return

    if settings.get("sea_level") != 63:
        errors.append("Ocean terrain must preserve vanilla sea level 63")
    noise = settings.get("noise", {})
    if noise.get("min_y") != -64 or noise.get("height") != 384:
        errors.append("Ocean terrain must preserve vanilla Overworld vertical noise range")

    router = settings.get("noise_router", {})
    expected_router_refs = {
        "continents": "islands:overworld/continents",
        "depth": "islands:overworld/depth",
        "initial_density_without_jaggedness": "islands:overworld/initial_density_without_jaggedness",
        "final_density": "islands:overworld/final_density",
    }
    for key, expected in expected_router_refs.items():
        if router.get(key) != expected:
            errors.append(f"Ocean noise router {key} must reference {expected}")

    for target in settings.get("spawn_target", []):
        if target.get("continentalness") != [-0.205, -0.155]:
            errors.append("Ocean spawn targets must stay inside the oceanic continentalness band")

    density_dir = RES / "data" / "islands" / "worldgen" / "density_function" / "overworld"
    if not density_dir.is_dir():
        errors.append("Missing custom overworld density-function directory")
        return

    actual_files = {path.name for path in density_dir.glob("*.json")}
    if actual_files != EXPECTED_DENSITY_FUNCTIONS:
        errors.append(
            "Custom overworld density functions must contain the exact seven required files"
        )

    for filename in EXPECTED_DENSITY_FUNCTIONS:
        read_json(density_dir / filename, f"ocean density function {filename}")

    continents = read_json(density_dir / "continents.json", "bounded ocean continentalness")
    if continents is not None:
        if (
            continents.get("type") != "minecraft:clamp"
            or continents.get("min") != -0.205
            or continents.get("max") != -0.155
        ):
            errors.append("Continentalness must be clamped to [-0.205, -0.155]")
        inner = continents.get("input", {})
        if (
            inner.get("type") != "minecraft:add"
            or inner.get("argument1") != -0.18
            or inner.get("argument2", {}).get("type") != "minecraft:mul"
            or inner.get("argument2", {}).get("argument1") != 0.025
            or inner.get("argument2", {}).get("argument2", {}).get("type") != "minecraft:flat_cache"
        ):
            errors.append("Ocean continentalness mapping does not match the expected bounded noise profile")
        try:
            shifted = inner["argument2"]["argument2"]["argument"]["type"]
            scale = inner["argument2"]["argument2"]["argument"]["argument"]["xz_scale"]
            if shifted != "minecraft:shifted_noise" or scale != 0.75:
                errors.append("Ocean continentalness noise must use shifted_noise at xz_scale 0.75")
        except (KeyError, TypeError):
            errors.append("Ocean continentalness noise structure is incomplete")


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


def validate_no_legacy_generation():
    worldgen_dir = RES / "data" / "islands" / "worldgen"
    if worldgen_dir.exists():
        actual_children = {path.name for path in worldgen_dir.iterdir()}
        if actual_children != {"world_preset", "noise_settings", "density_function"}:
            errors.append(
                "Worldgen root must contain only world_preset, noise_settings and density_function"
            )

    noise_settings_dir = worldgen_dir / "noise_settings"
    if noise_settings_dir.is_dir():
        actual_settings = {path.name for path in noise_settings_dir.glob("*.json")}
        if actual_settings != {"ocean_overworld.json"}:
            errors.append("Only ocean_overworld.json may remain in custom noise_settings")

    density_root = worldgen_dir / "density_function"
    if density_root.is_dir():
        actual_density_dirs = {path.name for path in density_root.iterdir()}
        if actual_density_dirs != {"overworld"}:
            errors.append("Only the custom overworld density-function directory may remain")
    assets_dir = RES / "assets" / "islands"
    if assets_dir.exists():
        actual_children = {path.name for path in assets_dir.iterdir()}
        if actual_children != {"lang"}:
            errors.append("Only language files may remain under assets/islands")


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
                    f"Expected {EXPECTED_FEATURE_COUNT} original Atoll feature JSON files, found {len(feature_files)}"
                )
            if len(biome_files) != 9 or {Path(name).name for name in biome_files} != EXPECTED_BIOME_NAMES:
                errors.append("The original nine-ocean-biome set does not match the Atoll archive")

            for source_name in feature_files + biome_files + ["pack.mcmeta"]:
                destination = RES / source_name
                if not destination.is_file():
                    errors.append(f"Missing original Atoll resource: {source_name}")
                    continue
                if destination.read_bytes() != archive.read(source_name):
                    errors.append(f"{source_name} is not byte-identical to the original Atoll archive")

            actual_feature_files = {
                path.relative_to(RES).as_posix()
                for path in (RES / "data" / "atoll" / "worldgen").rglob("*.json")
            }
            if actual_feature_files != set(feature_files):
                errors.append("Atoll configured/placed feature resources differ from the donor file set")

            actual_biome_files = {
                path.relative_to(RES).as_posix()
                for path in (RES / "data" / "minecraft" / "worldgen" / "biome").glob("*.json")
            }
            if actual_biome_files != set(biome_files):
                errors.append("Minecraft ocean biome resources differ from the donor file set")

    metadata_path = RES / "META-INF" / "neoforge.mods.toml"
    if not metadata_path.is_file():
        errors.append("Missing META-INF/neoforge.mods.toml")
    else:
        metadata = metadata_path.read_text(encoding="utf-8")
        for required in (
            'modLoader="lowcodefml"',
            'loaderVersion="[1,)"',
            'modId="islands"',
            'version="1.21.1-1.0.9"',
            'versionRange="[1.21.1,1.21.2)"',
            'modId="neoforge"',
        ):
            if required not in metadata:
                errors.append(f"NeoForge metadata missing {required}")

    validate_presets()
    validate_ocean_noise_settings()
    validate_world_preset_registration()
    validate_no_legacy_generation()

    workflow = ROOT / ".github" / "workflows" / "build.yml"
    if workflow.is_file():
        wf = workflow.read_text(encoding="utf-8")
        if (
            'java-version: "21"' not in wf
            or "windows-2022" not in wf
            or "islands-1.21.1-1.0.9" not in wf
        ):
            errors.append("Build workflow must use Windows, Java 21 and artifact version 1.0.9")

    if errors:
        print("\\n".join(f"ERROR: {error}" for error in errors))
        sys.exit(1)

    print("Validated all 21 original Atoll feature files and all 9 original ocean biomes.")
    print("Every imported Atoll resource and pack.mcmeta is byte-identical to atoll.jar.")
    print("Validated Basic, Tropical and Tiki presets and ocean-only noise settings.")
    print("The continentalness router is clamped below -0.11; vanilla inland-continent values are excluded.")


if __name__ == "__main__":
    main()
