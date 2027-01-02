# Siemens SGT-800 AM Heat Shield 1 (first-stage ring segment, LPBF, in-wall cooling channels): reconstruction

Stationary heat shield (ring segment) of the first turbine stage of the Siemens Energy SGT-800 (43 MW at its 1997 launch, up to 62 MW today, S1), between the vane platforms and the casing. The AM version with in-wall channels ran about 80 C cooler on average than the cast one (S1).

Catalog row `siemens-sgt-800-am-heat-shield-1` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M400-4), material Ni-based (alloy not stated). **Fidelity D**: Lindbaeck et al. (S1) give the role, the process and the 80 C temperature result but no dimension or drawing read for this model; the segment's size, hooks and channel layout are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-sgt-800-am-heat-shield-1.step`](siemens-sgt-800-am-heat-shield-1.step), [`siemens-sgt-800-am-heat-shield-1.stl`](siemens-sgt-800-am-heat-shield-1.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Development and validation under engine operation environment of additively manufactured hot turbine parts (Lindbaeck, Frankolin, Tuneskog, Karlsson, Wang)](https://doi.org/10.1115/gt2023-103771) (Siemens Energy, ASME Turbo Expo GT2023-103771, 2023) | copyrighted, cited only | HS1: stator-side hot-gas-path part between vane platforms and casing; about 80 C lower average metal temperature through in-wall channel placement, no significant cooling-air saving; read in full from the Chalmers research repository copy (research.chalmers.se/en/publication/538796): the cast aerodynamic shape was kept and only the cooling changed, the impingement plate giving way to in-wall channels whose pitch and size were set locally; built on EOS M400-4 machines; checked by cold flow, hot-air thermography, water test, cut-ups and test bars; thermo-crystal test at full load in the SGT-800 test rig at Finspang in June 2021 (three AM vane 1, four AM HS1 and three AM vane 2, 1,342 crystals in all); long-term validation in a customer engine planned; no dimension, drawing, scale, alloy or mass is given |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the role, the LPBF process, the in-wall channels and the 80 C result; no dimensions.
2. A 20 deg segment of a 300 mm radius ring, 11 mm thick and 64 mm long, with two back hooks, 15 axial 1.0 mm
   channels 2.2 mm under the hot face, two manifolds and two inlets; all plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `r_hot` | 300 mm | est.: first-stage blade tip radius of a ~50 MW engine | +-15 % |
| `wall` | 11 mm | est. | +-40 % |
| `arc_deg` | 20 deg | est.: 18 segments per ring | +-8 |
| `axial` | 64 mm | est. | +-30 % |
| `hook_h` | 8 mm | est. | +-3 |
| `hook_w` | 4 mm | est. | +-1.5 |
| `channels` | 15 count | plausible: axial channels under the hot face (S1: in-wall channels, count not stated) | +-6 |
| `ch_dia` | 1 mm | plausible | unknown |
| `ch_depth` | 2.2 mm | plausible: centerline depth under the hot face | unknown |

## What the evidence pins down

- HS1 sits between the vane platforms and the turbine casing as a stator-side hot-gas-path shield (S1)
- LPBF on an EOS M400-4 with in-wall channels; about 80 C lower average metal temperature than the cast part; cooling-air saving not significant (S1)
- full-load engine validation; hot-air thermography, water test and metallurgical cut-up (S1)

## Still guessed

- every dimension
- channel count, size and routing
- hook design and mounting
- the alloy
- **Plausible, not from evidence:** 300 mm hot-face radius, 20 deg arc, 64 mm axial length, 11 mm wall
- **Plausible, not from evidence:** 15 axial channels of 1.0 mm, 2.2 mm under the hot face, fed by two manifolds and two back inlets
- **Plausible, not from evidence:** two rectangular hooks on the back
- **Plausible, not from evidence:** alloy (not published)

## Model and FT-1

- Bounding box 23.6 × 110.8 × 64.0 mm, volume 80.5 cm³ (660.3 g in Ni-based (alloy not stated) by handbook density; 215.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.467x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.467 (up axis x, height 23.56 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.282 (up axis x, height 23.56 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.188 (up axis z, height 64.0 mm)
- Fine features: smallest channel/hole 0.467 mm at 0.467 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole segment's 70 x 64 mm footprint is too curved for one plate; an 11 mm wide tangential strip through 8 channels (about 50 x 64 mm axial) full size on the T3 plate

## Printing it on FT-1

The segment (about 105 x 64 x 20 mm in the model frame) is close to the T3 plate's 108 x 47 mm area but 64 mm axially
does not fit 47 mm, and the 20 mm height is beyond the 11 mm build. A full-size strip through the channels, or a
half-length segment, is the useful print; the 1.0 mm channels are near FT-1's clearing limit.
