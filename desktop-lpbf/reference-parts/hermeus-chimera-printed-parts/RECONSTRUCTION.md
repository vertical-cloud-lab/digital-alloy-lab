# Hermeus Chimera engine duct ring (stand-in): reconstruction

Hermeus's Chimera combined-cycle engine uses printed Inconel 718 parts (S1); the specific parts are not identified.

Catalog row `hermeus-chimera-printed-parts` in [`../catalog.md`](../catalog.md). Process LPBF, material Inconel 718. **Fidelity D**: S1 says printed Inconel 718 parts exist but not which; no geometry is public, so a bolted duct ring with struts stands in.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`hermeus-chimera-printed-parts.step`](hermeus-chimera-printed-parts.step), [`hermeus-chimera-printed-parts.stl`](hermeus-chimera-printed-parts.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Hermeus passes new hypersonic testing milestone with 3D printed Mach 5 Chimera engine](https://3dprintingindustry.com/news/hermeus-passes-new-hypersonic-testing-milestone-with-3d-printed-mach-5-chimera-engine-218281/) (3D Printing Industry, 2022-12-07) | copyrighted, cited only | 3D-printed Inconel 718 engine parts; which parts is not stated |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing geometric is published. A generic bolted duct ring: 160 mm tube, flanges at both ends, four thin cross struts, bolt circle between wall and rim.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 160 mm | est.: engine duct ring | +-60 mm |
| `wall` | 2 mm | est. | unknown |
| `len` | 70 mm | est. | +-30 mm |
| `fl_od` | 200 mm | est. | +-60 mm |
| `fl_t` | 8 mm | est. | +-3 mm |
| `bolts` | 12 mm | est. | +-4 |
| `bolt` | 6.5 mm | est. | +-1 mm |
| `nstrut` | 4 mm | est. | +-2 |
| `strut_t` | 2.5 mm | est. | unknown |

## What the evidence pins down

- Inconel 718 LPBF engine parts for a Mach 5 turbine-based combined-cycle engine

## Still guessed

- which parts are printed, all dimensions
- **Plausible, not from evidence:** 160 mm duct ring, 2 mm wall, two 200 mm flanges with 12 bolt holes each, four thin struts
- **Plausible, not from evidence:** the identity of the part

## Model and FT-1

- Bounding box 200.1 × 200.2 × 70.3 mm, volume 326.7 cm³ (None g in Inconel 718 by handbook density; 872.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.179x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis z, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.179 (up axis z, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.104 (up axis z, height 70.0 mm)
- Fine features: smallest wall 0.358 mm at 0.179 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 40 mm arc of the ring with both flanges and one strut at full size on the T3 plate

## Printing it on FT-1

The ring is 200 mm across: best FT-1 scale about 0.2 on T3 (walls then 0.4 mm). At full size print a **40 mm arc with both flanges and a strut** (flange 8 mm thick, wall 2 mm) on T3, 70 mm long: lie it on its side. Inconel 718 is not on FT-1 yet; use 316L for geometry.
