# Prototype Land Rover brake pedal printed by RBSL in four sections by Metal Paste Deposition in 17-4PH and TIG welded together (2026): reconstruction

Brake pedal for a Land Rover: the driver's foot presses the pad, and the arm turns about its pivot to push the master cylinder's pushrod (est.). RBSL printed this prototype in four sections, welded together, to show how splitting a part cuts the cost and time of paste printing it (S1).

Catalog row `rbsl-land-rover-brake-pedal-metal-paste-17-4ph-four-sections` in [`../catalog.md`](../catalog.md). Process Metal Paste Deposition in four sections, sintered, TIG welded together, material 17-4PH. **Fidelity D**: the pad and the arm's root are read from one close photo (S1) with no dimension, drawing or scale object; the 80 mm pad length is an estimate (+-25 %), and the arm above the photo's frame, its length and the pivot are plausible shapes.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rbsl-land-rover-brake-pedal-metal-paste-17-4ph-four-sections.step`](rbsl-land-rover-brake-pedal-metal-paste-17-4ph-four-sections.step), [`rbsl-land-rover-brake-pedal-metal-paste-17-4ph-four-sections.stl`](rbsl-land-rover-brake-pedal-metal-paste-17-4ph-four-sections.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Huge opportunities but no hype (fonmag, Formnext magazine)](https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles_new/huge-opportunities-but-no-hype.html) (Mesago Messe Frankfurt (Formnext); images from Rheinmetall BAE Systems Land, 2026-09-09) | copyrighted, cited only (photos kept out of the repo) | photo 'Pedal', captioned 'Prototype Land Rover brake peddle printed in 4 sections with Metal Paste Deposition in 17-4PH Stainless Steel and TIG welded together to optimized production cost and time.': the pad tray with its rim and perforated floor, and the T-section arm welded across it; the material, process and four-section split |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo shows the pad and the arm's root close up: a rounded rectangular tray with a raised rim and a floor
   pierced by round holes (about 7 along and 5 across), and a T-section arm (a flange over a web) welded across it
   with visible TIG beads, rising away at about 35 deg. Heat tint covers the arm and the welds.
2. Read from the photo: the pad about 0.75 as wide as it is long, the rim about 0.13 of the length tall, the holes
   about 0.075 of the length across, and the flange about 0.22 of it.
3. With no scale object, the pad is taken as 80 mm long (+-25 %), a light-vehicle pedal pad with 6 mm holes.
4. Above the frame, the arm is drawn straight to a pivot boss 200 mm away; that part and the pivot are guesses.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pad_l` | 80 mm | est.: no dimension or scale object is published. A light-vehicle brake pedal pad, and with 6 mm floor holes about 0.075 of the pad's length in S1 — sets the scale of the rest | +-25 % |
| `pad_w` | 60 mm | S1, the pad about 0.75 as wide as it is long | +-20 % |
| `rim_h` | 10 mm | S1, the rim about 0.13 of the pad's length tall | +-30 % |
| `rim_t` | 3.5 mm | S1, a thin printed rim, about 0.045 of the pad's length | +-40 % |
| `floor_t` | 3 mm | est.: floor thickness (the holes show its depth, about half a hole diameter) | +-40 % |
| `hole` | 6 mm | S1, round floor holes about 0.075 of the pad's length | +-30 % |
| `pitch` | 10 mm | S1, about 7 holes along the pad and 5 across | +-20 % |
| `corner_r` | 8 mm | S1, the pad's rounded corners | +-40 % |
| `flange_w` | 18 mm | S1, the arm's top flange about 0.22 of the pad's length across | +-25 % |
| `flange_t` | 4 mm | est.: flange thickness | +-40 % |
| `web_h` | 16 mm | S1, the web under the flange about as deep as the flange is wide | +-30 % |
| `web_t` | 4 mm | est.: web thickness | +-40 % |
| `arm_angle` | 35 deg | S1, the arm leaves the pad at about 35 deg to its floor | +-10 deg |
| `arm_len` | 200 mm | est.: pad to pivot of a hanging light-vehicle brake pedal; the arm above the photo's frame is not shown | +-30 % |
| `pivot_od` | 26 mm | est.: pivot boss at the top of the arm (not shown) | +-25 % |
| `pivot_bore` | 14 mm | est.: bushing bore for the pedal shaft (not shown) | +-25 % |
| `pivot_len` | 34 mm | est.: pivot boss length across the arm (not shown) | +-25 % |

## What the evidence pins down

- a rectangular pad tray with rounded corners, a raised rim and a floor pierced by a grid of round holes (S1)
- a T-section arm, a flange over a web, welded to the pad with visible TIG beads (S1)
- printed in four sections by Metal Paste Deposition in 17-4PH and TIG welded to cut production cost and time (S1)

## Still guessed

- every absolute size
- the arm's shape and length above the pad
- the pivot and the pushrod attachment
- the Land Rover model and its user
- **Plausible, not from evidence:** the overall size
- **Plausible, not from evidence:** a straight arm at 35 deg from the pad to a pivot boss 200 mm away
- **Plausible, not from evidence:** the pivot boss and bore
- **Plausible, not from evidence:** which joints are the welds (S1 shows the weld beads at the arm's root; the other two sections are out of frame)
- **Plausible, not from evidence:** a 7 x 5 grid of floor holes

## Model and FT-1

- Bounding box 189.1 × 60.0 × 138.4 mm, volume 56.2 cm³ (438.5 g in 17-4PH by handbook density; 150.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.183x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.183 (up axis y, height 60.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.156 (up axis y, height 60.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.108 (up axis z, height 138.4 mm)
- Fine features: none flagged
- Full-size section that fits: a corner of the pad at full size: the rim and a block of perforated floor, about 46 x 27 x 10 mm on the T3 plate

## Printing it on FT-1

The whole pedal is far larger than FT-1's beds, and its arm is a guess. A full-size piece is a corner of the pad
(about 46 x 27 x 10 mm, T3): the 3.5 mm rim and a block of 6 mm holes through the 3 mm floor, printed as one of
RBSL's four sections would be. The real part is sintered 17-4PH paste; FT-1's 316L is the matching steel family.
