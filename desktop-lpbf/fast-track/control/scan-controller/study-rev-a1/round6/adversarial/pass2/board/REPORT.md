# Round 6, adversarial pass 2: board and order files

A fresh reviewer, 2026-12-26, on `e56c5468`. `S` is `desktop-lpbf/fast-track/control/scan-controller/study-rev-a1/`. Paths below are under `S`, except `results/`, which is in this folder. Number labels: (M) measured on the board or order files, (C) calculated, (S) simulated, (Mod) model, (D) data sheet.

(The reviewer could not write this file itself: the harness does not let a helper write report files. The parent session saved the report text from its final message, unchanged apart from this note. Line numbers refer to `ROUNDS.md` at `e56c5468`.)

**Must-fix: none. Should-fix: none.** There are seven later items, all wording or a missing evidence file.
- The order package matches the board.
- The board matches `design.py`.
- Outside `round6/`, only `ROUNDS.md` changed.

## Findings

| Id | Rating (confidence) | Finding | Evidence | Suggested fix |
|---|---|---|---|---|
| B2-L1 | later (high) | Two crosstalk numbers cite a file that isn't committed: the "0.9 %" for `GATE_L` onto `DAC_OUT` with its real drive, and the "4.6 %" for `GATE_OUT` onto `GATE_L`. `si_gate_l.py` writes `checks/round6/raw/crosstalk_gate_l_drive.json`. That folder holds 42 other outputs but not this one. The only committed copy of the numbers is pass 1's rerun: 0.93 % and 4.63 % (Mod). | `ROUNDS.md:221`; `round6/checks/README.md:104`; `round6/checks/tools/si_gate_l.py:14,21`; `round6/adversarial/pass1/results/crosstalk_gate_l_drive_rerun.json` | Commit the output, or cite pass 1's rerun |
| B2-L2 | later (high) | "Seven where round 6's margins rest on a resistor": the faults it lists make eight rows. They are the R32 and R33 opens (two rows each), R12 bridged, R31 bridged, C47 shorted and C48 shorted. With seven, 88 + 8 + 7 + 1 − 5 = 99, not the stated 100 (C). | `ROUNDS.md:225`; `round6/circuit-checks/out/faults_compare_round6.csv`; `results/counts.txt` | Say eight |
| B2-L3 | later (high) | "Text boxes overlapping, 94 to 96. The two new references." The only new pair is C82's reference with PS2's, and PS2 is round 4's (M). Pass 1's L4 said so. | `ROUNDS.md:222`; `round6/adversarial/pass1/board/REPORT.md:50`; `results/tracks_and_text.txt` | "C82's new reference over PS2's" |
| B2-L4 | later (high) | Step 7b says "`GATE_IN` then reads 2.5 V or more … (calculated down to 3.135 V)". At 3.135 V with U57 low it is 2.48 V (C: 470 Ω into 2.2 kΩ ∥ 10 kΩ ∥ 200 kΩ). Pass 1's own calculation gives 2.482 V. That is still above U20's 2.0 V (D), so the step works. | `ROUNDS.md:283`; `round6/adversarial/pass1/circuit/calc_out.txt:8` | "about 2.5 V (2.48 V at 3.135 V)" |
| B2-L5 | later (medium) | "If it sells out, round 6 can't be assembled as drawn and round 4 is the fallback." This skips JLCPCB's routes for a part its stock lacks: pre-ordering into the account's parts library, or global sourcing. Falling back to round 4 reopens B1, the reason for round 6. U20 shows 130 in stock against 5 needed (`stock.csv`). This is the one later item that touches the order decision. | `ROUNDS.md:226`; `round6/part-checks/REPORT.md:169-170` | Add: before falling back, pre-buy about 10 U20 with the order, or source them |
| B2-L6 | later (medium) | The Look step says a bridge on U20's pins 1-2 or 7-8 "holds U20's side of the gate on". For 1-2 that is true: the fault list calls it dangerous. For 7-8 the supply model calls it fail-safe: U20's low side shorts `+12V_L`, which ends at 1.98 to 2.59 V (Mod). Step 0 says the same. The instruction to look is right, but the reason given for 7-8 contradicts step 0. Pass 1's L1, and its row in `ROUNDS.md`, use the same wording. | `ROUNDS.md:285` against `ROUNDS.md:271`; `round6/circuit-checks/out/faults_compare_round6.csv:387,393`; `ROUNDS.md:253` | "1-2 bridged holds it on; 7-8 bridged makes U20 carry PS2's short-circuit current" |
| B2-L7 | later (high) | Three small slips. (a) `GATE_L`'s length is "35 mm" in `design.py:341` and `round6/checks/tools/si_gate_l.py:9`, and "about 45 mm" in `round6/circuit-checks/README.md:139`. The board has 41.0 mm of track (12.78 mm F.Cu, 28.18 mm In2.Cu) and 2 vias (M). The 5 to 20 pF sweep covers any of these. (b) "Run it on the day, as round 4's form says": round 6's form says it too, and round 6's is the form in use. (c) C81's new reference is 0.8 mm high, under JLCPCB's 1.0 mm. The "29 under 1.0 mm" row stays at 29 only because D5's text grew from 0.8 to 1.0 mm (M). | as given; `ROUNDS.md:298`; `round6/checks/TABLE.md:164` | Fix the wording. C81's text can go to 1.0 mm at the next export |

