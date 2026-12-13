# NASA MSFC LOX/methane gas generator injector PG056 (20 FOF impinging elements, LPBF Inconel 718): reconstruction

Injector of a 22,000 lbf-class LOX/methane gas generator (a turbine-drive hot-gas source) that MSFC printed complete, impinging orifices included: 20 fuel-oxidizer-fuel triplets on a 1.8 in face around a direct spark igniter, 1,200 psia. Hot-fired with a workhorse chamber in summer 2017 with good temperature uniformity but lower performance than predicted, to be fixed by resizing orifices (S1).

Catalog row `nasa-lox-ch4-gas-generator-injector-pg056` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity C**: face diameter (1.8 in) and element count/type are stated in S1 Table 1; the orifice rings, igniter recess, pilot and 12-bolt flange are scaled from the S1 Fig. 7 face photo using the face; the body behind the flange is not shown anywhere and is plausible (D).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-lox-ch4-gas-generator-injector-pg056.step`](nasa-lox-ch4-gas-generator-injector-pg056.step), [`nasa-lox-ch4-gas-generator-injector-pg056.stl`](nasa-lox-ch4-gas-generator-injector-pg056.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA Marshall Space Flight Center, 2018) | US government work, NTRS determination PUBLIC_USE_PERMITTED | Table 1 (PG056: FOF, 20 elements, Dc 1.8 in, 1,200 psia, Inco 718); p. 11 text (fully AM impinging injector for a 22 klbf LOX/CH4 gas generator, printed FOF orifices, direct spark ignition; performance below target, orifice resize planned); Fig. 7 face photo; Fig. 11 water flow and hot fire |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20180006344-fig7-pg056.jpg`](ref-ntrs-20180006344-fig7-pg056.jpg): S1 Fig. 7, the PG056 LOX/methane gas generator injector face (S1; US government work, public use permitted (NTRS))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated (S1 Table 1): FOF, 20 elements, Dc 1.8 in, 1,200 psia, Inconel 718.
2. Face photo (S1 Fig. 7, near face-on): the dark face disc (167 px) is set to 1.8 in; flange, bolt circle, holes
   and pilot ring scaled from it. Three rings of about 20 orifices each sit at 0.45, 0.62 and 0.80 R; they are
   drawn as radial fuel-ox-fuel triplets with the fuel jets aimed at the ox jet 8 mm off the face (est.).
3. Body behind the flange, inlets and internal plenums are plausible (D).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `face_dia` | 45.72 mm | S1 Table 1, Dc (stated 1.8 in), taken as the dark as-printed face disc | +-0.02 in |
| `elements` | 20 count | S1 Table 1 (stated), FOF triplets | exact |
| `flange_od` | 92.964 mm | S1 Fig. 7 face photo: flange about 340 px vs 167 px for the face | +-0.3 in |
| `bolts` | 12 count | S1 Fig. 7 (counted) | exact |
| `bolt_circle` | 79.502 mm | S1 Fig. 7, holes at 145 px from the center | +-0.15 in |
| `bolt_hole` | 9.144 mm | S1 Fig. 7, 33 px holes | +-0.05 in |
| `pilot_od` | 54.61 mm | S1 Fig. 7, bright ring round the face (pilot into the chamber, est.) | +-0.1 in |
| `pilot_len` | 6 mm | est.: pilot length | +-3 |
| `flange_t` | 16 mm | est.: flange thickness for 1,200 psia with 12 bolts | +-5 |
| `fuel_r_in` | 0.45 x face radius | S1 Fig. 7 zoom, inner ring of small holes at 0.45 of the face radius | +-0.05 |
| `ox_r` | 0.62 x face radius | S1 Fig. 7 zoom, ring of larger holes at 0.62 R | +-0.05 |
| `fuel_r_out` | 0.8 x face radius | S1 Fig. 7 zoom, outer ring of small holes at about 0.80-0.85 R | +-0.05 |
| `ox_orifice` | 1.1 mm | S1 Fig. 7 zoom, larger holes about 16 of 670 px across the face | +-0.3 |
| `fuel_orifice` | 0.8 mm | S1 Fig. 7 zoom, smaller holes about 12 of 670 px | +-0.3 |
| `impinge_dist` | 8 mm | est.: impingement 8 mm off the face (water-flow fans in S1 Fig. 11 form close to the face) | +-4 |
| `igniter_cup` | 0.4 x face dia | S1 Fig. 7 zoom, central igniter recess 0.40 of the face | +-0.04 |
| `igniter_cup_depth` | 6 mm | est.: recess depth (spark plug tip visible inside) | +-3 |
| `plug_thread` | 14 mm | est.: 14 mm spark plug in the rear boss | +-2 |
| `body_d` | 70 mm | est.: manifold body behind the flange (not shown in any photo) | +-15 |
| `body_len` | 38 mm | est. | +-15 |

## What the evidence pins down

- 20 FOF elements on a 1.8 in face (S1 Table 1)
- three rings of orifices round a central spark-igniter recess, a pilot ring and a 12-bolt flange about 2 x the face (S1 Fig. 7)

## Still guessed

- flange thickness
- everything behind the face
- which ring is fuel and which is oxidizer
- **Plausible, not from evidence:** the manifold body, inlet bosses and their routing behind the flange (no photo of the back)
- **Plausible, not from evidence:** the impingement distance and the radial FOF layout (fuel holes on the inner and outer rings aimed at the middle ox ring)
- **Plausible, not from evidence:** orifice diameters (photo shows dots only)
- **Plausible, not from evidence:** spark plug size

## Model and FT-1

- Bounding box 93.1 × 93.1 × 75.1 mm, volume 191.7 cm³ (1570.3 g in IN718 by handbook density; 511.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.2x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.147 (up axis z, height 75.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.2 (up axis z, height 75.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.2 (up axis z, height 75.0 mm)
- Fine features: smallest wall 0.2 mm at 0.2 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.16 mm at 0.2 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole face region at full size: the central 36 mm of the 46 mm face with its triplets and igniter recess, 15 mm tall, on the D40 plate

## Printing it on FT-1

The flange (93 mm) and body put the whole injector at about 0.27 scale on FT-1. A full-size face core (36 mm of
the 46 mm face with 0.8 and 1.1 mm angled orifices and the plenum behind) fits the D40 plate; angled 0.8 mm
orifices are exactly where NASA found printed impinging injectors hardest (S1).
