import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / "src" / "main" / "resources"
SOURCE_JAR = ROOT / "atoll.jar"
ATOLL_ROOT = "data/atoll/worldgen"
PROJECT_BIOMES = RESOURCES / "data" / "islands" / "worldgen" / "biome"
BIOME_ALIASES = {
    "tiki_lagoon": "warm_ocean",
    "tiki_reef": "warm_ocean",
}


def parse_source_json(raw):
    text = raw.decode("utf-8")
    text = re.sub(r",\\s*([}\\]])", r"\\1", text)
    return json.loads(text)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\\n",
        encoding="utf-8",
    )


def main():
    if not SOURCE_JAR.is_file():
        raise SystemExit(f"Missing original Atoll archive: {SOURCE_JAR}")

    with zipfile.ZipFile(SOURCE_JAR) as archive:
        names = set(archive.namelist())
        source_features = sorted(
            name
            for name in names
            if name.startswith(ATOLL_ROOT + "/")
            and name.endswith(".json")
            and (
                "/configured_feature/" in name
                or "/placed_feature/" in name
            )
        )
        if len(source_features) != 21:
            raise SystemExit(
                f"Expected 21 original Atoll feature files, found {len(source_features)}"
            )

        for source_name in source_features:
            destination = RESOURCES / source_name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(archive.read(source_name))

        updated_biomes = 0
        for project_path in sorted(PROJECT_BIOMES.glob("*.json")):
            source_biome = BIOME_ALIASES.get(project_path.stem, project_path.stem)
            source_name = f"data/minecraft/worldgen/biome/{source_biome}.json"
            if source_name not in names:
                raise SystemExit(f"Missing source biome in Atoll archive: {source_name}")

            source_biome_data = parse_source_json(archive.read(source_name))
            current_biome_data = json.loads(project_path.read_text(encoding="utf-8"))
            source_stages = source_biome_data.get("features", [])
            current_stages = current_biome_data.get("features", [])
            if len(source_stages) != len(current_stages):
                raise SystemExit(
                    f"Feature-stage count differs for {project_path.name}: "
                    f"{len(current_stages)} vs {len(source_stages)}"
                )

            for stage_index, current_stage in enumerate(current_stages):
                current_stage[:] = [
                    feature
                    for feature in current_stage
                    if not feature.startswith(("islands:", "atoll:"))
                ]
                exact_atoll_features = [
                    feature
                    for feature in source_stages[stage_index]
                    if feature.startswith("atoll:")
                ]
                current_stage.extend(exact_atoll_features)

            write_json(project_path, current_biome_data)
            updated_biomes += 1

    print(f"Imported {len(source_features)} original Atoll feature files.")
    print(
        f"Rewired {updated_biomes} Islands biome definitions to the original "
        "Atoll feature lists."
    )
    print("Tiki Lagoon and Tiki Reef use the original Atoll warm-ocean feature chain.")


if __name__ == "__main__":
    main()
