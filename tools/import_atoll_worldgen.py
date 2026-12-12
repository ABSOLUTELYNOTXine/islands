import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / "src" / "main" / "resources"
SOURCE_JAR = ROOT / "atoll.jar"

ATOLL_FEATURE_ROOT = "data/atoll/worldgen/"
OCEAN_BIOME_ROOT = "data/minecraft/worldgen/biome/"
EXPECTED_OCEAN_BIOMES = {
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

LEGACY_GENERATION_PATHS = (
    RESOURCES / "data" / "islands" / "worldgen" / "density_function" / "basic_terrain.json",
    RESOURCES / "data" / "islands" / "worldgen" / "density_function" / "tiki_terrain.json",
    RESOURCES / "data" / "islands" / "worldgen" / "density_function" / "tropical_terrain.json",
    RESOURCES / "data" / "islands" / "worldgen" / "density_function" / "basic_archipelago.json",
    RESOURCES / "data" / "islands" / "worldgen" / "density_function" / "tiki_archipelago.json",
    RESOURCES / "data" / "islands" / "worldgen" / "density_function" / "tropical_archipelago.json",
    RESOURCES / "data" / "islands" / "worldgen" / "noise",
    RESOURCES / "data" / "islands" / "worldgen" / "noise_settings" / "basic.json",
    RESOURCES / "data" / "islands" / "worldgen" / "noise_settings" / "tiki.json",
    RESOURCES / "data" / "islands" / "worldgen" / "noise_settings" / "tropical.json",
    RESOURCES / "data" / "islands" / "worldgen" / "noise_settings",
    RESOURCES / "data" / "islands" / "worldgen" / "density_function",
)


def remove_path(path):
    if path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def main():
    if not SOURCE_JAR.is_file():
        raise SystemExit(f"Missing original Atoll archive: {SOURCE_JAR}")

    with zipfile.ZipFile(SOURCE_JAR) as archive:
        names = set(archive.namelist())
        feature_files = sorted(
            name
            for name in names
            if name.startswith(ATOLL_FEATURE_ROOT) and name.endswith(".json")
        )
        biome_files = sorted(
            name
            for name in names
            if name.startswith(OCEAN_BIOME_ROOT) and name.endswith(".json")
        )

        if len(feature_files) != 21:
            raise SystemExit(
                f"Expected exactly 21 Atoll feature files, found {len(feature_files)}"
            )

        actual_biome_names = {Path(name).name for name in biome_files}
        if actual_biome_names != EXPECTED_OCEAN_BIOMES or len(biome_files) != 9:
            raise SystemExit(
                "Original Atoll biome set differs from the expected nine vanilla ocean biomes"
            )

        remove_path(RESOURCES / "data" / "atoll" / "worldgen")
        remove_path(RESOURCES / "data" / "minecraft" / "worldgen" / "biome")

        for legacy_path in LEGACY_GENERATION_PATHS:
            remove_path(legacy_path)

        source_files = feature_files + biome_files
        for source_name in source_files:
            destination = RESOURCES / source_name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(archive.read(source_name))

        (RESOURCES / "pack.mcmeta").write_bytes(archive.read("pack.mcmeta"))

        print(f"Copied {len(feature_files)} original Atoll feature JSON files.")
        print(f"Copied {len(biome_files)} original Minecraft ocean biome JSON files.")
        print("Copied original Atoll pack.mcmeta byte-for-byte.")
        print("Restored vanilla Overworld terrain settings and preserved custom carver-free ocean biome variants.")
        print("Removed all experimental terrain settings while retaining the custom biome copies.")


if __name__ == "__main__":
    main()
