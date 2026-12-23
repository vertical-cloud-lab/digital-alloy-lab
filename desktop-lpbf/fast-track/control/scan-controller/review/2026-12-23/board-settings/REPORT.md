# Board settings: does any trace need a specified stackup?

**No.** Order it as 4 layers, 1.6 mm, 1 oz outer, 0.5 oz inner, lead-free HASL, with no stackup specified. Nothing on
this board is impedance-controlled, no trace's function depends on the dielectric thickness, and the heaviest current
on an inner layer is within what 0.5 oz carries. The one stackup-sensitive question, the isolation between domains
through the board's thickness, is answered in `../netlist/REPORT.md` (cross-layer overlap between domains).

## What the released files say (measured)

| Item | Released files | Order |
|---|---|---|
| Copper layers | `F_Cu.gtl` = `Copper,L1,Top`, `In1_Cu.g1` = `Copper,L2,Inr`, `In2_Cu.g2` = `Copper,L3,Inr`, `B_Cu.gbl` = `Copper,L4,Bot` (Gerber X2 attributes and Protel extensions agree, so the inner-layer order can't be swapped) | 4 layers |
| Thickness | job file: `BoardThickness` 1.6 | 1.6 mm |
| Outline | `Edge_Cuts.gm1`: X 0 to 166.0 mm, Y −100.0 to 0 mm (166.1 × 100.1 in the job file, which includes the line width) | |
| Drills | PTH only: 0.30 mm (339 vias, 0.6 mm pad), 0.40 mm (4 vias, 0.8 mm pad), 0.5, 1.0, 1.2, 1.4 and 3.2 mm component holes. The NPTH file is empty. | 0.3 mm is JLC's smallest hole at the standard price |
| Design rules in the job file | minimum line 0.2 mm, pad-to-pad and track-to-track 0.15 mm | well inside JLC's 4-layer capability |
| Bottom side | `B_Paste` has no flashes or draws; all 190 CPL rows are `Top` | single-sided assembly |
| Job-file stackup | 0.48 mm FR4 × 3 and 35 µm on all four copper layers: KiCad's defaults, not a requested stackup. JLC builds to the order form, not the job file. | 1 oz / 0.5 oz |

The 16 files in the zip are byte-identical to `kicad/out/gerbers/` at `8252cc3`.

## Why no trace needs a specified stackup

From the board (`kicad/scan-controller.kicad_pcb`, segment lengths summed per net, measured):

- **RS-422 pairs** (`CLK_P/N`, `SYNC_P/N`, `X_P/N`, `Y_P/N`, `Z_P/N`, `ST_P/N`): 0.25 mm wide, 17.7 to 30.8 mm long,
  between the SP3485s and the DB-25. The impedance that matters is the cable's and the head's 100-120 Ω
  terminations. On the board, these runs are tens of millimeters at a 2 MHz clock, short next to the edges' rise
  distance (estimate: a 10 ns edge spans about 1.5 m of FR4), so the board traces act as lumped wires whatever the
  dielectric.
- **XY2-100 lines on the LOGIC side** (`XY_CLK`, `XY_SYNC`, `XY_X`, `XY_Y`): 0.2 mm, about 140 mm, mostly on In2.Cu.
  They are the longest single-ended runs and the only ones where ringing could matter (the spec asks for the
  RP2350's default 4 mA slow-slew pads, `design/spec.md` §3a). A different stackup changes their impedance, not
  their length. JLC's thinner-prepreg stackups put In2.Cu closer to B.Cu, which lowers the impedance. With a weak,
  high-impedance driver, that damps the ringing rather than adding to it (estimate). So the default stackup can't
  make them worse than the case already simulated with JLC04161H-7628.
- **No USB or Ethernet pairs are routed.** USB is the Pico 2's own micro-USB. The W5500 header J6 is not fitted, and
  its SPI lines are slow single-ended signals.
- **Analog and gate nets** (`AOUT`, `GATE_OUT`, `DAC_OUT`, `OPA_*`) are short. They are DC-to-50 kHz signals.

## Inner-layer currents at 0.5 oz (estimate, IPC-2221 internal-trace chart, which is conservative)

| Net | On inner layers | Current | Result |
|---|---|---|---|
| `+5V` | 0.4 mm on In2.Cu, 87 mm | 0.35 A typical, 0.5 A with the W5500 (spec §1) | about 0.2 Ω, so about 0.07-0.1 V of drop; 10-20 °C rise at 0.5 A by IPC-2221, less by IPC-2152. Fine. |
| `+24V` | 0.6 mm on In2.Cu, 51 mm | 0.09-0.16 A from 2.1-3.8 W (thermal model); up to about 1 A until F1 opens on a fault | negligible in normal running; brief only on a fault |
| `+3V3`, `+3V3_H`, `+12V_L`, `+5V_L` | 0.2-0.4 mm on In2.Cu | tens of mA | negligible |
| Ground planes (In1.Cu) | planes | return currents | fine |

1 oz inner copper would halve the `+5V` drop, but nothing needs it.

## Notes for the order form (not stop-ship)

- **Fine pitch on HASL.** The 0.5 mm-pitch VSSOP-8 parts (U10, U12, U51, U52, U53) and the 0.65 mm VSSOP-8 (U24) are
  the finest pitch on the board. JLC assembles 0.5 mm pitch on lead-free HASL routinely. ENIG gives flatter pads if
  the price difference is small, but it isn't needed.
- **Impedance control: leave it off.** It would only add cost.
