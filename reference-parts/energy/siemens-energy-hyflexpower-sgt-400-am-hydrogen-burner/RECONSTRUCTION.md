# Siemens Energy HYFLEXPOWER printed 100% hydrogen DLE burner for the SGT-400 (single piece, cooling microchannels): reconstruction

Premix (DLE) burner at the head of one SGT-400 combustor: it mixes fuel and compressor air in a radial swirler and anchors the flame in a prechamber. Redesigned and printed so the same engine runs from 100% natural gas to 100% hydrogen without flashback (S1-S3).

Catalog row `siemens-energy-hyflexpower-sgt-400-am-hydrogen-burner` in [`../catalog.md`](../catalog.md). Process Metal AM, built without supports (process not named; LPBF, est.), material Ni-based (alloy not stated). **Fidelity D**: The sources give the burner type, the single-piece print without supports, the existence of miniature cooling and purge channels and the third fuel port, but no dimensions or drawing. Every size, the swirler, the prechamber and the channel layout are a plausible radial-swirler DLE burner of the SGT-100/400 family.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-energy-hyflexpower-sgt-400-am-hydrogen-burner.step`](siemens-energy-hyflexpower-sgt-400-am-hydrogen-burner.step), [`siemens-energy-hyflexpower-sgt-400-am-hydrogen-burner.stl`](siemens-energy-hyflexpower-sgt-400-am-hydrogen-burner.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Siemens Energy: digital thread case study (HYFLEXPOWER burner)](https://resources.sw.siemens.com/hu-HU/case-study-siemens-energy-digital-thread/) (Siemens Digital Industries Software, n.d.) | copyrighted, cited only | the burner is printed without support structures; cooling media pass through microscopic channels in the burner before combustion; hole diameters and angles changed; about 1,000 design iterations and 26 variants |
| S2 | [Gas turbine runs with 100% green hydrogen: a world first](https://cordis.europa.eu/article/id/447634-gas-turbine-runs-with-100-green-hydrogen-a-world-first) (CORDIS (European Commission), 2023-11-10) | (c) European Union, reuse with attribution | SGT-400 at Saillat-sur-Vienne; 30% hydrogen in 2022, 100% in 2023 |
| S3 | [HYFLEXPOWER project demonstrates 100% hydrogen (Gas Turbine World, March 2024, reprinted by Siemens Energy)](https://assets.siemens-energy.com/dam/6852a745-ba3a-4d52-933d-b19400657d20/HYFLEXPOWER-Article-from-GTW-pdf_Original%20file.pdf) (Gas Turbine World / Siemens Energy, 2024-03) | copyrighted, cited only | SGT-400 made 10 MW on 100% H2; burners printed as a single piece of metal with miniature cooling and purge flow channels; design raises the upstream speed of the fuel-air mixture against flashback; a third fuel injection port (two for natural gas); single-burner high-pressure rig at Ludwigsfelde, engine test at Lincoln; NOx below 25 ppm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1-S3 give the burner type, that it is printed as one piece without supports, the cooling and purge channels, the third fuel port and the engine results; no dimension is public.
2. The model is a radial-swirler DLE burner of the SGT-100/400 family: a 230 mm flange with three fuel port bosses, a base plate whose center is the pilot face, twelve vanes angled 40 degrees to the radial, a front plate and an 85 mm prechamber.
3. Under the pilot face, 16 radial 0.8 mm channels run from a central feed to outlet holes at the swirler exit: one plausible reading of "cooling media pass through microscopic channels in the burner before combustion" (S1).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_od` | 230 mm | est.: burner mounting flange of a 10-15 MW can combustor | +-30 |
| `flange_t` | 18 mm | est. | +-5 |
| `bolt_n` | 8 count | est. | +-4 |
| `bolt_pcd` | 205 mm | est. | +-25 |
| `port_n` | 3 count | S3 (a third fuel injection port; two for natural gas) | 0 |
| `port_od` | 22 mm | est.: fuel port boss | +-6 |
| `port_bore` | 8 mm | est. | +-3 |
| `base_od` | 170 mm | est.: swirler base plate | +-25 |
| `base_t` | 8 mm | est.: base plate; its center is the pilot face | +-3 |
| `sw_ro` | 84 mm | est.: swirler outer radius | +-12 |
| `sw_ri` | 48 mm | est.: swirler inner radius = prechamber radius | +-8 |
| `sw_h` | 24 mm | est.: swirler passage height | +-6 |
| `vane_n` | 12 count | est.: typical radial swirler of the SGT-100/400 family | +-4 |
| `vane_t` | 7 mm | est.: vane thickness (fuel gallery inside, drawn solid) | +-3 |
| `vane_angle` | 40 deg | est.: vane angle to the radial direction | +-10 |
| `front_t` | 8 mm | est.: front plate | +-3 |
| `pc_len` | 85 mm | est.: prechamber length | +-25 |
| `pc_wall` | 5 mm | est. | +-2 |
| `pc_exit_r` | 42 mm | est.: converging prechamber exit radius | +-8 |
| `mc_n` | 16 count | est.: cooling microchannels under the pilot face (S1, S3 say they exist) | +-8 |
| `mc_d` | 0.8 mm | est.: 'microscopic' / 'miniature' channels (S1, S3) | +-0.4 |
| `eff_d` | 0.8 mm | est.: outlet holes through the pilot face | +-0.4 |

## What the evidence pins down

- a printed single-piece DLE burner of the SGT-400 that ran 10 MW on 100% hydrogen at Saillat-sur-Vienne in 2023 (S2, S3)
- built without supports, with miniature cooling and purge channels (S1, S3)
- three fuel injection ports (S3)

## Still guessed

- all dimensions
- the swirler vane count, angle and the fuel injection holes in the vanes
- the routing of the cooling and purge channels
- the alloy
- **Plausible, not from evidence:** 230 mm flange with 8 bolt holes
- **Plausible, not from evidence:** 12-vane radial swirler, 84 mm outer and 48 mm inner radius, 24 mm passages
- **Plausible, not from evidence:** 85 mm prechamber converging to 84 mm at the exit
- **Plausible, not from evidence:** 16 radial 0.8 mm cooling channels under the pilot face, fed from a 4 mm central feed and exiting through 0.8 mm holes

## Model and FT-1

- Bounding box 229.9 × 229.9 × 163.0 mm, volume 1265.3 cm³ (10375.7 g in Ni-based (alloy not stated) by handbook density; 3378.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.092x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0675 (up axis z, height 163.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.092 (up axis z, height 163.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0904 (up axis z, height 163.0 mm)
- Fine features: smallest wall 0.331 mm at 0.092 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.0736 mm at 0.092 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 104 x 47 mm slab through the pilot face, its microchannels and two swirler vanes (11 mm thick) on T3 at full size

## Printing it on FT-1

The burner is about 230 x 230 x 160 mm, larger than FT-1. A full-size 11 mm slab through the base plate carries the 0.8 mm
cooling channels under the pilot face and the swirler vane roots: the channels sit at FT-1's estimated near-limit for
clearing powder, which is the feature S1 and S3 credit to printing.
