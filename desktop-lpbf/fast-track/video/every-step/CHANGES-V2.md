# Every-step video: what changed per chapter, v1 → v2

Written by `v2_changes.py` from v1's storyboards (at `es.BASE`) and v2's. v1 is https://youtu.be/fHOmK-BAYaE (rendered from `4582bad`); v2 is the design as it stands on 2026-12-18 (`V2.md`). Each chapter's notes come from its `CHANGES.md`.

| Chapter | Beats | Minutes | Gap banners | Pictures or clips | Rests on open PRs (beats) |
|---|---|---|---|---|---|
| [How to review this video](ch0/STORYBOARD.md) | 7 → 15 | 1.7 → 4.3 | 1 → 1 | 53 % | 562 (4), 561 (2), 500 (1), 556 (1), 563 (1) |
| [1. Ordering, receiving and incoming tests](ch1/STORYBOARD.md) | 123 → 112 | 23.2 → 33.3 (est.) | 31 → 16 | 71 % | 562 (68), 563 (42), 505 (15), 561 (11), 517 (10), 506 (3), 556 (3), 500 (2), 545 (2), 510 (1) |
| [2. Making parts](ch2/STORYBOARD.md) | 134 → 134 | 28.8 → 28.8 (est.) | 26 → 26 | 59 % | none |
| [3. Assembly, step by step](ch3/STORYBOARD.md) | 193 → 193 | 38.0 → 42.0 (est.) | 51 → 51 | 75 % | none |
| [4. Wiring and gas](ch4/STORYBOARD.md) | 101 → 101 | 26.2 → 30.0 (est.) | 33 → 33 | 52 % | none |
| [5. Installation in CB 154](ch5/STORYBOARD.md) | 71 → 71 | 13.2 → 15.3 (est.) | 35 → 35 | 35 % | none |
| [6. Testing and commissioning](ch6/STORYBOARD.md) | 84 → 84 | 27.5 → 31.4 (est.) | 37 → 37 | 64 % | none |
| [7. Operation](ch7/STORYBOARD.md) | 83 → 105 | 21.6 → 31.9 (est.) | 27 → 30 | 57 % | 562 (45), 505 (33), 561 (12), 510 (10), 517 (6), 511 (5), 539 (5), 498 (1), 508 (1) |
| [8. Maintenance and failure recovery](ch8/STORYBOARD.md) | 90 → 90 | 18.7 → 21.5 (est.) | 28 → 28 | 53 % | none |

## How to review this video

v1 → v2: 7 → 15 beats, 1.7 → 4.3 min, 1 → 1 gap banners; 53 % of v2's beats are pictures or clips.

Sections new in v2: what changed.
Rests on open PRs (beats): 562 (4), 561 (2), 500 (1), 556 (1), 563 (1).

- **Rewritten for v2.** v1's opening (7 beats) explained how to review. v2's (15 beats) first says what FT-1 is now
  (one BYU-built screw drive carrying three swappable build modules, built in four states, S1 → S2 → FT-0 → FT-1), then
  the six ways the design changed since Dec 16, each with its picture: the $35,000 hardware cap, the scan controller
  board in place of the RTC4's Windows PC, the screw piston and three build modules, the once-through gas across the
  bed, the 208 V circuit and the chiller, and the return windows and the assumptions audit.
- **New: the open-PR marker.** A beat that rests on an open PR names it at the top right; chapter 0 explains it.
- **Kept:** how to leave a timestamped comment, the four labels (source, model, estimate, gap), gap banners, and
  "nothing has been bought or built yet".
- **Rests on open PRs** 562 (build modules and the plan's now total), 556 (the Pico 2 controller), 500 (the 208 V
  circuit), 563 (returns) and 561 (the audit).
## 1. Ordering, receiving and incoming tests

v1 → v2: 123 → 112 beats, 23.2 → 33.3 min, 31 → 16 gap banners; 71 % of v2's beats are pictures or clips.

Sections new in v2: chapter 1; the $35,000 cap; how byu orders; the now list; what waits; stock and powder; when the boxes land; incoming tests; risks.
Sections v1 had that v2 doesn't: ordering; scope; thu dec 17; the order; order by thu dec 17; order by fri dec 18; order by wed dec 23; order by mon dec 28; order by tue dec 29; order by wed dec 30; order by tue jan 5; waiting on a decision; made parts; arrivals.
Rests on open PRs (beats): 562 (68), 563 (42), 505 (15), 561 (11), 517 (10), 506 (3), 556 (3), 500 (2), 545 (2), 510 (1).

- **Title and scope:** "Ordering" became "Ordering, receiving and incoming tests". Receiving and the tests of each
  bought part inside its return window are now part of the chapter, not an afterthought.
