# Placement review: why the checks missed the 5 V capacitors, and what else is like it

The question ([PR 653](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/653)): `ROUNDS.md` finding No. 1
puts the buck converter's two output capacitors, C4 and C5, 136-139 mm from its inductor L1. DRC, crosstalk, thermal,
assembly checks and the circuit simulations all passed. Why, and what else is of that kind?

Boards: **round 2** (`study-rev-a1/round2/round2.kicad_pcb`, the candidate reorder), **rev A**
(`kicad/scan-controller.kicad_pcb`, the five boards already built) and, where it matters, the layout review's
**round 2b** (round 2 with 28 vias moved, the planned start of round 4). Ratings follow `ROUNDS.md`: **must-fix** = the
board could fail, hurt someone, damage the laser or scan head, or be refused by the assembler; **should-fix** = would
cost a day or more on the bench or a respin; **later** = everything else.

## For the reorder decision

- **No must-fix.**
- **One should-fix, finding No. 1, already in `ROUNDS.md`.** On rev A the buck still regulates and is stable. Its
  ripple at L1 is about 50 mV instead of 3 mV, plus spikes at each switching edge, and 5-7 mV at the loads. Fix it
  in the next layout with the four-part move below, which is already routed and checked on round 2b and round 2 (7
  mV as routed). To carry it in this reorder instead, its order files have to be made and checked first (the last
  bullet of this section). The built rev A boards can be used. Scope L1 pad 2 or D3's anode at bring-up, not TP2.
- **Everything else this review found is later** (about 40 items, below). None of them can stop the board working.
  Most cost nothing to fix in the same re-placement.
- **The corrected placement for No. 1 holds on round 2 and round 2b** (same parts, same places). C4 → (161.25, 42.50,
  180°), C5 → (161.00, 45.00, 180°), D3 → (161.50, 47.50, 0°), C10 → (158.00, 48.00, 270°). Checked for free space
  with KiCad's own code, then with KiCad's DRC on each board with the move applied: no courtyard overlap, nothing
  between two moved parts, only old copper to reroute. Then the gate, which passes. Files: [`out/fix_no1/`](out/fix_no1/).

  ![The buck corner on round 2 with the four parts' new positions dashed in green](img/buck_corner_proposed.png)

- **The move also routes.** On a copy of round 2b,
  [`scripts/reroute_moves.py`](scripts/reroute_moves.py) applied it and reconnected the four parts with the layout
  review's maze router (`review/layout/round3-layout/r3lib.py`, imported, not changed). It removed the 7 tracks and
  vias that the new pads cover or crowd, then trimmed 8 pieces of old copper the new tracks left over. It added 26 mm
  of 0.4 mm track and 5 vias. C4.1 runs straight to L1's pad, and C5.1 and D3.2 hang off C4.1. C4, C5 and C10 each
  get a ground via. The loads keep the old In2 track from L1, joined to the west run by 3.5 mm of new track and one
  via. D3.1 reaches the old VSYS track with 6.9 mm and one via. The result is
  [`out/fix_no1/round2b_no1/`](out/fix_no1/round2b_no1/), which round 4 can start from:
  - **KiCad DRC** with round 2b's own rules: 100 items and 0 unconnected, the same as round 2b. Three silkscreen
    labels now sit over copper and three others no longer do ([`drc_round2b_no1.json`](out/fix_no1/drc_round2b_no1.json)).
  - **The layout review's whole check chain** (its `check_board.sh`: DRC with schematic parity, the netlist rebuilt
    from freshly plotted Gerbers, via distances, JLC's published limits, pours current) matches round 2b's own
    summary line for line: 0 errors, 0 unconnected, 0 parity; 164 nets, 0 shorts, 0 opens; no via hole within
    0.20 mm of a pad; nothing under JLC's limits. The only differences are the moved parts and two more vias
    ([`out/fix_no1/check_board/`](out/fix_no1/check_board/)).
  - **The gate on the routed copper passes.** All 7 checks of No. 1 pass: C4.1 has 3.9 mm of copper to L1's pad,
    C5.1 6.1 mm, and the output loop is 17.7 mm. With `--baseline out/round2.json` nothing else got worse
    ([`gate_round2b_no1.md`](out/fix_no1/gate_round2b_no1.md)).
  - **`sim_buck.py` on the rerouted copper:** ripple at L1 is 7 mV (round 2: 49 mV; ideal wire: 3 mV), or 118 mV
    with the switching edges (543 mV). At PS1 and PS2 it is 0.8-1.0 mV (5-7 mV), and on VSYS 1.1 mV (5.4 mV). That is
    nearly all of what the ideal move gives, 5 mV with C4 and C5 on L1's pad
    ([`buck_round2b_no1.json`](out/fix_no1/buck_round2b_no1.json)).
  - **A second model agrees.** The layout review's own ngspice model (`review/layout/buck/buck_rail.py`, imported,
    not changed) reproduces its 32.3 mV for round 2. Given the rerouted copper (C4 3.9 mm, C5 6.1 mm and D3 8.4 mm
    of top-layer track from L1), it gives 4.3 mV at L1, against 3.7 mV with C4 and C5 on L1's pad, and 1.9 mV at
    PS1 and PS2 ([`scripts/buck_layout_model_fix.py`](scripts/buck_layout_model_fix.py),
    [`buck_layout_model_round2b_no1.json`](out/fix_no1/buck_layout_model_round2b_no1.json)). The two models differ
    in size, as they do on round 2 (49 and 32 mV), and agree that the routed move keeps nearly all of the gain.
  - **Per passive** (`passives.py`, against round 2b): C4, C5, L1 and R1 now pass, and C7 and C33 come within 1.2
    times their limits. 34 parts are beyond their limit, down from 38. One cost: C10 and D3 move away from the Pico's
    VSYS pin, 23.0 → 30.6 mm of copper for C10 and 25.7 → 29.3 mm for D3. Both stay later, and VSYS ripple drops all
    the same. C10 can't simply go to the Pico's pin instead: `move_check.py propose` finds no free spot within 7 mm
    of it on the rerouted board.
  - **Not in this move: C3 and C8.** The layout review suggests they move in the same re-placement: C3 to U1's
    pins on the top layer (its finding 6), and C8, beyond L1 and 22 mm of copper from FB (13 mm in a straight
    line). Both rate later here (`U1-CIN`, `BUCK_FB`). C8 sits between the ripple node (R6, C7) and FB, so moving
    it alone only moves the long net from FB to the ripple node. Doing it properly moves R6, C7 and C8 together,
    which is a redesign of the buck corner, not a smallest fix. `reroute_moves.py` can check such a move the same
    way.
  - **The same command on round 2** gives the same nine routes, DRC equal to round 2's (100 items, 0 unconnected),
    and a passing gate against round 2's baseline ([`reroute_round2.json`](out/fix_no1/reroute_round2.json),
    [`drc_round2_no1.json`](out/fix_no1/drc_round2_no1.json)). So the fix needs nothing from round 2b.
  - **The layout review checked this board on its own** (its `REPORT.md` section 11 and
    `review/layout/out/candidate_round2b_no1/`, commit `cb0bac1e`) and found it passes as round 2b does. It also
    notes the moved parts sit 0.68-0.70 mm pad to pad, tight for an iron. **It has no order files yet.** Before it
    could be ordered, the Gerbers and placement file have to be exported (C4, C5, D3 and C10 get new rows, and C5
    and D3 turn), the paste check run on the new placement file, D3's polarity looked at in JLC's preview, the zip
    checks run, and JLCDFM consulted. Those steps are the layout and order-file review's.

  ![C4, C5, D3 and C10 on round 2b, before and after the move and reroute](img/fix_no1_rerouted.png)

