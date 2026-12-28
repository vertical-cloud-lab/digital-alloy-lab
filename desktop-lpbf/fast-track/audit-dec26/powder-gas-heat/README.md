# FT-1 audit, Dec 26 round, 4 of 8: powder, gas and heat

Independent audit for [issue 663](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/663), planned from
issue 658. Report only: no design file, order or other PR is changed. This folder holds the findings and the checks
written for them.

**Status: in progress (started 2026-12-28 22:18 UTC).** The findings are added as each piece is finished.

## Findings so far (cold; 2026-12-28 22:55 UTC)

Written before any earlier review was opened. Ratings may move as the second checks come in; the full list, with
place, evidence, fix, owner and date for each, replaces this section when the audit is finished.

| # | Rating (provisional) | Finding | How it is known |
|---|---|---|---|
| H-1 | should-fix | **The heated plates have one thermocouple hole, but the wiring gives the plate two thermocouples** (TC-P for the PID and TC-L for the CN708 limit). With one hole the limit either shares the PID's sensor or has nowhere to sit, so a sensor that slips out of its hole blinds the control and the limit together. | measured on the files, three ways: `cad/ft_model.py` `T3["hp_tc"]` is one hole (PR 294, 499a3a4, and unchanged on PRs 500, 504, 506, 517, 562); the shop program `fab/gcode/MK-25_A.ngc` on PR 504 (cf54bf0) has "Drill 1 x 2.00"; PR 506 (2837a3a) `wiring/make_wiring.py:346` runs TC-L "plate TC (limit) straight to the CN708" on its own pair |
| G-1 | should-fix | **A three-bar (T3) build takes about 22-25 std m³ of argon as the machine will run it, 2.5-2.9 usable cylinders, not "about 15 std m³, 1.6 cylinders".** The repo's count drops the flow to 2 L/min whenever the laser is off (the supervisor's switch for that is off by default), has no heat-up row, uses the 40 mm/s recoat of a stage that was not bought (the used X-LSM150A tops out at 26 mm/s by Zaber's page) and counts a cylinder at its nameplate. FT-1 is allowed one cylinder for now, so a build needs two changes, with nothing that detects the supply running out. | calculated: [`checks/argon_per_build.py`](checks/argon_per_build.py); supervisor defaults read in PR 510 (bda5bdc) `control/ftctl/config.py:571` and `faults.py:137` (GAS_FLOW_LOST is "recirculating loop only") |
| G-2 | should-fix (may rise) | **The door-top purge vent ends in the room and is a hand valve with no switch and no step in the operating procedure.** Left open on the Ø40 bed, the box sits at about 3.5 mbar, under the exhaust check valve's 6.9 mbar crack: all of the process gas, with its fume, leaves through the vent into the room and none through the HEPA. On the T3 bed about half does. | calculated: [`checks/vent_left_open.py`](checks/vent_left_open.py); the vent in PR 506 (2837a3a) `wiring/GAS.md` section 4; no mention of the vent or diffuser valves in PR 505 (59cf1d8) `procedures/06a-operating-sop.md` |
| G-3 | should-fix | **The oxygen analyzer's sample point is given three ways, and none of them sees the box through the whole sequence.** `cad/vendor/gas-vacuum/FLOW.md:9` taps the exhaust check valve, which stays shut while the box purges through the open vent; `wiring/GAS.md:171` puts the tee between the vent's ball valve and its stub, which is cut off from the box whenever the vent is shut; README section 3.1 lists a sample line of its own. The sample pump (G8) and the percent sensor (G6) are both `later`. | measured on the files (PR 294 499a3a4, PR 506 2837a3a); the analyzer's own flow and pressure needs are being read from its manual |
| G-4 | should-fix | **No branch's supervisor can run the machine that is being bought.** PR 510 has the bought stages (`now_set()`: screw piston, X-LSM150A) but needs the percent sensor that waits in `later`; PR 562 runs without that sensor (`Gas.pct_fitted`) but has neither `now_set()` nor the stages; PR 556 has the scan driver and neither. All three left 169c14b and each rewrites `supervisor.py` and `config.py`. | measured on the files (bda5bdc, 85ab455, 6b4855a; `git merge-base`) |
| G-5 | should-fix (test, no purchase) | **The cross-flow sits inside the powder's pick-up band, and nothing in commissioning runs the gas over a spread layer before the first build.** The two thresholds the README quotes for 63 µm AlSi10Mg (0.053 Pa in section 3.4, 0.118 Pa in FT-1T3) are the two ends of one formula's cohesion range; the T3 report only counts the plate area over the top one. A flat-plate estimate puts 0.04-0.11 Pa on the whole plate. | calculated: [`checks/crossflow_pickup.py`](checks/crossflow_pickup.py); `analysis/out/cfd/ft1t3.md` (499a3a4) |
| T-1 | later | **Build time with the bought recoater:** 26 mm/s both ways makes a T3 layer about 46 s without a dwell, so 4.7 h for 11 mm, not 4.1 h. The dwell-limited cases (5.5-11.0 h) do not move. | calculated (`checks/argon_per_build.py`); Zaber's X-LSM150A page (26 mm/s, 25 N continuous, 0-50 °C, no encoder) |

Checked and found sound so far: the T3 bed's heat balance (my own flat-plate and gap estimates land within 15 % of
the repo's 23 W off the plate top and 2.0 W/K across the 0.1 mm gap), the heat capacities (404 and 616 J/K), the
energy per layer (8.3-8.4 kJ), the 600 W supply for eight cartridges, and the single limit thermocouple's ability to
catch either zone's SSR failing shorted (the plate follows the block within a few kelvin).

## Scope

The hopper (PR 511), recoater, dose, spreading, bed heating, time per build, argon use against the cylinders EHS
allows, purge time to the oxygen target, cross-flow velocity against powder pick-up, oxygen sensing, filters, soot and
depowdering.

## What was read, and at which commit

Every branch head matched the commit named in the hand-off when this run fetched it (2026-12-28 22:19 UTC):

| PR | Topic | Head |
|---|---|---|
| 294 | the design (`claude/desktop-lpbf-fast-track`) | 499a3a4 |
| 498 | fasteners | fe653cc |
| 500 | power and safety | 7fdcf98 |
| 504 | shop programs | cf54bf0 |
| 505 | procedures | 59cf1d8 |
| 506 | wiring and gas | 2837a3a |
| 508 | commissioning marks | c7437d4 |
| 510 | firmware and supervisor | bda5bdc |
| 511 | hopper | cc3a034 |
| 517 | gas monitoring and powder | 4395741 |
| 556 | firmware and supervisor | 6b4855a |
| 562 | build modules | 85ab455 |
| 649 | bring-up | 24ce205 |
| 653 | scan controller (`study/scan-controller-rev-a1`) | 43c39a4 |

## Method

1. Cold first: the findings in this folder were written before the earlier reviews were opened
   (`shop/rubber-duck-dec18.md`, `assumptions-audit/` on PR 561, `ablation/` on PR 564, `study-rev-a1/review/system/`
   on PR 653). The comparison with them is a separate section, added afterwards.
2. Own checks: the scripts in [`checks/`](checks/) are written for this audit and do not import the repo's scripts.
3. Each must-fix and should-fix is confirmed a second, independent way, and the report says how.
