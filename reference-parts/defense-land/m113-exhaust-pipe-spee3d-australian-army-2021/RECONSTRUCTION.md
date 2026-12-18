# M113 exhaust pipe (elbow on a square base flange), cold-spray printed in the field at Exercise Koolendong 2021: reconstruction

Replacement exhaust pipe for the Australian Army's M113 armored personnel carriers, one of more than a dozen M113 parts the 1st Combat Service Support Battalion printed on a WarpSPEE3D moved 600 km into the Bradshaw Field Training Area for Exercise Koolendong 2021 (S1, S2). Which exhaust it belongs to (engine or personnel heater) and whether it was fitted are not reported.

Catalog row `m113-exhaust-pipe-spee3d-australian-army-2021` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D WarpSPEE3D), as sprayed (outlet rim chamfered), material CP copper. **Fidelity D**: shape and proportions read from SPEE3D's photo of the as-sprayed part (S2): a square base plate, a collar, a pipe rising and turning about 60 deg, and an obliquely cut outlet. Nothing of known size is in the frame, so the 2.5 in pipe diameter is assumed (+-40 %) and every other length is a ratio read from the photo. The alloy is not published; the dark oxidized surface speckled with pink is the look of as-sprayed copper (as on the wheel bearing cover from the same exercise), so copper is assumed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`m113-exhaust-pipe-spee3d-australian-army-2021.step`](m113-exhaust-pipe-spee3d-australian-army-2021.step), [`m113-exhaust-pipe-spee3d-australian-army-2021.stl`](m113-exhaust-pipe-spee3d-australian-army-2021.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Australian military 3D prints over a dozen armoured vehicle parts in the field](https://3dprint.com/286608/australian-military-3d-prints-over-a-dozen-armoured-vehicle-parts-in-the-field/) (3DPrint.com, 2021-11-09) | copyrighted, cited only | 'more than a dozen different replacement parts for the M113' printed in the field |
| S2 | [Australian Army pushes SPEE3D 3D printer to the limit with latest field test](https://3dprintingindustry.com/news/australian-army-pushes-spee3d-3d-printer-to-the-limit-with-latest-field-test-198827/) (3D Printing Industry, 2021-11-01) | copyrighted, cited only (photo kept out of the repo) | photo 'A replacement exhaust pipe 3D printed on the SPEE3D WarpSPEE3D. Photo via SPEE3D.' (1536 x 1024 px): the as-sprayed part standing on a wooden table, seen from above at about 45 deg: a square base plate, a collar, an elbow rising and turning, and an obliquely cut outlet with a machined chamfer on its rim; dark oxidized surface speckled pink (as-sprayed copper); shape and proportions are read from it |
| S3 | [Australian Army succeeds in producing AM armoured vehicle parts in the field](https://www.metal-am.com/australian-army-succeeds-in-producing-am-armoured-vehicle-parts-in-the-field/) (Metal AM, 2021-11-01) | copyrighted, cited only | second account of the exercise, read from the Internet Archive copy of 2025-10-17 (the site blocks the runner): M113 parts printed, heat treated, machined, tested, certified and installed in the field, and the 2 kg wheel bearing cover; it does not mention the exhaust pipe |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 shows the as-sprayed part standing on a table, seen from above at about 45 deg: a square base plate, a collar
   round the pipe's foot, a pipe rising and turning about 60 deg on a radius of about one diameter, and an outlet
   cut obliquely with a machined chamfer round its rim.
2. Proportions in pipe diameters: base 1.25 square and 0.1 thick, collar 1.1 across and 0.15 tall, straight rise
   0.45, wall 0.1; the mouth is cut by a near-vertical plane half a diameter off the axis, so it runs from the
   elbow's top almost down to the collar, as in S2.
3. No scale: the diameter is assumed at 2.5 in (64 mm); at that size the part is about 1.2 kg in copper, the same
   order as the 2 kg cover printed in 29 minutes in the same exercise.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pipe_od` | 63.5 mm | est.: assumed 2.5 in (no scale in S2; between the personnel heater's small exhaust and the 6V53T engine's 3.5-4 in exhaust); every other length follows from it — sets the scale; the model's 133 cm3 is about 1.2 kg in copper, the same order as the 2 kg wheel bearing cover printed in 29 minutes in the same exercise | +-40 % |
| `wall` | 6.35 mm | S2, the chamfered outlet rim is about 0.1 of the diameter thick | +-30 % |
| `base_w` | 79.375 mm | S2, the square base plate is about 1.25 diameters across | +-15 % |
| `base_t` | 6.35 mm | S2, base plate edge about 0.1 diameter thick | +-40 % |
| `collar_d` | 69.85 mm | S2, a raised collar round the pipe's foot, about 1.1 diameters | +-10 % |
| `collar_h` | 9.525 mm | S2, collar height about 0.15 diameter | +-40 % |
| `rise` | 28.575 mm | S2, the pipe rises straight about 0.45 diameter from the base's underside before turning | +-40 % |
| `bend_r` | 63.5 mm | S2, bend radius about one diameter | +-30 % |
| `bend_a` | 60 deg | S2, the pipe turns about 60 deg from vertical | +-15 deg |
| `outlet_x` | 31.75 mm | S2, the outlet is cut by a near-vertical plane about half a diameter from the base's center: the mouth runs from the top of the elbow down almost to the collar | +-25 % |

## What the evidence pins down

- an elbow on a square base plate with a collar at the pipe's foot and an obliquely cut, chamfered outlet (S2)
- printed on the WarpSPEE3D at Bradshaw Field Training Area in 2021 (S2, S3)

## Still guessed

- absolute size (diameter assumed)
- the alloy (copper assumed from color)
- bend angle and radius
- how it mounts (no bolt holes visible)
- **Plausible, not from evidence:** a round bore of uniform wall
- **Plausible, not from evidence:** the outlet's notch and stepped top edge in S2 (left off)
- **Plausible, not from evidence:** the base plate without bolt holes (S2 shows none; it may be machined later or be the print substrate)

## Model and FT-1

- Bounding box 79.4 × 79.4 × 120.2 mm, volume 133.4 cm³ (1194.9 g in CP copper by handbook density; 356.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.189x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.139 (up axis x, height 79.38 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.189 (up axis x, height 79.38 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.156 (up axis x, height 79.38 mm)
- Fine features: none flagged
- Full-size section that fits: the base plate, collar and pipe foot: an 11 mm slice about 79 x 79 mm (too wide for T3), so a 47 mm strip across it through the bore

## Printing it on FT-1

At about 79 x 79 x 120 mm (with the assumed 64 mm pipe) the elbow does not fit FT-1's beds at full size; a 0.19x
copy fits the D40 plate. The useful full-size piece is a 47 mm strip across the base plate, collar and pipe foot (79 x 47
mm, 11 mm tall), showing the collar and the 6 mm wall. The real part is as-sprayed copper (assumed); an LPBF copy in
a copper alloy tests the geometry, not the process.