## A note on the round 4 plan: `ROUNDS.md` No. 6 can't be routed as written

`ROUNDS.md` No. 6 (the installed review's, should-fix): add 4.7 nF 1 kV and 1 MΩ from `GND_L` to the chassis at J3.
Its patch (`review/installed/fixes/installed_a1.py`, C78 and R85) says to place both "within 10 mm of J3 pin 2, on
a CHASSIS track brought along the connector edge from J2's shell pad, keeping the usual 3.5 mm between CHASSIS
copper and GND_H copper on the way". On round 2, round 2b and rev A that track has no way through:

- **J3 sits in the laser domain's region, and no chassis net reaches it.** Barrier B1 (x 71.25-74.75 mm) forbids
  tracks, vias and pours on all four layers from y 51.75 mm down to the board edge. So do the edge keep-out and the
  notch keep-out between B1 and J3 (x 76.35-89.65, y 93.55-100). Every CHASSIS pad (MH2, J2's shell, C32, R23) is
  on the head side of B1, and CHASSIS_E (MH3, R37) is in the logic domain. Checked with
  [`scripts/reach_check.py`](scripts/reach_check.py), which splits the board along every all-layer keep-out:
  [`out/reach_J3_round2b.json`](out/reach_J3_round2b.json), [`out/reach_J3_round2.json`](out/reach_J3_round2.json).
  **Checked a second way with KiCad's own DRC:** [`scripts/keepout_probe.py`](scripts/keepout_probe.py) draws a
  CHASSIS track from J2's shell pad (60.55, 89.32) to (88, 89.32) on F.Cu, In2.Cu and B.Cu, and a via in B1, on a
  copy of each board. On round 2b, round 2 and rev A, DRC refuses all four: "Items not allowed (keepout area
  'Isolation barrier B1')" ([`out/keepout_probe_J3_round2b.json`](out/keepout_probe_J3_round2b.json) and the same
  for `round2` and `scan-controller`).
