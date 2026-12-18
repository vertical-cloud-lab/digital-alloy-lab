# Vallourec WAAM riser lifting plug, VAM TTR HW connection, 100 t (Timor Sea workover, 2022): reconstruction

Handling tool for a workover riser string: it screws into the top riser joint's VAM TTR box so the rig's elevator can lift the string (100 t). Printed by WAAM so a non-standard size could be delivered in under two months (S1).

Catalog row `vallourec-weatherford-viv-ttr-hw-lifting-plug` in [`../catalog.md`](../catalog.md). Process WAAM, then machining, testing and VAM threading, material Steel (grade not stated). **Fidelity D**: S1 gives the connection, capacity, process chain and the 15% larger diameters, with one photo and no dimensions. The riser size (9-5/8 in) is our estimate; the pin, body, elevator shoulder, collar and bore are a typical lift plug, with the shoulder 15% larger than the body as S1 states. The VAM TTR thread is proprietary and not drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`vallourec-weatherford-viv-ttr-hw-lifting-plug.step`](vallourec-weatherford-viv-ttr-hw-lifting-plug.step), [`vallourec-weatherford-viv-ttr-hw-lifting-plug.stl`](vallourec-weatherford-viv-ttr-hw-lifting-plug.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Vallourec delivers 3D-printed plugs for offshore Australia intervention](https://www.offshore-mag.com/regional-reports/australia-new-zealand/article/14223264/vallourec-delivers-3dprinted-plugs-for-offshore-australia-intervention) (Offshore Magazine, 2022-01-07) | copyrighted, cited only | VAM TTR HW riser lifting plugs, 100 metric ton lift capacity; WAAM (welding source on a robot arm) in Singapore, then machined, tested and VAM threaded; special non-standard diameters (15% higher) to fit Weatherford's existing equipment; delivered in under two months instead of three to four; Timor Sea workover |
| S2 | [Vallourec 3D prints WAAM downhole part to American Petroleum Institute standards](https://3dprint.com/313061/vallourec-3d-prints-waam-downhole-part-to-american-petroleum-institute-standards/) (3DPrint.com, 2024) | copyrighted, cited only | the 100 t lifting plug among Vallourec's WAAM parts, made in one-third the time of a forged part; carbon steel in general (catalog row) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the connection (VAM TTR HW), the 100 t capacity, the WAAM-machine-thread chain and the 15% larger diameters; the photo shows a turned, stepped plug.
2. The model is revolved: a tapered pin envelope, a 244.5 mm body (9-5/8 in riser, our estimate), an 18 degree elevator taper up to a shoulder 15% larger (281 mm), a collar, a top neck and a 100 mm bore.
3. The thread is proprietary and not drawn; the lengths are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `riser_od` | 244.5 mm | est.: 9-5/8 in heavy-wall riser (S1 gives VAM TTR HW, not the size) | +-30 |
| `shoulder_ratio` | 1.15 ratio | S1: special non-standard diameters, 15% higher | +-0.02 |
| `pin_len` | 125 mm | est.: VAM TTR pin with its seal and shoulder (thread not drawn) | +-30 |
| `pin_od_base` | 232 mm | est.: pin OD at the shoulder | +-10 |
| `pin_od_nose` | 220 mm | est.: pin OD at the nose (tapered thread envelope) | +-10 |
| `body_len` | 260 mm | est. | +-80 |
| `shoulder_angle` | 18 deg | est.: standard 18 degree elevator taper | +-3 |
| `collar_len` | 45 mm | est. | +-15 |
| `top_od` | 190 mm | est.: neck above the collar | +-25 |
| `top_len` | 90 mm | est. | +-30 |
| `bore` | 100 mm | est.: through bore | +-30 |

## What the evidence pins down

- VAM TTR HW connection, 100 t lift capacity (S1)
- WAAM in Singapore, then machined, tested and VAM threaded; under two months instead of three to four (S1)
- diameters 15% above standard to fit the existing handling equipment (S1)

## Still guessed

- the riser size
- all lengths
- which diameters were enlarged (we enlarged the elevator shoulder)
- the steel grade
- **Plausible, not from evidence:** 9-5/8 in (244.5 mm) riser size
- **Plausible, not from evidence:** 125 mm tapered pin envelope with a relief groove (thread not drawn)
- **Plausible, not from evidence:** 260 mm body, 18 degree elevator taper to a 281 mm shoulder and collar
- **Plausible, not from evidence:** 190 mm top neck with two handling grooves and a 100 mm bore

## Model and FT-1

- Bounding box 576.4 × 281.1 × 281.0 mm, volume 21095.8 cm³ (165602.0 g in Steel (grade not stated) by handbook density; 56325.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0534x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0391 (up axis z, height 281.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0534 (up axis z, height 281.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.034 (up axis y, height 281.09 mm)
- Fine features: none flagged
- Full-size section that fits: not a resolution piece: a scale model (about 0.05x) fits D40; or a full-size 11 mm slab of the shoulder (WAAM wall plus machined taper) on T3

## Printing it on FT-1

The plug is about 281 mm across and 560 mm long, a WAAM part. On FT-1 it is only useful as a scale model (about 0.05x on D40) or a
full-size slab through the elevator shoulder; its point is the WAAM near-net shape plus machining route, which FT-1's LPBF
does not test.
