# What each existing check can't see (item 4)

Every script and review this board relies on, what it checks, and what it can't see, with file and line. Paths are
relative to `desktop-lpbf/fast-track/control/scan-controller/`. A read-only helper read every check and cited the
lines. I re-read about 30 of the cited lines, chosen across all areas, and every one held.

**The short answer.** Every check we run looks at connections (the netlist), at spacing (DRC, assembly), or at one
part on its own pads (CPL, footprints). The simulations use ideal supplies on one ground node, and none of them
contains the buck. Nothing compared two parts' positions, so a capacitor on the right net at the wrong end of the
board passed everything. The three hand-run tools that did see C4 and C5 sit outside the order gate:
`review/layout/rail_path.py`, `review/best-practices/power_net.py` and this review's `passives.py`.

## The gaps that matter, and what closes them

| # | Gap | What it hid on this board | Closed by | Status |
|---|---|---|---|---|
| 1 | No check relates a part to what it serves. `gen_pcb.py` measures nothing after placing (`kicad/gen_pcb.py:716-729`), anchors to unfitted parts (`:177`, `:189`) and widens its search to 200 mm without a word (`:247`) | Finding No. 1, and the 38 passives beyond their limit in [`PASSIVES.md`](PASSIVES.md) | [`scripts/placement_check.py`](scripts/placement_check.py) with [`rules/scan-controller.json`](rules/scan-controller.json): fails rev A and round 2 on No. 1 only, passes the corrected placement. [`placer_fix/`](placer_fix/): the generator no longer makes the mistake, and can run the gate itself | **closed** (new) |
| 2 | No simulation contains the buck or any copper. Supplies are ideal sources, and every ground is node 0 (`sim/spice/faults.py:91-92`, `gate.py:84`, `analog.py:59`). `isosupply.py:124-125` feeds "+5V from the LM5164" from an ideal ramp; `input24.py:79-82` models the LM5164 as a constant-power load | The 5 V ripple at L1 (3 mV ideal, about 50 mV as routed); any dip or bounce on a rail | [`scripts/sim_buck.py`](scripts/sim_buck.py) and [`sim_buck_ngspice.py`](scripts/sim_buck_ngspice.py): the buck as routed. [`sim/`](sim/SIM.md): the other rails, the gate path, the 0-10 V path, the resets and the long logic lines with routed copper (item 3). Nothing in the copper makes the board fail | **closed** |
| 3 | Bring-up never measures +5V. `bring-up/CHECKLIST.md` notes only the 24 V current (`:37`). The only +5V test point, TP2, sits beside C4 and C5 at the quiet end, 137 mm from L1. The layout review notes it "will look clean" (`study-rev-a1/review/layout/REPORT.md:40`) | No. 1's effect on the built rev A boards | A bring-up step, below. [`placer_fix/design.patch`](placer_fix/design.patch) puts TP2 beside L1 on the next layout | **proposed** (CHECKLIST.md is outside this folder) |
| 4 | The signal-integrity and field models leave out supply nets and assume unbroken planes. `sim/si/crosstalk.py:58-59, 214` drops any pair with a supply or ground net, and any run under 2 mm. Planes are infinite (`crosstalk.py:33`; `fieldsolve2d.py:333-336`). `ringing.py:38` returns every line through an ideal node 0. `fields/interference.py:339-343` assumes "every layer carries its domain's ground pour" | 58 stretches of track of 1.2 mm or more over a gap in the plane under them (worst: `WD_HB`, 28 mm); the XY lines' real return path | [`scripts/ds_check.py`](scripts/ds_check.py), the plane-gap row (it runs on any board). [`sim/`](sim/SIM.md) bounds the XY lines with the B.Cu pour missing under the whole run. The worst run, `WD_HB` (28 mm), checked a second way: layer 2's ground is solid under it, and `sim/si/crosstalk.py`'s broadside geometry already has layer 2 as the only plane (0.13 V against 0.8 V) | **measured**, rated later; not a gate |
| 5 | The decoupling checks look only at IC supply pins, and take the nearest capacitor anywhere on the board. `review/best-practices/scripts/check_layout.py:44` checks U, PS and A1 pins only, so L1 is never tested. `check_rest.py:73` lists the buck's pad gaps without C4 or C5, so PW8 passed | No. 1 (PW9 was found by hand) | `placement_check.py`'s generic `inductor_has_capacitor` and `capacitor_serves_something` rules, and `decouple` rules that name the capacitor meant for each pin | **closed** (new) |
| 6 | Every CPL and footprint check measures a part only against its own pads (`kicad/assembly_checks.py:843, 862`; `check_cpl_landing.py:2`; `jlc_footprint_check.py:793`), and unfitted parts are dropped from the BOM and CPL (`kicad/export.py:123`). So "placed beside an unfitted part" can't show anywhere | C4, C5, R16, R17 and C30, all placed beside unfitted parts | `capacitor_serves_something` names the unfitted neighbor ("it sits 1.2 mm from U2.3, which is not fitted"); placer fix item 1 | **closed** (new) |
| 7 | The placement can't be regenerated. `gen_pcb.py` breaks ties by iterating a Python `set` (`:173`, `:185`), whose order changes from run to run | Found while testing the placer fix: 10 parts move between two runs | Placer fix item 4 (sorted) | **closed** (new) |
| 8 | The DRC that gates the order is thin. `assembly_checks.py:370` counts errors only. `export.py`'s `drc()` only prints (`:61-74`). Round 2's recorded check says DRC "could not run" (`study-rev-a1/round2/checks/SUMMARY.md:7`; its README says it was run separately). `review/layout/scripts/check_board.sh:26-35` ends every step with `\|\| true` | Nothing in placement. It is the layout and order-files review's ground, and they have an order-gate patch | not here | left to the layout review |
| 9 | `kicad/jlc_parts.py` checks values and ratings for resistors and capacitors only (`:271`, `:279`). L1 gets a package match only (`:125`) | L1's saturation current (1.65 A) is only 10% above the LM5164's typical current limit (1.5 A) and below its maximum (1.75 A). TI asks for "well above" ([`DATASHEETS.md`](DATASHEETS.md), LM5164 rows) | the data-sheet table | **measured**, rated later |

