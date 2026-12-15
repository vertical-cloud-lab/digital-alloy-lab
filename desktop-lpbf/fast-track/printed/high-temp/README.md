# High-temperature filaments on the lab's H2D, revisited (issue 445)

A second look at [`../`](../README.md) (issue 260), which printed four pieces in PC, all outside FT-1's box, and kept
everything inside the box metal for six reasons. This checks what the lab's Bambu Lab H2D can actually print, what
that study missed or got wrong, reruns its CalculiX cases with taped and painted printed parts, rescreens the 62
pieces in [`../../fab/parts.py`](../../fab/parts.py), and says which bill lines change for designs B, K and C in
[`../../../pareto/byu-built/`](../../../pareto/byu-built/README.md) (PR 436). Money is purchases only, as PR 436
counts it; BYU time is not counted. The full tables are in [`details.md`](details.md).

## The answer

- **None of the 62 verdicts changes.** No grade the H2D can print takes over a piece in B, K or C.
  - **PPS is the only high-temperature family the H2D prints** within its makers' numbers (350 °C nozzle, 65 °C
    chamber). No PEI, PPSU or PEKK is sold as printable there with any margin (two sit at its limits), and we found
    no report of anyone printing one on an H2D. Bambu's PPS-CF has the highest HDT (264 °C at 0.45 MPa) and the lowest water uptake (0.05 %); molded PPS
    has the lowest outgassing we found (ASTM E595 TML 0.13 %, CVCM 0.00 %). Polymaker's PPS-GF20, annealed at
    230 °C, is the one H2D grade that holds a load past 200 °C (HDT 219.6 °C at 1.8 MPa).
  - **A clean reflective skin fixes the heat, not the stiffness.** In aluminum tape or white paint, a printed
    recoater arm parked in the scatter averages about 60 °C, against about 100 °C bare (CalculiX). At 60 °C a PPS-CF
    arm still lets the blade move 13× as far as the 6061 arm (19 against 1.5 µm per newton of drag), so it stays
    metal. PPS-GF20, with about half PPS-CF's modulus, is 17× softer, taped or bare.
  - **The pieces a skin would help are already cheap:** laser-cut or bent sheet at $1–23 a piece, mostly touching
    powder, where they must stay conductive and grounded.
- **Purchase dollars saved: none.** The one saving is outside the box: B's laser chocks (line B4) printed in PC
  instead of cut from 6061 angle, $34–76. PPS-CF parts inside the box *add* $81–180, dried on the H2D's own bed, or
  $381–880 annealed, because annealing needs an oven the inventory doesn't list ($300–700, estimate). Annealed, B
  goes over $35,000.
