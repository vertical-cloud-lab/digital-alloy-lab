# Outhaul sheave box, INEOS Britannia (AC75): Ti-6Al-4V ELI by LPBF (typical thin-walled sheave housing, size est.): reconstruction

Housing for the sheaves of the outhaul and other boom control lines, which set the mainsail's foot tension and shape (S1).

Catalog row `ineos-britannia-ac75-ti64-outhaul-sheave-box` in [`../catalog.md`](../catalog.md). Process LPBF (Renishaw RenAM 500Q), Ti6Al4V ELI-406, built on 10 mm support pillars (S1), material Ti-6Al-4V. **Fidelity D**: S1 names the part and what it does but gives no dimension or photo; the form is a typical sheave housing.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ineos-britannia-ac75-ti64-outhaul-sheave-box.step` and `ineos-britannia-ac75-ti64-outhaul-sheave-box.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Renishaw brings AM expertise to INEOS Britannia America's Cup team](https://www.renishaw.com/en/renishaw-brings-am-expertise-to-ineos-britannia-americas-cup-team--49395) (Renishaw, 2024) | copyrighted, cited only | names the outhaul sheave box: it houses the mechanics of the many boom systems, used to control the mainsails; it had to be an optimum shape and weight to fit the components without taking much space, which could not be made by traditional methods; 10 mm support pillars kept it from peeling off the plate; RenAM 500Q, Ti6Al4V ELI-406 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the name and purpose are published. An open thin-walled box carries two sheave axles with bosses, a line port in each end wall and four mounting tabs.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 180 mm | est. | +-50 mm |
| `W` | 70 mm | est. | +-20 mm |
| `H` | 60 mm | est. | +-20 mm |
| `wall` | 3 mm | est.: thin walls, since S1 stresses weight | +-1 mm |
| `axle_d` | 12 mm | est.: sheave axles | +-3 mm |
| `port_w` | 30 mm | est.: line ports in the end walls | +-10 mm |
| `port_h` | 18 mm | est. | +-6 mm |
| `tab_hole` | 8.5 mm | est.: M8 clearance in the mounting tabs | +-1 mm |

## What the evidence pins down

- an outhaul sheave box that houses the boom systems' mechanics in a compact, light shape, printed in Ti6Al4V ELI (S1)

## Still guessed

- every dimension and the form
- the number of sheaves
- **Plausible, not from evidence:** a 180 x 70 x 60 mm open box with 3 mm walls
- **Plausible, not from evidence:** two 12 mm sheave axles with bosses
- **Plausible, not from evidence:** line ports in both ends and four mounting tabs

## Model and FT-1

- Bounding box 180.0 × 102.0 × 60.0 mm, volume 123.6 cm³ (547.8 g in Ti-6Al-4V by handbook density; 330.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.185x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.183 (up axis z, height 60.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.185 (up axis z, height 60.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.11 (up axis y, height 102.0 mm)
- Fine features: none flagged
- Full-size section that fits: none cut: a guessed shape (grade D); one end of the box (corner radii, 3 mm walls, line port) as an 11 mm slab would fit T3 at about 0.65x

## Printing it on FT-1

180 x 102 x 60 mm: the whole part fits FT-1 only at 0.19x on D40. A guessed shape (grade D), so no print piece is cut until better geometry turns up.

## Notes

S1 does not say which boat it sailed on.
