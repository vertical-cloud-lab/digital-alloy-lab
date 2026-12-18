# BDR&F printed metal eye-end link rod marked '19207 12505999-004-AM' and 'MFR-19204 BDRF' (TACOM drawing 12505999-004, AM version), made at the RIA-JMTC Advanced Manufacturing Center of Excellence: reconstruction

A push-pull link from an Army ground vehicle's control linkage (vehicle not stated): a pin through the eye, the threaded stud into a clevis or rod end. Rock Island Arsenal's AM Center of Excellence printed it as a Battle Damage Repair and Fabrication part, TACOM drawing 12505999-004 with an '-AM' suffix, approved for temporary use when the original is long-lead or obsolete (S1-S3).

Catalog row `ria-jmtc-bdrf-tacom-12505999-004-am-eye-link-rod` in [`../catalog.md`](../catalog.md). Process Metal AM (process not stated; powder-bed texture and raised lettering), stud thread machined, material 17-4PH. **Fidelity C**: outline read from DVIDS's top-view photo of the finished rod (S1) and scaled from its threaded stud, identified as 1/4-20 UNC from the ratio of its major diameter to its pitch (pitch measured over 26 crests, +-6 %). Lengths and widths along the photo are measured; the bar's thickness and the dog-leg's out-of-plane step are estimates from the hole's visible inner wall and the shadows. The alloy is not published: 17-4PH is assumed for the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ria-jmtc-bdrf-tacom-12505999-004-am-eye-link-rod.step`](ria-jmtc-bdrf-tacom-12505999-004-am-eye-link-rod.step), [`ria-jmtc-bdrf-tacom-12505999-004-am-eye-link-rod.stl`](ria-jmtc-bdrf-tacom-12505999-004-am-eye-link-rod.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [RIA-JMTC Advanced Manufacturing Center of Excellence celebrates five years of success as it transforms Army sustainment with BDR&F (image series; DVIDS image 8406626)](https://www.dvidshub.net/image/8406626) (RIA-JMTC (via DVIDS), 2024-02-27) | US-gov public domain | photo of the printed link rod lying on a steel plate, seen from above (1000 x 248 px thumbnail): eye end, dog-leg, flat shank with raised lettering '19207 12505999-004-AM' and 'MFR-19204 BDRF', pointed end, plain neck and threaded stud; every dimension is read from it |
| S2 | [RIA-JMTC Advanced Manufacturing Center of Excellence celebrates five years of success with BDR&F program](https://www.army.mil/article/276347/ria_jmtc_advanced_manufacturing_center_of_excellence_celebrates_five_years_of_success_with_bdrf_program) (US Army (army.mil), RIA-JMTC, 2024-05-15) | US-gov public domain | program text: BDR&F temporary-use parts printed and made in hours or days, typically shipped within a week (no geometry) |
| S3 | [Additive manufacturing advances support Army ground vehicle readiness, extend fight](https://www.army.mil/article/283566) (US Army DEVCOM Ground Vehicle Systems Center (army.mil), 2025-03-06) | US-gov public domain | program text: parts for nearly four dozen product lines approved for temporary use (no geometry) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 is a top view of the rod on a steel plate, with no ruler. Its stud gives the scale: the thread's crests repeat
   every 4.93 px (autocorrelation of the brightness along the stud, three rows agreeing within 0.05 px) and the
   stud is 25.5 px across. Diameter over pitch is 5.2: 1/4-20 UNC gives 5.0, 5/16-18 5.6 and M6 x 1 6.0. Taking
   1/4-20, 1.270 mm = 4.93 px, so 0.2576 mm/px, and the rod is 249 mm long.
2. The outline is traced column by column (the plate is bright, the bar dark): the eye (31 mm across, 14.5 mm hole)
   tapers to the 14.2 mm bar by 41 mm from the hole; the dog-leg runs from 41 to 86 mm; the shank's parallel sides
   end at 180 mm, the pointed end at 185 mm, the plain neck at 199 mm and the thread at 233 mm.
3. The hole's outline is round (57 x 57 px) while its far inner wall shows as a 10 px band, so the camera is
   tilted about 15 deg; that makes the bar about 10 mm thick. The eye's shadow touches it but the shank's shadow is
   detached from it just past the bend, so the dog-leg also steps the shank out of the eye's plane, by about 8 mm
   (a rough figure from the shadows). The rest of the dog-leg's image offset, 10.5 mm, is drawn in plane.
4. The lettering is modeled as two lines of 4.2 mm raised characters, 0.5 mm high, at the positions S1 shows.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `scale` | 0.2576 mm/px | S1: the stud's thread pitch is 4.93 px (autocorrelation over 26 crests, three rows agree within 0.05 px) and its major diameter 25.5 px; their ratio 5.2 fits a 1/4-20 UNC thread (5.0; 5/16-18 would be 5.6, M6 x 1 6.0), so 1.270 mm = 4.93 px — if the thread were 5/16-18, every length would be 11 % larger | +-6 % |
| `thread_d` | 6.35 mm | 1/4-20 UNC major diameter (S1 reads 25.5 px = 6.6 mm at this scale) | +-0.3 mm |
| `eye_od` | 31 mm | S1: the eye's outline lies 60 px above and 62 px left of the hole's center | +-8 % |
| `hole` | 14.5 mm | S1: the hole's top outline is 57 px across both ways | +-8 % |
| `t` | 10 mm | S1: the hole's far inner wall shows 10 px tall with the camera tilted about 15 deg (10 px / sin 15 deg = 39 px) — the bar's thickness; the photo is a top view | +-30 % |
| `w` | 14.2 mm | S1: the bar's top face is 55 px wide from the end of the eye's taper to the pointed end | +-8 % |
| `taper_x` | 41 mm | S1: the eye's taper narrows to the bar's width at x = 225 px | +-8 % |
| `taper_y` | 2.2 mm | S1: the bar's center line there sits 8.5 px above the hole's center | +-1 mm |
| `bend_x` | 86 mm | S1: the dog-leg ends and the straight shank begins at x = 400 px | +-8 % |
| `offset_y` | 10.5 mm | S1: the shank's center line is 51 px (13.1 mm) above the hole's center; about 2.6 mm of that is the raised shank seen at a 15 deg tilt (offset_z x sin 15 deg) — in-plane offset of the dog-leg | +-25 % |
| `offset_z` | 8 mm | S1: the eye's shadow touches it, but the shank's shadow is detached from it by up to 22 px just past the bend and less toward the stud, so the shank stands off the plate when the eye lies flat (est. from the shadows) — out-of-plane offset of the dog-leg | +-60 % |
| `shank_end` | 179.8 mm | S1: the shank's parallel sides end at x = 764 px | +-6 % |
| `point_end` | 185 mm | S1: the pointed end meets the stud's neck at x = 784 px | +-6 % |
| `neck_end` | 199.4 mm | S1: the plain neck ends and the thread starts at x = 840 px | +-6 % |
| `stud_end` | 232.9 mm | S1: the thread ends at x = 970 px (the rod is 249 mm long overall) | +-6 % |
| `text_h` | 4.2 mm | S1: the raised characters are 15-16 px tall | +-10 % |
| `text_relief` | 0.5 mm | est.: raised lettering printed with the part (its height is not visible in a top view) | +-0.3 mm |
| `line1_x` | 138.6 mm | S1: '19207  12505999-004-AM' runs from x = 452 to 756 px — center of the line along the rod | +-6 % |
| `line2_x` | 138.1 mm | S1: 'MFR-19204  BDRF' runs from x = 512 to 692 px | +-6 % |
| `line_gap` | 5 mm | S1: the two lines' centers are 19.5 px apart | +-15 % |
| `stroke` | 0.7 mm | S1: the characters' strokes are about 3 px wide — the finest feature on the part | +-0.2 mm |

## What the evidence pins down

- a flat link: a round eye with a 14.5 mm hole tapering into a 14 mm wide bar, a dog-leg, a straight shank with two lines of raised lettering, a pointed end, a plain neck and a threaded stud, 249 mm long overall (S1, scaled from the thread)
- the markings: TACOM drawing 12505999 dash 004 in its '-AM' version (CAGE 19207), made by CAGE 19204 for BDR&F (S1)
- printed with the lettering in place; the stud's thread looks machined (S1)

## Still guessed

- the thread (1/4-20 UNC fits best; 5/16-18 would scale everything up 11 %)
- the bar's thickness and the dog-leg's step out of the eye's plane
- the alloy and process
- the vehicle and linkage it belongs to (the drawing number is not matched in public sources)
- **Plausible, not from evidence:** the bar's thickness (10 mm) and the dog-leg's out-of-plane step (8 mm): a top view shows neither directly
- **Plausible, not from evidence:** sharp bends at both ends of the dog-leg (S1 shows them rounded)
- **Plausible, not from evidence:** the thread drawn as its major-diameter cylinder
- **Plausible, not from evidence:** the lettering's font, weight and 0.5 mm relief

## Model and FT-1

- Bounding box 248.4 × 33.1 × 18.5 mm, volume 33.3 cm³ (259.7 g in 17-4PH by handbook density; 88.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.461x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.461 (up axis z, height 18.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.144 (up axis z, height 18.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0836 (up axis z, height 18.5 mm)
- Fine features: smallest wall 0.322 mm at 0.461 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the flat shank with its raised lettering, the pointed end and the start of the neck, 108 x 14 x 10.5 mm (x 86 to 194 mm), full size, flat on T3

## Printing it on FT-1

At about 249 x 33 x 18 mm the rod fits FT-1 whole at about 0.43x on the T3 plate, which shrinks the lettering to
0.2 mm relief. The better test is full size: the shank from the end of the dog-leg to the start of the stud's neck
(x 86 to 194 mm), 108 x 14 x 10.5 mm flat on the T3 plate, with the raised part-number lettering on top (4.2 mm
characters with strokes about 0.7 mm wide and 0.5 mm high, near FT-1's resolution) and the pointed taper into the
neck. The eye end (57 x 31 x 10 mm) also fits full size on its own. The alloy and process of the real rod are not
published; 17-4PH by LPBF is a reasonable stand-in.
