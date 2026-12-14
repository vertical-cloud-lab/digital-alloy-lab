# AH-1Z Viper weapons-pylon fitting (FRCE): reconstruction

Weapons pylon attachment fitting for the AH-1Z Viper helicopter; the depot's first flight-certified metal AM part (S1), delivered to the H-1 support team in early 2025.

Catalog row `frce-ah1z-pylon-fitting` in [`../catalog.md`](../catalog.md). Process LPBF, material Aluminum powder (alloy not stated); AlSi10Mg stand-in. **Fidelity C**: outline, thickness and hole sizes are scaled from one DVIDS photo with a gloved hand for scale (S1); the bushing is modeled as a plain bore; the underside is not visible (D).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`frce-ah1z-pylon-fitting.step`](frce-ah1z-pylon-fitting.step), [`frce-ah1z-pylon-fitting.stl`](frce-ah1z-pylon-fitting.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [FRCE delivers first metal 3D printed parts to fleet](https://www.dvidshub.net/news/563693/frce-delivers-first-metal-3d-printed-parts-fleet) (US Navy Fleet Readiness Center East (via DVIDS), 2026-04-27) | US-gov public domain (DVIDS Navy photo) | photo of the part in a nitrile-gloved hand (scale), aluminum, AH-1Z pylon attachment point |
| S2 | [US Navy depot delivers first flight-certified metal 3D printed parts to fleet](https://www.voxelmatters.com/us-navy-depot-delivers-first-flight-certified-metal-3d-printed-parts-to-fleet/) (VoxelMatters, 2026-05-01) | copyrighted, cited only | non-flight-critical certification context |

Committed reference images (public domain or openly licensed only):

- [`ref-dvids-563693-pylon-fitting.jpg`](ref-dvids-563693-pylon-fitting.jpg): the AH-1Z pylon fitting in a gloved hand, used for scaling (S1; US Navy photo via DVIDS (public domain; check the credit line on the DVIDS page))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The DVIDS photo (public domain) shows a small gray tab in a nitrile glove: a raised oval pad at one end holding a brass bushing, a flat tail with one through hole, engraved 'NOT FOR FLIGHT' text.
2. Scale: the glove's palm width across the knuckles taken as 85 mm gives about 0.18 mm per pixel; the tab is about 250 px long (foreshortened), so about 50 mm, 17 mm wide.
3. Built as a 3 mm plate with a 3 mm raised pad at the bushing end, 5 mm bushing bore and a 4.5 mm tail hole. Hand scale gives +-15 % on lengths.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `lug_len` | 50 mm | S1 photo, scaled from the glove (palm across the knuckles taken as 85 mm, about 0.18 mm per pixel; part is foreshortened) | +-8 mm |
| `tab_w` | 17 mm | S1 photo, same scaling | +-3 mm |
| `thk` | 3 mm | S1 photo, edge seen against the fingers | +-1 mm |
| `step_h` | 3 mm | S1 photo: the bushing end is a raised pad about one thickness above the tail | +-1.5 mm |
| `pad_len` | 22 mm | S1 photo | +-4 mm |
| `bush_od` | 9 mm | S1 photo, brass bushing about 50 px | +-2 mm |
| `bush_id` | 5 mm | est.: bushing bore | +-1 mm |
| `tail_hole` | 4.5 mm | S1 photo, about 25 px | +-1 mm |
| `tail_hole_x` | 15 mm | S1 photo: hole centered in the tail | +-3 mm |

## What the evidence pins down

- overall envelope about 50 x 17 x 6 mm, so it prints at full size on FT-1

## Still guessed

- thickness, exact outline, the bushing seat, the engraved marking on the tail
- **Plausible, not from evidence:** part thickness and the step height of the raised pad
- **Plausible, not from evidence:** the bushing seat (brass bushing not modeled, a plain 5 mm bore)
- **Plausible, not from evidence:** the unseen underside, drawn flat
- **Plausible, not from evidence:** corner radii

## Model and FT-1

- Bounding box 50.0 × 17.0 × 6.0 mm, volume 3.5 cm³ (None g in Aluminum powder (alloy not stated); AlSi10Mg stand-in by handbook density; 9.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.83 (up axis z, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.711 (up axis y, height 17.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.413 (up axis y, height 17.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole fitting at full size (50 x 17 x 6 mm) on the T3 plate

## Printing it on FT-1

Fits FT-1 **full size** on the T3 plate lying flat (11 mm builds, part 6 mm tall); several can be nested. The 3 mm plate and 4.5 mm hole are well above the resolution limits. Print in AlSi10Mg; the printed bushing bore will need reaming if you want to press a bushing in.
