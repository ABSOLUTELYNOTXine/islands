# World generation design

## Desired landform

Islands appear as separated groups in an otherwise continuous ocean. Each group sits on a broad, gently rising underwater highland. Individual islands emerge from the upper part of that highland, and all land is continuously connected to the original seabed.

## Density composition

The terrain uses two independent horizontal noise fields per preset.

- Archipelago mask: low-frequency field with `firstOctave = -8`. It controls both the broad seafloor uplift and the large-scale spacing between groups.
- Local island mask: higher-frequency field, constrained by the positive core of the archipelago mask. It creates several separate island forms within one group.

The broad seafloor contribution is:

`2.0 × clamp(archipelagoNoise + 0.40, 0, 1)`

The island contribution is:

`4.0 × min(clamp(archipelagoNoise - 0.10, 0, 1), clamp(islandNoise - 0.22, 0, 1))`

With the current vertical density gradient, the maximum broad contribution corresponds to approximately 20 blocks of seafloor rise. The island term adds terrain above the submerged highland only where the local mask and the archipelago core overlap.

Both terms are independent of Y and are added to the same density gradient in both `initial_density_without_jaggedness` and `final_density`. This is what guarantees a connected terrain mass from the island surface through the seamount to the seabed.

## Preset tuning

- Basic: broad groups, moderate local island scale.
- Tropical: same broad group separation and local island scale as Basic, with only Lukewarm and Warm Ocean biomes.
- Tiki: same broad separation between groups, but finer island-scale noise so groups can contain more varied Polynesian-style island chains.

Noise masks are continuous, so the underwater shoulders form gradual slopes rather than abrupt vertical walls. Final spacing and silhouette still require visual inspection in a generated 1.21.1 world and may be tuned after that test.
