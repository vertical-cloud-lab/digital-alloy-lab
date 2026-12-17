# Expanded elbow pipe (expander and 90-degree elbow in one piece, flanged), 0.4-scale LPBF 316H mock-up: reconstruction

Single flanged piece that carries flow from a larger pipe to a smaller one through a 90-degree bend, replacing a separate reducer and elbow in microreactor piping [S1]

Catalog row `pnnl-lpbf-316h-expanded-elbow-microreactor-mockup` in [`../catalog.md`](../catalog.md). Process LPBF, material 316H. **Fidelity B**: PNNL-38301 tabulates every flange OD, bore, overall length and flange thickness at full and 0.4 scale (Table 2, with the labeled sketch of Fig. 5) and states both wall thicknesses in the text; only the point where the cone ends and the bend begins is scaled from Fig. 5. The model volume lands within about 2 % of the stated 547,790 mm3.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`pnnl-lpbf-316h-expanded-elbow-microreactor-mockup.step`](pnnl-lpbf-316h-expanded-elbow-microreactor-mockup.step), [`pnnl-lpbf-316h-expanded-elbow-microreactor-mockup.stl`](pnnl-lpbf-316h-expanded-elbow-microreactor-mockup.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Performance Evaluation of LPBF Manufactured 316H Components (PNNL-38301, milestone M3CT-25PN1307041)](https://www.pnnl.gov/main/publications/external/technical_reports/PNNL-38301.pdf (also https://www.osti.gov/servlets/purl/3015855 ; page https://www.pnnl.gov/publications/performance-evaluation-lpbf-manufactured-316h-components)) (Pacific Northwest National Laboratory, for DOE-NE AMMT program, 2025-09) | US-gov public domain | Table 1 candidate microreactors; Fig. 4 schematic and Fig. 5 dimension labels; Table 2 full and 0.4-scale dimensions; Table 15 support designs and build times; Fig. 32 build orientation; Fig. 35-36 Renishaw AM400 build and as-built photos with rulers; Table 19 powder chemistry; Sec. 2 LP-DED results |
| S2 | [Process-Property-Performance Mapping of Additively Manufactured 316H Stainless Steel Components (ORNL/TM-2024/3528, M2CR-22OR0403062)](https://www.osti.gov/servlets/purl/2586560) (Oak Ridge National Laboratory, for DOE-NE AMMT program, 2024-09) | US-gov public domain | context: AMMT aim of an elevated-temperature LPBF 316H code case for ASME Section III Division 5; machines (Concept Laser M2, Renishaw AM400, EOS M290) used across labs |
| S3 | [Benchmark Study Matrix for Microreactor Geometries Relevant to Multiple Developers (PNNL-36686)](https://www.osti.gov/servlets/purl/2481593) (Pacific Northwest National Laboratory, DOE-NE AMMT program, 2024-09) | US-gov public domain | Fig. 7 draft schematic of the expanded elbow pipe with dimensions in inches; same full-scale sizes as S1; Table 2 microreactor concepts; Fig. 9 example flanged elbow without expansion |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Built from S1 Table 2 at 0.4 scale. From Fig. 5, L1 is taken to the outer edge of the small flange and L2 from the top of the large flange, which places the small-end axis at L1 - OD2/2 and the large-end axis at L2 - OD1/2. The expander is a revolved frustum from the large flange to the start of the bend (bore 121.9 to 61.0 mm, wall 3.81 to 6.35 mm); the 90-degree bend is a swept annulus whose radius closes the two legs; a straight leg runs down to the small flange.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `0_4_scale_large_end_flange_od` | 162.6 mm | S1 Table 2 (stated) — 0.4-scale large-end flange OD (OD1) | +-0.5 (nominal) |
| `0_4_scale_large_end_bore_id` | 121.9 mm | S1 Table 2 (stated) — 0.4-scale large-end bore ID (ID1) | +-0.5 (nominal) |
| `0_4_scale_small_end_flange_od` | 101.6 mm | S1 Table 2 (stated) — 0.4-scale small-end flange OD (OD2) | +-0.5 (nominal) |
| `0_4_scale_small_end_bore_id` | 61 mm | S1 Table 2 (stated) — 0.4-scale small-end bore ID (ID2) | +-0.5 (nominal) |
| `0_4_scale_leg_length_l1` | 238.8 mm | S1 Table 2 (stated 9.4 in; mm column swapped in the table) — 0.4-scale leg length L1 | +-1; datum per Fig. 5 not readable in text |
| `0_4_scale_leg_length_l2` | 269.2 mm | S1 Table 2 (stated 10.6 in; mm column swapped in the table) — 0.4-scale leg length L2 | +-1; datum per Fig. 5 not readable in text |
| `0_4_scale_flange_thickness` | 5.1 mm | S1 Table 2 (stated 0.2 in) — 0.4-scale flange thickness (THK1 = THK2) | +-0.1 |
| `0_4_scale_wall_at_large_end` | 3.81 mm | est.: 0.4 x 0.375 in full-scale wall stated in S1 Sec. 1 — 0.4-scale wall at large end | +-0.3 |
| `0_4_scale_wall_at_small_end` | 6.35 mm | est.: 0.4 x 0.625 in full-scale wall stated in S1 Sec. 1 — 0.4-scale wall at small end | +-0.3 |
| `full_scale_large_end_flange_od` | 406.4 mm | S1 Table 2 (stated) — full-scale large-end flange OD | nominal |
| `full_scale_large_end_id` | 304.8 mm | S1 Table 2 (stated) — full-scale large-end ID | nominal |
| `full_scale_small_end_flange_od` | 254 mm | S1 Table 2 (stated) — full-scale small-end flange OD | nominal |
| `full_scale_small_end_id` | 152.4 mm | S1 Table 2 (stated) — full-scale small-end ID | nominal |
| `full_scale_l1` | 596.9 mm | S1 Table 2 (23.5 in stated) — full-scale L1 | nominal |
| `full_scale_l2` | 673.1 mm | S1 Table 2 (26.5 in stated) — full-scale L2 | nominal |
| `full_scale_flange_thickness` | 12.7 mm | S1 Table 2 (stated) — full-scale flange thickness | nominal |
| `part_volume` | 547790 mm3 | S1 Sec. 3.1 (stated) — part volume (0.4 scale) | as modeled |
| `build_envelope_used` | 285 mm | S1 Sec. 3.3: part nearly fills 248 x 248 x 285 mm — build envelope used | part slightly smaller |
| `bend_start_from_face` | 113 mm | S1 Fig. 5, scaled: the cone ends and the bend begins about 0.47 of L1 from the large flange face (scale from ID1 = 121.9 mm on the same drawing) — axial distance from the large flange face to the start of the bend (0.4 scale) | +-8 |

## What the evidence pins down

- 0.4-scale flange ODs 162.6 and 101.6 mm, bores 121.9 and 61.0 mm, flanges 5.1 mm thick (S1 Table 2)
- overall lengths L1 9.4 in (238.8 mm) and L2 10.6 in (269.2 mm), taking the inch column: the mm column of Table 2 swaps L1 and L2, and the inch values match the proportions of Fig. 5
- walls 0.375 in at the large end and 0.625 in at the small end at full scale, x0.4 (S1 sec. 1)
- stated part volume 547,790 mm3 (S1 sec. 3.1)

## Still guessed

- where the expander ends and the bend begins (+-8 mm), hence the bend radius
- surface finish and support scars (Fig. 36)
- **Plausible, not from evidence:** the cone is drawn as a straight frustum with a linearly thickening wall; the true transition profile may be curved
- **Plausible, not from evidence:** plain flanges with no bolt holes (none are drawn in S1 Fig. 4-5 or visible in Fig. 36)

## Model and FT-1

- Bounding box 238.8 × 162.5 × 269.2 mm, volume 538.0 cm³ (4277.0 g in 316H by handbook density; 1436.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0923x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0677 (up axis y, height 162.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0923 (up axis y, height 162.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0628 (up axis x, height 238.8 mm)
- Fine features: smallest wall 0.352 mm at 0.0923 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size ring of the small-end flange and pipe (101.6 mm) does not fit; print the whole elbow at about 0.2x on T3, or a 36 mm patch of the cone wall at full size on D40

## Printing it on FT-1

The 0.4-scale elbow (239 x 163 x 269 mm) is itself a scale model and is far larger than FT-1. A further 0.2x reduction makes the 3.8 mm cone wall about 0.8 mm, still printable; print it with the large flange down so the cone is self-supporting, and support only the bend. Alternatively print a 15 mm tall ring cut from the small leg (74 mm OD) on T3 to check the wall and bore.
