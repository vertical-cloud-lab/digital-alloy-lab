# Philips-printed focused pure-tungsten 2D anti-scatter grid R12P2 for linac CBCT (patch of the 30 x 400 mm grid: 15 x 40 cells, 30 x 80 mm): reconstruction

Placed on the flat-panel detector of a linac's kV cone-beam CT imager, the grid's septa (each aimed at the x-ray source) stop scattered photons, so CT numbers stay accurate across head to pelvis phantom sizes.

Catalog row `philips-tungsten-2d-antiscatter-grid-cbct` in [`../catalog.md`](../catalog.md). Process LPBF, material W. **Fidelity B**: Table 1 and sec. 2.1 of S1 state the pitch (2 mm), septum (0.1 mm), grid ratio (12), the 3 x 40 cm footprint and the 150 cm focus. The height (22.8 mm) is derived from the grid ratio, not stated. Only a 30 x 80 mm patch of the 400 mm grid is drawn (representative: 15 x 40 of 15 x 200 cells); the frame, the grid's focal axis position and any rim are not described and are not drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`philips-tungsten-2d-antiscatter-grid-cbct.step`](philips-tungsten-2d-antiscatter-grid-cbct.step), [`philips-tungsten-2d-antiscatter-grid-cbct.stl`](philips-tungsten-2d-antiscatter-grid-cbct.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Evaluation of scatter rejection and correction performance of 2D antiscatter grids in cone beam computed tomography (Park, Alexeev, Miller, Miften, Altunbas)](https://arxiv.org/abs/2008.12861) (University of Colorado School of Medicine, 2020) | copyrighted, cited only | sec. 2.1 and table 1: pure tungsten by powder bed laser melting at Philips (Best); grid ratios 8, 12, 16, pitch 2.91, 2, 2 mm; septa 0.1 mm; air interspace; R12P2 and R16P2 3 x 40 cm, R8P3 2 x 40 cm; focused on a TrueBeam CBCT source (sec. 2.2: SID 150 cm); aluminum support frame; fig. 1 photo |
| S2 | [21 CFR 892.1910 Radiographic grid](https://www.ecfr.gov/current/title-21/section-892.1910) (eCFR / US FDA, 2025) | US-gov public domain | classification |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 table 1 gives the R12P2 grid: pitch 2 mm, septa 0.1 mm, grid ratio 12, air interspace. The height is the grid
   ratio times the 1.9 mm interspace, 22.8 mm. S1 sec. 2.1 gives 3 x 40 cm, sec. 2.2 the 150 cm focus.
2. Each septum is a planar plate leaning toward the focal point (two crossing families), fused in CadQuery.
3. Only a 15 x 40 cell patch (30 x 80 mm) at the lateral end of the grid is drawn, where the lean is largest
   (4.6 degrees at 120 mm off axis, 7.6 degrees at the 200 mm end).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `septum` | 0.1 mm | S1 table 1 (stated) | +-0.02 mm (est.) |
| `pitch` | 2 mm | S1 table 1 (stated), R12P2 | exact |
| `ratio` | 12  | S1 table 1 (stated), R12P2: grid ratio = height / interspace width | exact |
| `height` | 22.8 mm | derived: grid ratio 12 x interspace (2.0 - 0.1 = 1.9 mm); S1 does not state the height | +-10 % |
| `focal` | 1500 mm | S1 sec. 2.2 (stated): SID 150 cm; septa focused to the source | +-5 % |
| `width` | 30 mm | S1 sec. 2.1 (stated): 3 cm cranio-caudal | stated |
| `length` | 400 mm | S1 sec. 2.1 (stated): 40 cm lateral (full grid; a patch is drawn) | stated |
| `ncy` | 15 cells | derived: 30 mm / 2 mm pitch | exact |
| `ncx_patch` | 40 cells | est.: a 80 mm patch of the 200 cells along the lateral direction | est. |
| `x_patch` | 120 mm | est.: patch starts 120 mm off the focal axis (the lateral end of the grid), where the septa lean most (focal axis assumed at the grid's lateral center) | est. |

## What the evidence pins down

- pure tungsten 2D grid, 2 mm pitch, 0.1 mm septa, grid ratio 12, air interspace, 30 x 400 mm, focused at 1.5 m, powder bed laser melting at Philips (S1)

## Still guessed

- the exact height (derived 22.8 mm)
- the frame and mounting
- the focal point's lateral position
- **Plausible, not from evidence:** the focal axis at the lateral center of the grid (the offset-detector geometry may shift it)
- **Plausible, not from evidence:** no frame or rim (none is described); the patch ends are cut planes
- **Plausible, not from evidence:** focusing in both directions (S1 says 'focused' 2D grid)

## Model and FT-1

- Bounding box 81.9 × 30.1 × 22.8 mm, volume 5.6 cm³ (107.9 g in W by handbook density; 14.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.482x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.482 (up axis z, height 22.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.421 (up axis y, height 30.1 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.245 (up axis y, height 30.1 mm)
- Fine features: smallest wall 0.1 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest wall 0.0483 mm at 0.482 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: the whole patch (30 x 80 mm, 22.8 mm tall: print the lower 10 mm on the T3 plate)

## Printing it on FT-1

The 0.1 mm septa are below FT-1's resolution (0.20 mm, est.), so print a 0.2 mm septum, 2 mm pitch version of the
lower 10 mm of the patch on the T3 plate (the 82 x 30 mm footprint fits its 108 x 47 mm usable area). Tungsten is
the real material.
