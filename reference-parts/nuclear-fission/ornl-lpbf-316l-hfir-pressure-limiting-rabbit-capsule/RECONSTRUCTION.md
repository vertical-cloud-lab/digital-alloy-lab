# HFIR pressure-limiting irradiation capsule (rabbit): LPBF 316L housing, short perforated cap and an end cap with a printed 160 um rupture wall (PLS): reconstruction

Same containment role as the standard AM rabbit, plus a thin printed cylindrical rupture wall inside one end cap that bursts before the housing yields, so the capsule fails at a predictable pressure (5,270 +-120 psi monolithic, 4,764 +-36 psi welded) rather than by random housing rupture [S4]

Catalog row `ornl-lpbf-316l-hfir-pressure-limiting-rabbit-capsule` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity B**: The PLS envelope (9 mm tall, 10 mm across), the 160 um rupture wall, its 6.30 mm OD and 8.17 mm length are stated (S4 abstract, Table 1), and the capsule is ~11 mm x ~63.5 mm (S4 Fig. 3a). The shield, foot, top disc and internal support fins are scaled from the XCT sections (S4 Fig. 6) against the stated wall OD, so those details are grade C.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-lpbf-316l-hfir-pressure-limiting-rabbit-capsule.step`](ornl-lpbf-316l-hfir-pressure-limiting-rabbit-capsule.step), [`ornl-lpbf-316l-hfir-pressure-limiting-rabbit-capsule.stl`](ornl-lpbf-316l-hfir-pressure-limiting-rabbit-capsule.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S4 | [Additively Manufactured Pressure Limiting Irradiation Capsule for the High Flux Isotope Reactor (ORNL/TM-2025/4179)](https://www.osti.gov/biblio/3002136 (full text https://www.osti.gov/servlets/purl/3002136)) (Oak Ridge National Laboratory, DOE-NE AMMT program, 2025-09) | US-gov public domain | Fig. 3 PLS schematic and wall variants; Table 1 PLS wall dimensions; Fig. 4 dilation of 40 capsules; Fig. 5 48 full-length capsules; Fig. 8 burst pressures; Fig. 9 20 component sets on one plate; Fig. 10 EB-welded caps; Fig. 12 prototypic capsule components |
| S1 | [Qualification of an Additively Manufactured Irradiation Capsule for the High Flux Isotope Reactor (ORNL/SPR-2025/3953)](https://www.osti.gov/biblio/2588255 (full text https://www.osti.gov/servlets/purl/2588255)) (Oak Ridge National Laboratory, DOE-NE AMMT program, 2025-07) | US-gov public domain | Fig. 1 schematic of a standard HFIR rabbit; Fig. 2 24 housings and 22 end caps after removal, counterbores; Fig. 3 assembled capsules and weld cross section; Fig. 4 capsule R2-13 after ~1 dpa; Appendix A irradiation fabrication file (bore, holder OD, gas gap, facility, fluence, component masses) |
| S7 | [Design and Demonstration of an Additively Manufactured Integrated Pressure Limiting Structure (Nuclear Technology)](https://www.ornl.gov/publication/design-and-demonstration-additively-manufactured-integrated-pressure-limiting-structure (journal page https://wx1.ans.org/pubs/journals/nt/a_60490)) (Oak Ridge National Laboratory (American Nuclear Society journal), 2025) | copyrighted, cited only | peer-reviewed account of the 316L LPBF pressure limiting structure: rupture at about 5,270 psi monolithic and 4,764 psi welded, below housing yield |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Axisymmetric capsule built along z and laid along x for the render (it is printed upright). The housing is the standard AM rabbit tube (11.0 mm OD over a 9.520 mm bore, S1) counterbored to 10.00 mm at both ends: 3.49 mm deep for the short perforated cap (profile from the S1 SEM section) and 8.5 mm deep for the PLS cap. The PLS cap is drawn from S4: a foot ring carrying a 160 um rupture wall (6.30 mm OD) that is closed by a top disc, inside a shield of the 10 mm cap OD whose rim sits flush with the housing end while the disc stands 0.5 mm proud (S4 Fig. 6, 10). Table 1's 8.17 mm wall length is taken as free wall plus disc, which with the 0.83 mm foot gives the stated 9 mm height. Eight radial support fins hang from the disc inside the wall, clear of the foot, as the XCT shows. Gas reaches the inside of the rupture wall through the foot bore; the annulus between wall and shield opens to the outside under the shield rim. Caps are modeled at the counterbore diameter and fused, as after electron-beam welding. Modeled PLS cap: 242 mm3 (1.92 g in 316L).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pls_overall_height` | 9 mm | S4 abstract (stated: 9 mm tall) — PLS overall height (base to top disc) | +-0.5 |
| `pls_overall_diameter` | 10 mm | S4 abstract (stated: 10 mm diameter); fits the 10.00 mm housing counterbore of S1 — PLS overall diameter (shield OD) | +-0.1 |
| `rupture_wall_thickness` | 0.16 mm | S4 Table 1 (stated 160 um for all variants) — rupture wall thickness | +-0.02 |
| `tall_cylindrical_rupture_wall_od` | 6.3 mm | S4 Table 1 and Eq. (1) text (stated 6.30 mm) — tall cylindrical rupture wall OD | +-0.05 |
| `tall_cylindrical_rupture_wall_length` | 8.17 mm | S4 Table 1 (stated) — tall cylindrical rupture wall length, modeled as free wall plus top disc (see method) | +-0.05 |
| `medium_cylindrical_rupture_wall_length` | 5.49 mm | S4 Table 1 (stated) — medium variant (recorded, not modeled) | +-0.05 |
| `conical_wall_max_od` | 8.72 mm | S4 Table 1 (stated); S4 says it was limited by the shield inner diameter — conical variant max OD (recorded; bounds the shield ID) | +-0.05 |
| `shield_id` | 8.95 mm | est.: just above the 8.72 mm conical-wall OD that S4 says the shield ID limited; S4 Fig. 6 XCT shows a ~0.5 mm shield — shield inner diameter | +-0.15 |
| `shield_drop` | 0.5 mm | S4 Fig. 6 XCT section, scaled against the 6.30 mm wall OD (top disc stands ~0.5 mm above the shield rim); S4 Fig. 10 photo — top disc protrusion above the shield rim | +-0.2 |
| `base_ring_t` | 0.83 mm | S4: 9 mm overall height minus the 8.17 mm wall length (Table 1); S4 Fig. 6 XCT shows a 0.9-1.4 mm foot — base ring (foot) thickness under the rupture wall | +-0.3 |
| `base_hole_d` | 5.4 mm | S4 Fig. 6 XCT section, scaled against the 6.30 mm wall OD (foot inner edge ~0.45 mm inside the wall) — base ring bore (gas reaches the inside of the rupture wall) | +-0.3 |
| `top_disc_t` | 1.1 mm | S4 Fig. 6 XCT section, scaled against the 6.30 mm wall OD — top disc thickness | +-0.2 |
| `top_disc_d` | 6.5 mm | S4 Fig. 6 XCT (disc slightly wider than the wall) and Fig. 10 photo, scaled — top disc diameter | +-0.2 |
| `fin_count` | 8 count | S4 Fig. 12 photo (star of internal supports seen through the base bore), counted approximately — internal support fins | +-2 |
| `fin_t` | 0.3 mm | est.: thin printed supports; S4 Fig. 12 shows thin webs — support fin thickness | +-0.1 |
| `fin_r_in` | 0.9 mm | S4 Fig. 6 XCT (5,372 psi panel: ~1.8 mm gap between the two sectioned supports), scaled — fin inner radius | +-0.3 |
| `fin_r_out` | 2 mm | S4 Fig. 6 XCT (sectioned supports ~1.1 mm wide), scaled — fin outer radius below the flare | +-0.3 |
| `fin_flare_h` | 1.5 mm | S4 Fig. 6 XCT (supports flare to the disc edge over ~1.5 mm), scaled — height of the flare under the disc | +-0.5 |
| `fin_gap` | 1 mm | S4 Fig. 6 XCT (supports end ~1 mm above the foot), scaled — gap between the fin bottoms and the base ring | +-0.4 |
| `housing_od` | 11 mm | S4 Fig. 3a ('~11 mm'); S1 Sec. 2 ('around 11 mm') — housing OD | +-0.2 |
| `housing_bore_id` | 9.52 mm | S1 App. A (stated 9.520 mm for the standard AM rabbit; same housing concept, est.) — housing bore | +-0.05 |
| `counterbore_id` | 10 mm | S1 Sec. 2 (stated 10.00 mm); S4 says the housing ends were counterbored to the cap ODs — housing end counterbores | +-0.01 |
| `housing_length` | 63.5 mm | S4 Fig. 3a schematic of the PLS rabbit ('~63.5 mm') — housing length (caps flush at the ends; the PLS top disc stands proud) | +-3 |
| `short_cap_length` | 3.49 mm | S1 Fig. 3b SEM of the standard cap, scaled from its 2 mm scale bar (S4 Fig. 12 shows the same short perforated cap) — short perforated cap length | +-0.2 |
| `short_cap_base_t` | 1.95 mm | S1 Fig. 3b SEM, scaled — short cap base under its groove | +-0.15 |
| `short_cap_lip_w` | 0.49 mm | S1 Fig. 3b SEM, scaled — short cap rim width | +-0.1 |
| `short_cap_boss_d` | 6.3 mm | S1 Fig. 3a-b, scaled; S4 Fig. 12 left — short cap boss diameter | +-0.4 |
| `backfill_hole_d` | 0.5 mm | est.: pin-size hole in S4 Fig. 12 (left) and S1 Fig. 3a — backfill perforation (later sealed by a tungsten arc weld) | +-0.2 |

