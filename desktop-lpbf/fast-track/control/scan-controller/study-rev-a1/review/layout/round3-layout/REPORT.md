# Round 3 laid out on top of round 2 (layout review, item 7)

**It routes.** `round3.kicad_pcb` is round 2's board with round 3's 25 new parts placed in free space and wired. KiCad's
DRC gives **0 errors and 0 unconnected items**, and no round 2 part, pour, rule area or drawing moved. It has 102
warnings against round 2's 100; the two extra are the reference texts of R74 and C76 lying over copper.

**How to read this.** The round log ([`../../../ROUNDS.md`](../../../ROUNDS.md), 09:15 UTC) now says to drop round 3's
circuit as drawn, after the gate review. So this board is not a candidate to order. It answers the question that was
asked (do 25 more parts fit and route on round 2 with everything else fixed: yes), it shows what that costs, and its
scripts place and route parts on a fixed board and can be reused for round 4.

The layout was made by a helper session of this review with the scripts in this folder. The section
[Checked independently](#checked-independently) is the reviewer's own check of the finished board, with different
code.

It did not get stuck, but the result has three costs:

1. **Round 2's copper had to be cut.** Of round 2's 2,013 tracks and vias, 16 are deleted and 41 carry a new net; 4 of
   those 41 are also shortened. Three of the four cuts are on the inner layer In2.Cu, so a built round 2 board cannot
   be turned into this one by adding parts.
2. **Channel A's input resistors are at the wrong end of their tracks.** R77, R78, R81 and R82 belong at U50's inputs,
   and there is no room there (finding 1). They sit at the optocouplers, so IN1_A and IN2_A run 59 mm and 82 mm behind
   100 kΩ, side by side at 0.15 mm for 47 mm.
3. **U58 and U61 have their decoupling capacitors 5.2 mm of track from the supply pin**, against 1.7 and 1.8 mm for U60
   and U59 (finding 2).

Channel A is round 2's gate chain (U50, U55, U56, U57, U13). Channel B is the second chain that round 3 adds (U60, U58,
U61, U59); it drives round 2's arm path (R13, U21, Q2). "Re-netted" means copper left where it is and given another
net. Numbers are from the run of 2026-12-25, 09:16 UTC.

![Signal copper of the whole board. White edge: added in round 3. Yellow edge: round 2 copper with a new net. Dim: unchanged.](img/round3_new_copper.png)

KiCad's own render of the top side is `img/round3_top.png`.

## Files and how to run them

| File | What it is |
|---|---|
| `round3.kicad_pcb`, `round3.kicad_pro`, `round3.kicad_dru` | The board. The project and rule files are byte copies of round 2's |
| `build_round3.py`, `r3lib.py` | Build the board from `round2/round2.kicad_pcb` in about 25 s. `r3lib.py` holds the maze router |
| `check_round3.py` | Every check in the "Checks" table below, about 30 s. Exits 1 if one fails |
| `render_round3.py` | The images in `img/` |
| `out/drc_round3.json`, `out/drc_round2.json` | KiCad's DRC reports, same command for both boards |
| `out/check_round3.json` | Results of all checks; the netlist comparison is under `netlist` |
| `out/edits_to_round2.csv` | Every round 2 item that changed, with the reason |
| `out/adjacency.csv` | Every close pair of nets that matters for the two channels (118 rows) |
| `out/new_parts.csv` | Position, rotation and LCSC number of the 25 new parts |
| `out/build_log.json` | The build's own record of edits, routes and vias |
| `verify/` | The reviewer's independent check: `SUMMARY.txt` and each result as JSON |

    python3 build_round3.py
    python3 check_round3.py
    python3 render_round3.py
    bash ../scripts/check_round3.sh round3.kicad_pcb <scratch dir> verify

They need KiCad 9's `pcbnew` module and `kicad-cli`, plus numpy, scipy, shapely and matplotlib (and gerbv for the last
one). The build reads `round2/`, `round3/` and `kicad/` and writes only beside itself.

