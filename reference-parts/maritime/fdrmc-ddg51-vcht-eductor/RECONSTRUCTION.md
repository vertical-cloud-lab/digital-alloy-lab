# VCHT sewage-system eductor (jet pump), USS Arleigh Burke (DDG 51): stainless steel laser-wire DED for FDRMC: reconstruction

Jet pump that makes the vacuum for the vacuum collection, holding and transfer (sewage) system of an Arleigh Burke-class destroyer; the 37th AM part installed under the Navy's low-risk AM process (S1).

Catalog row `fdrmc-ddg51-vcht-eductor` in [`../catalog.md`](../catalog.md). Process Laser-wire DED (robot-held coaxial head), machined, welded in, material 316L. **Fidelity C**: outline scaled from the Navy's photo of the part being printed (S1), with the base flange taken as an NPS 3 Class 150 flange (its edge thickness agrees); the internal bore and walls are those of an eductor this size.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `fdrmc-ddg51-vcht-eductor.step` and `fdrmc-ddg51-vcht-eductor.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Low-Risk AM Process Improving Readiness Generation](https://www.navy.mil/Press-Office/News-Stories/display-news/Article/4215492/low-risk-am-process-improving-readiness-generation/) (NAVSEA via navy.mil, 2025-06-12) | US-gov public domain | two eductors for DDG 51's VCHT system, stainless-steel wire, scanned, printed, machined and welded; cast bronze originals take almost a year; photo 250512-N-EV669-1000 (the eductor being printed upright by a robot-held laser-wire head, 1012 x 1491 px) used for the outline |

Committed reference images (public domain or openly licensed only):

- [`ref-printing.jpg`](ref-printing.jpg): the eductor being printed upright by a robot-held laser-wire head (S1; US-gov public domain (US Navy photo 250512-N-EV669-1000, cropped))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Scaled from the Navy's photo (S1), downscaled to 611 x 900 px: the base flange is about 104 px across, taken as an NPS 3 Class 150 flange (190.5 mm), so 1.83 mm/px; its 13 px edge (24 mm) matches the standard's 23.9 mm. The neck is about 30 px across, the suction chamber 75-80 px with its center 110 px above the plate, the diffuser 40 px across at the bottom and 46 px at the top, and the lip 74 px across and 15 px thick, 362 px above the plate. The body is a solid of revolution; inside are a motive bore, the chamber, a 40 mm throat and a conical diffuser.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange` | 190.5 mm | standard: ASME B16.5 Class 150 NPS 3 (OD 190.5, 23.9 thick, 8 x 19.1 on 152.4); S1 photo base flange 104 px | assumed |
| `neck_od` | 56 mm | S1 photo: neck about 30 px across | +-10 mm |
| `sphere_d` | 140 mm | S1 photo: suction chamber 75-80 px across | +-20 mm |
| `sphere_z` | 201 mm | S1 photo: chamber center about 110 px above the plate | +-25 mm |
| `tube_od0` | 73 mm | S1 photo: diffuser about 40 px across just above the chamber | +-12 mm |
| `tube_od1` | 84 mm | S1 photo: about 46 px across below the lip | +-12 mm |
| `lip_od` | 135 mm | S1 photo: top lip about 74 px across | +-20 mm |
| `lip_t` | 27 mm | S1 photo: about 15 px | +-8 mm |
| `height` | 662 mm | S1 photo: 362 px from the plate to the top of the lip (still being printed) | +-90 mm |
| `motive_bore` | 40 mm | est.: bore of the motive inlet, nozzle insert not drawn | +-10 mm |
| `throat_d` | 40 mm | est.: mixing throat at the bottom of the diffuser | +-10 mm |
| `diffuser_exit` | 68 mm | est.: about a 3 in discharge bore | +-10 mm |
| `wall` | 8 mm | est.: laser-wire DED wall after machining | +-3 mm |

## What the evidence pins down

- base flange, short neck, spherical suction chamber, long slightly tapered diffuser and a top lip, printed upright (S1 photo)
- two made in stainless wire to replace leaking cast-bronze eductors, scanned, printed, machined, welded and installed in about two months (S1)

## Still guessed

- absolute size (+-15 %; the scale is an assumed flange size)
- the suction branch (not visible in the photo; it may be on the far side or welded on afterwards) and the motive nozzle insert
- final length above the lip
- **Plausible, not from evidence:** motive bore, 8 mm chamber wall, 40 mm throat and a conical diffuser to a 68 mm exit
- **Plausible, not from evidence:** NPS 3 Class 150 bolt pattern on the base flange
- **Plausible, not from evidence:** 316L (S1: corrosion-resistant stainless-steel wire)

## Model and FT-1

- Bounding box 662.0 × 190.4 × 190.4 mm, volume 2403.3 cm³ (19105.9 g in 316L by handbook density; 6416.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0578x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0578 (up axis z, height 190.38 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0525 (up axis y, height 190.44 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0305 (up axis y, height 190.44 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab through the axis of the chamber and throat, trimmed to 108 x 47 mm, fits T3 at full size; the whole eductor is 0.06x

## Printing it on FT-1

About 190 x 190 x 662 mm: far beyond FT-1. Print the whole body at about 0.06x on D40, or a full-size 108 x 47 x 11 mm slab through the chamber wall and throat, which tests the stainless walls that replaced leaking cast bronze.

## Notes

The photo shows the part mid-build, so the lip may not be the finished end. Only the printed body is drawn.
