# Valve obturator (closure plug/disc) for an auxiliary-circuit valve, printed replacement: reconstruction

Closure element of an auxiliary-circuit valve, printed to replace a rusted original at Belleville-sur-Loire [S1]

Catalog row `edf-slm-valve-obturator-belleville-sur-loire` in [`../catalog.md`](../catalog.md). Process LPBF (SLM), material not stated (stainless steel assumed; 316L density used). **Fidelity D**: EDF states only that a rusted valve obturator on an auxiliary circuit at Belleville-sur-Loire was replaced by an SLM-printed part (S1); no size, photo or drawing is published. The model is a generic 60 mm globe-valve plug.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`edf-slm-valve-obturator-belleville-sur-loire.step`](edf-slm-valve-obturator-belleville-sur-loire.step), [`edf-slm-valve-obturator-belleville-sur-loire.stl`](edf-slm-valve-obturator-belleville-sur-loire.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Le parc nucleaire a l'heure de la fabrication additive (R&D : la fabrication additive, un atout pour le nucleaire)](https://www.edf.fr/groupe-edf/inventer-l-avenir-de-l-energie/r-d-un-savoir-faire-mondial/pepites-r-d/fabrication-additive/laboratoires-dedies/benefices-production) (EDF Group (interview with a DPN/UTO specialist in innovative manufacturing), 2026-06-17) | copyrighted, cited only | Belleville-sur-Loire rusted valve obturator replaced by an SLM part; auxiliary circuits only; Blayais valve yoke via printed mold (page metadata date; interview likely from about 2021) |
| S2 | [La fabrication additive au service de la maintenance et de la surete des installations](https://www.edf.fr/groupe-edf/inventer-l-avenir-de-l-energie/r-d-un-savoir-faire-mondial/pepites-r-d/fabrication-additive/revolution-modes-production) (EDF Group (EDF R&D), 2026-06-17) | copyrighted, cited only | for the nuclear fleet EDF works on valve spare parts by rapid casting or SLM; cold spray and laser cladding for repairs; WAAM lab at Chatou (page metadata date) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

EDF's interview (S1) reports the replacement but gives no geometry; EDF R&D says its fleet AM work targets valve spare parts (S2). The obturator is drawn as a typical globe-valve plug of the researcher's estimated 60 mm diameter: a revolved profile with a 45 deg conical seating face, a 22 mm body and a 30 mm stem boss with a tapped stem bore and a cross pin hole. Treat every number as a placeholder for the class of part.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `obturator_diameter` | 60 mm | est.: small auxiliary-circuit valve plug that fits typical SLM build volumes; no size published — obturator diameter | +-40 |
| `plug_h` | 22 mm | est.: plug body height for a ~60 mm auxiliary-circuit valve plug — plug body height | +-8 |
| `seat_angle` | 45 deg | est.: common conical seat angle (half-angle) of globe-valve plugs — seat cone half-angle | +-15 |
| `seat_drop` | 8 mm | est.: axial length of the conical seating face — seat cone length | +-4 |
| `boss_d` | 30 mm | est.: stem boss on top of the plug — stem boss diameter | +-8 |
| `boss_h` | 15 mm | est. — stem boss height | +-6 |
| `stem_bore` | 14 mm | est.: tapped bore for an M16 stem end (tap drill ~14 mm) — stem bore (tap drill) | +-3 |
| `stem_bore_depth` | 24 mm | est. — stem bore depth | +-8 |
| `pin_hole` | 5 mm | est.: cross pin locking the stem — cross pin hole | +-1.5 |

## What the evidence pins down

- a valve obturator (closure element) printed by SLM to replace a rusted original on an auxiliary circuit at Belleville-sur-Loire (S1)

## Still guessed

- valve type (globe plug, gate disc or butterfly disc), size and stem connection
- alloy
- installation date
- **Plausible, not from evidence:** the whole geometry: a 60 mm plug with a 45 deg conical seat face, a stem boss with a tapped bore and a cross pin hole

## Model and FT-1

- Bounding box 60.0 × 60.0 × 37.0 mm, volume 63.3 cm³ (503.2 g in not stated (stainless steel assumed; 316L density used) by handbook density; 169.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.405x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.297 (up axis z, height 37.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.405 (up axis z, height 37.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.347 (up axis z, height 37.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole plug at about 0.4x on D40, or a full-size 11 mm slice through the seat cone and stem bore (60 x 37 mm) on T3

## Printing it on FT-1

A 60 mm plug is just too wide for the D40 plate and too tall for T3 at full size; the seat cone and stem bore can be printed as a full-size axial slice on T3, which is the useful check (seat-face surface and the tapped bore).