- **Crossing B1 means redrawing the barrier.** To keep the patch's 3.5 mm between CHASSIS and GND_H, the gap
  where the track crosses has to be 3.5 mm plus the track plus its spacing to `GND_L`. B1 is 3.5 mm wide, and a
  track inside it would also shorten the head-to-laser creepage it is there for.
- **Smallest fix:** keep the two parts off the board. The installed review already gives that for the boards ordered
  (`review/installed/CABLES.md:68`: "fit the same two parts between J3 pin 2 and the hood's ground stud"). A board
  that carries them needs a chassis point inside the laser domain near J3 (a plated hole or lug pad bonded to the
  box), with C78 and R85 between it and J3 pin 2 or 4. That is a mechanical change too.
- Not the same as the best-practices review's note (CHASSIS is 0.30 mm from GND_H at MH2), which `ROUNDS.md`
  already lists.
- Rating: nothing to fix on round 2, since No. 6 isn't on it. Decide how No. 6 is done before round 4's layout
  starts.

The other round 4 board items need no new placement: the 6N137S-TA1-L has the same outline (the installed review
checked), a BSS138-class Q2 is SOT-23 like the 2N7002, and the via fixes are round 2b.

## Why every check missed it

**The placer** (`kicad/gen_pcb.py`, `anchor_for()` at line 164, `place_near()` at line 240), replayed part by part in
[`out/placer_trace.json`](out/placer_trace.json):

1. `anchor_for()` first looks for a neighbor on a net with 6 pins or fewer. +5V has 15, so that step is skipped.
2. It then takes an already-placed part that shares a net and isn't a passive, preferring one earlier in the design
   file and otherwise the nearest later one. Inductors count as passives (`^(R|C|L|D|F|TP)\d`) and U1 has no pin on
   +5V, so nothing earlier qualifies. C4 and C5 got the nearest later one: **U2, the unfitted regulator for the
   optional Ethernet module.** Neither step checks whether the anchor is fitted.
3. When the spot is full, `place_near()` widens its search from 10 mm to 25 mm to 200 mm without a word.
4. Nothing reads the distance back.

Seven fitted parts were anchored to a part that isn't fitted (C4, C5, R7 and TP2 to U2; R16 and R17 to J7; C30 to
U37). Ties are broken by iterating a Python `set`, so the placement also changes from run to run: 10 parts move
between two runs of the same code.

**The checks** ([`CHECKS.md`](CHECKS.md), every script and review with file and line): every check we run looks at
connections (the netlist), at spacing (DRC, assembly), or at one part on its own pads (CPL, footprints). The
simulations use ideal supplies on one ground node, and none contains the buck. Nothing compared two parts' positions,
so a capacitor on the right net at the wrong end of the board passed everything. The three hand-run tools that did
see C4 and C5 (the layout review's `rail_path.py`, the best-practices review's `power_net.py`, and this review's
`passives.py`) all sit outside the order gate. Of the nine gaps, the ones that matter are closed: the gate
([`scripts/placement_check.py`](scripts/placement_check.py)), the placer fix ([`placer_fix/`](placer_fix/)), the buck
and the board simulated as routed ([`scripts/sim_buck.py`](scripts/sim_buck.py), [`sim/`](sim/SIM.md)). One is a
proposed bring-up step (below), since `bring-up/` is outside this folder.

## Findings

"Mine" = new from this review. Items another review on this pull request found first are listed after, credited to
it, and not counted here. "How checked" names the second way where there is one.

