# Hellas Sat 3 / Inmarsat S EAN antenna and Ku-horn support (Thales Alenia Space / LISI Aerospace AM, LPBF AlSi7Mg0.6, 2017): shape from one photo, envelope stated: reconstruction

Support that holds the Ku-band horns and an antenna off the side of Hellas Sat 3 / Inmarsat S EAN, a dual-payload geostationary satellite built by Thales Alenia Space (launched June 2017). Printed in AlSi7Mg0.6 by LISI Aerospace AM, it was among the largest printed satellite parts at its launch (S1, S2).

Catalog row `lisi-tas-hellas-sat-3-antenna-ku-horn-supports` in [`../catalog.md`](../catalog.md). Process LPBF (LISI Aerospace Additive Manufacturing), material F357. **Fidelity C**: the overall envelope is stated (S3: 480 x 378 x 364 mm for the 'dual antenna supports' of the next Thales telecom satellite, launched June 2017, which S2 identifies as Hellas Sat 3 / Inmarsat S EAN by its size record); the truss topology and the horn pitch are read from the one small photo (S1 Fig. 1) scaled to that envelope. Which envelope number is which axis, the strut pattern and every ring, foot and strut size are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lisi-tas-hellas-sat-3-antenna-ku-horn-supports.step`](lisi-tas-hellas-sat-3-antenna-ku-horn-supports.step), [`lisi-tas-hellas-sat-3-antenna-ku-horn-supports.stl`](lisi-tas-hellas-sat-3-antenna-ku-horn-supports.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing of Scalmalloy satellite parts (EUCASS 2019, DOI 10.13009/EUCASS2019-677)](https://www.eucass.eu/doi/EUCASS2019-0677.pdf) (CNES, Thales Alenia Space France, LISI Aerospace Additive Manufacturing, 2019) | copyrighted (authors), cited only (photo kept in the private cache) | Fig. 1: photo of the Hellas Sat 3 / Inmarsat S EAN antenna support and Ku horn support installed (two covered horns on a truss to the spacecraft wall), in orbit since June 2017; AlSi7Mg0.6 |
| S2 | ['Addictive' manufacturing (Thales Alenia Space feature)](https://www.thalesaleniaspace.com/en/news/addictive-manufacturing) (Thales Alenia Space, 2018-01-15) | copyrighted, cited only | Koreasat 5A and 7 carried the largest printed parts made in Europe at the time; 'the record was broken by the RF (radio-frequency) horn and antenna bracket for the Hellas Sat 3/Inmarsat S EAN satellite launched in June 2017' |
| S3 | [Thales Alenia Space, world champion in 3D-printed parts in orbit! (press release)](https://www.thalesaleniaspace.com/en/press-releases/thales-alenia-space-world-champion-3d-printed-parts-orbit) (Thales Alenia Space, 2017-05-16) | copyrighted, cited only | 'dual antenna supports for a new telecom satellite, to be launched shortly. These parts measure 480 x 378 x 364 mm'; read here as the Hellas Sat 3 / Inmarsat S EAN supports, the next Thales telecom satellite launched (June 2017), whose 'RF horn and antenna bracket' S2 says broke the size record |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's Fig. 1 has a small photo (174 x 157 px) of the support installed: two horns under white covers, one above
   the other, carried by a lattice of slender struts that runs back to the spacecraft wall among harnesses.
2. Thales's May 2017 release (S3) gives 480 x 378 x 364 mm for the 'dual antenna supports for a new telecom
   satellite, to be launched shortly'; the next Thales telecom satellite launched was Hellas Sat 3 / Inmarsat S EAN
   (June 2017), whose horn and antenna bracket broke the size record (S2), so the envelope is read as this part's.
   The photo's tallest extent takes the 480 mm (height over the feet), the reach 378 mm and the width 364 mm. The
   horns sit about 70 px apart in a support about 120 px tall, so the horn pitch is about 270 mm. Ring, foot and
   strut sizes are estimates; the mass is not published.
3. The truss is drawn as struts from four nodes on each horn ring to four two-bolt feet on the wall, with cross
   members and a ball wherever struts cross.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `env_h` | 480 mm | S3: the dual antenna supports measure 480 x 378 x 364 mm (stated; read as the Hellas Sat 3 part, see notes); 480 taken as the height over the feet, the tallest extent in S1's photo | +-0 (stated), axis assignment est. |
| `env_reach` | 378 mm | S3: 378 mm taken as the reach from the horn rings to the wall feet | axis assignment est. |
| `env_w` | 364 mm | S3: 364 mm taken as the width across the wall feet | axis assignment est. |
| `horn_pitch` | 270 mm | S1 photo scaled from the 480 mm height: covered horns about 70 px apart in a support about 120 px tall | +-20 % |
| `ring_od` | 120 mm | est.: horn interface ring | +-30 % |
| `ring_id` | 92 mm | est. | +-30 % |
| `ring_t` | 9 mm | est. | +-3 mm |
| `ring_holes` | 8 count | est.: eight M4 holes per ring | unknown |
| `reach` | 378 mm | S3: the 378 mm envelope from the ring faces to the wall feet | axis assignment est. |
| `base_w` | 340 mm | S3: 364 mm envelope less the 24 mm foot width | axis assignment est. |
| `base_h` | 430 mm | S3: 480 mm envelope less the 50 mm foot length | axis assignment est. |
| `foot_w` | 24 mm | est.: foot pads | +-8 mm |
| `foot_l` | 50 mm | est.: foot pads with two bolts each | +-10 mm |
| `foot_t` | 7 mm | est. | +-3 mm |
| `foot_pitch` | 32 mm | est.: bolt pitch in each foot | +-8 mm |
| `hole` | 5.5 mm | est.: M5 clearance in the feet | +-1 mm |
| `ring_hole` | 4.5 mm | est.: M4 clearance in the rings | +-1 mm |
| `strut_r` | 4.5 mm | S1 photo: struts slender relative to the horns (est.) | +-2 mm |

## What the evidence pins down

- a lattice support holding two horns away from the spacecraft wall (S1 Fig. 1)
- AlSi7Mg0.6, LISI AM for TAS, in orbit since June 2017 (S1); a size record for printed satellite parts at launch (S2)
- envelope 480 x 378 x 364 mm (S3), drawn as 480 tall over the feet, 378 reach and 364 wide

## Still guessed

- which envelope number is which axis (378 and 364 differ by 4 %)
- ring, foot and strut sizes
- horn sizes and flange patterns
- that S3's 'dual antenna supports' are this part (inferred from the dates and S2's size-record statement)
- **Plausible, not from evidence:** ring, foot and strut sizes
- **Plausible, not from evidence:** two identical horn rings (the photo shows two covered horns, one above the other)
- **Plausible, not from evidence:** four feet on the wall and the strut pattern (harness hides most of the truss)

## Model and FT-1

- Bounding box 378.0 × 364.0 × 480.0 mm, volume 532.7 cm³ (1427.6 g in F357 by handbook density; 1422.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0412x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0302 (up axis y, height 364.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0412 (up axis y, height 364.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0358 (up axis y, height 364.0 mm)
- Fine features: smallest wall 0.371 mm at 0.0412 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.185 mm at 0.0412 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: one horn interface ring with its strut roots (about 140 x 140 x 16 mm; at 0.33x on the T3 plate, or a 60 deg ring sector full size)

## Printing it on FT-1

At 480 x 378 x 364 mm the support does not fit FT-1. A full-size ring sector with two holes and a strut root
fits the T3 plate. AlSi7Mg0.6 is close to FT-1's AlSi10Mg.
