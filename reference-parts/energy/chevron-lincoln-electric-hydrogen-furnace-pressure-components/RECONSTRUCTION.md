# Chevron / Lincoln Electric WAAM Alloy 617 hydrogen-furnace header tee (one of four tees among eight parts): reconstruction

Header tee on a refinery hydrogen furnace (1,500 F, 300 psi): the damaged 800H tees could not be replaced in time for the restart after a 2022 turnaround, so four Alloy 617 tees were printed by WAAM, redesigned to about 840 lb, qualified to API 20S AMSL 3 and ASME Code Case 3020, and installed; the refinery restarted on schedule (S1-S3).

Catalog row `chevron-lincoln-electric-hydrogen-furnace-pressure-components` in [`../catalog.md`](../catalog.md). Process WAAM (gas metal arc AM, Alloy 617 wire), weld bevels machined, material Alloy 617. **Fidelity C**: Chevron's slides (S3, read in full) state that the parts were four tees on a hydrogen furnace header and that the redesigned tee weighs about 840 lb, and their half-section of the redesigned tee (slide 9) gives its shape and proportions: run, neck, cone, open end and two bosses. The section is scaled from the stated mass rather than a stated length, so lengths carry about +-5%; the run OD it gives (about 269 mm) is close to NPS 10. The run length and the positions of the row of bosses are from oblique views and plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`chevron-lincoln-electric-hydrogen-furnace-pressure-components.step`](chevron-lincoln-electric-hydrogen-furnace-pressure-components.step), [`chevron-lincoln-electric-hydrogen-furnace-pressure-components.stl`](chevron-lincoln-electric-hydrogen-furnace-pressure-components.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Chevron avoids refinery shutdown thanks to 3D printed replacement parts](https://3dprint.com/290876/chevron-avoids-refinery-shutdown-thanks-to-3d-printed-replacement-parts/) (3DPrint.com, 2022) | copyrighted, cited only | eight replacement parts printed from nickel alloy wire by WAAM at Lincoln Electric with Stress Engineering Services, together over 4,000 lb, in a month; the refinery restarted on schedule |
| S2 | [Lincoln Electric works with Chevron to accelerate refinery maintenance using Lincoln Electric's 3D metal printing solution (news release)](https://s203.q4cdn.com/573539267/files/doc_news/Lincoln-Electric-Works-With-Chevron-to-Accelerate-Refinery-Maintenance-Using-Lincoln-Electrics-3D-Metal-Printing-Solution-2022.pdf) (Lincoln Electric, 2022-04-26) | copyrighted, cited only | eight nickel alloy parts averaging about 3 ft (0.9 m) long and over 500 lb (226 kg) each, in 30 days |
| S3 | [Use case: 617 Ni-alloy, high temperature, pressure retaining (Lincoln Electric's talk at ORNL's AMMT workshop, May 2023, with Chevron's ICAM 2022 slides on the refinery job)](https://web.archive.org/web/20240526190232/https://ammt.ornl.gov/wp-content/uploads/2023/05/4_AMMT-Melfi-final-May-2023.pdf) (Lincoln Electric and Chevron, ORNL AMMT workshop; Internet Archive copy, 2023-05) | public workshop slides (Chevron and ASTM International copyright), cited only (figures measured, not copied) | Chevron's slides, read in full: a hydrogen furnace header needed four tees (Alloy 800H originals with Alloy 617 weldments, about 1,100-1,200 lb each) for a 2022 turnaround; service 1,500 F and 300 psi with a 20-year design life; redesigned overnight by FEA to about 840 lb because there was not enough wire for the original; Alloy 617; design per API 530 with API 20S and ASME Code Case 3020 (also ASME PTB-13-2021, ASTM B564 for tensile requirements); each piece dimensionally checked, 100% dye penetrant and phased-array UT; first article pressure tested at 6,000 psi, with local RT, elevated-temperature tensile and creep tests from a sacrificial part; API 20S AMSL 3 and Code Case 3020 qualification; delivered in just under four weeks. Slide 9's half-section of the redesigned tee is measured here; slide 20 (specimen map on the sacrificial article) shows the run with a row of four bosses. Slide numbers are Chevron's: slide 9 is PDF page 13, slide 15 page 19 and slide 20 page 24 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Chevron's slides (S3, Internet Archive copy, read in full) name the parts: four tees on a hydrogen furnace header, originally Alloy 800H at about 1,100-1,200 lb each, printed in Alloy 617 and redesigned overnight by FEA to about 840 lb.
2. Slide 9 shows a half-section of the redesigned tee, cut through the branch axis and across the run. Measured in its pixels: the run (outer 184 px, bore 142 px), a hub whose outer lines are tangent to the run, a neck (257 px outside, 193 px bore), a conical branch (outer half-angle 18.9 deg, inner 19.3 deg, wall about 30 px) opening to a 402 px land 437 px from the run axis, the wall tapering to the end face for a butt weld, and two bosses (one on the far side of the run, one on the hub).
3. The scale (`scale`, mm per pixel) is solved so the model weighs 840 lb at 8.36 g/cm3. That gives a run of about 269 mm OD with a 31 mm wall and a branch about 588 mm across at its open end; the run OD lands near NPS 10 (273.1 mm), a check the sources do not state.
4. Slide 20 (the specimen map on the sacrificial article) shows the run with a row of four bosses; the run length (2.6 run diameters) and the row's pitch are read from that foreshortened view and the hydrotest photo (slide 15), so they are plausible.
5. The other four of the eight parts are not described in the sources.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `model_mass` | 381 kg | computed from the model at 8.36 g/cm3 (Alloy 617); S3: about 840 lb (381 kg) |  |
| `scale` | 1.464 mm/px | solved so the model's mass matches S3's 840 lb | +-0.08 |
| `run_od` | 269.3 mm | S3 slide 9 (half-section of the redesigned tee), scaled to the stated 840 lb (close to NPS 10's 273.1 mm OD, which the sources do not name) | +-15 |
| `run_bore` | 207.8 mm | S3 slide 9 (half-section of the redesigned tee), scaled to the stated 840 lb | +-12 |
| `run_length` | 700.2 mm | est.: 2.6 run diameters, between the hydrotest photo (S3 slide 15, about 2.2) and the CAD view of slide 20 (about 3.3) | +-150 |
| `branch_end_od` | 588.4 mm | S3 slide 9 (half-section of the redesigned tee), scaled to the stated 840 lb | +-30 |
| `branch_end_bore` | 555 mm | S3 slide 9 (half-section of the redesigned tee), scaled to the stated 840 lb; the wall tapers to the end face for a butt weld | +-30 |
| `run_axis_to_branch_end` | 639.6 mm | S3 slide 9 (half-section of the redesigned tee), scaled to the stated 840 lb | +-30 |
| `end_land_length` | 82 mm | S3 slide 9 (half-section of the redesigned tee), scaled to the stated 840 lb | +-15 |
| `outer_cone_half_angle` | 18.9 deg | S3 slide 9 (angles need no scale) | +-1.5 |
| `inner_cone_half_angle` | 19.3 deg | S3 slide 9 | +-1.5 |
| `cone_wall` | 44.3 mm | S3 slide 9 (half-section of the redesigned tee), scaled to the stated 840 lb (normal to the wall) | +-6 |
| `neck_od` | 376.2 mm | S3 slide 9 (half-section of the redesigned tee), scaled to the stated 840 lb | +-15 |
| `neck_bore` | 282.5 mm | S3 slide 9 (half-section of the redesigned tee), scaled to the stated 840 lb | +-15 |
| `neck_length` | 76.1 mm | S3 slide 9 (half-section of the redesigned tee), scaled to the stated 840 lb | +-15 |
| `hub_od_at_run_axis` | 278.1 mm | S3 slide 9 (half-section of the redesigned tee), scaled to the stated 840 lb (outer lines tangent to the run) | +-15 |
| `boss_od` | 38.1 mm | S3 slide 9 (half-section of the redesigned tee), scaled to the stated 840 lb | +-6 |
| `boss_bore` | 17.6 mm | est.: an instrument or drain connection | +-6 |
| `boss_count` | 5 count | S3: four in a row along the run (slide 20) and one on the hub (slide 9) |  |
| `boss_pitch` | 188.5 mm | est. from the foreshortened view of slide 20 | +-60 |

## What the evidence pins down

- the part type: a tee on a hydrogen furnace header, one of four (S3)
- the redesigned tee's mass, about 840 lb, against 1,100-1,200 lb for the 800H original (S3)
- the shape and proportions: run, hub, neck, conical branch with a weld taper at its open end, two bosses (S3 slide 9) and a row of four bosses along the run (S3 slide 20)
- Alloy 617 by WAAM, 1,500 F and 300 psi, 20-year design life; API 530 with API 20S and ASME Code Case 3020; first article pressure tested at 6,000 psi (S3)
- eight parts averaging about 3 ft and over 500 lb (S1, S2)

## Still guessed

- the absolute scale (from the mass, about +-5%)
- the run length and the bosses' positions along it
- the as-printed surface and machining allowance (S3 says surfaces were not fully machined)
- the other four of the eight parts
- **Plausible, not from evidence:** the run length (2.6 run diameters) and the plain run ends
- **Plausible, not from evidence:** the pitch and angle of the row of four bosses along the run
- **Plausible, not from evidence:** the short reducer from the neck bore down to the run bore inside the hub
- **Plausible, not from evidence:** the boss bores

## Model and FT-1

- Bounding box 700.2 × 588.2 × 808.2 mm, volume 45576.3 cm³ (381017.6 g in Alloy 617 by handbook density; 121688.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0255x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0187 (up axis y, height 588.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0255 (up axis y, height 588.2 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0214 (up axis x, height 700.2 mm)
- Fine features: smallest wall 0.26 mm at 0.0255 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.449 mm at 0.0255 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: not an FT-1 part: about 0.8 m and 380 kg; print/cone-wall-slab-11mm, a full-size 63 x 11 x 47 mm slab through the 44 mm cone wall, fits T3 lying on its side

## Printing it on FT-1

At about 0.8 m and 380 kg, this tee is a WAAM part far outside FT-1's scale. Its value in this catalog is the qualification
route (API 530 with API 20S AMSL 3 and ASME Code Case 3020, a 6,000 psi first-article test and creep tests from a sacrificial
part, per S3) and the alloy. A full-size slab through its 44 mm cone wall printed on FT-1 in a nickel alloy would compare
microstructures only, not the WAAM bead structure.
