# Sierra Turbines unicore (Aurelius Mk1 combustor core), 61 parts in one, Hastelloy X on a Velo3D Sapphire: reconstruction

Combustor core of Sierra Turbines' 20 kW-class Aurelius microturbine (for UAV propulsion, range extenders and APUs): casing, compressor deswirl vanes, annular combustor liner and shaft tunnel consolidated from 61 parts into one Hastelloy X print, aimed at a 40x longer time between overhaul than small turbines' usual 40-50 h (S1, S2).

Catalog row `sierra-turbines-unicore-combustor` in [`../catalog.md`](../catalog.md). Process LPBF (Velo3D Sapphire, support-free), material Hastelloy X. **Fidelity C**: outside size scaled from the 315 mm Sapphire build plate in Velo3D's photo (S2 p.1, +-20 %); layout (barrel casing, front vane ring, annular liner with dilution holes, central tunnel) from the cutaway and front-face photos (S2 p.2, p.4); internal sizes and counts are estimates; the lattice and cooling channels are not drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`sierra-turbines-unicore-combustor.step`](sierra-turbines-unicore-combustor.step), [`sierra-turbines-unicore-combustor.stl`](sierra-turbines-unicore-combustor.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [This 3D Printed Turbine Replaced 61 Parts With 1: Here Is What That Means](https://additivemanufacturing.media/articles/one-3d-printed-turbine-replaced-61-parts-with-1-here-is-what-that-means) (Additive Manufacturing Media, ) | copyrighted, cited only | 61 parts to 1; cross-section photo credited to Velo3D |
| S2 | [Sierra Turbines VELO3D case study](https://cdn.goengineer.com/Sierra%20Turbines_VELO3D%20Case%20Study%20final.pdf) (Velo3D (hosted by GoEngineer), 2020) | copyrighted, cited only | p.1 photo: two printed combustors on the Sapphire build plate; p.2 cutaway photo (liner with dilution holes, vane ring, lattice, central tunnel); p.4 photo of the front face (vane ring, hub, rim holes, side boss); text: Hastelloy X, 61 parts consolidated, walls under 1 mm in places, hundreds of small holes, dozens of internal cooling channels, about 50 h to print, about 50 % lighter |
| S3 | [Sapphire metal AM system specifications](https://web.archive.org/web/20251213123912/https://velo3d.com/case_studies/sierra-turbines-drives-innovation-for-microturbines/) (Velo3D, 2020) | copyrighted, cited only | Sapphire build volume 315 mm diameter x 400 mm (machine spec, used for scale) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Scale: S2 p.1 shows two printed cores on a Sapphire build plate, 315 mm across (S3) and 765 px wide in an
   800 px copy. The rear core, about mid-depth on the plate, is 235 px across: about 97 mm (+-20 %); its length
   is about 1.15 x that.
2. Layout from S2 p.2 (cutaway) and p.4 (front face): barrel casing; ring of about 24 thin vanes between the hub
   (0.65 x the casing radius) and the casing; annular liner with rows of round holes; central tunnel (0.2 x OD);
   small holes round the rim; a side boss.
3. Liner radii, wall thicknesses (1.0 mm liner, S2: some walls under 1 mm), hole counts and the deswirl vane
   profile (13 mm chord, 55 deg turning) are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_ref` | 315 mm | S3: Sapphire build plate diameter (the plate under the parts in S2 p.1) | +-0 |
| `od` | 97 mm | S2 p.1, rear combustor 235 px across at about the plate's mid depth | +-20 % |
| `length` | 112 mm | S2 p.1, about 1.15 x the OD (top seen at a slight angle) | +-20 % |
| `casing_wall` | 2 mm | est. | +-0.7 |
| `liner_wall` | 1 mm | S2 text: some walls under 1 mm; est. 1.0 | +-0.3 |
| `liner_outer_r` | 32.2 mm | S2 p.2 and p.4: inner edge of the vane ring about 0.65 x the casing radius | +-4 |
| `liner_inner_r` | 16.2 mm | S2 p.2, inner liner wall about 0.33 x the casing radius | +-3 |
| `tunnel_r` | 9.5 mm | S2 p.4, central bore about 0.2 x OD | +-2 |
| `vane_count` | 24 count | S2 p.4, about 16 vanes visible on two-thirds of the ring | +-3 |
| `vane_chord` | 13 mm | est. from S2 p.2 | +-4 |
| `vane_tmax` | 1.2 mm | est.: 'thin air foils' (S2) | +-0.4 |
| `vane_te` | 0.5 mm | est. | +-0.2 |
| `vane_turn` | 55 deg | est.: deswirl from the compressor | +-15 deg |
| `dome_holes` | 16 count | plausible (S2 shows a lattice-like dome at the back) | unknown |
| `dilution_outer` | 16 count | S2 p.2, a row of round holes per row on the outer liner (est. count) | +-4 |
| `dilution_dia` | 4 mm | S2 p.2, holes about 0.04 x OD | +-1.5 |
| `rim_holes` | 16 count | S2 p.4, small holes round the front rim | +-4 |
| `rim_hole_dia` | 2.2 mm | S2 p.4 | +-0.8 |
| `side_boss` | 10 mm | S2 p.4, boss with a port on the casing side (fuel or igniter) | +-3 |

## What the evidence pins down

- about 97 mm across and 112 mm long (S2 p.1 against the 315 mm Sapphire plate, +-20 %)
- one part: barrel casing, vane ring between hub and casing, annular liner with rows of round holes, central tunnel, rim holes, side boss (S2 photos)
- Hastelloy X; walls under 1 mm in places; 61 parts consolidated; about 50 h to print (S2)

## Still guessed

- internal radii and wall thicknesses
- the lattice geometry (nTopology, spatially varying)
- fuel injection features
- the castellated ring at the back seen in S2 p.1
- **Plausible, not from evidence:** the flow path read from the photos: compressor air through the front deswirl vanes, back along the casing, into the liner through the dome and dilution holes, hot gas forward to a turbine at the front center
- **Plausible, not from evidence:** the perforated back dome standing in for the 'smooth lattice' (S2 p.2)
- **Plausible, not from evidence:** vane profile and count, dilution-hole rows and counts, side boss function
- **Plausible, not from evidence:** the dozens of internal cooling channels S2 mentions (not drawn)

## Model and FT-1

- Bounding box 99.9 × 97.0 × 113.0 mm, volume 140.5 cm³ (1154.8 g in Hastelloy X by handbook density; 375.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.155x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.113 (up axis y, height 96.97 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.155 (up axis y, height 96.97 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.144 (up axis y, height 96.97 mm)
- Fine features: smallest wall 0.0774 mm at 0.155 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.34 mm at 0.155 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the front vane ring with the hub disc (97 mm across, 12 mm tall) needs a 0.36x print on the D40 plate; full size, a 6-vane, 11 mm-tall sector on the T3 plate

## Printing it on FT-1

At 97 x 112 mm the core is far beyond FT-1 whole. Full size, an 11 mm-tall slice of the front vane ring
(six vanes with hub and casing walls) fits the T3 plate and tests the thin (0.5-1.2 mm) airfoils that S2 says
broke on other printers. A full-size 11 mm ring of the liner with one row of dilution holes (64 mm across) is too
wide for the D40 plate; a 90 deg arc of it fits the T3 plate. Hastelloy X is the real alloy.
