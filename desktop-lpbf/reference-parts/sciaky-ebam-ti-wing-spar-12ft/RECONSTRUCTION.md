# Sciaky EBAM titanium wing spar (3.7 m): reconstruction

Titanium wing spar claimed by Sciaky as a demonstration of electron-beam additive manufacturing at 12 ft; no flight or certification record found (S1).

Catalog row `sciaky-ebam-ti-wing-spar-12ft` in [`../catalog.md`](../catalog.md). Process DED-wire-EB (EBAM), material Titanium (Ti-6Al-4V assumed). **Fidelity D**: only the 12 ft length claim is available (S1, from a search summary); the spar section is a plausible I-beam with stiffener ribs.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`sciaky-ebam-ti-wing-spar-12ft.step`](sciaky-ebam-ti-wing-spar-12ft.step), [`sciaky-ebam-ti-wing-spar-12ft.stl`](sciaky-ebam-ti-wing-spar-12ft.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Sciaky to deliver large industrial-scale metal 3D printer to Airbus](https://www.qualitymag.com/articles/93730-sciaky-to-deliver-large-industrial-scale-metal-3d-printer-to-airbus) (Quality Magazine, 2016) | copyrighted, cited only | claim of a 12 ft titanium spar (via search summary) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the length is available. An I-section spar at 3.7 m with stiffener ribs; low confidence, an envelope.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 3700 mm | S1 (stated 12 ft) | +-100 mm |
| `web_h` | 300 mm | est. | +-100 mm |
| `web_t` | 8 mm | est. | +-4 mm |
| `flange_w` | 140 mm | est. | +-50 mm |
| `flange_t` | 14 mm | est. | +-6 mm |
| `rib_pitch` | 250 mm | est. | +-100 mm |
| `rib_t` | 8 mm | est. | +-4 mm |
| `rib_h` | 80 mm | est. | +-30 mm |

## What the evidence pins down

- 12 ft (3.7 m) length

## Still guessed

- cross-section, ribs, taper, whether it is a real part
- **Plausible, not from evidence:** 300 mm web, 140 mm flanges, ribs every 250 mm

## Model and FT-1

- Bounding box 3700.0 × 140.0 × 300.0 mm, volume 23630.4 cm³ (None g in Titanium (Ti-6Al-4V assumed) by handbook density; 63093.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.031x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.031 (up axis z, height 300.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0097 (up axis z, height 300.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0056 (up axis z, height 300.0 mm)
- Fine features: smallest wall 0.248 mm at 0.031 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0 mm at 0.031 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 1:6 scale 100 mm slice of the spar section on the T3 plate

## Printing it on FT-1

3.7 m: impossible on FT-1. EBAM is also not LPBF. Print a **1:6 scale 100 mm length** (50 mm web, 23 mm flanges, 1.3 mm web) on T3 only as a shape check.
