# Sentinel-1 upper S-band antenna support bracket (RUAG Space / Altair / EOS, LPBF AlSi10Mg, 2014): reconstruction

Support structure for the upper S-band (TT&C) antenna of ESA's Sentinel-1 radar satellites, redesigned by RUAG Space Switzerland with Altair (OptiStruct topology optimization, four weeks to design freeze) and printed in AlSi10Mg on an EOS M 400 by citim GmbH. It bolts to the spacecraft structure through a box-shaped base and holds the antenna on the end of a leaning arm. The printed part replaced a 1.6 kg machined and riveted support (940 g, over 40 % lighter, stiffness requirement exceeded by over 30 %) and was certified for flight after CT, mechanical tests and overload-to-failure tests (S1).

Catalog row `ruag-sentinel-1-s-band-antenna-bracket` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M 400, 60 um layers), material AlSi10Mg. **Fidelity C**: topology (box base on a bolted frame, rails leaning out to a square antenna interface) and proportions read off the maker's photo (S1) and Altair's design figure (S4), scaled from the stated ~40 cm length (+-15 %); strut sizes are estimates set so the volume matches the stated 940 g; no drawing or CAD is public.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ruag-sentinel-1-s-band-antenna-bracket.step`](ruag-sentinel-1-s-band-antenna-bracket.step), [`ruag-sentinel-1-s-band-antenna-bracket.stl`](ruag-sentinel-1-s-band-antenna-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [RUAG 3D printed satellite parts: antenna bracket for RUAG's Sentinel satellite (success story, web page and PDF CS_M_Aerospace_RUAG_en.pdf)](https://www.eos.info/industries/customer-success-stories/space/ruag-aerospace-3d-printed-satellite-components) (EOS GmbH, 2018-04 (PDF)) | copyrighted, cited only (photo kept in the private cache) | length (approximately 40 cm), mass (940 g from 1.6 kg), EOS M 400, AlSi10Mg, 60 um layers, about 80 h for two brackets plus 30 tensile bars, CT and overload tests; page-1 photo of the bracket lying on its side (proportions of box, arm and tip) |
| S2 | [3D printed antenna support (ESA image page)](https://web.archive.org/web/20251107023321/https://www.esa.int/ESA_Multimedia/Images/2014/11/3D-printed_antenna_support) (ESA, 2014-11) | copyrighted, cited only; returns 404 (moved) on 2026-12-13 | 0.94 kg vs 1.4 kg (catalog row, earlier fetch) |
| S4 | [3D-printed aluminum antenna support may be space-bound (with the Altair design-evolution figure)](https://www.mwrf.com/technologies/components/passive-components/article/21845990/3d-printed-aluminum-antenna-support-may-be-space-bound) (Microwaves & RF, 2014-12-02) | copyrighted, cited only (figure kept in the private cache) | the figure (image courtesy of Altair): design space, topology iterations, final CAD and the printed bracket mounted on a base plate with a dummy antenna: box base on the mounting face, arm leaning about 20-30 deg off the mounting normal, antenna on the arm's tip, antenna about 0.3 x the bracket length across |
| S5 | [3D printing and optimized design are pushing space systems further (Altair announcement)](https://mobile.engineering.com/amp/8805.html) (engineering.com (Altair release), 2014-10-29) | copyrighted, cited only | OptiStruct topology optimization, solidThinking Evolve design, design freeze in four weeks, 'some 40 centimeters long', aim to fly on a future Sentinel-1 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo shows the bracket lying on its side with the mounting face (the box bottom) edge-on at the left and
   the arm running to the tip at the right; S4's figure shows it upright on a base plate with a dummy antenna, which
   fixes which face mounts and that the antenna continues the arm's axis.
2. Scale: in S1's photo the box-bottom corner to the tip spans 405 px; taking that as the stated ~400 mm gives
   0.99 mm/px (+-15 %, the photo is a mild perspective view).
3. Read off S1 at that scale: mounting face 117 px along the lean (116 mm), box 111 px tall (110 mm), tip center
   180 px out and 320 px up (178 mm, 317 mm), lower rail straight to about 150 px before it bends toward the tip.
   The width across the lean (90 mm) is an estimate from S4's final CAD (box about 0.8 as wide as long).
4. Members: four rails (two lower rails that run up the near side and sweep to the tip, two upper rails from the
   far top corners), a box-top frame, X braces on the side and far faces, zig-zag braces in the arm.
5. Member radii were set so the model's volume times 2.67 g/cm3 matches the stated 940 g (part.yaml gives the
   model mass).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `overall_length` | 400 mm | S1, S5 (stated 'approximately 40 cm long'); taken as the box-bottom to tip diagonal | +-10 % |
| `mount_x` | 115.8 mm | S1 photo, mounting face 117 px along the lean direction, scaled | +-15 % |
| `mount_y` | 90 mm | est.: S4 final CAD shows a near-square box, about 0.8 x as wide as long | +-25 % |
| `box_h` | 109.9 mm | S1 photo, box lattice face 111 px tall above the mounting frame | +-15 % |
| `tip_x` | 178.2 mm | S1 photo, tip center 180 px from the box's X=0 edge (lean direction) | +-15 % |
| `tip_z` | 316.8 mm | S1 photo, tip center 320 px above the mounting face | +-15 % |
| `tip_side` | 45 mm | S1 photo, square tip frame about 46 x 40 px; S4 antenna about 37 mm across | +-8 mm |
| `tip_len` | 22 mm | est.: S1 photo, tip frame depth | +-6 mm |
| `tip_bore` | 30 mm | est.: spigot bore for the antenna foot inside the 45 mm frame | +-8 mm |
| `lower_bend_z` | 148.5 mm | S1 photo, the lower rail runs straight up the X=0 side to about 150 px, then bends toward the tip | +-20 % |
| `frame_bar` | 14 mm | est.: mounting-frame bar width carrying the bolt pads | +-4 mm |
| `frame_t` | 8 mm | est.: mounting-frame thickness | +-3 mm |
| `rail_r0` | 7.5 mm | est.: rail radius at the box, sized with the others to the stated 940 g | +-2 mm |
| `rail_r1` | 5.3 mm | est.: rail radius at the tip | +-2 mm |
| `post_r` | 6.4 mm | est.: box corner post radius | +-2 mm |
| `brace_r` | 4.25 mm | est.: cross-strut radius (S1 photo: struts about half the rail width) | +-1.5 mm |
| `bolt_hole` | 6.6 mm | est.: M6 clearance in the mounting frame (6 holes) | +-1 mm |
| `tip_bolt` | 4.5 mm | est.: M4 clearance at the antenna interface (4 holes) | +-1 mm |
| `mass_check` | 940 g | S1 (stated 940 g; S2 gives 0.94 kg) — model volume x 2.67 g/cm3 should land near this | +-1 % |

## What the evidence pins down

- envelope: about 40 cm long (S1, S5); mass 940 g in AlSi10Mg (S1), which this model matches to within a few percent
- topology: box base on the mounting face, arm leaning about 30 deg off the mounting normal, antenna carried on the arm's end face (S1 photo, S4 figure)
- a long lower rail that runs up the box's near side and sweeps to the tip (S1 photo)

## Still guessed

- the mounting-face width across the lean (90 mm) and every member section
- bolt pattern and fastener sizes at both interfaces
- the tip's interface details
- **Plausible, not from evidence:** the exact strut pattern: the real part is a freeform topology-optimized lattice with a few dozen members of varying section; this model keeps the load paths (4 rails, box frame, side braces)
- **Plausible, not from evidence:** six M6 holes in the mounting frame and four M4 holes in the tip (counts and sizes are not public)
- **Plausible, not from evidence:** the 30 mm antenna bore in the tip block
- **Plausible, not from evidence:** round struts of constant or linearly tapering radius (real members are blended, oval and variable)

## Model and FT-1

- Bounding box 214.7 × 91.0 × 337.6 mm, volume 353.3 cm³ (943.4 g in AlSi10Mg by handbook density; 943.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.121x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.121 (up axis y, height 90.97 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0952 (up axis y, height 90.97 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0603 (up axis x, height 214.65 mm)
- Fine features: smallest channel/hole 0.544 mm at 0.121 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the tip block with 25 mm rail stubs (about 50 x 45 x 11 mm slice) on the T3 plate, or one mounting-frame corner with its bolt pad and strut roots (40 x 40 x 11 mm)

## Printing it on FT-1

At about 0.2 x 0.1 x 0.35 m the bracket is far larger than FT-1's beds; the whole part fits only at about 0.03x, which
turns 8 mm struts into 0.25 mm wires. Print a full-size slice instead: an 11 mm slab through the tip block (square
frame, bore and rail roots) or a mounting-frame corner with its bolt pad and two strut roots on the T3 plate. Both
are AlSi10Mg in the real part, so FT-1's alloy matches; the struts' 45-60 deg overhangs build without supports.
