# SLM Ti-6Al-4V pin-retained implant abutment (novel AM abutment, in-vitro test on Straumann analogs): reconstruction

A temporary abutment that screws into a dental implant and carries three titanium pins that retain a provisional crown. S1 printed it in one piece: its pins held 364 N against 62 N for pins laser-welded to a closure cap, and it cost about a seventeenth as much to make.

Catalog row `slm-ti6al4v-pin-retained-implant-abutment-kalman-2021` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material Ti-6Al-4V. **Fidelity D**: S1 states the three pins, the welded comparator's 6 mm x 1.5 mm cap and 0.60 mm pins, and shows the printed abutment in one photo (Fig. 1B) and a diagram. The printed part's own sizes are not stated; they are read from the photo taking its top as the comparator's 6 mm, which is an assumption, so the pin, flare and stem sizes stay estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`slm-ti6al4v-pin-retained-implant-abutment-kalman-2021.step`](slm-ti6al4v-pin-retained-implant-abutment-kalman-2021.step), [`slm-ti6al4v-pin-retained-implant-abutment-kalman-2021.stl`](slm-ti6al4v-pin-retained-implant-abutment-kalman-2021.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [In vitro assessment of a novel additive manufactured titanium implant abutment (J Clin Exp Dent 13(2):e99-e103)](https://doi.org/10.4317/jced.57389) (Kalman L, 2021-02-01) | CC BY | Methods: the conventional abutment is a 6 mm diameter x 1.5 mm high Straumann regular neck closure cap with 0.60 mm titanium dentine pins welded on; the novel abutment has three pin projections that retain the temporary crown; the AM abutment is dental-grade Ti-6Al-4V by SLM, thread-tapped, heat treated and bead blasted; the torque wrench sits in a receptacle on the abutment. Results: AM pins failed at 364 N on average (welded pins 62.5 N); torque 49.9 Ncm. Fig. 1B photo of the printed abutment; Fig. 2 test diagrams (read 2026-12-18 from PMC's open-access copy) |
| S2 | [Straumann Bone Level / Standard Plus regular neck implant (public product literature)](https://www.straumann.com) (Institut Straumann AG, n.d.) | copyrighted, cited only | regular neck platform class; used for the size of the threaded stem (est.) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states three pins and gives the welded comparator's 6 mm x 1.5 mm closure cap and 0.60 mm pins.
2. S1 Fig. 1B (the printed abutment) scaled with its top taken as 6 mm gives pins about 1.0 mm thick and 5.5-6 mm
   tall at the rim, a flare narrowing to about 3 mm, and a threaded stem about 2 mm across (est.); Fig. 2 draws the
   body as a funnel.
3. The stem's thread is not modeled; a 1.25 mm hex stands in for the wrench receptacle (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `n_pins` | 3 - | S1 Methods (stated): three pin projections retain the temporary crown | exact |
| `top_dia` | 6 mm | S1 Methods (stated for the welded comparator's closure cap); taken as the printed abutment's top and used as the scale for Fig. 1B | +-0.5 mm |
| `funnel_h` | 2 mm | est. from S1 Fig. 1B (scaled against the 6 mm top) and the funnel of Fig. 2; the comparator's cap is 1.5 mm high | +-0.5 mm |
| `funnel_bottom` | 3 mm | est. from S1 Fig. 1B: the flare narrows to about half the top | +-0.5 mm |
| `pin_dia` | 1 mm | est. from S1 Fig. 1B (about 45 px against a 262 px top); the welded comparator's pins are 0.60 mm (stated) | +-0.3 mm |
| `pin_len` | 5.5 mm | est. from S1 Fig. 1B: the side pins stand about 5.5-6 mm above the rim | +-1 mm |
| `pin_circle` | 4.8 mm | est. from S1 Fig. 1B: pins at the rim, 120 deg apart | +-0.6 mm |
| `stem_dia` | 2 mm | est.: the printed and tapped thread that screws into the implant (S1 Fig. 1B shows a thread about a third of the top's width; M2-class, S2) | +-0.3 mm |
| `stem_len` | 4.5 mm | est. from S1 Fig. 1B | +-1 mm |
| `socket` | 1.25 mm | est.: hex receptacle for the torque wrench (S1 mentions the receptacle; its form is not given) | +-0.3 mm |

## What the evidence pins down

- three pins (S1)
- Ti-6Al-4V by SLM, then thread tapping, heat treatment and bead blasting (S1)
- the layout: a flared top on a threaded stem, pins standing at the rim (S1 Fig. 1B, Fig. 2)

## Still guessed

- all sizes of the printed part
- the thread and the receptacle form
- **Plausible, not from evidence:** the 6 mm top (the comparator's size)
- **Plausible, not from evidence:** the funnel height and the 2 mm stem
- **Plausible, not from evidence:** 1.0 mm pins 5.5 mm tall at the rim
- **Plausible, not from evidence:** the hex receptacle

## Model and FT-1

- Bounding box 6.0 × 6.0 × 12.4 mm, volume 0.1 cm³ (0.3 g in Ti-6Al-4V by handbook density; 0.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.83 (up axis y, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 2.5 (up axis y, height 6.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.62 (up axis y, height 6.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole abutment at full size, about 6 x 6 x 12.5 mm, pins up

## Printing it on FT-1

At about 6 x 6 x 12.5 mm the whole abutment prints at full size on FT-1, pins up on the D25 sleeve (12.5 mm of its
15 mm height). The 1.0 mm pins are above FT-1's wall limit; the 2 mm stem would be printed oversize and thread-cut, as
S1 did.
