# On-board signal integrity of the scan controller (issue 551)

The routed board (`../../kicad/scan-controller.kicad_pcb`: KiCad 9, 4 layers, 166 × 100 mm, 1117 track segments,
343 vias) read with pcbnew, its cross-sections solved with a small open 2D field solver, and the worst couplings run in
ngspice. Labels: **measured** (read off the routed board), **simulated** (field solver or ngspice), **data sheet**,
**published**, **estimate**.

## Short answer

| Question (issue 551) | Answer |
|---|---|
| RS-422 pairs' trace impedance | Each leg is 18-31 mm (measured) at Z0 49-59 Ω (simulated), so a pair is 99-117 Ω differential where its legs run apart and 94-114 Ω where they run together (simulated). It does not matter: a leg's one-way delay is 137-212 ps (simulated) against SP3485 edges of 5-20 ns (data sheet), 24× or more longer, so every leg is a lumped wire. The cable and the head's 100-120 Ω termination (spec.md, estimate) set the signal (see `../spice`). |
| Crosstalk between the gate, analog and clock lines | Small everywhere (simulated). Clock onto the gate path: 5 mV against an 0.8 V margin (1 %). Gate onto the analog chain: 2 mV against 25 mV (8 %). Clock onto analog: none, because no clock runs beside an analog net within 1 mm. The worst of all 154 aggressor → victim cases is 374 mV against 0.8 V (47 %; `ETH_RST` onto `IN4`), and none is over its limit. |
| Return paths across the isolation barrier | No copper crosses a barrier (measured): no net sits in two domains, and nothing but the bridging parts' pins sits in a barrier band. Each signal returns in its own domain's plane. What crosses is common-mode displacement current, 24-25 pF per powered barrier (80-84 % of it in the B05xxS module; data sheet and simulated), so 120-126 mA at 5 kV/µs. |

Things in the design this turned up (measured or simulated, as marked):

1. **The barrier gap is 0.95 mm at the two DC-DC modules, not 3.5 mm** (measured). PS1 and PS2 are SIP-4 parts with a
   2.54 mm pitch, so pin 2 (`+5V`) and pin 3 (`GND_H` or `GND_L`) sit 0.95 mm apart on every layer. That is fine for
   SELV functional isolation (published: IPC-2221B Table 6-1 asks 0.8 mm between uncoated component terminations up
   to 300 V), but `../../design/spec.md` §8 says "≥ 3.5 mm on every layer", and a 1.5 kVDC hipot of the board would
   test that 0.95 mm of surface rather than the module. A milled slot between pins 2 and 3 would restore the creepage
   if it ever matters.
2. **The LASER side has no Y-capacitor to the chassis.** A fast common-mode step on the laser cable's ground lands
   almost wholly across the LOGIC|LASER barrier: 91 % of it (simulated capacitive division) against 0.5 % on the HEAD
   side, which has C32 (4.7 nF ∥ 1 MΩ) by the DB-25. At 5 kV/µs that is 4.5 kV/µs across the 6N137 optocouplers, whose
   CMTI is 5 kV/µs minimum in one Everlight data sheet and not specified in another (data sheet). Laser emission is
   not at risk (a glitch lasts tens of ns; the laser needs 20 µs, data sheet), but a 4.7 nF 1 kV capacitor with a
   1 MΩ bleeder from `GND_L` to the chassis at J3 would cut the step to 0.5 % (simulated). A high-CMR opto in the
   same footprint (EL2611, 10 kV/µs minimum, data sheet) would help too.
3. **The firmware heartbeat runs under three signals.** `WD_HB` runs 66 mm on B.Cu (measured), only 56 % of it over
   its own ground pour, broadside under `XY_STATUS`, `XY_Z` and `ARM` on In2.Cu, 0.21 mm above. Its worst pickup is
   197 mV (simulated), 25 % of the 0.8 V margin and a tenth of what a false edge into U12 would need (V_IH 2.0 V,
   data sheet). It cannot keep the firmware watchdog alive, but it is the noisiest safety net on the board: move it to
   In2.Cu or F.Cu in a revision.
4. **Keep the XY2-100 pins at the SDK's default pad drive.** The four lines are about 140 mm long (measured). At the
   default 4 mA slow slew they are clean; at 12 mA fast slew they overshoot by 1.1 V (simulated), past U31's input
   rating, though no edge double-clocks it (section b2).

