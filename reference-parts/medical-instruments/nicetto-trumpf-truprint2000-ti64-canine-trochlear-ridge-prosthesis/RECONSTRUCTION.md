# Canine trochlear ridge prosthesis (TRP), DMLS Grade 5 titanium on a TruPrint 2000 (Nicetto and Longo): reconstruction

Raises a deficient femoral trochlear ridge so the kneecap stays in its groove in a dog with patellar luxation, instead of deepening the groove (trochleoplasty). The cap covers 40 % of the patella's thickness; the plate is press-fit into a saw cut made through a printed cutting guide. S1 reports 60 implants in 48 dogs from 2016 to 2022, with 59 of 60 luxations corrected.

Catalog row `nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis` in [`../catalog.md`](../catalog.md). Process DMLS (LPBF) on a TRUMPF TruPrint 2000; articular surface mirror-finished, material Ti-6Al-4V (Grade 5). **Fidelity C**: The lateral outline and the plate are scaled from S1's Fig. 1A against the 0.7 mm holes S1 states, and the plate's 0.5-1 mm thickness is stated. Each real implant is patient-specific; this is the one in Fig. 1A. The cap's width across the ridge is estimated from Fig. 1D, and its concave bone surface is drawn flat.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis.step`](nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis.step), [`nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis.stl`](nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Trochlear Ridge Prostheses for Reshaping Femoral Trochlear Ridges in Dogs with Patellar Luxation](https://doi.org/10.1055/s-0043-1776331) (Vet Comp Orthop Traumatol 37(02):98-106 (Nicetto T, Longo F), DOI 10.1055/s-0043-1776331, 2024) | CC BY-NC-ND 4.0 | full text and figures (PMC10932614, read in PMC's open-data copy): Grade 5 titanium printed on a TruPrint 2000; an extraosseous cap with a mirror-finished articular surface and a concave bone surface, and an intraosseous rough rectangular plate perforated with 0.7 mm holes, 0.5 to 1 mm thick by dog size, press-fit into a guided osteotomy; Fig. 1A (lateral view) is scaled here from those holes; 60 implants in 48 dogs of 1.3 to 23 kg (mean 5.6 kg) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 (full text) states the plate's 0.7 mm holes and its 0.5-1 mm thickness, the alloy and the printer.
2. Fig. 1A, a lateral view of one implant, is scaled at 19.3 px/mm from the 17 holes (13.5 px across on average); the
   cap's crest is traced at 28 points, and its rim where it shows beyond the plate (3.4-4.1 mm below the crest); under
   the plate the rim is drawn 4.0 mm below the crest.
3. The plate is 11.9 mm long and reaches 4.25 mm below the cap's tips, with its lower corners rounded; the holes sit as
   in Fig. 1A, five in the upper row and four in each of the three rows below (the side letters are left off).
4. The cap is the traced outline made 2.0 mm wide (estimated from Fig. 1D), with square edges; the 0.75 mm plate is
   centered under it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `scale` | 19.3 px/mm | S1 Fig. 1A (scaled): the plate's holes, stated 0.7 mm, are 13.5 px across (mean of 17 holes) | +-7 % |
| `hole_d` | 0.7 mm | S1 (stated): the intraosseous plate is perforated with small holes, each 0.7 mm across | exact |
| `plate_t` | 0.75 mm | S1 (stated): plate 0.5 to 1 mm thick depending on dog size; the middle of the range is used | +-0.25 mm |
| `len` | 18.4 mm | S1 Fig. 1A (scaled): cap tip to tip, 356 px | +-1.3 mm |
| `crown` | 7.05 mm | S1 Fig. 1A (scaled): crest 136 px above the line joining the cap's tips | +-0.5 mm |
| `cap_h` | 4 mm | S1 Fig. 1A (scaled): crest to rim 65-79 px where the rim shows beyond the plate (3.4-4.1 mm); taken as 4.0 mm along the middle, tapering to the tips as traced | +-0.5 mm |
| `plate_w` | 11.9 mm | S1 Fig. 1A (scaled): plate 230 px long | +-0.8 mm |
| `plate_bot` | -4.25 mm | S1 Fig. 1A (scaled): plate's lower edge 82 px below the cap's tips | +-0.4 mm |
| `hole_pitch` | 1.6 mm | S1 Fig. 1A (scaled): holes 31 px apart along and between the rows | +-0.1 mm |
| `holes` | 5 + 4 + 4 + 4 - | S1 Fig. 1A (counted): four rows, the upper one of five holes, the lower three of four beside the embossed side letters | as drawn |
| `cap_w` | 2 mm | est.: in S1 Fig. 1D (transverse view) each implant stands as a narrow claw about a third as wide as it is tall; no stated width | +-0.8 mm |

## What the evidence pins down

- 0.7 mm holes in the intraosseous plate (S1)
- plate 0.5 to 1 mm thick by dog size (S1)
- a curved extraosseous cap over a rectangular perforated press-fit plate (S1, Figs. 1 and 3)
- Grade 5 titanium printed on a TRUMPF TruPrint 2000 (S1)
- 18.4 mm long, 11.3 mm from crest to plate edge, 17 holes at 1.6 mm (S1 Fig. 1A, scaled)

## Still guessed

- the cap's width and cross-section (the crest is surely rounded and the articular face curved)
- the cap's concave bone surface
- where the plate sits across the cap
- the embossed side letters (left off)
- **Plausible, not from evidence:** a 2.0 mm wide, square-edged cap (Fig. 1D's proportions)
- **Plausible, not from evidence:** the cap's rim under the plate drawn 4.0 mm below the crest, as at its ends
- **Plausible, not from evidence:** a flat bone surface for the cap (S1: concave, fitted to the femur)
- **Plausible, not from evidence:** plate 0.75 mm thick and centered under the cap

## Model and FT-1

- Bounding box 18.5 × 11.3 × 2.0 mm, volume 0.2 cm³ (None g in Ti-6Al-4V (Grade 5) by handbook density; 0.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 4.16 (up axis z, height 2.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.93 (up axis z, height 2.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.12 (up axis z, height 2.0 mm)
- Fine features: smallest channel/hole 0.7 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole implant, 18.4 x 11.3 x 2.0 mm, lying on its side on D25 or T3

## Printing it on FT-1

The whole implant is 18.4 x 11.3 x 2.0 mm and fits D25 lying on its side. Its 0.75 mm perforated plate with 0.7 mm
holes on a 1.6 mm pitch tests FT-1's thin walls and small holes together; S1's plate ranges from 0.5 to 1 mm with dog
size, so printing three plate thicknesses would bracket FT-1's limit on a real implant shape.
