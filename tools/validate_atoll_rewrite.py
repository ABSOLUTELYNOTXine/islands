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

    require(280 <= initial.get("spacing", 0) <= 400, "Atoll spacing must retain compact separation")
    require(40 <= initial.get("base_radius", 0) <= 50, "Atoll radius must match the 70-80 block land-segment target")
    require(initial.get("radius_variation", 999) <= 4, "Atoll sizes must vary only moderately around the compact reference scale")
    require(25 <= initial.get("ring_width", 0) <= 35, "The land rim must remain 25 to 35 blocks wide")
    require(56 <= initial.get("lagoon_floor", 999) <= 60, "Lagoon floor must retain shallow water")
    require(initial.get("land_height", 0) > 63, "Atoll ring must emerge above sea level")
    require(initial.get("ocean_floor", 999) <= 24 and initial.get("ocean_floor", 999) < initial.get("lagoon_floor", 0) - 24, "Outer ocean must be substantially deeper than lagoon")
    require(60 <= initial.get("shelf_width", 0) <= 90, "Outer shelf must stay smooth without inflating the atoll footprint")
    require(5 <= initial.get("channel_half_width", 0) <= 10, "Passage clear width must stay around 10 to 20 blocks")
    require("PASSAGE_FLOOR = 62.0" in java, "Passage floor must leave exactly one block of water at sea level 63")
    require("sandbarMask" in java and "PASSAGE_FLOOR + sandbarMask * 1.0" in java and "channelSandbarRayMask" in java, "Passages must contain sparse, compact sand obstacles")
    require("smoothstep(outerRadius - 2.0, outerRadius + 22.0" in java, "Passages must ease into the outer reef shelf")
    require("hasOppositeExit" in java and "channelRayMask" in java, "Atolls must generate one or two natural passages")
    require("layoutNoise.compute(" in java and java.count("layoutNoise.compute(") == 1, "Atoll layout noise must be sampled once per density evaluation")
    require("spacing * 0.371" in java and "spacing * 0.619" in java, "Cell noise must be sampled off the exact grid lattice")
    require("Math.max(4.0, localRingWidth * 0.16)" in java, "Shore transitions must leave a dry land rim")

    tree_path = "src/main/java/io/github/absolutelynotxine/islands/TikiSpheroidTreeFeature.java"
    tree_java = (ROOT / tree_path).read_text(encoding="utf-8")
    require("for (int y = -1; y <= 1; y++)" in tree_java, "Spheroid foliage must use three vertical layers")
    require("(y == 0) ? 3 : 2" in tree_java, "Spheroid foliage radius must match the supplied pattern")
    require("x == 0 && z == 0 && y <= 0" in tree_java, "The top foliage layer must close the canopy while lower centre blocks preserve the trunk")
    require("ax == 3 && az == 3 || ax + az > 4" in tree_java and "ax == 2 && az == 2" in tree_java, "Spheroid foliage corner trimming must match the supplied pattern")
    require("Blocks.JUNGLE_LOG" in tree_java and "Blocks.JUNGLE_LEAVES" in tree_java, "Tiki trees must use jungle wood and foliage")
    require("LeavesBlock.PERSISTENT" in tree_java, "Custom foliage must not decay")
    mod_java = (ROOT / "src/main/java/io/github/absolutelynotxine/islands/IslandsMod.java").read_text(encoding="utf-8")
    require('FEATURES.register("tiki_spheroid_tree"' in mod_java, "Custom spheroid tree feature must be registered")
    tree_config = load_json("data/islands/worldgen/configured_feature/tiki_spheroid_tree.json")
    require(tree_config.get("type") == "islands:tiki_spheroid_tree", "Tiki spheroid tree configured feature is missing")
    placed_tree = load_json("data/islands/worldgen/placed_feature/tiki_spheroid_tree.json")
    require(placed_tree.get("feature") == "islands:tiki_spheroid_tree", "Tiki spheroid tree placed feature must point to its configured feature")
    require(placed_tree.get("placement") == [], "Tiki spheroid tree placement is inherited from the vegetation selector")
    vegetation = load_json("data/islands/worldgen/configured_feature/vegetation_tiki.json")
    selected = [entry.get("feature") for entry in vegetation.get("config", {}).get("features", [])]
    require("islands:tiki_spheroid_tree" in selected and "minecraft:jungle_tree" not in selected, "Tiki vegetation selector must use only the custom spheroid tree")
    modifier = load_json("data/islands/neoforge/biome_modifier/remove_vanilla_jungle_trees.json")
    require(modifier.get("type") == "neoforge:remove_features" and modifier.get("features") == "minecraft:trees_jungle", "Vanilla jungle tree duplication must be removed from Tiki")
    require(modifier.get("steps") == ["vegetal_decoration"], "Vanilla tree removal must be limited to vegetation decoration")

    dimensions = preset.get("dimensions", {})
    require(set(dimensions) == {"minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"}, "Tiki must preserve the vanilla Nether and End")
    generator = dimensions["minecraft:overworld"].get("generator", {})
    require(generator.get("settings") == "islands:tiki_atolls", "Tiki preset must use the new small-scale atoll settings")
    biomes = {entry.get("biome") for entry in generator.get("biome_source", {}).get("biomes", [])}
    require(biomes == {"islands:tiki_lagoon", "islands:tiki_reef"}, "Tiki must use Lagoon and Reef biomes")
    require("islands:tiki" in normal.get("values", []) and "islands:tiki_atolls" not in normal.get("values", []), "Keep the existing Tiki preset ID")
    print("Validated compact Tiki atolls, 25-35 block rim, two-exit land arcs around 70-80 blocks and 10-20 block passages with sparse sand obstacles, custom spheroid jungle trees, lagoon, softened reef shelf and vanilla dimensions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
