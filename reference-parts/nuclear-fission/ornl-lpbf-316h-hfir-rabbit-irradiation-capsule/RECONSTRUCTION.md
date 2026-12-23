# HFIR irradiation capsule ('rabbit'): LPBF 316H housing with two printed end caps (solid and perforated): reconstruction

Sealed pressure and containment barrier that holds materials test specimens and their holder in helium during irradiation in HFIR; replaces the conventionally machined and welded aluminum rabbit, of which HFIR uses up to about 600 per year [S1][S2]

Catalog row `ornl-lpbf-316h-hfir-rabbit-irradiation-capsule` in [`../catalog.md`](../catalog.md). Process LPBF, material 316H. **Fidelity B**: The housing OD (~11 mm), bore (9.520 mm), end counterbore (10.00 mm) and cap OD (9.95 mm) are stated in S1, the 64 mm standard length in S6 (S1 Fig. 1: ~63.5 mm), and the component masses are tabulated (S1 App. A). The end cap's profile (rim, weld-relief groove, central boss) is scaled from S1's SEM cross section with its 2 mm scale bar, so that detail is grade C.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-lpbf-316h-hfir-rabbit-irradiation-capsule.step`](ornl-lpbf-316h-hfir-rabbit-irradiation-capsule.step), [`ornl-lpbf-316h-hfir-rabbit-irradiation-capsule.stl`](ornl-lpbf-316h-hfir-rabbit-irradiation-capsule.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Qualification of an Additively Manufactured Irradiation Capsule for the High Flux Isotope Reactor (ORNL/TM-2025/3953)](https://www.osti.gov/biblio/2588255 (full text https://www.osti.gov/servlets/purl/2588255)) (Oak Ridge National Laboratory, DOE-NE AMMT program, 2025-07) | US-gov public domain | Fig. 1 schematic of a standard HFIR rabbit; Fig. 2 24 housings and 22 end caps after removal, counterbores; Fig. 3 assembled capsules and weld cross section; Fig. 4 capsule R2-13 after ~1 dpa; Appendix A irradiation fabrication file (bore, holder OD, gas gap, facility, fluence, component masses) |
| S2 | [3D-printed steel capsules endure nuclear reactor testing](https://www.ornl.gov/news/3d-printed-steel-capsules-endure-nuclear-reactor-testing) (Oak Ridge National Laboratory (news release), 2025-07-18) | US-gov public domain | photo caption: 40 capsules printed on one square build plate; two capsules tested in HFIR for a month-long irradiation |
| S3 | [Oak Ridge National Laboratory Creates First 3-D Printed Rabbit Capsule for Use in Test Reactor](https://www.energy.gov/ne/articles/oak-ridge-national-laboratory-creates-first-3-d-printed-rabbit-capsule-use-test-reactor) (US DOE Office of Nuclear Energy, 2025-01-15) | US-gov public domain | first insertion of a printed capsule in HFIR for nearly a month |
| S5 | [Four ways 3D-printing innovations are fueling the future of nuclear energy](https://www.ornl.gov/news/four-ways-3d-printing-innovations-are-fueling-future-nuclear-energy/) (Oak Ridge National Laboratory (news feature), 2025-07-23) | US-gov public domain | 316H capsules sealed and pressure tested to 6,000 psi before HFIR insertion; 40 capsules on one board (photo) |
| S4 | [Additively Manufactured Pressure Limiting Irradiation Capsule for the High Flux Isotope Reactor (ORNL/TM-2025/4179)](https://www.osti.gov/biblio/3002136 (full text https://www.osti.gov/servlets/purl/3002136)) (Oak Ridge National Laboratory, DOE-NE AMMT program, 2025-09) | US-gov public domain | Fig. 3 PLS schematic and wall variants; Table 1 PLS wall dimensions; Fig. 4 dilation of 40 capsules; Fig. 5 48 full-length capsules; Fig. 8 burst pressures; Fig. 9 20 component sets on one plate; Fig. 10 EB-welded caps; Fig. 12 prototypic capsule components |
| S6 | [AMMT FY23 HFIR Irradiation Test Matrix - Supported by the Design of a Miniature Bend Bar Irradiation Vehicle (ORNL/TM-2023/3037)](https://www.osti.gov/biblio/1996657) (Oak Ridge National Laboratory, 2023-08) | US-gov public domain | standard HFIR rabbit capsules are 64 mm long aluminum cylinders; housing inner diameter 9.519 mm in the thermal models |
| S7 | [Advanced Materials and Manufacturing Technologies (AMMT) program roadmap, 2025 update](https://doi.org/10.2172/3001694) (US DOE Office of Nuclear Energy, AMMT program (national laboratory report), 2025) | US-gov public domain | states that a printed 316H specimen capsule completed the HFIR insertion-qualification sequence as a safety-critical HFIR pressure boundary, the first AM component reported qualified for that role (found by the Edison advanced-reactors run, edison/advanced-reactors) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Axisymmetric model of the welded capsule (printed upright, S2 shows 40 capsules standing on one plate; laid along x here for the render). The housing is a 64 mm tube, 11.0 mm OD over the 9.520 mm bore, counterbored to 10.00 mm at both ends to the cap length. Both caps are seated in the counterbores with their flat face toward the specimens; the outer face has the thin rim that the autogenous TIG weld fuses to the housing end, an annular weld-relief groove and a central boss, all scaled from the SEM section in S1 Fig. 3b (2 mm scale bar). The caps are modeled at the counterbore diameter so the welded assembly is one solid; the perforated (top) cap keeps its backfill hole open as printed. The specimen holder (9.15 mm OD) is not modeled.

Mass check at 7.95 g/cm3: the modeled housing is 11.73 g against 10.83-10.85 g weighed (S1 App. A), and one cap 1.78 g against 1.76-1.79 g. The cap profile scaled from the SEM matches its weighed mass; the housing is +8 %, which an OD of about 10.9 mm (within "around 11 mm") would close.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `housing_od` | 11 mm | S1 Sec. 2 (stated 'around 11 mm') and S1 Fig. 1 ('~11 mm') — housing OD | +-0.2 |
| `housing_bore_id` | 9.52 mm | S1 App. A (stated 9.520 mm for R2-13 and R2-15); S6 uses 9.519 mm in the thermal models — housing bore ID (sets the 0.185 mm gas gap to the holder) | +-0.01 |
| `housing_wall_thickness` | 0.55 mm | S1 Sec. 2 (stated: the 0.55 mm trial wall was chosen) — recorded, not used directly: with the stated 11 mm OD and 9.52 mm bore the modeled wall is 0.74 mm (see method) | +-0.05 |
| `end_counterbore_id` | 10 mm | S1 Sec. 2 (stated 10.00 mm) — end counterbore ID | +-0.01 |
| `end_cap_od` | 9.95 mm | S1 Sec. 2 (stated: best-fit printed cap OD) — modeled at the 10.00 mm counterbore so the welded cap fuses with the housing (0.025 mm radial clearance closed) | +-0.01 |
| `specimen_holder_od` | 9.15 mm | S1 App. A (stated) — specimen holder OD (mating part, not modeled) | +-0.01 |
| `overall_capsule_length` | 64 mm | S6 (standard HFIR rabbit length, stated) applied to the AM rabbit, which replicates the standard design [S1]; S1 Fig. 1 gives ~63.5 mm; S1 Fig. 4c side view scaled against the 11 mm OD gives 62 +-3 mm — overall capsule length (housing with flush caps) | +-3 |
| `cap_length` | 3.49 mm | S1 Fig. 3b SEM cross section, scaled from its 2 mm scale bar (bottom face to boss top) — end cap length = counterbore depth | +-0.2 |
| `cap_base_t` | 1.95 mm | S1 Fig. 3b SEM, scaled from the 2 mm scale bar (cap bottom face to groove floor) — solid base of the cap under the groove | +-0.15 |
| `cap_lip_w` | 0.49 mm | S1 Fig. 3b SEM, scaled from the 2 mm scale bar — radial width of the cap rim that is fused to the housing end | +-0.1 |
| `cap_groove_w` | 1.32 mm | S1 Fig. 3b SEM, scaled from the 2 mm scale bar; S1 Fig. 3a photo shows the same ring groove — radial width of the annular weld-relief groove | +-0.15 |
| `cap_boss_d` | 6.3 mm | S1 Fig. 3b SEM (5.9-6.3) and S1 Fig. 3a photo (~0.58 of the OD), scaled — central boss diameter | +-0.4 |
| `backfill_hole_d` | 0.5 mm | est.: S1 Fig. 3a shows a pin-size hole in the perforated cap, ~0.04 of the cap face across — helium backfill perforation (later closed by a weld bead) | +-0.2 |
| `housing_mass` | 10.83 g | S1 App. A (stated 10.831 and 10.852 g) — housing mass | +-0.02 |
| `two_end_caps_mass` | 3.56 g | S1 App. A (stated 3.565 and 3.547 g; solid caps 1.794/1.785 g, perforated 1.771/1.762 g) — two end caps mass | +-0.02 |

## What the evidence pins down

- housing OD ~11 mm, bore 9.520 mm, counterbores 10.00 mm, cap OD 9.95 mm (S1, stated)
- overall length 64 mm for the standard rabbit the AM design replicates (S6), checked against S1 Fig. 1 and the side view S1 Fig. 4c
- end cap profile: a flat inner face, a thin rim fused to the housing end by the autogenous TIG weld, an annular groove and a central boss (S1 Fig. 3a-b)
- component masses: housing 10.83 g, caps 1.76-1.79 g each (S1 App. A), used as a check below

## Still guessed

- the housing wall: S1 states a 0.55 mm wall was chosen, but an 11 mm OD over the 9.520 mm bore of S1 App. A gives 0.74 mm; the model keeps the stated OD and bore, and its housing mass is within 8 % of the weighed one (a 0.55 mm wall would be 16-22 % light)
- the exact length (64 mm standard; +-3 mm)
- the backfill hole diameter
- the weld bead shape (caps modeled fused flush with the housing ends)
- **Plausible, not from evidence:** the 0.5 mm helium backfill hole size (S1 shows a pin-size hole; size not stated)

## Model and FT-1

- Bounding box 64.0 × 11.0 × 11.0 mm, volume 1.9 cm³ (15.3 g in 316H by handbook density; 5.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1 (up axis z, height 10.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.551 (up axis y, height 11.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.32 (up axis y, height 11.0 mm)
- Fine features: smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: one end, full size: the top 15 mm of the housing with the perforated cap seated, upright on the D25 plate (11 mm across)

## Printing it on FT-1

The capsule is 11 x 11 x 64 mm, so it fits the T3 plate full size only lying down, which puts the 9.5 mm bore roof in overhang. Print it the way ORNL did instead, upright: on FT-1 that means a full-size end section, the last 15 mm of the housing with its counterbore, upright on D25, and the end caps on their flat faces (10 mm across, 3.5 mm tall). The 0.5 mm wall at the counterbore is near FT-1's resolution and the 0.5 mm backfill hole will need drilling out.
