# FT-1 installation, power and safety engineering (issue 494)

These notes answer the installation, power and safety-engineering gaps that the every-step video shows
([`../video/every-step/GAPS.md`](../video/every-step/GAPS.md), chapters 4, 5, 6 and 8) and that no other follow-up
covers. Every number in them is labeled **source**, **model**, **calc** or **estimate**. Nothing here has been built,
measured, or reviewed by an electrician, BYU's laser safety officer, EHS or Facilities.

## Under the $35,000 cap

FT-1's hardware has a hard $35,000 cap (issue 544's [`../budget-35k/`](../budget-35k/README.md)). This branch books what
FT-1 can't run without and leaves the rest for later. The cap check ([`../bom-full/check.py`](../bom-full/check.py))
passes: the `now` list comes to about $35,000 ($34,929), $71 under the cap.

Fast-track's last merge (PRs 554 and 555, the scan controller board) left $49 of headroom, and this branch's adds came to
$233, so the merge put the total $184 over. This run (Dec 18) closed that and booked the laser's cord as well:

- **The FS-150 goes to later.** The laser branch's FS-150 (B0338) is machine protection, not a safety function.
- **One 12/3 cord serves two plugs.** The 20 ft cut makes both the cabinet's cord and the laser's.
- **A30 takes its own two-board option.** The scan controller is ordered with 2 boards assembled and 3 left bare. The
  row offered this "if headroom is needed", and Sterling decides it: putting all five back costs $146.

**Booked now** (budget-35k `adds.csv` A494-1 to A494-8, and `decisions.csv`):

| What | Cost | In place of | Where |
|---|---:|---|---|
| The chiller's hookup: one ball valve as the bypass (B0345, one of ten), its fittings ($65, estimate) and the first fill's distilled water | +$84 | nothing: the chiller (A06) was booked, its hookup wasn't | [`chilled-water.md`](chilled-water.md) §0 |
| F1, an Eaton FAZ-B20-1-NA-L-SP ($29, 221 in stock, read 2026-12-18), and its 10 AWG lead ($15, estimate) | +$44 | nothing: F1 was in no BOM row | [`power.md`](power.md) §1 |
| Q1–Q3 on Eaton's 240 VAC FAZ-NA-L, with Q1 at 15 A (both in stock, read 2026-12-18). Q4 stays bom-full's FAZ-C10-1-NA-SP ($40, in stock): its FAZ-NA-L twin is backordered to Jan 7 | −$42 | B0354, B0355 ($159 → $117) | [`power.md`](power.md) §2 |
| The laser's 208 V cord: a Bryant L6-20P (Fastenal, $23.76) on 12/3 SJOOW. The same 20 ft cut ($40.80) makes the cabinet's 1 m cord, in place of B0357's 20 ft of 14/3 ($27) | +$38 | nothing: the laser's cord was in no BOM row | [`power.md`](power.md) §2a |
| **This branch's adds, net** | **+$123** | | |
| A30, the scan controller: 2 of its 5 boards assembled, 3 left bare (estimate from its own cost rows) | −$146 | A30 with all 5 assembled ($553) | `budget-35k/adds.csv` A30 |

AutomationDirect's and Fastenal's prices were read live through the lab Pi rig on 2026-12-18 at 01:58–02:00 UTC.

