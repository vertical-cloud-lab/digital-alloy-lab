# Sprayer plate for a de-ballast air compressor, USS Bataan (LHD 5): stainless steel, laser wire DED and machined aboard: reconstruction

Oil sprayer plate inside de-ballast air compressor No. 4 of an amphibious assault ship's ballast system; it sprays lube and cooling oil onto the helical gears and their bearings (S2).

Catalog row `lhd5-dbac-sprayer-plate` in [`../catalog.md`](../catalog.md). Process Laser wire DED (Meltio head on a Haas TM-1, Phillips Additive Hybrid), machined and drilled in the same machine, material 316L. **Fidelity C**: outline from the CAD model on screen and size from the replica held in two hands, both in APL's photos (S2), scaled from finger widths (+-15-20 %); the oil passages and jets are plausible, not evidenced.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `lhd5-dbac-sprayer-plate.step` and `lhd5-dbac-sprayer-plate.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NAVSEA Improves Readiness of USS Bataan with New 3D Printing Capability](https://www.navy.mil/Press-Office/News-Stories/display-news/Article/3494213/navsea-improves-readiness-of-uss-bataan-with-new-3d-printing-capability/) (NAVSEA via navy.mil, 2023-08-15) | US-gov public domain | the part (DBAC sprayer plate), the hybrid printer, CAD made by measuring a working plate from another DBAC |
| S2 | [Navy 3D Prints Critical Part With APL-Installed Manufacturing System](https://www.jhuapl.edu/news/news-releases/231113-navy-3d-prints-critical-part-with-apl-installed-manufacturing-system) (Johns Hopkins APL, 2023-11-13) | copyrighted, cited only | stainless steel; sprays lube and cooling oil on the helical gears and their bearings; drilled holes; photo 20231113-Sprayer-Plate-Software (CAD model on screen, a printed plate in hand) for the outline; photo 20231113-Sprayer-Plate-Team (replica held in two hands) for the size, the boss and its holes |
| S3 | [Edison literature summary, part geometry details (part 14), citing Stavropoulos et al., J. Manuf. Mater. Process. 10 (2026) 428](https://doi.org/10.3390/jmmp10100428) (Edison Scientific literature agent (issue 574; edison/part-geometry-details/answer.md), 2026-12) | copyrighted, cited only | Bataan's hybrid system prints 316L stainless wire; no dimensions of the plate are published |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

APL's software photo (S2) shows the CAD model on the laptop: a plate with a horn at each end, two round notches and a center tongue that stops short of the horns; across the front edge the features read about 55, 80, 50, 75 and 50 px. APL's team photo (S2) shows the replica in two hands: the plate spans about 455 px (3x crop), and the fingers holding it are 45-55 px wide, taken as 18 mm, so 0.36 mm/px and about 155 mm across. A raised triangular boss, point down the tongue, carries four holes in a diamond (three counterbored). The horn tips have their outer corners cut. The oil passages are drawn as a sprayer of this kind would be drilled: a gallery along the bar fed from the boss's center hole, passages down the horns, and 2 mm jets toward the notches (the gear mesh).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 155 mm | S2 team photo: about 455 px at about 0.36 mm/px (finger widths as the scale) | +-25 mm |
| `height` | 75 mm | S2 photos: horns about 0.45-0.5 of the width long (CAD view and hand photo) | +-15 mm |
| `thick` | 12 mm | S2 team photo: plate edge about 33 px | +-4 mm |
| `horn_w` | 27 mm | S2 CAD view: horn about 55 of 310 px across | +-6 mm |
| `notch_r` | 19.5 mm | S2 CAD view: round notches about 78 of 310 px across | +-5 mm |
| `bar` | 25 mm | S2 photos: solid bar above the notches about a third of the height | +-6 mm |
| `tongue_short` | 15 mm | S2 CAD view: the center tongue stops short of the horn tips | +-6 mm |
| `chamfer` | 8 mm | S2 photos: outer corners of the horn tips cut at an angle | +-4 mm |
| `boss_base` | 58 mm | S2 team photo: triangular boss about 175 px across its top | +-10 mm |
| `boss_h` | 45 mm | S2 team photo: boss tapers to a blunt point down the tongue | +-10 mm |
| `boss_t` | 16 mm | S2 team photo: boss face about 50 px tall above the plate | +-5 mm |
| `bolt_hole` | 8.5 mm | est.: M8 clearance; S2 shows four holes in the boss, three counterbored | +-2 mm |
| `cbore_d` | 13.5 mm | est.: M8 socket-head counterbore | +-2 mm |
| `oil_in` | 8 mm | est.: oil supply hole at the center of the boss | +-2 mm |
| `gallery` | 5 mm | plausible: gallery drilled along the bar from one end and plugged (S2: 'several holes that we had to drill') | +-2 mm |
| `horn_drill` | 4 mm | plausible: passage drilled down each horn from its tip and plugged | +-1.5 mm |
| `jet` | 2 mm | plausible: spray jets aimed from the horns at the gear mesh | +-1 mm |

## What the evidence pins down

- a thick plate with two horns, two round notches and a short center tongue (CAD on screen, S2)
- a raised triangular boss at the center with four holes, three of them counterbored (S2 team photo)
- stainless steel, printed and machined aboard in under five days; sprays lube and cooling oil on helical gears (S1, S2)

## Still guessed

- absolute size (+-25 mm on the width)
- every internal passage and jet
- plate thickness
- **Plausible, not from evidence:** oil gallery along the bar, passages down the horns, 2 mm spray jets (S2 only says holes were drilled)
- **Plausible, not from evidence:** M8 counterbored bolt holes and a central oil inlet in the boss
- **Plausible, not from evidence:** 316L (S2: stainless steel; S3: the printer runs 316L wire)

## Model and FT-1

- Bounding box 155.0 × 75.0 × 28.0 mm, volume 105.7 cm³ (840.6 g in 316L by handbook density; 282.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.393x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.393 (up axis z, height 28.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.212 (up axis z, height 28.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.134 (up axis y, height 75.0 mm)
- Fine features: smallest channel/hole 0.786 mm at 0.393 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole plate is 155 x 75 x 28 mm; an 11 mm-thick slice through the plate (gallery and jets) of one horn and half the bar, about 75 x 45 mm, fits T3

## Printing it on FT-1

155 x 75 x 28 mm: too wide and too tall for T3 at full size. The whole plate fits at about 0.39x on T3 (the 28 mm height limits it), or print a full-size 11 mm slice of one horn and half the bar (about 75 x 45 mm) with its 5 mm gallery and 2 mm jets, which tests whether LPBF can replace the drilling the sailors found hard in stainless (S2).

## Notes

The sources name the plate and its job but publish no drawing; its mounting inside the DBAC is not described.
