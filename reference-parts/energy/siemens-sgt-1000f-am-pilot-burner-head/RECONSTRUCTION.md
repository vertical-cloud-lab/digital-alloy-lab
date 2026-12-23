# Siemens SGT-1000F pilot-burner head (fuel-air mixer), SLM: reconstruction

Fuel-air mixer of the pilot flame in each of the 24 burners of the Siemens SGT-1000F annular combustor. Materials Solutions printed it by SLM in a proprietary Ni alloy, within 0.2 mm of the design, replacing an investment casting (S1).

Catalog row `siemens-sgt-1000f-am-pilot-burner-head` in [`../catalog.md`](../catalog.md). Process SLM, material Ni-based (alloy not stated). **Fidelity D**: the sources give the role, process, the 0.2 mm maximum deviation and the field hours, not a dimension or a drawing; the size and the swirler shape are a typical pilot head of the class.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-sgt-1000f-am-pilot-burner-head.step`](siemens-sgt-1000f-am-pilot-burner-head.step), [`siemens-sgt-1000f-am-pilot-burner-head.stl`](siemens-sgt-1000f-am-pilot-burner-head.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Industrialization and current field experience of additively manufactured gas turbine components (Navrotsky, Piegert, Andersson)](../) (Siemens, ASME Turbo Expo paper (as cited in the Edison answer; pp. 4-5), 2018) | copyrighted, cited only | SGT-1000F pilot-burner head made by SLM (Materials Solutions): maximum geometric deviation 0.2 mm against the design, better than the investment casting it replaced; 24 burners in the annular combustor; more than 8,000 equivalent operating hours at a Czech district-heating plant by 2017; size and mass not published |
| S2 | [Improving efficiency of micro gas turbine systems by integration of combustor and recuperator using additive manufacturing](https://doi.org/10.1007/s00170-023-11396-z) (Int. J. Adv. Manuf. Technol., Fig. 7, 2023) | copyrighted, cited only | Fig. 7 shows the SGT-1000F AM burner head (cited by the Edison answer; not scaled here) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the role, the process, the 0.2 mm maximum deviation, 24 burners and the field hours; no dimensions.
2. A typical pilot head of an F-class annular combustor is drawn at 84 mm OD and 70 mm long: a back plate, a hub
   tube for pilot gas, a shell, 8 axial swirler vanes at 40 deg and a fuel gallery in the shell with 16 injection
   holes. All sizes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `head_od` | 84 mm | est.: pilot head of a 24-burner annular combustor of a ~70 MW engine | +-30 % |
| `length` | 70 mm | est. | +-30 % |
| `shell_t` | 8 mm | est.: thick enough for the fuel gallery | +-40 % |
| `hub_od` | 28 mm | est. | +-30 % |
| `vanes` | 8 count | plausible: axial swirler vane count not published | +-3 |
| `vane_t` | 2 mm | plausible | unknown |
| `vane_angle` | 40 deg | plausible | +-10 |
| `gallery_w` | 4 mm | plausible | unknown |
| `inj_hole` | 0.8 mm | plausible: gas injection hole | unknown |
| `inj_count` | 16 count | plausible | +-8 |
| `feed_bore` | 4 mm | plausible | unknown |
| `tolerance` | 0.2 mm | S1: maximum geometric deviation of the printed part — not drawn | stated |

## What the evidence pins down

- pilot-burner head = fuel-air mixer for the pilot flame; 24 burners in the annular combustor (S1)
- SLM by Materials Solutions; maximum geometric deviation 0.2 mm; replaced an investment casting (S1)
- more than 8,000 equivalent operating hours at a Czech district-heating plant by 2017 (S1)

## Still guessed

- all dimensions
- the swirler type and vane count
- the fuel passages
- the alloy grade
- **Plausible, not from evidence:** 84 mm OD and 70 mm length
- **Plausible, not from evidence:** 8-vane axial swirler between a hub tube and a shell
- **Plausible, not from evidence:** annular fuel gallery in the shell with 16 radial 0.8 mm injection holes, fed by one 4 mm bore
- **Plausible, not from evidence:** the alloy (proprietary Ni alloy of Materials Solutions)

## Model and FT-1

- Bounding box 83.9 × 84.0 × 70.0 mm, volume 150.3 cm³ (1232.1 g in Ni-based (alloy not stated) by handbook density; 401.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.214x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis z, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.214 (up axis z, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.214 (up axis z, height 70.0 mm)
- Fine features: smallest channel/hole 0.171 mm at 0.214 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole head at about 0.2 scale on D40, or a full-size 11 mm slice through the swirler vanes (z 12 to 23) on the T3 plate

## Printing it on FT-1

At 84 x 84 x 70 mm the head does not fit FT-1's D40 bed whole. A full-size 11 mm slice through the vane row on the
T3 plate shows the 2 mm vanes and 8 mm shell; the 0.8 mm injection holes sit near FT-1's clearing limit.
