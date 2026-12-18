# Micro-LPBF 17-4PH compliant continuum mechanism (ETH Zurich), straight L1 stack of 72 building blocks: reconstruction

A wire-driven steerable tip for minimally invasive instruments (endonasal, neuro, laparoscopic and ocular surgery, or a catheter): a monolithic stack of thin square rings joined so that each ring's four 80 um beams flex. A pull on a wire through one corner bends the stack into the curve programmed by the joints' sizes, so a surgeon's drawn curve becomes a printed mechanism with no assembly.

Catalog row `ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism` in [`../catalog.md`](../catalog.md). Process micro-LPBF, material 17-4PH. **Fidelity C**: S1, read in full, states the 3.4 mm outer contour, the 80 um beam elements, the 180 um square holes, 72 building blocks over L1's 17.3 mm, the machine, powder and process, and shows one building block (fig. 3a) and the print orientation (fig. 7). The ring's band width and corner pads are scaled from fig. 3a; how neighboring rings are joined (S1's notch volumes, sized per block in its Table 1, which was not readable) is drawn as alternating bridges, and the stack is drawn straight, before shape programming.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism.step`](ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism.step), [`ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism.stl`](ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufactured continuum mechanisms based on shape-programmable and micro-sized building blocks](https://doi.org/10.1080/17452759.2023.2174146) (Danun AN, Elmiger R, Leuenberger F, Niederhauser L, Szlauzys J, Fasel L, Meboldt M (ETH Zurich), Virtual and Physical Prototyping 18(1), 2023) | CC BY 4.0 (cited only; no figure reproduced) | full text read through the lab's browser rig (Table 1's block parameters were not visible): outer contour 3.4 mm, 80 um beam elements, 180 um square holes designed for a 100 um actuation hole and a 50 um wire, 72 building blocks in L1 (17.3 mm long), IPS 26.8 mm long, TruPrint 1000 with a 30 um spot, 12 um layers and 15 um powder, 17-4 PH (H900), supports cut off by wire EDM; fig. 3a (one building block), fig. 7 (print orientation), fig. 8 (case studies with 5 mm scale bars) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 builds each mechanism from building blocks, each a square-like ring of four beam elements that stand at 45 deg
   to the build plate when printed on its side (fig. 3a, fig. 7), with a square actuation hole in each corner. It
   states the 3.4 mm outer contour, the 80 um beams, the 180 um hole design and 72 blocks over L1's 17.3 mm.
2. The 3.4 mm is drawn corner to corner (fig. 8's 5 mm scale bar gives 3.3 mm across the bending plane), so the
   rounded square is 2.58 mm across its flats. Each ring is 80 um thick along the axis on a 0.24 mm pitch, its band
   0.18 mm wide (fig. 3a), with 0.5 mm corner pads around 0.18 mm square holes.
3. Neighboring rings are joined at their side midpoints and at their corners in turn (est.), so every beam spans
   between joints and bends; S1 instead sizes notch volumes between the beams to program each block's stiffness.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `outer` | 3.4 mm | S1 (stated): the mechanisms are sized to an outer contour dimension of 3.4 mm; read as corner to corner, since fig. 8's C1 photo shows it 3.3 mm wide against its 5 mm scale bar, seen across the bending plane, and S1 says the contour meets the < 4 mm size requirement for MIS | +-0.1 mm |
| `corner_r` | 0.3 mm | est.: outer corner radius of the square-like contour, fig. 3a | +-0.1 mm |
| `band` | 0.18 mm | S1 fig. 3a, scaled from the contour: the ring is about 1/14 of its width across | +-0.05 mm |
| `beam_t` | 0.08 mm | S1 (stated): beam element wall thickness t = 80 um, the ring's thickness along the axis (fig. 7) | +-0.01 mm |
| `hole` | 0.18 mm | S1 (stated): an actuation hole of 180 um was chosen, in a squared design, so that it prints 100 um open for a 50 um wire | design |
| `pad` | 0.5 mm | est.: the corner pad that carries each hole, fig. 3a | +-0.1 mm |
| `n_bb` | 72 count | S1 (stated): L1 has 72 building blocks | exact |
| `length` | 17.3 mm | S1 (stated): mechanism length L = 17.3 mm for L1 | +-0.1 mm |
| `bridge` | 0.2 mm | est.: length along a side of the joints between neighboring rings, drawn at the side midpoints and the corners in turn (S1 joins them through notch volumes sized per block in its Table 1, which was not read) | +-0.1 mm |

## What the evidence pins down

- a square-like contour 3.4 mm across, of rings with four beam elements 80 um thick (S1)
- square actuation holes in the four corners, 180 um as designed, for 50 um wires (S1)
- 72 building blocks over 17.3 mm in L1, so a 0.24 mm pitch (S1)
- 17-4 PH (H900) on a TruPrint 1000: 30 um spot, 12 um layers, 15 um powder; supports cut off by wire EDM (S1)

## Still guessed

- the joints between rings and the notch volumes that program the curve
- the ring band width, corner pads and corner radius
- the end fittings at the proximal constraint
- **Plausible, not from evidence:** joints between neighboring rings alternating between the side midpoints and the corners (no notch volumes, like S1's most flexible case C1)
- **Plausible, not from evidence:** 0.18 mm ring band, 0.5 mm corner pads and 0.3 mm corner radius
- **Plausible, not from evidence:** a straight stack (S1's mechanisms bend into their programmed curves only under the wire load)

## Model and FT-1

- Bounding box 17.1 × 2.6 × 2.6 mm, volume 0.0 cm³ (0.1 g in 17-4PH by handbook density; 0.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 4.26 (up axis y, height 2.58 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 2.07 (up axis y, height 2.58 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.2 (up axis y, height 2.58 mm)
- Fine features: smallest wall 0.08 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.18 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: 24 blocks (5.6 mm of the stack) at 3x scale: 7.7 mm across the flats, 16.8 mm long, 0.24 mm beams and 0.54 mm holes, lying on its side on D40 or T3

## Printing it on FT-1

At full size the 80 um beams and 0.18 mm holes are below FT-1's limits (S1 needed a 30 um spot and 12 um layers), so the
whole mechanism is a resolution target rather than a part FT-1 can make. The print piece is 24 building blocks at 3x
scale (7.7 mm across the flats and 10.2 mm corner to corner, 16.8 mm long), lying on its side in S1's diamond orientation so the beams stand at 45 deg and need
no supports inside: its 0.24 mm beams are near FT-1's wall line and its 0.54 mm holes near the hole line. 17-4PH is the
real alloy.
