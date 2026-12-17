# SLM Ti-6Al-4V pin-retained implant abutment (novel AM abutment, in-vitro test on Straumann analogs): reconstruction

A temporary abutment that screws onto a dental implant and carries titanium pins that retain a provisional prosthesis. S1 printed it in one piece (pins withstood 364 N, against 62 N for welded pins).

Catalog row `slm-ti6al4v-pin-retained-implant-abutment-kalman-2021` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material Ti-6Al-4V. **Fidelity D**: S1 states the comparator's 6 mm x 1.5 mm cap and the 0.60 mm pin diameter; the AM abutment's own size, pin count, pin length, connection and screw channel are not given. Those are estimated, so most of the geometry is plausible rather than measured.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`slm-ti6al4v-pin-retained-implant-abutment-kalman-2021.step`](slm-ti6al4v-pin-retained-implant-abutment-kalman-2021.step), [`slm-ti6al4v-pin-retained-implant-abutment-kalman-2021.stl`](slm-ti6al4v-pin-retained-implant-abutment-kalman-2021.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [In vitro assessment of a novel additive manufactured titanium implant abutment (J Clin Exp Dent 13(2):e99-e103)](https://doi.org/10.4317/jced.57389) (Kalman L, 2021-02-01) | CC BY | Methods: the conventional abutment is a 6 mm diameter x 1.5 mm high Straumann regular neck closure cap with 0.60 mm titanium dentine pins welded on; the AM abutment (dental-grade Ti-6Al-4V, SLM, tapped, heat treated, bead blasted) carries pins as well; seated at 25 Ncm on a Straumann analog; pin failure load 364 N (AM) and torque 49.9 Ncm. Fig. 1 photos (not used for scaling here) |
| S2 | [Straumann Bone Level / Standard Plus regular neck implant (public product literature)](https://www.straumann.com) (Institut Straumann AG, n.d.) | copyrighted, cited only | regular neck platform class: 4.8 mm outer platform; used for the connection stub (est.) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the comparator's 6 mm x 1.5 mm closure cap and 0.60 mm pins; the AM part is drawn on that envelope.
2. A regular-neck connection stub (4.8 mm, est.), a 2 mm screw channel (est.) and four 3 mm pins (est.) complete it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `cap_dia` | 6 mm | S1 Methods (stated, comparator): 6 mm closure cap diameter; the AM abutment is assumed to share it | +-0.5 mm |
| `cap_h` | 1.5 mm | S1 Methods (stated, comparator): 1.5 mm high cap | +-0.3 mm |
| `pin_dia` | 0.6 mm | S1 Methods (stated): 0.60 mm titanium pins | +-0.05 mm |
| `pin_len` | 3 mm | est.: pins stand about 3 mm above the cap to retain a prosthesis | +-1 mm |
| `n_pins` | 4 - | est.: S1 Fig. 1 shows several pins; count not stated | +-2 |
| `pin_circle` | 4.2 mm | est.: pin circle diameter inside the 6 mm cap edge | +-0.6 mm |
| `stub_dia` | 4.8 mm | S2 (regular neck platform class, est. for the connection) | +-0.3 mm |
| `stub_h` | 2 mm | est.: internal-connection stub below the cap | +-0.5 mm |
| `screw_hole` | 2 mm | est.: screw channel through the abutment (torqued to 25 Ncm onto the analog) | +-0.3 mm |

## What the evidence pins down

- 6 mm x 1.5 mm cap envelope and 0.60 mm pins (S1, comparator)
- Ti-6Al-4V by SLM, tapped, heat treated and bead blasted (S1)

## Still guessed

- the connection (hex or conical) and the thread
- pin count, length and layout
- whether the AM version's pins are printed solid with the cap
- **Plausible, not from evidence:** the 4.8 mm connection stub and 2 mm screw channel
- **Plausible, not from evidence:** four pins on a 4.2 mm circle, 3 mm tall
- **Plausible, not from evidence:** cap edge chamfer

## Model and FT-1

- Bounding box 6.0 × 6.0 × 6.5 mm, volume 0.1 cm³ (0.3 g in Ti-6Al-4V by handbook density; 0.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.83 (up axis y, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 2.5 (up axis y, height 6.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 2.5 (up axis y, height 6.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole abutment at full size, about 6 x 6 x 6.5 mm

## Printing it on FT-1

At about 6 x 6 x 6.5 mm the whole abutment prints at full size on FT-1, pins up on the D25 sleeve. The 0.60 mm pins
are near FT-1's wall limit (0.40 mm) and may need a 1.5x scaled copy; the 2 mm channel is fine.
