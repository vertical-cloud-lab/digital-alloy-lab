# Best-practices review of the rev A1 study (work in progress, 2026-12-25)

What experienced board designers check, collected from the web with a source for each item, and the round 2 board and
round 3 circuit held against it. Asked for on PR 653. This file is a stub until the checklist is in; the first results
are below.

## First summary (08:10 UTC)

**Nothing found so far should stop an order.** The checklist itself (330 items collected from four searches, a fifth
still running) is not merged yet; this is what the first passes over round 2 and the round 3 circuit show.

### Worth settling before a reorder

| # | Where | What goes wrong | How sure | Smallest fix |
|---|---|---|---|---|
| 1 | Order form: surface finish | The board is specified with lead-free HASL. JLCPCB's own finish guide suggests ENIG from 0.5 mm pitch down, while saying there is no fixed limit. U10, U12, U51, U52 and U53 (all in the laser permit logic) are 0.5 mm pitch VSSOP-8 with 0.15 mm between pads. Uneven HASL pads make solder bridges there more likely, and a bridge in that logic is the fault the solder-fault study is about. | Verified: JLCPCB's page read today; pitch and gaps measured with [`scripts/check_fab.py`](scripts/check_fab.py). How often HASL bridges at 0.5 mm is not known. | Order ENIG. On the five rev A boards (HASL), look at those five parts under a magnifier before power. |
| 2 | Round 3: R73-R76 (100 kΩ in series with the Pico's IN1-IN4 inputs) | Erratum RP2350-E9: on A2 chips an input pad that passes through 0.8-2.0 V sources about 120 µA and stays near 2.2 V unless pulled low through 8.2 kΩ or less. Through 100 kΩ the four inputs would read high (not OK) whatever the optocouplers do. A3 and A4 chips are fixed; a Pico 2 bought now can carry either. The ordered board and round 2 are not affected: every Pico input is driven by a logic output, an isolator, an optocoupler against 10 kΩ, or through 1 kΩ. | Verified in the RP2350 data sheet (appendix D.5.1, read here) and against `design.py`'s net list. | Read the chip marking on the Picos that arrive (it ends in A2 or A4). In round 3, require A4, or have firmware switch each input's buffer on only while reading it (the data sheet's workaround). |
| 3 | A reorder of round 2 as it stands | Round 2 changes only the vias, three terminal-block holes and two paste openings (verified by comparing the boards). The other items on the Dec 23 review's "next revision" list are still on it: J2's footprint variant (9.90 mm, the part is 7.70 mm), CHASSIS 0.30 mm from GND_H, MH1 and MH4 with no net, R20 and R29 in 0603, no pin names at J3 and J4, the LED pad-1 convention, IN4's range, U22's dropping resistor and C64's series resistor. | Verified on the board file for the first five; the others from `design.py`. | A scope decision, not a fault of round 2. |

### Layout items for the next layout pass (none stops the board working)

- **Buck output capacitors** 173-178 mm from the inductor: see below.
- **Silkscreen:** 227 of 248 texts are 0.8 mm high with 0.12 mm strokes. JLCPCB's minimum for its standard legend is
  1.0 mm and 0.15 mm (capabilities page and silkscreen post, both read today). Expect blurred designators.
- **Clamp diodes on a branch:** on CLK_N, SYNC_N, X_P, AOUT and GATE_OUT the TVS hangs 4-11 mm off the path from the
  connector pin to the part it protects; on the other seven lines the path runs through the TVS pad (0-1.8 mm).
  Measured on the copper ([`out/fab_round2.json`](out/fab_round2.json)). It matters only for fast ESD edges.
- **Bypass capacitors at the wrong pin:** U23's logic-side capacitor C37 sits at pins 7 and 8, and its supply pin 1 is
  6.7 mm from the nearest capacitor. U34-U36 have theirs by pin 3; the supply pin 8 is 6.3 mm away. U30's input and
  output capacitors are 12.8 and 7.5 mm from its pins.
- **Seven vias** are 0.10-0.13 mm from a pad of their own net (table below).

### Still open