**The bring-up step for gap 3.** On rev A, scope the 5 V rail at L1 pad 2 or at D3's anode, with the probe's ground
spring on C3's or TP3's ground, 20 MHz bandwidth limit off. Expect about 50 mV of ripple plus edge spikes, not the few
millivolts TP2 will show. The section D list of things no step finds (`bring-up/CHECKLIST.md:61-63`) should add
"output capacitors far from the inductor".

## Every check

### `kicad/`

| Check | What it checks | What it can't see |
|---|---|---|
| `gen_pcb.py` (its own checks) | Builds the board from `design.py`: places, routes (Freerouting), fills zones. It aborts only if no rotation fits | Anchors to unfitted parts and treats L, D, F and TP as passives that can't be anchors (`:161`, `:177`, `:189`). Widens the search window 10 → 25 → 200 mm silently (`:247`). Unplaced parts are only printed (`:537`). Measures no distance after placing (`:716-729`). `check_domains()` (`:709`) is defined but never called. Footprint-library DRC findings are set to ignore (`:370-371`). Tie order changes from run to run (`:173`, `:185`) |
| `check_netlist.py` | The schematic netlist matches `design.py`: every pin, value, footprint | Never opens the board; topology only. A 173 mm route and a 1 mm route look the same |
| `scan-controller.kicad_dru` | One custom rule: via hole at least 0.1 mm from an SMD pad | Everything else is KiCad's default clearance and width. No "capacitor near pin" rule exists in DRC at all |
| `export.py` (the order gate) | Runs `assembly_checks.run_all` (`:281`) and refuses to write order files on any unoverridden fail (`:289-298`) | Its own `drc()` only prints (`:61-74`). `warn` results pass. Unfitted parts are dropped (`:123`). `board_spec.json`, the simulations' board input, holds only track and via counts (`:241-242`) |
| `assembly_checks.py` | 11 manufacturing checks: DRC, via in pad, BOM/LCSC, CPL landing, JLC bodies, paste, mask, through-hole spacing, edge, fiducials, silkscreen | Nothing electrical. DRC counts errors only (`:370`). Each part is checked against its own pads (`:843`, `:862`) |
| `check_cpl_gerbers.py`, `check_cpl_landing.py`, `jlc_footprint_check.py` | JLC places each part on its own pads; bodies don't collide | "Pad apertures only, no vias or tracks" (`check_cpl_gerbers.py:6-8`). Compares only with "the nearest KiCad pad of that part" (`check_cpl_landing.py:2`). They prove JLC will put a part where KiCad drew it, never that KiCad drew it in the right place |
| `jlc_parts.py`, `jlc_assembled.py` | LCSC choice, stock, price; R and C values, tolerance, voltage, dielectric | Reads `design.py`, never the board. Inductor ratings unchecked (`:125`); capacitor DC-bias loss is only a note |

