# DET Diamond ETIP all-metal geothermal packer: printed Inconel 718 sleeve (482.6 mm tall, OD 119.4 mm): reconstruction

Sleeve of an all-metal, extreme-temperature retrievable isolation packer for geothermal wells (rock about 700 F): it carries the stacked metal expansion rings that seal against the casing, replacing elastomers that fail in the heat (S1).

Catalog row `det-diamond-etip-all-metal-geothermal-packer` in [`../catalog.md`](../catalog.md). Process DMLS (GE Additive X Line 2000R), material IN718. **Fidelity D**: S1 states the sleeve height (482.6 mm), its OD (over 119.4 mm), the alloy and machine, and that the expansion rings are accordion-like with internal features; it gives no bore, wall, thread, slot or port size and no drawing. The bore, thread-end reduction, ring seats, internal galleries and ports are plausible shapes, so only the envelope is pinned. The expansion rings are not modeled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`det-diamond-etip-all-metal-geothermal-packer.step`](det-diamond-etip-all-metal-geothermal-packer.step), [`det-diamond-etip-all-metal-geothermal-packer.stl`](det-diamond-etip-all-metal-geothermal-packer.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Metal 3D printing provides design freedom, durability in geothermal energy application](https://www.protolabs.com/resources/success-stories/downhole-emerging-technologies/) (Protolabs, c. 2023) | copyrighted, cited only | packer sleeve: Inconel 718, GE Additive X Line 2000R, 19 in (482.6 mm) tall, OD more than 4.7 in (119.4 mm), an early DMLS iteration, stress relieved and machined to thread each end; expansion rings: 316L or 17-4 (H900) on an M2, single or stacked, solution annealed and EDM cut from the plate, accordion-like with internal features under the outer walls; 5 iterations, 20 prototypes; slots, ports, wall and ring count not stated |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the sleeve height (482.6 mm), its OD (over 119.4 mm) and the alloys; the rings are accordion-like with internal features.
2. A revolved profile gives a 119.4 mm body, 112 mm thread ends 60 mm long and an 80 mm bore.
3. Six 40 mm external seats are cut for the rings; each has an internal gallery 5 mm below its floor, joined to the bore by 8 ports of 3 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 482.6 mm | S1 (stated: 19 in) | +-0.5 |
| `od` | 119.4 mm | S1 (stated: more than 4.7 in = 119.4 mm; taken as the lands' OD) | +0, - unknown |
| `bore` | 80 mm | est.: leaves a ~20 mm wall for the setting gallery; no bore is stated | +-15 |
| `end_od` | 112 mm | est.: reduced OD at the machined thread ends | +-6 |
| `end_len` | 60 mm | est.: thread length at each end | +-15 |
| `seat_len` | 300 mm | est.: ring-seat zone between the thread ends (482.6 - 2 x 60 less shoulders) | +-40 |
| `seat_count` | 6 count | plausible: stacked accordion rings (S1: single or stacked) | +-3 |
| `seat_depth` | 6 mm | plausible | +-3 |
| `seat_w` | 40 mm | plausible | +-10 |
| `gallery_r` | 4 mm | plausible: radial height of each internal setting gallery | +-2 |
| `gallery_h` | 24 mm | plausible | +-6 |
| `port_dia` | 3 mm | plausible: bore-to-gallery ports | +-1 |
| `port_count` | 8 count | plausible per gallery | +-4 |

## What the evidence pins down

- sleeve 482.6 mm (19 in) tall, OD more than 119.4 mm (4.7 in), Inconel 718 on an X Line 2000R, the tallest DMLS part Protolabs had made (S1)
- stress relief then machined threads at each end (S1)
- expansion rings printed separately in 316L or 17-4 on an M2, accordion-like with internal features (S1)
- five design iterations and 20 prototypes; rock about 700 F (S1)

## Still guessed

- bore and wall
- thread type and length
- ring seat count and shape
- whether any setting gallery or port exists in the sleeve
- the expansion rings' geometry (not modeled)
- **Plausible, not from evidence:** 80 mm bore (20 mm wall)
- **Plausible, not from evidence:** six 40 mm ring seats, 6 mm deep, between the thread ends
- **Plausible, not from evidence:** an internal gallery behind each seat joined to the bore by 8 ports of 3 mm
- **Plausible, not from evidence:** 112 mm thread ends 60 mm long with internal thread reliefs
- **Plausible, not from evidence:** no printed supports, no machining stock

## Model and FT-1

- Bounding box 119.3 × 119.4 × 482.6 mm, volume 2052.9 cm³ (16813.4 g in IN718 by handbook density; 5481.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0922x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0922 (up axis x, height 119.33 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0725 (up axis y, height 119.36 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0421 (up axis y, height 119.36 mm)
- Fine features: smallest channel/hole 0.277 mm at 0.0922 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an axial-plane slab 11 mm thick, 108 mm long and 47 mm across the wall (seat, gallery and ports) on the T3 plate, full size

## Printing it on FT-1

The sleeve is 482.6 mm tall, so FT-1 prints a full-size axial slab through the wall instead: 108 mm along the axis, 47 mm
radially, 11 mm thick, with two seats, a gallery and ports. Print it standing with the axis vertical-equivalent: the
3 mm ports run horizontal and need the usual overhang care; they are above FT-1's hole threshold.
