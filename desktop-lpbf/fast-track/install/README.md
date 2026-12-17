# FT-1 installation, power and safety engineering (issue 494)

These notes answer the installation, power and safety-engineering gaps that the every-step video shows
([`../video/every-step/GAPS.md`](../video/every-step/GAPS.md), chapters 4, 5, 6 and 8) and that no other follow-up
covers. Every number in them is labeled **source**, **model**, **calc** or **estimate**. Nothing here has been built,
measured, or reviewed by an electrician, BYU's laser safety officer, EHS or Facilities.

## The gaps and their answers

| Gap (video beat) | Answer | Where |
|---|---|---|
| F1 was sized for FT-0; T3's eight heaters draw 16.7 A (4.0043) | F1 becomes an Eaton FAZ-C25-1-NA on 10 AWG. After it the bus splits into two 13 A zones (F1a, F1b) on 14 AWG, each through its own pole of K1 and K2. | [`power.md`](power.md) §1 |
| The mains cord and Q1; a 15 A outlet or a 20 A circuit (4.0016, 4.0084) | Build the cabinet for a 15 A plug: FT-1 draws 14.0 A at its warm-up peak and 10.8 A held (model). Q1 goes from 20 A to 15 A (FAZ-C15-2-NA) to match the 14 AWG cord. Which CB 154 circuit carries B stays with Facilities. | [`power.md`](power.md) §2 |
| Inrush coordination, earth leakage, available fault current (6.0015) | No breaker should trip on inrush (estimate), but power up one breaker at a time and measure. Leakage is about 2.4 mA on circuit B, or 2.85 mA with the UPS (estimate). The fault current is 2.2 kA at most (estimate) until Facilities gives the panel's data. | [`power.md`](power.md) §3–6 |
| The ISO 13849-1 performance level of the door, lid and laser interlock chain (4.0040) | PL d against a PLr d for the door/lid, the beam tube and the E-stop; the key reaches PL d against a PLr c. PL e isn't reachable: the laser's own loops are PL d. The 75 °C bimetals reach only PL b. | [`safety-pl.md`](safety-pl.md), [`pl_calc.py`](pl_calc.py) |
| Stiffness under 60 Hz; decision 9's fix not priced (5.0030) | The fix needs both halves: a welded steel pedestal under the bench top and a welded steel gantry frame. Together they reach 81.9 Hz (model), at about $3,500–7,000 plus 4–8 weeks (estimate). Build as drawn first and tap-test; order the fix only if the spot rings. | [`bench-stiffness.md`](bench-stiffness.md) |
| The reel at 33.6 Hz, in the fans' band (5.0034) | Move the reel to the wall: the mast's first mode goes to 53.8 Hz, and the reel on the wall to 294 Hz (model). Costs about $20–40. | [`bench-stiffness.md`](bench-stiffness.md) §3 |
| The bench's assembly sheet, torques and level tolerance (5.0017) | The assembly order, a torque for each joint, and a level tolerance for the top: 1 mm/m, the corners within 1.5 mm of one plane, flat within 0.5 mm under the machine (estimate). | [`bench-assembly.md`](bench-assembly.md) |
| B7's anchors: drill size and depth (5.0019) | Titen HD 3/8 × 3 in.: a 3/8 in. bit, a hole at least 2-3/4 in. deep, 2-1/2 in. embedment, 50 ft-lb at most (Simpson). For EHS to confirm, with the slab. | [`bench-assembly.md`](bench-assembly.md) §3 |
| Lifting the 50 kg laser onto the 36 in. bench (5.0014, 5.0028) | Use a double-scissor lift cart that rises past 36 in. (about $313, or borrowed), with three people. Don't do a two-person carry: its lifting index is 1.8 (calc). | [`laser-lift.md`](laser-lift.md) |
| The bypass valve's range (5.0048) | The 10820 as listed reads as Procon's A spring (151–250 psi). Order the D spring (30–59 psi). | [`chilled-water.md`](chilled-water.md) §1 |
| Does the 1.0 gpm switch open above 3.5 L/min falling? (5.0050) | No: it may open anywhere from 2.6 to 4.35 L/min. With a water-cooled laser, use an adjustable FS-200 set in place at 3.8 L/min, with the branch at 5.5 L/min. | [`chilled-water.md`](chilled-water.md) §2 |
| A bleed at the high points and a vent on the tank (5.0053) | Three bleeds (the head's return, the laser block's, the HX outlet) and a screened breather on the tank, $70–110 (estimate). | [`chilled-water.md`](chilled-water.md) §3 |
| The breakaway blade mount and the cover over the stage (8.0080) | A magnet-held cord flap that releases at 6 N, 3.5 times what the dosing vibrator puts on it, and resets itself. A strip brush over the stage shield's slot. A 10 N stall-force limit on the stage. | [`recoater.md`](recoater.md), [`recoater_calc.py`](recoater_calc.py) |
| A UPS on the controls, and what it holds up (8.0084) | An Eaton 5PX1500RTG2. It holds about 232 W for 41 min (derated) against the 12 min ftctl needs. It carries the PC, the Pi, the 24 V control and Zaber supplies; not the laser, the heaters or the pump. | [`ups.md`](ups.md), [`ups_calc.py`](ups_calc.py) |

