# Laser-sintered CoCr half-round dumbbell clasp-arm fatigue specimen (3D Systems ProX, Sint-Tech ST2724G): reconstruction

A test specimen standing in for an RPD clasp arm: S1 clamped one grip in a cantilever jig and deflected the other 0.25 to 0.75 mm for up to 30,000 cycles to compare laser-sintered CoCr, cast CoCr and milled PEEK. Laser-sintered CoCr lasted as long as cast CoCr at 0.75 mm.

Catalog row `3dsystems-cocr-rpd-clasp-fatigue-specimen` in [`../catalog.md`](../catalog.md). Process LPBF (DMP), material CoCr. **Fidelity B**: S1's Fig. 1 is a dimensioned drawing: 5 mm round grips, 15 mm from the grip's end to the gauge, a 10 mm gauge and a half-round gauge section 2 mm wide and 1.25 mm tall. Only the second grip's length (scaled from the same drawing) and the transitions' shape are estimated: B.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`3dsystems-cocr-rpd-clasp-fatigue-specimen.step`](3dsystems-cocr-rpd-clasp-fatigue-specimen.step), [`3dsystems-cocr-rpd-clasp-fatigue-specimen.stl`](3dsystems-cocr-rpd-clasp-fatigue-specimen.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Fatigue behavior of removable partial denture cast and laser-sintered cobalt-chromium (CoCr) and polyetheretherketone (PEEK) clasp materials](https://doi.org/10.1002/cre2.645) (Clin Exp Dent Res 8(6):1496-1504, DOI 10.1002/cre2.645 (PMC9760146), 2022-08-08) | CC BY 4.0 (read from the PMC open-access copy; no figure reproduced) | Fig. 1 ('Shape and dimensions of dumbbell test specimens'): 5 mm grip diameter, 15 mm from the grip's end, 10 mm gauge length, half-round gauge section 2 mm wide and 1.25 mm tall. Methods: dumbbell 'according to the dimension outlined in ISO 1143:2021', center part half-round, 1.25 mm cross-sectional dimension; 3D Systems ProX direct metal printer, Sint-Tech ST2724G CoCr powder; one end clamped in a cantilever jig, the other deflected 0.25, 0.50 or 0.75 mm for up to 30,000 cycles |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's Fig. 1 dimensions the specimen: 5 mm round grips, 15 mm from the first grip's end to the gauge, a 10 mm
   gauge, and a half-round gauge section 2 mm wide and 1.25 mm tall (the Methods also give the 1.25 mm).
2. The 15 mm is read as a 12 mm grip plus a 3 mm transition; the second grip is scaled from the drawing (about
   8 mm) with the same 3 mm transition, so the specimen is about 36 mm long.
3. The half-round is a half-ellipse, flat side up as drawn; the transitions are ruled lofts point for point from the
   grip circle to the half-round.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `center_w` | 2 mm | S1 fig. 1 (dimensioned): half-round gauge section 2 mm wide (flat side) | +-0.05 mm |
| `center_h` | 1.25 mm | S1 fig. 1 (dimensioned) and Methods: half-round section 1.25 mm tall | +-0.05 mm |
| `center_len` | 10 mm | S1 fig. 1 (dimensioned): 10 mm gauge length | +-0.5 mm |
| `grip_dia` | 5 mm | S1 fig. 1 (dimensioned): 5 mm round grip | +-0.1 mm |
| `grip_a_to_gauge` | 15 mm | S1 fig. 1 (dimensioned): 15 mm from the first grip's end to the gauge (read as grip plus transition; the drawing's arrow is schematic) | +-1.5 mm |
| `transition` | 3 mm | est.: length of each transition from the round grip to the half-round gauge (S1 fig. 1 shows short smooth tapers, about a fifth of the 15 mm span) | +-1.5 mm |
| `grip_b_len` | 8 mm | S1 fig. 1 (scaled from the 10 mm gauge arrow): the second grip is about 8 mm long | +-3 mm |
| `deflection` | 0.75 mm | S1 (stated): largest test deflection, 0.75 mm (the most typical undercut depth); load case only, not drawn | exact |

## What the evidence pins down

- 5 mm round grips, 15 mm to the gauge, a 10 mm gauge (S1 fig. 1)
- a uniform half-round gauge section 2 mm wide and 1.25 mm tall (S1 fig. 1 and Methods)
- CoCr by DMP on a 3D Systems ProX (S1)

## Still guessed

- the second grip's length (scaled, about 8 mm)
- the transitions' profile and length
- where the half-round sits relative to the grip axis
- build orientation (not stated)
- **Plausible, not from evidence:** straight (ruled) 3 mm transitions from the round grip to the half-round gauge
- **Plausible, not from evidence:** the half-round drawn as a half-ellipse with its bounding box centered on the grip axis

## Model and FT-1

- Bounding box 36.0 × 5.0 × 5.0 mm, volume 0.5 cm³ (3.8 g in CoCr by handbook density; 1.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.22 (up axis z, height 4.96 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.985 (up axis y, height 5.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.572 (up axis y, height 5.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole specimen at full size, lying down on the T3 plate or across the D40 plate

## Printing it on FT-1

The specimen is about 36 mm long and 5 mm across, so it prints whole lying down on the T3 plate or across the D40
plate (5 mm tall). The 1.25 mm half-round gauge is well above FT-1's wall limit, so the print tests a slender
cantilever's straightness and surface rather than resolution; a set of them is a ready fatigue-coupon batch. CoCr
is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
