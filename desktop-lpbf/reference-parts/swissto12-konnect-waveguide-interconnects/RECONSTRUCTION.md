# SWISSto12 Konnect waveguide interconnect (plausible WR-42 double-bend run with flanges): reconstruction

Short printed waveguide run linking RF equipment on a very-high-throughput satellite: a bent run replaces several straight pieces, bends and screws.

Catalog row `swissto12-konnect-waveguide-interconnects` in [`../catalog.md`](../catalog.md). Process LPBF, material aluminum (assumed). **Fidelity D**: S1 shows only photos and gives no dimensions; this is a plausible double-bend WR-42 interconnect.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`swissto12-konnect-waveguide-interconnects.step`](swissto12-konnect-waveguide-interconnects.step), [`swissto12-konnect-waveguide-interconnects.stl`](swissto12-konnect-waveguide-interconnects.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SWISSto12 delivers 3D printed waveguide signal interconnects for Eutelsat Konnect VHTS program](https://3dprintingindustry.com/news/swissto12-delivers-3d-printed-waveguide-signal-interconnects-for-eutelsat-konnect-vhts-program-177577/) (3D Printing Industry, 2021) | copyrighted, cited only (no images used) | printed waveguide interconnects supplied for the Konnect payload |
| S2 | [WR-42 rectangular waveguide, standard inner size 10.668 x 4.318 mm](https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)) (industry standard, n/a) | standard dimensions (cited only) | inner cross-section assumed (K/Ka band) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Guide assumed WR-42 (10.668 x 4.318 mm) with 19 mm square flanges and four holes (assumed).
2. Double-bend H-plane run, 90 mm long with a 30 mm sideways offset, 1 mm walls, mitered corners with round fills.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wr_a` | 10.668 mm | WR-42 inner width (standard); band of the real part not stated | assumed |
| `wr_b` | 4.318 mm | WR-42 inner height (standard) | assumed |
| `wall` | 1 mm | plausible printed wall | +-0.4 |
| `span_x` | 90 mm | plausible: end-to-end length of one interconnect | +-30 |
| `offset_y` | 30 mm | plausible: lateral offset of the two flanges (a double bend) | +-15 |
| `flange` | 19 mm | assumed WR-42 flange (UG-595/U-class), about 19 mm square, 4 holes | assumed |
| `flange_thk` | 3 mm | assumed | +-1 |

## What the evidence pins down

- the part is a printed waveguide interconnect with flanges, supplied for Eutelsat Konnect VHTS (S1)

## Still guessed

- band, guide, geometry, material, mass
- **Plausible, not from evidence:** guide size (WR-42), flange size, bend geometry, run length and offset, wall

## Model and FT-1

- Bounding box 96.0 × 49.0 × 19.0 mm, volume 5.2 cm³ (None g in aluminum (assumed) by handbook density; 13.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.579x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.579 (up axis z, height 19.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.332 (up axis z, height 19.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.212 (up axis y, height 49.0 mm)
- Fine features: none flagged
- Full-size section that fits: the bent run without its flanges (about 90 x 41 x 6.3 mm) at full size, lying flat on the T3 plate

## Printing it on FT-1

With its 19 mm flanges standing upright the part is 19 mm tall, above the 11 mm builds of the T3 plate, so it fits
only at 0.58 scale (the 4.3 mm guide becomes 2.5 mm). Better: print the bent run alone (about 90 x 41 x 6.3 mm) flat
at full size on the T3 plate, flanges left off or printed as 1 mm thin tabs. The flat roof of the 10.7 mm guide is an
overhang: use a teardrop or chamfered roof (the real parts use a rounded profile). Test powder removal from a 4 mm
bore through two bends.
