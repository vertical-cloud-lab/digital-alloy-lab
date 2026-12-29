# Design of record, by topic

Which file on which branch is current for each topic, at the heads audited on 2026-12-28. Written by
[`tables.py`](tables.py) from the three slices. A note in capitals marks a record that is itself out of date.
Paths are under `desktop-lpbf/fast-track/`.

## Mechanical, optical, gas

| Topic | File | Branch | Commit | Note |
|---|---|---|---|---|
| Process box: what is on order | (not in the repo) |  |  | Wiegmann SSN4161208 (Sterling, Dec 26; maker's spec sheet, catalog pages E34-E35 and STEP). No file under fast-track/ names it. |
| Process box: the Wiegmann fitted into FT-1's model | ../pareto/chamber/README.md lines 76-83, out/fit_checks.md, out/fit_checks.json (option CH-04) | every head (PR 294 499a3a4) | 48ec127e, 2eafb0ae (Dec 12) | Record for the fit: the maker's STEP in the Saginaw's place, with three changes named. An option study outside fast-track/; nothing in fast-track/ points to it. This audit's own measurement of the same STEP is checks/wiegmann_step.json (C-01). |
| Process box: the geometry the design is drawn around | cad/vendor/enclosure-frame/ef_saginaw.py | PR 294 claude/desktop-lpbf-fast-track | 85ef3962 (Dec 10) | OUT OF DATE: Saginaw SCE-16EL1208SSLP, measured from Saginaw's STEP. By the Wiegmann's STEP the body, walls and stud pattern carry over; the door, the opening, the stud collars' height, the feet and the back's holes do not (C-01). |
| Machine geometry (frame, deck, optics tower, hopper) | cad/ft_model.py | PR 294 claude/desktop-lpbf-fast-track | 755ca3e0 (Dec 17) | Record, except three things it still draws that were not bought: the Saginaw box, the X-VSR20A piston and the EKSMA dump. |
| Made parts: drawings and STEP | fab/parts.py -> fab/drawings/, fab/out/ | PR 294 claude/desktop-lpbf-fast-track | fbc41e0a (Dec 15) | Record. Newer for their parts: hopper MK-08 on PR 511 (a60737fe), beam-tube and bar stock on PR 517 (31896bd4). |
| Outsourced machining order: geometry | fab/out/xometry/step/current/ | PR 294 claude/desktop-lpbf-fast-track | 0605bf17 (Dec 19) | Record: MK-05's STEP here has the countersinks the drawing shows. The vendor holds an older STEP (C-15). |
| Shop programs (BYU-made parts) | shop/programs/ | PR 504 claude/ft1-shop-programs-20261217 | cf54bf05 (Dec 18) | Record for the turned and milled parts BYU makes. Its six box programs are for the Saginaw: the door program would land 15 to 23 mm off on the Wiegmann's door (C-01e). Its lathe programs for MK-02a/b, MK-04, MK-05 are for parts the vendor made (C-12). |
| Piston drive (as bought) | budget-35k/README.md 'Motion'; ../pareto/byu-built/checks.md | PR 294 claude/desktop-lpbf-fast-track | 154942fd (Dec 22); 5420a486 (Dec 14) | Record for the choice and the parts list only. No drawing of any piece exists; the one fit check (PR 562 build-modules/cad/, 02ce8ab0) says it does not fit (C-13). |
| Build modules, floor port, port plate S | build-modules/README.md | PR 562 claude/build-modules-20261217 | 85ab4559 (Dec 18) | Record for the interface, but none of it is in fab/ or cad/ (C-12). |
| Recoater stage (as bought) and its speed | budget-35k/bought.csv M1d; control/ftctl/config.py now_set() | PR 294; PR 510 claude/ft1-ftctl-features-20261217 | 154942fd; 25cc70dd (Dec 18) | Used Zaber X-LSM150A, 26 mm/s (Zaber's page). Defaults on every branch are the X-LSM150B's 40 and 104 mm/s (C-03). |
| Hopper MK-08 and dose factor | cad/ft_model.py, fast_track.py, fab/parts.py | PR 511 claude/ft1-hopper-capacity-20261217 | cc3a0340, a60737fe (Dec 17) | Record: 60 mm walls, 46 cm3, dose factor 2.0. The Jan 4 list cuts PR 294's 35 mm walls (C-10). |
| Optics: lens, spot, field | process/optics.py | PR 294 claude/desktop-lpbf-fast-track | a2e3b226 (Nov 27) | Record; every figure matches the lens maker's data sheet. |
| Beam dump and the S2 power check | README.md section 3.2 item 4 | PR 294 claude/desktop-lpbf-fast-track | 57e3c952 (Dec 19) | Record for the dump (Kentek ABD-2CNP, a D6 lens over it). NO RECORD for the check itself: five versions (PR 508 commissioning/README.md 5; PR 505 procedures/06d-alignment.md; this README; PR 556 xy2-100/README.md 7; PR 510 control/README.md's monthly check), none of which the dump, the board and its firmware all allow (C-08). |
| What the scan controller's firmware will accept | control/ftctl/hw/xy2.py default_limits(); control/xy2-100/PROTOCOL.md | PR 556 claude/xy2-100-linux-20261217 | 6b4855a3 (Dec 25) | Record: no zero-length or slow mark, gate-on 67.77 ms (300 ms on T3 with JP2), power ceiling 300 W, S2 field D62.1 (stale). |
| Scan fields at each stage | control/ftctl/config.py FIELDS | PR 294 claude/desktop-lpbf-fast-track | 6c6b16b5 (Dec 17) | Record, except the S2 dump field (D62.1, the EKSMA's mouth), stale on every control branch (C-08). |
| Process settings (power, speed, hatch, layer) | process/ | PR 294 claude/desktop-lpbf-fast-track | 499a3a4 | Record; consistent on every head: 255 W, 1.25 m/s, 0.10 mm hatch, 30 um layers. |
| Gas: flows, relief set point, leak test | wiring/GAS.md | PR 506 claude/ft1-wiring-gas-20261217 | beb60dba (Dec 18) | Record: relief 18.5 mbar, dwell 2 L/min, decay test 83 s. Its relief window assumes exhaust parts the Jan 4 list does not buy (C-07). |
| Exhaust line as ordered | shop/out/jan4.csv rows B0297, B0298, B0288, B0273, B0300; parts.csv G3b | PR 294 claude/desktop-lpbf-fast-track | a308c8c4 (Dec 19); 154942fd | Record for what will arrive: 3/4 x 0.065 in. main, 1/2 NPSC HEPA housing, no 1 in. line. |
| Oxygen thresholds | control/ftctl/config.py | PR 294 claude/desktop-lpbf-fast-track | 6c6b16b5 | Record; the same on every head (start below 1000 ppm, abort above 1500 ppm). |
| Gas monitoring and powder handling | gas-monitoring/README.md | PR 517 claude/ft1-gas-powder-order-gaps-20261217 | 82b4d09a (Dec 18) | Record for the monitors; it reuses PR 506's relief window (C-07). |
| Cooling loop layout and relief | shop/jan4-changes/cooling.csv; cooling/series.md (header note) | PR 294 claude/desktop-lpbf-fast-track | af4cc85c; 57e3c952 (Dec 19) | Record: loop R, laser alone on the chiller line, dump on tap water, relief 35 psi. The body of series.md, budget-35k/ and README.md section 3.2 'Water' are older (C-02). |
| Commissioning pass marks | commissioning/README.md | PR 508 claude/ft1-commissioning-marks-20261217 | 898f1489 (Dec 17) | Record, except section 5 (the dump step) and the field-correction step written around SCANLAB's own tool. |
| Procedures | procedures/ | PR 505 claude/ft1-procedures-20261217 | 59cf1d81 (Dec 18) | Record. Its README item 21 already notes the board's dwell limit against PR 508. |
| Fastener schedule | fasteners/schedule.csv | PR 498 claude/ft1-fasteners-20261217 | 38c5f36b (Dec 17) | Record for joints on parts that were kept; 25 of 126 joints are on replaced or box-specific parts (C-18). |
| Bench | shop/out/jan4.csv row B1; PR 562 budget-35k/decisions.csv | PR 294; PR 562 | a308c8c4; f1e5007f | UNDECIDED: buy (PR 294's list, PR 500's assembly notes) or use the one in CB 154 (PR 562). Depends on the piston drive (C-06, C-13). |
| Schedule | shop/out/late-dates.json; budget-35k/bought.csv need-by column | PR 294 claude/desktop-lpbf-fast-track | bab8a046 (Dec 19); 154942fd (Dec 22) | Two schedules a week or two apart; neither has the Dec 23-26 changes (C-16). |
| Laser eyewear | parts.csv S2 | PR 294 claude/desktop-lpbf-fast-track | 154942fd | Thorlabs LG1 x 3 (not bought). execution-plan.md line 232 says 2 and gives the band another way (C-09). |
| Supervisor (ftctl) | control/ftctl/ | PR 294 + PR 510 + PR 556 + PR 562 | 6c6b16b5 base; 25cc70dd; 6b4855a; fbe84319 | No single branch: PR 510 has the as-bought set (the --now flag), PR 556 the board's driver, PR 562 the modules. Defaults on all are the Zaber stages that were not bought (C-17). |
| Build programs (ladder rungs, first coupons, T3 bars) | process/out/*.npz | PR 294 claude/desktop-lpbf-fast-track | a2e3b226, 61826046 (Nov 27); 8309e62d (Dec 11) | Record for the geometry and settings, but NOT RUNNABLE on the scan controller as they are: its rules refuse all four (C-21), and about half of the lit length of the two ladder rungs and the coupons, and an eighth of the T3 bars', is inside the process README's 30 mm keep-out (C-22). |
| Keep-out round the lens axis (back reflection) | process/README.md section 2.2 | PR 294 claude/desktop-lpbf-fast-track | bab8a046 (Dec 19) | Record: 30 mm for every line above 50 W until the head is tilted. control/ftctl/config.py r_min_mm = 15.0 on all 14 heads is older and is what the software enforces (C-22). |
| Cover slide coating | process/out/ft1t3-optics.md against shop/out/jan4.csv row L8b | PR 294 claude/desktop-lpbf-fast-track | 5aaa85fe; a308c8c4 (both Dec 19) | NO RECORD: the optics note says V-coated, the order list buys uncoated and says the optics change file left it so (C-23). |
| Deck plate MK-01: holes for the box's panel studs | cad/ft_model.py lines 1326-1330 against fab/parts.py mk01() | PR 294 claude/desktop-lpbf-fast-track | 755ca3e0 (Dec 17); fbc41e0a (Dec 15) | The model is the record: 18 mm holes round the front two collar studs under clamp cups, the back two cut flush. The shop file's four 5.5 mm holes for #10 studs fit neither box; the Wiegmann's collars stand 12.7 mm higher, so its cups are deeper (C-01b). |
| Where the cooling flow switch goes | shop/jan4-changes/cooling.csv row A40 | PR 294 claude/desktop-lpbf-fast-track | af4cc85c (Dec 19) | Record: on the laser's own line. control/io-list.csv H-03 and PR 506's water cable still put it in the head's return (C-24). |

## Ledger

| Topic | File | Branch | Commit | Note |
|---|---|---|---|---|
| What has been bought, paid and when it arrives | budget-35k/bought.csv | PR 294 claude/desktop-lpbf-fast-track | 154942fd (Dec 22) | Design of record, but four rows are out of date against Sterling's facts of Dec 26: E1 (box), A30 (board), L6 (15 V supplies), arrival dates |
| Line-level parts list (one row per part group, prices as read) | parts.csv | PR 294 | 154942fd | Hand-kept columns are the record; phase columns are written by budget.py. Rows changed by PRs 498, 505, 506, 511, 517, 556 are newer for their topics (ledger/out/threeway-fields.csv) |
| Full bill of materials | bom-full/lines/*.csv (source), bom-full/bom-full.csv (generated) | PR 294 | 154942fd | The line files are the record. Row numbers are not stable across merges (L12) |
| Lines bought in place of deferred ones | budget-35k/adds.csv | PR 294 | c1cb8fcd (Dec 19) | Record for PR 294's lines. A06 (chiller), A21, A30 (board) are out of date (L01, L02). Ids collide with PRs 506, 517, 562 (L11) |
| What waits for a later budget | budget-35k/decisions.csv | PR 294 | b3a2edb6 (Dec 19; corrected Dec 29, was c1cb8fcd) | Record; L10w's text still names the CW-5300DH |
| The $35,000 cap check | budget-35k/budget.py, out/summary.json | PR 294 | 154942fd | PASS with $758 on PR 294 alone; not computed for the merged design (merge/README.md M4) |
| The Jan 4 order list | shop/out/jan4.csv with shop/jan4-changes/{cooling,optics,power}.csv | PR 294 | a308c8c4 (Dec 19) | The current list, because it is the only file that folds in the Dec 19 reviewers' changes; older than bought.csv (L06) and without the open PRs' lines (L07) |
| The earlier order list (order now, soon, wait) | shop/order-now.md, shop/out/order-now.csv | PR 294 | 154942fd | Superseded by the Jan 4 list for what is still to buy; still an input to it |
| Chiller pick | cooling/series.md (header) and shop/jan4-changes/cooling.csv | PR 294 | 57e3c952 (the header) and af4cc85c (cooling.csv), both Dec 19; corrected Dec 29, was 1cef963d and a308c8c4 | Record: CW-6000 as a 110 V DH or DI if confirmed, else CW-5200. adds.csv, decisions.csv, power-budget.csv and every branch disagree (L01) |
| Cooling loop parts | cooling/parts-loop.csv and budget-35k/adds.csv A36-A41 | PR 294 | b56758f4 (parts-loop.csv, Dec 17), c1cb8fcd (adds.csv); corrected Dec 29, was ac926b63, c1cb8fcd | Record. PR 500's A494-5 and A494-6 (chiller fittings, water) overlap A41 and the list's water line |
| Scan controller board order | control/scan-controller/study-rev-a1/round6/order/ | PR 653 study/scan-controller-rev-a1 | 43c39a4 (Dec 26) | Record for what to order. The ledger still points at rev A (L02) |
| Wiring parts (cables, glands, terminals, station) | budget-35k/adds.csv W01-W14 rows, parts.csv S1, S5, C3 | PR 506 claude/ft1-wiring-gas-20261217 | 2837a3a (Dec 18) | Record for wiring once merged; its own BOM lines were not updated (L08) |
| Power parts (breakers, cords) | budget-35k/adds.csv A494-1 to A494-8 | PR 500 claude/ft1-install-power-gaps-20261217 | 7fdcf98 (Dec 18) | Record for power once merged; the laser cord is contested (L04) |
| Gas monitoring, powder and consumables | parts.csv C3b, G2c, G2d, G4b, G5b, G5c, G6b, P2-P6; bom-full/lines/gas-water.csv, monitoring-safety.csv | PR 517 claude/ft1-gas-powder-order-gaps-20261217 | 4395741 (Dec 18) | Record for these rows; P4 overlaps PR 508 (L13) |
| Build-module interface and tall module parts | budget-35k/adds.csv A40-A53 (to renumber) | PR 562 claude/build-modules-20261217 | 85ab455 (Dec 18) | Record for the modules once merged |
| Fastener lines | bom-full/lines/*.csv changes, fasteners/ | PR 498 claude/ft1-fasteners-20261217 | fe653cc (Dec 17) | Record for screw lengths and washers (L19) |
| Controller bench kit and RTC4 fallback price | parts.csv L5p, L5b; bom-full/lines/electrical.csv | PR 556 claude/xy2-100-linux-20261217 | 6b4855a (Dec 25) | Record for L5p and L5b's price |
| Lockout kit | parts.csv S26 | PR 505 claude/ft1-procedures-20261217 | 59cf1d8 (Dec 18) | Record: three plug lockouts |
| Balances for dose calibration and density | bom-full/lines/monitoring-safety.csv P4, P7 | PR 508 claude/ft1-commissioning-marks-20261217 | c7437d4 (Dec 17) | Record for P7; P4 duplicates PR 517's |
| Process box | (not in the repo) |  |  | Sterling's facts of Dec 26: Wiegmann SSN4161208. Every ledger still says Saginaw (L05) |

## Electrical

| Topic | File | Branch | Commit | Note |
|---|---|---|---|---|
| Scan controller board: off-board connectors, pins, levels | control/scan-controller/study-rev-a1/round6/design.py and out/scan-controller.net | PR 653 study/scan-controller-rev-a1 | 097e9b64 | round 6, to be ordered; pins of J1-J4, J9 unchanged since rev A |
| Scan controller: what the firmware and bring-up kit need for round 6 | control/scan-controller/study-rev-a1/ROUNDS.md | PR 653 study/scan-controller-rev-a1 | cbddcb3a | firmware: nothing; bring-up kit: four lines |
| Scan controller firmware pin map | control/xy2-100/firmware/pico/main.c and xy2_100.pio | PR 556 claude/xy2-100-linux-20261217 | 578a8650 / 82f8c3c1 | 18 of 18 pins match the round 6 netlist |
| Host heartbeat (source and rate) | control/xy2-100/host-beat/main.py | PR 556 claude/xy2-100-linux-20261217 | 99015eb3 | spare Pico, 50 Hz, 3.3 V; 20 Hz or more required |
| XY2-100 and POWER IN pin tables | control/xy2-100/README.md | PR 556 claude/xy2-100-linux-20261217 | 6b4855a3 | agrees with SCANLAB sheet; its line 72 on the 0 V tie is not what the board does (E-13) |
| Scan controller bring-up | control/scan-controller/bring-up/ | PR 649 claude/issue-551-20261225-0426 | 24ce2057 | written for rev A |
| Cabinet wire list, terminals, cables, glands | wiring/make_wiring.py and wiring/out/*.csv | PR 506 claude/ft1-wiring-gas-20261217 | 4fd23d68 | with three overrides: heater bus and breakers from PR 500 (E-09), head cable from jan4-changes (E-03), motion feeds missing (E-06) |
| Scan controller cabinet side (X4:27-32, two cables) | wiring/README.md section 3.8 | PR 506 claude/ft1-wiring-gas-20261217 | 2837a3a2 | matches J1 and J4 |
| Protective devices (F1, Q1-Q4), cords, fault currents | install/power.md | PR 500 claude/ft1-install-power-gaps-20261217 | 2bbe3844 | the laser cord rows A494-7/8 are superseded (E-02) |
| Safety function: chain, performance level, stop time | install/safety-pl.md | PR 500 claude/ft1-install-power-gaps-20261217 | 2bdea5a4 | 515 ms and 1,015 ms |
| Facility circuits (laser 208 V, chiller 120 V) | day0/cb154-facility.md | PR 500 claude/ft1-install-power-gaps-20261217 | 08e9ab18 | PR 506 states the same facts (b06f4c6a) |
| Cables and connectors to buy for the laser, head and controller | shop/jan4-changes/power.csv | PR 294 claude/desktop-lpbf-fast-track | eb680683 | current over bom-full/order-rows.csv B0043-B0049 |
| Laser: connectors on the unit | parts.csv L1; control/README.md section 5 | PR 294 claude/desktop-lpbf-fast-track | 154942fd / 5288dbd9 | from listing photos; to confirm at unboxing |
| Head +-15 V supplies | parts.csv L6 | PR 294 claude/desktop-lpbf-fast-track | 154942fd | 2 x HDR-150-15; power-budget.csv is stale; not bought |
| What is bought | budget-35k/bought.csv | PR 294 claude/desktop-lpbf-fast-track | 154942fd | behind on three rows: L6 (not bought), A30 (round 6, not rev A), C3 use (E-05) |
| As-bought configuration | control/ftctl/config.py Config.now_set() | PR 510 claude/ft1-ftctl-features-20261217 | 25cc70dd | screw piston, used X-LSM150A, chiller, no input module, no UPS, no recorder |
| Supervisor pin and channel map | control/ftctl/hw/pinode.py | PR 510 claude/ft1-ftctl-features-20261217 | 7518021e | LEGACY_IN_PINS for the as-bought set; PR 562 adds ID_CHANNEL = 6 (7400c247) |
| I/O list | control/make_tables.py -> control/io-list.csv | PR 294 + 506 + 500 + 510 + 517 + 562 no single branch | 3c346487 base | generated file edited on five branches; RTC rows are fallback (E-08); PR 510 module rows are later (E-05) |
| Power budget | control/make_tables.py -> control/power-budget.csv | PR 500 claude/ft1-install-power-gaps-20261217 | 75755e12 | circuits A and C current; head supply and PC rows stale on every branch (E-11) |
| Laser Safety Officer numbers | day0/lso_numbers.py -> day0/lso-numbers.md | PR 294 claude/desktop-lpbf-fast-track | 4de8afe2 | on hold: stop-time rows wrong (E-01) |
| Stage and piston electronics (as bought) | control/io-list.csv rows M-20 to M-28 | PR 510 claude/ft1-ftctl-features-20261217 | 12c76891 | M-28 agrees with Zaber's page for the X-LSM150A (24-48 VDC, 350 mA, RS-232, no encoder); no rows in PR 506's wire list (E-06) |
| Chiller and booster pump (model, current, circuit) | budget-35k/README.md lines 60-69; shop/jan4-changes/cooling.csv | PR 294 claude/desktop-lpbf-fast-track | 154942fd / af4cc85c | CW-6000 DH or DI (0.4-10.1 A), else CW-5200, with a 5.0 A booster: 15.1 A on circuit C; power-budget circuit C, install/power.md and wiring 3.9 still say CW-6000DN alone (E-14) |

