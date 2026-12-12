from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / "src" / "main" / "resources"
JAVA = ROOT / "src" / "main" / "java" / "io" / "github" / "absolutelynotxine" / "islands" / "AtollDensityFunction.java"


def load_json(relative: str):
    path = RESOURCES / relative
    if not path.is_file():
        raise SystemExit(f"Missing resource: {relative}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"Invalid JSON in {relative}: {exc}") from exc


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def main() -> int:
    noise = load_json("data/islands/worldgen/noise_settings/tiki_atolls.json")
    preset = load_json("data/islands/worldgen/world_preset/tiki_atolls.json")
    normal = load_json("data/minecraft/tags/worldgen/world_preset/normal.json")
    for path in (
        "data/islands/worldgen/noise/tiki_atoll_layout.json",
        "data/islands/worldgen/noise/tiki_atoll_shape.json",
        "data/islands/worldgen/noise/tiki_atoll_detail.json",
    ):
        load_json(path)

    metadata_path = RESOURCES / "META-INF" / "neoforge.mods.toml"
    require(metadata_path.is_file(), "Missing javafml mod metadata")
    metadata = metadata_path.read_text(encoding="utf-8")
    require('modLoader="javafml"' in metadata, "Atoll DensityFunction needs javafml, not lowcodefml")
    require(JAVA.is_file(), "Missing AtollDensityFunction.java")
    java = JAVA.read_text(encoding="utf-8")

    router = noise.get("noise_router", {})
    initial = router.get("initial_density_without_jaggedness")
    final = router.get("final_density")
    require(initial == final, "Tiki Atolls initial and final density fields must be identical")
    require(isinstance(initial, dict) and initial.get("type") == "islands:atoll_surface", "Tiki Atolls must use islands:atoll_surface")
    require(isinstance(initial.get("layout_noise"), dict), "Atoll layout noise must be world-seeded")
    require(isinstance(initial.get("shape_noise"), dict), "Atoll shape noise must be world-seeded")
    require(isinstance(initial.get("detail_noise"), dict), "Atoll detail noise must be world-seeded")
    continents = router.get("continents", {})
    require(continents.get("type") == "islands:atoll_continents", "Tiki biome climate must use the atoll-aligned continentalness function")
    require(continents.get("atoll") == initial, "Tiki biome climate must reuse the exact atoll terrain field")
    biome_function = (ROOT / "src/main/java/io/github/absolutelynotxine/islands/AtollContinentsFunction.java").read_text(encoding="utf-8")
    require("context.blockX(), 30, context.blockZ()" in biome_function, "Atoll biome continentalness must use a fixed reference height")
    require("value / 6.0" in biome_function, "Atoll biome continentalness must distinguish lagoon water from the dry ring")
    require(noise.get("spawn_target", [{}])[0].get("continentalness", [0.0, 0.0])[0] >= 0.85, "Tiki Atolls spawn search must prefer dry land on the atoll ring")
    require(initial.get("spacing", 0) >= 1024, "Atoll spacing is too small")
    require(160 <= initial.get("base_radius", 0) <= 320, "Atoll radius is outside the supported range")
    require(48 <= initial.get("ring_width", 0) <= 112, "Atoll ring width is outside the supported range")
    require(56 <= initial.get("lagoon_floor", 999) <= 60, "Lagoon floor must keep the water about five blocks deep")
    require(initial.get("land_height", 0) > 63, "The atoll ring must emerge above sea level")
    require(initial.get("ocean_floor", 999) <= 24 and initial.get("ocean_floor", 999) < initial.get("lagoon_floor", 0) - 24, "The outer ocean floor must be substantially deeper than the lagoon")
    require(initial.get("shelf_width", 0) >= 180, "The outer shelf must have a gradual transition")
    require(initial.get("channel_half_width", 0) >= 18, "The ocean passages must remain broad enough to read as natural openings")
    require("channelRayMask" in java and "hasOppositeExit" in java, "Java generator must construct one or two directional exits")
    require("valueNoise" not in java and "layoutNoise.compute" in java, "Atoll layout must vary with the world seed")
    require(java.count("layoutNoise.compute(") == 1, "World-seeded cell layout noise must be sampled once per density evaluation")
    require("spacing * 0.371" in java and "spacing * 0.619" in java, "Cell layout noise must be sampled off the exact grid lattice")
    require("smoothstep" in java and "shapeNoise.compute" in java, "Java generator must provide irregular boundaries and smoothed terrain transitions")

    dimensions = preset.get("dimensions", {})
    require(set(dimensions) == {"minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"}, "Tiki Atolls must preserve the vanilla Nether and End")
    overworld = dimensions["minecraft:overworld"].get("generator", {})
    require(overworld.get("settings") == "islands:tiki_atolls", "Tiki Atolls preset must use the new noise settings")
    biome_ids = {entry.get("biome") for entry in overworld.get("biome_source", {}).get("biomes", [])}
    require(biome_ids == {"islands:tiki_lagoon", "islands:tiki_reef"}, "Tiki Atolls must use only the Lagoon and Reef biomes")
    require("islands:tiki_atolls" in normal.get("values", []), "Tiki Atolls must appear in the normal world-preset selector")
    require("islands:tiki" not in normal.get("values", []), "The legacy Tiki island-group preset must not remain selectable")
    print("Validated Tiki Atolls: world-seeded layout noise, irregular ring, one/two passages, shallow lagoon, softened shelf and preserved dimensions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
