# NASA LCUSP 35K lbf bimetallic chamber (GRCop-84 LPBF liner, EBF3 Inconel 625 jacket) with the LPBF INFCR: reconstruction

Full-scale (35,000 lbf, 1,400 psia, MR 6.2) LOX/H2 regeneratively cooled chamber of NASA's Low Cost Upper Stage-Class Propulsion project: a GRCop-84 liner printed in two halves (M2 build height too small), EB-welded at a mid-chamber manifold and jacketed with EBF3 Inconel 625 at NASA Langley, run with the AMDE 35K additive injector, the INFCR nozzle section and a C-C extension on MSFC Test Stand 116 (ten mainstage tests, 147 s, Oct 2017 to Mar 2018).

Catalog row `nasa-lcusp-35k-bimetallic-chamber` in [`../catalog.md`](../catalog.md). Process LPBF (liner, INFCR) + DED-wire-EB (EBF3 jacket), material GRCop-84. **Fidelity C**: the chamber bore (7.5 in), chamber pressure and thrust are stated in S1 and the INFCR's 15.7 in diameter limit is stated; the throat is derived from them (F = Cf Pc At, Cf estimated); lengths and proportions are read off the Fig. 26 render (perspective); channels and manifolds are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-lcusp-35k-bimetallic-chamber.step`](nasa-lcusp-35k-bimetallic-chamber.step), [`nasa-lcusp-35k-bimetallic-chamber.stl`](nasa-lcusp-35k-bimetallic-chamber.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA MSFC, 2018) | US-gov public domain | Table 1 (35K AMDE injector for PF086: Dc 7.5 in, 1,400 psia, 62 swirl-coax elements); LCUSP text (35,000 lbf, two-piece liner, EB weld, mid-chamber manifold, INFCR 15.7 in limit); Fig. 26 TCA render |
| S7 | [Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers for Liquid Rocket Engine Applications (AIAA-2017-4670)](https://ntrs.nasa.gov/citations/20170008950) (NASA MSFC / GRC / LaRC, 2017) | US-gov public domain | LCUSP lessons learned: one inlet feeds three channels (Fig. 13), channels down to 0.030 in held to +-0.001 in, liner ID shrank about 0.070 in in EBF3; Fig. 7 TCA and test article |
| S6 | [Large scale and multi-alloy rocket engine component development using various metal additive manufacturing techniques (as summarized in the catalog row)](https://ntrs.nasa.gov/citations/20205007409) (NASA MSFC (JANNAF 2020), 2020) | US-gov public domain (cited only) | about 13 in diameter for the LCUSP bimetallic chamber (taken here as the largest flange) |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20180006344-fig26-tca.png`](ref-ntrs-20180006344-fig26-tca.png): S1 Fig. 26 (left): cutaway render of the LCUSP TCA, chamber, INFCR and C-C extension (S1; US-gov public domain)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Bore, chamber pressure and thrust are stated in S1 (Table 1 row for the 35K AMDE injector used in PF086, the LCUSP
   test series; LCUSP text). The throat comes from At = F / (Cf Pc) with Cf = 1.75 (estimate), giving 4.27 in.
2. The barrel length (1.3 x bore), the short diverging section to the INFCR joint (area ratio about 1.7) and the
   INFCR's exit (area ratio about 6) are read off S1's Fig. 26 cutaway render (perspective, so +-20 %). The implied
   L* of about 35 in is typical for LOX/H2 and supports it.
3. The contour is a cylinder, a 30 deg cone with Rao-style throat radii (1.5 Rt upstream, 0.382 Rt downstream) and a
   25 deg cone downstream.
4. The wall is liner (hot wall, channel, closeout) plus an EBF3 Inconel 625 jacket, drawn as one solid of revolution
   with three manifold bosses (aft inlet, mid-chamber crossover at the EB joint, forward outlet). The 150 channels
   have a constant angular width, so they narrow from 2.0 mm at the barrel to about 1.2 mm at the throat.
5. The INFCR is drawn as a conical channel-cooled section with inlet/outlet manifolds and a film-coolant ring at the
   15.7 in limit stated in S1.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 35000 lbf | S1 LCUSP text: 'Nominal thrust of 35,000 lbf was targeted' (stated) | nominal |
| `pc` | 1400 psia | S1 Table 1, 35K AMDE row (PF086 = LCUSP test series), and S7 text (stated) | approx. |
| `cf` | 1.75 - | est.: thrust coefficient of a LOX/H2 chamber with a short bell, between sea-level and vacuum values | +-0.10 |
| `Dc` | 190.5 mm | S1 Table 1, Dc of the 35K AMDE injector used on PF086 (stated 7.5 in) | +-0.05 in |
| `Dt` | 108.33 mm | derived: At = F / (Cf Pc) — value filled in below | +-4 % (from Cf) |
| `L_cyl` | 247.65 mm | S1 Fig. 26 render: barrel about 1.3 x its bore (perspective view) | +-20 % |
| `conv_half_angle` | 30 deg | est.: typical, consistent with the Fig. 26 render | +-5 deg |
| `R1_over_Rt` | 1 - | est.: barrel-to-cone blend radius / throat radius | 0.5-1.5 |
| `R2_over_Rt` | 1.5 - | est.: upstream throat radius (Rao convention) |  |
| `Rd_over_Rt` | 0.382 - | est.: downstream throat radius (Rao convention) |  |
| `eps_chamber_exit` | 1.7 - | S1 Fig. 26 render: the INFCR joint sits just aft of the throat | +-0.4 |
| `div_half_angle` | 25 deg | est.: conical approximation of the chamber's short diverging section | +-5 deg |
| `hot_wall` | 0.889 mm | est.: typical GRCop-84 LPBF hot wall (S7 shows channels down to 0.030 in print to size) | +-0.01 in |
| `chan_h` | 2.54 mm | est.: plausible channel height | unknown |
| `chan_w_barrel` | 2.032 mm | est.: plausible width at the barrel; constant angular width gives about 0.047 in at the throat | unknown |
| `chan_count` | 150 count | plausible, not published (S7: one inlet feeds three channels, so a multiple of 3) | unknown |
| `closeout` | 1.016 mm | est.: GRCop-84 left over the channels before the EBF3 jacket | unknown |
| `jacket` | 7.62 mm | est.: EBF3 Inconel 625 jacket thickness (S7 Fig. 12c section shows a thick deposit) | +-0.1 in |
| `joint_frac` | 0.55 of L_cyl | est.: EB-welded mid-chamber joint and manifold in the barrel (S1: 'mid-chamber coolant manifold where the two halves were joined') | +-0.15 |
| `manifold_w` | 15.24 mm | est.: manifold axial width | +-0.2 in |
| `manifold_h` | 12.7 mm | est.: manifold radial height | +-0.2 in |
| `fwd_flange_od` | 330.2 mm | S6 'approximately 13 in diameter', taken as the injector flange OD | +-1 in |
| `fwd_flange_t` | 25.4 mm | est.: Fig. 26 render, flange about 0.13 x the bore | +-0.3 in |
| `bolts` | 24 count | est.: Fig. 26 render shows a dense bolt circle | +-6 |
| `bolt_hole` | 13.462 mm | est.: clearance for 1/2 in bolts | +-0.1 in |
| `aft_flange_od` | 266.7 mm | est.: Fig. 26 render, aft flange to the INFCR | +-1 in |
| `aft_flange_t` | 19.05 mm | est. | +-0.25 in |
| `infcr_max_dia` | 398.78 mm | S1: INFCR 'designed to maximize the current size limitations for SLM at 15.7 in (400 mm) diameter' (stated limit, taken as its largest diameter) | +-0.1 in |
| `infcr_eps_exit` | 6 - | S1 Fig. 26 render: INFCR exit about 2.4 x the throat diameter | +-1.5 |
| `infcr_half_angle` | 22 deg | est.: conical approximation | +-5 deg |
| `infcr_chan_count` | 108 count | plausible, not published | unknown |
| `infcr_film_holes` | 72 count | plausible, not published (S1: 'a separate inlet manifold that feeds individual film coolant holes for the C-C extension') | unknown |
| `film_hole_d` | 1.2 mm | plausible, not published | unknown |

## What the evidence pins down

- chamber bore 7.5 in (190.5 mm) at 1,400 psia and 35,000 lbf; throat 4.26 in (108.3 mm) with Cf = 1.75, giving a contraction ratio of 3.09
- with the barrel at 1.3 x the bore, L* = 38 in, inside the 30-40 in usual for LOX/H2, which supports the render-based length
- two-piece liner with an EB-welded joint and a mid-chamber manifold; coolant enters aft, crosses over at the joint and leaves at the head end (S1)
- INFCR largest diameter 15.7 in (400 mm), the EOS M400 limit (S1)

## Still guessed

- all axial lengths (render, perspective, +-20 %)
- jacket thickness
- the INFCR's exit area ratio and its internal circuit layout
- the C-C extension is not drawn
- the AMDE injector and the augmented spark igniter are not drawn
- **Plausible, not from evidence:** 150 chamber channels (0.080 in wide at the barrel, narrowing to about 0.047 in at the throat, 0.10 in tall, 0.035 in hot wall) run from the aft inlet manifold through the mid-chamber manifold to the forward outlet manifold; S1 and S7 give the circuit but not the channel count or size
- **Plausible, not from evidence:** manifold cross sections (0.6 x 0.5 in) and their bosses
- **Plausible, not from evidence:** INFCR: 108 channels, inlet and outlet manifolds, a film-coolant manifold and 72 film holes of 1.2 mm
- **Plausible, not from evidence:** flange thicknesses and bolt patterns

## Model and FT-1

- Bounding box 399.9 × 398.8 × 550.9 mm, volume 8000.2 cm³ (70481.8 g in GRCop-84 by handbook density; 21360.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0377x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0277 (up axis y, height 397.66 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0377 (up axis y, height 397.66 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0315 (up axis x, height 398.78 mm)
- Fine features: smallest wall 0.0335 mm at 0.0377 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0443 mm at 0.0377 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall ring sector (about 100 mm of arc) of the throat wall with 1.2 mm channels, on the T3 plate

## Printing it on FT-1

The chamber and INFCR are 400 mm across and about 0.5 m long, far beyond FT-1 (whole-part scale about 0.03).
- **Throat-wall coupon, full size:** a 10 mm-tall slice of the throat wall (about 100 mm of arc, 15 channels of
  1.2 x 2.5 mm under a 0.9 mm hot wall) on the T3 plate: the narrowest channels of the part, and the best test of
  powder clearing (S1: Unit 3 eroded where a channel was blocked by the manufacturing process).
- **Manifold-and-channel junction:** a 30 deg sector of the mid-chamber manifold with its channel ends, cut to 11 mm,
  shows how one manifold feeds three channels (S7).
GRCop-84 is not an FT-1 alloy yet; use 316L or AlSi10Mg for geometry checks.

## Notes

The model is a compound of two solids: the bimetallic chamber and the INFCR (Inconel 625). part.yaml's mass uses the GRCop-84 density for both, so it overstates the INFCR and jacket mass slightly (IN625 8.44 vs 8.81).
