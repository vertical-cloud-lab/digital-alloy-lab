# Ramen Valves Ti-6Al-4V (Grade 5) control valve with a printed body, seawater service (EBM): reconstruction

Throttles seawater flow (cooling or ballast service) in a corrosion-resistant titanium body.

Catalog row `ramen-ti64-ebm-control-valve` in [`../catalog.md`](../catalog.md). Process EBM (electron beam melting) among the processes used, material Ti-6Al-4V. **Fidelity D**: S1 gives only the alloy, the process and the service (seawater); no dimension or photo, so the valve is a generic DN50 flanged globe control valve.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ramen-ti64-ebm-control-valve.step` and `ramen-ti64-ebm-control-valve.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Review of additive manufacturing in marine and offshore applications (Metals 16:596)](https://doi.org/10.3390/met16060596) (MDPI Metals, 2026-05) | CC BY 4.0 | Ramen Valves Grade 5 titanium control valves by EBM, for seawater resistance |
| S2 | [Edison Scientific search summary (this repo)](../edison/propulsors-pumps-valves/answer.md) (Edison Scientific, 2026-12-17) | search summary (this repo) | table row 13 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

`flanged_globe_valve_body()` from `_lib/marine_shapes.py` at NPS 2 (203 mm face to face, B16.10) with a 6 mm wall, plus a two-column yoke and an actuator plate. No published dimension; everything is typical of the valve class.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `nps` | 2 NPS | est.: NPS 2 (DN50), a usual size for seawater control valves; no size published | +-60 % |
| `ftf` | 203 mm | ASME B16.10 face-to-face, Class 150 flanged globe valve NPS 2 | +-10 % |
| `wall` | 6 mm | est.: titanium body wall, thinner than steel for the same pressure class | +-30 % |
| `yoke_h` | 150 mm | est.: yoke height above the bonnet flange | +-30 % |
| `col_d` | 18 mm | est.: yoke column diameter | +-30 % |
| `top_d` | 110 mm | est.: actuator mounting plate diameter | +-30 % |
| `stem_d` | 14 mm | est.: valve stem (not part of the printed body, drawn for context) | +-30 % |

## What the evidence pins down

- Grade 5 titanium control valves with printed bodies, EBM, for seawater resistance (S1)

## Still guessed

- size, type and flange class
- which parts are printed (body or also bonnet and trim)
- internal flow path
- **Plausible, not from evidence:** NPS 2 Class 150 flanged globe body
- **Plausible, not from evidence:** two-column yoke and actuator plate
- **Plausible, not from evidence:** wall thickness

## Model and FT-1

- Bounding box 203.0 × 152.4 × 333.2 mm, volume 1361.9 cm³ (6033.2 g in Ti-6Al-4V by handbook density; 3636.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0963x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0722 (up axis y, height 152.35 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0963 (up axis y, height 152.35 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0608 (up axis x, height 203.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slice through the body wall and one flange (about 80 mm wide at 0.6x) on T3, or the whole body at 0.09x on D40

## Printing it on FT-1

Print the half-section of the body at 0.09x on D40 for the form, or a flange-and-wall slice at 0.5x on T3 for Ti-6Al-4V wall testing.

## Notes

FT-1's laser powder bed is not EBM; the part is for the form and the thin Ti wall only.
