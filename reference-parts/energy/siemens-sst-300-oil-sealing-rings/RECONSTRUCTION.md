# Siemens SST-300 bearing oil sealing ring (AM, consolidated from a two-part ring): reconstruction

Oil sealing ring at a bearing of the Siemens SST-300 industrial steam turbine: it keeps the bearing oil in the housing around the rotating shaft. Siemens printed two rings in metal for JSW Steel's plant in Salem, India, with lead time cut by up to 40 % (S1).

Catalog row `siemens-sst-300-oil-sealing-rings` in [`../catalog.md`](../catalog.md). Process metal AM (technology not stated), material Steel (grade not stated). **Fidelity D**: The Siemens feature (read) states two rings, the plant, a metal AM process and the lead-time saving; no size, material or drawing. The ring is a typical bearing oil seal ring at a plausible size.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-sst-300-oil-sealing-rings.step`](siemens-sst-300-oil-sealing-rings.step), [`siemens-sst-300-oil-sealing-rings.stl`](siemens-sst-300-oil-sealing-rings.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Siemens sets innovation milestone: first 3D-printed parts for industrial steam turbine](https://press.siemens.com/global/en/feature/siemens-sets-innovation-milestone-first-3d-printed-parts-industrial-steam-turbine) (Siemens, n.d.) | copyrighted, cited only | page read: two oil sealing rings 3D-printed from metal for an SST-300 at JSW Steel, Salem, India; lead time cut by up to 40 %; no size, alloy or drawing |
| S2 | [Edison literature search: industrial and power-generation gas turbines](../edison/gas-turbines-power/answer.md) (this repository, edison/gas-turbines-power/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 (read) gives count, plant, the AM route and the lead-time claim; nothing about size or design.
2. A 300 x 200 x 40 mm ring with four labyrinth ridges, an internal oil gallery with 24 holes of 2 mm into the bore, a
   feed port and six drain holes is drawn at a plausible size.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 300 mm | est.: bearing seal ring for the shaft of a mid-size industrial steam turbine (SST-300, up to ~ 100 MW class) | +-35 % |
| `bore` | 200 mm | est.: shaft journal diameter plus clearance | +-35 % |
| `width` | 40 mm | est. | +-35 % |
| `teeth` | 4 count | plausible: labyrinth ridges in the bore | +-2 |
| `tooth_t` | 1.2 mm | plausible | +-0.5 |
| `tooth_h` | 2.5 mm | plausible | +-1 |
| `gallery_w` | 8 mm | plausible: oil gallery width | unknown |
| `feed_hole` | 2 mm | plausible: oil holes from gallery to bore | unknown |
| `feed_count` | 24 count | plausible | +-12 |
| `drain_count` | 6 count | plausible | +-3 |

## What the evidence pins down

- two oil sealing rings of an SST-300 industrial steam turbine, 3D-printed from metal, for JSW Steel at Salem, India (S1)
- lead time cut by up to 40 % (S1)

## Still guessed

- all dimensions
- alloy
- the internal oil channels
- process
- **Plausible, not from evidence:** 300 mm OD, 200 mm bore, 40 mm wide
- **Plausible, not from evidence:** four labyrinth ridges, an internal oil gallery with 24 holes of 2 mm into the bore, six 6 mm drain holes
- **Plausible, not from evidence:** material (the page says only metal; steel assumed for density)

## Model and FT-1

- Bounding box 310.0 × 309.1 × 40.0 mm, volume 1505.1 cm³ (11814.8 g in Steel (grade not stated) by handbook density; 4018.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.152x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.152 (up axis z, height 40.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.116 (up axis z, height 40.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0671 (up axis z, height 40.0 mm)
- Fine features: smallest channel/hole 0.304 mm at 0.152 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 mm arc segment of the ring, 11 mm wide slice through the oil holes, about 100 x 50 mm, full size on the T3 plate

## Printing it on FT-1

At 300 mm across the ring is far beyond FT-1; print a full-size 100 mm arc segment cut to 11 mm wide at the oil
gallery (the T3 plate takes 108 x 47 mm).
