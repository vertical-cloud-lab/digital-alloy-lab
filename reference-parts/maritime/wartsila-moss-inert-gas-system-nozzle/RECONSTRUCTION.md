# Nozzle with cap for an inert gas system (Wartsila Moss, LPBF): reconstruction

Gas-distributing nozzle in the inert gas system used on tankers to blanket cargo tanks with low-oxygen gas (S1).

Catalog row `wartsila-moss-inert-gas-system-nozzle` in [`../catalog.md`](../catalog.md). Process LPBF (selective laser melting), material 316L. **Fidelity D**: DNV shows the nozzle and its cap in product images and states one dimension (a 0.375 mm ridge); no overall size is given, so the nozzle is drawn at a typical gas-nozzle size.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `wartsila-moss-inert-gas-system-nozzle.step` and `wartsila-moss-inert-gas-system-nozzle.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Testing the potential of additive manufacturing](https://dnv.com/expert-story/maritime-impact/testing-the-potential-of-additive-manufacturing) (DNV, 2019-06-04) | copyrighted, cited only | images of the AM nozzle ('fuel nozzle' alt text) and a nozzle-and-cap assembly; LPBF stainless steel; a 0.375 mm ridge halfway up the build |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A threaded stem, hex and head with a through bore, closed by a cap with a cavity and eight radial orifices. The shape is generic; the DNV images were not scaled and the only stated dimension is the 0.375 mm ridge, which is a print artifact, not drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `stem_d` | 24 mm | est.: threaded stem (M24 class) of a gas nozzle; no dimension published | +-40 % |
| `stem_l` | 40 mm | est.: stem length | +-40 % |
| `hex_af` | 36 mm | est.: hex across flats | +-40 % |
| `hex_h` | 14 mm | est.: hex height | +-40 % |
| `bore` | 10 mm | est.: central gas passage | +-40 % |
| `head_d` | 32 mm | est.: nozzle head diameter under the cap | +-40 % |
| `head_h` | 24 mm | est.: head height | +-40 % |
| `cap_d` | 40 mm | est.: cap outer diameter | +-40 % |
| `cap_h` | 28 mm | est.: cap height | +-40 % |
| `cap_wall` | 4 mm | est.: cap wall | +-40 % |
| `n_orif` | 8 count | est.: radial orifices in the cap | +-3 |
| `orif_d` | 2.5 mm | est.: orifice diameter | +-40 % |
| `ridge` | 0.375 mm | S1 text: ridge of 0.375 mm about halfway up the build (a print-quality finding; not drawn) | stated |

## What the evidence pins down

- LPBF stainless steel nozzle with a separate cap, for a vital component of an inert gas system, made by Wartsila Moss with DNV (S1)

## Still guessed

- every dimension
- orifice pattern
- whether the cap is printed on the nozzle or fitted
- **Plausible, not from evidence:** threaded stem, hex, head and a capped swirl head with eight radial orifices
- **Plausible, not from evidence:** all diameters
- **Plausible, not from evidence:** 316L as the alloy (S1: stainless steel)

## Model and FT-1

- Bounding box 41.6 × 40.0 × 86.0 mm, volume 64.3 cm³ (511.0 g in 316L by handbook density; 171.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.375x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.275 (up axis y, height 40.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.375 (up axis y, height 40.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.231 (up axis x, height 41.57 mm)
- Fine features: none flagged
- Full-size section that fits: the whole nozzle (40 mm across, about 90 mm tall) is too tall for FT-1; print its upper 15 mm (cap and head) on D40, or the whole at 0.15x

## Printing it on FT-1

Print the cap-and-head half (about 40 mm across, 15 mm tall) full size on D40: it tests the 2.5 mm orifices and 4 mm walls.

## Notes

DNV's alt text calls it a fuel nozzle; the article calls it a component of an inert gas system.
