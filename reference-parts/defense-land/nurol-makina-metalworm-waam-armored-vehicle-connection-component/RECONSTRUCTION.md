# Connection component of a Nurol Makina 4x4 armored vehicle, WAAM printed in steel with MetalWorm and machined: reconstruction

A load-carrying connection component of a Nurol Makina 4x4 armored vehicle; S1 calls it a key armored vehicle component, and the graphic published with it (S3) points the part to an Ejder Yalcin. Its function is not published. The shape, a bolted base with an upright, bored ear, reads as a pin-joint mount (for a hinge, a link or a towing point; est.).

Catalog row `nurol-makina-metalworm-waam-armored-vehicle-connection-component` in [`../catalog.md`](../catalog.md). Process Wire arc DED (WAAM, robotic cell) with steel wire, then machined, material HSLA steel. **Fidelity D**: the layout is read from the small insets of the Nurol Makina / MetalWorm graphic (S3: the as-built and the machined part, about 120 px across, no scale object) and no dimension is published, so the size is set by the stated 8.5 kg (+-20 %) and every proportion is a reading of S3 (+-30 %). The steel grade is not published: a WAAM structural steel (HSLA) is assumed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nurol-makina-metalworm-waam-armored-vehicle-connection-component.step`](nurol-makina-metalworm-waam-armored-vehicle-connection-component.step), [`nurol-makina-metalworm-waam-armored-vehicle-connection-component.stl`](nurol-makina-metalworm-waam-armored-vehicle-connection-component.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Nurol Makina and MetalWorm Validate WAAM for High-Performance Armored Vehicle Part](https://3dprintingindustry.com/news/nurol-makina-and-metalworm-validate-waam-for-high-performance-armored-vehicle-part-241890/) (3D Printing Industry, 2025-07-16) | copyrighted, cited only | 'The component - approximately 8.5 kg - was manufactured using WAAM with steel wire feedstock and then machined to its final geometry using conventional subtractive techniques. It underwent both destructive and non-destructive testing and was installed on an armored vehicle for eight months of operational field trials. Post-test inspections showed no failures or damage'; results presented at the AMC Additive Manufacturing Conference Turkiye; carries the graphic S3 ('Image via MetalWorm') |
| S2 | [MetalWorm, Nurol make armored vehicle component with WAAM](https://3dprint.com/319455/metalworm-nurol-make-armored-vehicle-component-with-waam/) (3DPrint.com, 2025-07) | copyrighted, cited only | the 8.5 kg mass, the steel filler, the destructive and non-destructive tests and the eight-month field trial on an armored vehicle; lists Nurol Makina's 4x4s (Ejder Yalcin, NMS, NMS Light). It also says the part 'was post-processed through lasers, not machining', which S1 and the machined part in S3 contradict; S1 is followed here |
| S3 | [Nurol Makina / MetalWorm graphic 'Next-generation manufacturing in the defense industry: WAAM'](https://3dprintingindustry.com/app/uploads/2025/07/Screenshot-2025-07-15-at-10.40.14.png) (Nurol Makina and MetalWorm (published with S1 and S2), 2025-07) | copyrighted, cited only (not copied into the repo) | two insets: the as-built WAAM part clamped on its substrate (an upright block with a rounded top at one end of a long, low deposit) and the machined part (a stepped base plate with small holes in its top face and, at one end, an upright ear with a rounded top, a large spot face and a central bore); an arrow runs from the part to a photo of a 4x4 labeled 'Ejder Yalcin'. About 120 px across the machined part, with no scale object |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S3's machined inset shows the part from one end: a base plate with a step along its side face and small holes in
   its top face, and at one end an upright ear as wide as the base, with a rounded top, a machined spot face, a
   stepped ring and a central bore whose axis runs along the base. The as-built inset shows the same layout as
   deposited: the upright block with its rounded top at one end of a long, low deposit, clamped on a substrate.
2. Ratios read from S3 (to the base length): width 0.43, base depth 0.18, ear thickness 0.2, bore center 0.25 above
   the base's top face, bore 0.35 and spot face 0.85 of the width.
3. With no scale object, the base length (about 217 mm) is set so the part in steel weighs the stated 8.5 kg.
4. Six bolt holes (M10 clearance) go through the base, clear of the ear; S3 shows about five small holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 216.6 mm | sized so the part in steel weighs the stated 8.5 kg (S1, S2); S3 has no scale object — sets the scale; every other length is a ratio read from S3 times the same factor | +-20 % |
| `W` | 93.86 mm | S3 machined inset: the base and the ear are about 0.43 of the base length wide | +-30 % |
| `base_h` | 39.71 mm | S3: the base's side face is about 0.42 of its width deep | +-30 % |
| `ear_t` | 43.32 mm | S3: the ear is about 0.2 of the base length thick along it | +-30 % |
| `ear_hc` | 54.15 mm | S3: the bore center sits about 0.58 of the width above the base's top face; the ear's top is a half circle around the bore, as wide as the ear | +-30 % |
| `ledge_w` | 4.332 mm | S3: a step runs along the base's long side face (est. width) | +-50 % |
| `ledge_h` | 12.996 mm | S3: the step is about a third of the base depth below its top face | +-40 % |
| `bore_d` | 32.49 mm | S3: the central bore is about 0.35 of the ear's width across | +-30 % |
| `cbore_d` | 43.32 mm | S3: a stepped ring inside the spot face (read as a bushing counterbore) | +-35 % |
| `cbore_t` | 8.664 mm | plausible counterbore depth (est.); S3 shows only the ring | +-50 % |
| `spot_d` | 79.42 mm | S3: the machined spot face on the ear's outer face is about 0.85 of its width | +-25 % |
| `spot_t` | 2.166 mm | plausible spot-face depth (est.) | +-60 % |
| `hole_d` | 11 mm | S3: small holes in the base's top face (six assumed, M10 clearance, est.); S3 shows about five at low resolution | +-3 mm |
| `fillet` | 7.22 mm | plausible fillet where the ear meets the base (est.) | +-50 % |

## What the evidence pins down

- the topology: a stepped base plate with bolt holes in its top face and, at one end, an upright ear with a rounded top and a spot-faced bore (S3)
- about 8.5 kg, WAAM in steel, machined (S1, S2)
- destructive and non-destructive tests, then eight months on an armored vehicle with no failures (S1)

## Still guessed

- absolute size (from the mass)
- the steel grade
- the part's function and where it sits on the vehicle (S3's arrow points to an Ejder Yalcin)
- **Plausible, not from evidence:** the exact proportions (S3's insets are small and oblique)
- **Plausible, not from evidence:** the counterbore and spot-face depths, and the number and size of the bolt holes
- **Plausible, not from evidence:** the step along the base's sides (S3 shows one or two horizontal steps on the side face)
- **Plausible, not from evidence:** the ear's underside and the base's far end, which S3 does not show

## Model and FT-1

- Bounding box 216.6 × 93.9 × 140.8 mm, volume 1087.1 cm³ (8533.8 g in HSLA steel by handbook density; 2902.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.139x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.117 (up axis y, height 93.86 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.139 (up axis y, height 93.86 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0881 (up axis z, height 140.79 mm)
- Fine features: none flagged
- Full-size section that fits: the ear: an 11 mm slab cut parallel to its outer face, through the spot face and the bore

## Printing it on FT-1

At about 217 x 94 x 141 mm and 8.5 kg the part is far beyond FT-1 whole. A full-size 11 mm slab of the ear, cut
parallel to its outer face (the bore with its counterbore, the rounded top, about 47 mm wide when trimmed to T3), fits
T3. The real part is WAAM steel; LPBF 316L or 17-4PH is a stand-in.
