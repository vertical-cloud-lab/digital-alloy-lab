# Challenger 3 prototype production part (block with a counterbored hole between two side bars), printed by RBSL by Metal Paste Deposition in 17-4PH (2026): reconstruction

Not stated. RBSL calls it a Challenger 3 prototype production part (S1); a block with a counterbored bolt hole between two bars reads as a spacer, mounting block or bracket (est.). It is one of the several Challenger 3 production parts RBSL prints with design for AM (S2).

Catalog row `rbsl-challenger-3-counterbored-block-metal-paste-17-4ph` in [`../catalog.md`](../catalog.md). Process Metal Paste Deposition (paste extrusion on a ceramic-paste raft, then sintering), material 17-4PH. **Fidelity D**: the layout is read from one oblique photo of the part mid print (S1), with no dimension, drawing or scale object; the 50 mm block width comes from an assumed layer height (+-40 %) and every other length is a ratio of it.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rbsl-challenger-3-counterbored-block-metal-paste-17-4ph.step`](rbsl-challenger-3-counterbored-block-metal-paste-17-4ph.step), [`rbsl-challenger-3-counterbored-block-metal-paste-17-4ph.stl`](rbsl-challenger-3-counterbored-block-metal-paste-17-4ph.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Huge opportunities but no hype (fonmag, Formnext magazine)](https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles_new/huge-opportunities-but-no-hype.html) (Mesago Messe Frankfurt (Formnext); images from Rheinmetall BAE Systems Land, 2026-09-09) | copyrighted, cited only (photos kept out of the repo) | photo Media-04, captioned 'Challenger 3 prototype production part mid print - manufactured by Metal Paste Deposition using 17-4PH Stainless Steel and Ceramic Paste. Lightweighted on left and full infill on right.': two copies side by side on white ceramic-paste rafts under the nozzle, each a center block with a counterbored hole between two side bars; the material and the process |
| S2 | [3D printing bolsters tank production amid new UK investments](https://3dprintingindustry.com/news/3d-printing-bolsters-tank-production-amid-new-uk-investments-235670/) (3D Printing Industry, 2025-01-15) | copyrighted, cited only | RBSL uses design for AM to print several production parts on Challenger 3, and as design authority leads the qualification of its printed parts |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo (Media-04) shows two copies side by side on white ceramic-paste rafts under the nozzle: a lightweighted
   one (open lattice infill) and a full-infill one. Each is a center block with a counterbored hole between two
   full-length bars, with narrow gaps that run down to the raft.
2. The counterbore's ellipse gives the view's foreshortening, so the block is about 1.1 times as long as wide; the
   through hole is about 0.31 and the counterbore about 0.55 of the block's width, and each bar about 0.42.
3. With no scale object, the width comes from the paste layers: at an assumed 0.3 mm each the height printed so
   far is near 10 mm, and the block's front face is about 4.8 times that, so 50 mm (+-40 %). The finished height
   is set at 14 mm.
4. The model is the full-infill version, kept as three bodies as photographed.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `center_w` | 50 mm | est.: no dimension or scale object is published. Paste layers on the photographed faces, at an assumed 0.3 mm each, put the height printed so far near 10 mm, and the center block's front face is about 4.8 times as wide as that — sets the scale of the rest | +-40 % |
| `length` | 56 mm | S1, the counterbore's ellipse gives the view's foreshortening: the block is about 1.1 times as long as it is wide | +-30 % |
| `height` | 14 mm | est.: the photo is mid print, so the finished part is taller than the ~10 mm shown | +-40 % |
| `bar_w` | 21 mm | S1, each side bar about 0.42 of the center block's width | +-25 % |
| `gap` | 2.5 mm | S1, a narrow gap between each bar and the block, running down to the raft | +-50 % |
| `hole` | 15.5 mm | S1, the through hole about 0.31 of the block's width (an M14 clearance hole, est.) | +-25 % |
| `cbore_d` | 27.5 mm | S1, the counterbore about 0.55 of the block's width | +-20 % |
| `cbore_depth` | 3 mm | S1, a shallow step at the top of the hole | +-50 % |
| `edge_r` | 1 mm | est.: small vertical edge radius of a paste-extruded outline | +-1 mm |

## What the evidence pins down

- a rectangular center block with a central through hole and a wider, shallow counterbore on top (S1)
- a full-length bar on each side, separated from the block by a narrow gap that runs down to the raft (S1)
- printed flat by Metal Paste Deposition in 17-4PH on a ceramic-paste raft, in a lightweighted (lattice) and a full-infill version (S1)

## Still guessed

- every absolute size
- what the part does and where it fits on Challenger 3
- the fastener
- the finished height and top surface
- **Plausible, not from evidence:** the overall size
- **Plausible, not from evidence:** the finished height (the photo is mid print)
- **Plausible, not from evidence:** a plain through hole under the counterbore
- **Plausible, not from evidence:** solid infill throughout (the full-infill version; the lightweighted one has a diamond lattice inside)
- **Plausible, not from evidence:** three separate bodies, as photographed: whether the bars join the block above the layers shown is not known

## Model and FT-1

- Bounding box 97.0 × 56.0 × 14.0 mm, volume 68.2 cm³ (532.2 g in 17-4PH by handbook density; 182.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.786x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.786 (up axis z, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.322 (up axis z, height 14.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.212 (up axis y, height 56.0 mm)
- Fine features: none flagged
- Full-size section that fits: the center block's middle at full size, 47 x 47 x 11 mm from the top: the counterbore and the through hole, on the T3 plate

## Printing it on FT-1

At about 97 x 56 x 14 mm the part is a little too wide and too tall for the T3 plate whole. A full-size piece is the
middle of the center block, cut 11 mm down from the top (47 x 47 x 11 mm, T3): the counterbore and the through hole
at full size. The real part is sintered 17-4PH paste, so an LPBF 316L copy (FT-1's second powder) compares two
processes on one geometry. The side bars are plain blocks and need no piece of their own.
