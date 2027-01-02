# TTA RAPID cage, size 9/16 (Rita Leibinger Medical; laser-melted porous CP titanium tibial tuberosity advancement cage): reconstruction

Holds the tibial tuberosity forward after a tibial tuberosity advancement (TTA) in a dog with a ruptured cranial cruciate ligament: the porous titanium cage wedges the osteotomy open by its width and lets bone grow through it, and its ears are screwed to the tuberosity and the tibia. Rita Leibinger's TTA RAPID cages had been used in over 10,000 dogs by 2015 (S4), the highest-volume printed veterinary implant found.

Catalog row `rita-leibinger-tta-rapid-cpti-porous-cage` in [`../catalog.md`](../catalog.md). Process LPBF (retailer: 'SLS'), material CP-Ti. **Fidelity C**: stated (S1): the 9 mm width and 16 mm depth of size 9/16, the 2.4 mm screws, and a lattice bound on four sides by a rigid, anatomically shaped shell with screw ears on one side. Scaled from S1's width-and-depth diagram (a CAD drawing whose width and depth arrows are in the 9/16's ratio within 1 %, so it is scaled by the stated depth): the 23.8 mm height, the proximal cap, the distal taper, the lateral face's curve, the three pairs of slotted ears, the two medial windows and the shell thickness. The diagram's size is not labeled, and the lattice is representative (the cell size is not published), so grade C.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rita-leibinger-tta-rapid-cpti-porous-cage.step`](rita-leibinger-tta-rapid-cpti-porous-cage.step), [`rita-leibinger-tta-rapid-cpti-porous-cage.stl`](rita-leibinger-tta-rapid-cpti-porous-cage.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [TTA RAPID implants (size tables, cage description and the 'Cage width and depth (Standard)' diagram)](https://leibinger.vet/tta-rapid/tta-rapid-implants) (Rita Leibinger Medical, read 2026-12-18) | copyrighted, cited only (diagram measured, not reproduced: https://leibinger.b-cdn.net/wp-content/uploads/Cage-width-and-depth-Standard.jpg) | size table 'width/depth in mm' (standard cage 132-0009-16: 9/16, for 2.4 mm screws); 'a very porous honeycomb titanium lattice' 'bound on 4 sides by an anatomically shaped, rigid shell of the same material with one side carrying lugs with screw holes in them'; dodecahedron cage structure; the width-and-depth diagram: front view (width arrow over the proximal cap; three pairs of ears with slotted holes; two windows in the medial plate; the body narrowing distally) and side view (depth arrow over the proximal face; the medial face straight, the lateral face curving in to a narrower distal part) |
| S2 | [TTA RAPID surgery instructions](https://leibinger.vet/tta-rapid/surgery-instructions/) (Rita Leibinger Medical, read 2026-12-17) | copyrighted, cited only | ears on the caudal (tibia) and cranial (crista tibiae) sides, bent to the bone with a bending iron; 2.4 mm screws, inserted from the most cranial, most proximal one, then the caudo-proximal one; cage top about 3 mm below the proximal tibia |
| S3 | [TTA Rapid Cage 4.5/9, Titanium (Covetrus listing, print view)](https://northamerica.covetrus.com/Product/printdetails?sku=078859) (Covetrus North America (supplied by Veterinary Instrumentation), ) | copyrighted, cited only | read on 2026-12-18: made by selective laser sintering (retailer wording for the laser powder-bed process), lattice, cage and screw lugs in one piece, all components titanium. The 9/16 listing (SKU 078863) returned 'Product Not Found'; 'commercially pure titanium powder' comes only from search snippets of the listings |
| S4 | [3D printed titanium implants for man's best friend (reprint of a 3D Systems release)](https://www.digitalengineering247.com/article/3d-printed-titanium-implants-for-mans-best-friend/engineering-resources) (Digital Engineering 24/7, 2015-03-11) | copyrighted, cited only | volume: 'improved mobility to over 10,000 dogs' |
| S5 | [TTA Rapid Cage 9/19 Titanium [TTAR919] (distributor listing)](https://kruuse.com/sv-se/products/tta-rapid-cage-9-19-titanium-ttar919) (KRUUSE (Sweden), read 2026-12-18) | copyrighted, cited only | the maker's product description, read in full: 'selective laser sintering (SLS)' wording, 'the purest medical grade titanium', a macro-porous anatomically shaped matrix inside a structural outer casing with integrated screw holes |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's size table gives each cage as width/depth in mm; size 9/16 is 9 mm wide (cranio-caudal, the advancement) and
   16 mm deep (medio-lateral).
2. S1's width-and-depth diagram is a CAD drawing of a standard cage in front and side views. Its width arrow is
   48.5 px and its depth arrow 85.5 px, a ratio of 1.76 against the 9/16's 1.78, so the drawing is scaled by the
   stated depth at 0.187 mm/px; the width arrow then reads 9.1 mm against the stated 9.0.
3. Read off the drawing at that scale: height 23.9 mm; a full-width proximal cap 2.8 mm tall; the body
   below it narrowing from 6.9 to 3.7 mm, with a rounded distal end; in the side view the medial face is
   straight and the lateral face leaves the full 16 mm depth 3.4 mm below the top and curves in to
   11.0 mm at 15.7 mm below it; ears in three rows 3.0, 11.2 and 19.6 mm below the top, spanning 20.0, 18.7
   and 17.2 mm, each 4.3 mm tall and 1.1 mm thick with a 3.3 x 2.5 mm slot; a
   hexagonal window 5.2 x 6.0 mm and a narrower one 3.7 x 5.6 mm in the medial plate.
4. The shell is 1.2 mm on the proximal, distal, medial and lateral faces (the side view's frame), leaving the
   cranial and caudal faces open to the bone. The lattice inside is a representative simple-cubic strut lattice
   (1.5 mm pitch, 0.5 mm struts).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 9 mm | S1 size table (stated): width 9 mm (the advancement, cranio-caudal) for size 9/16; the diagram's width arrow (48.5 px = 9.1 mm at the depth's scale) spans the proximal cap — size 9/16, product 132-0009-16, a mid-range size; Covetrus sells it among others | exact |
| `depth` | 16 mm | S1 size table (stated): depth 16 mm (medio-lateral) across the proximal face | exact |
| `height` | 23.9 mm | S1 diagram, scaled from the stated 16 mm depth (128 px x 0.187 mm/px): proximal to distal | +-1.5 mm |
| `cap_h` | 2.8 mm | S1 diagram, scaled from the stated 16 mm depth (15 px x 0.187 mm/px): the full-width proximal cap | +-0.5 mm |
| `body_w_top` | 6.9 mm | S1 diagram, scaled from the stated 16 mm depth (37 px x 0.187 mm/px): body width just below the cap | +-0.5 mm |
| `body_w_bottom` | 3.7 mm | S1 diagram, scaled from the stated 16 mm depth (20 px x 0.187 mm/px): body width at the rounded distal end | +-0.5 mm |
| `depth_bottom` | 11 mm | S1 diagram, scaled from the stated 16 mm depth (59 px x 0.187 mm/px): distal part of the side profile | +-0.5 mm |
| `curve_start` | 3.4 mm | S1 diagram, scaled from the stated 16 mm depth (18 px x 0.187 mm/px): lateral face leaves the full depth this far below the top | +-0.5 mm |
| `curve_end` | 15.7 mm | S1 diagram, scaled from the stated 16 mm depth (84 px x 0.187 mm/px): and reaches the distal depth this far below the top | +-0.7 mm |
| `shell_t` | 1.2 mm | S1 diagram: the side view's frame bars are 6-8 px (1.1-1.5 mm); 1.2 mm used | +-0.3 mm |
| `ear_t` | 1.1 mm | S1 diagram: the medial plate and ears seen edge-on are about 6 px (1.1 mm); thin enough to bend with a bending iron (S2) | +-0.3 mm |
| `ear_h` | 4.3 mm | S1 diagram, scaled from the stated 16 mm depth (23 px x 0.187 mm/px): height of each ear | +-0.4 mm |
| `ear_z` | 0 - | S1 diagram: ear rows centered 16, 60 and 105 px below the top (3.0, 11.2 and 19.6 mm) | +-0.5 mm |
| `ear_span` | 0 - | S1 diagram: overall span across each ear pair 107, 100 and 92 px (20.0, 18.7 and 17.2 mm), following the body's taper | +-0.5 mm |
| `slot_l` | 3.3 mm | S1 diagram, scaled from the stated 16 mm depth (18 px x 0.187 mm/px): slotted screw hole, long axis (cranio-caudal) | +-0.4 mm |
| `slot_w` | 2.5 mm | S1 diagram (about 13 px, 2.4 mm) and the stated 2.4 mm screws (S1, S2): 2.5 mm | +-0.2 mm |
| `slot_in` | 2.5 mm | S1 diagram, scaled from the stated 16 mm depth (14 px x 0.187 mm/px): slot center in from the ear's tip | +-0.4 mm |
| `win1` | 0 - | S1 diagram: upper window in the medial plate, a hexagon 28 x 32 px (5.2 x 6.0 mm) centered 38 px (7.1 mm) below the top | +-0.5 mm |
| `win2` | 0 - | S1 diagram: lower window, an elongated hexagon 20 x 30 px (3.7 x 5.6 mm) centered 84 px (15.7 mm) below the top | +-0.5 mm |
| `cell` | 1.5 mm | est.: lattice pitch; representative cubic strut cells stand in for S1's dodecahedron cells | +-0.5 mm |
| `strut` | 0.5 mm | est.: strut width, leaving 1.0 mm pores, typical of laser-melted ingrowth lattices | +-0.2 mm |

## What the evidence pins down

- size 9/16: 9 mm wide (the advancement) and 16 mm deep, for 2.4 mm screws (S1)
- the shape, scaled from S1's diagram: 23.8 mm tall; a 2.8 mm full-width proximal cap; the body narrowing from 6.9 to 3.7 mm distally (a wedge); the lateral face curving in from 16 to 11 mm deep; three pairs of ears spanning 20.0, 18.7 and 17.2 mm with slotted screw holes; two windows in the medial plate
- a porous lattice open on the two bone-contact faces and framed by a solid shell on the other four, with bendable screw ears on the cranial and caudal sides of the medial face (S1, S2)

## Still guessed

- that the unlabeled diagram is drawn at the 9/16's proportions (its width-to-depth ratio is)
- the dodecahedron cell size and strut diameter
- the shell thickness to +-0.3 mm
- **Plausible, not from evidence:** the lattice: a representative simple-cubic strut lattice (1.5 mm cells, 0.5 mm struts, 1.0 mm pores) standing in for the maker's dodecahedron cells, whose size is not published
- **Plausible, not from evidence:** the distal end rounded to a half circle in the front view

## Model and FT-1

- Bounding box 20.0 × 16.0 × 23.9 mm, volume 0.9 cm³ (4.2 g in CP-Ti by handbook density; 2.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.938x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.688 (up axis y, height 16.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.938 (up axis y, height 16.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.789 (up axis y, height 16.0 mm)
- Fine features: none flagged
- Full-size section that fits: the proximal 14 mm (cap, two rows of ears, the upper window and the lattice), 20 x 16 x 14 mm, standing on the D40 plate at full size; or the whole cage at 0.9 scale

## Printing it on FT-1

The 9/16 cage is about 20 mm across its ears, 16 mm deep and 24 mm tall, too tall for FT-1's 15 mm builds in any
orientation at full size (lying on its medial face it is 16 mm tall). The proximal 14 mm stands on the D40 plate at
full size with the cap, the first two rows of ears, the upper window and the lattice; the whole cage prints at 0.9
scale. The 0.5 mm struts and 1.0 mm pores are a direct test of FT-1's lattice resolution (struts above the 0.40 mm
'near' line; pores just above the 0.8 mm line, so depowdering matters). CP titanium is the real material; 316L
stands in.
