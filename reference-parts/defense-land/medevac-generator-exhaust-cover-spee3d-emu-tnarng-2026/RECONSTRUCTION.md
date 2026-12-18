# MEDEVAC generator exhaust cover, cold-spray printed on SPEE3D's EMU (Tennessee ARNG, 2026): reconstruction

Cover over the exhaust outlet of a generator that powers MEDEVAC equipment, keeping debris and rain out while letting the exhaust through. Tennessee Army National Guard soldiers cold-spray printed it on SPEE3D's Expeditionary Manufacturing Unit in February 2026, instead of ordering the whole assembly it normally comes with (S1, S2).

Catalog row `medevac-generator-exhaust-cover-spee3d-emu-tnarng-2026` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D XSPEE3D in the EMU), heat treated and machined (est.), material 316L. **Fidelity D**: the cover is named in one sentence (S1, S2) with no photo or dimension. The shape follows a University of Tennessee photo from the same demonstration (S3) of a D-shaped plate with rows of slanted slots, which reads as a louvered exhaust cover but is not captioned as one; it is scaled from the hand holding it (+-25 %). The alloy is not stated: 316L (the EMU's stainless, suited to exhaust heat) is assumed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`medevac-generator-exhaust-cover-spee3d-emu-tnarng-2026.step`](medevac-generator-exhaust-cover-spee3d-emu-tnarng-2026.step), [`medevac-generator-exhaust-cover-spee3d-emu-tnarng-2026.stl`](medevac-generator-exhaust-cover-spee3d-emu-tnarng-2026.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [University of Tennessee, Knoxville (DARC), Tennessee Army National Guard & DEVCOM Army Research Laboratory (case study)](https://www.spee3d.com/case_study/tennessee-army-national-guard/) (SPEE3D, 2026) | copyrighted, cited only | 'Multiple survivability-critical components produced on demand, including a MEDEVAC generator cover and friendly-fire prevention mounting brackets'; the EMU (XSPEE3D printer and SPEE3Dcell post-processing) |
| S2 | [From six weeks to ten hours: SPEE3D is closing the U.S. Army's forward logistics gap](https://3dprintingindustry.com/news/from-six-weeks-to-ten-hours-spee3d-is-closing-the-u-s-armys-forward-logistics-gap-249613/) (3D Printing Industry, 2026-03-05) | copyrighted, cited only | 'The team also produced a generator exhaust cover supporting MEDEVAC equipment and mounting brackets for a friendly-fire prevention display, components that would traditionally require ordering entire assemblies at a high cost' |
| S3 | [Critical components on demand (UT Tickle College of Engineering news)](https://tickle.utk.edu/news/critical-components-on-demand/) (University of Tennessee, 2026-04) | copyrighted, cited only (photo kept out of the repo) | photo '3D-printed-parts.jpg', alt text 'Soldiers demonstrate 3D printed parts to MAE Department Head': a soldier holds a machined D-shaped plate with rows of slanted slots (and a second, grille-like piece), read here as the exhaust cover (not confirmed by the caption); the hand holding it gives the scale |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S2 name the part and nothing more. S3's photo from the same demonstration shows a soldier holding a
   machined D-shaped plate with rows of slanted slots; it is taken to be the cover (not confirmed).
2. The straight edge spans about nine thumb widths of the hand under it, about 210 mm; the curved edge's depth is
   foreshortened, so an 80 mm rise (about six rows of slots) is assumed.
3. Slots 16 x 4 mm at 45 deg, 15 mm apart along rows 11 mm apart, inside a 9 mm border; two mounting holes added.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chord` | 210 mm | S3 photo: the straight edge spans about 9 thumb widths of the hand holding it (an adult thumb is about 22-24 mm wide) — sets the scale | +-25 % |
| `rise` | 80 mm | S3, the curved edge's depth is foreshortened (the plate is tilted); about six rows of slots at about 11 mm pitch fit in it (est.) | +-35 % |
| `thick` | 5 mm | S3, the plate's edge reads about 0.025 of its length | +-40 % |
| `slot_l` | 16 mm | S3, slot length about 0.075 of the straight edge | +-25 % |
| `slot_w` | 4 mm | S3, slot width about a quarter of its length | +-30 % |
| `slot_angle` | 45 deg | S3, the slots slant at about 45 deg to the straight edge | +-10 deg |
| `slot_pitch` | 15 mm | S3, about 13 slots along the straight edge | +-20 % |
| `row_pitch` | 11 mm | est.: row pitch (foreshortened in S3) | +-30 % |
| `margin` | 9 mm | est.: solid border inside the outline | +-40 % |
| `mount_d` | 6.5 mm | est.: two mounting holes at the ends of the straight edge (not visible in S3) | +-1.5 mm |

## What the evidence pins down

- a generator exhaust cover for MEDEVAC equipment, cold-spray printed on the EMU during the February 2026 Tennessee demonstration, made instead of ordering a whole assembly (S1, S2)

## Still guessed

- shape and size (if S3's part is not the cover, everything)
- the alloy
- how it mounts
- **Plausible, not from evidence:** the identification of S3's slotted plate as the exhaust cover
- **Plausible, not from evidence:** a flat plate (S3's may be slightly curved)
- **Plausible, not from evidence:** the curved edge's depth and the row count
- **Plausible, not from evidence:** the two mounting holes

## Model and FT-1

- Bounding box 210.0 × 79.9 × 5.0 mm, volume 49.9 cm³ (396.7 g in 316L by handbook density; 133.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.516x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.516 (up axis z, height 5.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.171 (up axis z, height 5.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.099 (up axis z, height 5.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 108 x 47 mm piece of the slotted field with the straight edge, 5 mm thick, full size on T3

## Printing it on FT-1

At about 210 x 80 x 5 mm the cover is only 5 mm thick, so it fits the T3 plate's height, but not its 47 mm width:
print a 108 x 47 mm piece of the slotted field at full size (the slot pattern and edge are what matter), or the
whole cover at about 0.5x. The real part is cold-sprayed and machined; an LPBF copy tests the geometry.