## What the evidence pins down

- PLS 9 mm tall x 10 mm diameter (S4 abstract)
- rupture wall 160 um thick, 6.30 mm OD, 8.17 mm long for the tall cylindrical variant qualified for HFIR (S4 Table 1)
- shield around the wall, foot ring under it and a top disc closing it (S4 Fig. 6 XCT, labeled)
- capsule ~11 mm OD, ~63.5 mm long (S4 Fig. 3a)
- counterbored housing ends, the PLS cap seated in one end and a short perforated cap in the other, electron-beam welded (S4 Fig. 10, 12)

## Still guessed

- the shield inner diameter (8.95 mm; bounded below by the 8.72 mm conical-wall OD)
- how the 8.17 mm wall length is measured (taken here as free wall plus top disc, so the cap is 9 mm overall)
- the housing bore (9.520 mm from the standard AM rabbit, S1)
- weld beads (caps modeled fused flush)
- **Plausible, not from evidence:** eight radial support fins inside the rupture wall, 0.3 mm thick, hanging from the top disc (S4 Fig. 6 and 12 show the supports; count and thickness estimated)
- **Plausible, not from evidence:** the 0.5 mm backfill hole in the short cap

## Model and FT-1

- Bounding box 64.0 × 11.0 × 11.0 mm, volume 1.9 cm³ (15.0 g in 316L by handbook density; 5.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1 (up axis z, height 10.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.554 (up axis y, height 11.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.322 (up axis y, height 11.0 mm)
- Fine features: smallest wall 0.16 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the PLS end cap alone, full size (10 mm across, 9 mm tall), upright on the D25 plate; its 160 um wall is below FT-1's resolution, so thicken it to ~0.4 mm for a fit test

## Printing it on FT-1

The whole capsule (11 x 11 x 64 mm) fits the T3 plate only lying down. The part worth printing is the PLS end cap: 10 mm across and 9 mm tall, upright on D25 with the wall axis along the build direction as ORNL printed it. The 160 um rupture wall is about two FT-1 laser spots wide and below its resolution (S4 used a double-pass 50 um contour on a Concept Laser M2); a 0.4 mm wall would print but burst far higher. The fins are the printing supports for the top disc.
