# Aerojet Rocketdyne RL10C-X thrust chamber: printed copper-alloy chamber with injector head and printed nickel-alloy regeneratively cooled nozzle: reconstruction

The RL10C-X is Aerojet Rocketdyne's additively manufactured upgrade of the RL10 LOX/LH2 expander-cycle upper-stage engine (about 24,000 lbf). The brazed stainless-tube thrust chamber is replaced by a printed copper-alloy combustion chamber and a printed nickel-alloy regeneratively cooled nozzle; hydrogen flowing through their channels is heated to drive the turbopump. Over 5,000 s and 32 starts by 2021, including a 600 s altitude series (S1).

Catalog row `aerojet-rl10c-x-copper-chamber-injector-nozzle` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-42. **Fidelity C**: the gas-side contour is the RL10 family's, tabulated in a NASA report (S2: throat, chamber radius and area ratio at 17 axial stations, grade B for the RL10A-3-3A); that the printed C-X keeps it is an assumption, and the walls, channels, joint and injector head are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`aerojet-rl10c-x-copper-chamber-injector-nozzle.step`](aerojet-rl10c-x-copper-chamber-injector-nozzle.step), [`aerojet-rl10c-x-copper-chamber-injector-nozzle.stl`](aerojet-rl10c-x-copper-chamber-injector-nozzle.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Aerojet Rocketdyne's 3D-printed RL10C-X engine passes altitude hot-fire test series](https://satnews.com/2021/05/11/aerojet-rocketdynes-3d-printed-rl10c-x-engine-passes-altitude-hot-fire-test-series/) (Satnews (Aerojet Rocketdyne release), 2021-05-11) | copyrighted, cited only | copper-alloy chamber, nickel-alloy nozzle, about 24,000 lbf, over 5,000 s and 32 starts, 2021 altitude series |
| S2 | [RL10A-3-3A Rocket Engine Modeling Project (NASA TM-107318)](https://ntrs.nasa.gov/citations/19970010379) (NASA Lewis (Glenn) Research Center, 1997-01) | US government work (public domain) | Table 2.5.1: chamber 5.13 in and throat 2.47 in (radii; the throat area is 19.19 in^2, p. 15), area ratio 61, 482 psia, O/F 5.26; Table 2.4.1: hot wall 0.013 in; Table E1: area ratio at 17 axial stations from -12 to +41.8 in; app. D: 360-tube pass-and-a-half jacket, inlet manifold just below the throat |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-19970010379-figE1.png`](ref-ntrs-19970010379-figE1.png): S2 Fig. E1: RL10A-3-3A chamber and nozzle profile with property nodes, injector and exit marked; detail of the cast silver throat insert (S2; US government work (public domain))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 (NASA TM-107318, RL10A-3-3A) gives the throat (radius 2.47 in, area 19.19 in^2), chamber radius (5.13 in),
   regenerative-section area ratio (61) and, in Table E1, the area ratio at 17 axial stations from 12 in ahead of
   the throat to 41.8 in behind it. Radii are Rt sqrt(area ratio).
2. Fig. E1 of S2 marks the injector face 13.0 in ahead of the throat and the nozzle exit 46.2 in behind it (read
   off the plot, +-0.3 in); the exit radius follows from area ratio 61 (extrapolating Table E1 puts that area ratio
   at 45.6 in, a check).
3. The C-X is assumed to keep the family throat: at 24,000 lbf (S1) this needs about 652 psia with
   a vacuum Cf of 1.92, close to the RL10C-1's.
4. The copper chamber is drawn to area ratio 10 with channels and manifolds; the nickel nozzle continues to 61 as a
   4 mm wall with an exit ring. Channels, joint position and injector head are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `Rt` | 62.738 mm | S2 Table 2.5.1 '2.47 in' read as the radius: pi r^2 = 19.17 in^2 matches the 19.19 in^2 throat area on p. 15 of S2 — RL10A-3-3A; the C-X is assumed to keep it | +-0.01 in |
| `Rc` | 130.302 mm | S2 Table 2.5.1 '5.13 in' read as the radius (contraction ratio 4.31, matching the 4.27 at -12 in in Table E1) | +-0.05 in |
| `eps_exit` | 61 - | S2 Table 2.5.1: nozzle area ratio 61 (end of the regenerative section) | exact |
| `contour` | 17 stations  | S2 Table E1: area ratio at axial positions -12.00 to +41.84 in | +-0.5 % (3 digits) |
| `face_to_throat` | 330.2 mm | S2 Fig. E1: the 'Injector' line at -13.0 in, read off the plot (15.4 px/in at 200 dpi) | +-0.3 in |
| `z_exit` | 46.2 in wrt throat | S2 Fig. E1: the 'Nozzle Exit' line at +46.2 in, read off the plot; extrapolating Table E1 to area ratio 61 gives 45.6 in | +-0.6 in |
| `z_joint` | 228.321 mm | est.: copper chamber to nickel nozzle joint put at the Table E1 station with area ratio 9.95; S1 gives no split | +-4 in |
| `thrust` | 24000 lbf | S1: about 24,000 lbf (RL10A-3-3A: 16,500 lbf at 482 psia on the same throat, S2) | nominal |
| `pc_cx` | 652 psia | derived: Pc = F / (Cf At) with the family throat and Cf 1.92 (est., vacuum at area ratio 61 plus extension) | +-8 % |
| `hot_wall` | 1 mm | plausible for a printed copper liner (the tube wall was 0.013 in, S2), not published | +-0.3 |
| `chan_h` | 3 mm | plausible, not published | unknown |
| `outer_wall` | 2 mm | plausible, not published | +-0.5 |
| `chan_count` | 120 count | plausible, not published (the tube jacket had 180 long tubes, S2) | unknown |
| `chan_w_barrel` | 3.5 mm | plausible, not published; about 1.9 mm at the throat | unknown |
| `nozzle_wall` | 4 mm | est.: nickel-alloy channel wall, drawn solid | +-1.5 |
| `manifold_w` | 22 mm | est. | +-6 |
| `manifold_h` | 12 mm | est. | +-4 |
| `inj_flange_t` | 16 mm | est. | +-5 |
| `inj_dome_h` | 76.2 mm | est.: LOX dome of the injector head | +-1 in |
| `weld_land_w` | 12 mm | est.: weld land at the copper-to-nickel joint | +-4 |
| `exit_ring_w` | 30 mm | est.: turn-around / extension attach ring at the exit | +-10 |

## What the evidence pins down

- throat 4.94 in and contraction ratio 4.31 (S2)
- contour from 17 tabulated stations (S2 Table E1); injector face 13.0 in ahead of and exit 46.2 in behind the throat (S2 Fig. E1; Table E1 extrapolated gives 45.6 in): exit 38.6 in
- 24,000 lbf on the family throat implies about 652 psia (RL10A-3-3A: 482 psia for 16,500 lbf, S2), in the range of the RL10C-1

## Still guessed

- whether the C-X keeps the family contour exactly
- where the copper chamber ends
- every wall, channel and manifold
- the radiation-cooled nozzle extension beyond area ratio 61 is not drawn
- **Plausible, not from evidence:** the copper-to-nickel joint at area ratio 10
- **Plausible, not from evidence:** 120 channels (3.5 mm wide in the barrel, about 1.9 mm at the throat, 3 mm tall) under a 1.0 mm hot wall in the copper chamber; the nickel nozzle's channel wall is drawn solid (4 mm)
- **Plausible, not from evidence:** inlet manifold at the joint and outlet manifold behind the injector flange, one port each
- **Plausible, not from evidence:** GRCop-42 for the unnamed copper alloy (S1 says 'copper alloy')

## Model and FT-1

- Bounding box 1050.9 × 1048.0 × 1604.4 mm, volume 15117.0 cm³ (133029.7 g in GRCop-42 by handbook density; 40362.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0144x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0105 (up axis y, height 1045.07 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0144 (up axis y, height 1045.07 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0117 (up axis x, height 1048.0 mm)
- Fine features: smallest wall 0.0144 mm at 0.0144 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0248 mm at 0.0144 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall ring cut at the throat, split into arcs of 100 mm on the T3 plate (copper channel wall with 120 channels)

## Printing it on FT-1

At about 1 m across and 1.5 m long this is the largest part in the batch; FT-1 can only take coupons. Print a
full-size 100 mm arc of the throat ring (10 mm tall, 1.9 mm channels under a 1 mm wall) on the T3 plate, or the
copper chamber alone at about 0.04x as a shape model. GRCop-42 is not an FT-1 alloy yet.
