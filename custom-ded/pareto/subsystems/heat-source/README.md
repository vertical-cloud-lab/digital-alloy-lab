# CuDED-1 heat source: Pareto study (issue 522)

Study date 2026-12-17. Prices read live that morning (UTC) unless a row says otherwise; every read is in
[`reads.csv`](reads.csv). Rows are in [`options.csv`](options.csv) (written by [`make_options.py`](make_options.py)),
the front by [`front.py`](front.py) in [`out/`](out/), the roll-up's summary in [`pick.json`](pick.json).

## Answer

- **Take 1.5 kW, not 1 kW (decision 3).** A new Chinese 1.5 kW CW fiber source costs the same as a 1 kW one: the
  BWT lists its BFL-CW1500 and BFL-CW1000 at about $1,000 each
  ([Skyfire store](https://alleriastore.com/products/bwt-fiber-laser-source), read 2026-12-17). At 1.5 kW the
  NAB pad on a 400 °C plate has margin 1.28 against 0.86 at 1 kW
  ([fusion powers](../../../fast-track/inputs/meltpool_fusion_power.csv)).
- **The pick: BWT BFL-CW1500** (1.5 kW, water-cooled, QBH, 220 V single phase, 4.5 kW input, not on the Entity
  List), about $2,000 expected with shipping and a 25 % duty estimate, on a **new 208 V 50 A circuit** (40 A
  continuous) with a 1 kVA buck-boost. With every CuDED-1 load at maximum it draws 38.1 of 40 A
  ([`out/power_gate.csv`](out/power_gate.csv), using [`power_budget.py`](../../../design/power_budget.py)).
  Source, circuit and buck-boost: about $6,500 expected against about $9,000 for the fast track's Raycus on 40 A,
  so **about $2,500 less** (about -$2,500 in [`pick.json`](pick.json)).
- **Ask Facilities for 50 A, not 40 A (decision 2).** The 50 A circuit is an estimate of about $500 more. If 1PA
  can't carry it, the interlocked atomizer panel (c') takes the pick, or a 2 kW source (6.0 kW input, margin 1.71).
- **Don't buy Raycus.** Raycus's user guides give the RFL-C1000 a 3.5-4.0 kW maximum input, so it doesn't fit 40 A
  with every load at maximum, and Wuhan Raycus has been on the BIS Entity List since 2021-07-12
  ([OpenSanctions record](https://opensanctions.org/entities/trade-csl-ffca79a12fc04ee112f3098fbfd2a1b7528a23a8fe66d04f768a9171/)).
  BWT, MAX, JPT and Reci did not match the screening list.
- **Blue stays out; TIG and PTA stay fallbacks.** No maker publishes a blue price; Raycus's 500 W blue is
  Entity-Listed and Nuburu now calls itself a defense company. TIG is wire only. PTA (from about $9,500, India,
  3-phase 420-440 V) makes every pad (margin 2.43) but needs the atomizer panel's 400 V.
- **Runner-up: BWT BFL-CW1000 on the planned 40 A circuit** (3.0 kW input, 30.6 of 32 A with every load at
  maximum), about $500 cheaper in total but NAB pads only at margin 0.86 (NAB walls on a cold plate at 1.48).

## The fast track's assumption: partly confirmed

The fast track ([`options.csv`](../../../fast-track/options.csv) row H-IR1000) put a 1 kW Raycus RFL-C1000-class
source at about $3,500 / $5,000 / $5,500 with duty, 3 weeks and 3.0 kW at the wall (estimate), on FW-NEW208 (40 A).

| Claim | Now | Source |
|---|---|---|
| 1 kW IR costs about $4,500-5,000 | **Lower:** $2,078 (Raycus RFL-C1000-CE), $1,123 (BWT BFL-CW1000), $3,200 (Alibaba, via the lab Pi), $4,450 (eBay, 2026-12-16); H-IR1000 now $2,378 / $4,069 / $5,562 with shipping and duty | [Skyfire Raycus](https://alleriastore.com/products/raycus-fiber-laser), [Alibaba](https://maxwavelaser.en.alibaba.com/product/1600487416100-913493242/New_Original_Fiber_Laser_Cutting_Machine_1) |
| The Raycus draws about 3.0 kW | **Refuted:** 4,000 W maximum (C750: 3,000 W), 220 V ±10 %; another edition says 3,500 W | [Raycus CW user guide (PDF)](https://RuStan.ru/sites/default/files/instructions/user-guide-raycus-rfl-c1000-1.pdf) |
| It fits a new 208 V 40 A circuit | **Only with the heater managed** (31.1 of 32 A); strict 33.1-35.6 A | [`out/power_gate.csv`](out/power_gate.csv) |
| Lead about 3 weeks | 3-5 weeks: dispatch within 15 days plus express; Alibaba gives delivery Jan 24-Feb 28 | reads.csv |
| 1.5 kW costs about the same | **Confirmed, and less:** $1,103 (BWT), $1,989 (Raycus), $1,970 (MAX), $2,403 (JPT air) | [Skyfire store](https://alleriastore.com/products/max-cw-fiber-lasers) |
| 1.5 kW needs more than 40 A | **Confirmed:** 4.5 kW input (BWT) needs 50 A strict; JPT's air-cooled 1.5 kW (4.0 kW on JPT's site, 5.4 kW on the store) fits 40 A only managed | [JPT](https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-air-cooled-800-2000w) |
| Blue 500 W about $50,000, quote only | **Confirmed quote only;** BWT shows 500 and 800 W blue at 200 µm with no price; Raycus RFL-B500D is Entity-Listed | [BWT](https://www.bwt-bj.com/en/content/details24_6995.html), [Nuburu](https://www.semiconductor-today.com/news_items/2026/sep/nuburu-160926.shtml) |

## Options and the front

Expected costs include $250-300 shipping (estimate) and 25 % duty on Chinese sources (estimate, as BOM L02; the
HTS rate wasn't read). Circuit = the cheapest priced scenario that carries the source with the rest of CuDED-1.
Margin = power / fusion power for an NAB pad on a 400 °C plate at 10 mm/s.

| Option | Source | Expected $ (low-high) | Input kW | Circuit it needs | NAB pad | Risk |
|---|---|---|---|---|---|---|
| **H-BWT1500W** (pick) | BWT BFL-CW1500, 1.5 kW, water | 1,754 (1,403-6,249) | 4.5 | new 50 A, strict | 1.28 | 0.11 |
| H-BWT1500W-2X | the same, plus a spare | 3,258 (2,606-12,498) | 4.5 | new 50 A, strict | 1.28 | 0.09 |
| H-MAX1500X | MAX MFSC-1500X, 1.5 kW, water, 187-242 V | 2,838 (2,270-6,249) | 4.5 (estimate) | new 50 A, strict | 1.28 | 0.13 |
| H-JPT1500AC | JPT YDFLC-1500-L-A, 1.5 kW, air | 3,316 (2,653-4,190) | 4.0 or 5.4 | new 40 A, managed | 1.28 | 0.16 |
| H-IR1500 | Raycus RFL-C1500 class, water | 2,861 (2,289-6,249) | 5.4 | new 50 A, managed | 1.28 | 0.22 |
| **H-BWT1000W** (runner-up) | BWT BFL-CW1000, 1 kW, water | 1,779 (1,423-4,069) | 3.0 | new 40 A, strict | 0.86 | 0.11 |
| H-IR1000 (fast track) | Raycus RFL-C1000, water | 4,069 (2,378-5,562) | 4.0 | new 40 A, managed | 0.86 | 0.22 |
| H-JPT1000W | JPT YDFLC-1000-L2-W + its DC supply | 2,690 (2,032-3,290) | 3.2 | new 40 A, strict | 0.86 | 0.13 |
| H-IR800AC | JPT YDFLC-800-L-A, air (goal-3 pick) | 2,232 (1,786-3,716) | 2.8 | new 40 A, strict | 0.69 | 0.11 |
| H-IR2000 | 2 kW class (BWT $2,364 to Cloudray Raycus $7,599) | 4,560 (2,664-9,874) | 6.0 | atomizer panel | 1.71 | 0.13 |
| H-IPG1000NEW | IPG YLR-1000-U-K, new | 14,096 (11,277-20,000) | 2.5 (estimate) | new 40 A, strict | 0.86 | 0.09 |
| H-NLIGHT1000 | nLIGHT AFX-1000 (US), quote only | 20,000 (estimate) | 3.0 (estimate) | new 40 A, strict | 0.86 | 0.13 |
| H-BLUE500 | blue 500 W, quote only | 50,000 (estimate) | 2.5 | new 40 A, strict | 1.07 | 0.33 |
| H-PTA | PTA 200 A, 3-phase 420-440 V | 15,000 (9,412-35,000) | 6.9 (estimate) | atomizer panel | 2.43 | 0.10 |
| H-TIG200 | Everlast PowerTIG 210EXT bundle | 3,999 (1,369-7,144) | 3.6 (I1eff) | wire only: gated | 1.84 | - |

[`front.py`](front.py) scores every source on four objectives: expected cost of the source plus the circuit,
buck-boost and safety kit it forces; weeks to first power-on (the longer of the source and the circuit); NAB-pad
margin; and risk (1 minus the fast track's multipliers, plus estimates for an Entity-List maker 0.90, an unread
input 0.97 and a managed heater 0.97). Gates: feeds the atomizer's powder, a Class 1 or arc kit, fits a CB 154
scenario, and a water-cooled source's heat plus 1 kW for the head fits the 5.6 kW building-water loop. Cooling
isn't in the cost: the BOM's loop (W01-W07) serves the head either way. The pick is the cheapest front member with
margin of at least 1.1 and risk of at most 0.2 (`--min-margin`, `--max-risk`).

![Heat-source front](out/front.png)

The front ([`out/front.csv`](out/front.csv)) has five members: BWT 1 kW on 40 A (about $17,000 with the
$11,000 laser kit), BWT 1.5 kW on 50 A (about $17,500), the same with a spare (about $19,000), 2 kW on the atomizer
panel (about $20,500, 6 weeks) and PTA on the panel (about $25,000). Everything else is dominated, mostly by the BWT
pair.

## Power gate and margins

Worst current against the limit, every load at maximum ("strict") or the heater held ("managed"). From
[`out/power_gate.csv`](out/power_gate.csv), which also has (b), (b''), (c) and (c'') for every source.

| Source (input) | 1PA-3,5 (16 A) | 40 A strict / managed (32 A) | 50 A strict (40 A) | atomizer panel (34.6 A) |
|---|---|---|---|---|
| 800 W air (2.8 kW) | no (29.5) | fits (29.5) / fits | fits | fits (12.8) |
| BWT 1 kW (3.0 kW) | no (30.6) | fits (30.6) / fits | fits | fits (13.7) |
| Raycus 1 kW (4.0 kW) | no (35.6) | no (35.6) / fits (31.1) | fits (35.6) | fits (18.2) |
| BWT or MAX 1.5 kW (4.5 kW) | no | no (38.1) / no (33.6) | fits (38.1) | fits (20.5) |
| Raycus 1.5 kW (5.4 kW) | no | no / no (38.2) | no (42.7); managed fits | fits (24.6) |
| 2 kW (6.0 kW) | no | no / no | no (45.7) / no (41.2) | fits (27.3) |

Pads on a 400 °C plate ([`out/margin_sensitivity.csv`](out/margin_sensitivity.csv) has walls and 25 °C too):

| Source | NAB | CuNi90 | CuNi70 | Makes every pad at |
|---|---|---|---|---|
| 800 W IR | 0.69 | 0.74 | 0.86 | none |
| 1 kW IR | 0.86 | 0.92 | 1.07 | none at 1.1 |
| 1.5 kW IR | 1.28 | 1.39 | 1.61 | 1.1 (both CuNi at 1.3, CuNi70 at 1.5) |
| 2 kW IR | 1.71 | 1.85 | 2.15 | 1.5 |
| blue 500 W | 1.07 | 1.04 | 1.10 | none at 1.1 |
| PTA 5 kW | 2.43 | 2.27 | 2.26 | 1.5 |

## What gates the pick

- **CB 154 power:** the source's wall draw is added to the rest of CuDED-1 (about 2.7-2.8 kW, `power_budget.py`).
  1PA-3,5 (3.3 kW, 16 A) carries no candidate above 0.75 kW of laser; the new 208 V circuit (6.66 kW) carries
  1 kW on 40 A and 1.5 kW only on 50 A; 2 kW and PTA need the atomizer panel (7.6 kVA, 34.6 A on one phase).
  The pick's 38.1 of 40 A is the strict case; holding the heater gives 33.6 A.
- **IR against blue absorptivity on Cu:** solid polished Cu absorbs about 0.03-0.10 at 1,070 nm against about 0.4-0.6
  at 450 nm, and about 0.15 once molten ([meltpool model](../../../sim/meltpool/README.md)). Blue therefore
  needs about half the power (500 W blue: NAB pad margin 1.07 against 1.28 for 1.5 kW IR) but costs about $50,000
  (estimate) with one Entity-Listed maker, so 1.5 kW IR wins on cost at the same margin.
- **Chiller:** the BWT 1.5 kW sheds about 3.5 kW into water at 15 L/min or more. The front's gate is the 5.6 kW
  building-water loop (source heat plus 1 kW for the head); the pick passes. Chiller and loop cost sit in the
  cooling study's lines (W01-W07), not in this cost.

## Proposed BOM changes (audited BOM; not edited here)

| Line | What changes | Old | New | Source |
|---|---|---|---|---|
| L01 | Raycus RFL-C1000 -> BWT BFL-CW1500 1.5 kW, water-cooled, 220 V | $4,450 ($3,100-20,000) | $1,403 ($1,403-12,497; high = IPG YLR-1500-U-K) | [listing](https://alleriastore.com/products/bwt-fiber-laser-source), [IPG listing](https://alleriastore.com/products/ipg-fiber-laser-source) |
| L02 | Duty re-based: 25 % of the new L01 | $1,100 ($0-2,200) | $351 ($0-3,124) | estimate |
| C08 | Buck-boost: 1 kVA Acme T111683 class as a 208 -> 229 V boost (9.5 kVA) | $350 ($0-500) | $364 ($0-693) | listing (search snippets, reads.csv) |
| F02 | New circuit 208 V **50 A** (40 A continuous), or the atomizer panel (c') | $2,500 ($1,000-8,000) | $3,000 ($1,500-9,000) | estimate; [`out/power_gate.csv`](out/power_gate.csv) |

Net on the audited BOM: about $3,500 less (the four lines' expected values).

## Open questions

- **Sterling:** decision 3, take 1.5 kW with a 50 A circuit? And buy a spare 1.5 kW source (about $1,500 with
  duty) against back-reflection damage, which no Chinese maker rates and Cloudray's warranty excludes for copper?
- **Facilities (ping 1):** can panel 1PA give a 208 V 50 A two-pole circuit rather than 40 A, and at what price?
  If not, price the interlocked atomizer panel (c'). The permit needs the source's nameplate current; BWT gives
  only 4.5 kW (about 23 A at 208 V and power factor 0.95).
- **BYU export control:** is a Raycus purchase through a reseller allowed, and would a repair return need a
  license? The pick avoids both.
- **LSO:** the pick has no back-reflection rating; the safety study's photodiode and a head tilt of 3° or more
  (0 W return, [`safety/README.md`](../../../safety/README.md) section 1.6) carry it.
- **Cooling study:** the BWT 1.5 kW asks for 3.5 kW of cooling at 15 L/min or more; BOM W02 gives about
  20 L/min shared with the head.
- **Controls study:** BWT's RS-232 and analog (AD) interface with 5 kHz modulation, against the Mesa 7i96S plan.
- **Atmosphere and CAD:** air-cooled BWT and Raycus sources want argon or nitrogen at 5 L/min on the QBH; the pick
  is water-cooled. The BWT's size and mass weren't read (script-rendered page).

## Done and not done

- Done (retry added the lint fix, the gate section and one used-IPG re-read at 05:08 UTC): 34 rows (18 read live today, 22 fast-track rows re-read or carried with their date), the front, the power
  gate for every source in eight scenarios, the margin sensitivity, `pick.json`.
- Not done: MAX's input power (maxphotonics.com unreachable; 4.5 kW is an estimate), BWT's voltage tolerance and
  nameplate current (script-rendered), the HTS duty rate (USITC 403), live used-IPG prices (listing gone, LabX,
  Surplus Record and igam blocked), MIG and CMT rows (wire only, carried from 2026-12-16).
- Resume: `cd custom-ded/pareto/subsystems/heat-source && python3 make_options.py && python3 front.py`.

## Reads

74 reads: 59 by curl, 4 WebFetch, 4 through the lab Pi's browser, 7 web searches. 48 returned data; blocked or
empty: eBay, manualslib, igam, commerce.gov, USITC, Platt, Surplus Record, LabX, Steiner's prices, MAX's and Reci's
sites, BWT's spec pages. The Skyfire store (Shopify `.js`) gave most prices; the Alibaba page came through the Pi.