### `sim/spice/`

| Check | What it checks | What it can't see |
|---|---|---|
| `gate.py`, `permit.py`, `analog.py` | Watchdogs, permits, the 0-10 V output | Ideal supplies (`gate.py:84`, `analog.py:59`); GND_L tied to node 0; the 78L05 is a formula (`analog.py:67`) |
| `faults.py`, `faults_board.py`, `FAULTS.md` | Single solder faults in the gate chain | GND, GND_L and 0V_F are one node (`faults.py:91-92`). Rails are ideal sources behind 50 mΩ and 0.2 Ω (`:215-216`), so a lost decoupling capacitor "is not simulated" (`:599-600`). No noise or supply ripple (`FAULTS.md:88`) |
| `isosupply.py` | PS1, PS2 and their regulators | +5V is an ideal ramp behind 10 mΩ and 4.7 µF (`:124-125`) |
| `input24.py` | 24 V surge and hot-plug | The LM5164 is a constant-power load (`:79-82`). The only copper is an estimated 5 nH, and C2 and C3 are lumped as one 3.6 µF, though C2 sits about 39 mm from U1 (`:78`) |
| `rs422.py` | The XY2-100 link and its cable | Drivers are ideal sources behind 20 Ω (`:14`), everything returns through node 0, no board trace |
| Buck | — | Not in any deck: no `.cir` mentions LM5164, BUCK_SW, L1, C4 or C5 |

### `sim/si/`, `sim/thermal/`, `sim/fields/`

| Check | What it checks | What it can't see |
|---|---|---|
| `si/crosstalk.py` | Crosstalk on coupled runs (field solve, then ngspice) | Drops pairs with a supply or ground net, and runs under 2 mm (`:58-59`, `:214`). Infinite planes (`:33`). Unlisted nets, BUCK_SW among them, are modeled as 3.3 V logic aggressors |
| `si/ringing.py` | Reflections on 8 named lines, the XY lines among them (`:29-31`) | Lossless lines returning through an ideal node 0 (`:38`); estimated driver resistance and edges (`:26-27`); all loads lumped at the far end |
| `si/routed_geometry.py`, `extract_board.py`, `fieldsolve2d.py`, `pairs.py`, `rs422_routed.py`, `validate.py` | Barrier widths, plane coverage, RS-422 legs, pair impedance | Plane coverage is measured, but no solver uses it. Planes are full rectangles in the solver (`fieldsolve2d.py:333-336`). `pairs.py` solves the nominal pair, not the routed one. `validate.py` tests the solver, not the board |
| `si/barrier.py` | Common-mode current across the barriers | Each side's four layers are one conductor (`:76`) |
| `thermal/power_model.py`, `board_thermal.py` | Per-part losses; 2D conduction over the board | Buck loss goes to U1 and L1 only (`power_model.py:119-125`); no capacitor ESR or track I²R. Copper is a fraction that ignores nets (`board_thermal.py:284-288`) |
| `fields/interference.py`, `neighbors.py` | Magnetic and electric pickup from the machine's cables and supplies | A fixed list of signal victims, no supply net. Loop area is track length × 0.25 mm, because every layer is assumed to have its pour (`interference.py:339-343`; `neighbors.py:111`). No on-board source such as the buck |