The earlier `routed_geometry.json`, and the pair, crosstalk and barrier results built on it, came from an earlier
routing of the same netlist: the tracks differ (`XY_STATUS` beside `XY_Z` for 39 mm then and 84 mm now, `DAC_CS`
beside `LASER_PG` for 51 mm then and 1 mm now; measured). The extraction itself was current: the same 1115 tracks
and 343 vias. The "360 vias" figure comes from counting `(via` in the file, which also matches its 17
`(vias not_allowed)` keep-out rules. Everything below was re-run on the final board on 2026-12-17. It was run once more after the U51 fix (10:12 UTC: U51's pins 1-2 swapped from GND/`IN4` to
`IN4`/`+3V3`, which moved 6 mm of `IN4` on B.Cu and added 3.5 mm of `+3V3` on In2.Cu): 1117 tracks now, and the only
result that moved is `ETH_RST` onto `IN4`, 369 → 374 mV over 43.1 mm coupled, from 41.5 mm (simulated).

## Setup

**Board.** `extract_board.py` (system python, pcbnew) dumps every track, via, pad polygon and zone fill per net and
layer; `routed_geometry.py` (shapely) measures the barriers, the reference planes under each track, the RS-422 legs
and every pair of nets that runs together (same layer within 1 mm edge to edge, or broadside In2.Cu over B.Cu within
1 mm laterally). Copper fractions for the thermal model go to `out/copper_raster.npz`.

