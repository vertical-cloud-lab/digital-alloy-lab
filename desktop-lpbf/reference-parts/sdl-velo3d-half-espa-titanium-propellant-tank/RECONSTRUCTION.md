# SDL / Velo3D half-ESPA volume-optimized Ti-6Al-4V propellant tank with integral printed vane PMD: reconstruction

Propellant tank for a half-ESPA-class small satellite (80 kg wet mass, about 250 m/s delta-V with hydrazine at 70 % fill), printed by Velo3D on a Sapphire in Ti-6Al-4V as a rounded cuboid that fills the bus volume (49.5 % envelope efficiency against 18.1 % for a sphere) with its vane PMD printed inside; it mounts on a motorized Lightband ring, with the outlet cone reaching into the ring (S1).

Catalog row `sdl-velo3d-half-espa-titanium-propellant-tank` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity C**: S1 states the 10.5 in square footprint, the 0.125 in wall, the port size, the 699 in3 internal volume, the 98 in3 part volume and the 7.12 kg mass; heights, the shoulder, flange, cone and ribs are scaled from S1's Fig. 14 CAD views; the corner radius, vane thickness and depth are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`sdl-velo3d-half-espa-titanium-propellant-tank.step`](sdl-velo3d-half-espa-titanium-propellant-tank.step), [`sdl-velo3d-half-espa-titanium-propellant-tank.stl`](sdl-velo3d-half-espa-titanium-propellant-tank.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Qualification of 3D-Printed Titanium Volume-Optimized Propulsion Tanks for Small Satellites (38th Annual Small Satellite Conference, paper SSC24-XI-06)](https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=5934&context=smallsat) (Space Dynamics Laboratory, Velo3D and ATI, 2024-08) | copyrighted, cited only (read through the lab network on 2026-12-13) | footprint (10.5 in square with rounded corners inside the 12.4 in Sapphire build circle), 0.125 in wall, ports just under 1/4 in, 699 in3 measured internal volume, 98 in3 part volume, 7.12 kg, eight interface bolts; Figs. 14-15 (exterior and interior CAD views) for the shape; Figs. 1, 36-40 photos; the qualification record (MEOP, proof, burst, cycles, random vibration, CT) |
| S2 | [SmallSat 2024 paper page (abstract)](https://digitalcommons.usu.edu/smallsat/2024/all2024/128) (Utah State University DigitalCommons, 2024) | copyrighted, cited only | abstract: cuboid tank with integral PMD, MEOP 400 psi, half-ESPA class, full-ESPA tank also printed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 (read through the lab network) states the footprint (a 10.5 in square with rounded corners, sized to fit the
   12.4 in Sapphire build circle), the 0.125 in wall, the port bore, the measured internal volume (699 in3), the
   part volume (98 in3), the mass (7.12 kg) and the eight interface bolts.
2. Fig. 14's front view is square to a flat face, so its 430 px across the flats is the stated 10.5 in (0.620 mm/px).
   Wall height, the elliptical top shoulder, flange lip, outlet cone and stub, side-port positions and the exterior
   rib pair were measured from it row by row. The top and bottom views give the circular flange and the bolt pairs.
3. Fig. 15's interior views show eight vanes from the outlet (four to the flat centers, four to the corners) running
   along the floor, walls and ceiling. They are drawn as 2.0 mm plates within
   25 mm of the walls (plausible thickness and depth).