## Checked and found sound

**Order package**
- `sha256sum -c SHA256SUMS`: 21 OK. The hashes of the board (`462ec171…`), the zip, the BOM, the CPL and `stock.csv` match the form, `ORDER-CHECKS.md` and `ROUNDS.md` (M).
- The zip: I made a fresh plot from a copy of the project with `export.py`'s options. All 16 members match it, and match `order/gerbers/`, except for date lines (M).
- Against round 4's Gerbers:
  - Edge_Cuts, B_Paste, B_Silkscreen, B_Mask, NPTH and the job file differ only in dates.
  - The PTH file differs only by vias (6 removed, 7 added), with the same tools (M).
- DRC with schematic parity: 0 errors, 0 unconnected, 0 parity. There are 22 warnings, as in round 4 (M):
  - 11 silk to edge;
  - 8 silk over copper;
  - 2 slivers;
  - 1 dangling `+3V3` track in the logic area.
- ERC: round 4's one excluded warning (M).

**Board, BOM and placement**
- Board against `design.py`: 229 parts. No part differs in net, footprint, value or not-fitted flag. The only pads whose net changed are on R12, R31, R33, U20 and U27, as `ROUND6_CHANGES` says. Only R12 moved, by 0.25 mm (M).
- BOM: 85 lines, 192 designators and 78 part numbers (M).
  - The CPL has the same 192 parts, all on top.
  - Each part's LCSC field equals its BOM line.
  - None of the 9 not-fitted parts is in either file or has paste.
  - Every fitted SMD pad has paste. A1 and U1's pad 9 get theirs through paste-only openings, as in round 4 (`results/paste.txt`).
  - C81 and C82 are C14663, 100 nF X7R 50 V (D), against at most 12.4 V on `+12V_L` (Mod).
- U20: its CPL row is (101.900, −50.000, top, 180°) (M).
  - Each pin lands on JLC's footprint pin of the same number, with 0.125 mm residual. The next rotation is 7.8 mm worse.
  - A 180° turn doesn't depend on rotation sense.
  - The pin 1 mark is beside pin 1, and the form's preview text is right.
  - Rotation doesn't matter for C81, C82 or R39: they have two pins and no polarity.
- Vias: 355 (351 of 0.3 mm, 4 of 0.4 mm), against 354 in round 4. The smallest track is 0.2 mm on both boards (M).
- Rule areas: the 15 rule areas, including the 10 barrier areas, and the 16 zone outlines are identical to round 4's point for point (M).
- Gaps from a request net to another part's supply pad are at least 1.08 mm (R12.2 to U20.2), above the fault list's 1.0 mm screen. The closest new one is R15.1 to C81.1, at 1.32 mm (M).
- Bench text: TP40 (`+12V_L`, at 82.862, 73.55), the `NARM` via 0.15 mm from it, R33's `GATE_L` pad, R39's `GATE_IN` pad, C81's `+3V3` pad and every test point's net are as written (M).

**Numbers in the write-up**
- Stock: 85 lines, none short for five boards; only U20 is flagged under 200. Extended part numbers stay at 46. The price is +$2.7833 a board, $13.92 for five (C).
- Supply study: 22,188 runs, and all 10,218 no-request states stay under 0.5 V. Round 4 under round 6's assumptions: 723 of 1,642 runs, up to 12.18 V and 1.658 s (S, Mod).
- Faults: 426 to 435, with 52 / 28 / 30 / 100 / 82 / 143 by class (S).
- Gate timing (S):
  - gate delay 119.4 / 120.6 ns typical, 144.9 / 146.2 ns at the slowest corner;
  - arm path 195.4 to 241.0 ns;
  - permit 40.96 µs;
  - T_max to gate low 225.4 ns, against round 4's 223.0 ns.
- Every board row of the comparison table matches `TABLE.md` (116 rows).

**Form and repository**
- The order form differs from round 4's only in counts, hashes, dates, stock, the JLCDFM bullet, the silkscreen sentence, the introduction and U20's preview. Each difference is explained.
- `git diff --name-only 83a799c9 HEAD`: outside `round6/`, only `ROUNDS.md` is modified. `round4/` is untouched, and `83a799c9` is an ancestor of HEAD (M).
- Pass 1's responses: L1, L6 and L7 are in the bench gate and the form, as stated.

## Not checked

- PR 556's firmware and PR 649's kit: their branches aren't local. The in-repo `bring-up/CHECKLIST.md` is rev A's; it still lists Q2 and "U20 5-6".
- JLCPCB's live footprint and stock for C2878299, and the claim that no other part fits.
- JLCDFM, which needs a sign-in.
- The UCC5304 data sheet itself. I relied on pass 1 and on the EasyEDA and KiCad symbols agreeing.
- Where the two copper slivers are: KiCad gives no position.

## Scripts and results (this folder)

`board_vs_order.py` and `tracks_and_text.py` (KiCad's Python), `zip_and_drc.sh`, `counts.py` and `paste.py`, with their output in `results/`.
