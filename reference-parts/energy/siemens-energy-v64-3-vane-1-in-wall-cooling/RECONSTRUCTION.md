# Siemens Energy V64.3 stage-1 vane with printed in-wall cooling: reconstruction

First-stage stator vane (nozzle guide vane) of Siemens Energy's V64.3 (about 65 MW) gas turbine. A printed wall holds small cooling channels inside it ('in-wall cooling'), which Siemens says cuts the cooling air by 25 %; the part has been in service since 2021 (S1).

Catalog row `siemens-energy-v64-3-vane-1-in-wall-cooling` in [`../catalog.md`](../catalog.md). Process AM (technology not stated; LPBF est.), material Ni-based (alloy not stated). **Fidelity D**: S1 states the in-wall cooling design, 25 % less cooling air and service since 2021 but no dimension or figure; the airfoil, platforms and channel layout are typical for a ~65 MW class first vane.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-energy-v64-3-vane-1-in-wall-cooling.step`](siemens-energy-v64-3-vane-1-in-wall-cooling.step), [`siemens-energy-v64-3-vane-1-in-wall-cooling.stl`](siemens-energy-v64-3-vane-1-in-wall-cooling.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additively Manufactured Turbine Vane 1 with In-Wall Cooling Design](https://events.sme.org/event/rapid-tct-2025/planning/UGxhbm5pbmdfODgyOTM3) (Siemens Energy, RAPID + TCT 2025 session page (SME), 2025) | copyrighted, cited only | V64.3 vane 1 printed with in-wall cooling; 25 % less cooling air; in service since 2021 (catalog row; abstract only) |
| S2 | [Edison literature search: industrial and power-generation gas turbines](../edison/gas-turbines-power/answer.md) (this repository, edison/gas-turbines-power/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the design idea, the air saving and the service date; no dimensions are public.
2. A cambered airfoil (78 mm chord, 95 mm span, 70 deg turning) with a 3.4 mm wall, a hollow core, and two rows of
   ten 1 mm channels at mid-wall, platforms at both ends; every size is plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `span` | 95 mm | est.: stage-1 vane of a ~65 MW class machine (V64.3A) | +-30 % |
| `chord` | 78 mm | est. | +-30 % |
| `turning` | 70 deg | est.: typical first-stage nozzle | +-10 |
| `tmax` | 0.28 - | est. | +-0.06 |
| `te_thk` | 1.5 mm | est. | +-0.5 |
| `wall` | 3.4 mm | plausible: wall thick enough to hold in-wall channels | +-1 |
| `channel` | 1 mm | plausible: in-wall cooling channel diameter | unknown |
| `platform` | 5 mm | plausible | +-2 |
| `channels_per_side` | 10 count | plausible | +-4 |

## What the evidence pins down

- first-stage vane of the V64.3 gas turbine with additively manufactured in-wall cooling (S1)
- uses 25 % less cooling air; in service since 2021 (S1)

## Still guessed

- all dimensions
- the channel layout
- process
- alloy
- **Plausible, not from evidence:** 95 mm span, 78 mm chord, 70 deg turning, 3.4 mm wall
- **Plausible, not from evidence:** twenty 1 mm channels in the wall mid-thickness with cross-hole exits into the core
- **Plausible, not from evidence:** plain rectangular platforms; open core (a cover or insert would close it)
- **Plausible, not from evidence:** alloy

## Model and FT-1

- Bounding box 94.0 × 62.0 × 105.0 mm, volume 108.9 cm³ (892.7 g in Ni-based (alloy not stated) by handbook density; 290.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.242x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.177 (up axis y, height 62.03 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.242 (up axis y, height 62.03 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.16 (up axis x, height 94.0 mm)
- Fine features: smallest wall 0.29 mm at 0.242 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.242 mm at 0.242 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm span slice of the airfoil at mid-span, full size (78 x 35 mm): the 3.4 mm wall with its twenty 1 mm channels, on the T3 plate

## Printing it on FT-1

The vane is 105 mm tall with platforms; print the 11 mm mid-span slice at full size on the T3 plate. The 1 mm
channels are near FT-1's hole limit and the 1.2 mm ligaments at the channels are above its wall limit.
