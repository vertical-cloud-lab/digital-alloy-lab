# Reduction gear main shaft of a ROK Navy surface ship, repaired by laser powder DED (KITECH): reconstruction

Main shaft of the reduction gear between a high-speed engine and the propeller shaft on one of the ROK Navy's major surface ships; it reduces speed and carries the torque (S1).

Catalog row `rokn-reduction-gear-main-shaft-ded-repair` in [`../catalog.md`](../catalog.md). Process Laser powder DED repair (InssTek DMT, MX-3 shown) of the damaged area, then machined, material AISI 4340. **Fidelity D**: only the 1.8 m length is stated (S1); one end's steps are read from the photo in proportion, with an estimated 130 mm diameter as the scale, and the rest is a plausible gear shaft.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `rokn-reduction-gear-main-shaft-ded-repair.step` and `rokn-reduction-gear-main-shaft-ded-repair.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [KITECH and Navy successfully operate 'gearbox main shaft' repaired by 3D printing for 18 months](https://www.asiae.co.kr/en/article/2021081809525561798) (The Asia Business Daily (Asia Economy), 2021-08-18) | copyrighted, cited only | reduction gear main shaft of the Navy's main ships, about 1.8 m long; DED repair of the defective area in January 2020; repair in one month at 1/20 of the cost of a new shaft; photo 1 (745 x 419 px): deposition on a stepped section of the shaft; photo 2: an InssTek MX-3 DMT (laser powder DED) machine |
| S2 | [KITECH press release on the 3D-printed repair of the Navy's reduction gear main shaft (Korean, HWP file)](https://www.kitech.re.kr/api/v1/attachment/448b5896-ee7e-4a1f-a763-b3cbaf9be602/download) (Korea Institute of Industrial Technology (KITECH), 2021-08) | copyrighted, cited only | the original release behind S1: 1.8 m, a new shaft takes over six months, the repair a sixth of the time at a twentieth of the cost, 1.5 years at sea; its photos are the same two as S1's (no whole-shaft photo) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S1's first photo shows the DED head depositing on a stepped section of the shaft in a chuck. Read side-on (745 px wide): the section being repaired is 160 px across, the end journal 105 px, a threaded section 120 px (55 px long), a seat 115 px (70 px long), the repaired section 220 px long, a 140 px step (130 px long) and a larger hub of about 205 px. With no scale in the photo, the repaired section is taken as 130 mm (0.81 mm/px). The deposit is the band at the repaired section's left shoulder, about 352 mm from the coupling end in the model. Everything beyond the photo (the gear seat in the middle and a far end that mirrors the near one) is plausible, set to make the stated 1.8 m.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 1800 mm | S1 (stated: 1.8 meters in length) | +-50 mm |
| `d_repair` | 130 mm | est.: the repaired section (160 px), sets the scale of the photo | +-35 mm |
| `d_journal` | 85 mm | S1 photo 1: end journal 105 px, in proportion | +-30 % |
| `d_thread` | 98 mm | S1 photo 1: threaded section (locknut) 120 px | +-30 % |
| `l_thread` | 45 mm | S1 photo 1: 55 px long | +-30 % |
| `d_seat` | 93 mm | S1 photo 1: bearing seat 115 px | +-30 % |
| `l_seat` | 57 mm | S1 photo 1: 70 px long | +-30 % |
| `l_repair` | 179 mm | S1 photo 1: repaired section 220 px long; the deposit is the band at its left shoulder | +-30 % |
| `d_step` | 114 mm | S1 photo 1: step 140 px | +-30 % |
| `l_step` | 106 mm | S1 photo 1: 130 px long | +-30 % |
| `d_hub` | 167 mm | S1 photo 1: larger hub at the right edge, about 205 px | +-30 % |
| `l_journal` | 250 mm | est.: coupling journal (the photo shows it running into the chuck) | +-80 mm |
| `key_w` | 25 mm | est.: keyway for an 86 mm coupling journal (DIN 6885 range) | +-5 mm |
| `key_d` | 9 mm | est. | +-3 mm |
| `band_w` | 25 mm | S1 photo 1: deposit band about 25 px wide at the shoulder | +-10 mm |

## What the evidence pins down

- about 1.8 m long, the reduction gear's main shaft, damaged by vibration and heavy loads; repaired by DED in one month at 1/20 of a new shaft's cost; 18 months at sea without defects (S1)
- the repaired section and the steps next to it: journal, thread, seat, repaired section, step, hub (S1 photo 1)

## Still guessed

- every diameter's absolute value (+-30 %)
- everything outside photo 1: gear seat, far end, keyways
- **Plausible, not from evidence:** 130 mm diameter at the repaired section (sets the scale)
- **Plausible, not from evidence:** a 167 mm gear seat filling the middle; the far end mirroring the near one
- **Plausible, not from evidence:** keyed coupling journal, locknut thread drawn plain
- **Plausible, not from evidence:** 4340-type alloy steel (the shaft's steel is not stated)

## Model and FT-1

- Bounding box 1800.0 × 166.9 × 166.9 mm, volume 24462.1 cm³ (192027.7 g in AISI 4340 by handbook density; 65313.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0631x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0631 (up axis y, height 166.95 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0199 (up axis y, height 166.95 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0115 (up axis y, height 166.95 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm disc cut across the repaired section is 130 mm across, too big for T3; print a 108 x 47 x 11 mm chord slice through the deposit band and the substrate below it

## Printing it on FT-1

A 1.8 m steel shaft is not an FT-1 part; the useful FT-1 test is the repair itself: deposit-on-substrate coupons (a 108 x 47 x 11 mm slice through the band and the shaft steel under it), or the whole shaft at 0.06x on T3 laid flat.

## Notes

The researchers named in S1 are omitted. The source says the DED process stacks dissimilar materials on the defective area; the deposited alloy is not named.
