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
    preset = load_json("data/islands/worldgen/world_preset/tiki.json")
    normal = load_json("data/minecraft/tags/worldgen/world_preset/normal.json")
    for path in (
        "data/islands/worldgen/noise/tiki_atoll_layout.json",
        "data/islands/worldgen/noise/tiki_atoll_shape.json",
        "data/islands/worldgen/noise/tiki_atoll_detail.json",
    ):
        load_json(path)

    metadata = (RESOURCES / "META-INF" / "neoforge.mods.toml").read_text(encoding="utf-8")
    require('modLoader="javafml"' in metadata, "Atoll DensityFunction needs JavaFML")
    require(JAVA.is_file(), "Missing AtollDensityFunction.java")
    java = JAVA.read_text(encoding="utf-8")

    router = noise.get("noise_router", {})
    initial = router.get("initial_density_without_jaggedness")
    final = router.get("final_density")
    require(initial == final, "Tiki initial and final density fields must be identical")
    require(isinstance(initial, dict) and initial.get("type") == "islands:atoll_surface", "Tiki must use islands:atoll_surface")
    require(initial.get("layout_noise") and initial.get("shape_noise") and initial.get("detail_noise"), "Atoll world-seeded noise inputs are required")

    continents = router.get("continents", {})
    require(continents.get("type") == "islands:atoll_continents", "Tiki biome climate must follow the atoll")
    require(continents.get("atoll") == initial, "Biome climate must reuse the exact atoll terrain field")
    biome_function = (ROOT / "src/main/java/io/github/absolutelynotxine/islands/AtollContinentsFunction.java").read_text(encoding="utf-8")
    require("context.blockX(), 30, context.blockZ()" in biome_function and "value / 6.0" in biome_function, "Atoll biome climate normalization is missing")

    spawn_range = noise.get("spawn_target", [{}])[0].get("continentalness", [0.0, 0.0])
    require(spawn_range[0] >= 0.85, "Tiki spawn search must prefer the dry ring")

    require(480 <= initial.get("spacing", 0) <= 640, "Atoll centre spacing must keep the new small-scale layout")
    require(88 <= initial.get("base_radius", 0) <= 136, "Atoll outer radius must stay close to the reference scale")
    require(initial.get("radius_variation", 999) <= 10, "Atoll sizes must vary only moderately around the reference scale")
    require(32 <= initial.get("ring_width", 0) <= 52, "The land rim must not become excessively wide")
    require(56 <= initial.get("lagoon_floor", 999) <= 60, "Lagoon floor must retain shallow water")
    require(initial.get("land_height", 0) > 63, "Atoll ring must emerge above sea level")
    require(initial.get("ocean_floor", 999) <= 24 and initial.get("ocean_floor", 999) < initial.get("lagoon_floor", 0) - 24, "Outer ocean must be substantially deeper than lagoon")
    require(90 <= initial.get("shelf_width", 0) <= 135, "Outer shelf must remain broad but not inflate the atoll footprint")
    require(14 <= initial.get("channel_half_width", 0) <= 19, "Passages must be broad, not narrow cracks")
    require("PASSAGE_FLOOR = 62.0" in java, "Passage floor must leave exactly one block of water at sea level 63")
    require("sandbarMask" in java and "PASSAGE_FLOOR + sandbarMask * 1.5" in java, "Passages must contain occasional shallow sand bars")
    require("smoothstep(outerRadius - 3.0, outerRadius + 30.0" in java, "Passages must ease into the outer reef shelf")
    require("hasOppositeExit" in java and "channelRayMask" in java, "Atolls must generate one or two natural passages")
    require("layoutNoise.compute(" in java and java.count("layoutNoise.compute(") == 1, "Atoll layout noise must be sampled once per density evaluation")
    require("spacing * 0.371" in java and "spacing * 0.619" in java, "Cell noise must be sampled off the exact grid lattice")
    require("Math.max(6.0, localRingWidth * 0.18)" in java, "Shore transitions must leave a dry land rim")

    dimensions = preset.get("dimensions", {})
    require(set(dimensions) == {"minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"}, "Tiki must preserve the vanilla Nether and End")
    generator = dimensions["minecraft:overworld"].get("generator", {})
    require(generator.get("settings") == "islands:tiki_atolls", "Tiki preset must use the new small-scale atoll settings")
    biomes = {entry.get("biome") for entry in generator.get("biome_source", {}).get("biomes", [])}
    require(biomes == {"islands:tiki_lagoon", "islands:tiki_reef"}, "Tiki must use Lagoon and Reef biomes")
    require("islands:tiki" in normal.get("values", []) and "islands:tiki_atolls" not in normal.get("values", []), "Keep the existing Tiki preset ID")
    print("Validated compact Tiki atolls, world-seeded ring variation, one/two shallow sand-bottom passages, lagoon, softened reef shelf and vanilla dimensions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
