# Land Rover brake pedal for the British Army, wire-laser DED printed in 17-4PH at the EDA AM Village: reconstruction

Brake pedal of a British Army Land Rover (Defender-family) light vehicle: the hanging lever, pivoted in the pedal box, that pushes the master cylinder's rod. Meltio printed a complete one in 17-4PH at the EDA AM Village as a spare made where it is needed rather than shipped (S1).

Catalog row `british-army-land-rover-brake-pedal-meltio-17-4ph` in [`../catalog.md`](../catalog.md). Process Wire-laser DED (Meltio): body printed upright, supports cut, hooking protrusions added, material 17-4PH. **Fidelity D**: the arm's cranked, flat profile is read from S1's photo of two as-printed pedal bodies on the build plate, but nothing of reliable scale is beside them (the frame's bolts are at another depth), so the 280 mm length is assumed from the class of vehicle; the pad and the added protrusions (pivot boss, pushrod lug) are not shown and are drawn as plausible. The alloy is stated (S1).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`british-army-land-rover-brake-pedal-meltio-17-4ph.step`](british-army-land-rover-brake-pedal-meltio-17-4ph.step), [`british-army-land-rover-brake-pedal-meltio-17-4ph.stl`](british-army-land-rover-brake-pedal-meltio-17-4ph.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Point of need manufacturing: Metal Additive Manufacturing in Defense](https://meltio3d.com/point-of-need-manufacturing-metal-additive-manufacturing-in-defense/) (Meltio, 2026-05) | copyrighted, cited only (photo kept out of the repo) | 'Spare part delocalization: Land Rover brake pedal': 'a complete Land Rover pedal for the UK Army'; 'printing the complete main body, cutting the supports, and subsequently adding the specific protrusions required to hook the pedal'; 17-4PH 'for its fatigue resistance and high Ultimate Tensile Strength' and corrosion resistance against mud; 'Print time: 16h 17s in SS 17-4PH'; the photo placed with it (AM_village_2) shows two as-printed pedal bodies standing upright on the build plate of a Meltio printer, from which the profile is read (the catalog's meltio3d.com/?p=92136 redirects here) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo shows two as-printed pedal bodies standing on the build plate: flat arms about ten mid-widths long,
   with a crank about a third of the way along and a wider curved end.
2. The arm is drawn as straight flat-bar segments (26 mm wide, widening to 34 mm, 10 mm thick) with a 22 mm crank,
   280 mm from pivot to pad (assumed).
3. The pad (70 x 50 x 6 mm) and the protrusions added after printing (a 26 mm pivot boss with a 14 mm bushing bore,
   a pushrod lug with a 10 mm pin hole) are plausible additions, not evidence.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 280 mm | est.: pivot to pad of a Land Rover Defender-type hanging brake pedal; S1's arms are about 10 mid-widths long — sets the scale | +-25 % |
| `arm_w` | 26 mm | S1, the arm's mid-width is about 0.095 of its length | +-20 % on the ratio |
| `arm_w_end` | 34 mm | S1, the curved upper end is about 1.3 times the mid-width | +-20 % |
| `arm_t` | 10 mm | est.: flat-bar thickness of a pedal arm (edge not visible in S1) | +-30 % |
| `crank_at` | 85 mm | S1, the crank starts about 0.3 of the length from the pivot end | +-20 % |
| `crank_off` | 22 mm | S1, the crank offsets the arm by about 0.85 of its width | +-30 % |
| `pivot_od` | 26 mm | est.: pivot boss (one of the protrusions added after printing, S1) | +-25 % |
| `pivot_bore` | 14 mm | est.: bushing bore for the pedal shaft | +-25 % |
| `pivot_len` | 34 mm | est.: pivot boss length across the arm | +-25 % |
| `rod_hole` | 10 mm | est.: pushrod clevis-pin hole in a lug behind the arm (the other added protrusion) | +-25 % |
| `pad_w` | 70 mm | est.: pedal pad width | +-20 % |
| `pad_h` | 50 mm | est.: pedal pad height | +-20 % |
| `pad_t` | 6 mm | est.: pad plate thickness | +-30 % |

## What the evidence pins down

- a flat pedal arm with a crank about a third of the way along and a wider curved end, printed upright two at a time (S1 photo)
- 17-4PH by wire-laser DED, 16 h print, supports cut and hooking protrusions added afterwards (S1)

## Still guessed

- absolute size
- which end is the pivot (the crank is drawn near it)
- the hooking features
- **Plausible, not from evidence:** the pad, pivot boss and pushrod lug (S1 shows the printed main body only)
- **Plausible, not from evidence:** arm thickness
- **Plausible, not from evidence:** all absolute sizes

## Model and FT-1

- Bounding box 302.6 × 70.0 × 119.2 mm, volume 113.7 cm³ (886.6 g in 17-4PH by handbook density; 303.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.157x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis y, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.117 (up axis y, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0678 (up axis y, height 70.0 mm)
- Fine features: none flagged
- Full-size section that fits: the pivot end with the boss, the pushrod lug and the crank: about 108 x 47 x 10 mm flat on T3

## Printing it on FT-1

At about 300 x 70 x 120 mm the pedal needs about 0.16x to fit FT-1 whole. Lying flat, the arm is 10 mm thick, so a
full-size length of arm, with the crank or the pivot boss trimmed to 11 mm, fits the T3 plate. The real part was
deposited upright as beads of 17-4PH wire; an LPBF copy tests the shape, not the bead structure.