## Checked independently

Done by the reviewer on the finished board, with the review's own scripts (`../scripts/check_round3.sh`), which share
no code with the build or with `check_round3.py`. Results are in [`verify/`](verify/SUMMARY.txt).

| Check | How | Result |
|---|---|---|
| The reference netlist is right | `../scripts/round3_netlist.py` writes the netlist from `kicad/design.py` and `round3/circuit_a1.py` alone. Proof of the method: the same code on `design.py` alone against rev A's schematic netlist | 649 connected pins both ways, same grouping, no name differs. Round 3: 251 parts, 714 connected pins, 145 nets |
| KiCad DRC, with parity against rev A's schematic | `kicad-cli pcb drc --schematic-parity` | 0 errors, 0 unconnected. 35 parity messages, and they are exactly round 3's change list: the 25 new parts, the 9 re-netted pins, R33's value. Nothing else |
| Every pad's net | Board read part by part and pad by pad against the reference | 251 parts, 785 pads with a pin, 0 differences. An error planted in the reference (R70 pin 2) was reported |
| Netlist from the Gerbers alone, vector | The board plotted with `export.py`'s options; copper overlap per layer joined by plated holes; compared with the reference | 145 nets, 714 pins, 192 copper groups, **0 shorts, 0 opens** |
| Netlist from the Gerbers alone, bitmap | gerbv at 20 µm per pixel, pixel connectivity | 145 nets, 714 pins, 0 shorts, 0 opens |
| What happened to round 2's copper | Round 2 and round 3 compared object by object, by position and net | 1,611 of 1,662 tracks unchanged. The 51 that are gone or re-netted are all on nets round 3 re-nets (IN1 16, IN2 15, ARM 7, IN4 5, GATE_REQ 4, NARM 3, IN3 1). 345 of 351 vias unchanged. No footprint moved, turned or changed, apart from R33's value. Added: 231 tracks (163 top, 57 In2, 11 bottom) and 30 vias. This agrees with the build's own count: 14 tracks deleted and 37 re-netted make 51; 193 new, 37 re-netted and 1 split piece make 231 |
| Isolation | Smallest copper gap per pair of domains on each layer, from the Gerbers | The same as round 2 for every pair. No net has copper in two domains |
| Spacing | From the Gerbers | Smallest different-net gap 0.15 mm on every layer, via ring 0.149 mm, holes 0.265 mm apart, hole to other-net copper 0.30 mm, copper 0.65 mm from the edge: all as round 2 |
| Vias near pads | From the Gerbers | 376 vias. The 18 with a hole under 0.20 mm from a pad are round 2's own 18 (main report, finding 3); no new via is among them |
| JLCPCB's published limits | Each row of its capability table measured from the board (`../scripts/jlc_table.py`), and KiCad's rule engine with the limits as its rule file (`../scripts/jlc_drc.py`) | No row under a limit ([`verify/jlc_table.json`](verify/jlc_table.json)); 0 hits on copper, holes, rings or the edge. The silkscreen rules fire as on round 2 |
| Mounting holes, sharp corners, pours | `../scripts/mounting_holes.py`, `sharp_corners.py`, `refill_check.py` | The mounting holes are as in round 2 (main report, finding 11). 72 track corners sharper than 90°: round 2's 67 and 5 from the new routing. The pours are current: a refill changes one pour's point list and no area |
| Courtyards, and via holes against the paste apertures | `../scripts/courtyards.py`, `../scripts/via_under_paste.py` ([`../out/via_under_paste.json`](../out/via_under_paste.json)) | All 251 footprints have a courtyard and no two overlap, by this review's own geometry code. Only U1's four thermal vias are under printed paste, as in round 2 |
| The build is repeatable | `build_round3.py` run again in a scratch copy of the tree | Same tracks, vias, parts, pads, drawings and zone fills as the board in this folder. `check_round3.py` there: 0 failed checks |

The via fixes of round 2b are not in this board: it starts from round 2 as the request said.