## What changed outside this folder

- **Parts.** [`bom-rows.csv`](bom-rows.csv) holds 29 rows in PR 473's `bom-full/lines/` format, for that PR to take
  in: F1, F1a, F1b, the Q1 swap, the UPS, the loop's changes, the recoater's flap and brush, and the lift. Decision 9's
  fix is in there too, at zero quantity. The loop's rows are also in
  [`../cooling/parts-loop.csv`](../cooling/parts-loop.csv): W5 changed, and W22b, W37 and W38 added.
- **Diagrams.** The ladder's heater rungs and the power single-line
  ([`../control/diagrams/`](../control/diagrams/)) show F1's zones, circuit B from `power-budget.csv`, and the loads
  on the UPS.
- **The modal model.** [`../analysis/fea/ft_fixture.py`](../analysis/fea/ft_fixture.py) and
  [`ft_mast.py`](../analysis/fea/ft_mast.py) gained the pedestal, the welded frame and the reel-on-the-wall cases.
  Results are in [`../analysis/out/fea/fixturing.md`](../analysis/out/fea/fixturing.md).

## Still open, and with whom

- **Facilities:** which CB 154 circuit carries B, and whether its receptacle is GFCI-protected; the panel's fault
  current.
- **EHS, and whoever measures CB 154:** the slab (thickness, grade, post-tensioning, what's buried at the anchor
  points); the wall behind the bench (B5's tie and the reel); where the cooling skid goes.
- **IPG, or the laser on arrival:** its PL d and PFHd for the 2015 unit; its mass and crate; its inrush, leakage and
  restart behavior.
- **An electrician:** a review of the cabinet's power side before first power.
- **Other runs:** the cabinet's CAD and wire list (the second cord, F1's zones) are PR 506's. The recoater's CAD is the
  next CAD pass's. ftctl's flow relay and UPS input are PR 510's.

## Scripts

| Script | Writes |
|---|---|
| [`power_calc.py`](power_calc.py) | [`out/power.json`](out/power.json) |
| [`pl_calc.py`](pl_calc.py) | [`out/pl.json`](out/pl.json) |
| [`ups_calc.py`](ups_calc.py) | [`out/ups.json`](out/ups.json) |
| [`recoater_calc.py`](recoater_calc.py) | [`out/recoater.json`](out/recoater.json), [`out/recoater-sketch.png`](out/recoater-sketch.png) |
| `../analysis/fea/ft_fixture.py`, `ft_mast.py` | `../analysis/out/fea/struct-fixture.json`, `struct-mast.json`, `fixturing.md` |
