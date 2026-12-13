# FT-1's argon: the option table (issue 426, step 5)

Written by `analysis/argon/options.py`. Hand calculations and estimates, nothing measured. Argon is in standard m³ (1 atm, 70 °F) at Provo: the box's m³ at +10 mbar and 25 °C times 0.8435 (`fast_track.t3_std_factor`). A T3 build is fast_track.py's three bars: 4.1 h, the laser on 80 %, the purge to 100 ppm and the cool-down included.

## 1. Price of argon

| basis | $/std m³ | from |
|---|---|---|
| low | 10.04 | industrial, size 200, gas only: the University of Utah's Airgas price (UT-01), the only Utah price found |
| industrial | 16.01 | industrial size 300 on E&I's Airgas contract, Tier 2 (NAT-EI-02), with a month's rental and the delivery and hazmat charges shared by two cylinders |
| prepurified | 18.18 | prepurified 4.8 size 300, the same terms (NAT-EI-05) |
| UHP | 24.40 | UHP 5.0 size 300, the same terms (NAT-EI-04): the grade parts.csv G2 names |
| high | 30.18 | UHP 5.0 size 300 delivered one at a time (NAT-EI-04) |

Liquid: a rented 180 L cylinder (NAT-EI-08: $688.17 a fill, 138.3 std m³, $3.13/day rental), losing 1.8 std m³ a day to normal evaporation (Chart's 1.3 %/day, `fast_track.DEWAR`).
BYU's own contract price isn't public; BYU Chemistry's stockroom adds $20 or 20 % to a special order (BYU-01).

## 2. The option table

| # | Option (T3, three bars, 4.1 h) | Argon a build (std m³) | $ a build, industrial ($16/m³) | $ a build, UHP ($24/m³) | $ range ($10-30/m³) | Capital | Lead time | Weeks added to the first print | O₂ and H₂O at the bed | Safety |
|---|---|---|---|---|---|---|---|---|---|---|
| A | Once-through as drawn: 86 L/min, 2 L/min between scans (fast_track.py's count) | 14.9-15.3 | 238-245 | 363-374 | 149-462 | $0 (in parts.csv) | - | 0 | <4 ppm O2 once purged; H2O 4-5 ppm | all of it goes to the exhaust; a supply hose off puts up to the full flow in the room (S4 trips K4, which shuts both argon valves); nothing new to fail |
| A' | Once-through as ftctl runs it today: 86 L/min through the recoats too | 18.4-18.8 | 294-301 | 448-459 | 184-568 | $0 | - | 0 | <4 ppm O2 once purged; H2O 4-5 ppm | all of it goes to the exhaust; a supply hose off puts up to the full flow in the room (S4 trips K4, which shuts both argon valves); nothing new to fail |
| B | PR 397's recipe, run at 110 L/min (128 x 5 mm slot) | 18.8-19.3 | 302-309 | 460-471 | 189-583 | about $300 (PR 397's stack) | about 1 week (PR 397) | 0 if cut with the other parts | <4 ppm O2 once purged; H2O 4-5 ppm | all of it goes to the exhaust; a supply hose off puts up to the full flow in the room (S4 trips K4, which shuts both argon valves); nothing new to fail |
| C | B at 2.0 m/s instead of 2.5 m/s: 88 L/min | 15.2-15.7 | 243-250 | 371-382 | 153-472 | $0 | two A/B test builds | 0 (test after the first print) | <4 ppm O2 once purged; H2O 4-5 ppm | all of it goes to the exhaust; a supply hose off puts up to the full flow in the room (S4 trips K4, which shuts both argon valves); nothing new to fail |
| D | B with a 4 mm slot: 98-99 L/min | 16.8-17.5 | 270-281 | 411-428 | 169-530 | $0 if cut 4 mm now; about $300 later | about 1 week | 0 | <4 ppm O2 once purged; H2O 4-5 ppm | all of it goes to the exhaust; a supply hose off puts up to the full flow in the room (S4 trips K4, which shuts both argon valves); nothing new to fail |
| E | B with a 3 mm slot: 90 L/min (rejected) | 15.4-16.0 | 247-256 | 377-390 | 155-483 | about $300 | about 1 week | - | <4 ppm O2 once purged; H2O 4-5 ppm | all of it goes to the exhaust; a supply hose off puts up to the full flow in the room (S4 trips K4, which shuts both argon valves); nothing new to fail |
| F | One bar at a time, across the flow: 96-103 L/min, three runs (rejected) | 17.6-20.2 | 282-324 | 431-494 | 177-611 | $0 | - | - | <4 ppm O2 once purged; H2O 4-5 ppm | all of it goes to the exhaust; a supply hose off puts up to the full flow in the room (S4 trips K4, which shuts both argon valves); nothing new to fail |
| G | One bar at a time, along the flow: a 29 x 8 mm slot at 41-45 L/min, three runs | 8.6-10.6 | 138-170 | 210-260 | 86-321 | about $300 (a new stack) | about 1 week | 0 (not for the first print) | <4 ppm O2 once purged; H2O 4-5 ppm | all of it goes to the exhaust; a supply hose off puts up to the full flow in the room (S4 trips K4, which shuts both argon valves); nothing new to fail |
| H | Low flow whenever the laser is off, per layer, with real switching times (ftctl's argon_low_between_scans, added here and off by default) | 20.4-20.8 | 326-333 | 497-508 | 205-629 | $0 (software) | a bench test of the sheet's return | 0 | <4 ppm O2 once purged; H2O 4-5 ppm | all of it goes to the exhaust; a supply hose off puts up to the full flow in the room (S4 trips K4, which shuts both argon valves); nothing new to fail |
| I | B from a 180 L liquid cylinder (industrial, rented) | 18.8-19.3 | $212 at 4 builds a month; $161 at 8 builds a month | - | - | $0 (rented) | about 1 week (supplier); EHS O2-deficiency review | 0 if ordered now | <4 ppm O2 once purged; H2O 4-5 ppm | as B, plus 138 std m3 of argon in one vessel in the room, which vents about 1.8 std m3 a day while idle: needs EHS's review |
| J | Partial recirculation with an ejector: 26-38 std L/min make-up | 5.7-8.5 | 91-136 | 139-208 | 57-257 | $1,387-$2,955 | 1-3 weeks (estimate) | 0 (after the first print) | <6 ppm O2; H2O 4-10 ppm | 26-38 L/min to the exhaust; no moving parts; the sheet stops if the motive gas does (needs LOOP_FLOW_OK) |
| K | Loop with a gas-tight side-channel blower (Becker VASF 2.50/2-1.AC115, 115 V) | 1.1-1.7 | 18-27 | 28-42 | 11-52 | $4,517-$10,655 | blower: quote (unknown); the rest 1-2 weeks | 0 (after the first print) | 9-48 ppm O2 at the 2 L/min bleed (make-up adds argon above the set point); H2O 2-3 ppm with the dryer (G11k) at a 1 ppm outlet, 32-117 without it (frost -42 to -53 C) | 2 L/min goes to the exhaust (50 times less); the blower stopping, a hose off, or a blocked supply or return each end with the laser off (new: LOOP_FLOW_OK, BOX_P_OK; as now: O2_HIGH); the O2 interlock, the relief (E6) and the room monitor (S4, K4) unchanged; K4 also stops the blower; at most the loop's 30 L reaches the room at once. Before the first Al build: a dust hazard analysis (NFPA 484/652), bonding across every joint, and a way to change the HEPA without its catch meeting air (Edison's review) |
| L | Loop with a canned 24 V blower (Micronel U65HN in a sealed stainless can, with an after-cooler) | 1.1-1.7 | 18-27 | 28-42 | 11-52 | $4,352-$10,333 | 2-3 weeks with a leak test (estimate) | 0 (after the first print) | 9-48 ppm O2 at the 2 L/min bleed (make-up adds argon above the set point); H2O 2-3 ppm with the dryer (G11k) at a 1 ppm outlet, 32-117 without it (frost -42 to -53 C) | 2 L/min goes to the exhaust (50 times less); the blower stopping, a hose off, or a blocked supply or return each end with the laser off (new: LOOP_FLOW_OK, BOX_P_OK; as now: O2_HIGH); the O2 interlock, the relief (E6) and the room monitor (S4, K4) unchanged; K4 also stops the blower; at most the loop's 30 L reaches the room at once. Before the first Al build: a dust hazard analysis (NFPA 484/652), bonding across every joint, and a way to change the HEPA without its catch meeting air (Edison's review) |