4. Check against S1: internal volume 10914 cm3 vs 11455 stated; metal 1296 cm3 vs 1606 stated; mass 5.74 kg vs 7.12 stated.
   The internal volume is close; the missing metal is most likely in what is simplified here: S1's "several
   additional ribs on the exterior surface", thicker vane roots (S1's vanes vary in thickness), fillets and bosses.
   S1 also says the height was increased to 10.5 in; the figure gives about 9.4 in from the top rib to the outlet,
   and the model follows the figure (the 10.5 in may be the allotted envelope).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flats` | 266.7 mm | S1 'a square of 10.5"x10.5" with rounded corners' (stated) | +-1 |
| `corner_r` | 76.2 mm | est.: S1's 12.4 in build circle needs >= 2.96 in for a 10.5 in square; Fig. 15 interior view shows long straight flats; Fig. 14 top view would allow up to about 3.8 in | +0.8 in |
| `wall` | 3.175 mm | S1 'crack through the 0.125" wall thickness'; CT 'walls printed at nominal wall thickness' (stated) | +-0.1 |
| `floor` | 6.35 mm | est.: Fig. 15 front section shows a thicker flat floor; a 0.125 in flat floor spanning 65 mm between vanes would bend to about 580 MPa at MEOP (0.5 p (s/t)^2), so 0.25 in (about 145 MPa) | +-2 |
| `wall_h` | 145.134 mm | Fig. 14 front view: flange bottom to the top-shoulder tangent, 234 px (scaled) | +-5 |
| `shoulder_a` | 111.642 mm | Fig. 14 front view: top shoulder runs in about 180 px horizontally (scaled; an elliptical shoulder fitted to the silhouette) | +-10 |
| `shoulder_b` | 48.3781 mm | Fig. 14 front view: top shoulder rises about 78 px (scaled) | +-5 |
| `flange_dia` | 304.8 mm | est.: Fig. 14 top and bottom views show a circular bolting flange whose rim the body corners nearly reach; must fit S1's 12.4 in build circle | +-0.4 in |
| `flange_thk` | 6.20233 mm | Fig. 14 front view: flange lip about 10 px (scaled) | +-2 |
| `bolt_count` | 8 count | S1 'fixed at the eight interface bolts' (stated); pairs at the four flats in Fig. 14 | +-0 |
| `bolt_hole` | 5.5 mm | plausible: #10 or M5 clearance; not stated | +-1 |
| `bolt_pair_gap` | 29 mm | Fig. 14 top view: 35 px between the holes of a pair at the flange scale (scaled, flange diameter estimated) | +-6 |
| `bolt_radius` | 143 mm | Fig. 14 top view: holes at 172 of 184 px of the flange radius (scaled, flange diameter estimated) | +-6 |
| `cone_top_d` | 133.97 mm | Fig. 14 front view: outlet cone under the flange, 216 px wide (scaled) | +-6 |
| `cone_bot_d` | 100.478 mm | Fig. 14 front view: 162 px at its lower face (scaled) | +-6 |
| `cone_h` | 29.7712 mm | Fig. 14 front view: 48 px tall (scaled) | +-4 |
| `port_bore` | 6 mm | S1 'ports are just under 1/4" in diameter ... machined true to 1/4" for the brazed tube connections' (stated, as printed) | +-0.2 |
| `port_od` | 11.1642 mm | Fig. 14 front view: outlet stub 18 px wide (scaled) | +-2 |
| `port_len` | 12 mm | Fig. 14 front view: stub about 15 px below the cone, partly cropped (scaled) | +-4 |
| `fill_port_z` | 124.047 mm | Fig. 14 front view: upper (fill) port boss 200 px above the flange bottom (scaled) | +-5 |
| `drain_port_z` | 27.9105 mm | Fig. 14 front view: lower (drain) port boss 45 px above the flange bottom (scaled) | +-5 |
| `fill_port_x` | 26.67 mm | Fig. 14 front view: fill port 43 px right of center (scaled) | +-4 |
| `drain_port_x` | -29.1509 mm | Fig. 14 front view: drain port 47 px left of center (scaled) | +-4 |
| `boss_od` | 12.4047 mm | Fig. 14 front view: port bosses about 20 px (scaled) | +-3 |
| `vanes` | 8 count | Fig. 15 interior view: eight vanes from the outlet, four to the flat centers and four to the corners (counted) | +-0 |
| `vane_thk` | 2 mm | plausible: S1 mentions variable-thickness vanes that double as stiffening ribs; thickness not stated | +-1 |
| `vane_depth` | 25 mm | Fig. 15 interior view: vanes stand out from the walls about 1/10 of the width (est.) | +-10 |
| `rib_proud` | 4 mm | Fig. 14 front view: top rib crest about 6 px above the crown (scaled) | +-2 |
| `rib_w` | 5 mm | Fig. 14 views: exterior ribs about 8 px wide (scaled) | +-2 |
| `side_rib_x` | 31.0116 mm | Fig. 14 front view: exterior rib pair 50 px either side of the face center (scaled) | +-4 |
| `meop` | 2.7579 MPa | S1 MEOP 400 psi (stated) | +-0 |
| `v_int_stated` | 11454.6 cm3 | S1 'final tank internal volume was measured to be 699 in3' (stated) | +-0 |
| `v_part_stated` | 1605.93 cm3 | S1 Table 1 part volume 98 in3 (stated) | +-0 |
| `mass_stated` | 7.12 kg | S1 Table 1 tank mass 7.12 kg (stated) | +-0 |

## What the evidence pins down

- 10.5 x 10.5 in rounded-square footprint fitted into the 12.4 in Velo3D Sapphire build circle; 0.125 in wall; ports just under 1/4 in, machined to 1/4 in for brazed tubes; fill port (threaded) above the drain port on one side, exit port at the bottom (S1)
- 699 in3 measured internal volume, 98 in3 part volume, 7.12 kg, eight interface bolts (S1)
- vane PMD printed integral with the tank, vanes doubling as stiffening ribs, no internal supports (S1)
- Ti-6Al-4V; stress relief per AMS 2801 and HIP per AMS 7028; MEOP 400 psi, proof 600 psi, burst 800 psi held; burst to failure at 1,875 psi with leak-before-burst through the sidewall (S1)

## Still guessed

- exact corner radius and shoulder profile
- vane thickness, depth and shape
- rib layout details
- flange diameter and bolt size
- **Plausible, not from evidence:** vane thickness (2 mm) and depth (25 mm); the real vanes vary in thickness (S1)
- **Plausible, not from evidence:** the 3.0 in corner radius (the build-circle minimum) and the 0.25 in floor
- **Plausible, not from evidence:** the exterior ribs simplified to a '+' over the crown and a pair on each face
- **Plausible, not from evidence:** bolt hole size
- **Plausible, not from evidence:** the internal low-overhang ceiling profile is not modeled (drawn as the shoulder)

## Model and FT-1

- Bounding box 304.2 × 304.2 × 239.3 mm, volume 1296.3 cm³ (5742.5 g in Ti-6Al-4V by handbook density; 3461.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0627x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.046 (up axis z, height 239.28 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0627 (up axis z, height 239.28 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0627 (up axis z, height 239.28 mm)
- Fine features: smallest wall 0.125 mm at 0.0627 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.376 mm at 0.0627 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 x 45 mm patch of the 3.2 mm sidewall with one vane root and an exterior rib, 11 mm tall, on the T3 plate

## Printing it on FT-1

The tank (about 305 x 305 x 245 mm) is far beyond FT-1; scaled to the 40 mm plate (about 0.12x) the 3.2 mm wall
would be 0.4 mm and the 2 mm vanes 0.24 mm, near the FT-1 wall threshold. Print a full-size coupon instead: a
100 x 45 mm patch of 3.2 mm sidewall with one vane root (the 2 mm vane where it meets the wall) and one exterior
rib, 11 mm tall, on the T3 plate. That joint is where S1's burst test yielded first.
