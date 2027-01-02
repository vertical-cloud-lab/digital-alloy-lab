# Fusion TTA (Fusion Implants; 3D-printed titanium tibial tuberosity advancement cage), typical mid-range size: reconstruction

Holds the tibial tuberosity forward after a tibial tuberosity advancement (TTA) osteotomy in a dog with a cranial cruciate ligament deficiency, and lets bone grow through its porous body. Fusion Implants printed it in titanium and reports over 4,000 operations by 2019 (S1).

Catalog row `fusion-implants-fusion-tta-printed-titanium-cage` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: the maker publishes no dimensions (S1 states only titanium and laser powder bed fusion). The 9 x 20 mm envelope is a mid-range size from other makers' size ranges (S2); the 11 mm height, taper, frame, lattice and lugs are all estimated. The titanium alloy grade is also not stated (Ti-6Al-4V assumed).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`fusion-implants-fusion-tta-printed-titanium-cage.step`](fusion-implants-fusion-tta-printed-titanium-cage.step), [`fusion-implants-fusion-tta-printed-titanium-cage.stl`](fusion-implants-fusion-tta-printed-titanium-cage.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Fusion Implants: leading the way in biomedical solutions (Made Smarter case study)](https://www.madesmarter.uk/media/hk2mxfut/fusion-implants-case-study.pdf) (Made Smarter (UK), 2019) | copyrighted, cited only | the implant is 3D printed in titanium by laser powder bed fusion; over 4,000 operations. No dimensions |
| S2 | [TTA cage size ranges of other makers (Leibinger TTA RAPID surgery instructions; True Surgical and Eickemeyer listings)](https://leibinger.vet/tta-rapid/tta-rapid-surgery-instructions/) (Rita Leibinger Medical; True Surgical; Eickemeyer, read 2026-12-17) | copyrighted, cited only | TTA cages are sold 2-18 mm wide (advancement) and about 13-22 mm long, so 9 x 20 mm is a mid-range size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the process and material but no dimensions, so the envelope is a mid-range size of the cage class (S2):
   9 mm wide, 20 mm long, 11 mm high.
2. A 0.9 mm solid frame surrounds a representative cubic strut lattice (three orthogonal channel arrays cut from a
   core); the two bone faces (cranial and caudal) are open.
3. Two 1.2 mm screw lugs with 2.5 mm holes stand on one side; an 8 deg edge chamfer stands in for the wedge taper.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 9 mm | est.: mid-range TTA advancement (S2: classes sell 2-18 mm); Fusion's sizes not published | +-50 % |
| `length` | 20 mm | est.: mid-range cage length in the 13-22 mm range of S2 | +-25 % |
| `height` | 11 mm | est.: proximo-distal height of a TTA cage, about its width plus a little | +-30 % |
| `taper_deg` | 8 deg | est.: TTA cages are wedges so the cranial face follows the tibial crest | +-6 deg |
| `frame_t` | 0.9 mm | est.: solid frame thickness | +-0.3 mm |
| `cell` | 1.6 mm | est.: representative lattice pitch (printed ingrowth lattices run 1-2 mm) | +-0.5 mm |
| `strut` | 0.6 mm | est.: strut width | +-0.2 mm |
| `lug_t` | 1.2 mm | est.: screw lug thickness | +-0.4 mm |
| `lug_reach` | 6 mm | est.: lug projection past the cage face | +-2 mm |
| `lug_w` | 5 mm | est.: lug width | +-1.5 mm |
| `screw_hole` | 2.5 mm | est.: 2.4 mm cortex screw clearance, as in the class (S2) | +-0.2 mm |

## What the evidence pins down

- a porous titanium TTA cage made by LPBF, class sizes 2-18 mm wide (S1, S2)

## Still guessed

- every dimension
- the lattice type
- how it is fixed (lugs here)
- the titanium alloy grade
- **Plausible, not from evidence:** a representative simple-cubic lattice (1.6 mm pitch, 0.6 mm struts) in a solid frame open on both bone faces
- **Plausible, not from evidence:** two lugs on one side with 2.5 mm holes; the real Fusion screw layout is not published
- **Plausible, not from evidence:** an 8 deg wedge chamfer on the cranial-proximal edge

## Model and FT-1

- Bounding box 15.0 × 21.2 × 11.0 mm, volume 1.1 cm³ (4.9 g in Ti-6Al-4V by handbook density; 3.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1 (up axis z, height 11.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.36 (up axis z, height 11.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.871 (up axis x, height 15.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole cage at full size, about 15 x 20 x 11 mm with its lugs

## Printing it on FT-1

Fits FT-1 whole at full size on any bed. Stand it on its distal face so the lugs are vertical. 0.6 mm struts and
1.0 mm pores test lattice resolution (struts above the 0.40 mm line; depowdering matters for the pores).
