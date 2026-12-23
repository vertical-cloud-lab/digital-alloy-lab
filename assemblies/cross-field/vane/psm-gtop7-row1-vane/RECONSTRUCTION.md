# Row-1 turbine vane, 501F class (SGT6-5000F), the part PSM's GTOP7 prints in its own (proprietary) nickel superalloy: reconstruction

First-stage turbine vane (nozzle) of a 501F-class heavy-duty gas turbine: 32 of them turn the 1,316 C gas leaving the combustor's transition ducts onto the first rotor. PSM's GTOP7 upgrade replaces them with vanes printed in its own (proprietary) nickel superalloy (S2, S3).

Catalog row `psm-gtop7-row1-vane` in [`../catalog.md`](../catalog.md). Process Powder bed fusion (PSM's route not stated; LPBF assumed, as in S2's study), material nickel superalloy (PSM; not public). **Fidelity C**: the flow path (hub and tip diameters 66.61 and 79.70 in) and the count (32 single-vane segments) are stated in EPRI 1011622 (S1); the mean section is digitized from its Fig. 2-5 and scaled two independent ways (the pitch, and Fig. 2-7's surface lengths), which agree within 2.7 %; shrouds, rails and cavities are scaled from its Fig. 1-1 and 1-2 photos by the stated span. This is the 501FC row-1 vane that PSM's AM vane replaces in the same flow path; PSM's own airfoil, segmentation and in-wall cooling are not published, so the cooling is drawn as plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`psm-gtop7-row1-vane.step`](psm-gtop7-row1-vane.step), [`psm-gtop7-row1-vane.stl`](psm-gtop7-row1-vane.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Siemens-Westinghouse W501FC First Stage Nozzle Analysis (report 1011622)](https://restservice.epri.com/publicdownload/000000000001011622/0/Product) (EPRI, 2005) | free public download, copyrighted, cited only | sec. 1: 32 single-vane segments, removable, each on an inner casing; three impingement inserts (core plugs) in three cavities, showerhead and pressure- and suction-side film cooling, trailing-edge pin fins; Table 1-1: 767 cooling holes (138 showerhead, 242 suction side, 267 pressure side, 30 trailing-edge pin-fin slots, 52 outer and 38 inner shroud); Table 2-1: stage-1 nozzle hub and tip diameters 66.61 and 79.70 in at inlet and exit; sec. 2: firing temperature 2,400 F (1,316 C), 180 MW; Fig. 1-1 and 1-2: photos of the nozzle, its shrouds, the three cavities and inserts; Fig. 2-5: CFD mesh at the mean section (digitized); Fig. 2-7: film coefficient against distance along the airfoil, -9.8 in (pressure side) to +11.8 in (suction side); sec. 1: inner fillet crack over 11.0 in (279 mm) on a part with about 150 starts |
| S2 | [Options for improving performance of additively manufactured nickel-base superalloys for gas turbine applications](https://doi.org/10.1115/gt2023-102648) (EPRI, Alloyed and ORNL, ASME Turbo Expo GT2023-102648, 2023) | copyrighted, cited only | PSM GTOP7 row-1 AM guide vanes in two SGT6-5000F units: more than 25,000 h, planned life about 32,000 h (as cited in the energy field thread, PR 618). It does not say what the vanes are made of; it calls ABD-900AM "a potential candidate material to further expand AM opportunities" (accepted manuscript, OSTI 1999065) |
| S3 | [Special Closed Sessions: PSM](https://www.ccj-online.com/ccj-65/special-closed-sessions-psm/) (Combined Cycle Journal, n.d.) | copyrighted, cited only | PSM redesigned the first-stage vane assembly with AM cooling; validated in a commercial engine in 2018; GTOP7 includes the AM first-stage vane (as cited in PR 618); "a proprietary nickel-based superalloy and improved coating contribute to longer life" of the vane, and PSM "developed its own proprietary powder alloy" |
| S4 | [Energy field thread's grade D reconstruction of this part (psm-gtop7-abd900-am-row1-vane)](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/618) (digital-alloy-lab PR 618, 2026-12-18) | MIT (this lab) | the part's identity and role; its sizes (140 mm span, 115 mm chord, 16 vanes at 520 mm) are replaced here |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. EPRI 1011622 (S1), a free public report on the W501FC's stage-1 nozzle, states the flow path (Table 2-1: hub and
   tip diameters 66.61 and 79.70 in at inlet and exit) and the count (32 single-vane segments). The span is
   166.2 mm, the mean diameter 1,858 mm and the pitch there 182.4 mm.
2. The mean section is the hole in Fig. 2-5's C-grid (`../digitize_section.py`). Its scale comes from the grid's
   periodic width at the inlet (one pitch: 8.49 px/in) and from Fig. 2-7's surface lengths (9.8 in pressure side,
   11.8 in suction side: 8.27 px/in). The two agree within 2.7 %; the mean of the two is used. The chord is
   247 mm, the axial chord 142 mm and the stagger 57 degrees.
3. The section is stacked radially between the hub and tip cylinders. Shrouds, rails, the foot, three cavities and
   two ribs are scaled from S1's Fig. 1-1 and 1-2 photos by the stated span. 30 trailing-edge slots (S1 Table 1-1)
   run from cavity 3 through the edge. 48 radial in-wall channels stand in for PSM's unpublished AM cooling.
4. The energy field thread's grade D model (S4) had 16 vanes at 520 mm, a 140 mm span and a 115 mm chord; the
   stated flow path makes the vane larger: twice the count, a 929 mm mean radius, a 166 mm span and a 247 mm chord.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `hub_d` | 1691.89 mm | S1 Table 2-1 (stated: stage-1 nozzle hub diameter 66.61 in, inlet and exit) | +-0.01 in |
| `tip_d` | 2024.38 mm | S1 Table 2-1 (stated: tip diameter 79.70 in, inlet and exit) | +-0.01 in |
| `span` | 166.243 mm | derived from S1 Table 2-1: (79.70 - 66.61) / 2 in | +-0.01 in |
| `vane_count` | 32 count | S1 sec. 1 (stated: 32 single-vane segments) | exact |
| `pitch_mean` | 182.422 mm | derived: pi x mean diameter / 32 | +-0.1 mm |
| `chord` | 247 mm | S1 Fig. 2-5 mean section, scaled by the pitch and by Fig. 2-7's surface lengths (the two scales agree within 2.7 %; digitize_section.py) | +-4 % |
| `axial_chord` | 142.4 mm | S1 Fig. 2-5, scaled as above | +-4 % |
| `tangential_extent` | 210.7 mm | S1 Fig. 2-5, scaled as above | +-4 % |
| `perimeter` | 548.64 mm | S1 Fig. 2-7 (read off the axis: -9.8 to +11.8 in along the airfoil) | +-0.4 in |
| `figure_px` | 3.03 mm | S1 Fig. 2-5 is 584 x 263 px; one pixel is about 3 mm at this scale, so outline details smaller than that (leading-edge radius, trailing-edge thickness) are uncertain — resolution of the digitized outline | +-1.5 |
| `wall` | 3 mm | est.: airfoil wall outside the cavities (S1 Fig. 1-2 cavity photo shows walls a few mm thick) | +-1 |
| `rib1_x` | 0.3 x/axial chord | S1 Fig. 1-2 (cavity 1 ends about 30 % of the axial chord, read off the photo) | +-0.05 |
| `rib2_x` | 0.58 x/axial chord | S1 Fig. 1-2 (cavity 2 ends about 58 % of the axial chord) | +-0.05 |
| `cav3_end` | 0.86 x/axial chord | S1 Fig. 1-2 (cavity 3 tapers out about 86 % of the axial chord; pin fins aft) | +-0.05 |
| `rib_t` | 3 mm | est.: rib thickness, S1 Fig. 1-2 | +-1 |
| `platform_t` | 10 mm | S1 Fig. 1-1, about 0.06 of the span (scaled by the stated span) | +-3 |
| `platform_fwd` | 22 mm | S1 Fig. 1-1, outer shroud overhang ahead of the leading edge (scaled by the span) | +-8 |
| `platform_aft` | 12 mm | S1 Fig. 1-1, shroud overhang behind the trailing edge (scaled by the span) | +-6 |
| `rail_h` | 18 mm | S1 Fig. 1-1: outer-shroud rails (hooks) about 0.11 of the span tall | +-6 |
| `rail_w` | 10 mm | S1 Fig. 1-1, rail width (est. from the photo) | +-4 |
| `foot_h` | 22 mm | S1 Fig. 1-1 and 1-2: inner-shroud feet about 0.13 of the span | +-8 |
| `te_slots` | 30 count | S1 Table 1-1 (stated: 30 pin-fin slots at the trailing edge) | exact |
| `te_slot_w` | 1.2 mm | est.: slot width | +-0.4 |
| `te_slot_h` | 2.6 mm | est.: slot height (30 slots over the span) | +-1 |
| `channel_count` | 48 count | plausible: AM in-wall channels replacing the impingement inserts (PSM's layout is not published) | unknown |
| `channel_dia` | 1 mm | plausible | unknown |
| `channel_depth` | 1.5 mm | plausible: channel centerline under the hot surface | unknown |

## What the evidence pins down

- 32 vanes on a 66.61 in hub and 79.70 in tip diameter, cylindrical at both ends of the row (S1)
- a 166.2 mm span and a 182.4 mm pitch at the mean diameter (derived from S1)
- a 247 mm chord and 142 mm axial chord at the mean section (S1 Fig. 2-5 and 2-7)
- three internal cavities, 30 trailing-edge pin-fin slots, 767 cooling holes in the cast design (S1)
- PSM's GTOP7 row-1 vane is printed in PSM's own proprietary nickel superalloy (S3) and has run more than 25,000 h in SGT6-5000F units (S2)

## Still guessed

- PSM's airfoil (taken as the OEM's), its segmentation and its cooling
- the hub and tip sections (the mean section is used for both)
- wall, rib, shroud and rail thicknesses (scaled from photos, +-30 %)
- the alloy: PSM's is proprietary (S3), so the mass is estimated at 8.2 g/cm3, a typical gamma-prime superalloy; S2 names ABD-900AM only as a candidate alloy for such parts
- **Plausible, not from evidence:** 48 radial in-wall channels of 1.0 mm at 1.5 mm depth in place of the cast part's impingement inserts (PSM's layout is not published)
- **Plausible, not from evidence:** the 767 film-cooling and showerhead holes are not drawn
- **Plausible, not from evidence:** a prismatic airfoil: the mean section stacked radially with no lean or bow
- **Plausible, not from evidence:** parallelogram shrouds with sides along the stagger line (the real ones follow the neighbors' mate faces), rails and a foot as plain ring sectors
- **Plausible, not from evidence:** a single-vane segment, as the OEM's 501FC (PSM's modular assembly may differ)

## Model and FT-1

- Bounding box 176.4 × 305.0 × 244.2 mm, volume 838.5 cm³ (about 6.9 kg at 8.2 g/cm3, a typical gamma-prime superalloy (est.); 2238.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.085x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0624 (up axis x, height 176.39 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.085 (up axis x, height 176.39 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.059 (up axis z, height 244.24 mm)
- Fine features: smallest wall 0.085 mm at 0.085 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.085 mm at 0.085 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the aft 100 mm of the section (cavity 3, the pin-fin slots, the trailing edge), 11 mm of span, full size on the T3 plate, in 316L as a geometry check

## Printing it on FT-1

At 247 mm chord the vane no longer fits FT-1 even as a full-size slice (the T3 plate's usable length is 108 mm).
Print a full-size trailing-edge coupon instead: the aft 100 mm of the section, 11 mm of span, with the slots and
the last cavity, on the T3 plate, slots vertical so they can be cleared of powder. FT-1's powders are AlSi10Mg and
316L, so it prints the coupon's geometry in 316L as a check; the superalloy coupons come from a partner's machine,
as thread 3 plans (issue 638).
