# Laser-melted Remanium Star CoCr hyrax rapid palatal expander (Graf et al. 2017): reconstruction

A tooth-borne rapid palatal expander (hyrax type): the screw is turned (0.9 mm per full turn) to push the two halves apart and widen the palate. The frame, rings and clasps are printed in one laser-melting job from an intraoral scan, replacing soldered wire and fitted bands, and the screw is laser-welded in.

Catalog row `smile-graf-remanium-star-cocr-hyrax-rpe` in [`../catalog.md`](../catalog.md). Process LPBF (laser melting), material CoCr. **Fidelity D**: S1 and S2 state the screw (12 mm, 0.9 mm per turn), the 0.05 mm bonding gap, the alloy and that the clasps run palatally from the molars to the deciduous canines, and show the design (S1 fig. 1, S2 fig. 6) without a scale or a size table. The wire diameter and ring thickness are taken from the same group's 2018 printed appliance (S5); the arch, the ring height, the screw body size and height and the arm paths are estimated. Most numbers are estimates, so D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`smile-graf-remanium-star-cocr-hyrax-rpe.step`](smile-graf-remanium-star-cocr-hyrax-rpe.step), [`smile-graf-remanium-star-cocr-hyrax-rpe.stl`](smile-graf-remanium-star-cocr-hyrax-rpe.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Computer-aided design and manufacture of hyrax devices: Can we really go digital? (Am J Orthod Dentofacial Orthop 152(6):870-874)](https://doi.org/10.1016/j.ajodo.2017.06.016) (Graf S, Cornelis MA, Hauber Gameiro G, Cattaneo PM, 2017) | copyrighted, cited only | Methods read through the pocketdentistry.com mirror: Remanium Star powder, direct laser melting, a 12 mm self-locking Forestadent screw (0.9 mm per turn) placed digitally, bonding gap 0.05 mm, electro polished; clasps run palatally from the molars to the deciduous canines; 9 mm expansion in three patients |
| S2 | [Direct printed metal devices - the next level of computer-aided design and computer-aided manufacturing applications in the orthodontic care (APOS Trends Orthod 7(6):253-259)](https://doi.org/10.4103/apos.apos_115_17) (Graf S, 2017) | CC BY-NC-SA 3.0 (cited only; no figure reproduced) | Fig. 4 hyrax on the build plate, fig. 5 polished, fig. 6 design, fig. 7 laser-welding sites for the screw; Remanium Star CL (Co 60.5, Cr 28, W 9, Si 1.5 wt%); Forestadent Snaplock Expander, 12 mm |
| S3 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean crown sizes (MAX_TEETH, MAND_TEETH in _lib/dental.py) used to place and size the rings |
| S5 | [CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J Orthod Dentofacial Orthop 154(6):877-882)](https://doi.org/10.1016/j.ajodo.2018.07.013) (Graf S, Vasudavan S, Wilmes B, 2018) | copyrighted, cited only | same group and process: 1.2 mm connecting wires, 0.7 mm molar ring, 0.05 mm bonding space, 2 x 9 mm mini-implants, flat rings on the implant necks; used as the analog for sizes this paper does not state |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S2 give the alloy, the 12 mm screw, the 0.05 mm bonding gap and the layout: molar rings, palatal clasps to
   the canines, screw in the mid palate, four arms.
2. Teeth are mean maxillary crowns (S3) on a p = 2.6 arch scaled by 0.87 (52 x 36.5 mm) for the young patients.
3. Wire (1.2 mm) and ring (0.7 mm) sizes are taken from the same group's 2018 appliance (S5).
4. The screw body is a plain block in the mid palate; its arms run down the palatal slope to the molar rings and to
   the clasps at the first premolars.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wire_dia` | 1.2 mm | S5 Methods (stated for the same group's printed appliance): connecting wires 1.2 mm; S1/S2 give no wire size | +-0.3 mm |
| `ring_t` | 0.7 mm | S5 Methods (stated for the same group's printed appliance): circumferential ring 0.7 mm thick | +-0.2 mm |
| `bond_gap` | 0.05 mm | S1 Methods (stated): bonding gap designed to be 0.05 mm | exact |
| `ring_h` | 3.5 mm | est.: occluso-gingival height of a molar ring, like a narrow band (not stated) | +-1.0 mm |
| `ring_z0` | 2 mm | est.: ring's occlusal edge 2 mm below the crown tip, in the middle third of the crown | +-1.0 mm |
| `arch_w` | 52 mm | est.: mean maxillary arch (60 mm across the tooth centers, S3 sizes) scaled by 0.87 for the young patients (mixed dentition) of S1; sets the molar-to-molar span | +-4 mm |
| `arch_d` | 36.5 mm | est.: mean arch depth (42 mm) scaled by 0.87 with the width | +-3 mm |
| `arch_p` | 2.6 - | est.: arch-form exponent (rounder front than a parabola) | +-0.3 |
| `screw_stroke` | 12 mm | S1 Methods (stated): 12 mm self-locking screw, 0.9 mm per full turn | exact |
| `screw_w` | 11 mm | est.: closed body of a 12 mm hyrax-type screw, transverse (bought part, drawn as a block) | +-25 % |
| `screw_l` | 8 mm | est.: screw body front to back | +-25 % |
| `screw_t` | 3.6 mm | est.: screw body thickness | +-25 % |
| `screw_y` | 17 mm | est.: screw centered in the mid palate between canines and first molars | +-3 mm |
| `screw_zc` | 13 mm | est.: screw center about 2 mm below a palatal vault about 15 mm above the occlusal plane at the first molars | +-2 mm |

## What the evidence pins down

- a 12 mm screw welded between two halves, each half a molar ring plus a palatal clasp to the canine region, 0.05 mm bonding gap (S1)
- round or near-round wire arms in laser-melted CoCr; the size class is a standard hyrax (about 60 mm wide and 24 mm long in plan)

## Still guessed

- the child's arch and palatal vault height
- the wire and ring cross-sections (taken from S5)
- the screw body's size and position
- the real clasp outlines, which follow the tooth contours
- **Plausible, not from evidence:** the screw body as a plain 11 x 8 x 3.6 mm block (a bought Forestadent part, laser-welded in)
- **Plausible, not from evidence:** the paths of the four screw arms (down the palatal slope to the molar ring and the clasp)
- **Plausible, not from evidence:** the molar ring as an elliptical band of mean molar size, 3.5 mm tall, 0.7 mm thick
- **Plausible, not from evidence:** the clasps run to the permanent canine position of a mean arch; the real patients had deciduous canines

## Model and FT-1

- Bounding box 60.3 × 24.3 × 12.8 mm, volume 0.6 cm³ (5.0 g in CoCr by handbook density; 1.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.859x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.859 (up axis z, height 12.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.593 (up axis z, height 12.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.345 (up axis z, height 12.8 mm)
- Fine features: none flagged
- Full-size section that fits: one molar ring with its clasp wire and the back arm (about 14 x 20 x 5 mm), at full size

## Printing it on FT-1

The frame is about 60 x 24 mm in plan and 13 mm tall, so it does not fit FT-1's D40 plate at full size (36 mm across)
and is taller than T3's 11 mm. Print one half (a molar ring, its clasp and back arm) at full size on the D40 plate, or
the frame at about 0.7 scale lying flat on T3. The 0.7 mm ring wall and 1.2 mm wires are above FT-1's limits; wires
are long overhangs and need supports (S2 fig. 4 shows the appliance on its build plate). CoCr is the real alloy;
316L or 17-4PH are FT-1's stand-ins.