**Waiting** (marked `later` in [`bom-rows.csv`](bom-rows.csv)'s `phase` column, or not bought at all):

| What | Cost | Until then | Where |
|---|---:|---|---|
| The laser branch's FS-150 flow switch (B0338) | $137 | Commissioning fills a bucket from the laser's return to check its flow (≥ 4.5 L/min). The laser's own overheat protection (`LASER_FAULT`) is the backstop in a build. WATER_OK still has the head's switch and the chiller's alarm. | [`chilled-water.md`](chilled-water.md) §0 |
| The UPS: an Eaton 5PX1500RTG2, its second cord, gland and relay cable | $1,193 | A power cut ends the build, as it does today. A cheaper unit would do (about $240). | [`ups.md`](ups.md#under-the-cap) |
| The recoater's breakaway flap and strip brush, with spares | $103, or $148 with a force gauge (bom-rows' midpoints) | The stall-force limit is a setting, so it is done now. | [`recoater.md`](recoater.md#under-the-cap) |
| Relays for the beam tube's switches (PL d): one Dold LG5925 ($143, in stock) if one switch guards both half-shells, two if PR 506 keeps a switch on each | $143 or $286 | PL c as drawn, and the daily proof test. The one listed offset is PR 506's cabinet enclosure, built at BYU ($172–292): Sterling's call | [`safety-pl.md`](safety-pl.md) |
| The building loop's changes: the D-spring bypass, three bleeds and a tank vent; the adjustable FS-200 | $177, plus $300 for the FS-200 | The chiller, with its own hookup (§0) | [`chilled-water.md`](chilled-water.md) §1–4 |
| A 25 A F1 with two 13 A zone breakers (the first pass's design) | $87 | The 20 A F1 | [`power.md`](power.md) §1 |
| A lift cart | about $313 | Borrow one from a BYU shop | [`laser-lift.md`](laser-lift.md#under-the-cap) |
| The lift's foam, straps and shims | $15–30 | Lab stock | [`laser-lift.md`](laser-lift.md#under-the-cap) |

The bench's stiffness fix and the reel's wall mount went to issue 544's build-modules run (Sterling, 2026-12-17), so
nothing is booked for them here. Three things could still cost money now:

- **The heater legs** (power.md §1). If the wiring run (PR 506) picks two 10 A zone breakers over 12 AWG legs from
  PSC stock, that is $80 with the in-stock FAZ-C10-1-NA-SP, more than the $71 left, or $58 once the FAZ-NA-L size is
  back in stock (backordered to Jan 7).
- **The chiller's price.** Cloudray's page (read 2026-12-18) shows every CW-6000 variant sold out ("Not in Stock,
  Consult before your purchase"), with shipping calculated at checkout. It also says products not marked for its US
  warehouse ship from China. The budget assumes $200 of freight (A21, an estimate), with no duty.
- **Circuit A's receptacle.** If Facilities picks something other than an L6-20R, the plug changes. A 6-20P costs
  about the same, and a hardwired whip from the disconnect drops the plug. An L6-15R isn't allowed on the 20 A
  circuit (NEC 210.21(B)(1)).

## The gaps and their answers

| Gap (video beat) | Answer | Where |
|---|---|---|
| F1 was sized for FT-0; T3's eight heaters draw 16.7 A (4.0043) | F1 becomes an Eaton FAZ-B20-1-NA-L-SP on 10 AWG (booked; the C-curve twin is backordered). Eaton rates it at 19.6 A at the cabinet's 45 °C, so the 10–15 min warm-up uses 85 % of it; held, the bed takes 3.6 A (model). Each zone runs on 12 AWG from F1's load terminal through its own pole of K1 and K2. bom-full's 16 AWG heater legs need 12 AWG or a 10 A breaker each (PR 506's call). | [`power.md`](power.md) §1 |
| The laser's circuit A (Facilities' walkthrough, 2026-12-17; issue 455) | 208 V single-phase, the design voltage (220/240 V would need a transformer), on a 20 A two-pole breaker with a lockable disconnect near the machine, requested with the chiller's circuit C on one work order. The laser draws about 7.1 A typical and 10 A at most. Facilities picks the receptacle (L6-20R suggested); the 12/3 cord and L6-20P are booked. 208 V is only 4 % over the laser's 200 V minimum, so measure it under load at commissioning. | [`power.md`](power.md) §2a |
| The mains cord and Q1; a 15 A outlet or a 20 A circuit (4.0016, 4.0084) | Build the cabinet for a 15 A plug: FT-1 draws 14.0 A at its warm-up peak and 10.8 A held (model), of which the cabinet's own plug and Q1 carry 8.5 A and 5.3 A. Plug the PC and the Zaber supply into a second receptacle: a 15 A receptacle on a shared circuit may carry 12 A (NEC Table 210.21(B)(2)). Q1 goes from 20 A to 15 A (FAZ-C15-2-NA-L, booked) to protect the cabinet's 14 AWG wiring; the cord is now 12/3, cut from the laser's. The chiller needs its own 20 A receptacle (circuit C) now. Which CB 154 circuits carry B and C stays with Facilities. | [`power.md`](power.md) §2 |
| Inrush coordination, earth leakage, available fault current (6.0015) | No breaker should trip on inrush (estimate), but power up one breaker at a time and measure. Leakage is about 2.4 mA on circuit B, or 2.85 mA with the UPS (estimate); the laser's on 208 V is about half what it would be on 230 V. The fault current is 2.8 kA at most (estimate), under the breakers' 10 kA, until Facilities gives the panel's data. A short at the laser draws at least 375 A, against about 200 A for its panel breaker's instantaneous trip (estimate). | [`power.md`](power.md) §3–6 |
| The ISO 13849-1 performance level of the door, lid and laser interlock chain (4.0040) | As drawn, the lid, beam-tube and E-stop functions reach PL c and the key PL b, all under their PLr: the lid and the tube's two half-shells (a switch on each, in PR 506's wiring) open together on every build, which leaves the simplified method no diagnostic coverage. PL d for all four needs the tube's switches off the G9SE, each on a relay of its own (two Dold LG5925, $286) or one captured switch on one ($143), plus separate cables for the two channels and a key with direct-opening NC contacts. One relay for both tube switches isn't enough: they mask each other. Not booked. The PLr may be e, since the lid is open 6–19 % of the day (estimate), and PL e is out of reach while the laser's loops are PL d. The LSO decides. | [`safety-pl.md`](safety-pl.md), [`pl_calc.py`](pl_calc.py) |
| Stiffness under 60 Hz; decision 9's fix not priced (5.0030) | Handed to issue 544's build-modules run (Sterling, 2026-12-17). The earlier run's model and prices stay as input for it: the welded pedestal and the welded gantry frame together reach 81.9 Hz (model), at about $3,500–7,000 (estimate). | [`bench-stiffness.md`](bench-stiffness.md) |
| The reel at 33.6 Hz, in the fans' band (5.0034) | Handed to issue 544's run, as above. In the earlier run's model, the reel on the wall reaches 294 Hz and the mast without it 53.8 Hz. | [`bench-stiffness.md`](bench-stiffness.md) §3 |
| The bench's assembly sheet, torques and level tolerance (5.0017) | The assembly order, a torque for each joint, and a level tolerance for the top: 1 mm/m, the corners within 1.5 mm of one plane, flat within 0.5 mm under the machine (estimate). | [`bench-assembly.md`](bench-assembly.md) |
| B7's anchors: drill size and depth (5.0019) | Titen HD 3/8 × 3 in.: a 3/8 in. bit, a hole at least 2-3/4 in. deep, 2-1/2 in. embedment, 50 ft-lb at most (Simpson). For EHS to confirm, with the slab. | [`bench-assembly.md`](bench-assembly.md) §3 |
| Lifting the 50 kg laser onto the 36 in. bench (5.0014, 5.0028) | Borrow a double-scissor lift cart that rises past 36 in., and use three people. Buying one (about $313) waits for a later budget. Don't do a two-person carry: its lifting index is 1.8 (calc). | [`laser-lift.md`](laser-lift.md) |
| The chiller's hookup, now that the budget picks the chiller over the loop (5.0038) | A ball valve bypassing the chiller, set for 2.5 bar on its gauge: without it the pump would put the laser near 3.9 bar, over IPG's 3.5 bar (model). WATER_OK strings the head's switch and the chiller's alarm. The laser branch's FS-150 waits, so commissioning checks the laser's flow with a timed bucket fill, and the laser's overheat status (`LASER_FAULT`) is the backstop. The head's 6 mm tube kept to 2 m. An 8-step commissioning. Booked: $84. | [`chilled-water.md`](chilled-water.md) §0, [`chiller_calc.py`](chiller_calc.py) |
| The bypass valve's range (5.0048) | Later, with the building loop. The 10820 as listed reads as Procon's A spring (151–250 psi). Order the D spring (30–59 psi). | [`chilled-water.md`](chilled-water.md) §1 |
| Does the 1.0 gpm switch open above 3.5 L/min falling? (5.0050) | No: it may open anywhere from 2.6 to 4.35 L/min. On the chiller, once the FS-150 is bought, commissioning finds where it opens (§0.3, step 6). On the loop, later, use an adjustable FS-200 set in place at 3.8 L/min. | [`chilled-water.md`](chilled-water.md) §0, §2 |
| A bleed at the high points and a vent on the tank (5.0053) | Later, with the loop: three bleeds and a screened breather on the tank, $70–110 (estimate). On the chiller, the air leaves through its own tank. | [`chilled-water.md`](chilled-water.md) §0, §3 |
| The breakaway blade mount and the cover over the stage (8.0080) | Now: a 10 N stall-force limit on the stage, a setting. Later: a magnet-held cord flap that releases at 6 N, 3.5 times what the dosing vibrator puts on it, and resets itself; and a strip brush over the stage shield's slot. | [`recoater.md`](recoater.md), [`recoater_calc.py`](recoater_calc.py) |
| A UPS on the controls, and what it holds up (8.0084) | Later. An Eaton 5PX1500RTG2 holds about 230 W for 41 min (derated) against the 12 min ftctl needs. It carries the PC, the Pi, and the 24 V control and Zaber supplies; not the laser, the heaters or the chiller. | [`ups.md`](ups.md), [`ups_calc.py`](ups_calc.py) |

## What changed outside this folder

- **The budget** ([`../budget-35k/`](../budget-35k/README.md)). Eight added lines (A494-1 to A494-8), four
  decisions (B0345 bought one now; B0354, B0355 and B0357 replaced), A30's two-board option, and the totals in its README,
  `bom-full/README.md` and the fast-track README. `budget.py --mark` rewrote the phase of those rows in [`../parts.csv`](../parts.csv) and
  [`../bom-full/bom-full.csv`](../bom-full/bom-full.csv).
- **Parts.** [`bom-rows.csv`](bom-rows.csv) holds 38 rows in PR 473's `bom-full/lines/` format, now with `phase` and
  `phase_note` columns: `now` for the rows booked above, `later`, `option`, `lab stock`, or `issue 544`. The building
  loop's rows are also in [`../cooling/parts-loop.csv`](../cooling/parts-loop.csv): W5 changed, and W22b, W37 and W38
  added.
- **Diagrams.** The ladder's heater rungs and the power single-line ([`../control/diagrams/`](../control/diagrams/))
  show the 20 A F1 with a contactor pole for each zone, circuit A at 208 V on a 20 A two-pole breaker, the chiller on
  circuit C now, and circuit F, the loop's pump and the UPS as later.
- **Circuit A at 208 V** (Facilities' walkthrough, issue 455): rows A, C and F of
  [`../control/power-budget.csv`](../control/power-budget.csv) and io-list L-01 (through `make_tables.py`), the
  control README's §3, [`../day0/cb154-facility.md`](../day0/cb154-facility.md), the execution plan and three lines of
  the fast-track README.
- **The modal model.** The earlier run added the pedestal, the welded frame and the reel-on-the-wall cases to
  [`../analysis/fea/ft_fixture.py`](../analysis/fea/ft_fixture.py) and [`ft_mast.py`](../analysis/fea/ft_mast.py),
  with results in [`../analysis/out/fea/fixturing.md`](../analysis/out/fea/fixturing.md). Issue 544's run may keep
  them or drop them.

## Still open, and with whom

- **Facilities:** circuit A's receptacle, branch length and gauge, and its voltage under load; which CB 154 circuits
  carry B and the chiller's C, and whether their receptacles are GFCI-protected; the chiller's nameplate MCA and MOP
  against C's 20 A; the panel's fault current.
- **EHS, and whoever measures CB 154:** the slab (thickness, grade, post-tensioning, what's buried at the anchor
  points); the wall behind the bench; where the chiller goes.
- **The LSO and EHS:** the PLr (d or e); whether the daily proof test is accepted until the second relay is bought;
  ISO 11553-1, which we haven't read. Time the lid's open hours in the first builds.
- **IPG, or the laser on arrival:** its PL d and PFHd for the 2015 unit; its mass and crate; its inrush, leakage and
  restart behavior.
- **An electrician:** a review of the cabinet's power side before first power.
- **Other runs:** the cabinet's CAD and wire list (the second cord, the zone wiring, the heater legs' gauge) are PR
  506's. The recoater's CAD is the next CAD pass's. ftctl's UPS input is PR 510's. The bench's stiffness is issue
  544's.

## Scripts

| Script | Writes |
|---|---|
| [`power_calc.py`](power_calc.py) | [`out/power.json`](out/power.json) |
| [`pl_calc.py`](pl_calc.py) | [`out/pl.json`](out/pl.json) |
| [`ups_calc.py`](ups_calc.py) | [`out/ups.json`](out/ups.json) |
| [`recoater_calc.py`](recoater_calc.py) | [`out/recoater.json`](out/recoater.json), [`out/recoater-sketch.png`](out/recoater-sketch.png) |
| [`chiller_calc.py`](chiller_calc.py) | [`out/chiller.json`](out/chiller.json) |
| `../analysis/fea/ft_fixture.py`, `ft_mast.py` | `../analysis/out/fea/struct-fixture.json`, `struct-mast.json`, `fixturing.md` |
