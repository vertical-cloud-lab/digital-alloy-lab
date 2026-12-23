# Patient-specific porous titanium radius endoprosthesis (Massey / RAM, Great Dane; 350 mm plate with a porous bone-replacement body): reconstruction

Bridges the gap left when 60-70 % of a Great Dane's radius is removed for bone cancer and carries the dog's weight; porous zones let bone grow into it (S1, S2).

Catalog row `massey-ram-great-dane-titanium-radius-implant` in [`../catalog.md`](../catalog.md). Process LPBF (SLM), material Ti-6Al-4V. **Fidelity C**: The layout is scaled from the post-operative lateral radiograph S2 shows, set at 0.953 mm/px by the stated 350 mm length; the film's 3 cm marker gives 0.906 mm/px, within the 5 % that 'about 350mm' allows. That fixes the plate's thickness, where the porous body starts and ends, its depth, and the positions of the fourteen screws. The radiograph is 320 x 400 px, so every scaled size is good to about 1-2 mm. The widths are not in a lateral view and are estimated, the honeycomb is drawn as a channel lattice at the pitch its pattern shows, and the implant's bow (it follows the leg) is straightened.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`massey-ram-great-dane-titanium-radius-implant.step`](massey-ram-great-dane-titanium-radius-implant.step), [`massey-ram-great-dane-titanium-radius-implant.stl`](massey-ram-great-dane-titanium-radius-implant.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printing gives the dog a bone implant](https://www.rnz.co.nz/news/national/315090/3d-printing-gives-the-dog-a-bone-implant) (RNZ, 2016-10-07) | copyrighted | text, photo; quotes: about 60 to 70 percent of the dog's radius bone had to be removed / just over three weeks |
| S2 | [Great Dane gets 3D printed leg (3DPrint.com)](https://3dprint.com/151769/great-dane-3d-printed-leg/) (3DPrint.com, 2016-10) | copyrighted, cited only (radiograph not reproduced) | text and a post-operative lateral radiograph of the implanted limb (credited to Veterinary Specialists Auckland), 320 x 400 px; quotes: It was about 350mm long / weighed about 300 grams / The implant is porous, almost honey-comb structure. The radiograph is scaled here: the implant spans 367 px tip to tip, so 0.953 mm/px for the stated 350 mm; the film's 3 cm marker reads 33 px (0.906 mm/px), which would make it 333 mm, 5 % shorter, inside the 'about' of the statement |
| S3 | [Custom titanium implants a Kiwi first](https://web.archive.org/web/20241006163842/https://www.newshub.co.nz/home/new-zealand/2016/04/custom-titanium-implants-a-kiwi-first.html) (Newshub, 2016-04-09) | copyrighted | archived copy (2024-10-06; Newshub closed in 2024) read in full; quotes: selective laser melting instrument |
| S4 | [Clinical outcomes of patient-specific porous titanium endoprostheses in dogs with tumors of the mandible, radius, or tibia: 12 cases (2013-2016)](https://doi.org/10.2460/javma.251.5.566) (J Am Vet Med Assoc 251(5):566-579 (Bray JP et al.); abstract read via Europe PMC, 2017) | copyrighted | abstract (figures not read); quotes: printed by means of selective laser melting in titanium-6 aluminum-4 vanadium alloy / 6 dogs with mandibular tumors, 5 with tumors of the distal aspect of the radius, and 1 with a tumor in the distal aspect of the tibia / major complications resulted in revision of the implant or amputation of the limb in 5 dogs / at least 3 of these complications were considered a consequence of faulty implant design or manufacturing |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2's radiograph was turned so the implant lies along x. Its tips are 367 px apart, so the stated 350 mm gives
   0.953 mm/px; the film's 3 cm marker (33 px) gives 0.906 mm/px, 5 % different, inside the 'about'.
2. Along the implant, from the distal tip: a plate the whole length, 6 mm thick edge-on; under it a bone-replacement
   body from 117.1 to 257.1 mm, 20 mm deep from the plate's outer face, porous (the honeycomb's dot pattern) to
   228.5 mm and solid beyond. Screws: eight distal (13.2 to 112.8 mm) and six proximal (257.1 to 331.0 mm), read as
   the bright lines below the plate.
3. Estimated: a 20 mm plate with 8 mm corner radii, a 22 mm body, 3.6 mm holes on the center line, and a cubic
   channel lattice (4.8 mm pitch, 2.6 mm channels) for the honeycomb. The cross channels open on the body's sides
   and caudal face; a 1.5 mm skin stays under the plate.
4. The CAD volume is checked against the stated 300 g in Ti-6Al-4V in RECONSTRUCTION.md's model block.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 350 mm | S2 (stated): about 350 mm long; sets the radiograph's scale | +-5 % |
| `mass` | 300 g | S2 (stated): about 300 g (a check, not drawn to) | +-10 % |
| `plate_t` | 6 mm | S2's radiograph, scaled at 0.953 mm/px from the stated 350 mm: the plate, seen edge-on along the cranial side, is 7 px thick distally (about 1 px of that is blur) | +-1.5 mm |
| `plate_w` | 20 mm | est.: the plate's width is not in a lateral view | +-5 mm |
| `body_x0` | 117.1 mm | S2's radiograph, scaled at 0.953 mm/px from the stated 350 mm: the porous body starts 123 px from the distal tip | +-3 mm |
| `porous_x1` | 228.5 mm | S2's radiograph, scaled at 0.953 mm/px from the stated 350 mm: the honeycomb pattern ends 240 px from the distal tip | +-3 mm |
| `body_x1` | 257.1 mm | S2's radiograph, scaled at 0.953 mm/px from the stated 350 mm: a solid length runs on to the first proximal screw, 270 px from the tip | +-3 mm |
| `body_depth` | 20 mm | S2's radiograph, scaled at 0.953 mm/px from the stated 350 mm: 20-22 px from the plate's outer face to the body's caudal face | +-2 mm |
| `body_w` | 22 mm | est.: medio-lateral width of a giant-breed radius shaft (not in a lateral view) | +-4 mm |
| `hole_d` | 3.6 mm | est.: clearance for 3.5 mm screws (the screws read 2-3 px wide, too blurred to size) | +-0.5 mm |
| `cell` | 4.8 mm | S2's radiograph, scaled at 0.953 mm/px from the stated 350 mm: the honeycomb's dot pattern repeats about every 5 px; the cell form is not resolved | +-1.5 mm |
| `pore` | 2.6 mm | est.: representative pore width in a cubic channel lattice standing in for the honeycomb | +-1 mm |
| `skin` | 1.5 mm | est.: dense skin over the lattice | +-0.5 mm |
| `screws` | 14 count | S2's radiograph, scaled at 0.953 mm/px from the stated 350 mm: eight screws into the carpus and metacarpus at 13.2, 19.9, 39.9, 46.1, 69.9, 88, 94.7, 112.8 mm and six into the proximal radius at 257.1, 279, 295.7, 303.6, 318.8, 331 mm from the distal tip | +-2 mm each |

## What the evidence pins down

- overall length about 350 mm; mass about 300 g (S2); porous honeycomb; SLM titanium (S2, S4)
- from the radiograph: a 6 mm plate the full length, a body 20 mm deep from 117 to 257 mm, porous to 228.5 mm, eight distal and six proximal screws at measured positions

## Still guessed

- plate and body widths
- the honeycomb cell
- screw size and angles
- the bow and twist
- **Plausible, not from evidence:** a 20 mm wide plate and a 22 mm wide body (no width is visible in a lateral radiograph)
- **Plausible, not from evidence:** a cubic channel lattice (4.8 mm pitch, 2.6 mm channels) standing in for the honeycomb
- **Plausible, not from evidence:** all screws on the center line, square to the plate
- **Plausible, not from evidence:** a straight implant; in the radiograph it bows about 20 mm over its length, following the leg

## Model and FT-1

- Bounding box 350.0 × 22.0 × 20.0 mm, volume 67.9 cm³ (300.6 g in Ti-6Al-4V by handbook density; 181.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.331x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.331 (up axis y, height 22.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.102 (up axis z, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0594 (up axis z, height 20.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 14 mm slice of the porous body with the plate (22 x 20 mm in section) standing on the D40 bed, full size

## Printing it on FT-1

At 350 mm the implant does not fit FT-1. A 14 mm slice of the porous body with its plate (22 x 20 mm section) stands
on the D40 bed (35.8 mm usable, 15 mm tall) at full size and shows the lattice. The 1.5 mm skin and 2.6 mm channels
are above FT-1's 0.40 mm wall and 0.8 mm hole lines.
