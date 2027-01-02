# LPBF CoCrW endodontic post (remanium star CL, Concept Laser Mlab cusing R; a CAD copy of an X-Post size 4, in-vitro fracture study): reconstruction

A printed CoCrW post for an endodontically treated tooth: the shaft is cemented in the root canal and the head carries the core and crown. S1 copied a size-4 fiber post in CoCr and zirconia, stood each 5 mm out of a fixture and loaded it at 45 deg; the CoCr posts bent instead of breaking.

Catalog row `dentaurum-remanium-slm-endodontic-post` in [`../catalog.md`](../catalog.md). Process LPBF, material CoCr. **Fidelity C**: S1 states that its printed posts copy a commercial fiber post (X-Post, ISO size four, green), and the maker's size table (S2) gives that size's head (1.83 mm) and tip (1.0 mm). The length (18.7 mm) and the taper are scaled from S1's fig. 2c against the head; the tip then reads 0.98 mm, and fig. 2b's fiber post gives the same length. Photos scaled from a stated dimension: grade C.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`dentaurum-remanium-slm-endodontic-post.step`](dentaurum-remanium-slm-endodontic-post.step), [`dentaurum-remanium-slm-endodontic-post.stl`](dentaurum-remanium-slm-endodontic-post.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Zirconium Oxide as a Novel Material for Post-Endodontically Treated Teeth: Comparative Fracture Behavior of 3D-Printed Cobalt-Chromium, Milled Zirconium Oxide, and Quartz Fiber Posts (Materials 17(22):5611)](https://doi.org/10.3390/ma17225611) (Sokolowski A, Warchomicka FG, Seebacher L, Remschmidt B, Rieder M, Kqiku-Biblekaj L, Sokolowski A, 2024) | CC BY 4.0 (text read through PMC11595948; fig. 2 measured from the publisher's image file, not reproduced) | Methods: ten quartz fiber posts of ISO size four in green (X-Post, Dentsply Sirona) were reconstructed in Fusion 360 and the CoCr and zirconia posts made to identical post geometries; remanium star CL CoCrW powder, Concept Laser Mlab cusing R, 56 W, 500 mm/s, 30 um layers, sandblasted; posts project 5 mm from a custom metal fixture and are loaded at 45 deg to the post axis; n = 10; the CoCr posts bent instead of fracturing. Fig. 2: the three kinds of post after the test (a: CoCr, bent 5 mm from its head; b: fiber, with the green size band; c: zirconia, broken in two) |
| S2 | [Directions for use: X-Post / Radix Fiber Post (END-IFU-X-POST-RADIX-FIBER-POST-V01, 2021-01)](https://www.med-dent24.com/Anleitungen/X_POST_Glasfaserstifte_20220210_INT.pdf) (Dentsply Sirona, 2021) | maker's instructions, cited only | post size table: Nr. 4 has a 1.0 mm tip and a 1.83 mm head (Nr. 1 to 6: tips 0.8 to 1.3 mm, heads 1.35 to 2.22 mm); 60 % glass fiber, 40 % epoxy; the post is shortened to length outside the mouth |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 says its CoCr and zirconia posts copy an X-Post of ISO size four (green) in CAD. The maker's directions for
   use (S2) give that size: a 1.83 mm head and a 1.0 mm tip.
2. S1's fig. 2c shows the opaque zirconia post broken in two. Its head piece is a cylinder 99 px across, which sets
   the scale at 54 px/mm; the far end then measures 0.98 mm, against the 1.0 mm stated. The two pieces add to
   18.7 mm, and fig. 2b's fiber post reads the same length.
3. The profile from the photo: parallel at 1.83 mm for 7 mm from the head, tapering gently to 1.65 mm at 11 mm,
   then more steeply to the 1.0 mm tip, with both ends square (0.1 mm edge breaks).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `head_dia` | 1.83 mm | S2 size table (stated): X-Post Nr. 4 head diameter, the size S1 copied | exact (design) |
| `tip_dia` | 1 mm | S2 size table (stated): Nr. 4 tip diameter; S1 fig. 2c reads 0.98 mm at the scale above | exact (design) |
| `post_len` | 18.7 mm | S1 fig. 2c, scaled from the head: 375 px head piece plus 635 px tip piece (the break fitted together); fig. 2b's fiber post reads the same, 10.2 x 1.83 mm | +-0.8 mm |
| `cyl_len` | 7 mm | S1 fig. 2c, scaled: the head piece is parallel-sided for its whole 6.9 mm and the tip piece starts at full width | +-0.6 mm |
| `knee_z` | 11 mm | S1 fig. 2c, scaled: the taper steepens 11 mm from the head end (89 px wide there) | +-0.8 mm |
| `knee_dia` | 1.65 mm | S1 fig. 2c, scaled: 89 px across at the knee | +-0.08 mm |
| `proj` | 5 mm | S1 Methods (stated): the post projects 5 mm from the fixture (head end; fig. 2a shows the CoCr post bent there) | +-0.3 mm |

## What the evidence pins down

- the head and tip diameters, 1.83 and 1.0 mm (S2, for the size S1 copied)
- the 18.7 mm length, the 7 mm parallel head and the two-stage taper (S1 fig. 2c, scaled)
- the 5 mm projection from the fixture and the 45 deg load (S1)
- powder, machine and layer thickness (S1)

## Still guessed

- the exact knee of the taper (+-0.8 mm)
- the build orientation (not stated)
- **Plausible, not from evidence:** round in section, with no serrations or flats (the photos show none)
- **Plausible, not from evidence:** the 0.1 mm edge breaks at both ends

## Model and FT-1

- Bounding box 18.7 × 1.8 × 1.8 mm, volume 0.0 cm³ (0.3 g in CoCr by handbook density; 0.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 6 (up axis z, height 1.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.91 (up axis z, height 1.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.11 (up axis z, height 1.83 mm)
- Fine features: none flagged
- Full-size section that fits: the whole post at full size, 1.83 x 1.83 x 18.7 mm

## Printing it on FT-1

At 1.83 mm across and 18.7 mm long the whole post fits every FT-1 bed at full size lying down (with supports under
it); standing up it is taller than the beds' 15 mm. The 1.0 mm tip is well above the 0.40 mm wall line.
CoCr is the real alloy; 316L or 17-4PH are FT-1 stand-ins.
