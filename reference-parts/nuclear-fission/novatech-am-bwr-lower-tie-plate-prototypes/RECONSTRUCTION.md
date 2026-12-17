# Monolithic AM BWR lower tie plate (nose piece, tie plate with debris filter, channel seal), Concept A on the GE14 10x10 basis (NovaTech): reconstruction

Bottom end of a BWR fuel assembly: seats in the fuel support, carries the fuel rods and water rods, filters debris from the inlet flow and seals the gap to the channel (S1, S2).

Catalog row `novatech-am-bwr-lower-tie-plate-prototypes` in [`../catalog.md`](../catalog.md). Process AM (process not stated; LPBF likely, est.) [S2], material not stated for Concept A (Concept E: one Alloy 718 and one stainless steel unit, S2; Alloy 718 density used). **Fidelity D**: No dimension is public. The concept features (single-hump tortuous path, teardrop bypass holes, flat cantilever seal springs; GE14 10x10 basis) are stated in the concept table (S2); the envelope is a typical BWR lower tie plate inside a ~134.5 mm channel (S3), and every size is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`novatech-am-bwr-lower-tie-plate-prototypes.step`](novatech-am-bwr-lower-tie-plate-prototypes.step), [`novatech-am-bwr-lower-tie-plate-prototypes.stl`](novatech-am-bwr-lower-tie-plate-prototypes.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of BWR Lower Tie Plates (AMM Technical Review Meeting webinar, Dec 17-18, 2019)](https://www.energy.gov/sites/default/files/2020/05/f74/ne-additituve-manufacturing-bwr-042320.pdf) (NovaTech / US DOE Office of Nuclear Energy, 2020-04-23) | US-gov public domain | objectives, GE14 basis, concepts A-C, CFD, debris capture |
| S2 | [Additive Manufacturing of BWR Lower Tie Plates (AMM Technical Review Meeting, Dec 2-3, 2020)](https://www.energy.gov/sites/default/files/2021/03/f83/ne-amm-lauren-perhala-gramlich-030221.pdf) (NovaTech / US DOE Office of Nuclear Energy, 2021-03-02) | US-gov public domain | six printed, concept table A-E, flow loops, debris test table, TRL 4 |
| S3 | [US 5,519,746 A, Large BWR fuel channel design (background)](https://patents.google.com/patent/US5519746A/en) (General Electric Co., 1996-05-21) | US patent (public domain drawings) | background: typical BWR fuel assembly (channel) size 5.518 x 5.518 in square by 166.9 in long |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Built bottom-up: a round nose piece, a lofted round-to-square transition, a square box that holds the filter and carries the channel-seal springs, and a grid plate with the 10 x 10 rod seats (two 2 x 2 water-rod seats on the diagonal, as in GE14) and node flow holes. Concept A's single hump is a perforated arch; the teardrop bypass holes are cut through the box walls; the flat cantilever seals are thin plates rooted at their lower edge 1.5 mm off each face. All sizes are estimates (S1 and S2 show photos and cross-sections without dimensions).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `rod_lattice_ge14` | 10 rods per side | S1 (10x10, stated) — rod lattice (GE14 basis, Concept A) | +-0 |
| `lower_tie_plate_width` | 132 mm | est.: fits inside a BWR channel (~134.5 mm inner width, est. from [S3]) — lower tie plate width | +-4 |
| `overall_height_incl_nose_piece` | 200 mm | est.: typical BWR lower tie plate with nose piece — overall height incl. nose piece | +-60 |
| `debris_ball_diameter_fully_captured` | 3 mm | S2: 3-5 mm balls captured 10/10 — debris ball diameter fully captured (E1); the drawn filter holes must be smaller | +-0 |
| `typical_bwr_assembly_channel_outer_width` | 140.16 mm | S3 (5.518 in, stated as typical for BWR assemblies; not specific to this plant's fuel) — typical BWR assembly / channel outer width | +-1 |
| `channel_inner_width` | 134.5 mm | est.: 140.16 mm outer [S3] minus two walls of ~2.5-3 mm — channel inner width (est.) | +-2 |
| `rod_pitch` | 12.95 mm | est.: 10 rods inside the ~134.5 mm channel less edge gaps (not from an opened source) — rod pitch | +-0.3 |
| `nose_od` | 90 mm | est.: plausible nose piece seated in the fuel support (not in any source) — nose piece outer diameter | +-15 |
| `nose_h` | 45 mm | est. — nose piece height | +-15 |
| `transition_h` | 80 mm | est.: round-to-square transition (S1, S2 slides show a tapered body; sizes not stated) — transition height | +-25 |
| `grid_t` | 15 mm | est.: grid plate with the rod seats — grid plate thickness | +-5 |
| `wall` | 3.5 mm | est.: printed body wall — body wall thickness | +-1.5 |
| `seat_d` | 7 mm | est.: lower end plug shank seat — rod seat hole | +-1.5 |
| `flow_hole` | 6 mm | est.: flow holes at the nodes between rods — grid flow hole | +-1.5 |
| `water_rod_d` | 25 mm | est.: GE14 has two large water rods, each in a 2 x 2 rod space (general knowledge; not from an opened source) — water rod seat diameter | +-3 |
| `hump_h` | 22 mm | est.: S2 lists Concept A as a single-hump tortuous path; hump height not stated — filter hump rise | +-10 |
| `hump_t` | 3 mm | est. — filter plate thickness | +-1 |
| `filter_hole` | 2.6 mm | est.: below the 3 mm balls that Concept E1 captured 10/10 (S2) — filter hole diameter | +-0.5 |
| `filter_pitch` | 5 mm | est. — filter hole pitch | +-1 |
| `tear_r` | 4 mm | est.: teardrop bypass hole (Concept A, S2), round end radius — bypass hole round-end radius | +-2 |
| `tear_h` | 14 mm | est.: teardrop length — bypass hole length | +-4 |
| `seal_w` | 90 mm | est.: flat cantilever channel-seal spring (Concept A, S2) across most of each face — seal spring width | +-20 |
| `seal_h` | 26 mm | est. — seal spring free length | +-8 |
| `seal_t` | 1.2 mm | est.: thin printed spring — seal spring thickness | +-0.4 |
| `seal_gap` | 1.5 mm | est.: spring stands off the wall so it bears on the channel (132 + 2 x 2.7 = 137.4 mm > 134.5 mm channel) — spring stand-off | +-0.5 |

## What the evidence pins down

- a monolithic printed lower tie plate: nose piece, tie plate with debris filter and channel seal in one part (S1, S2)
- Concept A: GE14 10x10 basis, single-hump tortuous path, teardrop bypass hole, flat cantilever seal (S2)
- six prototypes printed; Concept E in one Inconel 718 and one stainless steel unit; 3-5 mm balls captured 10/10 (S2)

## Still guessed

- every size: width (+-4 mm), height (+-60 mm), nose and transition
- filter hole size and hump shape
- seal spring size and stand-off
- **Plausible, not from evidence:** single hump drawn as a perforated circular arch (2.6 mm holes on a 5 mm grid) across the filter box
- **Plausible, not from evidence:** nose, transition and box proportions; the 10 x 10 grid plate with two diagonal water-rod seats and node flow holes
- **Plausible, not from evidence:** two teardrop bypass holes per face and one flat cantilever seal spring per face

## Model and FT-1

- Bounding box 137.4 × 137.4 × 200.0 mm, volume 474.2 cm³ (3883.5 g in not stated for Concept A (Concept E: one Alloy 718 and one stainless steel unit, S2; Alloy 718 density used) by handbook density; 1266.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.109x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0801 (up axis x, height 137.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.109 (up axis x, height 137.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0907 (up axis x, height 137.4 mm)
- Fine features: smallest wall 0.131 mm at 0.109 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.284 mm at 0.109 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size corner of the grid plate and box with one seal spring and part of the hump (about 45 x 40 x 15 mm) on D40

## Printing it on FT-1

The part is about 137 x 137 x 200 mm, far beyond FT-1. Full-size test pieces: (1) a strip of the perforated hump (2.6 mm holes in a 3 mm arch) on T3, which is the debris-capture feature; (2) a corner of the box with a 1.2 mm cantilever seal spring standing 1.5 mm off the wall, to check that the gap prints open. Print the spring upright so its free edge is at the top.
