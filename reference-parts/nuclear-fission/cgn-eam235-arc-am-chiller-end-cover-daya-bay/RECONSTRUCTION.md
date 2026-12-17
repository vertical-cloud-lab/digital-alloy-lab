# Chiller end cover (head) of the compressed-air production system refrigeration unit: reconstruction

Water head of the chiller in the refrigeration unit that dries the plant's compressed air at Daya Bay; reported as the first engineering use of metal AM in China's nuclear power sector [S1]

Catalog row `cgn-eam235-arc-am-chiller-end-cover-daya-bay` in [`../catalog.md`](../catalog.md). Process wire-arc DED ("electric melting" additive manufacturing), material EAM235 alloy (C-Si-Mn-Cr-Ni-Mo-Cu steel; 7.85 g/cm3 of steel used). **Fidelity D**: CGN's report (S1) gives the part type, the EAM235 alloy and the arc-based process, but no size, photo or drawing. The model is a generic two-pass water head of a shell-and-tube chiller in the researcher's estimated 500 mm envelope.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`cgn-eam235-arc-am-chiller-end-cover-daya-bay.step`](cgn-eam235-arc-am-chiller-end-cover-daya-bay.step), [`cgn-eam235-arc-am-chiller-end-cover-daya-bay.stl`](cgn-eam235-arc-am-chiller-end-cover-daya-bay.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [CGN: metal 3D-printed chiller end cover completes engineering demonstration application at Daya Bay NPP (Chinese)](https://www.nbd.com.cn/articles/2018-02-12/1192392.html) (National Business Daily (nbd.com.cn), from CGN information, 2018-02-12) | copyrighted, cited only | part, EAM235 alloy, electric-melting AM, reason (obsolete imported spare), demonstration at Daya Bay |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The only source (S1, from CGN) names the part, the EAM235 alloy (C, Si, Mn, Cr, Ni, Mo, Cu) and the arc-based "electric melting" AM process. The cover is drawn as a typical two-pass water head in the researcher's estimated 500 mm envelope with a 12 mm wall: a bolted flange ring, a cylindrical water box with a flat end, a pass-partition rib across it and two DN100 nozzles, one on each side of the rib. The section plane is set just off the rib so the box interior shows.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `end_cover_outer_diameter` | 500 mm | est.: typical shell-and-tube chiller head for a plant compressed-air refrigeration dryer — end cover outer (flange) diameter | +-250 |
| `wall_thickness` | 12 mm | est.: low-pressure water head — wall thickness | +-6 |
| `box_id` | 400 mm | est.: water box bore inside the bolted flange ring — water box inner diameter | +-200 |
| `box_depth` | 130 mm | est.: water box depth for two-pass flow with DN100 nozzles — water box depth (flange face to end) | +-60 |
| `flange_t` | 25 mm | est.: bolted flange ring for a low-pressure water head — flange thickness | +-10 |
| `bolt_pcd` | 465 mm | est.: bolt circle in the flange ring — bolt circle | +-30 |
| `bolt_n` | 16 count | est. — bolt count | +-6 |
| `bolt_hole` | 22 mm | est.: clearance for M20 bolts — bolt hole | +-4 |
| `rib_t` | 12 mm | est.: pass-partition rib, same as the wall — pass-partition rib thickness | +-6 |
| `nozzle_od` | 114.3 mm | est.: DN100 (NPS 4) water nozzles — nozzle outer diameter | +-40 |
| `nozzle_wall` | 6 mm | est.: NPS 4 schedule 40 wall (6.0 mm) — nozzle wall | +-2 |
| `nozzle_len` | 100 mm | est.: nozzle stub length beyond the end — nozzle length | +-40 |
| `nozzle_x` | 100 mm | est.: one nozzle on each side of the partition rib — nozzle offset from the axis | +-30 |

## What the evidence pins down

- a chiller end cover of the compressed-air system refrigeration unit at Daya Bay, made by arc-based AM in EAM235 alloy to replace an obsolete imported spare (S1)
- in engineering demonstration use since early 2018 (S1)

## Still guessed

- size, shape (dished or flat), nozzles and partition
- alloy density and properties
- operating history after 2018
- **Plausible, not from evidence:** the whole geometry: a 500 mm flange ring with 16 M20 holes, a 400 mm water box 130 mm deep with a flat end, a pass-partition rib and two DN100 nozzles

## Model and FT-1

- Bounding box 499.7 × 499.8 × 242.0 mm, volume 5772.8 cm³ (45316.3 g in EAM235 alloy (C-Si-Mn-Cr-Ni-Mo-Cu steel; 7.85 g/cm3 of steel used) by handbook density; 15413.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.062x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0455 (up axis z, height 242.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.062 (up axis z, height 242.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0416 (up axis z, height 242.0 mm)
- Fine features: smallest wall 0.372 mm at 0.062 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 108 x 47 x 11 mm piece of the flange-to-box corner (12 mm wall and 25 mm flange), on the T3 plate

## Printing it on FT-1

A ~500 mm, ~240 mm deep head is far beyond FT-1 (and was made by wire-arc DED, not LPBF). For a material comparison, print a full-size block of the flange-to-wall corner on T3.