## Where the new parts went

| Parts | Where | Close-up |
|---|---|---|
| R73 to R76, the 100 kΩ read-back resistors | At the Pico's pads 29, 31, 32 and 34 | `img/closeup_pico_readback.png` |
| U60, C73, R79, R80, R83, R84 (channel B's inputs) and R77, R78, R81, R82 (channel A's) | Beside the optocoupler outputs, x 107 to 129 mm, y 38 to 43 mm | `img/closeup_u60_inputs.png` |
| U58, U61, C74, C77 (channel B's permit gate and latch) | x 104 to 109 mm, y 28 to 32 mm | `img/closeup_u58_u61_permit.png` |
| U59, C75, R70, R71 (channel B's output gate and the two 1 kΩ on GATE_REQ) | East of TP16, x 94 to 102 mm, y 16 to 21 mm | `img/closeup_u59_gate.png` |
| D12, R72, C76 (the clamp's gate network) | At Q1 on the laser island | `img/closeup_laser_clamp.png` |

`img/closeup_u50_end.png` shows U50, where nothing could be placed. Exact positions and rotations are in
`out/new_parts.csv`.

The positions suggested in `round3/circuit_a1.py` could not be used. U58 at (74, 45) lands on U21's and D61's pads,
U59 at (82, 45) on U21's, and U61 at (90, 45) on U23's. Only U60 at (66, 45) is clear of pads.

## What changed in round 2's items

Round 3 gives nine existing pads a new net and changes R33 from 10 kΩ to 1 kΩ. Round 2's copper on those pads had to
be removed, cut or renamed:

| Pads re-netted by round 3 | Deleted | Re-netted in place | Of those, shortened | Why |
|---|---|---|---|---|
| Pico pads 29, 31, 32, 34: IN1 to IN4 become IN1_RB to IN4_RB | 8 | 6 | 1 | The inputs ran straight onto the Pico's pads; R73 to R76 go in between. IN4's run on In2.Cu is cut at (135.9, 30.585) and its far part reused as IN4_RB |
| U50.1, U50.2: IN1, IN2 become IN1_A, IN2_A | 1 | 26 | 1 | Round 2's two runs to U50 are reused as IN1_A and IN2_A. IN1's run is split for R77: the part west of x = 107.3 is IN1_A, and a new piece east of x = 108.9 stays IN1 |
| U13.1: GATE_REQ becomes GREQ_A | 1 | 3 | 1 | R70 goes between TP16 and U13.1; the track is cut at x = 90.7 |
| R13.1: ARM becomes GATE_B | 2 | 6 | 1 | The ARM branch to R13 is cut from ARM's via and reused for GATE_B. Its end is pulled back 0.52 mm: as GATE_B it would have ended 0.34 mm from GATE_FINAL's via |
| Q1.1: NARM becomes CLAMP_G | 4 | 0 | 0 | NARM ended on Q1's gate pad. Its via at (92.59, 71.99) would be 0.105 mm from that pad on another net |
| Total | 16 | 41 | 4 | |

The 16 deleted items are 14 tracks and 2 vias; the 41 re-netted ones are 37 tracks and 4 vias.
`out/edits_to_round2.csv` has 62 rows for them, because each shortened track has two rows (shortened, then re-netted)
and the new piece of the split has one.

Added: 25 parts, 193 track segments (169 mm on F.Cu, 33 mm on In2.Cu, 52 mm on B.Cu) and 27 vias, 8 of them ground
vias. All 56 connections completed. Seven are drawn by hand in the script: NARM's drop on the laser island with its
via, and the 0.4 mm +3V3 spine between U61 and U58. The router made the other 49.

## Routing rules on top of round 2's

Round 2's net-class clearances and its `.kicad_dru` are unchanged, and KiCad's DRC checks them. The router held four
more distances for the copper it added, each 0.5 mm copper to copper on the same layer. They were measured afterwards
on the finished board:

| Rule | Measured |
|---|---|
| A channel A net and a channel B net | 0.59 mm or more |
| Channel B's outputs (P1_OK_B, PERMITS_B, PERMIT_B, GATE_B) and the signals both channels read (ARM, BTN, NFAULT, P2_OK, GATE_REQ); ARM and either channel | 0.58 mm or more |
| The two sides of each new series resistor | 0.5 mm or more, except the first 0.25 mm of IN3's new track where it leaves round 2's IN3 via: 0.47 mm from R75.2. That via is itself 0.27 mm from the pad |
| A new via and another net's test point | 0.58 mm or more |

These rules cover new tracks and vias only. Re-netted round 2 copper keeps round 2's spacing (0.15 mm), and pads are
where the footprints put them. New vias also stay out from under parts with three or more pads.

## Checks made by the build's own checker

| Check | How | Result |
|---|---|---|
| DRC | `kicad-cli pcb drc --severity-all` (KiCad 9.0.8), project and rule files beside the board | 0 errors, 0 unconnected, 102 warnings: 87 silkscreen over copper, 12 silkscreen near the board edge, 2 copper slivers, 1 dangling track. Round 2 with the same command: 0, 0, 100 (85, 12, 2, 1). The two extra are R74's and C76's reference texts; no round 2 warning went away |
| Is the rule file applied? | A via put 0.05 mm from an SMD pad of its own net, on a scratch copy | One error from the rule "no via in SMD pad", as expected |
| Is the saved zone fill current? | Zones refilled on a scratch copy, then DRC again | Fill identical in area and pieces on all 16 pour layers; same DRC result |
| Netlist | Every pad's net and every part's value and footprint, read from the board with `pcbnew`, against `kicad/design.py` + `round3/circuit_a1.py` | 251 parts, 845 pads, 145 nets, 0 differences, no extra part or net. Round 2's board against `design.py` alone: 226 parts, 780 pads, 130 nets, 0 differences |
| Nothing else moved | Round 2 and round 3 compared item by item by KiCad UUID | Only the changes in the table above. All 226 round 2 parts, 16 pours, 15 rule areas and 96 drawings are identical, and so are the board setup and layer stack |
| Connectivity | Pads, tracks and vias of each net, pours not counted | 139 of the 141 non-ground nets are one piece each. CHASSIS and CHASSIS_E are in 8 and 7 pieces exactly as in round 2; round 3 does not touch them, and KiCad counts them connected in both rounds |
| Clearance | shapely, not KiCad's engine: 10,453 pairs of different nets on four layers, zone copper included | None under its net-class clearance. Added copper is 0.22 mm or more from other nets |
| Via holes | 27 new vias and 4 re-netted ones | Hole to SMD pad 0.26 mm or more (the rule file asks for 0.10 mm), hole to hole 0.59 mm or more, hole to other-net copper 0.31 mm or more |
| New parts' pads | Distance to every other part's pad | 0.60 mm or more |
| Isolation | All 286 new pads, tracks and vias against the domain outlines and the barrier rule areas | Each is inside its own domain and none touches a rule area (nearest 0.78 mm). The smallest distance between tracks, vias and pours of each pair of domains is the same as in round 2 (2.83 mm HEAD to LOGIC, beside PS1; 3.5 mm for the other neighbors). New copper is 4.3 mm or more from another domain's copper |
| Ground pours | Area and pieces of each pour, and the ground vias in each piece | LOGIC top pour 7,009 to 6,816 mm², 5 to 7 pieces; the two new pieces have 4 and 1 ground vias. LOGIC bottom pour 7 to 8 pieces; the new one has 2 ground vias. In1.Cu LOGIC plane still one piece (8,543 to 8,523 mm²). Each of the 8 new ground vias lies in plane copper |

## Channel A, channel B and +3V3 side by side

**What the fault study assumed.** `sim/spice/faults_board.py` takes its bridges from the ordered board: neighbor pins
along one side of a part, the two pads of a two-pad part, and pads of different parts closer than 1.0 mm.
`round3/faults_a1.py` had no layout for the new parts, so it added their neighbor pins at an assumed 0.35 mm and no
pairs between parts. `round3/faults.jsonl` also predates R81 to R84. Verdicts quoted below are that file's worst case.

`check_round3.py` lists every pad pair closer than 1.0 mm, and every pad, track or via pair closer than 0.3 mm, where
the two nets are:
- a channel A net and a channel B net,
- a channel net and +3V3,
- a permit line and ground,
- the two sides of a new resistor, or
- a pair the study rates dangerous.

That gives 118 places, in `out/adjacency.csv`. The readings of what a bridge would do are by inspection of the
circuit and were not simulated.

**Channel A next to channel B: one place, and it is round 2's.** U27 pins 3 (ARM_L, channel B) and 4 (NGATE, channel
A) face each other across the SOT-23-5 body, 0.95 mm apart. They are not neighbor pins, so the study has no row. By
inspection the bridge ties the gate driver's two inputs together, and its output is low for both levels. Away from
U27 the closest channel A copper to channel B copper is 0.91 mm on F.Cu, 0.59 mm on In2.Cu (the new GATE_B track
passing GATE_FINAL's via near (85.2, 24.4)) and 1.30 mm on B.Cu.

**A channel net next to +3V3** (a bridge there forces one channel's signal high):

| | Channel A: 32 places | Channel B: 15 places |
|---|---|---|
| Neighbor pins, 0.35 mm | U55 4-5, U56 4-5 and 5-6, U57 4-5 and 5-6. In the study, all latent | U58 4-5, U59 4-5 and 5-6, U61 4-5 and 5-6. In the study, all latent |
| The two pads of a new 1 MΩ pull-up | R81, R82. Not in the study | R83, R84. Not in the study |
| Pins facing across a SOT-23-5 body, 0.95 mm | U13 1-5, U50 1-5, U54 1-5. No row for pins across a body | U60 1-5. No row |
| Pads of different parts | None | C75.1 to U59.4 and to U59.6, 0.81 mm: the same net pairs as U59 4-5 and 5-6 (latent). U60.5 to R80.2 and R84.2, C73.1 to R84.2, 0.80 to 0.85 mm: IN2_B to +3V3, no row |
| Pad to track or via under 0.3 mm | 16, all round 2 copper | 2: PERMITS_B's new track under U61, 0.23 and 0.28 mm from pin 5. Same net pair as U61 5-6 (latent) |
| Track beside track under 0.3 mm | 6, all round 2 copper. The only long one is IN1_A beside +3V3 for 7 mm at 0.16 mm on In2.Cu | None |

Reading of the cases without a row:
- +3V3 on IN1_A, IN2_A, IN1_B or IN2_B holds a NOR input high, so that channel reads a permit as missing and blocks.
- U13 1-5 would hold channel A's request high; channel B still follows GATE_REQ.

**Pairs the study rates dangerous in the worst case** (IN1 or IN2 to ground at the optocouplers, the monostables'
timing nodes, GATE_REQ to WD_HB): 34 places within the same limits. All are round 2's pads and copper. No new part,
new track, new via or re-netted track is among them.

**Permit lines next to ground.** IN1 and IN2 themselves get no new copper beside a ground pad, via or track. The
per-channel copies do, each affecting one channel only:
- U50 2-3 and U60 2-3 (IN2_A and IN2_B to ground): in the study, latent.
- C73.2 to U60.1 at 0.88 mm and R79.2 to U60.3 at 0.92 mm (IN1_B to ground): no row. Like U60 2-3, a bridge would
  make channel B alone read IN1 as present.

**Across a new series resistor** (a bridge takes the resistor out of circuit). The study has each resistor shorted:
no effect for R70, R71 and R73 to R80; for R72 and D12 a node sits between logic thresholds, worst case latent.
Beyond the resistors' own pads there are two places: R73.2 is 0.86 mm from R51.2 (IN1), and R75.2 is 0.27 mm from
round 2's IN3 via, which is tented.

**Signals both channels read.**
- NFAULT's new tap leaves U53 pin 2 and passes 0.22 mm from pin 1 (DWELL_WIN, channel A); the two pads are 0.15 mm
  apart anyway. The study has that bridge as U53 1-2: a node between thresholds, worst case fail-safe.
- The new ICs put four more pairs face to face across a body at 0.95 mm: U59 3-4 (ARM, GATE_B), U58 1-6 (P1_OK_B,
  NFAULT), U58 3-4 (P2_OK, PERMITS_B) and U61 1-6 (BTN, PERMITS_B). The pin-out is the same as channel A's U55, U56
  and U57, and the study has no rows for pins across a body.

**Long side-by-side runs.** All are round 2 copper on In2.Cu, re-netted:
- IN1_A beside IN2_A for 47 mm at 0.152 mm
- IN1_A beside P2_OK for about 20 mm at 0.152 mm
- IN1_A beside +3V3 for 7 mm at 0.16 mm

On an inner layer a bridge is an etching fault, not a solder fault. The study's row for IN1_A to IN2_A is U50 1-2, no
effect. That row predates the pull-ups. With one permit present and the other missing, the bridged pair would sit
near 1.8 V, between the thresholds (from the resistor values, not simulated).

**Pads of a new part within 1.0 mm of another part's pad on another net: 20 pairs.** The study assumed none. None is
under 0.3 mm.

| Gap (mm) | Pads | Nets | Study row for the net pair | Where there is no row: reading by inspection |
|---|---|---|---|---|
| 0.66 | R73.2, A1.30 | IN1_RB, Pico RUN | A1 30-29: fail-safe | |
| 0.73 | R78.1 and R82.1; R80.1 and R84.1 | IN2, +3V3 | R52 shorted: fail-safe | |
| 0.80 | R80.2, U60.4 | IN2_B, P1_OK_B | None | The NOR's output fed back to its input: undefined while IN1 is present. Not fail-safe |
| 0.80 to 0.85 | R80.2 and U60.5; R84.2 and U60.5; C73.1 and R84.2 | IN2_B, +3V3 | None | Input held high: channel B blocks |
| 0.81 | C75.1, U59.4 | +3V3, GATE_B | U59 4-5: latent | |
| 0.81 | C75.1, U59.6 | +3V3, PERMIT_B | U59 5-6: latent | |
| 0.83 | R75.1, TP1 | IN3, +24V | None | 24 V on a 3.3 V input line. Not worked out |
| 0.86 | R73.2, R52.1 | IN1_RB, +3V3 | None | The Pico reads IN1 high; the gate chain does not use IN1_RB |
| 0.86 | R73.2, R51.2 | IN1_RB, IN1 | R73 shorted: no effect | |
| 0.88, 0.92 | C73.2 and U60.1; R79.2 and U60.3 | IN1_B, GND | None | Channel B alone reads IN1 as present, like U60 2-3 (latent) |
| 0.90, 0.92 | R79.2 and U60.2; R83.2 and U60.2 | IN1_B, IN2_B | U60 1-2: no effect | |
| 0.90 | R72.1, TP42 | NARM, DAC_OUT | None | Ties channel B's arm line to the DAC output. Not worked out |
| 0.91 | C76.1, R34.2 | CLAMP_G, GATE_OUT | None | Not worked out |
| 0.91 | C76.2, R34.1 | GND_L, GATE_DRV_L | None | Gate driver output shorted to its ground: gate off |
| 0.94 | R73.1, R52.1 | IN1, +3V3 | R51 shorted: fail-safe | |

Nine pairs have a study row for the same net pair and eleven do not. Four of the eleven have no safe reading by
inspection (finding 3).

## Gate path lengths

| Signal | From, to | Length (mm) | Vias | Note |
|---|---|---|---|---|
| GATE_FINAL, channel A's output | U57.4 to R12.1 | 7.5 | 0 | Round 2's, unchanged |
| GATE_B, channel B's output | U59.4 to R13.1 | 37.7 | 3 | 18.5 mm new, then round 2's old ARM branch to R13 |
| GREQ_A | R70.2 to U13.1 | 9.0 | 0 | |
| GREQ_B | R71.2 to U59.1 | 2.4 | 0 | |
| ARM | U13.2 to U59.3 | 20.2 | 3 | New tap |
| PERMIT_B | U61.4 to U59.6 | 16.8 | 2 | |
| PERMITS_B | U58.4 to U61.6 and U61.3 | 2.6 and 6.1 | 0 | |
| P1_OK_B | U60.4 to U58.1 | 19.0 | 2 | 15.8 mm on B.Cu |
| IN1_B, IN2_B | R79.2 and R80.2 to U60 | 2.6 and 4.0 | 0 | Resistors at the gate |
| IN1_A, IN2_A | R77.2 to U50.1, R78.2 to U50.2 | 58.8 and 81.5 | 2 each | Resistors at the far end (finding 1) |
| P2_OK | U51.5 to U58.3 | 63.0 | 2 | 15.2 mm to channel A's U55 |
| NFAULT | U53.2 to U58.6 | 19.7 | 2 | |
| BTN | U53.5 to U61.1 | 12.7 | 0 | |
| NARM | U21.6 to R72.1 and D12.1 | 35.4 and 39.5 | 3 | 30.0 mm to Q2.1 as in round 2 |
| CLAMP_G | R72.2, D12.2, C76.1 to Q1.1 | 3.9, 7.3, 2.5 | 0 | |
| IN1_RB to IN4_RB | Resistor to Pico pad | 3.3, 5.7, 3.0, 21.4 | 0, 0, 0, 2 | |

## Decoupling

| IC | Capacitor | Supply pin to capacitor (mm) | IC ground pin to its via (mm) | Capacitor ground pad to its via (mm) |
|---|---|---|---|---|
| U60 | C73 | 1.7 | 0.9 | 0.9 |
| U59 | C75 | 1.8 | 1.1 | 0.9 |
| U58 | C74 | 5.2 | 3.0 | 0.9 |
| U61 | C77 | 5.2 | 2.7 | 0.9 |

All eight ground vias are new and land in the In1.Cu plane. For U58 and U61 the supply comes up a 0.4 mm spine between
the two ICs and passes the capacitors before the pins, so the order is right and only the distance is long.

## BOM and placement file

All 25 new parts are on the top side, and each has the same value, footprint and LCSC number as a part already on
round 2. The numbers are from `kicad/jlc_parts.py`, D12's from `design.py`.

| Parts | Value, footprint | LCSC | Same part on round 2 |
|---|---|---|---|
| C73 to C77 | 100 nF, 0603 | C14663 | C15 and 32 more |
| R70, R71 | 1 kΩ, 0603 | C21190 | R14 and 11 more |
| R72 to R80 | 100 kΩ, 0603 | C25803 | R6, R8, R9, R30 |
| R81 to R84 | 1 MΩ, 0805 | C17514 | R23 |
| D12 | B5819W, SOD-123 | C8598 | D3 |
| U58, U59 | 74LVC1G11, SOT-23-6 | C22046 | U55, U57 |
| U60 | 74LVC1G02, SOT-23-5 | C16360 | U50 |
| U61 | 74LVC1G175, SOT-23-6 | C128412 | U56 |

A BOM and CPL are straightforward:
- There are no new part numbers.
- There are 25 more placements, with positions and rotations in `out/new_parts.csv`.
- The new parts need the same rotation corrections their footprints already get on round 2.
- R33's line changes with its value.

`kicad/export.py` was not run on this board. C16360 has no stock (main report, finding 1), and round 3 needs two (U50,
U60): with the review's patch 01 both become C2859595, which had 581 in stock at 09:13 UTC. The other numbers were
read at the same time: C22046 31,719, C128412 43,586, C8598 1,420,229.

## Findings for a real layout of a second channel

1. **Channel A's input resistors can't sit at U50 while round 2's parts stay fixed.**
   - Where: U50 at (66, 31). C64 and a +3V3 track sit beside pins 1 and 2. North of U50, ETH_CS, ETH_MISO and ETH_RST
     on B.Cu and XY_Z and XY_STATUS on In2.Cu leave no via site between y = 24.6 and 29.0 mm.
   - What goes wrong: R77, R78 and the pull-ups R81, R82 end up 59 to 82 mm from the gate, so the high-impedance side
     is long and lies beside IN2_A, P2_OK and +3V3. The pickup from an edge on P2_OK is estimated at a few tenths of
     a volt for about a microsecond, below the gate's threshold. The track's capacitance (about 6 to 8 pF) also slows
     the edges at U50's inputs further; the gate review already lists those edges as slower than the part's limit.
   - How sure: sure of the blockage (it was tried; `img/closeup_u50_end.png`). The pickup is an estimate, not
     simulated.
   - Smallest fix: move C64 about 0.8 mm to open a via site. Not tried, because C64 is a round 2 part.
2. **U58 and U61 have their decoupling 5.2 mm from the supply pin.**
   - Where: x 104 to 109 mm, y 28 to 32 mm.
   - What goes wrong: a larger supply loop than the other gates have, at the latch U61, the one new part that holds
     state.
   - How sure: the distance is measured. Whether it matters at these edge rates is a judgment; it should work.
   - Smallest fix: spread U61 and U58 about 2.6 mm and stand C77 and C74 between them, at the pins. Not tried.
3. **Four close pad pairs have no row in the fault study and no safe reading by inspection.**
   - Where: R80.2 to U60.4 (0.80 mm), R75.1 to TP1 (0.83 mm), R72.1 to TP42 (0.90 mm), C76.1 to R34.2 (0.91 mm). Two of
     them are at test points, where a probe can slip.
   - What goes wrong: nothing unless solder or a probe bridges them; then the outcome is unknown.
   - How sure: the gaps are measured. All are above the 0.3 mm where the study expects bridges.
   - Smallest fix: shift R80, R84, R78 and R82 together 0.25 mm east, R75 0.2 mm away from TP1, and R72 and C76 0.1 mm
     away from TP42 and R34; or add the four rows to the study. Not tried.
4. **Channel B has no test points.** Channel A has TP17 (GATE_DRV), TP19 (GATE_FINAL), TP20 (PERMIT) and TP21
   (DWELL_WIN). `circuit_a1.py` adds none for GATE_B, PERMIT_B, PERMITS_B or P1_OK_B. Verified from the part list. Each
   new test point needs the same care as finding 3.
5. **The positions suggested in `circuit_a1.py` land on existing pads** for U58, U59 and U61 (measured, see above).
6. **The reference texts of R74 and C76 lie over copper.** These are the two extra DRC warnings and are cosmetic. The
   other 23 found a clear spot.
7. **This is a new board, not a rework of round 2.** Round 2's copper is cut in four places, three of them on an inner
   layer.

## Not done, not verified

- Round 3 has no schematic. KiCad's parity check was run against rev A's schematic, and its 35 messages are exactly
  round 3's change list; the netlist written from `design.py` + `circuit_a1.py` stands in for a round 3 schematic.
- No BOM or CPL was exported, and JLC's rotation offsets for the new parts are unchecked. Gerbers were plotted only
  for the netlist check. No vendor was contacted.
- The fault study was not re-run with this layout's bridges. The readings of bridges above are by inspection.
- The signal integrity of the long IN1_A and IN2_A runs is an estimate, not a simulation.
- The README's "not in the circuit yet" items are not laid out: the gate read-back through 1 kΩ to GP6, 1 kΩ on GP14,
  the GND_L tie to chassis at J3, and WD_HB off the bottom layer.
- The placement is by hand and the routing by a simple maze router; neither is optimized. A layout free to move
  round 2's parts would do better on findings 1 and 2.
