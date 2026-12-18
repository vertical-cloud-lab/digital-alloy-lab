# Siemens SGT-600/700/800 third-generation DLE burner, one-piece AM (premix section): reconstruction

Third-generation DLE burner of the Siemens SGT-600, SGT-700 and SGT-800 industrial gas turbines: it mixes fuel with swirling combustion air ahead of the flame. Siemens consolidated 13 machined parts and 18 welds into one AM part, installed first in 2017 at E.ON Philippsthal (S1).

Catalog row `siemens-sgt-600-700-800-am-dle-burner` in [`../catalog.md`](../catalog.md). Process Metal AM (SLM), material Ni-based (alloy not stated). **Fidelity D**: the sources give the consolidation (13 machined parts and 18 welds into one), the savings and field hours, and the 720 mm height of the whole burner, but no geometry or dimension of the AM burner; the swirler, premix tube and fuel passages are a plausible shape of the class.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-sgt-600-700-800-am-dle-burner.step`](siemens-sgt-600-700-800-am-dle-burner.step), [`siemens-sgt-600-700-800-am-dle-burner.stl`](siemens-sgt-600-700-800-am-dle-burner.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacture and the gas turbine combustor: challenges and opportunities to enable low-carbon fuel flexibility (Runyon et al.)]() (conference paper, 2021 (as cited in the Edison answer; pp. 6-9), 2021) | copyrighted, cited only | third-generation burner: 13 machined parts, 18 welds and an external pilot-gas feed line replaced by one AM part; 75% shorter lead time, 20% lower weight; first AM SGT-700 burner at E.ON Philippsthal in 2017, more than 8,000 h; SGT-800 AM burners at Goeteborg Energi's Rya CHP from December 2019 |
| S2 | [Industrialization and current field experience of additively manufactured gas turbine components (Navrotsky, Piegert, Andersson)]() (Siemens, ASME Turbo Expo paper (as cited in the Edison answer; pp. 2-4), 2018) | copyrighted, cited only | burner-tip repair: DLE burners about 720 mm tall, the reason the SLM machine was customized |
| S3 | [Gas turbines performance improvement enabled by additively manufactured components (Navrotsky et al.)](https://doi.org/10.1051/e3sconf/202566301011) (Siemens Energy, E3S Web of Conferences 663, 01011 (IGTC 2025), 2025) | CC BY 4.0 | AM burners run on fuel with up to 75 vol% hydrogen (pp. 1-2, as cited in the Edison answer) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the consolidation, savings and field record; S2 gives the 720 mm burner height (from the burner-tip
   repair machine). No drawing or dimension of the AM burner is public.
2. The single AM part is taken as the front premix section, about 270 mm of the 720 mm burner (an estimate).
3. Geometry: back plate with an annular fuel gallery, 12 tangential hollow vanes (3.2 mm bore, 1.0 mm cross holes),
   a front plate, a 104 mm premix tube and an internal pilot lance, all plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `total_height` | 720 mm | S2 pp. 2-4: DLE burner about 720 mm tall (whole burner, not the AM part) | +-10 % |
| `am_length` | 272 mm | est.: front premix section only, about 0.38 of the 720 mm burner; the rest is the gas and air feed stem | +-40 % |
| `head_od` | 170 mm | est.: SGT-700/800 class burner head | +-30 % |
| `premix_od` | 104 mm | est. | +-30 % |
| `premix_wall` | 6 mm | est. | +-50 % |
| `vanes` | 12 count | est.: swirler vane count not published | +-4 |
| `vane_t` | 5 mm | est. | +-40 % |
| `vane_angle` | 40 deg | plausible: tangential entry, from radial | +-10 |
| `vane_h` | 50 mm | est. | +-30 % |
| `fuel_bore` | 3.2 mm | plausible: bore inside each vane | unknown |
| `fuel_hole` | 1 mm | plausible: gas injection hole | unknown |
| `lance_od` | 28 mm | est.: pilot-gas lance now inside the part (S1: external pilot line removed) | +-40 % |
| `lance_bore` | 16 mm | plausible | unknown |

## What the evidence pins down

- one AM part replaces 13 machined parts, 18 welds and an external pilot-gas line (S1)
- 75% shorter lead time, 20% lower weight (S1)
- first installed 2017 in an SGT-700 at E.ON Philippsthal, more than 8,000 h; SGT-800 AM burners at Rya CHP from 2019 (S1)
- the full DLE burner is about 720 mm tall (S2)
- up to 75 vol% hydrogen (S3)

## Still guessed

- every dimension of the AM part
- the swirler type and vane count
- the fuel and pilot passages
- the alloy
- where the AM part ends and the stem starts
- **Plausible, not from evidence:** which section is the AM part: the front 270 mm (swirler head and premix tube) of the 720 mm burner
- **Plausible, not from evidence:** 170 mm head, 104 mm premix tube, 12 tangential hollow vanes with 3.2 mm fuel bores and 1.0 mm holes, an annular fuel gallery in the back plate, an internal pilot lance (in place of the external pilot line)
- **Plausible, not from evidence:** alloy (not published; Hastelloy X or IN625 class)

## Model and FT-1

- Bounding box 169.8 × 169.9 × 272.0 mm, volume 925.1 cm³ (7586.2 g in Ni-based (alloy not stated) by handbook density; 2470.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0883x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0648 (up axis x, height 169.84 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0883 (up axis x, height 169.84 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0678 (up axis y, height 169.92 mm)
- Fine features: smallest wall 0.141 mm at 0.0883 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0883 mm at 0.0883 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 30 deg sector of the swirler head sliced 11 mm thick through two vanes with their bores and cross holes, on the T3 plate

## Printing it on FT-1

At 170 x 170 x 272 mm the burner section is far beyond FT-1. A full-size 11 mm slice of the vane row through two
vanes (3.2 mm bores, 1.0 mm holes) fits the T3 plate. Whole part at about 0.09 scale fits D40, losing the holes.
