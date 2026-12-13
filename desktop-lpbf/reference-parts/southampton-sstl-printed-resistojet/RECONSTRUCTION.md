# Southampton / SSTL STAR BB-02 high-temperature resistojet engineering model (case, heater and nozzle): reconstruction

Electrothermal (resistojet) thruster for small LEO satellites (STAR, developed with SSTL as a higher-Isp successor to the T-30): an electric current through a printed concentric-tube heater heats xenon flowing inward through nested annular channels, then the gas leaves through a nozzle at the top; Isp 56.2 s at 32 W and 61.6 s at 58 W with In625 (S1). The case mounts by a two-ear flange and three struts that limit heat flow to the spacecraft; propellant enters through the side inlet at the hub.

Catalog row `southampton-sstl-printed-resistojet` in [`../catalog.md`](../catalog.md). Process LPBF, material IN625. **Fidelity C**: the outline is scaled from the photograph in S1 Fig. 2, whose 82 mm height and 51 mm width are dimensioned on the figure (stated); the case diameter, cone and skirt heights, struts and mounting flange are scaled from it (about +-5 %); the heater's tube count is counted from the Fig. 2 cutaway, and its radii and walls are estimates consistent with the 28.5 g In625 heater mass in S1 Table 1 (the drawn tubes alone weigh about 23 g); throat and exit are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`southampton-sstl-printed-resistojet.step`](southampton-sstl-printed-resistojet.step), [`southampton-sstl-printed-resistojet.stl`](southampton-sstl-printed-resistojet.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Endurance testing of engineering model additive-manufactured high temperature resistojets made from Inconel 625 and tantalum (Robinson, Romei, Ogunlesi et al., Materials & Design 222, 111099, 2022)](https://web.archive.org/web/20250712222032/https://eprints.soton.ac.uk/477282/1/1_s2.0_S0264127522007213_main.pdf) (University of Southampton and SSTL, 2022-10) | CC BY 4.0 (stated on the article); read from the archived eprint copy | Fig. 2 (BB-02 cutaway CAD and photograph, 82 mm tall and 51 mm wide as dimensioned on the photo); Fig. 1 (STAR-0 on a 58 x 58 mm plate, 107 mm tall); Table 1 (heater masses and resistances); text: HiEta, Renishaw AM250, layers, test record |
| S2 | [Multiphysics Model Validation of Resistojets with Concentric Tubular Heat Exchanger (EUCASS 2017)](https://www.eucass.eu/doi/EUCASS2017-378.pdf) (University of Southampton and SSTL, 2017) | copyrighted by the authors, published by EUCASS (cited only) | concentric tubular heat exchanger resistojet concept; the J3 resistojet's conical nozzle (18 deg half angle) and tube walls (0.125-0.70 mm), used as analogs only |
| S3 | [Endurance testing of the additively manufactured STAR resistojet (search summaries of the prototype)](https://eprints.soton.ac.uk/417912/) (University of Southampton, 2019) | cited only; page returned 403 | a 16.5 mm maximum diameter quoted in a search summary (no longer used: S1 Fig. 2 shows a 26 mm case) |

Committed reference images (public domain or openly licensed only):

- [`ref-s1-fig2-bb02-assembly.jpg`](ref-s1-fig2-bb02-assembly.jpg): Fig. 2: BB-02 cutaway CAD (left) and photograph dimensioned 82 mm tall and 51 mm wide (right) (S1; CC BY 4.0 (Robinson et al., Materials & Design 222, 111099, 2022))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Scale from S1 Fig. 2 (photograph, right): the figure dimensions the body as 82 mm tall (568 px, 6.93 px/mm) and
   the octagonal skirt as 51 mm wide (363 px, 7.12 px/mm). Case diameter 26.4 mm, cone 20.2 mm, skirt 18.5 mm,
   struts 21 mm tall, flange 33.7 mm across its ears and 4 mm thick, hub 8.5 mm, all scaled (about +-5 %; the
   two pixel scales differ by 3 % from perspective).
2. Heater: 4 nested tubes counted in the Fig. 2 cutaway, 0.4 mm walls on a 2.5 mm radial pitch, alternately
   standing on a bottom disk and hanging from the top plate with 1.2 mm turn gaps, so the flow runs up the outer
   channel, back and forth inward and up the center to the nozzle (S1 text); three 1 mm struts at mid-height. The drawn tubes weigh about
   23 g in In625 against 28.5 g stated for the real heater with its coil and mesh (S1 Table 1).
3. Nozzle: a 0.6 mm throat (est.) and an 18 deg cone (S2 analog) to a 5 mm exit at the top plate.
4. Case walls 1 mm (est.); the skirt is a hollow octagon with a 1.5 mm floor (its insulation is not drawn).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `h_body` | 82 mm | S1 Fig. 2 (stated on the photo: top of the case to the bottom of the skirt) | +-1 |
| `w_skirt` | 51 mm | S1 Fig. 2 (stated on the photo: width of the octagonal skirt), drawn across corners | +-2 |
| `d_case` | 26.4 mm | S1 Fig. 2 photo, scaled (188 px at 7.12 px/mm) | +-1.5 |
| `l_cone` | 20.2 mm | S1 Fig. 2 photo, scaled (140 px at 6.93 px/mm) | +-2 |
| `h_skirt` | 18.5 mm | S1 Fig. 2 photo, scaled (128 px at 6.93 px/mm, including the dark insulation layer) | +-2 |
| `h_legs` | 21 mm | S1 Fig. 2 photo, scaled (skirt bottom to the mounting flange, 147 px) | +-3 |
| `flange_span` | 33.7 mm | S1 Fig. 2 photo, scaled (mounting flange across its two ears, 240 px) | +-3 |
| `flange_t` | 4 mm | S1 Fig. 2 photo, scaled (about 28 px) | +-1.5 |
| `hub_d` | 8.5 mm | S1 Fig. 2 photo, scaled (inlet hub below the struts, about 60 px) | +-2 |
| `case_wall` | 1 mm | est.: printed In625 pressure case (S1: 'all other AM components were made from Inconel 625') | +-0.5 |
| `n_tubes` | 4 count | S1 Fig. 2 cutaway shows about four nested tubes (counted, approximate) | +-1 |
| `tube_wall` | 0.4 mm | est.: thin heater walls (S2 analog 0.125-0.70 mm); checked against the S1 Table 1 heater mass | +-0.15 |
| `tube_pitch` | 2.5 mm | est.: radial pitch filling the 26.4 mm case, from the S1 Fig. 2 cutaway | +-0.7 |
| `heater_mass` | 28.5 g | S1 Table 1 (In625 heaters 28.41-28.61 g; Ta heaters 58.1-59.4 g) | +-0.1 |
| `throat_d` | 0.6 mm | est.: plausible for 30-60 W xenon at 3 bar supply (S1 operating point) | +-0.3 |
| `exit_d` | 5 mm | S1 Fig. 2 cutaway, scaled (conical exit at the top, about 1/5 of the case) | +-1.5 |
| `exit_half` | 18 deg | S2 (J3 conical nozzle, 18 deg half angle) as analog | +-5 |

## What the evidence pins down

- overall height 82 mm and skirt width 51 mm (stated, S1 Fig. 2)
- case, cone, octagonal skirt, three struts and a two-ear mounting flange below (S1 Fig. 2)
- heater mass 28.4-28.6 g In625 and 58.1-59.4 g Ta (S1 Table 1); heater built by HiEta on a Renishaw AM250, In625 at 60 um layers and Ta at 30 um (S1)

## Still guessed

- heater internals (coil, mesh, flexible elements), tube radii and wall thickness, nozzle throat and contour, wall thickness of the case, the screw joints between heater, nozzle and case
- **Plausible, not from evidence:** heater tube radii, walls and end joints (the real heater has a central coil and an outer mesh with flexible elements, S1 Fig. 2 and Fig. 17, not drawn); nozzle throat; internal skirt insulation; the inlet drawn horizontal (inclined in the photo); strut angles
- **Plausible, not from evidence:** the heater and nozzle are separate screwed parts in BB-02 (S1); they are merged with the case here so the model is one solid

## Model and FT-1

- Bounding box 51.0 × 51.0 × 107.0 mm, volume 17.5 cm³ (147.5 g in IN625 by handbook density; 46.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.294x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.216 (up axis x, height 51.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.294 (up axis x, height 51.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.191 (up axis x, height 51.0 mm)
- Fine features: smallest wall 0.118 mm at 0.294 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.6 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.176 mm at 0.294 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the heater alone (about 24 mm across, 40 mm long) as a 15 mm long full-diameter slice on the D25 sleeve, or the mounting flange and struts (34 mm) on the D40 plate

## Printing it on FT-1

The whole assembly is 51 mm across the skirt and about 107 mm tall, beyond FT-1's beds. A 15 mm slice of
the heater (about 24 mm across) fits the D25 sleeve at full size and tests what matters: 0.4 mm concentric walls
with 2 mm annular gaps, end joints and powder removal. The 0.6 mm throat is below FT-1's resolution. Inconel 625 is
not yet an FT-1 alloy; 316L is a stand-in (the Southampton group also built a 316L prototype, S1).