- **Field inputs IN1-IN3** have no resistor across the optocoupler LED, so they turn on at a fraction of a milliamp
  (estimate, not measured). With dry contacts this is fine; a leaky source would read as "OK".
- **Head-side ground:** SCANLAB's pin-out sheet for the hurrySCAN 20/25/30 gives the DB-25 no ground pin, so GND_H is
  referenced to the head only through 1 MΩ and 4.7 nF to chassis. Measure the common-mode voltage at first power-up.

## Checked so far (verified here with KiCad 9.0.8 on Linux)

| What | How | Result |
|---|---|---|
| Round 2's DRC | `kicad-cli pcb drc --schematic-parity --severity-all` on a copy of `round2.kicad_pcb` beside rev A's schematic | 0 errors, 0 unconnected, 0 parity issues; 100 warnings (85 silkscreen over copper, 12 silkscreen near the edge, 2 copper slivers, 1 dangling track end) |
| Round 2's Gerber zip is a plot of round 2's board | [`scripts/replot_compare.py`](scripts/replot_compare.py): re-plot with rev A's `export.py` options and compare line by line, comments aside | 13 of 13 files identical ([`out/replot_compare.json`](out/replot_compare.json)) |
| Round 2 has rev A's parts, positions and nets | [`scripts/compare_boards.py`](scripts/compare_boards.py) on both boards | 226 footprints, none moved or changed; pads differ only at J1, J3, J4 (holes and width) and A1's TP2 and TP3 (no paste) |
| No copper in the isolation bands | [`scripts/check_layout.py`](scripts/check_layout.py) | 0 hits in 15 keep-outs; at least 3.50 mm between every pair of ground pours on every layer pair |
| Zone fills are current | [`scripts/check_more.py`](scripts/check_more.py): refill in memory and compare areas | No zone changes (16 zone layers) |
| Every via is covered by solder mask on both sides | same script | 351 of 351 |
| Solder-mask dams at the 0.5 mm pitch parts | [`scripts/check_fab.py`](scripts/check_fab.py) | 0.15 mm between pads with no mask expansion; JLCPCB's minimum is 0.10 mm |
| The DB-25's pins | same script, against SCANLAB's pin-out sheet as summarized in the research notes (to be re-read) | Pins 1-6 and 14-19 carry the six pairs; 7-13 and 20-25 are open; the shell is CHASSIS |
| Carrier copper under the Pico 2's test points | [`scripts/check_pico_tp.py`](scripts/check_pico_tp.py), positions from the Pico 2 data sheet's Figure 5 | The footprint has pads for six; the seventh (new on the Pico 2) has nothing on the top layer within 0.5 mm ([`out/pico_tp_round2.json`](out/pico_tp_round2.json)) |
| Vias and surface-mount pads | [`scripts/check_vias.py`](scripts/check_vias.py) | No unlocked via hole within 0.10 mm of a pad. 7 holes are 0.10-0.13 mm from a pad of their own net (U41-U44 pin 4, U10 pin 8, U51 pin 2, U12 pin 3) and 11 more are 0.15-0.16 mm ([`out/vias_round2_summary.json`](out/vias_round2_summary.json)) |

## First finding: the buck's output capacitors are 173-178 mm of track from its inductor

C4 and C5 (2 × 22 µF, the LM5164's output capacitors) sit beside the unfitted regulator U2 at the far end of the board.
From L1's +5V pad the copper runs 62 mm to C33 (10 µF, PS2's input), 106 mm to C18 (10 µF, PS1's input) and 173 and
178 mm to C4 and C5, all on 0.4 mm track ([`scripts/power_net.py`](scripts/power_net.py), measured). `gen_pcb.py`
places a passive next to an already-placed part on its net, and for +5V that was U2. The same is true of rev A.

The layout review in [`../layout/buck/`](../layout/buck/) found this independently, measured the same path lengths
and simulated it: about 46 mV peak to peak at the buck's output against 4 mV with the capacitors at L1, and a stable
loop. A hand estimate here agrees (0.3 A of ripple current through 0.086 Ω and 20 nH to a 5 µF capacitor at 420 kHz
gives 40-50 mV). So it costs ripple, not function: fix it in the next layout, and scope +5V at L1 on the rev A boards.
