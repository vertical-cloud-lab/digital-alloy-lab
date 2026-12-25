# STUDY ONLY, NOT FOR ORDERING: scan controller with its vias moved off the pads

**The board we ordered is [`../kicad/scan-controller.kicad_pcb`](../kicad/scan-controller.kicad_pcb), and nothing here changes it.** This is a look back: could the vias JLCPCB paused the order for have been moved without redesigning the board? Yes. We may never make this version. Its silkscreen title reads "STUDY - DO NOT ORDER".

![U57 before and after](out/before-after-u57.png)

## Result

| | Ordered board | Study board |
|---|---|---|
| Vias in solder pads (outside U1's four thermal vias) | 290 | **0** |
| KiCad check with the "no via in SMD pad" rule | fails | **passes** |
| Unconnected items, shorts | 0 | 0 |
| JLCDFM "via placed within a pad", top copper | 203 | 32, all at the mounting holes |
| Vias | 343 | 351 |
| Track length | 4,840 mm | 5,351 mm |

All 226 parts, 780 pads and pad nets are identical (`compare.py`).

## How it got there

1. **Nearest free spot.** Each via moves to the closest place that is clear on all four layers, joined to its pad by a short track: 281 of 290. KiCad then showed that some sat under the Pico's paste openings, which I had missed. Avoiding those left 277.
2. **Maze router** for the boxed-in ones, including U57 (the final laser gate) and the DAC lines: 284.
3. **Push neighbors aside.** Tracks in the way are cut and rerouted: 289.
4. **Try another way out** when a neighbor can't be rerouted: 290.
5. **JLCDFM on the result.** It showed vias very close to pads, and my script had let five touch their own pads. Now all keep at least 0.10 mm.

## Checks rerun on this layout (2026-12-24, all simulated)

| Check | Ordered board | Study board |
|---|---|---|
| JLCDFM assembly check, "lead to hole distance" | 268 | 4 (U1's intended thermal vias) |
| Circuit (six ngspice sets) | the netlist is unchanged | same results as in [`../sim/spice`](../sim/spice/) |
| RS-422 legs / worst skew | 18-31 mm / 67 ps | 22-35 mm / 84 ps |
| Worst crosstalk, share of its limit | 40 % | 41 % |
| Worst ringing, strongest pin setting | 1.11 V | 1.13 V |
| Temperatures, all cases | | within 0.3 K |
| Isolation capacitance and gaps | | no change |

The ordered board's committed numbers were reproduced first with the same setup.

## What is left

- One GND via's hole is 0.03 mm from D5's pad 1. It isn't in the pad, so the rule used here (0.01 mm) allows it. A 0.10 mm rule would not.
- JLCDFM still marks 6 "pad spacing" results red. Each is a via 0.10 mm from its own pad and already joined to it, so a bridge there does nothing.
- One 0.1 mm leftover track end and two thin copper slivers (KiCad warnings).
- Two supply stubs are 0.3 mm wide, narrower than their net class: R4 (100 kOhm) on +24 V and U52 on +3V3. Both carry very little current.
- **Not done:** nobody has reviewed this layout. That would be needed before making it.

## Rebuild

With KiCad 9's Python: `move_vias.py`, then `compare.py`. Check with `kicad-cli pcb drc --severity-error --exit-code-violations scan-controller-STUDY.kicad_pcb`. Every move is listed in `out/move_vias.json`.
