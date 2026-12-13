# GEnx-2B PDOS bracket (envelope reconstruction): reconstruction

Bracket on the GEnx-2B engine (PDOS, as named by the catalog) printed in cobalt-chrome in place of a nickel superalloy part; FAA approved in 2018 (S1).

Catalog row `ge-genx-2b-pdos-bracket` in [`../catalog.md`](../catalog.md). Process LPBF, material cobalt-chrome. **Fidelity D**: the source gives the material (CoCr replacing a nickel superalloy) and the engine only; the shape is a plausible ribbed bracket with a base, pocketed wall, gussets and a clevis lug.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-genx-2b-pdos-bracket.step`](ge-genx-2b-pdos-bracket.step), [`ge-genx-2b-pdos-bracket.stl`](ge-genx-2b-pdos-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [GE receives FAA approval for 3D printed engine bracket](https://3dprint.com/229050/ge-receives-faa-approval-for-3d-printed-engine-bracket/) (3DPrint.com, 2018-11-02) | copyrighted, cited only | cobalt-chrome bracket replacing a nickel superalloy part; photos (not committed) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No dimensions or drawings are public. A 110 x 50 mm base with four bolt holes, a 40 mm pocketed upright wall, two gussets and a clevis lug is drawn as a stand-in for a typical engine bracket (grade D).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_l` | 110 mm | est.: plausible for this part type, not published | +-30 mm |
| `base_w` | 50 mm | est.: plausible for this part type, not published | +-15 mm |
| `base_t` | 4 mm | est.: plausible for this part type, not published | +-1.5 mm |
| `wall_h` | 40 mm | est.: plausible for this part type, not published | +-15 mm |
| `wall_t` | 3 mm | est.: plausible for this part type, not published | +-1 mm |
| `bolt_dia` | 6.5 mm | est.: plausible for this part type, not published | +-1 mm |
| `pocket` | 14 mm | est.: plausible for this part type, not published | unknown |
| `lug_dia` | 20 mm | est.: plausible for this part type, not published | unknown |
| `lug_hole` | 8 mm | est.: plausible for this part type, not published | unknown |

## What the evidence pins down

- cobalt-chrome LPBF bracket for the GEnx-2B (FAA-approved 2018)

## Still guessed

- everything geometric
- **Plausible, not from evidence:** base plate, pocketed upright wall, gussets, lug and all dimensions

## Model and FT-1

- Bounding box 110.0 × 50.0 × 54.0 mm, volume 32.6 cm³ (None g in cobalt-chrome by handbook density; 87.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.3x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.22 (up axis y, height 50.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.3 (up axis y, height 50.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.186 (up axis y, height 50.0 mm)
- Fine features: none flagged
- Full-size section that fits: the base plate with the lower 8 mm of the wall and gusset at full size on T3

## Printing it on FT-1

The whole bracket is 110 x 50 mm and 54 mm tall (with the lug): the footprint fits the T3 plate but the height needs about 0.2x (best whole-part scale 0.3x lying on its side on D40). Print the base with 8 mm of the wall and the gusset roots at full size for 3 mm wall and 6.5 mm hole checks.
