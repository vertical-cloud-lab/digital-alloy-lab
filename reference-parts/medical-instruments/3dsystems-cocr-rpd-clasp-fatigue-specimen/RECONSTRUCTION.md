# Laser-sintered CoCr half-round dumbbell clasp-arm fatigue specimen (3D Systems ProX, Sint-Tech ST2724G): reconstruction

A test specimen standing in for an RPD clasp arm: S1 clamped one grip in a cantilever jig and deflected the other 0.25 to 0.75 mm for up to 30,000 cycles to compare laser-sintered CoCr, cast CoCr and milled PEEK. Laser-sintered CoCr lasted as long as cast CoCr at 0.75 mm.

Catalog row `3dsystems-cocr-rpd-clasp-fatigue-specimen` in [`../catalog.md`](../catalog.md). Process LPBF (DMP), material CoCr. **Fidelity D**: the only stated dimension is the 1.25 mm half-round center section (S1 Methods); the dumbbell's overall length, grips and transitions are in S1's Fig. 1 (ISO 1143), which was not scaled here, so they are estimates. The center section is drawn as a true half-round, 0.625 mm tall.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`3dsystems-cocr-rpd-clasp-fatigue-specimen.step`](3dsystems-cocr-rpd-clasp-fatigue-specimen.step), [`3dsystems-cocr-rpd-clasp-fatigue-specimen.stl`](3dsystems-cocr-rpd-clasp-fatigue-specimen.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Fatigue behavior of removable partial denture cast and laser-sintered cobalt-chromium (CoCr) and milled PEEK clasps (Clin Exp Dent Res)](https://doi.org/10.1002/cre2.645) (see the paper, 2022) | CC BY 4.0 (cited only; no figure reproduced) | Methods: dumbbell-shaped specimens designed with the center part half-round, 1.25 mm cross-sectional dimension, to simulate a typical clasp, 'according to the dimension outlined in ISO 1143:2021' (Fig. 1, not scaled here); 3D Systems ProX direct metal printer, Sint-Tech ST2724G CoCr powder; one end clamped in a cantilever jig, the other deflected 0.25-0.75 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's dumbbell has a half-round center section 1.25 mm across; here that is a half-disk 1.25 mm wide and 0.625 mm tall.
2. Its ends and length (S1 Fig. 1, ISO 1143) are not in the text, so they are drawn as a 20 mm center, two 4 mm
   lofted transitions and two 12 x 5 x 2.5 mm grips (estimates).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `center_w` | 1.25 mm | S1 Methods (stated): half-round center section, 1.25 mm cross-sectional dimension; taken as the width (flat side) of the half-round | +-0.05 mm |
| `center_h` | 0.625 mm | derived: a true half-round is half as tall as it is wide (S1 says 'half-round') | +-0.05 mm |
| `center_len` | 20 mm | est.: the clasp-arm gauge length; S1's Fig. 1 not scaled (a real clasp arm is 11-15 mm; the specimen is longer so the deflection is measured from a clamp) | +-5 mm |
| `end_len` | 12 mm | est.: each dumbbell end (grip) is 12 mm long | +-4 mm |
| `end_w` | 5 mm | est.: grip width | +-1.5 mm |
| `end_t` | 2.5 mm | est.: grip thickness | +-1 mm |
| `transition` | 4 mm | est.: loft length from grip to the half-round center | +-2 mm |
| `deflection` | 0.75 mm | S1 (stated): largest test deflection, 0.75 mm (the most typical undercut depth); load case only, not drawn | exact |

## What the evidence pins down

- a uniform half-round center section 1.25 mm wide (S1)
- CoCr by DMP on a 3D Systems ProX (S1)

## Still guessed

- overall length, grip and transition dimensions (S1 Fig. 1)
- build orientation (not stated)
- **Plausible, not from evidence:** gauge and grip lengths, grip size and the straight lofted transitions (est.)
- **Plausible, not from evidence:** the center section is the rectangle-flat half-round, not the clasp's taper (S1's specimen is uniform)

## Model and FT-1

- Bounding box 52.0 × 5.0 × 2.5 mm, volume 0.4 cm³ (3.0 g in CoCr by handbook density; 1.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.18 (up axis y, height 5.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.688 (up axis y, height 5.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.4 (up axis y, height 5.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole specimen at full size on the T3 plate

## Printing it on FT-1

The specimen is about 52 mm long, so it prints whole on the T3 plate (108 x 47 mm usable) lying flat, flat face down.
The 0.625 mm center height is above FT-1's 0.40 mm line, so this specimen is a fair test of printing a thin
half-round clasp arm. CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
