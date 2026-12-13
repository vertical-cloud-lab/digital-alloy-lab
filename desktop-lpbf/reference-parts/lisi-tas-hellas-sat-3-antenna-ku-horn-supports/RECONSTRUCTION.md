# Hellas Sat 3 / Inmarsat S EAN antenna and Ku-horn support (Thales Alenia Space / LISI Aerospace AM, LPBF AlSi7Mg0.6, 2017): shape from one photo, size estimated: reconstruction

Support that holds the Ku-band horns and an antenna off the side of Hellas Sat 3 / Inmarsat S EAN, a dual-payload geostationary satellite built by Thales Alenia Space (launched June 2017). Printed in AlSi7Mg0.6 by LISI Aerospace AM, it was among the largest printed satellite parts at its launch (S1, S2).

Catalog row `lisi-tas-hellas-sat-3-antenna-ku-horn-supports` in [`../catalog.md`](../catalog.md). Process LPBF (LISI Aerospace Additive Manufacturing), material F357. **Fidelity D**: only a small photo of the installed support (S1 Fig. 1) is public: a cantilevered truss carrying two covered horns; every size is an estimate (+-40 %), scaled only so the part is larger than the Koreasat support whose size record it broke (S2).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lisi-tas-hellas-sat-3-antenna-ku-horn-supports.step`](lisi-tas-hellas-sat-3-antenna-ku-horn-supports.step), [`lisi-tas-hellas-sat-3-antenna-ku-horn-supports.stl`](lisi-tas-hellas-sat-3-antenna-ku-horn-supports.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing of Scalmalloy satellite parts (EUCASS 2019, DOI 10.13009/EUCASS2019-677)](https://www.eucass.eu/doi/EUCASS2019-0677.pdf) (CNES, Thales Alenia Space France, LISI Aerospace Additive Manufacturing, 2019) | copyrighted (authors), cited only (photo kept in the private cache) | Fig. 1: photo of the Hellas Sat 3 / Inmarsat S EAN antenna support and Ku horn support installed (two covered horns on a truss to the spacecraft wall), in orbit since June 2017; AlSi7Mg0.6 |
| S2 | ['Addictive' manufacturing (Thales Alenia Space feature)](https://www.thalesaleniaspace.com/en/news/addictive-manufacturing) (Thales Alenia Space, 2018-01-15) | copyrighted, cited only | Koreasat 5A and 7 carried the largest printed parts made in Europe at the time; 'the record was broken by the RF (radio-frequency) horn and antenna bracket for the Hellas Sat 3/Inmarsat S EAN satellite launched in June 2017' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's Fig. 1 has a small photo (174 x 157 px) of the support installed: two horns under white covers, one above
   the other, carried by a lattice of slender struts that runs back to the spacecraft wall among harnesses.
2. No dimension is published. Thales says this bracket broke the size record held by the Koreasat 5A/7 TT&C
   support (447 x 204.5 x 391 mm), so the overall size is set a little above it: 200 mm horn pitch, 450 mm reach
   (about 2.2 pitches, as in the photo) and about 470 mm tall over the feet. Ring, foot and strut sizes are
   estimates; the mass is not published.
3. The truss is drawn as struts from four nodes on each horn ring to four two-bolt feet on the wall, with cross
   members and a ball wherever struts cross.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `horn_pitch` | 200 mm | est.: S1 photo, the two covered horns stacked about one cover diameter apart; overall size set so the support is larger than the 447 mm Koreasat support whose size record it broke (S2) | +-40 % |
| `ring_od` | 120 mm | est.: horn interface ring | +-30 % |
| `ring_id` | 92 mm | est. | +-30 % |
| `ring_t` | 9 mm | est. | +-3 mm |
| `ring_holes` | 8 count | est.: eight M4 holes per ring | unknown |
| `reach` | 450 mm | est.: S1 photo, the truss runs about 2.2 horn pitches from the horns to the wall | +-40 % |
| `base_w` | 260 mm | est.: foot spacing across on the wall | +-40 % |
| `base_h` | 420 mm | est.: foot spacing along the wall; with the feet the support is about 470 mm tall, larger than the 447 x 204.5 x 391 mm Koreasat support (S2: the Hellas Sat 3 part broke its record) | +-40 % |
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

## Still guessed

- everything dimensional
- horn sizes and flange patterns
- **Plausible, not from evidence:** all sizes
- **Plausible, not from evidence:** two identical horn rings (the photo shows two covered horns, one above the other)
- **Plausible, not from evidence:** four feet on the wall and the strut pattern (harness hides most of the truss)

## Model and FT-1

- Bounding box 450.4 × 284.0 × 470.0 mm, volume 560.1 cm³ (1501.1 g in F357 by handbook density; 1495.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0528x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0387 (up axis y, height 284.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0528 (up axis y, height 284.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0343 (up axis y, height 284.0 mm)
- Fine features: smallest channel/hole 0.238 mm at 0.0528 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: one horn interface ring with its strut roots (about 140 x 140 x 16 mm; at 0.33x on the T3 plate, or a 60 deg ring sector full size)

## Printing it on FT-1

At an estimated 0.45 m reach the support does not fit FT-1. A full-size ring sector with two holes and a strut root
fits the T3 plate. AlSi7Mg0.6 is close to FT-1's AlSi10Mg.
