# Freemelt E-PBF tungsten component for JT-60SA (grade D stand-in tile): reconstruction

Tungsten plasma-facing component, made in the thousands by electron-beam powder bed fusion.

Catalog row `freemelt-ebpbf-tungsten-components-jt60sa` in [`../catalog.md`](../catalog.md). Process EB-PBF, material W. **Fidelity D**: the order (33,000 tungsten parts for JT-60SA), process and density are published (S1, S2); the part type and size are not, so a small tile stands in.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `freemelt-ebpbf-tungsten-components-jt60sa.step` and `freemelt-ebpbf-tungsten-components-jt60sa.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Freemelt receives F4E order with a base value of SEK 55 million to manufacture fusion components](https://www.inderes.dk/en/releases/freemelt-receives-f4e-order-with-a-base-value-of-sek-55-million-to-manufacture-fusion-components) (Freemelt (company release), 2026-09-09) | copyrighted, cited only | 33,000 tungsten-based components for JT-60SA; deliveries through 2028 |
| S2 | [Technology offer: manufacturing of high-density tungsten parts with complex geometries using E-PBF technology](https://fusion-technology-transfer.europa.eu/wp-content/uploads/2026/03/Technology-offer_Freemelt-.pdf) (Fusion for Energy technology transfer, with Freemelt, 2026-03) | copyrighted, cited only | ITER-relevant tiles and blocks; density above 99.9 % |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 25 x 25 x 6 mm tile with a chamfered plasma face, standing in for an unpublished part.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 25 mm | est.: small tile | +-10 |
| `wid` | 25 mm | est. | +-10 |
| `thk` | 6 mm | est. | +-3 |
| `chamfer` | 0.5 mm | est.: edge chamfer on the plasma face | +-0.3 |

## What the evidence pins down

- E-PBF tungsten, density above 99.9 % (S2)
- 33,000 parts for JT-60SA, deliveries through 2028 (S1)

## Still guessed

- what the parts are
- their geometry
- **Plausible, not from evidence:** the whole shape and size

## Model and FT-1

- Bounding box 25.0 × 25.0 × 6.0 mm, volume 3.7 cm³ (72.1 g in W by handbook density; 10.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.83 (up axis z, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.01 (up axis z, height 6.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.6 (up axis x, height 25.0 mm)
- Fine features: none flagged
- Full-size section that fits: whole part (stand-in)

## Printing it on FT-1

Fits FT-1 at full size; as a stand-in it only checks flatness and edge quality.
