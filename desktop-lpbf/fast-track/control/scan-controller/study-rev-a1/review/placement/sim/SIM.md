# Scan controller rev A1: the circuits simulated with the copper as routed

The question was whether the copper, as routed, changes any result the earlier circuit simulations got with ideal wires.
This covers the supplies other than +5V (the buck review did +5V), the laser gate path, the 0-10 V output, the resets,
and the long logic lines from the Pico 2.

Boards: **round2** (`study-rev-a1/round2/round2.kicad_pcb`, the board under review) and **rev A**
(`kicad/scan-controller.kicad_pcb`). The tables give round2's numbers; rev A's are within a few percent except where
noted. Each run has two cases:
- **ideal**: every pad of a net is one node, and every part keeps its own ESR and ESL;
- **routed**: the net's tracks and vias come from `../scripts/extract.py` (R, L and C per segment, as its docstring
  describes).

**Short answer.**
- Nothing in the copper makes the board fail.
- One finding would cost bench time if the firmware changed: the Pico's long lines at 12 mA fast drive. The firmware
  leaves those pads at the 4 mA slow default, where they are clean, so the review rates it later (see the ratings at
  the end).
- Two things are worth checking on the bench:
  - C37 is 24 mm from U23's VDD1 pin;
  - the laser input rings on a 3 m cable at turn-off. This ringing comes from the design, not the copper.

## How the copper goes in (all items)

- **Extraction.** Each track is a strip over its nearest plane (`extract.py`). The board is JLC04161H-7628: 1 oz outer
  layers, 0.5 oz inner layers, 0.21 mm prepreg, 1.065 mm core.
  - Rails use In1.Cu as the only plane, as `sim_buck.py` does. For In2.Cu and B.Cu tracks this gives an upper bound on
    L. Every rail was rerun with all planes (`--planes-all`, `out/rails_round2_planes_all.json`), and both are quoted
    where they differ.
  - The signal lines use all planes, plus the two corrections described under item 5.
- **Pours and return path.** No supply rail is poured; every rail is tracks. Every ground net is poured on all four
  layers:
  - In1.Cu has exactly one island per domain (GND, GND_H, GND_L, 0V_F);
  - In2.Cu's GND has 15 islands.

  Assumption: each domain's In1.Cu island is one node with zero impedance. Each IC's ground pin reaches it through
  0.3 nH + 1 mΩ (`simlib.GND_PIN`, an estimate for the pad, its neck and a via). `extract.py` gives plane spans zero L,
  so the plane's own spreading inductance is not in the model. The routed dips are therefore a lower bound on the
  ground side.
- **Capacitors.** Typical MLCC values (estimates), with C at the rail's DC bias and ESL including the via
  (`simlib.CAPS`):

  | Part | C at bias | ESR | ESL |
  |---|---|---|---|
  | 100 nF X7R 0402/0603 | 90 nF | 20 mΩ | 0.7 nH |
  | 1 µF | 0.85 µF at 5 V, 0.6 µF at 12 V | 10 mΩ | 0.8 nH |
  | 10 µF | 7 µF at 3.3 V, 6 µF at 5 V, 4 µF at 12 V | 5 mΩ | 1.0 nH |
  | 22 µF 1206 | 15 µF at 3.3 V, 13 µF at 5 V | 4 mΩ | 1.2 nH |
  | C0G (1 nF, 22 pF) | as drawn | 50 mΩ | 0.6 nH |

- **Sources** (estimates):
  - Pico 2 3V3 pin: 20 mΩ + 0.5 µH, with 22 µF on the module and 2 nH + 10 mΩ to the castellation;
  - AMS1117: 50 mΩ + 2 µH;
  - 78L05: 0.2 Ω + 5 µH;
  - B0505S: 5.3 V behind 2.8 Ω;
  - B0512S: 13 V behind 11 Ω (from their load regulation).
