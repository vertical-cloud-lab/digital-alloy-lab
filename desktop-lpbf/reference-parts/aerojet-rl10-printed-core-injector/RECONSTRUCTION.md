# Aerojet Rocketdyne RL10 core main injector, SLM (XR708, 2016): RL10-style 216-element envelope: reconstruction

Main injector of the RL10 LOX/hydrogen upper-stage engine (Centaur, Delta Cryogenic Second Stage); in March 2016 Aerojet Rocketdyne fired an RL10 development engine (XR708) with a core main injector made by selective laser melting, under the RL10 Additive Manufacturing Study with the US Air Force and NASA Glenn (S1, S4). The injector feeds a tube-wall chamber of about 10.3 in diameter through 216 coaxial elements round a central spark igniter (S3).

Catalog row `aerojet-rl10-printed-core-injector` in [`../catalog.md`](../catalog.md). Process LPBF, material IN625. **Fidelity D**: nothing about the printed unit's geometry is public; the envelope and element count follow NASA's description of the RL10A-3-3A injector (S3), with the ring layout, element sizes, dome and manifold estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`aerojet-rl10-printed-core-injector.step`](aerojet-rl10-printed-core-injector.step), [`aerojet-rl10-printed-core-injector.stl`](aerojet-rl10-printed-core-injector.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Aerojet Rocketdyne tests 3D printed injector in upper stage engine](https://www.spacedaily.com/reports/Aerojet_Rocketdyne_tests_3D_printed_injector_in_upper_stage_engine_999.html) (SpaceDaily, 2016-03-11) | copyrighted, cited only | the event: SLM core main injector on the XR708 RL10 development engine |
| S3 | [RL10A-3-3A Rocket Engine Modeling Project (NASA TM-107318)](https://ntrs.nasa.gov/citations/19970010379) (NASA Lewis (Glenn) Research Center, 1997-01) | US government work (public domain) | section 2.5 and appendix E: 216 coaxial elements (outer row hydrogen only, 162 with LOX ribbon swirlers, inner row plain), central augmented spark igniter, transpiration-cooled Rigimesh face; Table 2.5.1 chamber 5.13 and throat 2.47 (inches, read as radii, see method) |
| S4 | [Rocket engine's core main injector built using additive manufacturing completes tests](https://www.laserfocusworld.com/industrial-laser-solutions/article/14217026/rocket-engines-core-main-injector-built-using-additive-manufacturing-completes-tests) (Laser Focus World, 2016-03-16) | copyrighted, cited only | same event: SLM core main injector, XR708, RAMS program with the US Air Force and NASA Glenn |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Element count and kinds, the central igniter and the Rigimesh face from S3 (NASA TM-107318).
2. Chamber diameter: S3 Table 2.5.1 prints 'chamber diameter 5.13 in, throat diameter 2.47 in'. Read as
   diameters these give a 4.3 klbf engine at the stated 482 psia; read as radii they give 17 klbf, the
   RL10A-3-3A's thrust, so the radii reading (10.26 in chamber) is used.
3. Ring layout estimated: rings of 6k elements at 0.6k in (k = 1..8) give 216 with equal 0.63 in spacing and an
   outer row of 48, matching 216 = 48 hydrogen-only + 162 swirled + 6 plain.
4. Element sizes from flow (about 30 lbm/s LOX over 168 elements at about 50 psi drop), dome and manifold are
   plausible (D).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chamber_dia` | 260.604 mm | S3 Table 2.5.1 lists 'chamber diameter 5.13 in, throat diameter 2.47 in'; taken as radii (see method) — with radii the throat area is 19.2 in2 and Cf 1.85 x 482 psia x 19.2 in2 = 17 klbf, the RL10A-3-3A's thrust; with diameters it would be 4.3 klbf | +-0.1 in |
| `elements` | 216 count | S3 section 2.5 (stated) | exact |
| `h2_only_row` | 48 count | est.: S3 says the outer row injects hydrogen only; 216 - 162 swirled - inner row 6 leaves 48 for it | +-6 |
| `ring_layout` | rings of 6k at r = 0.6k in, k = 1..8 mm | est.: equal spacing (about 0.63 in) that reproduces 216 = 6 + 162 + 48 | unknown |
| `lox_bore` | 2.4 mm | est.: 168 LOX elements share about 30 lbm/s (S3) at about 50 psi drop | +-0.6 |
| `post_od` | 4.1 mm | est. | +-0.8 |
| `fuel_gap` | 0.75 mm | est.: hydrogen annulus | +-0.3 |
| `h2_hole` | 3 mm | est.: outer-row hydrogen holes | +-1 |
| `asi_port` | 19.05 mm | est.: center augmented spark igniter port (S3 places it at the face center) | +-0.25 in |
| `faceplate_t` | 6.35 mm | est.: drawn solid; the real face is porous Rigimesh (S3) | +-0.1 in |
| `flange_od` | 330.2 mm | est.: bolt flange to the tube-bundle chamber | +-1 in |
| `dome_h` | 76.2 mm | est.: LOX dome height | +-1 in |
| `lox_inlet` | 50.8 mm | est.: LOX inlet bore | +-0.5 in |

## What the evidence pins down

- 216 coaxial elements: an outer hydrogen-only row, 162 swirled LOX elements and a plain inner row, round a central augmented spark igniter (S3)
- chamber diameter about 10.3 in (S3, read as radius 5.13 in)

## Still guessed

- which parts the printed 'core' covers (elements and manifolds are the likely scope)
- all sizes except the chamber diameter
- **Plausible, not from evidence:** everything specific to the printed core (S1 and S4 give no geometry): element ring layout, element sizes, plenums, LOX dome, inlet manifold, flange and bolts
- **Plausible, not from evidence:** material: the catalog row's Inconel is unconfirmed for the XR708 unit; IN625 is used for the mass estimate
- **Plausible, not from evidence:** the porous Rigimesh face drawn as a solid plate

## Model and FT-1

- Bounding box 331.4 × 331.0 × 151.2 mm, volume 2339.2 cm³ (19742.7 g in IN625 by handbook density; 6245.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0996x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0731 (up axis z, height 150.55 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0996 (up axis z, height 150.55 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.063 (up axis z, height 150.55 mm)
- Fine features: smallest wall 0.0847 mm at 0.0996 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.75 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.0747 mm at 0.0996 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 35 mm-wide, 15 mm-tall face segment with 7-9 coaxial elements and the hydrogen plenum, on the D40 plate

## Printing it on FT-1

At 330 mm across the envelope needs about 0.10 scale for FT-1. A full-size face segment (2.4 mm LOX bores in
4.1 mm posts, 0.75 mm hydrogen gaps) fits the D40 plate; the 0.75 mm annulus is near FT-1's powder-clearing
limit (est.).
