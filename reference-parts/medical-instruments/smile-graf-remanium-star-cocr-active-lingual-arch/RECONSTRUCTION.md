# Laser-melted Remanium Star CoCr active lingual arch with two 8 mm distalization screws (Graf 2017): reconstruction

A lower lingual arch holds the arch perimeter; this active version adds a screw on each side, turned every two weeks (0.2 mm per turn) to move the first molars back and regain space while the permanent teeth erupt (S1 figs. 22-25). Printing the frame in one piece replaces bent and soldered wire and fitted bands.

Catalog row `smile-graf-remanium-star-cocr-active-lingual-arch` in [`../catalog.md`](../catalog.md). Process LPBF (laser melting), material CoCr. **Fidelity D**: S1 states the layout (bands on teeth 36 and 46, a lingual connector, two laser-welded Slim-Line 8 mm screws at 0.2 mm per turn) and the alloy and process, and shows the design in fig. 20, but gives no sizes and no scale. Wire and band sizes are the same group's 2018 values (S2); the arch, band height, connector height and the screw body are estimated: D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`smile-graf-remanium-star-cocr-active-lingual-arch.step`](smile-graf-remanium-star-cocr-active-lingual-arch.step), [`smile-graf-remanium-star-cocr-active-lingual-arch.stl`](smile-graf-remanium-star-cocr-active-lingual-arch.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Direct printed metal devices - the next level of computer-aided design and computer-aided manufacturing applications in the orthodontic care (APOS Trends Orthod 7(6):253-259)](https://doi.org/10.4103/apos.apos_115_17) (Graf S, 2017) | CC BY-NC-SA 3.0 (cited only; no figure reproduced) | Clinical application, lingual arch, figs. 17-25: bands designed (fully or partially) around the molars and a connector along the lingual surfaces joining teeth 36 and 46, its height up to the orthodontist; for the active arch, expansion screws added and activated once every two weeks (Forestadent, Slim-Line 8 mm, 0.2 mm/turn), fig. 20 'design of the active lingual arch with distalisation screws'; active elements added by laser welding; Remanium Star CL CoCr on a Concept Laser machine, polished |
| S2 | [CAD-CAM design and 3-dimensional printing of mini-implant retained orthodontic appliances (Am J Orthod Dentofacial Orthop 154(6):877-882)](https://doi.org/10.1016/j.ajodo.2018.07.013) (Graf S, Vasudavan S, Wilmes B, 2018) | copyrighted, cited only | same group and process: 1.2 mm connecting wires, 0.7 mm molar ring, 0.05 mm bonding space; used as the analog for the sizes S1 does not state |
| S3 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean mandibular crown sizes (MAND_TEETH in _lib/dental.py): first molar 11.0 x 10.5 mm, 7.5 mm tall |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the layout and the screw (Forestadent Slim-Line, 8 mm, 0.2 mm per turn) but no sizes. Teeth are mean
   mandibular crowns (S3) on a 56 x 38 mm arch with exponent 2.6.
2. Bands are 0.7 mm rings (S2) with S2's 0.05 mm bonding space, 4 mm tall, 1.5 mm from the occlusal plane.
3. Each screw is a 9 x 3.4 x 3 mm block lying along the arch, lingual to the second premolar, 5.5 mm from the
   occlusal plane; a 1.2 mm arm joins its distal end to the band's mesiolingual face.
4. The 1.2 mm connector (S2's wire) runs from one screw's mesial end along the lingual surfaces of the first
   premolar, canine and incisors, 0.4 mm off them, to the other screw (a smooth spline).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wire_dia` | 1.2 mm | S2 Methods (stated for the same group's printed appliance): connecting wires 1.2 mm | +-0.3 mm |
| `band_t` | 0.7 mm | S2 Methods (stated for the same group's printed appliance): ring 0.7 mm thick | +-0.2 mm |
| `bond_gap` | 0.05 mm | S2 (stated for the same group's appliance): 0.05 mm bonding space | +-0.02 mm |
| `band_h` | 4 mm | est.: band height, occlusal to gingival | +-1.0 mm |
| `band_z0` | 1.5 mm | est.: band's occlusal edge 1.5 mm from the occlusal plane | +-0.7 mm |
| `screw_range` | 8 mm | S1 (stated): Forestadent Slim-Line screw, 8 mm | exact |
| `screw_pitch` | 0.2 mm | S1 (stated): 0.2 mm per turn, activated every two weeks | exact |
| `screw_l` | 9 mm | est.: closed screw body length along the arch (a bought part, drawn as a block) | +-25 % |
| `screw_w` | 3.4 mm | est.: screw body width (lingual-labial) | +-25 % |
| `screw_h` | 3 mm | est.: screw body height | +-25 % |
| `wire_z` | 5.5 mm | est.: connector height about 5.5 mm from the occlusal plane, in the cervical third and resting on the incisors' cingula (S1: height up to the orthodontist) | +-1.5 mm |
| `wire_off` | 0.4 mm | est.: connector stands 0.4 mm off the lingual surfaces | +-0.3 mm |
| `arch_w` | 56 mm | est.: mean mandibular arch (S3 sizes), as in the lingual-bar RPD reconstruction | +-4 mm |
| `arch_d` | 38 mm | est.: mean mandibular arch depth | +-4 mm |
| `arch_p` | 2.6 - | est.: arch-form exponent | +-0.3 |

## What the evidence pins down

- a printed lower lingual arch: bands on both first molars, a connector along the lingual surfaces and an 8 mm, 0.2 mm-per-turn screw on each side to push the molars back (S1)
- Remanium Star CL CoCr, laser melted, screws laser-welded in (S1)

## Still guessed

- the patient's arch (a child in the mixed dentition in S1's figs. 22-25) and crown sizes
- the wire and band sections
- where along the arch the screws sit
- **Plausible, not from evidence:** the screw bodies as plain 9 x 3.4 x 3 mm blocks lingual to the second premolars (bought parts, laser-welded in)
- **Plausible, not from evidence:** the short arm from each screw to its molar band
- **Plausible, not from evidence:** the connector's course along the lingual surfaces at 5.5 mm
- **Plausible, not from evidence:** the mean mandibular arch
- **Plausible, not from evidence:** full bands (S1 allows full or partial)

## Model and FT-1

- Bounding box 59.6 × 27.7 × 5.5 mm, volume 0.4 cm³ (3.6 g in CoCr by handbook density; 1.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.7 (up axis z, height 5.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.601 (up axis z, height 5.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.349 (up axis z, height 5.5 mm)
- Fine features: none flagged
- Full-size section that fits: one side (band, screw and arm, and the connector to the canine) at full size, about 25 x 20 x 8 mm, on T3

## Printing it on FT-1

The arch is about 50 x 35 mm in plan and 8 mm tall. It fits FT-1's T3 plate lying flat (108 x 47 mm, 11 mm tall) at full
size, with the connector and arms as long overhangs that need supports. The 0.7 mm bands and 1.2 mm wires are above
FT-1's thresholds. In the real appliance the screws are bought parts laser-welded in; a print would carry the
blocks as stand-ins or leave gaps for them. CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
