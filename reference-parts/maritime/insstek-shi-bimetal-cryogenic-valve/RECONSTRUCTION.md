# Bi-metal cryogenic valve body (316L, Inconel 625 lined), InssTek DED for Samsung Heavy Industries: reconstruction

Valve for LNG or cryogenic service; the lining protects the wetted surface from corrosion, with a cheaper stainless body outside (S1).

Catalog row `insstek-shi-bimetal-cryogenic-valve` in [`../catalog.md`](../catalog.md). Process powder DED (InssTek Blown Powder Technology), 5-axis, material 316L/IN625. **Fidelity D**: S1 gives the alloys, the process and the 3 mm lining thickness but no body dimension; the body is a generic DN100 flanged globe valve.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `insstek-shi-bimetal-cryogenic-valve.step` and `insstek-shi-bimetal-cryogenic-valve.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing enters the maritime mainstream](https://www.dnv.com/expert-story/maritime-impact/Additive-Manufacturing-enters-the-maritime-mainstream/) (DNV, 2022-03-24) | copyrighted, cited only | InssTek BPT, 5-axis, two nozzles alternating; SUS316L body, 3 mm Inconel 625 lining; photo (credit InssTek): the valve body |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

`flanged_globe_valve_body()` from `_lib/marine_shapes.py` at NPS 4, 292 mm face to face (ASME B16.10), 13 mm wall. The 3 mm lining is a layer inside that wall (the density used is 316L/IN625, a blend).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `lining` | 3 mm | S1 text: 3 mm Inconel 625 inner lining | stated |
| `nps` | 4 NPS | est.: DN100 (NPS 4), a usual size for LNG fuel and cargo valves; no size published | +-50 % |
| `ftf` | 292 mm | ASME B16.10 face-to-face of a Class 150 flanged globe valve, NPS 4 | +-10 % |
| `wall` | 13 mm | est.: body wall of 10 mm 316L plus the 3 mm lining (S1) | +-30 % |

## What the evidence pins down

- 316L body with a 3 mm Inconel 625 lining on the wetted surface, printed in one setup by powder DED with two nozzles alternating (S1)

## Still guessed

- valve type and size
- port layout
- the real wall and flange class
- **Plausible, not from evidence:** flanged globe-valve body at DN100
- **Plausible, not from evidence:** ASME B16.5 Class 150 flanges
- **Plausible, not from evidence:** single solid shown: the 3 mm lining is inside the 13 mm wall and not drawn as a separate body

## Model and FT-1

- Bounding box 292.0 × 239.7 × 300.0 mm, volume 4494.9 cm³ (36858.4 g in 316L/IN625 by handbook density; 12001.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0626x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0459 (up axis y, height 239.66 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0626 (up axis y, height 239.66 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.053 (up axis y, height 239.66 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slice across the body wall and one flange (about 100 mm wide) on T3, to test the 316L/IN625 interface

## Printing it on FT-1

Print the half-section at about 0.06x on D40 to show the form, or an 11 mm wall coupon (10 mm 316L + 3 mm IN625) to test the lining bond.

## Notes

The row's valve type is not stated in S1; a globe body is a stand-in.
