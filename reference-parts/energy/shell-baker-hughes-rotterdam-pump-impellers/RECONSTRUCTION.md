# Shell / Baker Hughes printed centrifugal pump impeller, Shell Energy and Chemicals Park Rotterdam (2022): reconstruction

Impeller of a refinery centrifugal pump. Printing on demand from a digital inventory replaces holding a spare (about $100,000 per pump, per Shell) and a long casting lead time (S1).

Catalog row `shell-baker-hughes-rotterdam-pump-impellers` in [`../catalog.md`](../catalog.md). Process Metal AM (process not stated), material Steel (grade not stated). **Fidelity D**: S1 gives the site, the pump type and the partner, with two uncaptioned photos and no dimensions, alloy, process or count. The model is a plausible closed refinery process-pump impeller.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`shell-baker-hughes-rotterdam-pump-impellers.step`](shell-baker-hughes-rotterdam-pump-impellers.step), [`shell-baker-hughes-rotterdam-pump-impellers.stl`](shell-baker-hughes-rotterdam-pump-impellers.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Shell 3D prints impellers for pump for its Dutch refinery](https://3dprint.com/291155/shell-3d-prints-impellers-for-pump-for-its-dutch-refinery/) (3DPrint.com, 2022-05-10) | copyrighted, cited only | printed impellers in a centrifugal pump at the Shell Energy and Chemicals Park Rotterdam, with Baker Hughes (qualified by Shell to supply its Italian oil operations); a digital impeller portfolio and a repeatable vendor qualification process as goals; spares holding about $100,000 per pump; no size, alloy, process or count |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the site, the pump type and the partner; nothing about the geometry is public.
2. The model uses this folder's closed-impeller generator (`_lib/impeller.py`): a 280 mm back shroud with hub, a conical front shroud with a wear-ring land, six backward-swept vanes and a keyed bore.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 280 mm | est.: impeller of an API 610 refinery process pump (S1 gives no size) | +-100 |
| `eye` | 120 mm | est. | +-25 |
| `hub` | 80 mm | est. | +-15 |
| `bore` | 55 mm | est. | +-12 |
| `hub_len` | 70 mm | est. | +-15 |
| `b2` | 20 mm | est. | +-8 |
| `b1` | 48 mm | est. | +-10 |
| `shroud_t` | 6 mm | est. | +-2 |
| `n_vanes` | 6 count | est. | +-2 |
| `vane_t` | 5.5 mm | est. | +-1.5 |
| `wrap` | 90 deg | est. | +-25 |
| `r_in` | 64 mm | est. | +-10 |
| `ring_od` | 140 mm | est.: front wear-ring land | +-15 |

## What the evidence pins down

- printed impellers running in a centrifugal pump at the Shell Energy and Chemicals Park Rotterdam, made with Baker Hughes (S1)
- spares holding of about $100,000 per pump, the cost a digital impeller portfolio aims to cut (S1)

## Still guessed

- every dimension
- the vane count and shape
- the alloy and process
- how many impellers
- **Plausible, not from evidence:** 280 mm closed impeller with a 120 mm eye
- **Plausible, not from evidence:** six backward-swept 5.5 mm vanes, 90 degrees of wrap, 20 mm outlet width
- **Plausible, not from evidence:** 6 mm shrouds, wear-ring land, keyed 55 mm bore

## Model and FT-1

- Bounding box 279.8 × 280.0 × 97.6 mm, volume 1174.1 cm³ (9217.0 g in Steel (grade not stated) by handbook density; 3135.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.128x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.113 (up axis z, height 97.6 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.128 (up axis z, height 97.6 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0743 (up axis z, height 97.6 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab through the hub and one vane passage on T3; or a 0.13x scale model on D40

## Printing it on FT-1

The impeller is about 280 mm across: a 0.13x model on D40, or a full-size slab on T3 through the hub, both shrouds and a vane passage. Its value to the lab is less the geometry than the qualification route: Shell and Baker Hughes aimed for a repeatable way to qualify printed-impeller vendors.
