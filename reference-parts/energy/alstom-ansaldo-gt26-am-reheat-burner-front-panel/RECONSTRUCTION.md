# Alstom/Ansaldo GT26 reheat (SEV) burner front panel printed in one piece: reconstruction

Front panel of the reheat (SEV) burner in the sequential second combustor of the GT26 gas turbine: it faces the hot gas around the burner outlet and is cooled by air that passes through its layers. Alstom replaced the three brazed layers with one printed panel and ran it in a heavy-duty engine test program (S1).

Catalog row `alstom-ansaldo-gt26-am-reheat-burner-front-panel` in [`../catalog.md`](../catalog.md). Process metal AM (LPBF est.), material Ni-based (alloy not stated). **Fidelity D**: Only the abstract of GT2016-57458 was readable: three brazed layers become one AM part. Size, layer thicknesses, hole sizes and shape are typical values for an effusion-impingement panel.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`alstom-ansaldo-gt26-am-reheat-burner-front-panel.step`](alstom-ansaldo-gt26-am-reheat-burner-front-panel.step), [`alstom-ansaldo-gt26-am-reheat-burner-front-panel.stl`](alstom-ansaldo-gt26-am-reheat-burner-front-panel.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Reheat burner front panel produced by additive manufacturing: challenges, strategies and engine validation (GT2016-57458)](https://doi.org/10.1115/GT2016-57458) (Alstom Power, ASME Turbo Expo 2016, 2016) | copyrighted, cited only | abstract only (full paper not read): the conventional front panel is three metal layers brazed together; the AM panel is one piece; qualification adapted for AM; heavy-duty engine test program |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's abstract gives the three-layer brazed construction and its one-piece AM replacement; nothing else is public.
2. A 260 x 190 mm panel, 18.5 mm thick (24.5 mm with the collar) in three layers (hot plate with 0.8 mm effusion holes, impingement plate with
   1.5 mm holes, cold plate with two feed slots) with a 90 mm burner opening; all sizes are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 260 mm | est.: front panel of one SEV burner of the annular GT26 reheat combustor (24 burners) | +-35 % |
| `height` | 190 mm | est. | +-35 % |
| `opening_dia` | 90 mm | est.: burner exit opening | +-30 % |
| `hot_plate` | 3 mm | plausible | +-1 |
| `gap1` | 4 mm | plausible: effusion plenum | +-2 |
| `imp_plate` | 2.5 mm | plausible: impingement layer | +-1 |
| `gap2` | 6 mm | plausible: feed plenum | +-3 |
| `cold_plate` | 3 mm | plausible | +-1 |
| `rib` | 1.8 mm | plausible | +-0.6 |
| `eff_hole` | 0.8 mm | plausible: effusion holes in the hot plate | unknown |
| `imp_hole` | 1.5 mm | plausible: impingement holes | unknown |
| `pitch` | 10 mm | plausible | unknown |

## What the evidence pins down

- the conventional front panel is three metal layers brazed together; the AM panel is one piece (S1)
- avoids heavy machining and assembly steps (S1)
- AM qualification process and lifetime assessment; heavy-duty engine test program, 2016 (S1)

## Still guessed

- every dimension
- the cooling layout between the layers
- the alloy
- the outline
- **Plausible, not from evidence:** 260 x 190 mm flat panel (the real one is curved or sector-shaped)
- **Plausible, not from evidence:** three layers: 3 mm hot plate with 0.8 mm effusion holes, 2.5 mm impingement plate with 1.5 mm holes, 3 mm cold plate with feed slots, 4 and 6 mm gaps with two ribs
- **Plausible, not from evidence:** 90 mm burner opening with a collar
- **Plausible, not from evidence:** alloy and process

## Model and FT-1

- Bounding box 260.0 × 190.0 × 24.5 mm, volume 461.0 cm³ (3779.9 g in Ni-based (alloy not stated) by handbook density; 1230.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.247x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.247 (up axis z, height 24.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.111 (up axis z, height 24.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0789 (up axis y, height 190.0 mm)
- Fine features: smallest channel/hole 0.198 mm at 0.247 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 108 x 47 mm piece cut across the full thickness (18.5 mm) is too tall for T3 (11 mm); print the hot plate and impingement plate as a 11 mm-tall slab, or the whole panel at about 0.25x on T3

## Printing it on FT-1

The panel is 18.5 mm thick (24.5 mm with the collar), over FT-1's 11 mm build height; a full-size 108 x 47 mm piece of the hot plate and gap
(about 10 mm) fits the T3 plate. The 0.8 mm effusion holes are at FT-1's limit.