| # | Rating | Where | What goes wrong | How checked | How sure | Smallest fix |
|---|---|---|---|---|---|---|
| 1 | **should** | C4, C5 at (22.6, 24.3) and (26.85, 28.55); L1.2 at (162.15, 37.84). `ROUNDS.md` No. 1 (found first by the layout review and `ROUNDS.md`) | 98 mm output loop: 49 mV of ripple at L1 (3 mV ideal), spikes on the 5 V trunk. Still regulates and is stable | Measured (gate, `passives.py`, `ds_check.py`); simulated three ways (`sim_buck.py` 49 mV, ngspice 55 mV, hand 35 + 45 mV); root cause replayed in the placer | High on the cause and placement; medium on the ripple size (the spikes are not sized) | The four-part move above. Routed on round 2b and round 2 with no new DRC item; 7 mV (4.3 mV in the layout review's model) as routed: [`out/fix_no1/round2b_no1/`](out/fix_no1/round2b_no1/) |
| 2 | later | `BUCK_FB`: C8 at (164.15, 29.5), 22 mm of copper from U1.5 | The FB node is 26 mm long, 1.6 pF to the plane, and runs under L1 on layer 3 (layer 2's ground between them). Worst case: switching-frequency jitter | Measured; lengths and vias again with pcbnew alone (26.1 mm, 3 vias) | High on the geometry; low that it matters | Move C8 beside U1 in the same re-placement |
| 3 | later | R64 (`PERMIT`), R65 (`P2_OK`), the 1k read-back resistors, at the Pico's end | The safety lines themselves run 105 and 71 mm to them. They are driven lines: the worst coupling onto `PERMIT` in `sim/si/crosstalk.py` is 29 mV against 0.8 V | Measured; pcbnew track totals (116 and 85 mm with branches) | High | Put each resistor at its source (U56.4, U51.5) |
| 4 | later | C37, C38 (U23's bypass capacitors), 24 and 20 mm of copper from U23.1 and U23.16 | U23.1 is the worst supply pin on the board: 1.55 Ω at 30 MHz, 112 mV dips when the gate logic switches. CA-IS3741 VDD1 runs from 2.5 V, so no failure. The cause (capacitors at an enable pin) was found by the best-practices review; the size of the effect is new | Measured; simulated as routed (`sim/`) | High | Move C37 to U23.1 |
| 5 | later | C10, D3 at the Pico's VSYS pin, 15 mm (20 mm after the No. 1 move) | A little inductance before the Pico's own regulator | Measured; the move checked with `move_check.py` | High | Next layout: room beside A1.39 |
| 6 | later | C30 fitted, U37 and D24 not (`design.py:241`) | A capacitor that serves nothing on the board as built. Harmless | Gate (`auto:serves:C30`); the placer trace | High | Mark C30 not fitted, or fit U37 |
| 7 | later | R16, R17 placed beside the unfitted J7, 37 and 32 mm of copper from A1.20 and U57.4 | `GATE_FINAL` carries a 32 mm branch to R17. The worst coupling onto `GATE_FINAL` in `sim/si/crosstalk.py` is 3 mV | Measured; the placer trace | High | Placer fix (it moves both to their pins) |
| 8 | later | U1's thermal pad: 4 vias | TI asks for 5 to 9. U1 carries about 0.4 A of its 1 A here, a few tenths of a watt. The layout review counted the same 4 as intended | Measured | High | One more via |
| 9 | later | L1 (33 µH): saturation current 1.65 A | The LM5164's current limit is 1.5 A typical, 1.75 A maximum; TI asks for an inductor rated well above it. Only matters in a short or an overload | Data sheets ([`DATASHEETS.md`](DATASHEETS.md)) | High | A 2 A inductor in the same footprint, next order |
| 10 | later | Every TVS (D2, D10, D11, D20-D25): one ground via | The makers ask for two or more: about 1 nH more in each clamp path | Measured; counted again with pcbnew (exactly one each within 1 mm) | High | A second via at each |
| 11 | later | XY lines (`XY_CLK`, `XY_SYNC`, `XY_X`, `XY_Y`): 143-148 mm, no series resistor | Clean at the 4 mA slow default, which the firmware keeps (`xy2_100.pio:89`, PR 556's branch). At 12 mA fast the falling edge would ring back to 0.87 V against V_IL's 0.8 V. The earlier `sim/si` study checked only the rising edge | Simulated as routed (`sim/xy_lines.py`); the default case agrees with `sim/si/ringing.py` | Medium (pad impedance estimated) | 33 Ω at A1 pins 4-7 and 9 in round 3; a firmware check of the pad settings |
| 12 | later | Laser input on a 3 m cable at turn-off | Rings back to 2.1 V (ideal) or 3.0 V (routed) for 30-50 ns. The laser's response is in microseconds, so it shouldn't fire | Simulated (`sim/gate_path.py`); lossless cable, guessed input | Low | 10 minutes with a scope at the laser end |
| 13 | later | 58 track runs over a gap in the plane under them | Worst `WD_HB`, 28 mm on B.Cu over layer 3's gap near (101, 16). Second check: layer 2's ground is solid under it, and the existing crosstalk model already covers that geometry (0.13 V against 0.8 V) | Measured; a render of the region; the crosstalk model's geometry read | High that it's harmless | None |
| 14 | later | C61 (U52's timing capacitor), 16 mm of copper from U52.7 | A few pF on a 1 µF timing capacitor. Coupling onto the timing nodes is at most 17 mV (`sim/si/crosstalk.py`) | Measured | High | Move it in the next layout |
| 15 | later | Copper under every isolator and optocoupler between the pad rows | Only the middle 3.4 mm is clear. The barrier rating matters at high voltage; here both sides are under 30 V | Measured (`clear_under`) | High | None needed |
| 16 | later | `gen_pcb.py`: placement not repeatable | The ordered placement can't be regenerated; a rerun moves 10 parts | Two runs with different hash seeds | High | Placer fix, item 4 |

The other later rows (input-capacitor loop 15 mm against a working limit of 12, the switch node 10 mm against 8,
small excesses over working limits) are in [`DATASHEETS.md`](DATASHEETS.md) and [`PASSIVES.md`](PASSIVES.md), each with
its own reason.

**Found first by the other reviews** (credited, not counted above): the TVS branches on CLK_N, SYNC_N, X_P, AOUT and
GATE_OUT, no resistor before the RS-422 transceivers, and bypass capacitors at an enable pin on U23 and U34-U36
(best practices); U30's input capacitor 12.8 mm away (best practices); finding No. 1 itself with 32 mV from its own
model, C19's and C66's ground vias, and the slots in the main plane (layout); the panel input (J9 → U53) with no
series resistor (gate circuit).

## The six items

1. **Every part against its maker's layout advice:** [`DATASHEETS.md`](DATASHEETS.md), written by
   [`scripts/ds_check.py`](scripts/ds_check.py) from [`datasheets/*.json`](datasheets/). 467 statements quoted from the
   makers' documents, each with its page. 207 of them are about layout. 123 rows measure them on the board: 58 meet,
   19 partly, 21 miss, 12 measured with no limit to judge, 13 n/a or answered elsewhere. 3 misses are should
   (finding No. 1), the rest later, each with its reason. Nine layout statements have no row of their own:
   background numbers for trace and via inductance, looser versions of rows that are measured, and one option for
   noisy systems (ISO-9).
2. **Every passive's purpose:** [`PASSIVES.md`](PASSIVES.md), written by [`scripts/passives.py`](scripts/passives.py).
   It names the pin or loop each of the 144 fitted resistors, capacitors, diodes, inductors and fuses serves, then
   measures the copper path to it, sorted by how far off it is. 38 are beyond their limit (24 capacitors, 7
   resistors, 6 diodes, 1 inductor), 65 within, and 41 are listed, not judged, where position doesn't matter
   (pull-ups, LED resistors). Rev A: 37 beyond. The last column replays the placer for each part.
3. **The board simulated as routed:** [`scripts/sim_buck.py`](scripts/sim_buck.py) for +5V, and [`sim/SIM.md`](sim/SIM.md)
   for the other rails, the gate path, the 0-10 V output, the resets and the long logic lines, each ideal and
   routed, on round 2 and rev A.
   - **Buck:** ripple at L1's pad 3 mV with ideal wire, 49 mV as routed (rev A 52), 5 mV with C4 and C5 at L1. At PS2
     and PS1 it is 7 and 5 mV. Stable in all 18 variants tried.
   - **Ripple on the other rails:** PS1 and PS2 filter the buck's 420 kHz. As routed it adds 0.06 mV to +5V_H and
     0.14 mV to +12V_L, against the modules' own 1.6 and 2.0 mV in the model ([`sim/iso_ripple.py`](sim/iso_ripple.py)).
     VSYS carries 5.4 mV (1.3 mV with ideal wire).
   - **Rails:** DC drops under 6 mV. At every logic IC the routed impedance is 0.2 Ω or less at 30 MHz, except U23.1
     (item 4 above).
   - **Dips:** up to 1.04 V on U27's 12.5 V when the gate drives, against a 3.9 V undervoltage lockout. 133-162 mV on
     the SP3485s when all the RS-422 drivers switch, leaving 3.07 V against their 3.0 V minimum. Up to 193 mV on the
     logic when the gate turns on, against a 1.65 V minimum.
   - **Gate path:** no false or stretched gate; the copper adds about 1 ns at turn-off.
   - **0-10 V output:** phase margin 65.9° → 65.2°, 67 µV of DC shift (half a code).
   - **Resets and timers:** dips of 59 mV or less against margins of 2.4 V. A dip can only end a timer window early,
     which is the safe direction.
4. **What each check can't see:** [`CHECKS.md`](CHECKS.md). The nine gaps and their status are above.
5. **The gate:** [`scripts/placement_check.py`](scripts/placement_check.py) with
   [`rules/scan-controller.json`](rules/scan-controller.json) (198 rules, written by
   [`scripts/scan_rules.py`](scripts/scan_rules.py)).
   - **This board:** it fails rev A and round 2 on exactly the 7 checks of finding No. 1
     ([`out/round2.md`](out/round2.md), [`out/revA.md`](out/revA.md)). It passes round 2 and round 2b with the
     corrected placement (judged before routing). It lists 50 later rows as a worklist.
   - **As a guard for round 4** ([`out/ratchet_test.md`](out/ratchet_test.md)): levels are today's ratings, so a
     later-rated part could move far away without failing the gate. Moved 35 mm in a copy of round 2, C3 (the
     buck's input capacitor), C22 and D20 pass it, and so does U30 marked not fitted. With `--baseline` (round 2's
     own report) every one of them fails for the right rule, and round 2, round 2b and the corrected placement
     raise nothing new.
   - **Other people's boards** ([`oss/`](oss/)): on 17 public KiCad boards with only the generic rules, 9 pass. Of the
     first 48 findings, 12 were true, 8 marginal, 6 unclear and 22 false. The checker fixes remove 17 of the false
     ones and none of the true ones. Libre Solar's BMS C1 passes with its own rules file, written from its data
     sheets. Faults planted in it (output capacitors moved 35 mm, a regulator marked not fitted) all fail on the rule
     meant for them, routed and unrouted. One limit shows there: with `--unrouted` the unmodified board fails one
     should check too (D12, a TVS on the battery rail, 24.9 mm of copper from the connector by the unrouted estimate,
     where the routed board's copper is a pour). So an unrouted run flags candidates for a look, and the routed run
     decides.
6. **Corrected placement:** [`out/fix_no1/`](out/fix_no1/) for finding No. 1, the only should-fix. Checked on round 2 and
   round 2b: free space ([`move_check.md`](out/fix_no1/move_check.md),
   [`move_check_round2b.md`](out/fix_no1/move_check_round2b.md)), KiCad DRC
   ([`drc_round2b.json`](out/fix_no1/drc_round2b.json)) and the gate
   ([`gate_unrouted.md`](out/fix_no1/gate_unrouted.md), [`gate_round2b_unrouted.md`](out/fix_no1/gate_round2b_unrouted.md)).
   - C4 and C5 can't go beside L1 unless D3 and C10 shift 3-5 mm. Those two can't move toward the Pico's VSYS pin
     instead, because JP1, C8 and L1 fill that space. So D3 and C10 end up 20 mm from that pin rather than 15, a
     later item.
   - **For the next generated board:** [`placer_fix/`](placer_fix/). `gen_pcb.patch` stops anchoring to unfitted
     parts, lets an inductor anchor its capacitors, prints every part placed more than 10 mm from its anchor, breaks
     ties in a fixed order, and can run the gate after placing. `design.patch` puts TP2 `near: L1`. Regenerated from
     the ordered files, the unpatched placement fails the gate (46 checks failing), the patched one passes (33, all
     later). 13 checks go from fail to pass, none the other way, and no part moves between runs. Neither patch is
     applied: this review doesn't edit `kicad/`.

## Bring-up step (gap 3)

On rev A, scope the 5 V rail at L1 pad 2 or at D3's anode, with the probe's ground spring on C3's or TP3's ground and
the 20 MHz bandwidth limit off. Expect about 50 mV of ripple plus edge spikes, not the few millivolts TP2 will show.
Section D of `bring-up/CHECKLIST.md` (the things no step finds) could add "output capacitors far from the inductor".
And put a scope on the laser end of the gate cable at turn-off (finding 12).

## Using the gate on another board

```bash
# KiCad 7 or later (its pcbnew Python module); nothing else
python3 scripts/placement_check.py BOARD.kicad_pcb RULES.json --md report.md --json report.json
python3 scripts/placement_check.py BOARD.kicad_pcb RULES.json --unrouted     # judge a placement before routing
# the next revision of this board: nothing rated "later" may get more than 2 x worse than on round 2
python3 scripts/placement_check.py NEW.kicad_pcb rules/scan-controller.json --baseline out/round2.json
python3 scripts/placement_check.py NEW.kicad_pcb rules/scan-controller.json --unrouted --baseline out/round2_unrouted.json
```

Exit code 0 = nothing failed at the levels in `--fail-on` (default `must,should`); 1 = a failure; 2 = a rule names a
part or pad that isn't on the board. [`oss/rules/generic-only.json`](oss/rules/generic-only.json) turns on the five
generic rules, which need no knowledge of the circuit: a supply pin with no capacitor near it, a capacitor that serves
nothing near it (or sits beside an unfitted part), an inductor's output pad with no capacitor, a TVS farther from its
connector than the IC it protects, and a crystal far from its pins. Each is off unless named, and `{}` takes its
defaults. The rule types (`near`, `decouple`, `inline`, `path`, `vias`, `vias_near`, `clear_under`, `apart`, `pair`) are in the script's
docstring, and [`rules/scan-controller.json`](rules/scan-controller.json) and
[`oss/rules/libresolar-bms-c1.json`](oss/rules/libresolar-bms-c1.json) are worked examples. Levels should be the
review's ratings, so the gate fails only on what the review would fail. Then give each later revision a baseline:
`--baseline` takes an earlier `--json` report (made the same way, routed or `--unrouted`). It raises to should any
check that fails and is more than `--ratchet` times (default 2) worse than there, or a new miss over that, or a rule
skipped because a part it names is no longer fitted.

Run on the layout review's round 3 (`round3-layout/round3.kicad_pcb`, 25 parts added for a second gate channel) with
this board's rules and round 2's baseline, the gate refuses it until rules exist for its 21 new resistors, capacitors
and diodes (`coverage:` checks). The generic rules already find its four new logic ICs decoupled within their limits
(U58 and U61 at 5.2 mm of copper from a capacitor), and no check that round 2 has changes
([`out/gate_round3.json`](out/gate_round3.json)). `ROUNDS.md` No. 3 drops round 3 as drawn, so no rules were written.

## Checked a second way

| Finding | First way | Second way |
|---|---|---|
| The corrected placement | `move_check.py` (shapely on KiCad's shapes) | KiCad DRC with the move applied, on round 2 and round 2b. A planted overlap (C4 at (161, 44)) is caught |
| The corrected placement can be routed | `move_check.py` and DRC on the placement alone | `reroute_moves.py` routed it on round 2b. Then KiCad DRC with round 2b's rules (the same as round 2b's), the layout review's `check_board.sh` (schematic parity, netlist from Gerbers, JLC limits: as round 2b), the gate on the routed copper (passes), `sim_buck.py` on that copper (7 mV at L1) and `passives.py` (34 beyond their limits, down from 38) |
| No. 1's ripple | `sim_buck.py` (time-domain switching model) | ngspice on the same copper; by hand |
| No. 1's ripple with the routed fix | `sim_buck.py` on the rerouted copper: 7 mV at L1 (5 mV with C4 and C5 on L1's pad) | The layout review's `buck_rail.py` with the same copper: 4.3 mV (3.7 mV on L1's pad; 32.3 mV on round 2) |
| The root cause | Reading `anchor_for()` | `placer_trace.py` replays every part's anchor; the patched placer, run, puts C4 and C5 at L1 |
| BUCK_FB, the XY lines, `PERMIT`, `P2_OK` | `kicad_board.py`'s path model | pcbnew track lengths and via counts alone |
| TVS ground vias | `vias_near` rule | pcbnew: vias of the ground net within 1 mm of each ground pad |
| `WD_HB` over a plane gap | `ds_check.py`'s plane-gap row | A render of the run over layers 2 and 3; the crosstalk model's geometry |
| C37 at U23 | `passives.py` (24.3 mm of copper) | `sim/rails.py`: U23.1 is the worst supply pin (1.55 Ω at 30 MHz) |
| R16, R17, C61 (findings 7 and 14) | `passives.py`'s copper paths (36.9, 32.2 and 16.2 mm) | pcbnew alone, on round 2. R16's net has only its two pads: 37.3 mm of track and 3 vias. For R17 and C61, the net's total track (43.3 and 21.2 mm) and the straight line (25.9 and 6.1 mm) bracket the path |
| U1's thermal pad has 4 vias (finding 8) | `ds_check.py` | The layout review's via check counts the same four, the only vias left in a pad |
| The clear band under the isolators (finding 15) | `ds_check.py`: 3.4 mm between the pad rows, copper on both sides | The layout review's `through_board.py` (commit `f0603620`): 3.36 mm under U32, where one +5V track on In2 reaches 0.14 mm into the band, as on rev A |
| The long lines at the default drive | `sim/xy_lines.py` | `sim/si/ringing.py` (an independent earlier model) agrees |
| `sim/` outputs | the helper's run | `rails.py round2` rerun here: identical JSON |
| `ROUNDS.md` No. 6 can't reach J3 | `reach_check.py` (regions between all-layer keep-outs) | `keepout_probe.py`: a CHASSIS track on three layers and a via drawn across B1. KiCad DRC refuses all four on round 2b, round 2 and rev A |
| The first attempt's placement check | its output | rerun here: identical |

## What this review could not check

- **Nothing was measured on hardware.** The bring-up step above is the cheapest check.
- **The nanosecond spikes at L1's pad.** The buck model gives 0.3-1.9 V with no capacitor there, but can't size them.
- **Ground-plane inductance** is not in the routed simulations, so their dips are a lower bound on the ground side.
- **Pad impedances and edge rates** of the RP2350 are estimates, and the long-line models have no ESD clamps and no
  loss. TI's OPA197 model would not converge in the full circuit, so the 0-10 V loop uses a two-pole model. The
  laser's gate input (2 kΩ ∥ 20 pF) is a guess.
- **Working limits.** Where a maker gives no distance ("as close as possible"), the rules use a working number, marked
  as such in every row. A miss against a working limit is a judgment, not a data-sheet violation.
- **The bring-up checklist and `kicad/`** are outside this folder: the bring-up step and the placer fix are proposed,
  not applied.

## Files

| Path | What it is |
|---|---|
| [`scripts/placement_check.py`](scripts/placement_check.py), [`kicad_board.py`](scripts/kicad_board.py) | The gate and its board reader (any KiCad board) |
| [`rules/scan-controller.json`](rules/scan-controller.json), [`scripts/scan_rules.py`](scripts/scan_rules.py) | This board's rules, and the script that writes them |
| [`DATASHEETS.md`](DATASHEETS.md), [`scripts/ds_check.py`](scripts/ds_check.py), [`datasheets/`](datasheets/) | Item 1 |
| [`PASSIVES.md`](PASSIVES.md), [`scripts/passives.py`](scripts/passives.py) | Item 2 |
| [`scripts/sim_buck.py`](scripts/sim_buck.py), [`sim_buck_ngspice.py`](scripts/sim_buck_ngspice.py), [`extract.py`](scripts/extract.py), [`mna.py`](scripts/mna.py), [`sim/`](sim/SIM.md) | Item 3 |
| [`CHECKS.md`](CHECKS.md) | Item 4 |
| [`oss/`](oss/) | Item 5 on 17 open-source boards |
| [`out/fix_no1/`](out/fix_no1/), [`scripts/move_check.py`](scripts/move_check.py), [`placer_fix/`](placer_fix/) | Item 6 |
| [`scripts/reroute_moves.py`](scripts/reroute_moves.py), [`out/fix_no1/round2b_no1/`](out/fix_no1/round2b_no1/), [`out/fix_no1/reroute_round2b.json`](out/fix_no1/reroute_round2b.json), [`out/fix_no1/check_board/`](out/fix_no1/check_board/), [`scripts/buck_layout_model_fix.py`](scripts/buck_layout_model_fix.py) | Item 6 routed: a hand move applied and reconnected on a copy of a board with the layout review's router (any board), and round 2b with No. 1 fixed; the log lists every track and via removed or added, with the reason |
| [`scripts/placer_trace.py`](scripts/placer_trace.py), [`out/placer_trace.json`](out/placer_trace.json) | The placer replayed: each part's anchor and step |
| [`scripts/test_ratchet.py`](scripts/test_ratchet.py), [`out/ratchet_test.md`](out/ratchet_test.md), [`out/round2_unrouted.json`](out/round2_unrouted.json) | The gate against a baseline: planted faults on round 2; round 2's unrouted report as the baseline for a new placement |
| [`scripts/reach_check.py`](scripts/reach_check.py), [`out/reach_J3_*.json`](out/) | Which pads of a net share a pad's region once the board is split along every all-layer keep-out (any board) |
| [`scripts/keepout_probe.py`](scripts/keepout_probe.py), [`out/keepout_probe_J3_*.json`](out/) | KiCad's DRC asked whether a net may cross somewhere: the crossing drawn on a copy, the rule-area errors read back (any board) |
| [`out/`](out/) | Every report, as Markdown and JSON, for round 2 and rev A |
| [`img/`](img/) | The 5 V rail on round 2; the buck corner with the corrected placement, placed and routed |

To rerun everything from this folder (KiCad 9's pcbnew, ngspice 45, shapely, numpy):

```bash
B=../../round2/round2.kicad_pcb; A=../../../kicad/scan-controller.kicad_pcb
python3 scripts/scan_rules.py                                   # rules/scan-controller.json
python3 scripts/placement_check.py $B rules/scan-controller.json --md out/round2.md --json out/round2.json
python3 scripts/placement_check.py $A rules/scan-controller.json --md out/revA.md --json out/revA.json
python3 scripts/ds_check.py $B --md DATASHEETS.md --json out/datasheets_round2.json
python3 scripts/passives.py $B --md PASSIVES.md --json out/passives_round2.json
python3 scripts/sim_buck.py $B out/buck_round2.json --sweep      # 18 cases; rev A: $A out/buck_revA.json (6)
(cd sim && python3 rails.py all && python3 gate_path.py all && python3 aout.py all && python3 xy_lines.py all && python3 iso_ripple.py)
python3 placer_fix/test_placer_fix.py                           # placer_fix/out/
# No. 1 routed on round 2b. Copy round 2b's .kicad_pro and .kicad_dru beside the result under its name before DRC.
F=out/fix_no1; N=$F/round2b_no1/round2b_no1.kicad_pcb
python3 scripts/reroute_moves.py ../layout/fixes/round2b/round2b.kicad_pcb $F/moves.json $N \
    --to C4.1=L1.2 --to C5.1=C4.1 --to D3.2=C5.1 --to C10.1=D3.1 --json $F/reroute_round2b.json --png img/fix_no1_rerouted.png
python3 scripts/placement_check.py $N rules/scan-controller.json --md $F/gate_round2b_no1.md --json $F/gate_round2b_no1.json
python3 scripts/sim_buck.py $N $F/buck_round2b_no1.json
```
