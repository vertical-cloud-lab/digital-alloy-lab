# Scan controller rev A1: what the board looks like with the known problems fixed

A study. Rev A, the ordered board, is unchanged, and nothing here has been ordered.

| Round | What it changes | State |
|---|---|---|
| 1 | Moves 291 vias out of or away from pads | [`study-vias-off-pads`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/study/scan-controller-vias-off-pads/desktop-lpbf/fast-track/control/scan-controller/study-vias-off-pads) |
| 2 | Terminal holes at the maker's size (J1 1.6 mm, J3 and J4 1.4 mm); no solder paste on the Pico's two unused USB test pads | [`round2/`](round2/), laid out and checked |
| 3 | A second, separate path to the laser gate, and other circuit fixes | [`round3/`](round3/), circuit simulated, **not laid out** |

## Round 2 checks (2026-12-25)

- KiCad: 0 rule errors, 0 unconnected, 0 schematic mismatches. Same parts, positions and nets as rev A.
- No via within 0.10 mm of a surface-mount pad (rev A: 291).
- Simulated: crosstalk 47 % of its limit and temperatures the same as rev A (57 °C hottest in 25 °C air, 75 °C in 44 °C air, typical load).
- JLCDFM assembly check, "lead to hole distance": 4 results, down from 268. They are the thermal vias meant to be under U1.
- `assembly_checks.py` fails `paste` for the two test pads left bare on purpose. Its DRC step can't run on Windows, so DRC was run separately.
- Left over: one 0.1 mm track end at (81.18, 30.10) and two slivers on In2.Cu.

## Round 3 circuit

[`circuit_a1.py`](round3/circuit_a1.py) edits `design.py`'s part list, and [`faults_a1.py`](round3/faults_a1.py) runs the solder-fault study on it. To run them, put `circuit_a1.py` beside a copy of `kicad/` and `sim/`, and `faults_a1.py` in `sim/spice/`.

- **Rev A:** a bridge between U57 pins 4 and 5 turns the gate on with no request.
- **Round 3:** no simulated single fault does that, except Pico pins 11 and 12 (GATE_REQ and WD_HB) shorted together, where the result depends on which output is stronger. Proposed fix: set GP8 to 12 mA drive and GP9 to 2 mA.
- 33 faults are still rated dangerous in the worst case. The others need a second condition (firmware hangs, or O2 or valve status is lost), so they need a start-of-day test.
- U27 pins 4 and 5 bridged: the simulation did not finish. Not resolved.
- [`faults.jsonl`](round3/faults.jsonl) is from before R81-R84 (1 MΩ pull-ups) were added. In spot checks those did **not** fix an open R51 or R52.
- Not in the circuit yet: gate readback through 1 kΩ to GP6, 1 kΩ on GP14, a GND_L tie to chassis at J3 (4.7 nF 1 kV in parallel with 1 MΩ), WD_HB off the bottom layer.
- U50's part (C16360) showed no stock at JLCPCB on 2026-12-24. The UMW SN74LVC1G02DBVR (C7394016) is a candidate; its pinout is unchecked.

`edison/` holds three literature questions, and `review/` the reviews asked for on the pull request.