### Bring-up and round 2

| Check | What it checks | What it can't see |
|---|---|---|
| `bring-up/CHECKLIST.md` | Joint inspection, unpowered meter tests, powered gate-chain tests | Never measures +5V or any ripple (`:37`). Its scope ground is TP3, 6 mm from L1, but it never probes the rail itself. Section D lists what it can't find, decoupling opens included (`:61-63`) |
| `study-rev-a1/round2/checks/` | `assembly_checks.py` on round 2 | DRC "could not run" in this record (`SUMMARY.md:7`) |
| `study-rev-a1/round2/round2_layout.py` | Terminal holes, Pico test-pad paste, title | Moves no parts, so C4 and C5 keep rev A's positions |

### The other four reviews on this pull request

| Review | What it checks | What it can't see |
|---|---|---|
| `review/layout/` | Found C4 and C5 (`REPORT.md:40`) with `rail_path.py` and `buck/buck_rail.py` | `check_board.sh` has no rail or placement step and lets every failure through (`:26-35`). `layout_review.py` measures each capacitor pad to the nearest via on its own net, not to the part it serves. `buck_rail.py` returns every capacitor to an ideal node 0 and feeds it from an ideal 24 V source |
| `review/best-practices/` | 301-item checklist; PW9 fails C4 and C5 (found by hand with `power_net.py`) | The scripted decoupling check skips inductors (`check_layout.py:44`); the buck pad list leaves out C4 and C5 (`check_rest.py:73`), so PW8 passes |
| `review/gate/` | Round 3 gate faults, fault combinations, supply cases | Built on `faults.py`'s decks: one ground node, ideal rails |
| `review/installed/` | Enclosure fit, thermal, noise, environment | `noise/false_gate.py` uses ideal 12 V and 5 V sources. `hotplug.py` uses a stiff supply. The thermal model inherits `sim/thermal`'s limits |
| CI | — | No workflow runs any of these. Every check is run by hand |

### This review's own blind spots

| Check | What it can't see |
|---|---|
| `placement_check.py` | Levels are today's ratings, so on its own a later-rated part can move far away in the next revision without failing it (C3, C22, D20 moved 35 mm and U30 unfitted all pass): run it with `--baseline` (`out/ratchet_test.md`). Only what the rules file and the five generic rules describe. A part with no rule (the coverage check lists these) is judged only by the generic rules. Copper lengths ignore pours: a pad joined through a plane counts only the tracks and vias to it. `--unrouted` estimates copper as 1.25 × the straight line |
| `ds_check.py`, `passives.py` | Built on the same measurements. 41 parts are listed, not judged (pull-ups, LED resistors), the PWR LED among them: it sits at the quiet end with TP2 |
| `sim_buck.py` | The nanosecond spikes at each switching edge (it gives 0.3-1.9 V at L1's pad but can't size them); the IC's internal delays and light-load mode |
| `sim/` (item 3) | Ground-plane inductance: plane spans count as zero, so the routed dips are a lower bound on the ground side. Pad output impedance and edge rates are estimates (the RP2350 data sheet gives none). No ESD clamps and lossless lines, so overshoot is an upper bound. TI's OPA197 model would not converge in the full circuit, so the 0-10 V loop uses the two-pole model. The laser's input (2 kΩ ∥ 20 pF) is a guess |
| `reroute_moves.py` | Clearances and widths are the layout review's router model (0.15 mm plus a margin, 0.6 mm to the 24 V entry nets, 0.4 mm tracks), not the board's net classes read back, so KiCad DRC afterwards is the check (done: as round 2b). It trims only near the moved parts and only their signal nets. A plane net's pad gets one via, and the refill does the rest. It doesn't judge current, thermal relief or how a person would have drawn the route: look at the picture |
| `reach_check.py` | Only keep-outs that forbid tracks on every copper layer split the board, and existing copper is ignored. So "reachable" means only that no such keep-out is in the way, not that a route fits |
| `keepout_probe.py` | Only the crossing it is given: it shows that path is refused, not that no other path exists (that is `reach_check.py`'s question) |
