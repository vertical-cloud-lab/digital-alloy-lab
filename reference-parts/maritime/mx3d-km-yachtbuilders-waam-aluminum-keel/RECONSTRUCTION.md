# WAAM aluminum keel fin with integral ribs and beams (KM Yachtbuilders, MX3D): reconstruction

The keel fin of a sailing yacht, which carries the righting moment; a printed hollow, ribbed fin avoids many welded joints (S1).

Catalog row `mx3d-km-yachtbuilders-waam-aluminum-keel` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), material Al 5183. **Fidelity D**: S1 gives the length (4 m), the mass (180 kg) and the integral ribs and beams; the fin section, chords and skin are drawn as a typical tapered keel fin.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `mx3d-km-yachtbuilders-waam-aluminum-keel.step` and `mx3d-km-yachtbuilders-waam-aluminum-keel.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Review of additive manufacturing in marine and offshore applications (Metals 16:596)](https://doi.org/10.3390/met16060596) (MDPI Metals, 2026-05) | CC BY 4.0 | MX3D WAAM aluminum keel, 4 m, 180 kg, integral ribs and beams in place of welded joints |
| S2 | [Edison Scientific search summary (this repo)](edison/commercial-offshore-class/answer.md) (Edison Scientific, 2026-12-17) | search summary (this repo) | table row on the keel |
| S3 | [Airfoil NACA 0012 section (open standard definition)](https://ntrs.nasa.gov/citations/19930091108) (NACA, 1933) | US-gov public domain | symmetric section thickness distribution, used for the fin section |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A ruled loft of two NACA 0012 sections (root chord 900 mm, tip 500 mm) over 4,000 mm, an inner loft cut as a void leaving a skin, nine ribs and two spar webs left inside. S1 does not give a section; the skin thickness was fitted to 180 kg. The STL is tessellated coarsely (4 m part).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `span` | 4000 mm | S1 text: 4 m long (read as the fin's length along its span) | stated |
| `mass` | 180 kg | S1 text: 180 kg | stated |
| `chord_root` | 900 mm | est.: root chord about 0.22 of the span, a usual keel fin | +-30 % |
| `chord_tip` | 500 mm | est.: tip chord | +-30 % |
| `tc` | 0.12 ratio | S3: NACA 0012 thickness ratio (assumed section) | +-0.03 |
| `skin` | 11 mm | est.: skin thickness fitted so the model's mass comes near 180 kg (the aluminum alloy is a guess, 5183 class) | +-40 % |
| `rib_t` | 10 mm | est.: rib thickness | +-40 % |
| `n_rib` | 9 count | est.: ribs along the span | +-3 |
| `web_t` | 12 mm | est.: two spar webs at 30 % and 65 % of the chord | +-40 % |

## What the evidence pins down

- 4 m long, 180 kg, WAAM aluminum, integral ribs and beams replacing a welded assembly, KM Yachtbuilders and MX3D (S1)

## Still guessed

- chord, taper, thickness
- rib and beam layout
- alloy
- whether a bulb or a mounting flange is part of the printed piece
- **Plausible, not from evidence:** tapered symmetric NACA 0012 fin, 900 mm root chord and 500 mm tip
- **Plausible, not from evidence:** hollow skin of 11 mm fitted to the 180 kg mass with 9 ribs and 2 spar webs
- **Plausible, not from evidence:** Al 5183-class alloy (S1: grade not published)

## Model and FT-1

- Bounding box 900.0 × 108.0 × 4000.0 mm, volume 55213.7 cm³ (146868.3 g in Al 5183 by handbook density; 147420.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.027x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.027 (up axis y, height 107.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0089 (up axis x, height 900.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0052 (up axis x, height 900.0 mm)
- Fine features: smallest wall 0.27 mm at 0.027 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm span slice through a rib and skin (the chord is 700 mm: too wide); print a 45 x 12 x 11 mm skin-and-rib coupon cut at the maximum thickness on T3

## Printing it on FT-1

At 4 m the fin is far beyond FT-1; print a 0.05x model on T3 (about 180 mm long: too long: 0.025x gives 100 mm) or a coupon of the skin-rib junction to test aluminum deposition.

## Notes

S1 says '4 m long'; whether that is the span or the chord length of a long fin is not stated; span is assumed.
