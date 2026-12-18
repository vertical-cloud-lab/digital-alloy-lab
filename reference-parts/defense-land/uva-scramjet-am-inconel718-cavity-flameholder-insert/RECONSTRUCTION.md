# Strut-mounted cavity flameholder insert of UVa's direct-connect scramjet combustor, Inconel 718 DMLS with internal cooling: reconstruction

The flameholder of a ground-test scramjet combustor: a cooled plate held on a strut in the middle of the UVaSCF's Mach 2 to Mach 0.6 dual-mode flow path, so that a small cavity anchors a premixed ethylene flame at Mach 5 flight enthalpy in a domain small enough for direct numerical simulation. The flow splits into two streamtubes above and below the plate; laser diagnostics (PLIF, PIV, CARS) look through the side windows (S1, S3, S4).

Catalog row `uva-scramjet-am-inconel718-cavity-flameholder-insert` in [`../catalog.md`](../catalog.md). Process Laser powder bed fusion (DMLS, EOS M290 at GPI Prototype), then EDM of the flow surfaces, material IN718. **Fidelity B**: the flow path is a dimensioned drawing (S1 Fig. 1.2: span 37.72 mm, cavity 3.00 x 18.00 mm with a 22.5 degree ramp, 30 mm ahead of the cavity, 81 mm to the 4.44 mm round trailing edge at 2.9 degrees), checked against the open flow-path figure in S4. The strut and flange are read from S1's to-scale centerplane section (Fig. 1.4, 8.75 px/mm from the 18 mm cavity), the plate's underside from S3's side view, and the strut thickness and flange width from S1's isometric against the span. The internal cooling volumes follow the stated 1.27 mm skin, but their layout, the guide walls and the port details are drawn plausibly.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`uva-scramjet-am-inconel718-cavity-flameholder-insert.step`](uva-scramjet-am-inconel718-cavity-flameholder-insert.step), [`uva-scramjet-am-inconel718-cavity-flameholder-insert.stl`](uva-scramjet-am-inconel718-cavity-flameholder-insert.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [High-Resolution Velocimetry of a Dual-Mode Scramjet Flameholder (PhD dissertation; chapter 1, 'Design and Testing of an Additively Manufactured Flameholder for Scramjet Flows')](https://doi.org/10.18130/V3-2221-0G69) (University of Virginia, Department of Mechanical and Aerospace Engineering, 2018-12-09) | all rights reserved, cited only (no figure copied) | the design and its tests: Fig. 1.2 (key dimensions: span W = 37.72 mm, cavity H = 3.00 mm and L = 18.00 mm, a 157.5 degree aft ramp, 10H of surface ahead of the cavity, 27H to the trailing edge at a 2.9 degree divergence, a 4.44 mm round trailing edge, 14.48 and 14.60 mm above and below the leading edge, a 15.31 mm strut, 1.01 mm holes); Fig. 1.4 (the centerplane section, to scale, with the 3 pressure taps, 5 thermocouples and the fuel line); Fig. 1.5 (four cooling loops, the strut and the flanged wall); the 1.27 mm skin over hollow cooling volumes; 0.19 mm side gaps to the windows; four rhombic fuel injectors on the ramp 0.75 mm above the cavity floor; DMLS by GPI Prototype on an EOS M290 with standard IN718 powder; 1.27 mm of stock on the cavity-side surfaces, EDM finished to 0.8 um; coolant 50/50 ethylene glycol and water at about 3.8 L/min per loop; Table 1.1 (two single-piece prints failed thermally, the three-part modular design worked); flame held for repeated cycles of up to an hour |
| S2 | [Design and testing of an additively manufactured flameholder for scramjet flows](https://doi.org/10.1016/j.ast.2022.107656) (Aerospace Science and Technology 126, 107656 (University of Virginia), 2022) | publisher copyright, abstract only | the journal version of S1 chapter 1: a small Inconel 718 cavity flameholder with internal cooling for premixed ethylene, tested at Mach 5 enthalpy, holding a flame through more than an hour of repeated cycles; also AIAA 2018-4455 (doi:10.2514/6.2018-4455) |
| S3 | [High-Spatial-Resolution Laser Diagnostics for a Dual-Mode Scramjet (PhD dissertation)](https://libraetd.lib.virginia.edu/public_view/q811kk29x) (University of Virginia, 2020-12-07) | all rights reserved, cited only | sec. 2.2: the 'small-cavity combustor' is an Inconel 718 insert made by direct laser metal sintering, 'necessary due to the complex geometry of the insert, including internal passages for cooling and pressure measurements'; H = 3 mm, L = 18 mm, spanning the full width of the 38 x 29 mm duct; 1200 K, 300 kPa, combustor Mach 0.66. Fig. 2.4: side view of the insert, used here for the plate's underside (scaled at about 11.6 px/mm from the stated 14.66 mm channel and 3 mm step). AFOSR and NSF funding |
| S4 | [Effect of inflow turbulence on premixed combustion in a cavity flameholder (arXiv:2001.05893)](https://arxiv.org/abs/2001.05893) (University of Virginia and U.S. Naval Research Laboratory, 2020-01) | arXiv preprint, cited only | Fig. 1: the 2D flow path over the insert in mm (27.79 mm to the step, a 14.66 mm channel, a 3.05 mm step, 10 mm of cavity floor and 7.78 mm of 22.5 degree ramp, then 64 mm of 2.9 degree expansion); notes that the insert is additively manufactured and actively cooled |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The flow surface is drawn from S1's dimensioned Fig. 1.2: 30 mm (10H) of flat surface behind a round leading
   edge, a 3.00 mm step, a cavity 18.00 mm long whose aft ramp rises at 22.5 degrees, then a 2.9 degree expansion to a
   4.44 mm round trailing edge 81 mm (27H) from the step, all 37.72 mm wide. S4's open flow-path figure gives the
   same numbers to within 0.3 mm.
2. The plate's underside is traced from S3's side view at about 11.6 px/mm (scaled from the 14.66 mm channel and the
   3 mm step) and smoothed: about 1.1 mm thick at the nose, up to 9.2 mm under the expansion.
3. S1's centerplane section (Fig. 1.4), leveled and scaled at 8.75 px/mm from the 18 mm cavity, gives the strut
   from X = -19.1 to +71.2 mm, the flange face 63 mm below the plate's surface, the 112.8 x 20.6 mm flange, the
   O-ring notches and the stations of the 3 pressure taps, 5 thermocouples and the fuel line.
4. S1's isometric (Fig. 1.5) gives the strut's thickness (about 15 mm) and the flange's width (about 34 mm) against
   the 37.72 mm span along the same axis, and shows the four corner bolt holes and the racetrack O-ring groove.
5. Four hollow volumes behind the stated 1.27 mm skin fill the plate's leading-edge, cavity and expansion regions,
   each with a supply and a return passage down the strut to ports in the flange; every tap, well and fuel line
   crossing a volume keeps a 0.6 mm sleeve of metal. The four fuel injectors sit on the ramp 0.75 mm above the cavity
   floor and feed from a spanwise gallery on the fuel line.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `W` | 37.72 mm | S1 Fig. 1.2 (span); S1: 0.19 mm gaps to each window of the 38.1 mm duct | +-0.05 mm |
| `H` | 3 mm | S1 Fig. 1.2 and text (S3 and S4 give 3 and 3.05 mm) | +-0.05 mm |
| `L` | 18 mm | S1 Fig. 1.2 (L = 6H, step to the ramp's top edge) | +-0.1 mm |
| `ramp_deg` | 22.5 mm | S1 Fig. 1.2 (157.5 degree inside angle) and text; S4 Fig. 1 | +-0.5 deg |
| `L_up` | 30 mm | S1: a round leading edge then 10H of surface ahead of the cavity (Fig. 1.2 '10 X/H') | +-0.5 mm |
| `X_te` | 81 mm | S1 Fig. 1.2: 27H from the cavity step to the trailing edge; S4 gives 64 mm of expansion after the 18 mm cavity (82 mm) | +-1 mm |
| `div_deg` | 2.9 mm | S1 Fig. 1.2 and text (matches the combustor's 2.9 degree divergence); S4 Fig. 1 | +-0.1 deg |
| `D_te` | 4.44 mm | S1 Fig. 1.2 (round trailing edge) | +-0.05 mm |
| `underside` | 0.55-9.2 mm thick mm | S3 Fig. 2.4 side view, scaled at about 11.6 px/mm from the 14.66 mm channel and 3 mm step (14 points, TE to LE); S1 Fig. 1.4 agrees | +-0.5 mm |
| `skin` | 1.27 mm | S1: hollow cooling volumes 'filling the entire inner volume of the flameholder and strut' behind a 0.05 in. (1.27 mm) skin | +-0.05 mm |
| `strut_x0` | -19.1 mm | S1 Fig. 1.4 centerplane section (8.75 px/mm from L = 18 mm); S3 Fig. 2.4 gives -19.3 | +-1 mm |
| `strut_x1` | 71.2 mm | S1 Fig. 1.4; S3 Fig. 2.4 gives 70.6 | +-1 mm |
| `strut_t` | 15 mm | S1 Fig. 1.5: the strut's end against the 37.72 mm span along the same isometric axis (S1 calls it a 'narrow cross-section', 'contoured with ellipses'); round ends assumed | +-3 mm |
| `z_flange` | 63 mm | S1 Fig. 1.4: from the plate's upstream surface to the flange face | +-1.5 mm |
| `flange_L` | 112.8 mm | S1 Fig. 1.4 (X = -29.0 to +83.8) | +-1.5 mm |
| `flange_t` | 20.6 mm | S1 Fig. 1.4 | +-1 mm |
| `flange_W` | 34 mm | S1 Fig. 1.5: the flange's end edge against the 37.72 mm span | +-3 mm |
| `bolt` | 4.5 mm | S1 Fig. 1.5: four corner bolt holes, about 23.5 mm apart across the span; diameter est. (M4 clearance) | +-1 mm |
| `oring` | 2.3 x 1.1 mm, 3.4 mm out from the strut mm | S1 Fig. 1.4 (two small notches in the flange face) and Fig. 1.5 (a racetrack groove around the strut) | +-0.5 mm |
| `tap_d` | 1.01 mm | S1 Fig. 1.2 (three pressure taps, at X = -9.4, 30.6 and 43.2 mm in Fig. 1.4) | +-0.05 mm |
| `tc_d` | 1.6 mm | five thermocouple wells at X = -3.1, 3.0, 15.4, 21.5 and 48.3 mm (S1 Fig. 1.4); diameter est. (1/16 in. probes), stopping 1 mm under the surface (est.) | +-0.5 mm |
| `fuel` | 1.5 mm line, 4 x 0.8 mm injectors mm | S1: four injectors on the ramp, 0.75 mm above the floor, fed by one line (X = 18.4 mm in Fig. 1.4); sizes est. | +-0.5 mm |
| `cool_d` | 3 mm | supply and return passages of the four loops down the strut to ports in the flange (S1 Fig. 1.5); diameter and positions est. | +-1 mm |

## What the evidence pins down

- the flow surface: 10H ahead of a 3 x 18 mm cavity with a 22.5 degree ramp, a 2.9 degree expansion to a 4.44 mm round trailing edge 27H from the step, 37.72 mm span (S1, S4)
- Inconel 718 DMLS on an EOS M290, hollow volumes behind a 1.27 mm skin, EDM-finished flow surfaces (S1); run at 1200 K and 300 kPa with an ethylene flame for cycles up to an hour (S1, S2, S3)
- the strut and flange lengths and heights, and the tap, thermocouple and fuel-line stations (S1 Fig. 1.4)

## Still guessed

- the strut thickness (about 15 mm) and the flange width (about 34 mm)
- the modular split: the working hardware is three prints (the flameholder with its strut, and an upstream and a downstream wall half clamping the strut, S1 sec. 1.2.4); the model is one body
- **Plausible, not from evidence:** the layout of the four hollow cooling volumes (S1 Fig. 1.5 shows them in the leading-edge, cavity and expansion regions); their internal guide walls are not drawn
- **Plausible, not from evidence:** the coolant passages and ports (positions, 3 mm bores, counterbored ports in the flange face)
- **Plausible, not from evidence:** the fuel gallery and the injectors' size (the real injectors are rhombic, drawn round)
- **Plausible, not from evidence:** the strut's round ends (S1 says the strut is contoured with ellipses)

## Model and FT-1

- Bounding box 113.8 × 37.7 × 83.6 mm, volume 155.9 cm³ (1277.2 g in IN718 by handbook density; 416.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.292x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.292 (up axis y, height 37.72 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.254 (up axis y, height 37.72 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.174 (up axis z, height 83.6 mm)
- Fine features: smallest wall 0.175 mm at 0.292 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.233 mm at 0.292 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the cavity plate: a 60 x 37.72 mm slab from just behind the leading edge to past the ramp, cut 9.5 mm under the surface so it stands on the top of the strut

## Printing it on FT-1

At about 113 x 38 x 84 mm the whole insert is far beyond FT-1 (the real one took 10-20 hours on an EOS M290). The
cavity plate, cut 9.5 mm under the flow surface from X = -16 to +44 mm (60 x 37.72 x 9.5 mm), fits T3 full size: it
holds the step, the cavity, the 22.5 degree ramp with its four 0.8 mm injectors, three of the hollow cooling volumes
behind 1.27 mm skins (open through their coolant passages, so the powder can be cleared) and the tap and
thermocouple holes. FT-1's first powders are AlSi10Mg and 316L, which test the geometry; an IN718 or IN625 powder
(the lab's nickel work and atomizer) would match the real part.
