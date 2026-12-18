# 2-inch angled copper-nickel tailpiece with a square flange (Hunt Valve / Fairbanks Morse Defense, first AM SUBSAFE Level I part): reconstruction

Pipe-end fitting (tailpiece) of a submarine valve or pipe joint; it replaces a casting and is the first AM part to meet SUBSAFE Level I (S1).

Catalog row `fmd-hunt-valve-subsafe-level-i-cuni-tailpiece` in [`../catalog.md`](../catalog.md). Process Additive manufacturing of copper-nickel (process not stated), machined; SUBSAFE Level I (S1), material CuNi 70/30 (C71500). **Fidelity C**: Shape and proportions are read from one company graphic; the only scale is the stated 2-inch nominal size taken as the spigot bore (about 83 px = 52.5 mm), so the sizes are good to about 25 %, not better. The inside is not shown.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `fmd-hunt-valve-subsafe-level-i-cuni-tailpiece.step` and `fmd-hunt-valve-subsafe-level-i-cuni-tailpiece.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Fairbanks Morse Defense ships first 3D-printed SUBSAFE Level I submarine part](https://3dprinting.com/news/fairbanks-morse-defense-ships-first-3d-printed-subsafe-level-i-submarine-part/) (3DPrinting.com (relaying Fairbanks Morse Defense on LinkedIn, via MarineLink), 2026-11-10) | copyrighted, cited only | 2-inch angled tailpiece, copper-nickel, machined, square flange, replaces a casting; announcement graphic (fairbanks-morse-defense-3d-printed-subsafe-level-i-part-1.webp, 800 x 800 px) for the shape |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The graphic shows the part from above at an angle: a square flange with four holes, a raised round land and a spigot, and below it an offset round flange joined by two parallel legs. The 2-inch nominal size was taken as the spigot bore to scale everything; perspective reduces the near features by an estimated 15 %.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bore` | 52.5 mm | S1 photo: spigot bore about 83 px across, taken as the stated 2-inch nominal size (52.5 mm); the graphic gives no other scale | +-12 mm |
| `spigot_od` | 105 mm | S1 photo: spigot outer about 172 px, 2.07x the bore | +-20 mm |
| `spigot_h` | 25 mm | S1 photo: spigot stands about 40 px above the raised ring | +-8 mm |
| `plate` | 175 mm | S1 photo: square flange about 290 px along its top edge, reduced about 5 % for perspective | +-35 mm |
| `plate_t` | 24 mm | S1 photo: flange edge about 35 px thick | +-8 mm |
| `corner_r` | 10 mm | S1 photo: flange corners slightly rounded | +-5 mm |
| `ring_d` | 140 mm | S1 photo: raised circular land on the flange face about 275 px across | +-28 mm |
| `ring_h` | 5 mm | S1 photo: raised land is a few mm proud (shadow line) | +-3 mm |
| `hole_d` | 34 mm | S1 photo: four corner holes about 55 px across | +-8 mm |
| `hole_pitch` | 130 mm | S1 photo: holes sit about 1/8 of the side in from each edge | +-25 mm |
| `foot_d` | 165 mm | S1 photo: round bottom flange about 310 px across, nearer the camera, reduced about 15 % | +-35 mm |
| `foot_t` | 25 mm | S1 photo: round flange edge about 40 px thick | +-8 mm |
| `leg_d` | 46 mm | S1 photo: each of the two parallel legs about 75 px wide | +-12 mm |
| `leg_gap` | 48 mm | S1 photo: leg centers about 75 px apart | +-15 mm |
| `drop` | 95 mm | S1 photo: legs span about 130 px between the flange underside and the foot top, foreshortened | +-30 mm |
| `offset` | 95 mm | S1 photo: foot sits toward the camera under the flange, 'angled' tailpiece; est. from the view | +-40 mm |
| `tap_d` | 8 mm | S1 photo: small tapped holes on the flange face (two visible) | +-3 mm |

## What the evidence pins down

- a square flange with four corner holes, a raised round land and a short spigot with a bore
- an offset round flange below, joined by two parallel legs
- machined copper-nickel, a replacement for a casting (S1)

## Still guessed

- every dimension (scale from the stated 2-inch size only)
- the inside passage and the angle of the elbow
- the exact alloy (70/30 or 90/10)
- **Plausible, not from evidence:** bore down the spigot and one slanted bore to the foot, enclosed by a neck that joins the two legs (the inside and the space between the legs are not visible)
- **Plausible, not from evidence:** the leg and foot geometry past the view
- **Plausible, not from evidence:** CuNi 70/30 density as a stand-in (S1 says only copper-nickel)

## Model and FT-1

- Bounding box 175.0 × 264.8 × 174.0 mm, volume 1615.6 cm³ (14443.9 g in CuNi 70/30 (C71500) by handbook density; 4313.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0862x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0632 (up axis z, height 174.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0862 (up axis z, height 174.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0719 (up axis z, height 174.0 mm)
- Fine features: smallest channel/hole 0.69 mm at 0.0862 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a half section through the spigot and flange; for FT-1 the spigot with its raised land and one corner hole, at full size, is a 105 mm round, so cut a 39 mm sector or print at 0.35x

## Printing it on FT-1

175 x 265 x 174 mm: no (a CuNi part; LPBF of copper-nickel is not an FT-1 material anyway). A 0.15x scale model fits D40.

## Notes

Material: the source says only copper-nickel; 70/30 (C71500) is used as the density key and is an estimate. The overall angle between the two flanges is a guess.