- **The order list is the $35,000 plan's now list**, not v1's fastener-level BOM (PR 473) and PR 466's order-by
  dates. Gone: v1's day-by-day order sections (Dec 17 to Jan 5) and its "waiting on a decision" list. The now list is
  shown vendor by vendor and route by route (ME Orders, Sterling's card, eBay), read from PR 562's
  `budget-35k/out/plan-rows.csv`.
- **New: the cap.** Before, now and later totals; the now total is about $34,000 on PR 562 with the three build
  modules (about $35,000 on the merged plan), with $971 of headroom; about $26,000 waits for a later budget. The
  cuts are ranked by dollars saved per unit of risk, what a safety review requires is kept, and every open PR's own
  re-run of the budget is compared (each re-ran it on its own branch; the total with every PR merged isn't computed yet).
- **New: how BYU places an order.** Three routes and their lags from `shop/byu_orders.py`, real approval-to-arrival
  records, and the office's calendar over the Dec 24 - Jan 3 closure.
- **New: what waits, and when it is bought** (the later list by trigger), stock and powder, and mock arrivals.
- **Receiving** follows PR 505's receiving procedure draft and PR 517's address and storage plan, box by box (the
  laser's crate, the scan head, the stainless, the 80/20 lengths, cylinders as a hazardous receipt).
- **New: incoming tests inside return windows** (PR 563): who pays return shipping, the laser's 30-day test in four
  steps, the scan head and RTC4 as a pair (the RTC4 is returnable insurance for the Jan 12 bench gate), the used Zaber
  recoater, the chiller's warranty, the board's complaint route, final-sale items, and the messages to send before
  paying.
- **Risks** from the assumptions audit (PR 561) that touch ordering.
- **Gap banners: 31 → 16.** Closed by open PRs: the receiving procedure, address and storage (505, 517), the build
  powder's order line (517), the stock part numbers (517). Still open: the ME office's break hours and the 350 EB
  dock, a seller's US ship date and return terms, EHS on powder and cylinder storage, a borrowed Windows PC for the
  RTC4 test, the vacuum's rating for aluminum dust, the chiller's price, freight and nameplate.
## 2. Making parts

v1 → v2: 134 → 134 beats, 28.8 → 28.8 min, 26 → 26 gap banners; 59 % of v2's beats are pictures or clips.

## 3. Assembly, step by step

v1 → v2: 193 → 193 beats, 38.0 → 42.0 min, 51 → 51 gap banners; 75 % of v2's beats are pictures or clips.

## 4. Wiring and gas

v1 → v2: 101 → 101 beats, 26.2 → 30.0 min, 33 → 33 gap banners; 52 % of v2's beats are pictures or clips.

## 5. Installation in CB 154

v1 → v2: 71 → 71 beats, 13.2 → 15.3 min, 35 → 35 gap banners; 35 % of v2's beats are pictures or clips.

## 6. Testing and commissioning

v1 → v2: 84 → 84 beats, 27.5 → 31.4 min, 37 → 37 gap banners; 64 % of v2's beats are pictures or clips.

## 7. Operation

v1 → v2: 83 → 105 beats, 21.6 → 31.9 min, 27 → 30 gap banners; 57 % of v2's beats are pictures or clips.

Sections new in v2: before the day; the recipe and the purge; bars in both orientations; swapping build modules.
Sections v1 had that v2 doesn't: the day before; start: the recipe and the purge; powder away.
Rests on open PRs (beats): 562 (45), 505 (33), 561 (12), 510 (10), 517 (6), 511 (5), 539 (5), 498 (1), 508 (1).

- **The first build** is now on the shallow Ø40 build module carried by the BYU-built screw drive (PR 562), as PR
  505's procedures and PR 511's hopper write it: five 15 mm coupons, 500 layers of 30 µm. The steps keep v1's order
  (the day before, powder into the hopper, the dose, the plate, the recipe and the purge, heat, home and arm, one
  layer, 500 layers, cool and vent, open and depowder, part and plate), with v2's numbers.
- **ftctl's runs are simulated on PR 562's ftctl** (`sim_v2.py` → `sim-v2.json`): the first build as bought, the
  tall module's start-up and flush, the module checks.
- **New: normal operation with tensile bars in both orientations** (PR 562): three upright sub-size ASTM E8 bars a
  build in the tall Ø40 (about 10.6 h a build, past a working day) and flat bars in the T3; the powder each build
  needs against each module's hopper, and the argon each build takes against FT-1's one cylinder (PR 561).
- **New: swapping build modules, step by step:** cool down and clear the bed, release from above and below, lift
  out, the next module in, the plug that names it (the ID resistor and ftctl's module registry, `MODULE_MISMATCH`
  before anything moves), the tall module's 200 °C seal limit, home, purge and flush.
- **Depowdering and the part off the plate** follow PR 505 (the glove bag, sieving, reuse limits, waste under oil).
- **The robot:** FT-1 still has no robot step; the chapter says so in three beats instead of four.
- **Gap banners: 27 → 30.** Closed by open PRs: the hopper's capacity (511), the depowdering and reuse procedures
  (505), hold and resume (510). New ones come from the new steps: the tall module's MK-41 hopper isn't drawn, PR 562
  pauses the tall build overnight while PR 505 allows no overnight build, a cylinder header for two cylinders, the
  bench's opening isn't cut, and ftctl has no backend for the BYU screw piston yet.
## 8. Maintenance and failure recovery

v1 → v2: 90 → 90 beats, 18.7 → 21.5 min, 28 → 28 gap banners; 53 % of v2's beats are pictures or clips.
