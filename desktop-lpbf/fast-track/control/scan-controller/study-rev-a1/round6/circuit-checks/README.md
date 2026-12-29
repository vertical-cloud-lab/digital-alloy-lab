# Round 6 circuit checks

Scan controller rev A1, round 6 (issue 551). Round 4's circuit checks (the repo's gate simulations, the gate
review's power-up cases and the solder-fault study) rerun on round 6's laser-gate circuit, one new supply study
(`cc_supply6.py`), and round 4's circuit under the same worst-case assumptions as a comparison line
(`cc_round4_same.py`). Board-level checks are in `../checks/` and are not part of this folder.

Every number is labeled simulated, calculated, data sheet or estimate. Nothing here was measured on a board. A
check that did not run is "not run"; it is never counted as a pass. The numbers are in `out/`; this file says how
they are made, what each file is, and what they assume.

Run on 2026-12-26 with ngspice 45.2, KiCad 9.0.8 (pcbnew), shapely 2.1.2, numpy 2.3.5 and Python 3.14, on a shared
4-core runner (2 to 4 ngspice processes at once).

## What round 6 changes in the gate circuit

| Part | Round 4 | Round 6 |
|---|---|---|
| U20 | 6N137S-TA1-L optocoupler, LED driven from GATE_FINAL | UCC5304DWVR isolated gate driver: IN = GATE_IN, VCCI = +3V3, VDD = +12V_L, OUT = GATE_ISO_OUT |
| R12 | 150 ohm, GATE_FINAL to U20's LED | 2.2 kohm, GATE_FINAL to GATE_IN |
| R39 | none | 10 kohm, GATE_IN to GND (with R12: the divider at U20's input) |
| R31 | 1 kohm pull-up of NGATE to +5V_L | 10 kohm, GATE_ISO_OUT to GATE_L |
| R33 | 10 kohm pull-up of ARM_L to +5V_L | 4.7 kohm, GATE_L to GND_L (with R31: the divider at U27's IN+) |
| Q2 | BSS138P, inverts NARM | removed |
| U27 | IN+ = ARM_L, IN- = NGATE | IN+ = GATE_L, IN- = NARM (OUT = IN+ AND NOT IN-) |
| C81, C82 | none | 100 nF at U20's VCCI and at its VDD |

U21, R13, R32, Q1, R34, R35, D11, U22 and PS2 are as in round 4. Calculated from the resistor values and the data
sheets' input resistances (200 kohm in U20's IN, 230 kohm in U27's IN+): GATE_IN = 0.81 x GATE_FINAL, GATE_L =
0.315 x U20's output.

## How to rebuild

Every deck runs from a scratch copy under `$CIRCUIT_CHECKS_SCRATCH/<name>`; nothing outside this folder's `out/`
is written. From this folder:

```
export CIRCUIT_CHECKS_SCRATCH=/tmp/r6c/cc
python3 -B circuit_checks.py .. --name round6 --workers 4 --extra "U20:7,D8:2;R31:2,U20:6"
python3 -B cc_round4_same.py --workers 4
python3 -B cc_scratch.py round4 ../../round4
python3 -B cc_boards.py round6 --against round4 --tracks GATE_L,GATE_ISO_OUT,GATE_IN
python3 -B cc_against.py
```

The first line runs the steps below in order. For this run they were started one at a time with the same
commands (the runner as a whole was only tried on its short steps); the times are from those runs.

| Step | Command | Time |
|---|---|---|
| setup | `cc_scratch.py round6 ..` | 4 s |
| boards | `cc_boards.py round6` | 2 s |
| gate | `cc_gate.py round6 gate` | 165 s (83 s the deck, 81 s the capacitance sweep, 2 s the arm path) |
| permit | `cc_gate.py round6 permit` | 182 s |
| analog | `cc_gate.py round6 analog` | 11 s |
| supply | `cc_supply.py round6 --workers 4` | see `out/supply_round6.json` (`run_time_s`) |
| supply6 | `cc_supply6.py round6 --workers 4` | see `out/supply6_round6.json` (`run_time_s_by_group`) |
| faults | `cc_faults.py round6 --workers 2 --pico --extra "U20:7,D8:2;R31:2,U20:6"` | 52 min with 2 processes |
| e9 | `cc_e9.py round6` | 23 s |
| levels | `cc_levels.py round6` | 23 s |
| table | `cc_table.py round6` | 2 s |

`supply6` must come before `faults`: three bridge verdicts are read from its group L. One group of the supply
study alone: `cc_supply6.py round6 --groups L --workers 4` (the JSON keeps the other groups).

The board changed while the fault decks were running (R12 moved by 0.25 mm; the netlist did not change). The decks
ran on the scratch copy of the earlier board file; the scratch copy was then rebuilt from the board as it is now
(sha256 462ec171...), the finished decks were carried over (`faults_partial.jsonl`, `faults_nominal.json`), the
supplementary sequence was rerun, and the list was assembled again from the new pad pairs. A rebuild from nothing
runs every deck on the current board.

## Files

| File | What it is |
|---|---|
| `circuit_checks.py` | the runner: the steps above, in order; `--extra` passes pad pairs to the fault list |
| `cc_scratch.py` | builds the scratch copy of the shared decks and rewrites it by exact-text substitution for the design's parts. For round 6 it adds the UCC5304 model (`U5304_SUB`), the two dividers and U27's new wiring to `gate.py`, `permit.py`, `analog.py`, `faults.py` and `numerics.py`. Every substitution is listed in `out/setup_<name>.json` |
| `cc_gate.py` | runs `gate.py`, `permit.py`, `analog.py` from the scratch copy; for round 6 also the arm path alone and the gate edges against the capacitance on GATE_L and GATE_IN |
| `cc_supply.py` | round 4's supply step. For a design with no Q2: `review/gate/supply.py`'s waveforms on `cc_supply6.py`'s deck (keys `by_u20_vdd_lockout`; there is no `by_threshold` and no `q2_margin` for this circuit) |
| `cc_supply6.py` | the round 6 supply study: ramps, stalls, dips and drop-outs of +3V3, +12V_L and +5V_L, each alone and together, armed and unarmed, with and without a request |
| `cc_round4_same.py` | round 4's gate circuit under the supply study's assumptions (a thinned set of the same waveforms) |
| `cc_faults.py` | the solder-fault study with the gate review's numerical check; takes three bridge verdicts from the supply study's group L and marks five kinds of fault latent by a calculated lost margin |
| `cc_boards.py` | bridge candidates from the board files; `--tracks` measures what copper runs near named nets |
| `cc_e9.py`, `cc_levels.py` | the Pico's request pad left as an input; levels with R13 or R12 bridged |
| `cc_table.py` | rev A, round 2 and the design side by side; the reasons for each fault verdict that differs from rev A |
| `cc_against.py` | round 6 against round 4, leaf by leaf, and the fault verdicts that differ |

| Output in `out/` | From |
|---|---|
| `setup_round6.json`, `setup_revA.json`, `setup_round2.json`, `setup_round4.json` | `cc_scratch.py` (and `cc_boards.py` for round 2) |
| `boards_round6.json` | `cc_boards.py` |
| `gate_round6.json`, `permit_round6.json`, `analog_round6.json` | `cc_gate.py` |
| `supply_round6.json` | `cc_supply.py` |
| `supply6_round6.json`, `supply6_round6.md` | `cc_supply6.py` (the `.md` is its table of counts, group by group) |
| `round4_same_assumptions.json` | `cc_round4_same.py` |
| `faults_round6.json` | `cc_faults.py` |
| `e9_round6.json`, `levels_round6.json` | `cc_e9.py`, `cc_levels.py` |
| `compare_round6.json`, `table_round6.csv`, `faults_compare_round6.csv` | `cc_table.py` |
| `against_round4_round6.json` | `cc_against.py` |
| `gate_revA.json`, `analog_revA.json`, `levels_revA.json`, `supply_revA.json` | rev A controls: see "Not run" |

## Data sheet numbers the models use

U20 (TI UCC5304): VCCI lockout on 2.55 / 2.7 / 2.85 V, off 2.35 / 2.5 / 2.65 V; VDD lockout on 5.0 / 5.5 / 5.9 V,
off 4.7 / 5.2 / 5.6 V; power-up hold 40 us typical, 59 us maximum (VCCI), 22 / 35 us (VDD); output follows the
input for less than 1 us after a supply falls; IN high 1.6 / 1.8 / 2.0 V, low 0.8 / 1.0 / 1.25 V; 200 kohm
pull-down in IN; delay 28 ns typical, 40 ns maximum; output 5 ohm high, 0.55 ohm low; unpowered output clamp
1.5 V typical, 2.1 V maximum at 200 mA. U27 (TI UCC27517): lockout on 3.70 / 4.20 / 4.65 V, off 3.45 / 3.9 /
4.35 V; input high 2.2 V typical, 2.4 V maximum; low 1.0 V minimum, 1.2 V typical; 230 kohm pull-down in IN+,
200 kohm pull-up to VDD in IN-; delay 13 ns typical, 23 ns maximum. U21 (Lite-On 6N137S-TA1-L): specified at 2.7
to 3.6 V and at 4.5 to 5.5 V only. 74LVC1G11 and 74LVC1G08: specified from 1.65 V.

## Assumptions that are not data sheet numbers

Each is on the unsafe side for "gate on" or "clamp lifted" unless it says otherwise.

- **Logic outputs with +3V3 below 1.65 V** (GATE_FINAL, ARM): at the +3V3 rail, whatever the request and the arm
  state are. A second set of runs has them at 0 V.
- **U21 with +5V_L outside its specified ranges**: its output conducts, whatever its LED does. A second set of
  runs has it open there.
- **Delays with no minimum** (U20's and U21's propagation delay, U20's power-up hold): zero.
- **U20's output while its output side is not enabled** (VDD under its lockout, the hold time, or no VDD): a
  stiff 2.1 V source behind 1 ohm, whatever VDD is. The data sheet promises "below 2.1 V" and gives one point,
  at 200 mA.
- **The clamp's slope above 200 mA**: in the runs that use the clamp alone (group L), 1.5 ohm above 1.8 V (2.1 V
  at 200 mA) or above 1.2 V (1.5 V at 200 mA). The slope is assumed; the data sheet gives no curve.
- **U27's rising input threshold**: as low as 1.0 V in the corners named "lowest". The data sheet gives 1.0 V as
  the falling threshold's minimum and no minimum for the rising one.
- **U20's IN thresholds with VCCI under its lockout**: the data sheet's numbers. Group U alone takes them as
  unspecified there (IN read as high above 1.2, 0.8 or 0.4 V, or at any level); it is a separate assumption and
  its counts are kept apart.
- **PS2** (group L, `cc_supply.py`): 12.4 V behind 20 ohm, sourcing only, as `review/gate/supply.py` has it:
  0.62 A into a short. The part's own short-circuit behavior is not in any model here.
- **U22**: `supply.py`'s 78L05: the input less a dropout of 1.0, 1.7 or 2.0 V, 5 V at most, 0.5 ohm, with C36
  (10 uF) and a 400 ohm load. It also pulls +5V_L down when its input collapses, which a real 78L05 may not do.
- **D8** (group L): the fault deck's green LED (is 4.5e-29, n 2.0, no series resistance), and a second case with
  10 ohm in series. The 10 ohm is an assumed number; the rail stops higher with it.
- **Capacitances**: GATE_L 10 pF (estimate for the track, two vias and U27's pin; the board has about 41 mm of GATE_L
  track and two vias, measured in pass 2; `cc_boards.py --tracks` gave about 45 mm), swept 5 to 20 pF in the gate timing; GATE_IN 5 pF (estimate),
  swept 2 to 10 pF; NARM 15 pF for U21 and 35 pF for Q1's gate and the track (the decks' numbers).
- **Sources and loads**: 25 ohm for U57 and U11; at the laser input 470 pF of cable and an LED with 1.5 kohm
  (`gate.py`'s estimates).
- **U20's paired pins** (2 and 3 VCCI, 5 and 6 VSS): taken as joined inside the package in the fault list.
- **Q2 in `cc_round4_same.py`**: a switch at its threshold (2 ohm on), 0.71 V or 1.68 V.

## Reasoned or calculated, not simulated

- U27 pins 4-5 bridged: latent by reasoning (the deck oscillates and does not finish; simulated in no round).
- U20's supply pins open (2, 3, 4, 5, 6, 8): estimates, with their reasons in the fault list.
- R39 open, R12 bridged, R33 open, R31 bridged, R32 open: the fault deck shows a working gate (its supplies are
  ideal sources); they are listed latent because a margin is lost, and that margin is calculated. Each row keeps
  the deck's own class (`simulated_class`).
- U20 pins 7-8 bridged: the verdict is simulated with the supply model; the condition under which it would fail
  (how steep the clamp would have to be above 200 mA) is calculated.
- Where the extra gate delay comes from (the input divider, the divider at U27, U20 against the optocoupler):
  calculated from the simulated sweeps.
- Crosstalk onto GATE_L: the distances are measured from the board (`cc_boards.py --tracks`); the coupled level
  is calculated. No field or coupled-line simulation was run.

## Not run, not modeled

- U20's minimum pulse width (10 ns typical, 20 ns maximum), its pulse-width distortion (5.5 ns), its common-mode
  transient immunity and its supply currents are not in the model.
- PS2's real current limit, U22's real behavior with its input below its output, D8's real curve at 0.3 to 0.5 A
  and what happens after a part overheats in a bridge case.
- The analog output (AOUT) is not in the supply study's deck: the clamp is read off as NARM against Q1's
  threshold range (1.0 to 2.5 V).
- Group L's bridge runs oscillate when a request is present; a rerun with finer steps that does not finish in
  60 s leaves the earlier pass standing, and the state check's count is reported as it is.
- The fault deck's supplies are ideal sources and LED_LASER is not one of its nets.
- Rev A controls (`gate_revA.json`, `analog_revA.json`, `levels_revA.json`, `supply_revA.json`): these are the
  files from before this folder's scripts were extended for round 6. `cc_scratch.py revA` and `cc_scratch.py
  round4` were rerun with the extended scripts and give setup files equal to round 4's; the control decks
  themselves were not rerun.
