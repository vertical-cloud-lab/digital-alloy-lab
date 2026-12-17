# Lightweight hollow trial femoral stem, 18 mm size (binder-jet 17-4PH, Politecnico di Milano study): reconstruction

A femoral trial (sizing) stem in a hip instrument set: the surgeon seats it in the broached canal to pick the stem size. It carries no load, so the study hollowed it to save weight, with ribs to keep it from sagging in the sintering furnace.

Catalog row `polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem` in [`../catalog.md`](../catalog.md). Process binder jet, material 17-4PH. **Fidelity D**: S1 states the 18 mm diameter, the 2 mm hollow wall, three internal ribs, a rounded tip with three openings and a proximal manipulator interface, but gives no length, rib thickness, opening size or interface shape (Fig. 5a is a photo and a rendering, not read here). Those, which set most of the part's volume and shape, are estimates, so the grade is D. Not patient specific.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem.step`](polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem.step), [`polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem.stl`](polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Manufacturing of surgical instruments by Binder Jetting 3D printing: a feasibility study (Prog Addit Manuf)](https://doi.org/10.1007/s40964-025-01259-2) (Candidori S, Cocchi L, Mariani M, Bestetti M, Vigano R, Graziosi S, Lecis N (Politecnico di Milano), 2025) | copyrighted, cited only | Table 1 and the Trial femoral stem section: 18 mm diameter of a 13-24 mm range, body hollowed to 2 mm (Table 1 says 3 mm), three internal ribs, rounded distal tip with three openings, proximal interface for the manipulator, about 43 % lighter than the original (longest sample), printed horizontally |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's text gives the 18 mm diameter, the 2 mm wall (Table 1 says 3 mm, the text is used), three internal ribs, a
   rounded distal tip with three openings and a proximal interface.
2. The stem is a 105 mm cylinder with a hemispherical distal dome, hollowed to a 2 mm wall, with three radial ribs 120 deg
   apart that meet on the axis and stop short of the ends (est.).
3. Three 4 mm openings in the dome let loose powder out; a closed cap and a 14 mm boss with a transverse slot stand in
   for the manipulator interface (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 18 mm | S1 Table 1 and text (stated) | +-0.1 mm |
| `wall` | 2 mm | S1 text (stated: hollowed to 2 mm; Table 1 says 3 mm, the text is used) | +-0.5 mm |
| `rib_t` | 1.5 mm | est.: internal rib thickness (not stated; ribs only support the sinter) | +-0.5 mm |
| `rib_n` | 3 count | S1 (stated): three internal ribs |  |
| `tip_open_dia` | 4 mm | est.: three powder-escape openings in the distal dome (not dimensioned) | +-1 mm |
| `body_len` | 105 mm | est.: distal body length; a size-18 trial stem is about 130 mm overall (two lengths printed, neither given) | +-20 mm |
| `neck_dia` | 14 mm | est.: proximal manipulator boss diameter | +-3 mm |
| `neck_len` | 20 mm | est.: proximal interface length | +-5 mm |
| `slot_w` | 6 mm | est.: manipulator slot width in the proximal interface | +-2 mm |

## What the evidence pins down

- 18 mm OD, 2 mm wall, three internal ribs, rounded tip, three openings (S1)
- about 43 % lighter than a solid stem (S1): this model is about 40 % of a solid cylinder's mass

## Still guessed

- overall length (two printed, neither given)
- the proximal interface
- the rib layout
- taper and any anatomic curvature of the real stem
- the separate Live Sinter supports
- **Plausible, not from evidence:** the 105 mm body length plus a 20 mm neck (134 mm overall with the dome)
- **Plausible, not from evidence:** rib thickness and the three-wing web layout
- **Plausible, not from evidence:** the 4 mm powder-escape openings
- **Plausible, not from evidence:** the proximal boss with a transverse slot
- **Plausible, not from evidence:** a straight cylindrical body (real stems taper along their length)

## Model and FT-1

- Bounding box 134.0 × 18.0 × 18.0 mm, volume 16.7 cm³ (130.2 g in 17-4PH by handbook density; 44.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.611x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.611 (up axis y, height 18.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.267 (up axis y, height 18.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.155 (up axis y, height 18.0 mm)
- Fine features: none flagged
- Full-size section that fits: the distal 100 mm of the stem lying flat on the T3 plate (18 mm diameter), or a 40 mm hollow slice

## Printing it on FT-1

The stem is 18 mm across and about 134 mm long as modeled, longer than the T3 plate's 108 mm. Print the distal 100 mm (dome,
openings and ribs) lying flat on T3 at full size, or a 40 mm slice standing on D25 (the 18 mm circle fits 20.8 mm). The
2 mm wall and 1.5 mm ribs are well above FT-1's limits; the 4 mm openings are fine. Horizontal printing, as in the
study, needs supports under the lower half of the shell. 17-4PH is the real material.