**Stack.** JLC04161H-7628 (published, JLC's stack-up page): L1 35 µm, prepreg 0.2104 mm (εr 4.4), L2 15.2 µm, core
1.065 mm (εr 4.6), L3 15.2 µm, prepreg 0.2104 mm, L4 35 µm; solder mask εr 3.8, 1.2 mil on laminate, 0.6 mil on
copper. On this board L2 (In1.Cu) holds each domain's ground plane; F.Cu, In2.Cu and B.Cu carry tracks and ground
pours with 0.3 mm clearance (measured, zone settings).

**Solver.** `fieldsolve2d.py` solves Laplace's equation on a graded grid (finite volumes) with and without the
dielectrics and returns the capacitance and inductance matrices, Z0, Zodd/Zeven and the coupling coefficients.
`validate.py` checks it (`out/validation.json`, simulated against published):

| Check | Error |
|---|---:|
| Zero-thickness centered stripline vs the exact conformal-mapping result, 2.5 µm grid | −0.54 % |
| L1 microstrip, 0.10-1.00 mm wide, vs Hammerstad-Jensen with the thickness correction | within 0.74 % |
| Coupled microstrip vs atlc 4.6.1 at its finer grid (Zdiff 100.7 Ω vs 100.3 Ω) | −0.46 % |

**Crosstalk.** For each net pair that runs together, the weakly coupled near-end and far-end formulas give a first
number, and an ngspice ladder (8-60 LC sections with mutual L and C, over the pair's whole coupled length at its
closest spacing, so conservative) gives the waveforms. Each aggressor has its own swing and edge and each victim its
own holding resistance and limit (estimates from data-sheet classes, in `crosstalk.py`):

| Net | As aggressor | As victim: held by, limit |
|---|---|---|
| LOGIC GPIO and 74LVC outputs | 3.3 V, 1.5 ns (fast slew) | 33 Ω, 0.8 V (V_IL max, data sheet) |
| HEAD isolator outputs; RS-422 legs | 3.3 V, 2.5 ns; 3.3 V, 5 ns (data sheet) | 33 Ω, 0.8 V; 1.3 V (V_OD 1.5 V min, data sheet, less the standard's 0.2 V receiver threshold, published) |
| LASER isolator outputs; `NGATE`, `NARM`, `ARM_L` | 5 V, 2.5 ns; 5 V, 10 ns | 33 Ω; 1 kΩ or 10 kΩ pull-ups (the off state), 0.8 V |
| `GATE_DRV_L`, `GATE_OUT` (UCC27517) | 12 V, 5 ns (data sheet: 9 ns into 1.8 nF) | 0.8 V |
| `AOUT`, `OPA_OUT`; `DAC_OUT`, `OPA_IN`, `OPA_FB`, `VREF_2V5` | 10 V or 2.5 V at 20 V/µs (OPA197, data sheet) | 49.9 Ω, 0.1 V (1 % of the 0-10 V span); 25 mV (0.1 V through the gain of 4) |
| `IN1`-`IN4` (EL357N collectors), button, RC filters, LEDs | 3.3 V, 2 µs | 10 kΩ pull-up (opto off), 0.8 V |

The 0.8 V limit is the low-state margin. A victim held high by a pull-up has more: 1.3 V (3.3 V less V_IH 2.0 V).

**Barriers.** `barrier.py` adds the parts that bridge each barrier (module and isolator capacitance from data sheets
or estimates as marked in `out/barrier.json`) to the capacitance between the two domains' copper edges across the
3.5 mm band (simulated, 29.8 fF per mm of barrier over four layers) and takes I = C dV/dt for 1, 5 and 10 kV/µs.

## (a) The RS-422 pairs' impedance

**Setup.** `pairs.py` solves the pair the RS422 net class asks for (0.25 mm traces, 0.20 mm gap, L1 over the L2
plane). `rs422_routed.py` then takes each pair as routed: Freerouting routed each leg on its own, so the legs change
layers and run side by side only part of the way. Each leg's length per layer and the P-N spacing where they run
together come from the board; the solver gives each layer's Z0 and each coupled section's Zdiff.

**Results** (lengths measured, impedances and delays simulated):

| Pair | Legs, mm | Run together | Coupled Zdiff | One-way delay | P-N skew |
|---|---|---:|---|---:|---:|
| CLK | 20.2 / 21.4 | 18 % | 95 Ω (In2.Cu) | 147 ps | 4 ps |
| SYNC | 18.5 / 21.1 | 65 % | 98 Ω (In2.Cu) | 143 ps | 13 ps |
| X | 27.7 / 18.0 | 47 % | 94 Ω (In2.Cu), 111 Ω (F.Cu) | 188 ps | 67 ps |
| Y | 17.7 / 22.5 | 11 % | 98 Ω (In2.Cu) | 137 ps | 12 ps |
| Z | 22.4 / 20.1 | 84 % | 96 Ω (In2.Cu) | 158 ps | 16 ps |
| STATUS | 30.8 / 22.7 | 45 % | 98 Ω (In2.Cu), 114 Ω (F.Cu) | 212 ps | 64 ps |

- A lone 0.25 mm leg is 51.3 Ω on In2.Cu (stripline between the L2 plane and the B.Cu pour) and 58.4-58.7 Ω on F.Cu
  or B.Cu; with the same layer's pour 0.3 mm away on both sides, 49.3 Ω and 56.1-56.2 Ω (simulated). Where the
  adjacent pour is cut away (a few mm by the pin fields, measured) a leg rises to 108 Ω (In2.Cu over L2 only) or
  125 Ω (B.Cu).
- The net class's own pair, had the router kept it coupled, is 94 Ω differential (simulated); 100 Ω would need a
  0.27 mm gap at 0.25 mm width.
- Critical length (one-way delay = edge / 6) on In2.Cu: 118 mm for a 5 ns edge, 473 mm for 20 ns (simulated). The
  longest leg is 31 mm. Skew of 67 ps or less is nothing against XY2-100's 500 ns bit.

![Differential impedance against gap for the RS-422 net class](img/pair_zdiff.png)

**Conclusion.** The board is not where the RS-422 links can go wrong: at 2 MHz with 5-20 ns edges the 18-31 mm legs
are lumped wires, whatever their 94-117 Ω. No rework is needed. If the board is ever re-routed, routing each pair
coupled (0.25 mm traces, 0.27 mm gap) would make it 100 Ω for free.

## (b) Crosstalk between the gate, analog and clock lines

**Setup.** 99 net pairs run together for 2 mm or more (measured); 77 of them are signal pairs, which makes 154
aggressor → victim cases, all simulated. The groups: **clock** (`XY_CLK`, `H_CLK`, `CLK_P/N`, `DAC_SCLK`, `L_SCLK`,
`ETH_SCK`), **gate/arm** (`GATE_REQ` through `GATE_OUT`, `ARM` through `ARM_L`, and the opto LED drives),
**analog** (`DAC_OUT`, `VREF_2V5`, `OPA_IN`, `OPA_FB`, `OPA_OUT`, `AOUT`, `BUCK_FB`), and **watchdog/permit** (the
one-shots' triggers and timing nodes, the permit latch and its inputs). The couplings between two 0.2 mm tracks
(simulated): near-end coefficient Kb 12 % at the router's 0.15 mm clearance on one layer, 3 % at 0.5 mm; broadside
In2.Cu over B.Cu, 0.21 mm apart, 33 % directly over and 13 % at 1 mm offset.

**Results** (simulated; the worst case of each kind):

| Aggressor → victim | Worst case | Coupled | Peak | Limit | Share |
|---|---|---:|---:|---:|---:|
| clock → gate/arm | `XY_CLK` → `GATE_REQ` | 12 mm | 5 mV | 0.8 V | 1 % |
| clock → analog | none within 1 mm | | | | |
| gate/arm → analog | `NGATE` → `DAC_OUT` | 6 mm | 2 mV | 25 mV | 8 % |
| clock → watchdog/permit | `XY_CLK` → `PERMIT` | 9 mm | 30 mV | 0.8 V | 4 % |
| gate/arm → watchdog/permit | `ARM` → `WD_HB` | 15 mm | 122 mV | 0.8 V | 15 % |
| RS-422 leg → RS-422 leg | `Y_N` → `Z_N` | | 7 mV | 1.3 V | 1 % |
| anything → anything | `ETH_RST` → `IN4` | 43 mm | 374 mV | 0.8 V | 47 % |

- The nets that matter most see little: `XY_SYNC` (the frame watchdog's trigger) 15 mV, `WD_HB` (the firmware
  watchdog's) 197 mV, the latch's `BTN` and `BTN_RC` 26 and 38 mV, `GATE_DRV` 2 mV, `GATE_FINAL` 7 mV, `NGATE`
  0.4 mV. `GATE_OUT`, `AOUT`, `OPA_OUT`, `OPA_IN`, `VREF_2V5`, `BUCK_FB`, `PERMITS_OK`, `HB_OK`, `NARM` and
  `ARM_L` have no neighbor running beside them for 2 mm or more within 1 mm.
- The largest numbers are on the slow, high-impedance inputs: `ETH_RST` onto `IN4` (374 mV) and `P2_OK` onto `IN1`
  (318 mV), with the victim held by its 10 kΩ pull-up. That is the high state, where the margin is 1.3 V, so 28 % of
  it; when the opto is lit the phototransistor holds the line instead. `ETH_RST` moves only when the W5500 is reset.
- The longest parallel run is `XY_X` beside `XY_Y`: 119 mm at 0.15 mm on In2.Cu (measured), 341 mV (simulated), 43 %
  of the margin, on inputs that the isolator samples, not clocks.

![Worst crosstalk of each kind against its victim's limit](img/crosstalk_groups.png)

![The worst case's waveforms](img/crosstalk_worst_pair.png)

**Conclusion.** No crosstalk on the board comes near a limit, and the gate, analog and clock lines are the quietest
of all: the analog output stage and the laser-side gate output have no close neighbors, and the logic-side gate
path picks up at most 47 mV. Nothing can fake a watchdog edge (the triggers see 15 and 197 mV against a 2.0 V V_IH). Even a fake
edge on the gate path could not fire the laser: it would last nanoseconds, and the laser's modulation input needs
20 µs (data sheet). The one routing worth changing in a revision is `WD_HB` on B.Cu (item 3 above).

## (b2) Reflections on the long logic-side lines

**Setup.** The XY2-100 lines run about 140 mm from the Pico 2 to the head's isolator U31 (measured), a one-way delay
of 0.9-1.0 ns (simulated), so a fast pad edge sees them as transmission lines. `ringing.py` drives each long
single-ended line, as routed (lengths per layer measured, Z0 and delay per layer simulated), from an RP2350 pad into
its CMOS loads, at the SDK's default pad setting (4 mA, slow slew: about 50 Ω and 4 ns, estimate) and at the
strongest (12 mA, fast slew: about 25 Ω and 1.5 ns, estimate).

**Results** (simulated): at the default setting every line is clean, with at most 0.05 V of overshoot and no ring-back.
At 12 mA fast slew the 124-142 mm XY2-100 lines overshoot by 1.0-1.1 V and ring back to 2.9 V; the 60-85 mm lines
(`DAC_SCLK`, `GATE_REQ`, `WD_HB`) by 0.4-0.7 V. No edge rings back through V_IH (2.0 V, data sheet), so no line
double-clocks its receiver at either setting.

**Conclusion.** Leave GP2-GP6 at the SDK's default pad drive and slew (a line for issue 549's firmware); the 1.1 V
overshoot at the fastest setting would drive U31's inputs past their VCC + 0.5 V rating (data sheet) on every edge. A
33 Ω series resistor at each Pico pin would make the setting irrelevant in a revision.

## (c) Return paths across the isolation barriers

**Setup.** Checks on the routed copper (measured), then the capacitance across each barrier and the common-mode
current a fast step drives through it, and where that current goes.

**Results.**

- **Copper (measured).** No net has copper in two domains. The only copper inside the 3.5 mm barrier bands is the
  bridging parts' own pins (PS1, PS2, U32). Each signal track is over its own domain's ground on the nearest layer
  for 84 % of its length (3150 of 3739 mm); 5.9 % (222 mm, at most 6 mm per net) has no plane on either adjacent
  layer, 97 % of that within 3 mm of a pad or via (pin fields and via clearances). Smallest copper gaps: 0.95 mm
  LOGIC to HEAD and LOGIC to LASER (the module pins, item 1), 3.5 mm on every other domain pair.
- **Capacitance and current** (module and isolator C from data sheets or estimates, plane edges simulated):

| Barrier | Length | C total | Of which | At 5 kV/µs | Weakest CMTI |
|---|---:|---:|---|---:|---|
| LOGIC \| HEAD | 71 mm | 25.1 pF | PS1 20 pF, U31 + U32 3.0 pF, planes 2.1 pF | 126 mA | 150 kV/µs (CA-IS37xx, data sheet) |
| LOGIC \| LASER | 38 mm | 23.8 pF | PS2 20 pF, U23 1.5 pF, U20 + U21 1.2 pF, planes 1.1 pF | 119 mA | 5 kV/µs (6N137, data sheet) |
| LOGIC \| FIELD | 72 mm | 4.6 pF | four EL357N 2.4 pF, planes 2.2 pF | 23 mA | not specified |
| HEAD \| LASER | 48 mm | 1.4 pF | planes only | 7 mA | |
| LASER \| FIELD | 48 mm | 1.4 pF | planes only | 7 mA | |

- **Where it flows.** The module carries 80-84 % of the current, between its own pins, so the loop is the module's
  footprint. In LOGIC it then crosses the solid L2 plane to the board's only DC chassis bond (R37, 0 Ω at MH3 by the
  24 V entry). HEAD has its own short path to the chassis by the DB-25 (C32 4.7 nF ∥ R23 1 MΩ); LASER and FIELD have
  none, which is why a step on their cables lands across the barrier (item 2).

![Common-mode current across each barrier at 5 kV/µs](img/barrier_cm_current.png)

**Conclusion.** The return paths are clean: every signal returns in its own plane, nothing crosses a barrier but
the isolating parts, and the modules carry most of the barrier current in their own footprints. The two changes
worth making are the LASER-side Y-capacitor (item 2) and, if a hipot test is ever wanted, a slot under each module
(item 1).

## Files

| File | What |
|---|---|
| `extract_board.py` | pcbnew dump of the routed board; `out/board_summary.json`, `out/copper_raster.npz` |
| `routed_geometry.py` | barriers, reference planes, RS-422 legs, coupled runs; `out/routed_geometry.json` |
| `fieldsolve2d.py`, `validate.py` | the 2D solver and its checks; `out/validation.json` |
| `pairs.py`, `rs422_routed.py` | (a); `out/pairs.json`, `out/rs422_routed.json` |
| `crosstalk.py` | (b); `out/crosstalk.json` (tables, every case, group matrix, kept waveforms) |
| `ringing.py` | (b2); `out/ringing.json` |
| `barrier.py` | (c); `out/barrier.json` |
| `summary.py` | the headline numbers; `out/summary.json` |
| `vizstyle.py` | plot style; README plots in `img/`, 1920 × 1080 video plots in `img/video/` |

Re-run, in order (`extract_board.py` needs the system python for pcbnew; the rest need numpy, scipy, shapely,
matplotlib and ngspice, as in `/tmp/venv312`):

```bash
python3 extract_board.py
/tmp/venv312/bin/python routed_geometry.py
/tmp/venv312/bin/python validate.py          # optional; ~1 min with atlc installed
/tmp/venv312/bin/python pairs.py
/tmp/venv312/bin/python rs422_routed.py
/tmp/venv312/bin/python crosstalk.py         # ~30 s, ngspice
/tmp/venv312/bin/python ringing.py
/tmp/venv312/bin/python barrier.py
python3 summary.py
```
