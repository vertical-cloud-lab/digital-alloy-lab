# MRAP armored-door Battle Lock Handle, cold-spray printed and machined in the field (SPEE3D EMU): reconstruction

Inside lever that turns the combat lock of an MRAP's armored door. When it broke on a Tennessee training range in February 2026, the door could no longer be locked and the vehicle was pulled from service; the replacement was designed, cold-sprayed, heat treated and machined on site in under ten hours and flown to the vehicle by drone, against a usual six-to-ten-week resupply (S1).

Catalog row `tnarng-mrap-battle-lock-handle-cold-spray` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D), heat treated and machined, material 316L. **Fidelity D**: shape read from the published photo of the original handle beside the machined replacement (S1): a straight flat bar with a joggle, a rounded-square drive hole at one end and a heat-shrink-covered grip. No dimension is published and nothing of known size is in the frame, so the 38 mm bar width is assumed and every other length is a ratio read from the photo. SPEE3D states stainless steel (S3); the grade is not given, so 316L (SPEE3D's stainless feedstock) is used for the mass estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`tnarng-mrap-battle-lock-handle-cold-spray.step`](tnarng-mrap-battle-lock-handle-cold-spray.step), [`tnarng-mrap-battle-lock-handle-cold-spray.stl`](tnarng-mrap-battle-lock-handle-cold-spray.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [From six weeks to ten hours: SPEE3D is closing the U.S. Army's forward logistics gap](https://3dprintingindustry.com/news/from-six-weeks-to-ten-hours-spee3d-is-closing-the-u-s-armys-forward-logistics-gap-249613/) (3D Printing Industry, 2026-03-05) | copyrighted, cited only (photo kept out of the repo) | the story (failed handle took the MRAP's door lock out of service; designed, printed, heat-treated and machined on site in under ten hours; delivered by drone) and the photo 'Original MRAP Battle Lock Handle component next to Cold Spray additively manufactured finished replacement and initial print variations', from which the shape and proportions are read |
| S2 | [Critical components on demand (UT Tickle College of Engineering news)](https://tickle.utk.edu/news/critical-components-on-demand/) (University of Tennessee, 2026) | copyrighted, cited only | the university's account of the same demonstration |
| S3 | [Case study: Tennessee Army National Guard](https://www.spee3d.com/case_study/tennessee-army-national-guard/) (SPEE3D, 2026) | copyrighted, cited only | the alloy ('a stainless-steel Battle Lock Handle'), 'designed, printed and installed in under 10 hours', a 6 to 10-week supply lead time avoided |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo shows the original handle (a cast ring end with a rounded-square drive hole, a cranked neck and a wavy
   finger grip), the machined cold-spray replacement and an as-sprayed blank side by side.
2. The replacement is drawn: a flat bar 38 mm wide (assumed, no scale in the photo), about 4.2 widths long, with the
   grip (about 0.6 of the length, covered by heat shrink in S1) offset by about one bar thickness from the drive end
   through a short sloped joggle.
3. The rounded-square drive hole is about 0.63 of the bar width and centered about 0.58 widths from the end.
4. Thickness (about 0.2 of the width) is read from the foreshortened side face and is the weakest number.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bar_w` | 38 mm | est.: assumed 1.5 in bar width (no scale in S1); every other length follows from it — sets the scale: 150 px across the center part in S1, so about 0.25 mm/px | +-35 % |
| `length` | 185 mm | S1, the replacement spans about 4.2 bar widths end to end once foreshortening is corrected (its end is cut by the frame, +10 % allowed) | +-25 % on the ratio, plus the scale |
| `grip_len` | 110 mm | S1, the heat-shrink-covered grip is about 0.6 of the length | +-20 % |
| `thick` | 8 mm | S1, the bar's side face reads about 0.2 of its width (foreshortened) | +-40 % |
| `joggle` | 6 mm | S1, a short sloped step where the grip meets the bare end, read as an offset of about 0.75 bar thickness between the grip and the drive end | +-50 % |
| `joggle_run` | 14 mm | S1, the step's run is about 0.35 bar widths | +-50 % |
| `drive_hole` | 24 mm | S1, the rounded-square drive hole is about 0.63 of the bar width (95 of 150 px) | +-20 % |
| `drive_r` | 5 mm | S1, the drive hole's corners are generously rounded (radius about 0.2 of its side) | +-50 % |
| `hole_to_end` | 22 mm | S1, the hole's center sits about 0.58 bar widths from the drive end | +-25 % |
| `corner_r` | 6 mm | S1, the drive end's corners are rounded (radius est.) | +-50 % |

## What the evidence pins down

- the topology of the replacement: a flat bar, drive end with a rounded-square hole, a short joggle, and a long plain grip (S1)
- the replacement simplifies the original's cast ring end and wavy finger grip into a straight bar that can be cut from a cold-sprayed slab and machined in the field (S1: the as-sprayed blank is a straight slab of about the same footprint)

## Still guessed

- absolute size (scale assumed)
- the stainless grade (316L assumed)
- the drive hole's exact size, which must match the lock's square shaft
- thickness and joggle height
- **Plausible, not from evidence:** the joggle as a straight sloped step (S1 shows a short transition under the heat shrink)
- **Plausible, not from evidence:** uniform bar thickness; edge breaks

## Model and FT-1

- Bounding box 185.0 × 38.0 × 14.0 mm, volume 51.6 cm³ (409.9 g in 316L by handbook density; 137.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.584x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.584 (up axis z, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.193 (up axis y, height 38.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.112 (up axis y, height 38.0 mm)
- Fine features: none flagged
- Full-size section that fits: the drive end with its hole and the joggle: about 60 x 38 x 14 mm, flat on the T3 plate

## Printing it on FT-1

At about 185 x 38 x 14 mm the whole handle does not fit FT-1's beds at full size (the T3 plate's usable length is
108 mm); a 0.58x copy fits the T3 plate lying flat. The useful full-size piece is the drive end: the rounded-square
hole, the end radii and the joggle, about 60 x 38 x 14 mm, which fits the T3 plate flat with its 14 mm height turned
on its side (or the D40 plate at reduced scale). The real part was cold-sprayed as a slab and machined, so an LPBF
copy tests the geometry in 316L, not the cold-spray process.
