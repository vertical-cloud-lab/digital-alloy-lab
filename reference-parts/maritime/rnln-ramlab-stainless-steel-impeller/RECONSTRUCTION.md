# Stainless-steel impeller by wire-arc DED for the Royal Netherlands Navy (RAMLAB): reconstruction

Impeller of a pump aboard a naval ship; availability of such spare parts is RAMLAB's military use of WAAM (S1, S2).

Catalog row `rnln-ramlab-stainless-steel-impeller` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), stainless steel (RAMLAB's process, our estimate), material 316L. **Fidelity D**: S1 is one sentence naming the part and the alloy family; no image or dimension, so a 360 mm closed centrifugal impeller is drawn from typical proportions.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `rnln-ramlab-stainless-steel-impeller.step` and `rnln-ramlab-stainless-steel-impeller.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Improving the operational readiness of ships](https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles/articles/improving-the-operational-readiness-of-ships.html) (Formnext (fonmag), Mesago, 2024-02-18) | copyrighted, cited only | RAMLAB printed a stainless-steel impeller for the Royal Netherlands Navy; one sentence, no dimensions or image |
| S2 | [Building the case for additive manufacturing](https://new.abb.com/news/detail/61151/building-the-case-for-additive-manufacturing) (ABB, 2020-04-28) | copyrighted, cited only | RAMLAB serves military customers; client list confidential |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

closed_impeller from the shared library: 360 mm outlet, 36 mm outlet width, 170 mm eye, six backward-curved 7 mm blades, a 10 mm back disc and 8 mm shroud, 48 mm bore. Typical for a ship service pump; no source dimension.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D2` | 360 mm | est.: outlet diameter of a pump impeller for a ship service pump | +-40 % |
| `b2` | 36 mm | est.: outlet width, 0.1 D2 | +-30 % |
| `eye_d` | 170 mm | est.: eye diameter | +-25 % |
| `hub_d` | 90 mm | est.: hub diameter | +-25 % |
| `bore` | 48 mm | est.: shaft bore | +-12 mm |
| `blades` | 6 count | est.: six backward-curved blades | +-1 |
| `blade_t` | 7 mm | est.: blade thickness (as-printed WAAM walls are thicker than cast) | +-3 mm |
| `back_t` | 10 mm | est.: back disc | +-4 mm |
| `shroud_t` | 8 mm | est.: front shroud | +-3 mm |

## What the evidence pins down

- an impeller in stainless steel printed by RAMLAB for the Royal Netherlands Navy (S1)

## Still guessed

- everything about its size, type and the alloy grade
- **Plausible, not from evidence:** every dimension and the impeller type (closed or open centrifugal; S1 does not say)
- **Plausible, not from evidence:** 316L for 'stainless steel'
- **Plausible, not from evidence:** six backward-curved blades

## Model and FT-1

- Bounding box 360.0 × 360.0 × 82.8 mm, volume 2433.0 cm³ (19342.4 g in 316L by handbook density; 6496.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.131x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.131 (up axis z, height 82.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0994 (up axis z, height 82.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0578 (up axis z, height 82.8 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slice through the back disc and two blades (about 100 x 45 mm) fits T3

## Printing it on FT-1

360 mm across and about 70 mm tall: too big for FT-1. At about 0.13x the whole impeller fits T3, too small for the blades; print a full-size slice of the disc and two blades on T3 instead.

## Notes

Only one sentence documents this part; the type (closed or open) is a guess.
