# Siemens SGT-800 AM Vane 2 (second-stage vane, LPBF, cantilevered, in-wall cooling channels): reconstruction

Second-stage turbine guide vane of the Siemens Energy SGT-800 (43 MW at its 1997 launch, up to 62 MW today, S1), held by a console at its outer platform only. Redesigned for LPBF with in-wall cooling channels it ran about 70 C cooler on average than the cast vane (S1, S2).

Catalog row `siemens-sgt-800-am-vane-2` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M400-4), material Ni-based (alloy not stated). **Fidelity D**: Lindbaeck et al. (S1) publish the process and the temperature result (about 70 C lower average metal temperature) and Navrotsky et al. (S2) that the vane is attached by a console at the outer platform, but no dimension; every size and the channel layout are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-sgt-800-am-vane-2.step`](siemens-sgt-800-am-vane-2.step), [`siemens-sgt-800-am-vane-2.stl`](siemens-sgt-800-am-vane-2.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Development and validation under engine operation environment of additively manufactured hot turbine parts (Lindbaeck, Frankolin, Tuneskog, Karlsson, Wang)](https://doi.org/10.1115/gt2023-103771) (Siemens Energy, ASME Turbo Expo GT2023-103771, 2023) | copyrighted, cited only | AM vane 2: about 70 C lower average metal temperature than the cast vane (no significant cooling-air saving); cut-ups shown for vane 2; read in full from the Chalmers research repository copy (research.chalmers.se/en/publication/538796): the cast aerodynamic shape was kept and only the cooling changed, the impingement plate giving way to in-wall channels whose pitch and size were set locally; built on EOS M400-4 machines; checked by cold flow, hot-air thermography, water test, cut-ups and test bars; thermo-crystal test at full load in the SGT-800 test rig at Finspang in June 2021 (three AM vane 1, four AM HS1 and three AM vane 2, 1,342 crystals in all); long-term validation in a customer engine planned; no dimension, drawing, scale, alloy or mass is given |
| S2 | [Gas turbines performance improvement enabled by additive manufacturing (Navrotsky et al.)](https://doi.org/10.1051/e3sconf/202566301011) (Siemens Energy, E3S Web of Conferences 663, 01011 (IGTC 2025), 2025) | CC BY 4.0 | the SGT-800 second-stage vane is attached by a console at the outer platform only, so aerodynamic loads raise its stress (pp. 7-9, as cited in the Edison answer) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the process (LPBF on an EOS M400-4), the full-load engine validation and the result: about 70 C lower
   average metal temperature. S2 gives the console attachment at the outer platform. No dimensions are published.
2. Sizes are estimates for a ~50 MW engine's second vane: 96 mm span, 68 mm chord, 34 vanes on a 370 mm radius.
3. The section is a circular-arc camber (62 deg turning) with a NACA-like thickness; 34 channels of 1.1 mm sit 1.8 mm
   below the surface and open at the free inner tip; a cavity feeds 10 trailing-edge slots.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `span` | 96 mm | est.: second vane of a ~50 MW engine, taller than the first (S1 gives no size) | +-30 % |
| `chord` | 68 mm | est. | +-30 % |
| `turning` | 62 deg | est.: typical turbine nozzle, axial inflow | +-10 deg |
| `tmax` | 0.26 - | est. | +-0.05 |
| `te_thk` | 1.5 mm | est.: cooled trailing edge | +-0.5 |
| `vane_count` | 34 count | est.: not published | +-6 |
| `mean_radius` | 370 mm | est. | +-60 |
| `platform_t` | 5 mm | est. | +-2 |
| `hook_h` | 8 mm | est. | +-3 |
| `channel_count` | 34 count | plausible: in-wall channels near the hot surface (S1, concept only) | +-10 |
| `channel_dia` | 1.1 mm | plausible | unknown |
| `channel_depth` | 1.8 mm | plausible: channels close to the hot-gas surface (S1) | unknown |
| `cavity_wall` | 3.2 mm | est. | +-1 |
| `te_exits` | 10 count | plausible | +-4 |

## What the evidence pins down

- AM redesign of the SGT-800 second-stage vane, LPBF on an EOS M400-4, about 70 C lower average metal temperature than the cast vane (S1)
- console attachment at the outer platform only, with higher stress from aerodynamic loads (S2)
- validated at full load in an engine; customer-engine implementation planned (S1)

## Still guessed

- every dimension
- the channel layout
- the alloy
- the inner tip and seal
- **Plausible, not from evidence:** all sizes (96 mm span, 68 mm chord, 34 vanes at 370 mm radius)
- **Plausible, not from evidence:** 34 channels of 1.1 mm, 1.8 mm under the surface, fed from the outer platform and opening at the free tip
- **Plausible, not from evidence:** a free inner end without a platform (the real vane may carry a small seal land)
- **Plausible, not from evidence:** alloy (not published)

## Model and FT-1

- Bounding box 69.1 × 68.4 × 108.0 mm, volume 69.9 cm³ (573.6 g in Ni-based (alloy not stated) by handbook density; 186.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.219x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.161 (up axis y, height 68.38 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.219 (up axis y, height 68.38 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.17 (up axis x, height 69.11 mm)
- Fine features: smallest wall 0.274 mm at 0.219 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.241 mm at 0.219 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm span slice of the airfoil (68 mm chord, cooling channels, cavity, TE slots) full size on the T3 plate

## Printing it on FT-1

The vane is beyond FT-1 whole. The useful print is a full-size 11 mm slice of the airfoil on the T3 plate (the
chord fits the 108 mm length): the channels leave under-millimeter walls near FT-1's resolution. Print with the
channels vertical so they stay round and can be cleared of powder.