- **What to do now: a coupon test for $235–377** ([below](#coupons-to-print-now)), to answer what the literature
  doesn't before anything is committed. Charged to the $35,000 it would put B about $150 over; K stays under.

## What the issue 260 study missed or got wrong

1. **No reflective skin.** It modeled every printed surface as black (α 0.9 at 1070 nm). Tape or white paint takes
   a parked arm from about 100 to 60 °C, and a nozzle body's exit face from 187–222 to 129–150 °C.
2. **Nylon's outgassing applied to every print.** Its reason 6 cites carbon-filled nylon losing 3.5–5 % in NASA's
   test. Molded PPS loses 0.13 %, molded PC 0.14 %, printed PEEK the same as molded, while printing raised ULTEM
   9085's CVCM from 0.00 to 0.10 % ([Edison](edison/vacuum-optics-esd/answer.md)). Printed PPS has no data either way.
3. **Its script no longer matches the CAD.** Since PR 418 the recoater arm ends 0.79 mm short of the hopper joint
   [`../fea_printed.py`](../fea_printed.py) looks for, so the joint is empty (6061 arm 40.9 °C, PPS-CF 110.8 °C).
   [`fea_coated.py`](fea_coated.py) closes the gap and reproduces issue 260: 45.1 and 99.5 °C against 45.2 and 99.6.
4. **Bare 6061 at ε 0.9.** Machined 6061 is nearer 0.1 (estimate); it changes the arm by 0.4 °C.
5. **"Carbon-filled" taken as conductive.** Polymaker gives PPS-CF10 over 10^12 Ω, and chopped fiber may not
   percolate ([Edison](edison/vacuum-optics-esd/answer.md)). Near powder, a printed part must be measured and grounded.
6. **No annealing.** Annealed at 130 °C for 6 h, printed CF/PPS gained 34 % in storage modulus and 8 °C in Tg (Lyu
   2024, [doi:10.7488/era/4659](https://doi.org/10.7488/era/4659)). It needs an oven, and shrinkage is published
   only for one 40 mm cube (Polymaker's PPS-GF20: 0.1 % in XY and 0.5 % in Z on a 130 °C anneal).
7. **How the H2D prints these grades.** PPS-CF wants a 60–90 °C chamber and a 0.6 mm nozzle; the H2D reaches 65 °C
   and this repo uses 0.2 or 0.4 mm, so the 0.4 mm hardened nozzle it is. PPS-CF and PPA-CF print only on the left
   hotend, no AMS feeds them, and a CF/PPS study saw degradation at 350 °C (310–340 °C is the window;
   [Edison](edison/printing-annealing-creep/answer.md)).
8. **Shop hours, not purchases.** Its biggest prize was 15.1 shop hours on the T3 nozzle and collector. PR 436
   counts purchases, and B, K and C make those pieces at BYU from stock or have them cut flat for $1–160.

## What the H2D can print

From the makers' data sheets and listings, read 2026-12-15; every source, and 63 products, are in
[`sources/filaments-h2d.csv`](sources/filaments-h2d.csv), and the long table is in
[`details.md`](details.md#what-the-h2d-can-print).

| Grade | On the H2D? | Nozzle / chamber (°C) | HDT 0.45 / 1.8 MPa (°C) | Tg (°C) | Water (%) | Price |
|---|---|---|---|---:|---:|---|
| Bambu PPS-CF | yes: left hotend, no AMS | 310–340 / 60–90 | 264 / 235 | 100 | 0.05 | $78–130 per 0.75 kg |
| Polymaker PPS-GF20 | yes, through the AMS (Polymaker) | 310–350 / 25–80 | 236 / 126 annealed at 130 °C; 249 / 220 at 230 °C | 95 | 0.11 | $67.50 per 0.5 kg |
| Bambu PPA-CF | yes: left hotend, no AMS | 280–310 / 50–80 | 227 / 196 | 85 | 1.30 | $90–150 per 0.75 kg |
| Bambu PC | yes | 260–280 / 45–60 | 112 / 117 (the TDS's order; probably swapped) | 145 | 0.25 | $24–40 per kg |
| PEI 9085 (Intamsys) | no: chamber | 330–390 / 80–150 | 158 / – | 186 | – | $196 per 0.5 kg |
| PEKK-A (Kimya) | no | 380–400 / 150–160 | – | 159 | – | – |
| PPSU (Kimya PPSU-S) | no | 365–390 / 210–230 | – / 207 | 224 | – | – |
| LMPAEK (Victrex AM 200) | no | 380–420 / 120–155 | – | 151 | – | about $1,000 per 0.5 kg |

Every carbon-filled grade is sold in black only, and carbon black absorbs strongly at 1 µm. Bambu dries PPS-CF and
PPA-CF on a 110–120 °C bed for 10–12 h, so drying needs no oven; annealing does (PPS-CF 180–220 °C). No paper or
maker gives creep for any printed grade above 100 °C; [`details.md`](details.md#creep-grade-by-grade) has what is
published for each.

## Bill changes for B, K and C

From [`out/bill_changes.md`](out/bill_changes.md). Every line named is in all three bills. Negative is saved.

| Scenario | Change (low / expected / high) | B after ($34,847) | K after ($34,034) | C after ($36,947) |
|---|---|---:|---:|---:|
| PPS-CF pieces inside the box with a reflective skin, dried on the H2D's bed, not annealed | +$81 / +$130 / +$180 | $34,977 | $34,164 | $37,077 |
| The same, annealed in an oven bought for it | +$381 / +$630 / +$880 | $35,477 | $34,664 | $37,577 |
| Ordinary PC prints outside the box (B4 laser chocks) | −$76 / −$55 / −$34 | $34,792 | $33,979 | $36,892 |
| The coupon test below | +$235 / +$306 / +$377 | $35,153 | $34,340 | $37,253 |

Filament lines use store prices (Bambu's sale price low, typical price high); tape, paint, inserts, the meter, the
lamp and the oven are estimates.

## Coupons to print now

Bambu PPS-CF and Polymaker PPS-GF20 on the left hotend with a 0.4 mm hardened nozzle, dried on the H2D's bed first,
with PC and PETG from the lab's stock as controls. The full table, with sizes and loads, is in
[`details.md`](details.md#coupons-to-print-now).

| # | Coupon | Decides |
|---|---|---|
| 1 | Cantilever strips with a 50 g tip load on the H2D's bed at 60, 80 and 100 °C, read at 10 min, 1 h and 10 h | creep of printed grades, unpublished above 100 °C |
| 2 | Tiles under a halogen lamp set to 0.1–0.4 W/cm² with a solar meter: bare, taped, white; grey PPS-GF20 | whether the skins absorb as little as assumed (α 0.12 and 0.20) |
| 3 | Bars annealed at 130 °C, as in Lyu 2024, and at the makers' higher settings (PPS-CF 200 °C, PPS-GF20 230 °C), measured before and after | annealing shrinkage and warp |
| 4 | M3 heat-set inserts torqued, held 24 h at 100 °C, then loosened | whether inserts hold in a hot print |
| 5 | Blocks dried, weighed to 0.1 mg, baked 24 h at 125 °C, weighed again | mass loss, a rough stand-in for E595 |
| 6 | Strips printed flat and on edge, surface resistance along and across the layers | whether Bambu's PPS-CF is static-dissipative |
| 7 | Taped and painted tiles inside FT-0's box once it runs, photographed weekly | how fast a skin fouls |

## Files

| File | What it is |
|---|---|
| [`details.md`](details.md) | the long filament table, ways around the old limits, the CalculiX tables, the rescreen, the full coupon table, done and not done |
| [`fea_coated.py`](fea_coated.py) | the CalculiX reruns with surface variants; writes `out/fea_coated.*` |
| [`rescreen.py`](rescreen.py) | the rescreen of the 62 pieces and the bill changes; writes `out/rescreen.*` and `out/bill_changes.*` |
| [`sources/filaments-h2d.csv`](sources/filaments-h2d.csv) | 63 filaments with H2D settings, properties, prices and sources |
| [`edison/`](edison/) | two Edison literature answers with every artifact |

Run `python fea_coated.py all` (CalculiX 2.21, gmsh, cadquery; about 10 min on two threads) and
`python fea_coated.py gf20` (PPS-GF20 alone, about 2 min), then `python rescreen.py`.
