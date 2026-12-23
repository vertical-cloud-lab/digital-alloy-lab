# J-2X gas generator discharge duct, DMLS Inconel 625 (NASA MSFC / PWR, hot-fired 2011): reconstruction

Hot-gas duct of the J-2X upper-stage engine's gas generator (LOX/LH2), carrying gas-generator exhaust toward the turbines; the WHGG (workhorse gas generator) test article is a 180 deg return bend with a 1-D bend radius, shortened after a 2009 combustion-stability finding. The heritage duct was welded from three bent 60 deg sections; Morris Technologies printed this one in Inconel 625 on EOS DMLS machines, PWR welded the flanges on, and MSFC hot-fired it seven times for 537 s at Test Stand 116 in June 2011 (S1).

Catalog row `nasa-j2x-gg-discharge-duct-dmls` in [`../catalog.md`](../catalog.md). Process LPBF (DMLS, EOS) for the bent duct; flanges welded on by PWR, material IN625. **Fidelity C**: the tube diameter (about 4 in), the 1-D bend radius and the 180 deg turn are stated in S1; the wall, leg length and flange geometry are scaled from S1's CT slice (Fig. 4) and photo (Fig. 1) using the 4 in diameter, so +-5-10 %.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-j2x-gg-discharge-duct-dmls.step`](nasa-j2x-gg-discharge-duct-dmls.step), [`nasa-j2x-gg-discharge-duct-dmls.stl`](nasa-j2x-gg-discharge-duct-dmls.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Using Innovative Technologies for Manufacturing Rocket Engine Hardware (JANNAF, Dec. 2011)](https://ntrs.nasa.gov/citations/20120002904) (NASA Marshall Space Flight Center (Betts, Eddleman, Reynolds) and ERC Inc. (Hardin), 2011-12) | US government work, NTRS PUBLIC_USE_PERMITTED; Distribution Statement A | p. 4: 'approximately 4-inch diameter', thicker wall, 1-D bend radius, heritage duct welded from three 60 deg sections; Fig. 1 photo (flanges, bolt pattern, weld necks); Fig. 4 CT slice through the bend plane (wall, bend radius, leg length); Fig. 5 white-light scan vs CAD; p. 6 wall tolerance; p. 7 proof |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20120002904-fig1.jpg`](ref-ntrs-20120002904-fig1.jpg): S1 Fig. 1, the DMLS duct as received at MSFC with both flanges welded on (downsized to 1200 px) (S1; US government work, public use permitted (NTRS); Distribution A)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 p. 4 states the duct is about 4 in in diameter with a 1-D bend radius, and that the heritage duct is three
   welded 60 deg sections: a 180 deg return bend, as S1 Figs. 1, 4 and 5 show.
2. S1 Fig. 4 is a CT slice through the bend plane (784 px). Taking the tube's 215 px width as the 4 in OD gives
   0.473 mm/px. Read off it: the wall (6-7 px, 3.1 mm), the leg centerlines 438 px apart (R/OD = 1.02, confirming
   the 1-D radius), the flange face to the start of the bend (208 px, 98 mm), the flange rim (60 px, 28 mm) and the
   thick-walled weld neck (65 px, 31 mm).
3. S1 Fig. 1 (photo, near side-on) gives the flange OD as 1.96 x the tube OD (the two flanges nearly touch), the
   hub base about 0.65 x the flange OD, about 20 spot-faced bolt holes per flange on a circle about 0.87 x the
   flange OD.
