# NASA 7K lbf RDRE, variant 1 thrust chamber (outer body, inner body, 30 deg plug): reconstruction

Ground-test thrust chamber of NASA MSFC's rotating detonation rocket engine (RDRE): LOX with hydrogen or methane detonates in the 0.33 in annulus between the outer and inner bodies, and the 30 deg plug nozzle expands the flow. 18 starts and 802 s of hot fire in 2022 (S1).

Catalog row `nasa-rdre-v1-v2-thrust-chamber-grcop` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-84. **Fidelity B**: the gas-side geometry (bore, gap, face-to-throat, length, expansion ratio) is stated in S1 Table 1; the outside (wall, flange, bosses) is scaled from S1 Fig. 4 (C); internal channels are plausible (D).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-rdre-v1-thrust-chamber.step`](nasa-rdre-v1-thrust-chamber.step), [`nasa-rdre-v1-thrust-chamber.stl`](nasa-rdre-v1-thrust-chamber.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Current State of NASA Continuously Rotating Detonation Cycle Engine Development (AIAA paper)](https://ntrs.nasa.gov/citations/20220018157) (NASA Marshall Space Flight Center, IN Space LLC, Purdue University, 2022) | US government work, NTRS determination GOV_PERMITTED (public use permitted) | Table 1 chamber geometry; Fig. 4 exploded CAD of V1 (MER05415-001); Tables 3-4 hot-fire record |
| S2 | [NASA's Rotating Detonation Rocket Engine Development](https://ntrs.nasa.gov/citations/20250000643) (NASA Marshall Space Flight Center, 2025) | NASA technical report (cited only) | later 10K lbf hardware and 1250 psia subscale test, for context |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20220018157-fig4.png`](ref-ntrs-20220018157-fig4.png): S1 Fig. 4, the V1 chamber assembly per MER05415-001, exploded (S1; US government work, public use permitted (NTRS GOV_PERMITTED))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Gas-side geometry from S1 Table 1 (stated): inner body diameter, annulus gap, face-to-throat length L', overall
   length and expansion ratio. The outer bore is derived (Di + 2 gap = 6.25 in). Two checks hold: the annulus
   area times L* (2.9 in) gives 17.8 in^3, the stated chamber volume, and the full circle at the outer bore over
   the annulus area gives the stated expansion ratio of 5.0. So the throat is the annulus itself (contraction
   ratio 1) and the plug expands to the outer body's lip.
2. The outside of the outer body and the inner body's bore are read off S1 Fig. 4 (an exploded render, no scale),
   scaled from the 6.25 in bore: grade C, about +-10 %.
3. The plug is a 30 deg half-angle cone (S1's part name "Aerospike 30 Cone"); its tip is put at the stated overall
   length, which leaves 0.64 in of inner body past the throat plane.
4. Coolant channels are drawn as a plausible pattern only (S1 has no channel section): 96 and 80 channels of
   1 x 2 mm under a 1 mm hot wall.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `inner_body_dia` | 141.986 mm | S1 Table 1 (stated 5.59 in) | +-0.005 in (3 decimals printed) |
| `annulus_gap` | 8.382 mm | S1 Table 1 (stated 0.33 in) | +-0.005 in |
| `face_to_throat` | 69.4944 mm | S1 Table 1, L' (stated 2.736 in) | +-0.0005 in |
| `overall_length` | 208.737 mm | S1 Table 1 (stated 8.218 in) — taken as injector face to plug tip | +-0.0005 in |
| `expansion_ratio` | 5 - | S1 Table 1 — check: pi/4*Do^2 / annulus area = 5.00 with Do = Di + 2 gap | +-0.05 |
| `plug_half_angle` | 30 deg | S1 Table 3 part name 'Aerospike 30 Cone' (MER05419), read as a 30 deg half angle; Fig. 4 cone length about 0.9 x its base diameter agrees | +-3 deg |
| `outer_wall` | 13.97 mm | Fig. 4 of S1, scaled from the 6.25 in bore | +-0.15 in |
| `flange_od` | 234.95 mm | Fig. 4 of S1, flange OD about 1.5 x the bore | +-0.5 in |
| `flange_thk` | 10.16 mm | Fig. 4 of S1 | +-0.1 in |
| `flange_bolts` | 16 count | Fig. 4 of S1, 8-9 holes visible on the near half | +-2 |
| `bolt_hole` | 9.906 mm | est.: clearance for 3/8 in bolts | +-0.05 in |
| `boss_count` | 16 count | Fig. 4 of S1, calorimeter manifold blocks round the outer body | +-2 |
| `boss_w` | 13.97 mm | Fig. 4 of S1 | +-0.15 in |
| `boss_h` | 11.43 mm | Fig. 4 of S1 | +-0.15 in |
| `inner_bore` | 78.74 mm | Fig. 4 of S1, bore about 0.55 x the inner body OD | +-0.3 in |
| `chan_count_outer` | 96 count | plausible, not published | unknown |
| `chan_count_inner` | 80 count | plausible, not published | unknown |
| `chan_w` | 1 mm | plausible (typical of LPBF GRCop chambers), not published | unknown |
| `chan_h` | 2 mm | plausible, not published | unknown |
| `hot_wall` | 1 mm | plausible, not published | unknown |

## What the evidence pins down

- annulus: inner body 5.59 in, outer bore 6.25 in (derived), gap 0.33 in
- throat at the annulus exit: area 6.14 in^2; with L* = 2.9 in this gives a chamber volume of 17.8 in^3 against the 17.8 in^3 stated (S1)
- expansion ratio of the plug: pi/4 Do^2 / At = 5.00, matching the stated 5.0, so the external expansion ends at the outer body's bore
- face to throat 2.736 in and overall length 8.218 in

## Still guessed

- outer wall thickness, flange OD and thickness, bolt count, manifold boss count and size (Fig. 4 is a perspective render with no scale)
- the inner body's bore
- the injector (MER05650, Alloy 718 or GRCop-42) is not drawn
- **Plausible, not from evidence:** coolant channels in the outer and inner bodies (count, 1 x 2 mm section, 1 mm hot wall): S1 says the bodies are channel-cooled (calorimeter outer body; inner body water-cooled) but shows no section
- **Plausible, not from evidence:** the inner body running 0.64 in past the throat plane before the cone starts, so that the plug tip falls at the stated overall length

## Model and FT-1

- Bounding box 235.6 × 234.9 × 210.8 mm, volume 2343.8 cm³ (20648.8 g in GRCop-84 by handbook density; 6257.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0719x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0527 (up axis z, height 208.74 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0719 (up axis z, height 208.74 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0719 (up axis z, height 208.74 mm)
- Fine features: smallest wall 0.0719 mm at 0.0719 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0719 mm at 0.0719 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall, 100 mm-long arc of the outer body's channel wall (bore radius 79.4 mm) on the T3 plate

## Printing it on FT-1

At 211 mm across and 209 mm long the assembly is far beyond FT-1 (best whole-part scale about 0.05). Two
useful prints:
- **Channel-wall coupon, full size:** a 100 mm arc of the outer body, 10 mm tall, with the 1 x 2 mm channels and
  1 mm hot wall, on the T3 plate. Flow-test it for powder clearance (S1's V2 inner body burned through where
  powder clogged a channel: test 013).
- **The plug nozzle at 0.15 scale** (21 mm base, 18 mm tall) on the Ø25 sleeve, as a geometry check of a steep
  cone with no supports.
GRCop-84 is not an FT-1 alloy yet; AlSi10Mg or 316L stand in for geometry checks.
