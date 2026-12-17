# TTA RAPID cage, size 9/16 (Rita Leibinger Medical; laser-melted porous CP titanium tibial tuberosity advancement cage): reconstruction

Holds the tibial tuberosity forward after a tibial tuberosity advancement (TTA) in a dog with a ruptured cranial cruciate ligament: the porous titanium cage wedges the osteotomy open by its width and lets bone grow through it, and its ears are screwed to the tuberosity and the tibia. Rita Leibinger's TTA RAPID cages had been used in over 10,000 dogs by 2015 (S4), the highest-volume printed veterinary implant found.

Catalog row `rita-leibinger-tta-rapid-cpti-porous-cage` in [`../catalog.md`](../catalog.md). Process LPBF (retailer: 'SLS'), material CP-Ti. **Fidelity D**: stated (S1): the 9 mm width and 16 mm depth of size 9/16, the 2.4 mm screws, a lattice bound on four sides by a rigid shell with screw ears on one side; S2 places the ears on the cranial and caudal sides. Estimated: the 10 mm height, shell and ear thickness, ear count (four) and size, and the lattice cell and strut size. Two of the three envelope dimensions are stated but most of the shape is not, so grade D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rita-leibinger-tta-rapid-cpti-porous-cage.step`](rita-leibinger-tta-rapid-cpti-porous-cage.step), [`rita-leibinger-tta-rapid-cpti-porous-cage.stl`](rita-leibinger-tta-rapid-cpti-porous-cage.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [TTA RAPID implants (size tables and cage description)](https://leibinger.vet/tta-rapid/tta-rapid-implants) (Rita Leibinger Medical, read 2026-12-17) | copyrighted, cited only | size table 'width/depth in mm' (standard cage 132-0009-16: 9/16, for 2.4 mm screws); 'a very porous honeycomb titanium lattice' 'bound on 4 sides by an anatomically shaped, rigid shell of the same material with one side carrying lugs with screw holes in them'; dodecahedron cage structure |
| S2 | [TTA RAPID surgery instructions](https://leibinger.vet/tta-rapid/surgery-instructions/) (Rita Leibinger Medical, read 2026-12-17) | copyrighted, cited only | ears on the caudal (tibia) and cranial (crista tibiae) sides, bent to the bone with a bending iron; 2.4 mm screws, inserted from the most cranial, most proximal one, then the caudo-proximal one; cage top about 3 mm below the proximal tibia |
| S3 | [TTA Rapid Cage listings (9/16 and 12/19, Titanium)](https://northamerica.covetrus.com/Product?sku=078863) (Covetrus North America (supplied by Veterinary Instrumentation), 2025) | copyrighted, cited only | commercially pure titanium powder, 'selective laser sintering' (retailer wording for the laser powder-bed process); sizes 6/13, 7.5/13, 9/16, 12/19 sold |
| S4 | [3D printed titanium implants for man's best friend (reprint of a 3D Systems release)](https://www.digitalengineering247.com/article/3d-printed-titanium-implants-for-mans-best-friend/engineering-resources) (Digital Engineering 24/7, 2015-03-11) | copyrighted, cited only | volume: 'improved mobility to over 10,000 dogs' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's size table gives each cage as width/depth in mm; size 9/16 (one of the four sizes Covetrus lists) is 9 mm
   wide (cranio-caudal, the advancement) and 16 mm deep (medio-lateral). The 10 mm height is estimated.
2. S1 describes a porous lattice 'bound on 4 sides by an anatomically shaped, rigid shell' with lugs on one side;
   the shell is drawn 0.8 mm thick around the proximal, distal, medial and lateral faces, leaving the cranial and
   caudal faces (against the tuberosity and the tibia) open.
3. The lattice is a representative simple-cubic strut lattice cut from the core by three orthogonal channel arrays
   (1.5 mm pitch, 0.5 mm struts).
4. S2 puts ears on the cranial and caudal sides, screwed with 2.4 mm screws: four 1 mm tabs with 2.5 mm holes are
   drawn on the medial face, two reaching cranially and two caudally.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 9 mm | S1 size table (stated): width 9 mm (the advancement, cranio-caudal) for size 9/16 — size 9/16, product 132-0009-16, chosen as the middle of the four sizes Covetrus sells | exact |
| `depth` | 16 mm | S1 size table (stated): depth 16 mm (medio-lateral, across the osteotomy) | exact |
| `height` | 10 mm | est.: proximo-distal height, not stated; about the cage's width, as in product photos | +-40 % |
| `shell_t` | 0.8 mm | est.: the rigid shell around 4 sides (S1 states the shell, not its thickness) | +-0.3 mm |
| `cell` | 1.5 mm | est.: lattice pitch; representative cubic strut cells stand in for S1's dodecahedron cells | +-0.5 mm |
| `strut` | 0.5 mm | est.: strut width, leaving 1.0 mm pores, typical of laser-melted ingrowth lattices | +-0.2 mm |
| `ear_t` | 1 mm | est.: ear plate thin enough to be bent with a bending iron (S2) | +-0.3 mm |
| `ear_reach` | 5 mm | est.: ear projects past the cage face far enough for a 2.4 mm screw hole with a 1.2 mm rim | +-1.5 mm |
| `ear_w` | 4.5 mm | est.: ear width around a 2.4 mm screw | +-1 mm |
| `screw_hole` | 2.5 mm | S1/S2 (stated) 2.4 mm screws; hole 2.5 mm est. | +-0.1 mm |

## What the evidence pins down

- size 9/16: 9 mm wide (the advancement) and 16 mm deep, for 2.4 mm screws (S1)
- a porous lattice open on the two bone-contact faces and framed by a solid shell on the other four, with bendable screw ears on the cranial and caudal sides of one face (S1, S2)

## Still guessed

- the height and the anatomic taper of the shell
- the dodecahedron cell size and strut diameter
- the number and exact position of the ears
- **Plausible, not from evidence:** the lattice: a representative simple-cubic strut lattice (1.5 mm cells, 0.5 mm struts, 1.0 mm pores) standing in for the maker's dodecahedron cells, whose size is not published
- **Plausible, not from evidence:** four ears (cranio- and caudo-proximal, cranio- and caudo-distal), 1 mm thick, on the medial face
- **Plausible, not from evidence:** a rectangular cage; the real shell is 'anatomically shaped' (its taper is not published)

## Model and FT-1

- Bounding box 19.0 × 17.0 × 10.0 mm, volume 0.8 cm³ (3.5 g in CP-Ti by handbook density; 2.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.5 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.906 (up axis z, height 10.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole cage at full size: about 19 x 16 x 10 mm with its ears, on the D25 sleeve or D40 plate (or a 6/13 cage for a smaller test)

## Printing it on FT-1

The 9/16 cage is about 19 mm across its ears, 16 mm deep and 10 mm tall, so it fits FT-1 whole at full size on any
bed. Print it standing on its distal shell face (lattice channels vertical and horizontal, ears vertical): the
0.5 mm struts and 1.0 mm pores are a direct test of FT-1's lattice resolution (struts above the 0.40 mm 'near'
line; pores just above the 0.8 mm line, so depowdering matters). CP titanium is the real material; 316L stands in.
