# Siemens SGT-800 AM Vane 1 (first-stage nozzle vane, LPBF, in-wall cooling channels): reconstruction

First-stage turbine guide vane (nozzle) of the Siemens Energy SGT-800 (43 MW at its 1997 launch, up to 62 MW today, S1): it turns the combustor gas onto the first rotor and sees the highest gas temperatures. Redesigned for LPBF with in-wall channels, it saved more than 20% cooling air and ran 56 C cooler on average than the cast vane (S1).

Catalog row `siemens-sgt-800-am-vane-1` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M400-4), material Ni-based (alloy not stated). **Fidelity D**: Lindbaeck et al. (S1) publish the concept (in-wall channels near the hot surface), the process and the results (more than 20% cooling air saved, 56 C lower metal temperature) but no dimension or drawing read for this model; the size, the section, the channel layout and the platforms are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-sgt-800-am-vane-1.step`](siemens-sgt-800-am-vane-1.step), [`siemens-sgt-800-am-vane-1.stl`](siemens-sgt-800-am-vane-1.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Development and validation under engine operation environment of additively manufactured hot turbine parts (Lindbaeck, Frankolin, Tuneskog, Karlsson, Wang)](https://doi.org/10.1115/gt2023-103771) (Siemens Energy, ASME Turbo Expo GT2023-103771, 2023) | copyrighted, cited only | AM vane 1: more than 20% less cooling air than the cast vane and a 56 C lower average metal temperature (the maximum about as much lower); read in full from the Chalmers research repository copy (research.chalmers.se/en/publication/538796): the cast aerodynamic shape was kept and only the cooling changed, the impingement plate giving way to in-wall channels whose pitch and size were set locally; built on EOS M400-4 machines; checked by cold flow, hot-air thermography, water test, cut-ups and test bars; thermo-crystal test at full load in the SGT-800 test rig at Finspang in June 2021 (three AM vane 1, four AM HS1 and three AM vane 2, 1,342 crystals in all); long-term validation in a customer engine planned; no dimension, drawing, scale, alloy or mass is given |
| S2 | [Gas turbines performance improvement enabled by additive manufacturing (Navrotsky et al.)](https://doi.org/10.1051/e3sconf/202566301011) (Siemens Energy, E3S Web of Conferences 663, 01011 (IGTC 2025), 2025) | CC BY 4.0 | context: Siemens AM vanes with in-wall channels (SGT-700 GV1/GV2) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the concept and results: in-wall cooling channels close to the hot surface, LPBF on an EOS M400-4,
   more than 20% less cooling air and 56 C lower average metal temperature. No dimensions are published.
2. Sizes are estimates for a ~50 MW engine: 74 mm span, 82 mm chord, 30 vanes on a 330 mm mean radius.
3. A circular-arc camber with a NACA-like thickness gives the section; 40 channels of 0.9 mm sit 1.5 mm below the
   surface; a cavity 3.2 mm inside the profile feeds 10 trailing-edge slots.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `span` | 74 mm | est.: first vane of a ~50 MW engine (S1 gives no size) | +-30 % |
| `chord` | 82 mm | est. | +-30 % |
| `turning` | 74 deg | est.: typical turbine nozzle, axial inflow | +-10 deg |
| `tmax` | 0.26 - | est. | +-0.05 |
| `te_thk` | 1.5 mm | est.: cooled trailing edge | +-0.5 |
| `vane_count` | 30 count | est.: not published | +-6 |
| `mean_radius` | 330 mm | est. | +-60 |
| `platform_t` | 5 mm | est. | +-2 |
| `hook_h` | 8 mm | est. | +-3 |
| `channel_count` | 40 count | plausible: in-wall channels near the hot surface (S1, concept only) | +-10 |
| `channel_dia` | 0.9 mm | plausible | unknown |
| `channel_depth` | 1.5 mm | plausible: channels close to the hot-gas surface (S1) | unknown |
| `cavity_wall` | 3.2 mm | est. | +-1 |
| `te_exits` | 10 count | plausible | +-4 |

## What the evidence pins down

- AM redesign of the SGT-800 first-stage vane by LPBF on an EOS M400-4 with in-wall cooling channels near the hot-gas path (S1)
- more than 20% cooling-air saving and 56 C lower average metal temperature against the cast vane (S1)
- validated at full load in an engine, instrumented with thermocouples and thermo-crystals; customer-engine implementation planned (S1)

## Still guessed

- every dimension
- the channel count, diameter and routing
- the alloy
- platform and hook shapes
- **Plausible, not from evidence:** all sizes (74 mm span, 82 mm chord, 30 vanes at 330 mm radius)
- **Plausible, not from evidence:** 40 channels of 0.9 mm, 1.5 mm under the surface, fed through both platforms into a cavity with trailing-edge slots
- **Plausible, not from evidence:** flat rectangular platforms with hooks (the real ones are conical and shaped to the neighbors)
- **Plausible, not from evidence:** alloy (not published)

## Model and FT-1

- Bounding box 76.4 × 69.1 × 99.0 mm, volume 107.9 cm³ (884.7 g in Ni-based (alloy not stated) by handbook density; 288.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.217x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.159 (up axis y, height 69.12 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.217 (up axis y, height 69.12 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.172 (up axis x, height 76.42 mm)
- Fine features: smallest wall 0.228 mm at 0.217 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.195 mm at 0.217 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm span slice of the airfoil (82 mm chord, cooling channels, cavity, TE slots) full size on the T3 plate

## Printing it on FT-1

The vane is beyond FT-1 whole. The useful print is a full-size 11 mm slice of the airfoil on the T3 plate (the
chord fits the 108 mm length): the channels leave under-millimeter walls near FT-1's resolution. Print with the
channels vertical so they stay round and can be cleared of powder.
