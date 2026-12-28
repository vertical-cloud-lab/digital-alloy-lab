# GE Catalyst fuel heater, exhaust case and C-sump (three envelopes): reconstruction

Three of the Catalyst turboprop's additive parts: the exhaust case (hot-gas flowpath and load path), the C-sump (bearing oil cavity) and the fuel heater (S1, S2); the Catalyst has 12 additive parts replacing 855.

Catalog row `ge-catalyst-fuel-heater-exhaust-case-c-sump` in [`../catalog.md`](../catalog.md). Process LPBF, material not named (titanium and steel in the engine's printed set). **Fidelity D**: the press names the three parts and nothing about their size or shape; each is a plausible type-shape: a strutted exhaust case, a cup sump with a flange and a block heater with parallel fuel passages.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-catalyst-fuel-heater-exhaust-case-c-sump.step`](ge-catalyst-fuel-heater-exhaust-case-c-sump.step), [`ge-catalyst-fuel-heater-exhaust-case-c-sump.stl`](ge-catalyst-fuel-heater-exhaust-case-c-sump.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A flying start: GE Aerospace's additive manufacturing journey](https://www.tctmagazine.com/ge-aerospace-additive-manufacturing-journey/) (TCT Magazine, 2023) | copyrighted, cited only | the Catalyst's printed parts include a fuel heater, an exhaust case and a C-sump; no dimensions |
| S2 | [Catalyst engine certification testing about to begin](https://www.geaerospace.com/press-release/business-general-aviation/catalysttm-engine-certification-testing-about-begin) (GE Aerospace, 2018-05-28) | copyrighted, cited only | 12 additive parts replace 855 conventionally made parts; 850 shp class turboprop |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No dimensions are public. Three stand-in solids are drawn side by side: a hub-and-strut exhaust case, a cup sump and a block heater with 2 mm fuel passages and 0.8 mm walls (grade D).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `case_od` | 300 mm | est.: Catalyst (about 850 shp) turbine exhaust, a few hundred mm across | +-80 mm |
| `case_wall` | 2.5 mm | est.: plausible for this part type, not published | +-1 mm |
| `case_len` | 90 mm | est.: plausible for this part type, not published | +-30 mm |
| `hub_od` | 120 mm | est.: plausible for this part type, not published | +-40 mm |
| `hub_wall` | 3 mm | est.: plausible for this part type, not published | +-1 mm |
| `strut_n` | 6 count | est.: plausible for this part type, not published | +-2 |
| `strut_chord` | 40 mm | est.: plausible for this part type, not published | unknown |
| `strut_thk` | 10 mm | est.: plausible for this part type, not published | unknown |
| `sump_od` | 100 mm | est.: plausible for this part type, not published | +-30 mm |
| `sump_len` | 70 mm | est.: plausible for this part type, not published | +-25 mm |
| `sump_wall` | 2.5 mm | est.: plausible for this part type, not published | unknown |
| `heater_l` | 110 mm | est.: plausible for this part type, not published | +-40 mm |
| `heater_w` | 60 mm | est.: plausible for this part type, not published | +-20 mm |
| `heater_h` | 40 mm | est.: plausible for this part type, not published | +-15 mm |
| `heater_ch` | 2 mm | est.: plausible for this part type, not published | unknown |
| `heater_wall` | 0.8 mm | est.: plausible for this part type, not published | unknown |

## What the evidence pins down

- the engine uses a printed fuel heater, an exhaust case and a C-sump

## Still guessed

- every dimension, alloy, strut count, passage layout
- **Plausible, not from evidence:** 300 mm strutted exhaust case with six struts
- **Plausible, not from evidence:** 100 mm cup sump
- **Plausible, not from evidence:** 110 x 60 x 40 mm heater block with parallel passages
- **Plausible, not from evidence:** every dimension; the three are placed side by side only for display

## Model and FT-1

- Bounding box 436.6 × 390.0 × 93.1 mm, volume 700.1 cm³ (None g in not named (titanium and steel in the engine's printed set) by handbook density; 1869.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.119x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.119 (up axis z, height 92.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0784 (up axis z, height 92.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0456 (up axis z, height 92.5 mm)
- Fine features: smallest wall 0.0951 mm at 0.119 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.238 mm at 0.119 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 40 x 40 x 10 mm slice of the heater block (2 mm passages, 0.8 mm walls) at full size on T3

## Printing it on FT-1

The three stand-ins are about 450 mm apart across the display layout; print them one at a time. The case needs 0.12x or less. At full size, print a 40 x 40 x 10 mm heater coupon on T3 (2.0 mm passages and 0.8 mm walls) and a 3 mm sump wall sector with its flange.
