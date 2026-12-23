# JPL Additive Compliant Canister (JACC), printed titanium deployable spring (deployed state): reconstruction

A jack-in-the-box antenna deployer for small spacecraft: a printed titanium canister about 10 cm square whose built-in compression spring, hinge, panel and two torsion springs (one part, three times fewer parts than similar structures) push an antenna from 3 cm stowed to about 15 cm deployed. JPL flew it on Proteus Space's Mercury One (PANDORASBox), launched 2025-11-28 on Transporter-15, and it deployed on 2026-02-03 (S1).

Catalog row `jpl-jacc-titanium-deployable-spring` in [`../catalog.md`](../catalog.md). Process metal AM (titanium; process not stated, LPBF likely), material Ti-6Al-4V. **Fidelity C**: the envelope is stated (10 cm square, 3 cm stowed, 15 cm deployed, 498 g; S1) and the layout is read off the on-orbit still (S1 Fig. A); coil sizes, walls and the panel are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`jpl-jacc-titanium-deployable-spring.step`](jpl-jacc-titanium-deployable-spring.step), [`jpl-jacc-titanium-deployable-spring.stl`](jpl-jacc-titanium-deployable-spring.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [JPL 3D-Printed Part Springs Forward (PIA26706)](https://www.jpl.nasa.gov/images/pia26706-jpl-3d-printed-part-springs-forward/) (NASA JPL; Fig. A credit Proteus Space, 2026-02-26) | Caltech/JPL caption (cited only); Fig. A image credit Proteus Space (cited only) | about 10 cm on each side, 498 g, stows to just over 3 cm and extends to about 15 cm; titanium; hinge, panel, compression spring and two torsion springs in one part; three times fewer parts; Fig. A on-orbit still (square canister, hinged panel with a round hole, conical helical spring) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Envelope from S1 (stated): 10 cm on a side, 3 cm stowed, 15 cm deployed, 498 g.
2. S1 Fig. A (on-orbit still): a square canister, a panel hinged at one edge and swung open past vertical, and a
   conical helical spring of about five turns. A conical spring whose coils nest inside each other compresses to
   about one wire thickness, which is how 15 cm of travel stows in 3 cm.
3. Coil radii (42 mm at the base, 20 mm at the top), 3 mm wire, walls and panel are estimates from the still.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `side` | 100 mm | S1 (stated about 4 in / 10 cm on each side) | +-5 mm |
| `stowed_h` | 30 mm | S1 (stated just over 1 in / 3 cm packed height) | +-3 mm |
| `deployed_h` | 150 mm | S1 (stated about 6 in / 15 cm extended) | +-10 mm |
| `mass` | 498 g | S1 (stated 498 g, just over 1 lb) | +-1 g |
| `coil_r_base` | 42 mm | S1 Fig. A, the lowest coil nearly fills the canister (est.); a conical spring that nests flat explains the 3 cm stowed height | +-6 mm |
| `coil_r_top` | 20 mm | S1 Fig. A, the top coil about half the lowest (est.) | +-6 mm |
| `coil_turns` | 5 count | S1 Fig. A, about five turns | +-1 |
| `coil_wire` | 3 mm | S1 Fig. A, wire about 1/30 of the base coil (est.) | +-1 mm |
| `base_thk` | 4 mm | plausible, not published | unknown |
| `wall` | 3 mm | plausible, not published | unknown |
| `panel_thk` | 2.5 mm | plausible, not published | unknown |
| `panel_hole` | 48 mm | S1 Fig. A, a round hole about half the panel's width (est.) | +-10 mm |
| `panel_open_deg` | 100 deg | S1 Fig. A, panel swung up past vertical (est.) | +-15 deg |
| `torsion_coil_r` | 4.6 mm | plausible: two small torsion springs on the hinge (S1), size not published | unknown |
| `torsion_wire` | 1.2 mm | plausible, not published | unknown |

## What the evidence pins down

- a 10 cm square canister that stows to just over 3 cm and pops a spring to about 15 cm (S1)
- one printed part holding a hinge, a panel, a compression spring and two torsion springs (S1)
- a conical helical spring of about five turns standing on the canister floor and a panel hinged at one edge (S1 Fig. A)

## Still guessed

- coil diameters, wire section and pitch
- how the release latch holds the panel shut
- the printing process and alloy grade
- **Plausible, not from evidence:** canister base and wall thicknesses
- **Plausible, not from evidence:** the panel's size and hole
- **Plausible, not from evidence:** torsion spring size and position on the hinge
- **Plausible, not from evidence:** Ti-6Al-4V (S1 says titanium)

## Model and FT-1

- Bounding box 117.7 × 100.0 × 152.6 mm, volume 95.2 cm³ (421.5 g in Ti-6Al-4V by handbook density; 254.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.15x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.11 (up axis y, height 100.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.15 (up axis y, height 100.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.123 (up axis x, height 117.73 mm)
- Fine features: smallest wall 0.18 mm at 0.15 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.45 mm at 0.15 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the canister floor with the spring's bottom coil (100 x 100 mm, cut to 11 mm tall) does not fit; print the spring and hinge at 0.45x on the T3 plate lying down, or a full-size 11 mm-tall 100 x 45 mm half of the canister with the hinge and torsion springs

## Printing it on FT-1

Deployed, the part is about 100 x 120 x 150 mm; stowed it is 100 x 100 x 30 mm, still too tall and wide for FT-1
at full size. A full-size half-canister slice with the hinge barrel and one torsion spring (11 mm tall) fits the
T3 plate and tests the compliant features, though the 1.2 mm torsion wire is near FT-1's practical limit for a
free-standing coil. The conical spring alone could be printed at 0.25x on the D40 plate as a shape check.