4. The bolt size (7/16 in) and the spot-face depth are estimates; the weld bead is not drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tube_od` | 101.6 mm | S1 p. 4, 'approximately 4-inch diameter' (read as the OD) — sets the scale of S1 Fig. 4: 215 px = 101.6 mm, 0.473 mm/px | +-0.25 in |
| `wall` | 3.07163 mm | S1 Fig. 4 CT slice, wall 6-7 px against the 215 px tube — S1 p. 6: drawing tolerance +-0.005 in, as built +0.012/-0.010 in; nominal not stated | +-1.0 mm |
| `bend_radius` | 101.6 mm | S1 p. 4, '1-D bend radius' (stated); S1 Fig. 4 gives R/OD = 219/215 px = 1.02 | +-3 mm |
| `bend_angle` | 180 deg | S1 p. 4, heritage duct welded from three 60 deg sections; Figs. 1, 4 and 5 show a U | +-2 deg |
| `leg_len` | 98.2921 mm | S1 Fig. 4, flange face to the start of the bend, 208 px | +-8 mm |
| `flange_od` | 197 mm | S1 Fig. 1, flange OD 1.96 x the tube OD; the two flanges nearly touch (gap ~0.3 in) | +-8 mm |
| `flange_thk` | 30 mm | S1 Fig. 4, flange rim 60 px (28 mm); S1 Fig. 1 suggests ~35 mm | +-5 mm |
| `hub_len` | 30.7163 mm | S1 Fig. 4, thick-walled weld neck between the flange and the weld, 65 px | +-8 mm |
| `hub_base_dia` | 127 mm | S1 Fig. 1, hub about 0.65 x the flange OD where it meets the flange | +-10 mm |
| `bolt_count` | 20 count | S1 Figs. 1 and 5, 10-11 holes on the visible half of each flange | +-2 |
| `bolt_circle` | 172 mm | S1 Fig. 1, hole circle about 0.87 x the flange OD | +-8 mm |
| `bolt_hole` | 11.9126 mm | est.: clearance for 7/16 in bolts | +-2 mm |
| `spotface_dia` | 20 mm | S1 Fig. 1, spot faces about 0.1 x the flange OD | +-3 mm |
| `spotface_depth` | 2 mm | est.: shallow spot face | +-1 mm |

## What the evidence pins down

- topology: one DMLS 180 deg return bend with two short straight legs, each welded to a bolted flange (S1 Figs. 1, 4, 5)
- tube OD about 4.0 in with a 1-D centerline bend radius, so the legs sit 203 mm apart and the two flanges nearly touch (S1 p. 4 and Fig. 1)
- wall about 3.1 mm, uniform round the bend (S1 Fig. 4; S1 notes DMLS gave the uniform wall that tube bending could not)

## Still guessed

- whether 'approximately 4-inch diameter' is the OD or the ID (taken as the OD)
- flange OD, thickness, bolt count and bolt circle (+-5-10 %, from the photo)
- the exact weld location between the DMLS section and the flange neck
- **Plausible, not from evidence:** the conical weld-neck hub shape and the spot faces on the flange back face (Fig. 1 shows a flared hub and recessed bolt seats; sizes are scaled, the profile is simplified)
- **Plausible, not from evidence:** 7/16 in bolts (hole size not visible); the flange mating face drawn flat with no seal groove or raised face (the face is not shown)

## Model and FT-1

- Bounding box 400.4 × 197.3 × 251.3 mm, volume 1817.7 cm³ (15341.4 g in IN625 by handbook density; 4853.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0762x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0559 (up axis y, height 196.91 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0762 (up axis y, height 196.91 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.052 (up axis z, height 250.69 mm)
- Fine features: smallest wall 0.234 mm at 0.0762 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm-tall quarter ring of the 101.6 mm OD x 3.1 mm wall tube (72 mm chord) on the T3 plate

## Printing it on FT-1

The duct is about 400 x 197 x 251 mm over the flanges, far too big for any FT-1 bed (best whole-part scale 0.076,
on the D40 plate). Useful prints:
- **Wall coupon, full size:** an 11 mm-tall quarter ring of the 101.6 mm OD x 3.1 mm wall tube on the T3 plate,
  standing on its edge so the wall builds vertically; check wall thickness against S1's +-0.005 in drawing
  tolerance (S1 measured +0.012/-0.010 in on the real duct).
- **The whole duct at 0.076x** (30 mm across) on the D40 plate is only a shape check; the wall would be 0.23 mm,
  near or below FT-1's resolution.
Inconel 625 is not an FT-1 alloy yet; 316L or AlSi10Mg stand in for geometry checks.
