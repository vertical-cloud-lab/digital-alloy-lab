# CMU/UC Davis micro-pin-array sCO2 solar receiver panel (Haynes 282, LPBF): reconstruction

Receiver panel of a solar tower that heats supercritical CO2 directly: sunlight falls on the front plate and heats the CO2 flowing through the pin core behind it, from 500 C in to about 720 C out at 200 bar (S1).

Catalog row `cmu-ucdavis-micro-pin-sco2-receiver-panel` in [`../catalog.md`](../catalog.md). Process LPBF (as reported for the project), material Haynes 282. **Fidelity D**: S1 (via the Edison answer) gives the alloy, the 500 C inlet, 720 C design outlet, 200 bar and the hot-test history, but no panel size or drawing was read. The panel, headers, pin core and ports are plausible shapes.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`cmu-ucdavis-micro-pin-sco2-receiver-panel.step`](cmu-ucdavis-micro-pin-sco2-receiver-panel.step), [`cmu-ucdavis-micro-pin-sco2-receiver-panel.stl`](cmu-ucdavis-micro-pin-sco2-receiver-panel.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design of additively manufactured micro-pin array solar thermal receiver panels for sCO2 power cycle (thesis)]() (as cited by the Edison answer (CMU and UC Davis, with NREL), 2024) | copyrighted, cited only | Haynes 282 panels with headers feeding an internal micro-pin heat-transfer core; 500 C inlet, 720 C design outlet, 200 bar; the second panel (machined and heat treated) held 750 C and 200 bar for 2 h and survived 20 pressure-relief cycles; the first panel failed in hot testing; read through the Edison literature answer |
| S2 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the alloy, conditions and test results; no size.
2. A 76 x 44 x 9 mm panel has a 1.5 mm irradiated plate over a 40 x 30 x 1.6 mm pin core of staggered 0.7 mm pins;
   an 8 x 4 mm header at each end joins the core to a 6 mm port in the back face.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `panel_x` | 76 mm | est.: laboratory receiver panel | +-40 % |
| `panel_y` | 44 mm | est. | +-40 % |
| `panel_z` | 9 mm | est. | +-30 % |
| `face_t` | 1.5 mm | est.: irradiated-side plate over the pins | +-0.5 |
| `core_h` | 1.6 mm | plausible: pin height | +-0.8 |
| `pin_dia` | 0.7 mm | plausible: micro-pin | +-0.3 |
| `pin_pitch` | 1.7 mm | plausible | +-0.5 |
| `core_x` | 40 mm | est. | +-30 % |
| `core_y` | 30 mm | est. | +-30 % |
| `header_w` | 8 mm | est. | +-3 |
| `header_h` | 4 mm | est.: header depth | +-1.5 |
| `port_dia` | 6 mm | est. | +-2 |
| `inlet_c` | 500 C | S1 (stated) | 0 |
| `outlet_c` | 720 C | S1 (stated design outlet) | 0 |
| `pressure_bar` | 200 bar | S1 (stated) | 0 |

## What the evidence pins down

- micro-pin-array receiver panel with headers feeding an internal pin core, Haynes 282 (S1)
- design 500 C in, 720 C out, 200 bar; second panel held 750 C and 200 bar for 2 h and survived 20 pressure-relief cycles; the first failed hot testing (S1)
- the second panel was machined and heat treated after printing (S1)

## Still guessed

- panel size
- pin size, pitch and height
- header and port design
- face-plate thickness
- **Plausible, not from evidence:** 76 x 44 x 9 mm panel with a 1.5 mm irradiated plate
- **Plausible, not from evidence:** a 40 x 30 mm pin core 1.6 mm tall with about 400 staggered 0.7 mm pins on a 1.7 mm pitch
- **Plausible, not from evidence:** two 8 mm x 4 mm headers with 6 mm ports on the back face
- **Plausible, not from evidence:** no flanges, tube stubs or mounting features

## Model and FT-1

- Bounding box 76.0 × 44.0 × 9.0 mm, volume 26.3 cm³ (218.0 g in Haynes 282 by handbook density; 70.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.07 (up axis z, height 9.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.408 (up axis z, height 9.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.272 (up axis y, height 44.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole panel (76 x 44 x 9 mm), full size on the T3 plate

## Printing it on FT-1

The whole panel (76 x 44 x 9 mm) fits the T3 plate at full size (9 mm is under T3's 11 mm height). Print it flat with the
pin core up or on its edge so the pins stand horizontal; 0.7 mm pins with 1.0 mm gaps are near FT-1's powder-clearing
threshold, so this is a good depowdering test. Haynes 282 is not an FT-1 alloy: use IN718 or 316L for the first print.