Notes, by row:

- **A**: the issue's 15 std m3; below PR 397's 100-110 L/min for its recipe. Machine time 4.1 h.
- **A'**: with argon_low_between_scans off (the default) ftctl drops to ARGON_LOW only in thermal dwells (supervisor.dwell), not between scans. Machine time 4.1 h.
- **B**: what FT-1T3 will burn with PR 397's nozzle; the reference for the fixes below. Machine time 4.1 h.
- **C**: allowed only by FT-1's own density test (analysis/argon/README.md, the 2.0 m/s question). Machine time 4.1 h.
- **D**: 3D peak shear 0.107-0.110 Pa against the 0.118 Pa lift threshold (estimate): a slot cut 0.5 mm narrow adds about 15 % (PR 397's tolerance study) and passes it. Machine time 4.1 h.
- **E**: 3D peak shear 0.144-0.145 Pa: over the lift threshold. Machine time 4.1 h.
- **F**: three purges and cool-downs eat the 6-13 % of flow saved. Machine time 5.7 h.
- **G**: 3D peak 0.116-0.118 Pa: at the lift threshold; three runs, a new plate layout. Machine time 5.7 h.
- **H**: at 110 L/min: 20.4-20.8 std m3 with a 0.3 s hold after each scan and a 0.5 s settle before the next, which make the build 6% longer (the full flow 81% of it, ARGON_LOW's 5 L/min the rest), against 23.3-23.8 as ftctl runs today; fast_track.py's count (B) assumes instant switching at 2 L/min. Machine time 4.4 h.
- **I**: rental, fills and evaporation: $212 at 4 builds a month; $161 at 8 builds a month. Machine time 4.1 h.
- **J**: the loop's plumbing with an ejector for the blower: research/ejectors.md. Machine time 4.1 h.
- **K**: helium-tested to <1e-5 mbar L/s by its maker. Machine time 4.1 h.
- **L**: tightness is the can's: leak-test it before use. Machine time 4.1 h.

The Ø40 bed at PR 397's 47.3 L/min: once-through 8.4-8.9 std m³ a build, the ejector 2.9-3.4, the loop 1.1-1.7 (the same purge and bleed as the T3).

## 3. The nozzle changes, from the 2D cases

Each change's run flow is PR 397's 110 L/min scaled by its sheet speed per L/min against PR 397's base (the low end from the mean speed, the high end from the slowest point), and its 3D peak shear is the 2D fit (tau = a q^n) times PR 397's own 3D/2D ratio at 110 L/min (1.15).

| change | cases | run flow (L/min) | n | 3D peak shear at the run flow (Pa) | under 0.118 Pa |
|---|---|---|---|---|---|
| 4 mm slot | T3_h4_q90, T3_h4_q84 | 98-99 | 1.46 | 0.107-0.110 | yes |
| 3 mm slot | T3_h3_q80, T3_h3_q72, T3_h3_q64 | 90 | 1.52 | 0.144-0.145 | no |
| 2 mm slot | T3_h2_q66, T3_h2_q58, T3_h2_q50 | 82-92 | 1.62 | 0.243-0.288 | no |
| one bar across the flow | BAR1_h5_q100, BAR1_h5_q75, BAR1_h5_q60 | 96-103 | 1.49 | 0.086-0.096 | yes |
| one bar along the flow, 29 x 8 mm (3D) | BAR1L3D_w29_h8_q45.3 | 41-45 | 1.5 | 0.100-0.102 at 41; 0.116-0.118 at 45 | yes |
| one bar along the flow, 40 x 8 mm (3D) | BAR1L3D_w40_h8_q60 | 57-60 | 1.5 | 0.100-0.102 at 57; 0.109-0.111 at 60 | yes |

## 4. O₂ and water at the bed

Leaks into the box from `o2_budget.py` (step 2): 0.0138 mL/min of O₂ for a tight box, 0.0914 with the worst gap; the loop's own O-ring joints add 1.9e-05 by permeation. Once-through dilutes them in 86-110 L/min, so the bed sees the argon's own O₂ (2 ppm for 5.0) plus under 1 ppm. The loop's 2 L/min bleed holds 9-48 ppm; the controller opens the boost when O₂ passes its set point (100 ppm), and the trip stays at 1500 ppm. Water from the powder sets the loop's floor: 32-117 ppm without a dryer, against 4-5 once-through and the 5 ppm Al LPBF has been run at (Edison's review, desktop-lpbf/edison/ft-argon-loop-review/answer.md §2). Rows K and L include a 3A molecular-sieve column on the whole flow (G11k), which holds 2-3 ppm at a 1 ppm outlet, and a dew-point transmitter to show it (G11l): loop.py §4.

## 5. Recommendation

**First print: once-through, as drawn (rows A/B).** Nothing on this list should hold up the first print. Fit PR 397's nozzle and run it at its 110 L/min on the gas panel already bought. At that flow a build takes 20.4-20.8 std m³ with low flow between scans and 23.3-23.8 without it, more than the 19 std m³ of the two size-300 cylinders on the manifold (G2b). So keep a third full cylinder by the manifold, and pick a manifold with a valve on each pigtail, so an empty one can be swapped mid-build. Buy industrial or prepurified argon through BYU Purchasing rather than UHP at retail (the University of Utah's stockroom pays Airgas about $10/std m³ for industrial, UT-01). Don't cut the 4 mm slot (row D): it saves 1.8-2.0 std m³ a build, but its peak shear (0.107-0.110 Pa) leaves under 10 % to the 0.118 Pa lift threshold, and a slot cut 0.5 mm narrow (PR 397's tolerance study) crosses it. Fix the controller's count either way: today ftctl runs the full flow through every recoat (row A'), and fast_track.py's 15 std m³ assumes it doesn't. ftctl now has the switch (`Config.argon_low_between_scans`, row H), off until a bench test (an anemometer at the bed while ftctl switches) shows the sheet is back within `layer_settle_s` of each scan.

**Steady use: the recirculating loop (rows K/L).** It cuts a T3 build from 18.8-19.3 std m³ to 1.1-1.7, saving about $281-432 a build at the sourced prices, so $4,352-$10,655 of parts pay back in 11-38 builds. While the layers run it vents the 2 L/min bleed instead of 110 L/min. Those parts include a dryer and a dew-point transmitter (G11k, G11l): without them the loop holds 32-117 ppm of water, 6-23 times the 5 ppm Al LPBF has been run at, and AlSi10Mg is the alloy most prone to hydrogen porosity (Edison's review). Order the parts after the first print. Ask Becker for the gas-tight VASF first. If its price or lead time is poor, can a 24 V blower instead, proving the can with a $63 test blower before buying the Micronel. Before the first aluminum build in the loop, do a dust hazard analysis (NFPA 484/652), bond every joint, and write how the HEPA is changed without its catch meeting air. The once-through path stays as the purge, and as the fallback whenever the blower is off.

Not recommended: the 3 mm and 2 mm slots (over the lift threshold), one bar across the flow (no saving), and a liquid cylinder (cheaper only at two or more once-through builds a week, and pointless with the loop). The ejector and one bar along the flow save half or less of what the loop does.

