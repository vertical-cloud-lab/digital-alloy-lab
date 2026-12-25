# Best-practices review of the rev A1 study (work in progress, 2026-12-25)

What experienced board designers check, collected from the web with a source for each item, and the round 2 board and
round 3 circuit held against it. Asked for on PR 653. This file is a stub until the checklist is in; the first results
are below.

## Checked so far (verified here with KiCad 9.0.8 on Linux)

| What | How | Result |
|---|---|---|
| Round 2's DRC | `kicad-cli pcb drc --schematic-parity --severity-all` on a copy of `round2.kicad_pcb` beside rev A's schematic | 0 errors, 0 unconnected, 0 parity issues; 100 warnings (85 silkscreen over copper, 12 silkscreen near the edge, 2 copper slivers, 1 dangling track end) |
| Round 2's Gerber zip is a plot of round 2's board | [`scripts/replot_compare.py`](scripts/replot_compare.py): re-plot with rev A's `export.py` options and compare line by line, comments aside | 13 of 13 files identical ([`out/replot_compare.json`](out/replot_compare.json)) |
| Round 2 has rev A's parts, positions and nets | [`scripts/compare_boards.py`](scripts/compare_boards.py) on both boards | 226 footprints, none moved or changed; pads differ only at J1, J3, J4 (holes and width) and A1's TP2 and TP3 (no paste) |
| No copper in the isolation bands | [`scripts/check_layout.py`](scripts/check_layout.py) | 0 hits in 15 keep-outs; at least 3.50 mm between every pair of ground pours on every layer pair |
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
