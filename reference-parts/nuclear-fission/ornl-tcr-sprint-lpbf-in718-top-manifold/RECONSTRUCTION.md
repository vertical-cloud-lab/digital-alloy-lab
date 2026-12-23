# TCR sprint prototype core top manifold (LPBF Alloy 718): reconstruction

Upper manifold of the TCR sprint core: distributes incoming helium to the down-flow channels and collects the heated up-flow into the outlet nozzle [S1][S2]

Catalog row `ornl-tcr-sprint-lpbf-in718-top-manifold` in [`../catalog.md`](../catalog.md). Process LPBF, material Alloy 718. **Fidelity D**: No dimension is published. The layout (bolted flange, body with open hexagonal cells around the deck, a raised racetrack boss with a threaded outlet nozzle and a round port, two large internal channel sections) is read from S1 Fig. 15-16 and the core section of S2 Fig. 17; the size is carried over from the base manifold, itself scaled against the M2 plate. Envelope and a plausible shape.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-tcr-sprint-lpbf-in718-top-manifold.step`](ornl-tcr-sprint-lpbf-in718-top-manifold.step), [`ornl-tcr-sprint-lpbf-in718-top-manifold.stl`](ornl-tcr-sprint-lpbf-in718-top-manifold.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Application of Laser Powder Bed Fusion for Transformational Challenge Reactor Core (ORNL/TM-2019/1323)](https://info.ornl.gov/sites/publications/Files/Pub132300.pdf) (Oak Ridge National Laboratory, DOE-NE Crosscutting Technology Development, 2019-09-13) | US-gov public domain | Fig. 2-5 sprint core renderings and cross sections; Table 1 LPBF machines; Fig. 11 hex and wye fuel cans with caps; Fig. 12 24 cans as built and stacked on an LPBF base manifold; Fig. 13 base manifolds in two orientations; Fig. 14 four base manifolds for DED; Fig. 15-16 Inconel 718 top manifold in the X Line; Fig. 17 monolithic base manifold/cladding; Fig. 18-19 laser-marked QR codes on cans |
| S2 | [Application of Directed Energy Deposition for Transformational Challenge Reactor Core (ORNL/TM-2019/1316, M3CT-19OR06090125)](https://info.ornl.gov/sites/publications/Files/Pub132191.pdf) (Oak Ridge National Laboratory, 2019-09-13) | US-gov public domain | Fig. 16 rendering of the sprint core with the top manifold, Fig. 17 core cross section through the top manifold (coolant distribution channels, outlet nozzle), used for proportions |
| S3 | [Quality Procedures for TCR Metal Core Structure Advanced Manufacturing Processes Report (ORNL/TM-2020/1736, M2TC-20OR04020110)](https://info.ornl.gov/sites/publications/Files/Pub147089.pdf) (Oak Ridge National Laboratory, 2020-09) | US-gov public domain | standard 245 x 245 mm M2 build plate (stated), the scale reference carried over from the base manifold |
| S6 | [Conceptual design of the Transformational Challenge Reactor (Nuclear Science and Engineering, accepted manuscript)](https://www.osti.gov/biblio/1999105) (Oak Ridge National Laboratory and Argonne National Laboratory, 2022-01-11) | US-gov public domain | Table 1 reactor characteristics (3 MWt, He at 5 MPa, 350/550 C); fuel element 10.2 cm tall, 3.375 cm ID, 7.9 cm tip to tip; 8 elements per assembly, 130 cm assembly, 54 assemblies; ~75 cm OD x ~80 cm active core; Fig. 12 fuel assembly with top and bottom AM components; Fig. 16 top support plate |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Flange and body proportions from the core section of S2 Fig. 17, scaled to a base manifold about 220 mm across; the deck honeycomb, raised boss, threaded nozzle and port from S1 Fig. 16; the two large channel sections of S1 Fig. 15 and S2 Fig. 17 are drawn as one distribution ring. Internal passages follow the stated 45-degree rule: the ring has a pointed roof, the outlet plenum a conical roof and the outlet leg rises at 45 degrees.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `manifold_diameter` | 280 mm | est.: sprint core scale comparable to the base manifold printed on the M2 (S1); X Line could print larger; refined: S2 Fig. 17 draws the top-manifold flange about 1.3x the base-manifold width, and the base manifold is about 220 mm across (scaled from S1 Fig. 14 against the 245 mm M2 plate, S3) — flange outer diameter (the research row estimated 250 +-100 mm) | +-40 |
| `flange_t` | 10 mm | est.: S1 Fig. 16, S2 Fig. 17 — flange thickness | +-4 |
| `bolt_n` | 12 count | est.: S1 Fig. 16 shows several holes around the flange — flange bolt holes | +-4 |
| `bolt_d` | 10 mm | est. — flange bolt hole diameter | +-3 |
| `body_d` | 225 mm | est.: S2 Fig. 17, the body above the flange is about as wide as the core main structure (about 0.8x the flange) — body diameter | +-30 |
| `body_h` | 85 mm | est.: S2 Fig. 17, body from flange to deck about 0.3x the flange diameter — body height above the flange bottom | +-20 |
| `cell_af` | 16 mm | est.: S1 Fig. 15-16, open hexagonal cells around the deck, about 14 across the body — honeycomb cell across flats | +-4 |
| `cell_wall` | 2 mm | est.: S1 Fig. 16 — honeycomb wall | +-0.8 |
| `cell_depth` | 26 mm | est.: S1 Fig. 15 shows the cells already open at mid-build — honeycomb cell depth | +-10 |
| `cell_r_in` | 58 mm | est.: S1 Fig. 15-16, honeycomb ring outside the two large channels — inner radius of the honeycomb ring | +-10 |
| `boss_l` | 160 mm | est.: S1 Fig. 16, racetrack-shaped raised boss across the deck — raised boss length | +-30 |
| `boss_w` | 80 mm | est.: S1 Fig. 16 — raised boss width | +-15 |
| `boss_h` | 28 mm | est.: S1 Fig. 16, S2 Fig. 17 — raised boss height above the deck | +-10 |
| `nozzle_od` | 45 mm | est.: S2 Fig. 17 and S1 Fig. 16 (threaded outlet nozzle) — outlet nozzle OD | +-10 |
| `nozzle_h` | 50 mm | est.: S2 Fig. 17 — outlet nozzle height above the boss | +-15 |
| `nozzle_bore` | 32 mm | est. — outlet nozzle bore | +-8 |
| `inlet_d` | 36 mm | est.: S1 Fig. 16, round port at the other end of the boss — inlet port diameter | +-8 |
| `ring_r` | 55 mm | est.: S2 Fig. 17, two large channel sections either side of the axis (a distribution ring); set under the inlet port at the end of the boss — distribution ring channel radius | +-12 |
| `ring_w` | 34 mm | est.: S2 Fig. 17 and the two large openings in S1 Fig. 15 — distribution ring channel width | +-8 |
| `feed_n` | 12 count | est.: down-flow feed holes from the ring to the core (S2 Fig. 17) — feed holes | +-6 |
| `feed_d` | 8 mm | est. — feed hole diameter | +-3 |
| `plenum_d` | 80 mm | est.: S2 Fig. 17, central collection pocket on the underside — central outlet plenum diameter | +-15 |
| `bolt_inset` | 10 mm | est.: bolt circle 10 mm inside the flange edge — flange bolt circle inset | +-4 |
| `deck_chamfer` | 4 mm | est.: S1 Fig. 16, eased deck edge — deck edge chamfer | +-3 |
| `nozzle_chamfer` | 2 mm | est. — nozzle end chamfer | +-1 |
| `ring_z` | 40 mm | est.: S2 Fig. 17, channel sections at about mid-height of the body — height of the distribution ring center above the underside | +-15 |
| `plenum_wall_h` | 12 mm | est.: straight wall of the underside plenum below its conical roof — plenum straight wall height | +-6 |

## What the evidence pins down

- bolted flange, open hexagonal cells around the deck, racetrack boss with a threaded outlet nozzle and a round port (S1 Fig. 16)
- two large internal channels in the mid-height section (S1 Fig. 15) that distribute coolant to the down-flow channels (S2 Fig. 17)
- downward-facing surfaces limited to 45 degrees from vertical to minimize supports (S1 sec. 4.3)
- printed in Alloy 718 on the X Line 2000R (S1 sec. 4.3)

## Still guessed

- every dimension (flange +-40 mm)
- the real channel routing inside
- thread form of the nozzle (drawn plain)
- lifting bails drawn in S2 Fig. 16 are left out (not visible on the printed part in S1 Fig. 16)
- **Plausible, not from evidence:** internal distribution ring with a 45-degree pointed roof, fed by the inlet port and feeding twelve 8 mm down holes
- **Plausible, not from evidence:** central underside plenum with a 45-degree conical roof and a 45-degree outlet leg up into the nozzle
- **Plausible, not from evidence:** twelve flange bolt holes
- **Plausible, not from evidence:** honeycomb cell depth 26 mm

## Model and FT-1

- Bounding box 279.8 × 279.9 × 163.0 mm, volume 3186.2 cm³ (26094.9 g in Alloy 718 by handbook density; 8507.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.092x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0675 (up axis z, height 163.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.092 (up axis z, height 163.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0743 (up axis z, height 163.0 mm)
- Fine features: smallest wall 0.184 mm at 0.092 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.736 mm at 0.092 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 35 mm patch of the honeycomb deck (a few 16 mm cells, 15 mm deep) on D40, or a 15 mm slice across the pointed-roof ring channel on T3

## Printing it on FT-1

The 280 mm manifold prints only at about 0.17x on FT-1, which would close the 2 mm honeycomb walls to 0.35 mm. Better: a full-size 35 mm patch of honeycomb cells on the D40 plate, and an 11 mm slice across the 45-degree pointed-roof ring channel on T3; the second checks the self-supporting roof that the design depends on.
