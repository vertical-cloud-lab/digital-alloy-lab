# Non-assembly steerable grasper with lattice-flexure rolling joints (TU Delft BITE, Ti6Al4V, printed in one piece): reconstruction

A laparoscopic-style grasper that opens, closes and steers its jaws through rigid rods and rolling joints whose flexures are printed titanium lattices, so the whole mechanism comes off the plate in one piece with no assembly and no surface finishing. It is a TU Delft research prototype: it closed fully and steered 20 deg before the grasper-side lattices failed (S1).

Catalog row `tudelft-bite-non-assembly-titanium-steerable-grasper` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material Ti-6Al-4V. **Fidelity C**: the mechanism's cross-section is stated in S1's text: 15.5 mm total width, 5 mm height, 5 mm and 7.5 mm joints, 1 mm rods, 5 mm flexures, 0.26 mm lattice walls with 0.20 mm struts on a 1 mm grid, 0.15 mm clearance and jaws printed 30 deg open. The plan-view outline is scaled from the S1 Fig. 12b drawing using the stated width (0.244 mm/px): the 142 mm overall length, the jaws (17.6 mm reach, 3.8 to 2.6 mm wide), the handle-joint position, the four lattice strips, the meander of the middle rod and the 72 mm finger rings (+-3-5 %). Estimated: serration pitch and depth, the ring band width, and how the flexures wrap each joint. Since the length and outline come from a figure, the part as a whole is C, with B-level numbers across it.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`tudelft-bite-non-assembly-titanium-steerable-grasper.step`](tudelft-bite-non-assembly-titanium-steerable-grasper.step), [`tudelft-bite-non-assembly-titanium-steerable-grasper.stl`](tudelft-bite-non-assembly-titanium-steerable-grasper.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printer-driven design of a non-assembly titanium surgical instrument using compliant lattice flexures (Materials & Design 240, 112845)](https://doi.org/10.1016/j.matdes.2024.112845) (Lussenburg K, van Starkenburg R, Sakes A, Breedveld P (TU Delft), 2024) | CC BY 4.0 (cited only; no figure reproduced) | sec. 4.1: joints 5 mm across, rods 1 mm thick, total width 15.5 mm, instrument 5 mm tall, jaws printed open at 30 deg, flexure 5 mm long; sec. 4.2: handle joints enlarged to 7.5 mm, meandering middle rod with lattice flexures to the outer rods, L-1 lattices, about 6 h print; sec. 3.1 and Table 2: printed lattice wall 0.26 mm, struts 0.20 mm; sec. 3.2: clearance c 0.15 mm; Table 1: DMG Mori Lasertec 30 SLM, 50 um layers. Fig. 11 working principle, Fig. 12 printed prototype and adjusted design (outline scaled) |
| S2 | [Supplementary video 1 of S1 (the printed instrument working)](https://doi.org/10.4121/cd5d1e9d-7c34-45ec-b081-94db60b43477) (Lussenburg K et al., 4TU.ResearchData, 2024) | see repository record (cited only) | motion of the grasper; not used for dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 sec. 4.1-4.2 fixes the cross-section: three 1 mm rods (two outer, one meandering middle rod), 5 mm joints at
   the grasper and 7.5 mm joints at the handle, 15.5 mm total width, 5 mm height, 5 mm flexures, jaws printed 30 deg
   open. The lattice walls are 0.26 mm with 0.20 mm struts on S1's L-1 grid (1 mm cells), with a 0.15 mm clearance.
2. The plan outline comes from S1 Fig. 12b (the adjusted design), rendered from the open-access PDF at 200 dpi and
   measured row by row: the 63.5 px shaft is the stated 15.5 mm (0.244 mm/px). Jaw reach and width, handle-joint
   position (88.6 mm), the four lattice strips (17.8, 34.9, 50.8 and 69.5 mm below the grasper joints), the 5 mm
   meander and the finger rings (72 x 29 mm) are scaled from it.
3. The rigid bodies are one shapely plan (disks, jaws with notched serrations, rods as buffered polylines, rings),
   with every flexure as a 0.26 mm wall touching its disk at the tangent (0.05 mm overlap) and kept 0.15 mm clear of
   the middle rod. The plan is extruded 5 mm, then each flexure wall is pierced by diamond openings of the L-1 grid.
4. The half section is cut on the mid-plane of the first lattice strip, so its diamond grid shows in orange.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 15.5 mm | S1 sec. 4.1 (stated): 'total width of 15.5 mm' (outer faces of the outer rods) | +-0.1 mm |
| `height` | 5 mm | S1 sec. 4.1 (stated): 'The height of the entire instrument is 5 mm' | +-0.1 mm |
| `joint_d` | 5 mm | S1 sec. 4.1 (stated): grasper-side rolling joints 5 mm across | +-0.1 mm |
| `handle_joint_d` | 7.5 mm | S1 sec. 4.2 (stated): handle-side joints enlarged from 5 to 7.5 mm | +-0.1 mm |
| `rod_t` | 1 mm | S1 sec. 4.1 (stated): rods of 1 mm thickness | +-0.05 mm |
| `flex_len` | 5 mm | S1 sec. 4.1 (stated): flexure length 3.4 mm computed, increased to 5 mm | +-0.1 mm |
| `lattice_t` | 0.26 mm | S1 sec. 3.1, Table 2 (measured): printed lattice wall 0.26 mm for L-1 to L-0.25 | +-0.03 mm |
| `strut` | 0.2 mm | S1 Table 2 (measured): L-1 strut size 0.20 mm | +-0.03 mm |
| `cell` | 1 mm | S1 sec. 4.2 (stated): the adjusted design was printed 'again with lattices of L-1' (1 x 1 mm cells of crossed 45 deg struts, sec. 2.5.1) | exact (design) |
| `clearance` | 0.15 mm | S1 sec. 3.2 (stated): clearance c 0.15 mm between lattice and joint body | +-0.02 mm |
| `jaw_open_deg` | 30 deg | S1 sec. 4.1 (stated): 'printed in its open position with jaws in a 30 deg angle', taken as each jaw 30 deg off the axis (30 deg to close plus 45 deg steering gives the stated 75 deg largest jaw rotation; Fig. 12b reads 29-33 deg) | +-3 deg |
| `jaw_reach` | 17.6 mm | S1 Fig. 12b, scaled: jaw tips 72 px beyond the grasper joint centers | +-1 mm |
| `jaw_w_base` | 3.8 mm | S1 Fig. 12b, scaled: jaw 4.4 mm across horizontally 7 mm above the joints (x cos 30) | +-0.5 mm |
| `jaw_w_tip` | 2.6 mm | S1 Fig. 12b, scaled: jaw 3.0-3.6 mm across horizontally near the tip | +-0.5 mm |
| `jaw_axis_x0` | 1.95 mm | S1 Fig. 12b, scaled: the jaw centerline meets the joint line 1.95 mm off the axis (inside the disk, so the closed jaws meet on the axis) | +-0.4 mm |
| `serration_pitch` | 1.2 mm | est.: Fig. 12b shows a toothed inner jaw face; pitch not legible at the figure's resolution | +-0.4 mm |
| `serration_depth` | 0.45 mm | est.: shallow teeth, about a third of the pitch | +-0.2 mm |
| `handle_joint_y` | 88.6 mm | S1 Fig. 12b, scaled: handle joint centers 363 px below the grasper joints | +-3 mm |
| `handle_w` | 20.5 mm | S1 Fig. 12b, scaled: 84 px across the outer rods at the handle joints | +-1 mm |
| `meander` | 5 mm | S1 Fig. 12b, scaled: the middle rod's straight runs sit about 5 mm off the axis, 1.2 mm from the outer rod on that side | +-1 mm |
| `strip_y1` | 17.8 mm | S1 Fig. 12b, scaled: first lattice strip of the linear compliant mechanism 73 px below the grasper joints | +-1 mm |
| `strip_y2` | 34.9 mm | S1 Fig. 12b, scaled (143 px) | +-1 mm |
| `strip_y3` | 50.8 mm | S1 Fig. 12b, scaled (208 px) | +-1 mm |
| `strip_y4` | 69.5 mm | S1 Fig. 12b, scaled (285 px) | +-1 mm |
| `ring_span` | 72 mm | S1 Fig. 12b, scaled: finger rings 297 px across overall | +-3 mm |
| `ring_w` | 31.7 mm | S1 Fig. 12b, scaled: each ring 130 px across, its inner side 4.5 mm off the axis | +-2 mm |
| `ring_h` | 29.3 mm | S1 Fig. 12b, scaled: rings 120 px tall | +-2 mm |
| `ring_top_y` | 94.7 mm | S1 Fig. 12b, scaled: ring tops 388 px below the grasper joints | +-2 mm |
| `ring_band` | 4 mm | est.: ring band width read from Fig. 12b (about 16 px); not stated | +-1 mm |

## What the evidence pins down

- a planar one-piece instrument 15.5 mm wide across the shaft and 5 mm tall, with 5 mm grasper joints, 7.5 mm handle joints, 1 mm rods and 5 mm lattice flexures (S1 sec. 4.1-4.2)
- jaws printed open, 30 deg each side (S1 sec. 4.1)
- the lattice: 0.26 mm walls with 0.20 mm struts on L-1 1 mm cells, 0.15 mm clearance (S1 sec. 3)
- the overall size, about 142 mm long and 72 mm across the rings (S1 Fig. 12b, scaled)

## Still guessed

- the exact outline of the jaws, rings and handle linkage (only a figure, no CAD or drawing)
- the true lattice voxel pattern and the attachment pads of each flexure
- the distortion after wire EDM (S1 Fig. 13b shows the grasper and handles warped) is not modeled
- **Plausible, not from evidence:** the L-1 lattice drawn as 0.26 mm walls pierced by 45 deg diamond openings (0.72 mm diagonal) inside a 0.45 mm solid border; the printed lattice is a voxel grid of 0.20 mm struts (S1 sec. 2.5.1), so the pattern is representative, not the print file
- **Plausible, not from evidence:** each joint drawn as a disk with one straight flexure to the outer rod and one to the middle rod, tangent to the disk (the working principle of S1 Fig. 11; the exact flexure attachments are not dimensioned)
- **Plausible, not from evidence:** serrations as triangular teeth on the inner face of each jaw
- **Plausible, not from evidence:** each finger ring joined to the joint on its own side by a straight neck; in Fig. 12 one ring's arm crosses over to the opposite joint

## Model and FT-1

- Bounding box 72.0 × 141.6 × 5.0 mm, volume 6.1 cm³ (26.9 g in Ti-6Al-4V by handbook density; 16.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.659x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.659 (up axis z, height 5.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.245 (up axis z, height 5.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.147 (up axis x, height 72.0 mm)
- Fine features: smallest wall 0.2 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.132 mm at 0.659 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.15 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.0989 mm at 0.659 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the grasper head at full size: both 5 mm joints with their lattice flexures, the open jaws and the first 25 mm of the three rods, about 24 x 43 x 5 mm, flat on the T3 plate

## Printing it on FT-1

The whole instrument (about 142 x 72 x 5 mm) does not fit FT-1's T3 plate (108 x 47 mm usable); at the 0.65x that
would fit, the 0.26 mm lattices and 0.15 mm clearances would vanish. Print a full-size section instead: the grasper
head (both 5 mm joints, the flexures and the open jaws, plus about 25 mm of rods, 24 x 43 x 5 mm) lying flat on the T3 plate, as S1
printed it, so the lattice walls stand perpendicular to the plate and the 45 deg struts need no supports. This is a
hard test: the 0.20 mm struts sit at FT-1's resolution limit and the 0.15 mm joint clearance is below it, so expect
the flexures to fuse to the middle rod unless the clearance is opened to about 0.3 mm. S1's printer has a 73 um spot,
close to FT-1's 76 um. Ti6Al4V is the real alloy; 316L or 17-4PH can show whether the lattice and gaps survive.
