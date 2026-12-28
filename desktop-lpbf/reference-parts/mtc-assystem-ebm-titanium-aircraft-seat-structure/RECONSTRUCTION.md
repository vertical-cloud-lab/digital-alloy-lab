# Topology-optimized aircraft seat leg bracket (strut network between a base foot and seat-pan lugs, envelope): reconstruction

Topology-optimized seat bracket or leg for a passenger aircraft seat, made by electron-beam melting at the Manufacturing Technology Centre with Assystem.

Catalog row `mtc-assystem-ebm-titanium-aircraft-seat-structure` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity D**: the MTC case study page is not retrievable beyond its title and teaser; no dimensions. A lattice-of-struts leg bracket sized for a single passenger-seat leg is a plausible shape of a topology-optimized seat bracket.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`mtc-assystem-ebm-titanium-aircraft-seat-structure.step`](mtc-assystem-ebm-titanium-aircraft-seat-structure.step), [`mtc-assystem-ebm-titanium-aircraft-seat-structure.stl`](mtc-assystem-ebm-titanium-aircraft-seat-structure.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Next Generation Additively Manufactured Aircraft Seat Structure](https://the-mtc.org/case-studies/next-generation-additively-manufactured-aircraft-seat-structure/) (Manufacturing Technology Centre, ) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 170 x 90 mm foot plate, eight stout struts (20 mm and 14 mm diameter) in two tiers and a top pair of lugs with 20 mm bores stands for an organic seat leg of 260 mm height; EBM powder bed fusion suits fat struts, so the 10 mm radius is plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 260 mm | est.: plausible, no published value | +-30 % |
| `foot_len` | 170 mm | est.: plausible, no published value | +-30 % |
| `foot_w` | 90 mm | est.: plausible, no published value | +-30 % |
| `foot_t` | 12 mm | est.: plausible, no published value | +-40 % |
| `top_w` | 110 mm | est.: plausible, no published value | +-30 % |
| `strut_r` | 10 mm | est.: plausible, no published value; EBM prefers fat struts | +-40 % |
| `lug_od` | 46 mm | est.: plausible, no published value | +-30 % |
| `lug_bore` | 20 mm | est.: plausible, no published value | +-30 % |
| `bolt_dia` | 9 mm | est.: plausible, no published value | +-30 % |

## What the evidence pins down

- MTC and Assystem: an EBM titanium topology-optimized aircraft seat structure (case study listing only; page content not retrievable)

## Still guessed

- every dimension and the organic form
- **Plausible, not from evidence:** strut layout and cross-sections, a topology-optimized shape is organic; this is a strut-network surrogate

## Model and FT-1

- Bounding box 170.1 × 90.1 × 263.1 mm, volume 531.8 cm³ (2356.0 g in Ti-6Al-4V by handbook density; 1420.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.122x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.122 (up axis y, height 90.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.122 (up axis y, height 90.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0767 (up axis x, height 170.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 x 50 x 11 mm cut of the foot plate with a strut root, at full size on T3

## Printing it on FT-1

At 263 mm tall the leg needs about 0.12 scale on T3 (its 20 mm struts become 2.4 mm, still printable, and the 20 mm lug bores 2.4 mm), a workable geometry check of the strut network. Print the foot plate with strut roots (100 x 50 x 11 mm) at full size on T3 for the node-to-plate joints.
