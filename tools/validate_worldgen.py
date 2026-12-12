import hashlib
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
errors = []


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
                errors.append(f"Expected {EXPECTED_FEATURE_COUNT} original Atoll feature JSON files, found {len(feature_files)}")
            if len(biome_files) != 9 or {Path(name).name for name in biome_files} != EXPECTED_BIOME_NAMES:
                errors.append("The original nine-ocean-biome set does not match the Atoll archive")

            source_files = feature_files + biome_files + ["pack.mcmeta"]
            expected_resource_paths = set(source_files)
            actual_resource_paths = {
                path.relative_to(RES).as_posix()
                for path in RES.rglob("*")
                if path.is_file() and (
                    path.suffix == ".json"
                    or path.as_posix().endswith("pack.mcmeta")
                )
            }

            if actual_resource_paths != expected_resource_paths:
                missing = sorted(expected_resource_paths - actual_resource_paths)
                extra = sorted(actual_resource_paths - expected_resource_paths)
                if missing:
                    errors.append("Missing exact Atoll resources: " + ", ".join(missing))
                if extra:
                    errors.append("Non-Atoll worldgen resources remain: " + ", ".join(extra))

            for source_name in source_files:
                destination = RES / source_name
                if not destination.is_file():
                    continue
                if destination.read_bytes() != archive.read(source_name):
                    errors.append(f"{source_name} is not byte-identical to the original Atoll archive")

    metadata_path = RES / "META-INF" / "neoforge.mods.toml"
    if not metadata_path.is_file():
        errors.append("Missing META-INF/neoforge.mods.toml")
    else:
        metadata = metadata_path.read_text(encoding="utf-8")
        for required in (
            'modLoader="lowcodefml"',
            'loaderVersion="[1,)"',
            'modId="islands"',
            'version="1.21.1-1.0.7"',
            'versionRange="[1.21.1,1.21.2)"',
            'modId="neoforge"',
        ):
            if required not in metadata:
                errors.append(f"NeoForge metadata missing {required}")

    if (RES / "data" / "islands").exists():
        errors.append("Custom islands namespace must be removed for the exact Atoll port")
    if (RES / "assets" / "islands").exists():
        errors.append("Custom world preset and biome translations must be removed")
    if (RES / "data" / "minecraft" / "tags" / "worldgen" / "world_preset" / "normal.json").exists():
        errors.append("Custom world-preset tag must be removed; Atoll does not add a world preset")

    workflow = ROOT / ".github" / "workflows" / "build.yml"
    if workflow.is_file():
        wf = workflow.read_text(encoding="utf-8")
        if 'java-version: "21"' not in wf or "windows-2022" not in wf or "islands-1.21.1-1.0.7" not in wf:
            errors.append("Build workflow must use Windows, Java 21 and artifact version 1.0.7")

    if errors:
        print("\\n".join(f"ERROR: {error}" for error in errors))
        sys.exit(1)

    print("Validated all 21 Atoll feature files and all 9 original ocean biome files.")
    print("Every worldgen JSON and pack.mcmeta is byte-identical to atoll.jar.")
    print("No custom terrain, density functions, noise layers or world presets remain.")


if __name__ == "__main__":
    main()
