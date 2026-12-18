# NREL/CMU molten-chloride-salt to sCO2 primary heat-exchanger subscale core (Haynes 282, LPBF), five channel pairs: reconstruction

Primary heat exchanger of a concentrating-solar power plant: it moves heat from 720 C molten chloride salt from storage into the supercritical-CO2 power cycle. A 24 x 24 x 20 cm module is built from small cores like this one (S1).

Catalog row `nrel-cmu-molten-salt-sco2-primary-hx-core` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M290), material Haynes 282. **Fidelity D**: S1 (through the Edison answer) states the module size (about 24 x 24 x 20 cm, 167.5 kW), the alloy and machine, the five channel pairs of the subscale cores and the test conditions, but no dimensioned drawing was read. The modeled subscale core's size, channel dimensions and header layout are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nrel-cmu-molten-salt-sco2-primary-hx-core.step`](nrel-cmu-molten-salt-sco2-primary-hx-core.step), [`nrel-cmu-molten-salt-sco2-primary-hx-core.stl`](nrel-cmu-molten-salt-sco2-primary-hx-core.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additively manufactured high pressure high temperature heat exchangers for solar thermal applications (thesis/report)]() (Carnegie Mellon University and NREL (as cited by the Edison answer), 2024) | copyrighted, cited only | Haynes 282 cores (Haynes 230 also studied) on an EOS M290; module about 24 x 24 x 20 cm (167.5 kW); subscale cores of five channel pairs; 720 C hot chloride-salt inlet, 500 C cold inlet; air-sCO2 tests at 100-200 bar transferred 3.0-8.4 kW; read through the Edison literature answer |
| S2 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the full module (about 24 x 24 x 20 cm, 167.5 kW) and that the subscale cores tested had five channel pairs;
   only the subscale core is modeled, the module size is kept as a stated dimension.
2. Five salt layers (2.0 x 1.6 mm channels) alternate with five sCO2 layers (1.0 mm square channels) at a 2.6 mm pitch.
3. Salt flows along x through both end faces; sCO2 flows the other way via end plenums and two vertical risers
   (counterflow). The layer layout is plausible, not read from a drawing.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `module_x` | 240 mm | S1 (stated module size, not modeled) | +-10 |
| `module_y` | 240 mm | S1 (stated module size, not modeled) | +-10 |
| `module_z` | 200 mm | S1 (stated module size, not modeled) | +-10 |
| `channel_pairs` | 5 count | S1 (stated: subscale cores have five channel pairs) | 0 |
| `core_x` | 70 mm | est.: subscale core length | +-25 % |
| `core_y` | 40 mm | est. | +-25 % |
| `layer_pitch` | 2.6 mm | est. | +-0.8 |
| `salt_h` | 1.6 mm | plausible: salt-side channel height | +-0.6 |
| `salt_w` | 2 mm | plausible | +-0.8 |
| `salt_pitch` | 3 mm | plausible | +-0.8 |
| `co2_h` | 1 mm | plausible: sCO2 microchannel | +-0.4 |
| `co2_w` | 1 mm | plausible | +-0.4 |
| `co2_pitch` | 2 mm | plausible | +-0.5 |
| `plenum_len` | 6 mm | plausible | +-2 |

## What the evidence pins down

- module about 24 x 24 x 20 cm, 167.5 kW (S1; the dimensions in the file are for the module, not drawn)
- subscale cores of five channel pairs (S1)
- Haynes 282 by LPBF on an EOS M290 (S1)
- 720 C salt hot inlet, 500 C cold inlet; sCO2 at 100-200 bar; 3.0-8.4 kW transferred in air-sCO2 tests (S1)

## Still guessed

- channel sizes and pitch
- core length and width
- header and plenum design
- whether channel cross-sections are rectangular, rounded or teardrop
- **Plausible, not from evidence:** subscale core 70 x 40 x 28 mm
- **Plausible, not from evidence:** five salt layers (2.0 x 1.6 mm channels, 9 per layer) alternating with five sCO2 layers (1.0 x 1.0 mm, 18 per layer) at a 2.6 mm pitch
- **Plausible, not from evidence:** counterflow along x, salt through the end faces, sCO2 through end plenums and two vertical risers
- **Plausible, not from evidence:** no external headers, flanges or pressure shell

## Model and FT-1

- Bounding box 70.0 × 40.0 × 28.0 mm, volume 60.0 cm³ (497.4 g in Haynes 282 by handbook density; 160.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.444x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.393 (up axis z, height 28.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.444 (up axis z, height 28.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.276 (up axis y, height 40.0 mm)
- Fine features: smallest channel/hole 0.444 mm at 0.444 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 47 x 40 x 11 mm slab (four layers) through the channel field, full size on the T3 plate

## Printing it on FT-1

The subscale core (70 x 40 x 28 mm) does not fit T3 whole (47 mm width, 11 mm height); print a full-size slab of four
layers with the 1.0 mm sCO2 channels, which sit between FT-1's powder-clearing threshold (0.8 mm) and its limit. Haynes 282
is not an FT-1 alloy, so print the geometry in IN718 or 316L first.