- **Pins tied to a rail that are inputs.** These carry no load: U31.10 (CA-IS3740 ENB), U23.7 and U23.10 (ENA and ENB),
  and U23.11 (a channel input tied high). An earlier pass of `rails.py` counted U31.10 as a supply pin, and that pin
  paired with C25 made a false "72.9 mm from its capacitor" finding. U31's VDD2 is pin 16, with C23 2.4 mm away. C25 is
  U32's capacitor, 2.7 mm from U32.8. The JSON files in `out/` are from the corrected run.
- **Solver.** ngspice 45.2 in batch mode.

## Simulated vs estimated by hand

| Simulated (ngspice, deck from the board) | Estimated by hand |
|---|---|
| Rail DC drops; \|Z\| at every IC supply pin; RS-422 switching dips (b); logic-edge dips (c) | IR drop in GND_L along the 0-10 V path (item 3) |
| Gate path U20 → U27 → R34/D11 → J3.1 → cable → laser, with +12V_L and +5V_L routed (items 1a and 2) | Every margin in item 4 (resets, clears, timing nodes), from the dips simulated in item 1 |
| 0-10 V loop gain (Tian's method), closed loop, DC point (item 3) | Whether a laser-input blip of tens of ns can fire the laser (item 2) |
| Long logic lines from the Pico (item 5) | |

## Item 1: the rails

### DC drop, source pin to the worst load

Ideal is 0 by construction.

| Rail (source) | Routed, round2 | Rev A | Matters? |
|---|---|---|---|
| +3V3 (A1.36) | 5.89 mV at U31.1 (352 mm of track, 0.70 Ω end to end) | 5.64 mV | No: 0.18 % |
| +3V3_H (U30.2) | 4.01 mV at U31.16 | 4.00 mV | No |
| +5V_H (PS1.4) | 4.83 mV at R18.1 | 4.22 mV | No: PS1's own 2.8 Ω dominates |
| +5V_L (U22.1) | 0.76 mV at R32.1 | 0.76 mV | No |
| +12V_L (PS2.4) | 3.62 mV at U22.3 | 3.73 mV | No |

### |Z| at the IC supply pins

The local capacitors are in the deck. The source is AC-grounded. Values are ideal → routed, round2, in mΩ.

| Pin | Local capacitor (copper between them) | 10 MHz | 30 MHz | 100 MHz | Matters? |
|---|---|---|---|---|---|
| U23.1 (CA-IS3741 VDD1, +3V3) | C37, 24.3 mm, 14.5 nH, 4 vias | 9 → 412 | 5 → 1554 | 28 → 5292 | Nice to fix: worst real supply pin (dips below) |
| A1.36 (Pico 3V3) | none of its own | 9 → 170 | 5 → 514 | 28 → 1728 | No |
| U13.5, U57.5, U53.8, U56.5 | C54/C72/C68/C71, 2.2-2.4 mm, 0.7 nH | 9 → 110-147 | 5 → 158-200 | 28 → 635-830 | No |
| U31.16 (CA-IS3740 VDD2) | C23, 2.4 mm | 21 → 100 | 9 → 203 | 50 → 838 | No |
| U34.8, U35.8, U36.8 (SP3485) | C27/C28/C29, 9.7-10.8 mm, 3.0-3.3 nH | 21 → 72-116 | 9 → 416-604 | 50 → 1452-2137 | Later: (b) dips 133-162 mV |
| U30.3 (AMS1117 in, +5V_H) | C19, 20.6 mm, 11.1 nH | 60 → 757 | 187 → 2245 | 614 → 7032 | No: LDO input |
| U20.8 (6N137, +5V_L) | C47, 11.7 mm | 56 → 174 | 13 → 618 | 65 → 2124 | No |
| U23.16 (CA-IS3741 VDD2) | C38, 19.5 mm, 6.0 nH | 56 → 391 | 13 → 268 | 65 → 1015 | No |
| U27.1 (UCC27517) | C49/C50, 2.9 mm, 0.9 nH | 8 → 113 | 19 → 174 | 81 → 639 | No (see 1a) |
| U26.7 (OPA197) | C45, 2.7 mm | 8 → 136 | 19 → 190 | 81 → 709 | No |

- With all planes, U23.1 falls to 988 mΩ at 30 MHz and 3.4 Ω at 100 MHz. Every other pin moves by less than 10 %.
- Above about 10 MHz, "ideal" is about 20 capacitors in parallel with no copper inductance between them. No real board
  reaches that, so the size of the change says less than whether the routed value is good enough. At 30 MHz the routed
  value is 0.2 Ω or less at every logic IC except U23.1.

### Ripple on each rail

Added after the helper's run, by [`iso_ripple.py`](iso_ripple.py) (`out/iso_ripple.json`). +5V's ripple comes from
`../scripts/sim_buck.py` (20 MHz bandwidth, so without the edge spikes). PS1 and PS2 are unregulated, so whatever
ripple reaches their inputs goes on toward their outputs. `iso_ripple.py` feeds `sim/spice/isosupply.py`'s switching
model of each module (its calibration as committed there) with the mean and the 20 MHz ripple that `sim_buck.py`
finds at the module's input pin, as a triangle at the buck's 420 kHz. The loads are the heavy case: head cable
plugged, laser armed with the gate on.

| Rail | Ideal wire | As routed | C4, C5 at L1 | Matters? |
|---|---|---|---|---|
| +5V at L1.2 | 2.7 mV | 49 mV | 5.2 mV | finding No. 1 |
| +5V at PS1.2 / PS2.2 (module inputs) | 2.7 / 2.7 mV | 5.2 / 7.3 mV | 0.8 / 0.8 mV | No |
| VSYS (the Pico's input, behind D3) | 1.3 mV | 5.4 mV | 0.9 mV | No: the Pico's own regulator follows |
| +5V_H (PS1 output), total / at 420 kHz | 1.68 / 0.03 mV | 1.73 / 0.06 mV | 1.65 / 0.01 mV | No |
| +12V_L (PS2 output), total / at 420 kHz | 2.05 / 0.05 mV | 2.25 / 0.14 mV | 1.97 / 0.02 mV | No |
| +3V3_H (U30), +5V_L (U22) | at most the rail above at 420 kHz | at most 0.06 / 0.14 mV | | No |

- With no ripple at their inputs the modules' own ripple in this model is 1.63 mV (+5V_H) and 1.95 mV (+12V_L).
  The 420 kHz that the copper adds is filtered by the module's output resistance (calibrated to its load
  regulation, 1.6 Ω and 5.7 Ω) into its output capacitors. So the copper changes the isolated rails by 0.2 mV at
  most.
- The model's own ripple is smaller than a real module's switching noise. The comparison between cases is the
  result here, not the absolute level.
- The AMS1117 and 78L05 models are ideal (exact output whenever they have headroom), so they show no ripple. Their
  data sheets give ripple rejection only at 120 Hz. Their outputs are bounded by the rail they regulate from, at
  420 kHz.
- +3V3 comes from the Pico's own regulator, which isn't modeled. Its input, VSYS, carries 5.4 mV as routed.

### Transients: dips when the big loads switch

Each dip is an IC's own VCC pad minus its own ground node.

| Event (load) | Pin | Ideal | Routed round2 | Rev A | Matters? |
|---|---|---|---|---|---|
| (a) U27 drives the gate: R34 100 Ω, D11, R35, 1-3 m cable, laser 2 kΩ ∥ 20 pF; UCC27517 edges (13 ns, about 8 ns 10-90 %) | U27 VDD−GND at turn-on | 83 mV | 1041 mV | 1031 mV | No: UVLO falling is 3.9 V and the rail is 12.5 V, so the margin is above 7 V. The routed value is set by the model (an estimated 20 pF output node charged at the full peak current). |
| | U26.7 (OPA197 V+) | 83 mV | 86 mV | 70 mV | No |
| | U22.3 (78L05 in) | 83 mV | 21 mV | 30 mV | No |
| | U24.1 (DAC VDD) | 0.69 mV | 0.72 mV | 0.72 mV | No: below 1 LSB |
| | U27 ground bounce | 0 | 240 mV | 239 mV | No: within U27's 1 V input hysteresis (item 2) |
| (b) U33-U36 switch together every 250 ns (2 MHz XY2-100 clock edges) | U35.8 (worst) | 16 mV p-p | 162 mV p-p | 165 mV | No: SP3485 runs from 3.0 V; 3.234 V (AMS1117 −2 %) − 4 mV DC − 162 mV leaves 3.07 V, which is thin but inside |
| | U36.8 / U34.8 / U33.8 | 16 | 150 / 133 / 74 | 152 / 134 / 74 | No |
| | U31.16 / U32.8 / U38.8 | 16 | 4 / 2 / 7 | 4 / 2 / 6 | No |
| (c1) gate on: U13 drives GATE_DRV, then U52 drives DWELL_WIN, then U57 drives GATE_FINAL with the 6N137 LED | U13.5 | 3.2 mV max | 193 mV | 183 mV | No: 3.1 V against 1.65 V min for the LVC |
| | U52.8 / U23.1 / U57.5 | | 113 / 112 / 92 | 144 / 162 / 103 | No |
| | U53.8, U54.5, U56.5, U10.8, U12.8, U51.8 | | 9-31 | 29-57 | Item 4 |
| (c2) isolator side-1 channels every 250 ns | U23.1 / U31.1 | 0.8 mV max | 35 / 7 | 31 / 7 | No |
| (c3) ARM on (U11 with the 6N137 LED) | U11.5 / U12.8 / U10.8 | 3.7 mV max | 142 / 41 / 35 | 138 / 42 / 59 | Item 4 |

Models:
- **(b)** Each driver is a pair of 20 Ω switches with square-law ramps over 5 ns, B lagging A by 2 ns, 75 pF of PSM712
  per line, and a matched 120 Ω pair. VOD is 2.47 V in both cases. The source averages 92 mA.
- **(c)** The charge of each output into its copper C, plus 4 pF per input, plus Cpd 15 pF × VCC/2, as 2 ns
  trapezoids, plus the LED steps. For example, GATE_DRV is 2.8 pF of copper plus 4 inputs = 18.8 pF, about 87 pC.

What dominates (c): the capacitor's ESL, the ground pin and about 2 mm of track, with the source's long track far away.
Moving a capacitor 1 mm closer changes little. A second capacitor or a 0402 with lower ESL would.

## Item 2: the gate path

U20 (6N137) output → NGATE → U27 → GATE_DRV_L → R34 → GATE_OUT (D11, R35) → J3.1 → cable → laser.
- Delays run from U20's output switching. The opto's own 35-75 ns is the same in both cases and is not included.
- Values are round2. Rev A (`out/gate_path_revA.json`, same eight cases) matches within 0.2 ns and 15 mV, and has
  the same rebound at the laser (3.00 V on 3 m 100 Ω).

| Quantity | Ideal | Routed | Change | Matters? |
|---|---|---|---|---|
| U27 output on / off delay (6 V crossing) | 20.8 / 34.7 ns | 20.8 / 35.8 ns | +1.1 ns off | No |
| NGATE rise to 2.2 V at turn-off | 18.0 ns | 19.1 ns | +1.1 ns | No |
| NGATE while off / on, against IN− 1.2 V falling / 2.2 V rising | 5.03 / 0.099 V | 5.03 / 0.100 V | 0 | No: margins 3.8 V and 2.1 V, against 0.24 V of ground bounce |
| Laser 50 %, on / off, 1 m 50 Ω | 68.0 / 66.1 ns | 64.4 / 68.0 ns | −3.6 / +1.9 ns | No |
| Laser 10-90 % rise / fall, 1 m 50 Ω | 108.9 / 93.4 ns | 109.7 / 94.4 ns | +1 ns | No |
| J3.1 overshoot / rebound after off, 1 m 50 Ω | 12 / 237 mV | 17 / 263 mV | +5 / +26 mV | No |
| Laser on / off, 1 m 100 Ω | ideal did not converge | 62.6 / 55.3 ns, edges 88 / 86 ns | | No |
| Laser on / off, 3 m 100 Ω | 61.2 / 63.3 ns, edges 81 / 74 ns | 61.5 / 64.8 ns, edges 81 / 74 ns | +1.5 ns off | No |
| Laser rebound after off, 3 m 100 Ω | 2.14 V (undershoot −0.98 V) | **3.00 V** (−1.06 V) | +0.86 V | Check on the bench (below) |
| Laser rebound after off, 3 m 50 Ω | ideal did not converge | 2.33 V (−0.59 V) | | As above |

- **False or stretched gate from the copper: none found.** Every case is clean at turn-on. The copper adds about 1 ns
  to turn-off.
- **Design-level, not copper: the laser input rings at turn-off on a 3 m cable.** The input falls to 0.24 V, then
  rebounds in a 30-50 ns period to 2.1 V (ideal) or 3.0 V (routed). The approximate sequence is 2.0 → 1.9 → 3.6 → 1.3
  → 2.2 V.
  - The cause is D11's capacitance (SMAJ15A, about 0.3-1 nF) with R34 and the cable. It is near a short at the source
    end and near an open at the laser.
  - Only the routed 3 m 100 Ω case crosses an assumed 2.5 V input threshold.
  - The laser's optical response is in microseconds (spec.md), so a 30-50 ns blip should not fire it. A digital input
    that counts edges could still see one.
  - Confidence it matters: low. The cable is lossless in the model (a real cable damps this), and the laser input model
    (2 kΩ ∥ 20 pF) is a guess.
  - Bench check: a scope on the laser end with the real cable, about 10 minutes.

## Item 3: the 0-10 V output

TI's OPAx197 PSpice model ("Final 1.3") downloaded and works on its own in ngspice with PSpice compatibility:
gain-of-4 test 5.0126 V for 1.25 V in, −3 dB at 249 kHz. In the full deck, gmin and source stepping both land on a
false operating point (output 1.74 V, its overload flag set), and with `.nodeset` it ran more than 5 minutes without
converging. **The numbers below are the two-pole model** (`sim/spice/analog.py`: GBW 10 MHz, second pole 30 MHz,
Ro 375 Ω), and the JSON says so. Loop gain is by Tian's method, broken at U26's IN− pin. The method was checked on a
loop with a known gain and matched to the printed digits.

| Quantity | Ideal | Routed | Change | Matters? |
|---|---|---|---|---|
| Phase margin, 1 nF cable / 2 nF | 65.9° / 76.2° | 65.2° / 75.4° | −0.7° / −0.8° | No |
| Crossover, 1 nF | 1.64 MHz | 1.61 MHz | −2 % | No |
| Gain margin | no −180° crossing below 100 MHz | same | | No |
| Closed loop at the laser | 3.988 V/V, −3 dB 126 kHz, no peaking | same | 0 | No |
| DC at OPA_OUT / laser (mid-scale) | 5.01248 / 4.98512 V | 5.01249 / 4.98505 V | +10 µV / −67 µV | No: 1 LSB is 153 µV at the output |

- Copper: OPA_FB 8.5 mm, 0.7 pF (the stray C at IN−); OPA_OUT 22.6 mm, 95 mΩ, 14 nH; AOUT 32.7 mm, 159 mΩ, 21 nH. All
  are small against C44 22 pF, R29 49.9 Ω and D10's 0.4-1.2 nF.
- GND_L IR drop (hand estimate): `Net.path` R between the GND_L pads of U24, U25, U26, R28 and J3.4 is 0.6-1.0 mΩ.
  - Worst case, 50 mA of return current through 1 mΩ, times the gain of 4, is 0.2 mV (about 1.3 LSB). This assumes all
    of the 78L05's load returns across the analog grounds, which overstates it.
  - The gate's 9.4 mA switching gives about 9 µV.
  - For comparison, the design's own R29 drop into the laser's 10 kΩ input is 27 mV at mid-scale, about 50 mV at full
    scale (0.3-0.55 %).
  - Matters? No.

## Item 4: resets, clears and timing nodes

Hand margins, from the routed dips of item 1 (c1, c3). LVC levels are 0.8 / 2.0 V at 3.3 V.

| Node | What could reach it | Worst routed dip or bounce | Margin | Matters? |
|---|---|---|---|---|
| WD_CLR (R11 10 k / C15 100 nF → CLR of U10, U12, U51) | a VCC dip or ground bounce at those ICs | 9-59 mV (U10, U12, U51; both boards) | ≥ 2.4 V to the 0.8 V level; the RC (1 ms) also filters ns spikes | No |
| BTN_RC → U53 (74LVC3G14, Schmitt) → BTN → U56 CLK | a dip at U53 or U56 | up to 57 mV | ≥ 2.4 V; Schmitt input | No |
| PERMITS_OK → U56 D and CLR | a dip at U56 | 28-47 mV | ≥ 2.4 V | No |
| FAULT_F (R62 / C63, about 1 µs) | ns spikes | below 60 mV before the RC | Far below any threshold | No |
| 74LVC1G123 timing (U52 100 ms, U10, U12) | VCC dips only (C between pins 6 and 7, R to VCC, so ground bounce does not enter) | U52 113-144 mV, U10 up to 59 mV, U12 up to 42 mV, each lasting a few ns | A dip lowers the ratiometric threshold, which can only end a window early (fail-safe): at most 0.7 × dip / slope, so U52 about 2.7 ms early and only if the dip lands in its last 2.7 ms; U10 about 0.8 µs; U12 about 130 µs | No |

## Item 5: the long logic lines from the Pico (XY_CLK, XY_SYNC, XY_X, XY_Y; also XY_Z, GATE_REQ, WD_HB, DAC_SCLK)

Geometry, round2, measured on the board:

| Net | Copper (total) | Run | Z0 (strip formula / field solver / no B.Cu pour) |
|---|---|---|---|
| XY_CLK | 150.2 mm | A1.4 → U31.3: 147.6 mm, 141 mm of it on In2.Cu, 4 vias; TP10 stub near the end | 64 / 51 / 107 Ω |
| XY_SYNC | 145.0 mm | 97 mm on F.Cu; also goes to U10.2 at 94 mm | 70 / – / 85 Ω |
| XY_X, XY_Y | 148.2, 148.1 mm | as XY_CLK | 64 / 51 / 107 Ω |
| XY_Z | 129.0 mm | to U32.3 | 64 / 51 / 108 Ω |
| GATE_REQ | 67.3 mm | A1.11 → U13.1 | 66 / – / 104 Ω |
| WD_HB | 94.4 mm | A1.12 → U12.2, 69 mm on B.Cu; only 31 mm of that is over the In2.Cu pour | 75 / – / 120 Ω |
| DAC_SCLK | 69.0 mm | to U23.3 | 67 / – / 113 Ω |

Rev A's lines are 2-7 mm shorter. Pour coverage, measured on the filled zones: the B.Cu pour lies under 86-90 % of
the In2.Cu XY runs (XY_CLK: 126 of 141 mm), and In1.Cu under 139 of 141 mm.

### Models

- **Line** (three cases):
  - "zex": extracted with every plane;
  - "zfs": L × 0.8 and C × 1.25, which gives sim/si's field-solved 51 Ω with the same delay;
  - "zin1": In1.Cu as the only return, as if the B.Cu pour were missing under the whole run. This is a bound. The real
    line has about 10 % of its length at about 107 Ω.
- **Driver** (RP2350 pad). The data sheet gives only IOH/IOL at VDD − 0.4 V, which sets the weakest pad.
  - 4 mA setting: 50 Ω typical, 100 Ω weak.
  - 12 mA setting: 20 Ω typical, 33 Ω weak.
  - Slew slow 4 ns, fast 1.5 ns, as `sim/si/ringing.py`. These are estimates.
- **Receivers.**
  - CA-IS3740: 2 pF, VIT+ 2.0 V, VIT− 0.8 V. Data sheet rev 1.05 deleted the hysteresis line in rev 1.02, so it is
    taken as none. Absolute maximum VDD + 0.5 V = 3.8 V.
  - LVC: 4 pF.
  - Test points: 0.3 pF.

### Results, worst receiver and edge

| Case | XY_CLK, XY_X, XY_Y: overshoot | Ring-back margin to the band | Non-monotonic inside 0.8-2.0 V | Matters? |
|---|---|---|---|---|
| 4 mA slow (reset default; spec.md's setting) | 0.14 V (zfs 0.01 V; no pour 0.33 V) | +785 mV | 0 mV | No |
| 4 mA fast | 0.39 V (no pour 1.16 V, past the absolute maximum) | +753 mV | 0 mV | No with the pour |
| 12 mA slow | 0.37 V | +610 mV | 0 mV | No |
| **12 mA fast, no series R** | **1.69 V** (zfs 1.41 V, no pour 2.24 V): **past the 3.8 V absolute maximum** | **−71 mV** (zfs +192; no pour −696: rise min 1.80 V, fall max 1.50 V, a likely double clock) | 0 mV | **Yes if firmware ever selects it** (it doesn't: see the ratings) |
| 12 mA fast + 22 Ω | 0.66 V (past the absolute maximum) | +665 mV | 0 mV | Not enough |
| 12 mA fast + 33 Ω | 0.29 V (zfs 0.00; no pour 1.08 V) | +773 mV (no pour +450) | 0 mV | Fixes it |
| 12 mA fast + 47 Ω | 0.00 V | +800 mV | 0 mV | Fixes it, slowest edge |
| 4 mA weak (100 Ω) | 0.00 V | +800 mV | **2.7 mV** (XY_CLK at U31.3, zfs; 0.4 mV on XY_X), 1.9 ns in the band | No: smaller than the receiver's supply noise (7 mV, c2) |
| 4 mA weak + 47 Ω | 0.00 V | +800 mV | 0 mV, 2.3 ns in the band | No |

- XY_SYNC and XY_Z behave like XY_CLK: 12 mA fast without series R gives 1.59 V and 1.65 V of overshoot and ring-back
  margins of +64 mV and −47 mV.
- GATE_REQ: at 12 mA fast, 0.80 V overshoot with a +421 mV margin; at 4 mA slow, 0.05 V.
- WD_HB: at 12 mA fast, 1.16 V with +167 mV (no pour −330 mV); at 4 mA slow, 0.10 V.
- DAC_SCLK: at 12 mA fast, 0.65 V with +449 mV.

**Answer to the question asked.** At the default 4 mA slow drive, no line goes back through the 0.8-2.0 V band, and
the overshoot stays inside the CA-IS3740's absolute maximum. The incident step from a weak 100 Ω pad into a 51 Ω line
lands mid-band, so that corner spends about 2 ns there. Its largest wiggle is 2.7 mV, below the receiver's own supply
noise.
- The risk is 12 mA fast drive, which is not the default. It overshoots to 4.7-5.0 V, about 1 V past the absolute
  maximum. Its ring-back comes back into the band by 70 mV on XY_CLK's fall edge as extracted, and by 0.7 V where a
  line runs without the B.Cu pour. On XY_CLK that is a possible double clock, putting a wrong bit in the scan position.
- A 33 Ω series resistor at the Pico's pins 4-7 (and 9, 11, 12, 14 if wanted) fixes every case. The alternative is to
  keep the firmware at 4 mA slow, as spec.md says, and add a check in the firmware's pad setup.

**Earlier work** (`sim/si/ringing.py`, `rs422_routed.py`, `routed_geometry.py`, README §(b2)) covered these lines on rev A:
- lossless lines with field-solved Z0: In2.Cu 51.3 Ω, F.Cu 58.4 Ω, B.Cu 58.7 Ω;
- drivers of 50 Ω / 4 ns and 25 Ω / 1.5 ns;
- 4 pF loads;
- ring-back checked through VIH on the rising edge only.

It found 1.0-1.1 V of overshoot at 12 mA fast with no recrossing, and recommended 33 Ω. This work agrees at the default
setting and on the 33 Ω fix. It adds three things:
- the falling edge, where the ring-back reaches 0.87 V against 0.8 V;
- the stiffer 20 Ω typical pad;
- the measured pour coverage on round2.

Neither study models the Pico's or the isolator's ESD clamps, which would cap the overshoot at about 0.5-0.7 V past the
rail and absorb part of the ring. Neither models line loss either.

## Ratings (by `ROUNDS.md`)

- **Must-fix (the board could fail): none.**
- **Should-fix: none from the copper.**
- **Later: the long Pico lines at 12 mA fast drive.** This simulation first rated it should-fix. The review rates it
  later, because nothing selects that drive:
  - The firmware on PR 556's branch leaves the pads at the reset default. `xy2-100/firmware/pico/xy2_100.pio:89` says
    "CLK, SYNC, X, Y, Z, GATE out and STATUS in, all on the PIO (at the pads' default 4 mA, slow slew: spec.md §3a)",
    and `pio_gpio_init()` sets only the pin function. The scan controller's README (line 518) gives the same rule.
  - At that setting every line is clean: 0.14 V of overshoot and +785 mV of ring-back margin.
  - New against the earlier study: at 12 mA fast the *falling* edge rings back to 0.87 V against V_IL's 0.8 V, so
    `sim/si/summary.py`'s "no double edge at 12 mA fast slew" holds for the rising edge only.
  - Fix: 33 Ω series resistors at A1 pins 4-7 (GP2-GP5: CLK, SYNC, X, Y) and pin 9 (GP6, Z) in round 3, as the
    earlier study also proposed, and a start-up check in the firmware that reads back the pad drive and slew of the
    outputs GP2-GP6, GP8 and GP9 (firmware pin map, `main.c:14-17`).
  - Confidence: medium. The pad impedance and edge rates are estimates; the data sheet gives no output impedance.
    Clamps are not modeled, and the line is lossless.
- **Nice to fix in round 3:**
  - Move C37 next to U23 pin 1. It is 24 mm, 14.5 nH and 4 vias away today. U23.1 is the worst real supply pin
    (1.55 Ω at 30 MHz, 112 mV in c1). It is not a failure: CA-IS3741 VDD1 runs from 2.5 V.
  - C27-C29 are about 10 mm from U34-U36, which is why the (b) dips are 133-162 mV.
- **Bench check (design-level, not copper):** the laser input on a 3 m cable at turn-off (item 2). Confidence it
  matters: low.

## Notes on the copper tools (`../scripts/`, not edited)

- `Net.path(weight="l")` on a poured net can wander: plane spans have L = 0, so the "lowest L" path may take a long
  detour through a pour. One example is U57.2 → C72.2 by a 172 mm path. Weight by length for ground and pour nets.
- `extract.py` uses the microstrip-in-air formula with εr 4.4 for In2.Cu strips. It gives 64 Ω where sim/si's field
  solve gives 51 Ω (stripline between two planes). `xy_lines.py` runs both.
- With `planes=["In1.Cu"]` only, In2.Cu and B.Cu tracks get L for a 1.07-1.28 mm height. That is an upper bound, and
  the planes-all run brackets it.
- Plane spans get zero L, so ground-plane inductance between two pins is missing from the routed results (see the
  return-path assumption above).

## Reproduce

From this folder, with KiCad 9's `pcbnew` Python and ngspice 45 or later:

```
python3 rails.py all                       # out/rails_round2.json, out/rails_revA.json   (about 10 s each)
python3 rails.py round2 --planes-all       # out/rails_round2_planes_all.json
python3 gate_path.py all                   # out/gate_path_<board>.json (some ideal cases time out at 90 s; recorded as failed)
python3 aout.py all                        # out/aout_<board>.json (two-pole model unless --model points at TI's OPAx197.LIB)
python3 xy_lines.py all                    # out/xy_lines_<board>.json (a few minutes)
python3 iso_ripple.py                      # out/iso_ripple.json (about a minute; needs out/buck_round2.json)
```

`simlib.py` holds the shared models: capacitors, sources, loads, ground pins and the case switch.

Downloads (public; kept out of the repo):
- TI OPAx197 PSpice model, <https://www.ti.com/lit/zip/sboma34d>: `OPAx197.LIB`, sha256
  `fc5b020e63346e511bd808bf41c856b0150b000bcf8a41fe00eeececb1f422a5`.
- Chipanalog CA-IS3740 data sheet, rev 1.05, from LCSC: sha256
  `fd7bb5373a55db4c54b01da61abab0454bb6841799568b9fc51f3210bc4042fb`.
