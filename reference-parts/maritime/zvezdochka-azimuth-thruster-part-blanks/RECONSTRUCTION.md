# Laser-powder-deposited ring blank for an azimuth thruster part (Zvezdochka Center of Propulsion Systems, OSK): reconstruction

Near-net-shape blank for a part of a ship's azimuth thruster (steerable propeller column), machined to the finished part; S1 does not say which part.

Catalog row `zvezdochka-azimuth-thruster-part-blanks` in [`../catalog.md`](../catalog.md). Process laser powder deposition (powder DED) on a robot cell, then final machining, material 316L. **Fidelity D**: S1 names no part, alloy or dimension except the cell's 1,100 x 500 mm envelope; the ring is the blank in S1's photo, scaled from the fixture table's hole grid with an assumed pitch.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `zvezdochka-azimuth-thruster-part-blanks.step` and `zvezdochka-azimuth-thruster-part-blanks.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Zvezdochka engineers began printing metal parts for Russian vessels (in Russian)](https://www1.ru/news/2024/03/26/inzenery-zvezdocki-nacali-pecatat-metallom-detali-dlia-rossiiskix-sudov.html) (www1.ru, 2024-03-26) | copyrighted, cited only | blanks for parts of ship azimuth thrusters by laser powder deposition; parts up to 1,100 mm across and 500 mm high; photo 1 (OSK): a robot depositing a ring blank on a fixture table with a hole grid (ring proportions and scale) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A revolved ring with an outward lip at the top. In S1's photo 1 the ring spans about 324 px where the fixture table's holes are about 33 px apart, and stands about 0.18 of its diameter. The holes are about a third of their pitch, as on a 16 mm-hole fixture table with a 50 mm grid, which gives 490 mm; if the table is a 28 mm-hole, 100 mm-grid system the ring is about 980 mm, close to the cell's stated 1,100 mm limit.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `envelope_d` | 1100 mm | S1 (stated: parts up to 1,100 mm across) — cell limit, not this ring | exact |
| `envelope_h` | 500 mm | S1 (stated: up to 500 mm high) — cell limit, not this ring | exact |
| `OD` | 490 mm | est.: S1 photo 1, ring about 324 px across where the table's hole pitch is about 33 px; pitch taken as 50 mm (holes about a third of the pitch, as on a 16 mm-hole fixture table); a 100 mm grid would make it about 980 mm | -10 % / +100 % |
| `wall` | 40 mm | S1 photo 1: top of the wall about 0.08 of the ring diameter | +-15 mm |
| `H` | 90 mm | S1 photo 1: ring about 0.18 of its diameter tall | +-25 mm |
| `lip` | 10 mm | S1 photo 1: a slightly wider band at the top of the ring | +-5 mm |
| `lip_h` | 15 mm | S1 photo 1 | +-5 mm |

## What the evidence pins down

- blanks for ship azimuth thruster parts made by laser powder deposition since March 2024, up to 1,100 mm across and 500 mm high, machined afterwards (S1)
- a thick-walled ring blank on a robot cell (S1 photo 1)

## Still guessed

- which thruster part the ring becomes
- its size (a factor of two, depending on the table's grid)
- alloy
- **Plausible, not from evidence:** 316L as the alloy (S1: metal powders, alloy not stated)
- **Plausible, not from evidence:** 50 mm hole pitch of the fixture table (the scale)
- **Plausible, not from evidence:** a plain ring with a top lip, as photographed during deposition

## Model and FT-1

- Bounding box 509.9 × 510.0 × 90.0 mm, volume 5324.4 cm³ (42329.4 g in 316L by handbook density; 14216.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0922x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0922 (up axis z, height 90.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0702 (up axis z, height 90.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0408 (up axis z, height 90.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 108 x 40 x 11 mm slab of the ring wall (40 mm thick) fits T3

## Printing it on FT-1

The ring is about 0.5 m across. FT-1 can print a full-size slab of its 40 mm wall on T3, which compares LPBF with the powder-DED blank before machining; the whole ring prints only at about 0.08x.
