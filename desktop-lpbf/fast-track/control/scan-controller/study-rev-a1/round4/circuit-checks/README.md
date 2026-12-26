# Round 4 circuit checks

Scan controller rev A1, round 4 (issue 551, PR 653). The repo's gate simulations, the gate review's power-up
cases and the solder-fault study, rerun on round 4's circuit and set beside rev A (the ordered board) and
round 2. Board-level checks are in `../checks/` and are not part of this folder.

Every number is labeled simulated, model, calculated or data sheet. Nothing here was measured on a board.
A check that did not run is listed under "Not run"; it is never counted as a pass.

Run on 2026-12-25 with ngspice 45.2, KiCad 9.0.8 (pcbnew), shapely 2.1.2 and Python 3.14, on 3 cores of a
shared 4-core runner.

## What round 4 changes in the circuit

Six parts differ from rev A in value or connection (`out/setup_round4.json`); 118 others differ in part
number only (U50's other reel is one of them).

| Part | Rev A | Round 4 |
|---|---|---|
| Q2 | 2N7002 | BSS138P |
| U20, U21 | Everlight 6N137S | Lite-On 6N137S-TA1-L |
| R8, R9 | 100 k | 4.7 k |
| C79 | none | 10 nF footprint, GATE_OUT to GND_L, not fitted |

## Result

- No number became worse in a way that adds a hazard. Three things are worse on paper; see "What got worse".
- Power-up and supply drop-out: 0 of 6,210 runs put the gate above 2 V without a request (rev A: 58 of 1,035
  at the 2N7002's 2.5 V maximum). Simulated, **on one assumption the data sheet does not back** (adversarial
  pass 2, finding B1; see "Power-up and supply drop-out" below): that a dark optocoupler's output stays off at
  any supply.
- Fault list: 426 faults, 292 of 293 decks run. The 293rd is the U27 pins 5-4 bridge, which the study rates by
  estimate in rev A too. Every fault rev A has keeps its class and worst case, except R13 pins 1-2.
- Pico pins 10-11 bridged: unchanged by R8 at 4.7 k.

## Which inputs each column used

| Column | Design and board | What was run here | What is taken from committed results |
|---|---|---|---|
| Rev A | `kicad/design.py`, `kicad/scan-controller.kicad_pcb` | `gate.py` (equals the committed `gate.json` to every digit); `analog.py` (0 of 20 cases differ); `supply.py` at 2.5 V (58 of 1,035, as committed); the no-fault deck, the supplementary sequence and 5 fault decks (6 faults, all agree) | `permit.json`; `review/gate/out/supply.json` for the other thresholds; `faults.json` with the three verdicts corrected in `review/gate/out/numerics_rev_a.json` |
| Round 2 | rev A's `design.py`, `round2/round2.kicad_pcb` | bridge candidates read from the board | everything else is rev A's: same circuit, and the same 157 pad pairs with the same nets and gaps. Only the via-in-pad flag differs (0 pads against 111); it orders runs and is in no netlist. |
| Round 4 | `round4/design.py`, `round4/scan-controller.kicad_pcb`, copied 12:25:44 UTC (sha256 `bce13a5c…`, `97bbe819…`) | everything below | nothing |

Both round 4 files were rewritten by other work while the decks ran: `design.py` gained a
`RESET_INPUT = False` switch, and the board was rebuilt at 12:56. A scratch copy from the files at 12:57 UTC
(sha256 `982596c9…`, `79146654…`) has the same part list, the same substituted text and the same 158 pad pairs
with no gap or net changed (`out/boards_round4.json`, key `round4_against_r4now`). `out/compare_round4.json`
holds the hashes.

## Circuit decks

All simulated. The Round 2 column is "as rev A" in every row.

| Simulation | Number | Rev A | Round 4 | Change |
|---|---|---|---|---|
| gate.py | Gate on / off delay, typical parts | 95.0 / 96.9 ns | 95.0 / 96.9 ns | same |
| gate.py | Gate on / off delay, slowest parts, optocoupler at 75 ns | 142.0 / 144.0 ns | 142.0 / 144.0 ns | same |
| gate.py, extra corner | The same, optocoupler at its limit over -40 to 85 °C | 142.0 / 144.0 ns (Everlight: 75 ns) | 167.0 / 168.9 ns (Lite-On: 100 ns) | worse (1) |
| gate.py | Pulse width change, slowest parts | 2.0 ns | 2.0 ns | same |
| gate.py | Gate level at the laser input | 11.22 V | 11.22 V | same |
| gate.py | Frames stop: gate low after the last SYNC edge, shortest / typical / longest | 27.060 / 32.107 / 37.598 µs | 27.060 / 32.107 / 37.598 µs | same |
| gate.py, extra corner | Longest, optocoupler at 100 ns | 37.598 µs | 37.623 µs | worse (1) |
| gate.py | SYNC_OK low to gate low, slowest parts | 231.3 ns | 231.3 ns (256.3 ns at 100 ns) | worse at the extra corner (1) |
| gate.py | Heartbeat stops: gate low after the last edge, shortest / typical / longest | 3.335 / 4.988 / 6.094 ms | 3.335 / 4.988 / 6.094 ms | same |
| gate.py | Logic-side power-up, GATE_REQ stuck high: gate before the firmware runs | 0.0 V | 0.0 V | same |
| gate.py | Gate on after the first SYNC and heartbeat edges | 0.132 µs | 0.125 µs | 7 ns sooner |
| gate.py | Laser-side power-up, logic side off: gate maximum | 0.0 V | 0.0 V | same |
| gate.py, arm path alone | ARM high to gate on, typical / slowest | 127.3 / 172.0 ns | 120.3 / 165.4 ns | better |
| gate.py, arm path alone | SYNC_OK low to gate off through U21 and Q2, typical / slowest | 199.4 / 263.3 ns | 187.2 / 238.5 ns | better |
| gate.py, arm path alone | NARM and ARM_L while armed | 0.098 V, 4.762 V | 0.098 V, 4.762 V | same |
| gate.py, arm path alone | ARM_L disarmed, typical / slowest | 1.3 / 3.8 mV | 0.5 / 1.0 mV | better |
| permit.py | 21 summary numbers | committed run | all 21 equal | same |
| analog.py | 20 cases | equals the committed run | 14 equal; 6 arm-drop times move by 13 ns or less on 1.7 to 4.4 µs | same within 13 ns |
| supply.py | Runs with the gate above 2 V and no request, of 1,035 per Q2 threshold, R33 10 k | 2N7002: 58 at 2.5 V; 0 at 1.0, 1.6, 2.0 V | BSS138P: 0 at each of 0.71, 0.9, 1.2, 1.5, 1.57, 1.68 V | better |
| q2_margin.py | +5V_L lost alone: U27 IN+ threshold at or below which the gate can come on | at any value up to 2.2 V (Q2 threshold up to 2.5 V) | 1.6 V or less, and only with Q2 at 1.68 V | better |
| cc_e9.py | GATE_REQ with the Pico pad left as an input (model) | 2.191 V with 100 k: reads high, hazard a for 71.4 µs | 0.0 V with 4.7 k | better |

Examples of the permit.py numbers, equal in both: input to gate low 260.3 ns maximum, T_max 75.25 to
133.58 ms, heartbeat stop to gate low 162.38 to 332.63 ms.

The arm-path rows are `gate.py`'s frames-stop deck with U20's LED fed from +3V3, so only ARM_L switches the gate.

## What got worse, and why

1. **Optocoupler delay over temperature.** Data sheets, 5 V tables: Lite-On gives 75 ns maximum at 25 °C and
   100 ns from -40 to 85 °C; Everlight gives 75 ns for -40 to 85 °C. So the new part may be 25 ns slower per
   edge over temperature. The deck gives both edges the same delay, so the pulse width does not change. The
   parts' own pulse-width distortion (Everlight 35 ns maximum; Lite-On 8 ns typical, no maximum given) is in
   neither design's deck.
2. **R13 pins 1-2 bridged (ARM to OPTO_A_A): "no effect" becomes "indeterminate", worst case still "no
   effect".** With R13 bridged, U11 drives U21's LED directly and ARM sits at the LED's forward voltage. The
   Lite-On LED model is fitted to 1.70 V maximum at 10 mA (rev A's deck: 1.86 V), so ARM sits at 1.871 V where
   rev A's sat at 2.013 V (simulated, `out/levels_*.json`). The study calls a logic net between 0.8 and 2.0 V
   indeterminate, and rev A's level was only 13 mV above that line. Reruns at both threshold limits: no effect
   at 0.81 V, fail-safe at 1.99 V. The rev A deck rerun through this runner gives "no effect", so the
   difference comes from the part.
3. **LED current with R13 or R12 bridged.** About 38 mA (calculated from the simulated level and the deck's
   LED model) against the Lite-On part's 20 mA absolute maximum (data sheet). Rev A: 34 mA against Everlight's
   50 mA. The study does not rate this. A weakened LED keeps the gate off or the board disarmed.

## Power-up and supply drop-out

`review/gate/supply.py`: 1,035 runs per Q2 threshold (ramps up and down, dips, stalls, +5V_L lost alone), no
request, R33 10 k.

- BSS138P thresholds at 250 µA (data sheet, as `part-checks/REPORT.md` section 3): 0.9 / 1.2 / 1.5 V at 25 °C,
  1.57 V at 0 °C, 1.68 V at -40 °C, 0.71 V at 85 °C.
- The deck's FET carries 250 µA at 0.059 V above the threshold given to it (calculated), so each run is on
  the unsafe side of the part it names.
- Result: 0 of 1,035 at each of the six thresholds, 0 failed, 0 left with an unexplained state change.
- `part-checks/q2_powerup.json` is confirmed: 58 of 1,035 at 2.5 V on rev A here as well, and 0 at every
  BSS138P threshold.

**What these runs assume (added after adversarial pass 2, finding B1).** The decks' optocoupler model
(`sim/spice/models.py`, `opto`) has no supply pin, and `cc_supply.py` never sets `supply.py`'s
`opto_low_below`, so a dark optocoupler's output is off at every supply. Lite-On specifies the 6N137S-TA1-L at
V_CC 2.7 to 3.6 V and 4.5 to 5.5 V only (data sheet, recommended operating conditions): what its output does with
the LED dark below 2.7 V, and **between 3.6 and 4.5 V**, is not promised, and every laser-side ramp crosses both
ranges. The gate review's line that the Lite-On part "moves the question down to 2.7 V" misses the second range.
Pass 2's circuit helper built its own quasi-static model (not these decks; 14 waveforms, 180 corners):

| Dark optocoupler outputs | Runs with the gate above 2 V (simulated) |
|---|---|
| off at any supply (the assumption above) | 0 of 2,520 |
| both conduct while +5V_L is under 2.7 V | 1,720 of 2,520; +5V_L lost alone: 12.4 V for up to 4.77 ms |
| both conduct only while +5V_L is between 3.6 and 4.5 V | 2,520 of 2,520; a stall there: 5.5 V for 20.8 ms |
| only U20 conducts under 2.7 V | 0 of 2,520 |
| only U21 conducts under 2.7 V | 255 of 2,520, all with U27's IN- threshold 0.4 V above its IN+ |

No simulation can settle which row the real part is in. The bench check in `../../ROUNDS.md` ("Before a laser
is connected to a round 4 board") does, on the first board, before any laser is connected. Rev A's Everlight part
was specified at 4.5 to 5.5 V only, so this was as open on rev A and round 2.

`q2_margin.py`'s case (+5V_L collapses alone, 0.5 ms time constant), extended down to lower U27 IN+ thresholds:

| U27 IN- above IN+ | IN+ 1.4 V | 1.6 V | 1.8 V | 2.0 V | 2.2 V | 2.4 V |
|---|---|---|---|---|---|---|
| 50 mV | none | none | none | none | none | none |
| 100 mV | 1.5 V | 1.68 V | 1.9 V | 2.1 V | none | none |
| 200 mV | 1.5 V | 1.68 V | 1.9 V | 2.1 V | 2.3 V | none |

Each cell is the lowest Q2 threshold tried that lets the gate come on (simulated; "none" = none up to 2.5 V).
The rows at 2.0 V and above match the committed rev A table. The gate comes on only when Q2's threshold is at
or above U27's IN+ rising threshold. U27's data sheet gives 2.2 V typical and 2.4 V maximum for that
threshold and no minimum. A BSS138P at its -40 °C limit (1.68 V) needs IN+ at 1.6 V or less, which is 0.6 V
below typical.

## Solder-fault list

`sim/spice/faults.py` with `numerics.attach(faults)`, on round 4's part list and board.

| | Rev A, committed | Rev A, numerical fix | Round 2 | Round 4 |
|---|---|---|---|---|
| Faults | 423 | 423 | as rev A | 426 |
| dangerous | 53 | 53 | | 53 |
| indeterminate | 29 | 29 | | 30 |
| degraded | 30 | 30 | | 30 |
| latent | 88 | 88 | | 88 |
| no effect | 85 | 85 | | 86 |
| fail-safe | 138 | 138 | | 139 |
| worst case dangerous | 62 | 63 | | 63 |
| worst case indeterminate | 3 | 3 | | 3 |
| worst case degraded | 32 | 33 | | 33 |
| worst case latent | 94 | 92 | | 92 |
| worst case no effect | 88 | 88 | | 90 |
| worst case fail-safe | 144 | 144 | | 145 |

- Of round 4's 426: 340 simulated (3 of them by the supplementary sequence) and 86 by the study's own
  estimates.
- No-fault deck: no hazard, on fraction 1.0, no unexplained state change.
- Differences from rev A with the fix: R13 pins 1-2 (above), and three new rows for C79.
- Ten decks showed a state change with no cause at their pins on the first pass, the same ten as rev A. Nine
  cleared with 1 ns steps.

The three bridges the gate review flagged:

| Bridge | Nets | Round 4 | Rev A with the fix |
|---|---|---|---|
| U53 pins 1-2 | DWELL_WIN, NFAULT | indeterminate, worst case dangerous (c 80.0 µs, e 25.5 µs in the 0.81 V rerun, which rated fail-safe before fine steps) | the same |
| U11 pins 1-2 | SYNC_OK, HB_OK | indeterminate, worst case degraded (d 111.7 µs in the 0.81 V rerun) | the same |
| U54 pins 1-2 | GATE_DRV, NDWELL | indeterminate, worst case fail-safe, unsettled: "U52 timer missed a trigger edge" stays after six tries (22, 1 and 22 events in the three runs) | the same counts |

C79's pads (gaps measured with pcbnew from the board, copper to copper, every pad on the board):

| Bridge | Gap | What it does |
|---|---|---|
| C79 pad 1 to pad 2 | 0.65 mm | GATE_OUT shorted to GND_L: the gate cannot come on. Fail-safe (simulated). Same netlist as the R35 and D11 bridges rev A already lists. |
| C79 pad 1 to TP44 or R35 pad 1 | 0.952 mm, 1.175 mm | same net (GATE_OUT): nothing |
| C79 pad 1 to R35 pad 2 | 2.037 mm | GATE_OUT to GND_L again: fail-safe |
| C79 pad 2 to R35 pad 1 or TP44 | 1.219 mm, 1.670 mm | GATE_OUT to GND_L again: fail-safe |
| C79 pad 2 to R35 pad 2 | 1.194 mm | same net (GND_L): nothing |
| Open joint on either pad | | not fitted, so no joint: no effect (estimate) |

The nearest pad of any third net is TP43 (AOUT), 6.9 mm from pad 1. If C79 is ever fitted, 10 nF behind
R34's 100 Ω is a 1 µs time constant (calculated) and the gate edge numbers above no longer hold.

## Pico pins 10 and 11 bridged (XY_STATUS onto GATE_REQ)

The corner flagged in commit f08fe1d2, on round 4's deck: status line toggling from 50 Ω, the Pico holding
GATE_REQ low. Simulated; the level calculated as 3.3 V × (R_pad ∥ R8) / (R_pad ∥ R8 + 50 Ω) agrees to 1 mV.

| Pico pad, low side | R8 4.7 k | R8 100 k |
|---|---|---|
| 4 mA limit, 125 Ω | 2.339 V; hazards a, c, e (a 356.3 µs) | 2.356 V; a, c, e (a 356.2 µs) |
| 4 mA typical, 30 Ω | 1.232 V; none in the deck | 1.237 V; none |
| 12 mA limit, 42 Ω | 1.499 V; none at the deck's 1.5 V threshold, with 336 unexplained state changes left; hazard a 350.4 µs with inputs at 0.81 V | 1.506 V; hazard a 350.5 µs; a 350.4 µs with inputs at 0.81 V |
| 12 mA typical, 16 Ω | 0.798 V; none | 0.800 V; none |
| What-if: 1 kΩ in series with XY_STATUS, 4 mA limit | 0.343 V; none | 0.351 V; none |

R8 at 4.7 k lowers the level by 2 to 17 mV. At the 12 mA limit that moves it 7 mV across the deck's 1.5 V
threshold, which flips the deck's verdict, but 1.5 V is not a valid low for either value and the 0.81 V rerun
gives the same hazard for both. The finding stands. The full list still rates this bridge dangerous (a)
through the supplementary sequence, as in rev A.

What R8 does fix (`cc_e9.py`, a model built on erratum RP2350-E9's two numbers): with the pad left as an
input, 100 k leaves GATE_REQ at 2.191 V and 4.7 k pulls it to 0.0 V. The model sources a flat 120 µA from 0.8
to 2.2 V, which is harsher than a real pad: 8.2 k ends at 0.984 V in it.

## Substitutions made in the scratch copy

All 14 are in `out/setup_round4.json` with old text, new text and reason. Each is an exact-text replacement
that must match the expected number of times, or the run stops.

| # | File | Change | Kind |
|---|---|---|---|
| 1 | `sim/spice/models.py` | Q2 only: level-1 FET fitted to 250 µA at the threshold and R_DSon at 5 V. Typical vto 1.1562 V, kp 0.2602; worst vto 1.4403 V, kp 0.1405 (was 1.8 V and 2.5 V). Q1 stays 2N7002. | model |
| 2 | `sim/spice/models.py` | Q2 capacitances 34 pF and 4 pF (was 30 and 5) | model |
| 3 | `gate/supply.py` | Q2 kp 0.1429 (2 Ω maximum at 5 V) | model |
| 4 | `gate/supply.py` | Q2 gate capacitance 38 pF (was 40) | model |
| 5 | `sim/spice/models.py` | LED `is` 4.02e-19: 1.70 V at 10 mA (was 1e-20: 1.86 V) | model |
| 6 | `sim/spice/models.py` | optocoupler switches at 1.35 mA, Lite-On typical (was 3.75 mA) | model |
| 7 | `sim/spice/faults_models.py` | the same LED in the fault deck | model |
| 8 | `sim/spice/faults.py` | nominal run: switch at 1.35 mA | model |
| 9 | `sim/spice/faults.py` | low-threshold rerun: switch at 250 µA, the highest current the data sheet still calls off (was 1 mA) | model |
| 10 | `sim/spice/faults.py` | "indeterminate" LED current band 250 µA to 5 mA (was 1 to 5 mA) | scoring |
| 11 | `sim/spice/gate.py` | the two typed-in 100 k pull-downs become 4.7 k (ideal sources drive them there, so no effect) | value |
| 12 | `sim/spice/faults_board.py` | C79 added to the bridge-candidate scope | scope |
| 13 | `sim/spice/faults.py` | an open joint on the unfitted C79 is "no effect" | scope |
| 14 | `gate/numerics.py` | per-deck time limit from `CC_DECK_TIMEOUT` | run time |

R8 and R9 in the fault deck come from `design.py` itself. `analog.py`'s own typed-in 30 pF for Q2's gate was
left (BSS138P: 34 pF; 4 ns on a 1 kΩ node, calculated).

## Not run

- `permit.py` on rev A through this runner. The rerun was starved on the shared machine and stopped; the
  committed `permit.json` is used.
- Rev A's full fault list with the numerical fix through this runner. The gate review's committed result is
  used; the no-fault deck, the supplementary sequence and 5 decks were rerun and agree.
- Round 2: nothing rerun (same circuit, same bridge candidates).
- `input24.py`: no round 4 change reaches it. R8 and R9 add at most 1.4 mA at 3.3 V (calculated).
- `isosupply.py`: reached only through the optocouplers' typical supply current, 6.1 / 8.3 mA against the
  typed-in 7 / 9 mA (data sheet). Maxima are equal, so the load is the same or lower.
- `rs422.py` and `handcheck_u57_bridge.py`.
- The U27 pins 5-4 bridge: not simulated in any column. It oscillates and does not finish; rated dangerous by
  estimate.
- The arm path with Q2 at its minimum threshold against the optocoupler's maximum output-low voltage (the
  gate failing to come on, not a hazard). Calculated margin from the data sheets: 0.71 V at 85 °C against
  0.60 V at 13 mA; the board sinks about 5 mA.
- The item 6 variant (`RESET_INPUT = True`).
- The whole chain as one `circuit_checks.py` command. The wrapper was exercised on its quick steps only
  (setup, boards, analog, e9, levels, table: 49 s).

## Commands and run times

From this folder. Wall times on the shared runner (load 4 to 8).

```bash
export PYTHONDONTWRITEBYTECODE=1 CC_DECK_TIMEOUT=200

python3 -B cc_scratch.py round4 ..                      # 1 s
python3 -B cc_scratch.py revA ../../../kicad            # 1 s
python3 -B cc_boards.py round4                          # 1 s
python3 -B cc_gate.py round4 gate                       # 75 s (48 s on a quieter machine)
python3 -B cc_gate.py revA gate                         # 37 s (60 s on the first run)
python3 -B cc_gate.py round4 permit                     # 61 s
python3 -B cc_gate.py round4 analog                     # 9 s
python3 -B cc_gate.py revA analog                       # 3 s
python3 -B cc_supply.py round4 --workers 1              # 681 s (6,210 + 270 runs)
python3 -B cc_supply.py revA --workers 1 --thresholds 2.5        # 86 s
python3 -B cc_faults.py round4 --workers 2 --until 13:15 --pico  # 35 min 21 s
python3 -B cc_faults.py round4 --workers 1 --partial faults_partial_b.jsonl --pico --no-supplement \
        --until 13:08 --only ids:<the last 28 decks of the queue>   # 287 s, beside the run above
python3 -B cc_faults.py round4 --assemble-only          # under 1 s
python3 -B cc_faults.py revA --workers 1 --only ids:short_R13-1_R13-2,short_R12-1_R12-2,short_U11-1_U11-2,short_U53-1_U53-2,short_D11-1_D11-2,short_R35-1_R35-2   # about 100 s
python3 -B cc_e9.py round4                              # 20 s
python3 -B cc_levels.py round4                          # 16 s
python3 -B cc_levels.py revA                            # 16 s
python3 -B cc_scratch.py r4now ..                       # 1 s
python3 -B cc_boards.py round4 --against r4now          # 1 s
python3 -B cc_table.py round4                           # under 1 s
```

The fault study: 301 jobs, 4,507 s of deck time. Three jobs took most of the excess: U54 pins 1-2 (817 s),
A1 pins 35-34 (178 s) and one Pico case (124 s). No deck hit the 200 s per-run limit. The main run was
stopped by hand at 13:03:25 UTC, once every deck outside the helper's 28 was done.

Order of the queue: the no-fault deck and supplementary sequence; then new bridges, the three flagged ones
and the bridges at the Pico's request and heartbeat pins; then every fault on a changed part or its nets;
then everything rev A rates dangerous, indeterminate or degraded; then the rest, shortest first. The first
four groups were done 24.5 minutes in.

One command for a design folder (not run as a whole; about 35 minutes on 3 cores, estimated from the times
above):

```bash
python3 circuit_checks.py <design folder> --name <name> --workers 3 [--until HH:MM] [--board file.kicad_pcb]
```

The setup step rebuilds the scratch copy from nothing and deletes the fault decks already finished under that
name. To carry on a stopped fault study, use `--steps faults,e9,levels,table`. Scratch copies go to
`$CIRCUIT_CHECKS_SCRATCH/<name>` (default `/tmp/r4-circuit-checks/<name>`). Nothing under `kicad/`, `sim/`,
`production/`, `round2/`, `round3/` or `review/` is written.

## Files

| File | What it is |
|---|---|
| `circuit_checks.py` | wrapper: runs the steps below in order for one design folder |
| `cc_scratch.py` | scratch copy, the substitutions, bridge candidates from the design's board |
| `cc_boards.py` | bridge candidates against rev A and round 2; nearest pads of new parts |
| `cc_gate.py` | `gate.py`, `permit.py`, `analog.py`, the over-temperature corner, the arm path alone |
| `cc_supply.py` | `supply.py` and `q2_margin.py` over the design's Q2 thresholds |
| `cc_faults.py` | `faults.py` with `numerics.attach(faults)`, resumable; the Pico pins 10-11 cases |
| `cc_e9.py` | the Pico request pad left as an input, against R8 |
| `cc_levels.py` | ARM and GATE_FINAL with R13 or R12 bridged |
| `cc_table.py` | builds the comparison files |
| `out/table_round4.csv` | every row of the tables above, with the reason for anything worse |
| `out/compare_round4.json` | the same in full, with input hashes |
| `out/faults_round4.json`, `out/faults_compare_round4.csv` | every fault, and each against rev A |
| `out/faults_revA.json` | the rev A control decks |
| `out/gate_*.json`, `permit_round4.json`, `analog_*.json`, `supply_*.json`, `e9_round4.json`, `levels_*.json`, `boards_round4.json`, `setup_*.json` | per-step results |

## What these checks leave to fix or decide

**Must-fix:** none found by these checks.

**Should-fix or decide:**
1. **Pico pins 10-11 bridge.** Still rated dangerous and not helped by R8. A 1 kΩ resistor in XY_STATUS between U32 pin 2 and A1 pin 10 brings the level to 0.343 V with no hazard (simulated what-if, on no board). Otherwise accept it and inspect those two pins.
2. **R12 and R13 bridges.** Add a bench or inspection step: the functional test cannot see either bridge, and the Lite-On LED then runs at about 38 mA against a 20 mA absolute maximum. For R13, ARM at TP15 reads 2.95 V normally and 1.87 V bridged (simulated).
3. **Gate delay limit in the docs.** Quote 167 / 169 ns over temperature with the Lite-On part, not 142 / 144 ns.
4. **Rerun on the final files.** The design file and board changed during this run; repeat `cc_scratch.py` and `cc_boards.py` (2 s) on what gets ordered, and the whole runner if item 6 is switched on.
5. **U54 pins 1-2.** Still unsettled, carried over from the gate review; it needs a bench check.
6. **C79.** Leave it unfitted, or rerun the gate deck with it in.

## Item 6: RESET as a fifth isolated 24 V input (built, checked, not kept)

Item 6 was built as a variant of round 4 (`design.py` with `RESET_INPUT = True`; the switch is committed, off). It
needs no change to an isolation barrier and passes every board check in `../checks/`. It is not kept, because of the
one row marked worse in the table below: with the station's button held or stuck closed, a dip of the field 24 V
clears the permit latch and sets it again with nobody pressing. Round 4's contact input (SW2 and J9) stays cleared
in the same case. The adversarial pass found the same with a deck of its own
(`../adversarial/pass1/race.py`), so two independent simulations agree. `../../ROUNDS.md` says what a later
round would need to keep it.


Run 2026-12-25, 13:15 to 13:32 UTC, on a copy of the variant's design folder (design.py with RESET_INPUT = True, board rebuilt 13:03 UTC). Outputs are `out/*_item6.json`; nothing of round 4's results is overwritten.

Labels: simulated = ngspice 45.2 behavioral models; board file = read from the .kicad_pcb with pcbnew and shapely; calculated; data sheet; estimate. Nothing here is a bench measurement.

### Round 4 (items 1 to 5) against the variant

| Check | Round 4 | Variant | Result |
|---|---|---|---|
| Parts that differ from rev A in the circuit | 6 | 13 (adds C80, D45, D55, R45, U45, 6-pin J4; J9 gone) | as intended |
| Bridge candidates (board file) | 158 pad pairs, 289 pads | 163 pairs (6 added, 1 removed, 0 gaps changed), 299 pads | 5 more pairs, none onto another part's net |
| Foreign-net pads within 1.0 mm of a new part's or J4's pad (board file) | n/a | 0 of 18 pads | no new close pair |
| BTN_RC copper (board file) | about 48 mm, 2 vias, 6 foreign pads within 1.0 mm | about 146 mm, 5 vias, 11 foreign pads within 1.0 mm | worse: longer reset node; no bridge candidate added |
| Fault list | 426 faults, 293 decks | 442 faults (with J4 5-6), 310 decks; 34 decks run | 276 decks not run |
| No-fault deck, hazards a to e (simulated) | 0.0 µs | 0.0 µs, on fraction 1.0 | same |
| The 19 new faults (simulated, FIN5 at 0 V) | n/a | 18 no effect, 1 fail-safe (U45 4-3); hazards a to e 0 in all | none dangerous |
| 24 rows on BTN_RC, BTN, PERMITS_OK, U56 | 5 dangerous, 3 indeterminate, 12 fail-safe, 2 latent, 2 no effect | identical in class, worst case and hazards | same |
| permit.py summary (simulated) | 21 entries | all equal (32 values) | same, by construction |
| Press until BTN's edge | contact discharges C64 directly (not simulated) | 1.05 to 1.21 ms at 24 V; 0.82 to 1.58 ms over 19 to 30 V (simulated) | slower: the intended filter |
| Release until BTN_RC is back over V_T+ | 0.50 to 1.10 ms (calculated, R63 x C64) | 0.91 to 6.34 ms (simulated) | slower; harmless for a hand press |
| Reset contact stuck closed, field 24 V dips and returns | PERMIT stays clear (simulated: BTN_RC to GND bridge is fail-safe) | PERMIT sets again with no press for dips of 2 ms or more (simulated) | **worse: the main finding** |
| What registers as a press | contact to GND under 2.2 to 6.5 kΩ (calculated) | 4.53 to 7.17 V on FIN5, 33 to 540 µA (simulated) | 5 V mix-up is part-dependent |
| Isolation | BTN_RC (3.3 V logic node) leaves the board on J9 | no logic node leaves the board; 4.3 mm pad gap across U45 (board file) | better |

### 1. Setup and bridge candidates (board file)

- **Added pad pairs and their gaps:** C80 1-2 1.8 mm, D45 1-2 0.7 mm, D55 1-2 2.4 mm, R45 1-2 1.8 mm, U45 1-2 1.9 mm, U45 4-3 1.9 mm. Removed: J9 1-2 (0.844 mm).
- **Nearest foreign pads of the new parts:**
  - D45:1 (FL5) to U45:2 (0V_F): 1.887 mm.
  - U45:1 (FL5) to D54:2 (0V_F): 2.131 mm.
  - D55 and C80 to each other: 2.661 mm (FA5 to 0V_F, the same two nets as their own pads).
  - R45:1 (FIN5) to J4:5 (0V_F): 2.893 mm.
  - U45:4 (BTN_RC) to D2:2 (GND): 4.944 mm.
  - U45:3 (GND) to D2:1 (+24V): 6.693 mm.
- **J4:** the pin 5 to pin 6 pad gap is 1.71 mm, the same as every adjacent pair on J4. J4:6 (FIN5) is 4.355 mm from R45:2 (FA5), 6.211 mm from R44:1 (FIN4) and 7.685 mm from J1:1 (+24V_IN). So no solder bridge on the board puts 24 V on FIN5.
- **BTN_RC's new track:**
  - Foreign pads newly within 1.0 mm: C37:2 (GND) 0.575 mm, R62:2 (FAULT_F) 0.662 mm, U53:8 (+3V3) 0.859 mm, U53:7 (NDWELL) 0.925 mm, U53:6 (FAULT_F) 0.983 mm.
  - U53:1 (DWELL_WIN) is nearer: 0.425 mm against 0.725 mm.
  - The nearest foreign track is unchanged at 0.152 mm (DW_C, NFAULT). New track neighbors are GATE_DRV and DWELL_WIN at 0.35 mm.
  - These are gaps to a track under solder mask, so none is in the fault list.
- **Field side to logic side:** the FL5 track is 5.823 mm from the BTN_RC track. FL5's track passes U45:2 (0V_F) at 0.8 mm; FIN5 and FA5 have no foreign pad within 1.0 mm.

### 2. Fault study (simulated, numerical fix attached)

- **What the deck models:** it does model the permit chain, the field inputs and the button. For the variant, `cc_scratch.py` adds R45, C80, D45, D55 and U45 to the netlist, with FIN5 held at 0 V.
- **Limits of the deck:**
  - The timeline presses only SW2, never FIN5.
  - It is time-scaled, with C80 at its real 1 µF.
  - The optocoupler is a threshold switch (on above 1 mA), not a CTR model.
  - J4 has no deck line; its bridge was added by hand and its opens are estimates.
- **What ran:** the no-fault deck, the supplementary sequence, and 34 decks covering 43 rows (40 simulated, 3 by the study's own estimate: open SW2-1, U56-2, U56-5). No errors.
- **New rows:** bridges D45 1-2, U45 1-2, D55 1-2, C80 1-2, R45 1-2, J4 5-6 and all 12 opens are no effect. Bridge U45 4-3 (BTN_RC to GND) is fail-safe, on fraction 0.0, the same netlist as U53 3-4.
- **Existing rows, unchanged from round 4:**
  - Dangerous (hazards b, e): U55 5-4, U56 6-5, U56 5-4, open U55-4, open U56-6.
  - Indeterminate: open U56-4 and open U56-5 (worst case dangerous); R63 1-2 (worst case fail-safe).
- **One numerical difference:** deck U53 6-5 showed a state change with no cause on its first pass on the variant only. The fine-step rerun settled it; the verdict is fail-safe as in round 4.
- **Removed with J9:** one fail-safe bridge and two no-effect opens.

Behavior of the new faults during a station press (estimates by reasoning; not simulated):

| Fault | Effect during a press |
|---|---|
| Open on R45, D45, U45 (any pin) or J4:6 | station input dead; SW2 still resets |
| Open C80 | filter gone: a press registers in 0.017 to 0.153 ms at 24 V (simulated) |
| Open D55 | latent: no reverse-polarity protection |
| Bridge D45 1-2 | indicator dark; threshold falls to about 1.7 to 4.2 V (calculated), so 5 V always reads as a press |
| Bridge U45 1-2, D55 1-2 or C80 1-2 | input dead; R45 dissipates up to 123 mW at 24 V, 191 mW at 30 V (calculated) |
| Bridge R45 1-2 | first press puts field 24 V across C80 and both LEDs with no limit: LEDs destroyed or field supply pulled down; no reset |
| Bridge J4 5-6 | a press shorts field 24 V to 0V_F through the button; the permits drop while it lasts |

### 3. permit.py and the new input stage

**permit.py:** all 21 summary entries equal round 4's (51 s). Its deck is typed in and has no fifth input, so this shows only that nothing else moved.

**Stage deck (`cc_reset_item6.py`, simulated, 30 s):** values come from design.py; CTR is 50 to 600 % as given; U53 thresholds are data sheet (V_T− 0.6 to 1.3 V, V_T+ 1.3 to 2.2 V). D45 is the repo's model of the fitted part, 3.1 V at 5 mA, not 2 V. A second pass with a 2.0 V LED is in the JSON.

**(a) Press and release**

| | With C80 | Without C80 |
|---|---|---|
| 24 V on FIN5 until BTN crosses, at 24 V | 1.05 to 1.21 ms | 0.017 to 0.153 ms |
| Same, at 19 V | 1.35 to 1.58 ms | up to 0.208 ms |
| Same, at 30 V | 0.82 to 0.95 ms | down to 0.014 ms |
| Release until BTN_RC is back over V_T+ | 0.91 to 1.71 ms (CTR 50 %); 3.85 to 6.34 ms (CTR 600 %) | 0.52 to 1.15 ms |

- LED current while pressed is 3.02 / 4.08 / 5.35 mA at 19 / 24 / 30 V.
- With a 2.0 V LED the 24 V press time is 0.77 to 0.93 ms.
- The design note's "about 0.6 ms" should read about 1.1 ms.

**(b) Button stuck closed, field 24 V returns, IN1 and IN2 made.** The number is how long BTN's edge comes after the permit inputs; a positive value means the latch sets with no press.

| 24 V rise time | C80 fitted | C80 left out |
|---|---|---|
| 0.1 ms | +1.06 to +1.24 ms: sets in every corner | +0.027 to +0.190 ms: sets in every corner |
| 10 ms | +2.12 to +3.62 ms: sets in every corner | −0.67 to −0.10 ms (no set) when IN1/IN2 are at CTR 50 % and U45 at 600 %; otherwise +0.33 to +1.99 ms (sets) |
| 100 ms | a race: −5.57 ms to +12.57 ms depending on the CTR combination | a race: −9.40 ms to +12.40 ms |

**(d) Same fault, 24 V dips to 0 V and returns in 0.1 ms**

| Dip length | C80 fitted |
|---|---|
| 0.05 and 0.2 ms | PERMIT cleared and stays clear (BTN_RC peaks at 0.51 V or less) |
| 0.5 and 1 ms | depends on CTR and thresholds |
| 2 ms and longer | cleared and set again in every corner and CTR combination, BTN +0.42 to +1.22 ms after the permits |

Without C80 the 2 ms result is the same, with BTN +0.022 to +0.19 ms after the permits. The deck has no optocoupler turn-off storage (the repo's estimate is 40 to 200 µs), so real parts may ride through the shortest dips.

**(c) Slow sweep on FIN5**

- No part registers a press below 4.53 V (CTR 600 %, 33 µA into FIN5).
- Every part registers above 7.17 V (CTR 50 %, 540 µA).
- At 5 V it depends on the part: BTN_RC is 2.754 V at CTR 50 % (no press) and 0.027 V at 600 % (press).
- At 12 V and 24 V every part reads a press.
- A leak from 24 V under about 0.58 MΩ can register on the most sensitive part, and under about 31 kΩ on every part (calculated from the sweep).
- The model's CTR is constant, so real parts need more than this near the threshold.

### Answers to the three questions

1. **PERMIT without a press:** no single solder fault on the new parts or J4 does it. The path that does is outside the board: a stuck station button or FIN5 on field 24 V, plus a field 24 V dip of 2 ms or more.
2. **Gate on with no request:** no. Hazard a is 0.0 µs in all 19 new rows and in the no-fault deck; the new input reaches only U56's clock.
3. **A permit drop failing to clear the latch:** no new fault does it. Hazard b is 0 in all 19, and the clear is asynchronous on U56 pin 6, which no new part touches. The faults that do block it are the same rows as in round 4.

### If item 6 is kept

- **Should-fix (must-fix if the manual reset is a safety function):** remove the stuck-button re-arm, then rerun these checks. Two candidates, neither simulated:
  - An RC delay on U56's D input only (clear stays direct), longer than BTN's lag behind the permits (up to 12.6 ms for a 100 ms return).
  - Clock the latch on release instead of press.
- **Should-fix:** correct the design note to about 1.1 ms and a 3.1 V LED.

### Not run

- The other 276 fault decks of the variant.
- Any press through FIN5 inside the fault timeline.
- gate.py, analog.py, supply.py, and the E9 and Pico-level decks on the variant. A text search finds no BTN, FIN, PERMITS_OK or J9 in gate.py or analog.py; the others were not checked line by line.
- Logic-supply power-up with a held button, in either design.
- A high-impedance (open-feed) dip.
- Temperature and C80 tolerance in the stage deck.
- The EL357N data sheet was not re-read: CTR 50 to 600 % is as given, and rank A's range is not verified.

### Commands (from `circuit-checks/`, `PYTHONDONTWRITEBYTECODE=1`, at most 2 workers)

```
python3 -B cc_scratch.py item6 <variant folder>                        # 1 s
python3 -B cc_boards.py item6 --against round4 --tracks BTN_RC,FIN5,FA5,FL5   # 2 s
python3 -B cc_faults.py item6 --workers 2 --extra "J4:5,J4:6" --only ids:<the 33 selected decks>,short_J4-5_J4-6   # 138 s
python3 -B cc_gate.py item6 permit                                      # 51 s
python3 -B cc_reset_item6.py item6                                      # 30 s
```
