# F-35 BALD (bleed air leak detect) bracket, EBM titanium (Lockheed Martin / ORNL, 2013): reconstruction

A small bracket in the F-35's bleed air leak detection (BALD) system, on the hot side of the F135 engine installation: it holds the leak-detect sensing elements or their fittings along the bleed ducts (the two round openings). Lockheed Martin and Oak Ridge National Laboratory made it by electron beam melting as a case study in cutting cost and scrap: the machined original had a buy-to-fly ratio of about 33:1, the printed one about 1:1, and as a lightly loaded tertiary structure it was easier to certify (S1, S3).

Catalog row `lockheed-f35-bald-bleed-air-leak-detect-bracket` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity C**: shape from the ORNL photo of the bracket (S4 fig. 1): a thin plate with two ringed round openings, a bent foot with one hole and a small bent tab; the scale rests on assuming the foot hole is a #10 clearance (5 mm, 26 px), so sizes are +-30 %.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lockheed-f35-bald-bleed-air-leak-detect-bracket.step`](lockheed-f35-bald-bleed-air-leak-detect-bracket.step), [`lockheed-f35-bald-bleed-air-leak-detect-bracket.stl`](lockheed-f35-bald-bleed-air-leak-detect-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Analysis of business models for the use of additive manufacturing for maintenance and sustainment (thesis)]() ((Edison reference), 2017) | copyrighted, cited only | the catalog row: buy-to-fly 33:1 to about 1:1, properties consistent with conventional |
| S2 | [Laser-based additive manufacturing technologies for aerospace applications](https://doi.org/10.1002/adem.201900617) (Advanced Engineering Materials, 2019) | copyrighted, cited only | the catalog row |
| S3 | [Case study: additive manufacturing of aerospace brackets (R. R. Dehoff, C. Tallman, C. E. Duty, W. H. Peter, Y. Yamamoto, W. Chen, C. A. Blue)](https://www.osti.gov/biblio/1069333-case-study-additive-manufacturing-aerospace-brackets) (Advanced Materials & Processes 171(3):19-22 (ASM); OSTI 1069333, 2013-03) | copyrighted, cited only | the BALD bracket on the hot side of the engine of the F-35, a tertiary structure under light loading, chosen to show AM cutting cost and scrap (abstract via search summary; full text not read) |
| S4 | [Electron beam melting technology improvements, CRADA final report NFE-12-04045 (R. R. Dehoff)](https://info.ornl.gov/sites/publications/Files/Pub122196.pdf) (Oak Ridge National Laboratory, ORNL/TM-2019/1092, 2019-01-18) | approved for public release; copyrighted, cited only | fig. 1 (right): photo of the BALD bracket, listed among ORNL/Arcam EBM applications (process EBM) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Shape from S4 fig. 1 (a photo of the bracket over an F-35): a flat plate with a chamfered corner and a notched
   end, two round openings each in a raised spot-faced ring, a 90-degree foot at one end with a fastener hole near
   its rounded tip, and a small 90-degree tab with a screw at the other.
2. Scale: assuming the foot hole is a #10 clearance (5.0 mm, 26 px) gives 0.192 mm/px: the plate is about 100 x 44 mm,
   2 mm thick, with 23 mm openings 38 mm apart (+-30 %).
3. Ring height, bend radius and the tab-hole size are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `foot_hole` | 5 mm | est.: #10 fastener clearance; 26 px in S4 fig. 1 — sets the photo scale | +-30 % |
| `plate_len` | 99.84 mm | S4 fig. 1 photo, scaled at 0.192 mm/px from the assumed 5.0 mm foot hole; 520 px between the two bends | +-30 % |
| `plate_h` | 44.16 mm | S4 fig. 1 photo, scaled at 0.192 mm/px from the assumed 5.0 mm foot hole; 230 px tall | +-30 % |
| `t` | 2 mm | S4 fig. 1 photo, scaled at 0.192 mm/px from the assumed 5.0 mm foot hole; edge about 10 px | +-0.8 |
| `big_hole` | 23.04 mm | S4 fig. 1 photo, scaled at 0.192 mm/px from the assumed 5.0 mm foot hole; 120 px across (the round openings) | +-30 % |
| `ring_od` | 35.52 mm | S4 fig. 1 photo, scaled at 0.192 mm/px from the assumed 5.0 mm foot hole; raised ring around each opening | +-30 % |
| `ring_h` | 1 mm | est.: the spot-faced ring stands about half the plate thickness proud | +-0.5 |
| `hole_pitch` | 38.4 mm | S4 fig. 1 photo, scaled at 0.192 mm/px from the assumed 5.0 mm foot hole; 200 px between opening centers | +-30 % |
| `foot_len` | 38.4 mm | S4 fig. 1 photo, scaled at 0.192 mm/px from the assumed 5.0 mm foot hole; bent foot about 200 px long | +-35 % |
| `foot_w` | 23.04 mm | S4 fig. 1 photo, scaled at 0.192 mm/px from the assumed 5.0 mm foot hole | +-35 % |
| `tab_len` | 13.44 mm | S4 fig. 1 photo, scaled at 0.192 mm/px from the assumed 5.0 mm foot hole; small bent tab at the far end | +-40 % |
| `tab_w` | 10.56 mm | S4 fig. 1 photo, scaled at 0.192 mm/px from the assumed 5.0 mm foot hole | +-40 % |
| `tab_hole` | 4.2 mm | est.: #8 fastener clearance (a screw is visible in the tab) | +-1 |
| `bend_r` | 2 mm | est.: inside bend radius, about 1 t (the shape copies the formed/machined original) | +-1 |

## What the evidence pins down

- the shape: one flat plate, two round openings with raised rings, a 90-degree foot with a fastener hole, a small 90-degree tab with a screw (S4 fig. 1)
- process EBM (S4); a lightly loaded tertiary structure on the hot side of the engine (S3)

## Still guessed

- absolute scale (+-30 %)
- what passes through the openings
- alloy grade
- **Plausible, not from evidence:** Ti-6Al-4V: the alloy is not stated in what I read; Arcam EBM's standard titanium grade is assumed
- **Plausible, not from evidence:** the hidden back face and the exact bend geometry
- **Plausible, not from evidence:** the opening size (23 mm) as a grommet or sensing-element passage

## Model and FT-1

- Bounding box 99.8 × 40.4 × 44.2 mm, volume 9.9 cm³ (43.7 g in Ti-6Al-4V by handbook density; 26.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.332x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.272 (up axis y, height 40.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.332 (up axis z, height 44.16 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.193 (up axis z, height 44.16 mm)
- Fine features: none flagged
- Full-size section that fits: the plate with both ringed openings, full size, lying flat (about 100 x 44 x 3 mm) fits the T3 plate; the foot and tab are bent up out of plane and would print as short walls

## Printing it on FT-1

Lying on its back face the bracket is about 100 x 44 mm with the foot and tab standing up 38 and 13 mm; the plate
and rings fit the T3 plate full size if the foot is trimmed to the 11 mm build height, or the whole bracket fits at
the scale the wrapper reports. The 2 mm plate and 1 mm rings are well above FT-1's resolution.
