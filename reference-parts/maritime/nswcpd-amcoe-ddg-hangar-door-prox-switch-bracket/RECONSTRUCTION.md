# Helicopter hangar door proximity switch bracket (DDG 97, DDG 111): typical right-angle bracket for an M18 sensor: reconstruction

Mount for the proximity (door-position) switch of the helicopter hangar door on an Arleigh Burke-class destroyer (S1).

Catalog row `nswcpd-amcoe-ddg-hangar-door-prox-switch-bracket` in [`../catalog.md`](../catalog.md). Process Laser powder bed fusion (S4), material 316L. **Fidelity D**: S1-S4 name the part, its job and its lead times and the alloy family and process (S4) but publish no photo or dimension; the model is a typical L bracket with a gusset, an M18 sensor hole and two slots.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `nswcpd-amcoe-ddg-hangar-door-prox-switch-bracket.step` and `nswcpd-amcoe-ddg-hangar-door-prox-switch-bracket.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NSWCPD helo hangar door team earns NAVSEA Readiness Generation Award](https://www.dvidshub.net/news/570334/nswcpd-helo-hangar-door-team-earns-navsea-readiness-generation-award) (NSWC Philadelphia Division via DVIDS, 2026-07-20) | US-gov public domain | the proximity switch bracket failure on DDG 97 and DDG 111, 19-day delivery, provisioned in the Navy's supply system; no geometry |
| S2 | [Interview: why 3D printing is poised to accelerate US Navy shipbuilding](https://3dprintingindustry.com/news/interview-why-3d-printing-is-poised-to-accelerate-u-s-navy-shipbuilding-240965/) (3D Printing Industry, 2025-06-19) | copyrighted, cited only | 40-week quoted lead time; installed in just over two weeks; design file inventoried |
| S3 | [NSWCPD honors employees at third quarter awards ceremony](https://www.navsea.navy.mil/Media/News/Article-View/Article/4213160/nswcpd-honors-employees-at-third-quarter-awards-ceremony/) (NAVSEA (NSWC Philadelphia Division), 2025-06-11) | US-gov public domain | 'Helo Hanger Door Bracket' provisioned as one of the first metal parts in the supply system |
| S4 | [The Navy's Big 3-D Printing Bet](https://news.usni.org/?p=123296) (USNI News, 2026-04) | copyrighted, cited only | USS Halsey's hangar door bracket: a stainless steel replacement bracket, built and certified in 21 days on a laser powder bed printer; text only, no photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing about the shape is published. A right-angle bracket stands in: a slotted foot, an upright with an 18.5 mm sensor hole and a triangular gusset, 5 mm thick.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_w` | 70 mm | est.: foot plate of a switch bracket | +-15 mm |
| `base_d` | 45 mm | est. | +-10 mm |
| `arm_h` | 55 mm | est.: height of the switch arm | +-15 mm |
| `arm_w` | 40 mm | est. | +-10 mm |
| `t` | 5 mm | est.: sheet-like thickness for a failed stamped bracket's replacement | +-1.5 mm |
| `switch_hole` | 18.5 mm | est.: M18 inductive proximity switch clearance (standard M18 x 1 sensor) | +-0.5 mm |
| `slot_w` | 8.5 mm | est.: M8 mounting slots in the foot | +-1 mm |
| `slot_l` | 18 mm | est. | +-4 mm |
| `gusset` | 15 mm | est.: gusset leg length, kept below the M18 sensor's lock nut (24 mm across flats) under the hole | +-5 mm |
| `hole_z` | 35 mm | est.: sensor hole center 20 mm below the top of the upright | +-8 mm |

## What the evidence pins down

- a bracket that mounts a proximity switch on the helicopter hangar door of DDG 97 and DDG 111, replaced in 19 days (S1)
- a metal part, provisioned in the Navy's supply system (S3)
- stainless steel, laser powder bed fusion, built and certified in 21 days (S4)

## Still guessed

- every dimension and the sensor size
- the stainless grade
- **Plausible, not from evidence:** 70 x 45 mm foot with two slotted holes, a 40 x 55 mm upright with the M18 hole, a gusset
- **Plausible, not from evidence:** 5 mm thickness
- **Plausible, not from evidence:** 316L (S4: stainless steel; the grade is not stated)

## Model and FT-1

- Bounding box 70.0 × 45.0 × 55.0 mm, volume 23.2 cm³ (184.6 g in 316L by handbook density; 62.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.333x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.244 (up axis y, height 45.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.333 (up axis y, height 45.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.267 (up axis y, height 45.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole bracket (70 x 50 x 55 mm) is too tall for T3's 11 mm build; print it at 0.33x on D40, or a full-size 11 mm slab through the foot and gusset base

## Printing it on FT-1

70 x 50 x 55 mm: too tall at full size (11 mm on T3, 15 mm on D40). Laid flat on its side on T3 it is 70 x 55 mm by 50 mm, still too tall; print it at about 0.33x on D40, or a full-size slice of the foot (slots, 5 mm plate) and gusset base.

## Notes

A placeholder until a photo appears. Individuals named in the sources are omitted.
