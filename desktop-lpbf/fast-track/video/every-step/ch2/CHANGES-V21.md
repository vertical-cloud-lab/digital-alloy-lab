# Chapter 2, v2 → v2.1

What changed in chapter 2 (Making parts) for v2.1 (issue 476, `../V21.md`). The sources are PR 294's branch pinned
at `es.BASE21` (`ef2f4339`): `budget-35k/bought.csv` (the Dec 17-18 purchases), `shop/out/jan4.csv` (the Jan 4 ME
Orders list, with its middle and high in-hand dates) and the Dec 19 review (`shop/rubber-duck-dec18.md`, "review §n"
below). `load21()` in `build_storyboard.py` reads each number from these files behind a regular expression or an
assert, so the build fails if a file stops saying it. Beats marked `"v21": "changed"` or `"new"` get the blue badge.

v2 had 102 beats, and v2.1 has 103: one beat was added (2.0054), so every id from v2's 2.0054 on moves up by one.
Picture beats: 68 of 103 (66 %), against v2's 67 of 102 (66 %). Gap banners: 29, against v2's 22.

The main correction: v2 said Xometry's pieces were still to buy and would land Jan 5. Five of them were bought on
Dec 18 (economy tier, made outside the US, in hand about Wed Jan 6), MK-07 was left out, and the T3 block went on
its own order. SendCutSend's two CNC pieces and all 16 flat pieces were not bought before the break: they are on
the Jan 4 list, in hand about Jan 8 (OSH Cut) and Jan 13 (SendCutSend) in its middle case.

## Beats changed, added or removed

| v2 → v2.1 | What changed | Why (source) |
|---|---|---|
| 2.0002 → 2.0002 | Narration and panel: Xometry's five bought Dec 18 plus the T3 block (MK-24-S) on its own order; SendCutSend's 2 CNC pieces and 16 flat pieces on the Jan 4 list; 117 EB's 8 pieces plus port plate S from Jan 6. `ch2-where.png` redrawn with those groups (green: bought Dec 18) | `bought.csv`; `jan4.csv`; review §4 |
| 2.0003 → 2.0003 | First row: "Xometry's 5 bought Dec 18; SendCutSend on the Jan 4 list", value "MK-07 left out". The narration says the five were bought, not machined over the break. v2's "Details" fact named a `CHANGES.md` this folder never had; it now points at this file | `bought.csv` |
| 2.0005 → 2.0005 | Josh's row: bench work as the pieces land, Jan 6-13 (was Dec 23 and 30), tagged model | `jan4.csv`; `bought.csv` |
| 2.0017 → 2.0017 | Was "Bench work on the bought pieces". Now "Bench work: planned Dec 23 and 30, now January": PR 545's three bench sessions as a list, each with when its pieces land (Jan 8-13, the Jan 4 list's middle case), and a row for MK-22a, which isn't on the Jan 4 list. The narration says the pieces weren't bought before the break. New gap | `jan4.csv`; PR 545 `shop/out/break-plan.csv` |
| 2.0018 → 2.0018 | Title card "CNC pieces from outside" (was "CNC pieces bought now"); the subtitle says which are bought and which are on the Jan 4 list | `bought.csv`; `jan4.csv` |
| 2.0019 → 2.0019 | Was "Buy now, or make in January". Now "Bought, on the Jan 4 list, or made in January": Status and In hand columns, and an MK-24-S row. MK-07 is "left out Dec 18", made at BYU as port plate S | `bought.csv`; `jan4.csv`; review §4 |
| 2.0020 → 2.0020 | MK-09c: price on the Jan 4 list, in hand about Jan 13 (Jan 14 high) | `jan4.csv` |
| 2.0022 → 2.0022 | MK-09g: the same, and the gap says "Fix before Jan 4" in place of "Check" | `jan4.csv`; PR 504 |
| 2.0023 → 2.0023 | Was "Xometry's six precision pieces". Now five, bought Dec 18: about $820 paid with shipping and tax after a holiday discount of about $400, against $1,131.35 for the five plan rows; in hand about Wed Jan 6. MK-07's $203.46 row shows as left out, and MK-24-S as its own order (about $290). Piece names are cut at a clean place (v2 cut MK-02b's mid-word) | `bought.csv`; review §1 (ranking table), §3 |
| 2.0024, 2.0026, 2.0027, 2.0031 → same ids | MK-02a, MK-02b, MK-04, MK-03: "Price" becomes "Plan row", plus "Bought: Dec 18; in hand about Wed Jan 6". 2.0024's narration says they land about January 6 | `bought.csv` |
| 2.0029 → 2.0029 | Was "MK-05: ten substrate discs". Now "MK-05: ten discs, maybe to the model". The uploaded STEP is 39.60 across with three plain Ø2.40 holes; the drawing is Ø39.80 0/−0.025 with countersinks. Xometry builds to the model unless the note wins, so 30 holes may need countersinking (about 1 h) before FT-0. The top face as ordered is machined (Ra 1.6), not blasted, and no blast cabinet is on the list ($150-300). A corrected STEP and note are drafted for Sterling. New gap | review §3 |
| 2.0030 → 2.0030 | Was "MK-07: the rod gland plate, as drawn before PR 562". Now "MK-07, the rod gland plate: left out": its AS568-031 face O-ring (ID 44.2) would sit inside the Ø57 port. The review wants port plate S drawn on PR 562 by Dec 28 and made Jan 6-8. Gap replaced | review §4; `bought.csv` |
| 2.0034 → 2.0034 | Was "MK-24-S: the T3 block, with its bore". Now "bought on its own order": about $290 with tax (re-priced $271), in hand about Jan 5-8 (estimate from the quote's 18 days), budget line A22 (F1e in `bought.csv`). The re-quote fact went | `bought.csv` |
| 2.0036 → 2.0036 | The three Haas days: port plate S, about 6 h (3-13) Jan 6-8, isn't in PR 545's sessions yet. New gap | review §4; PR 545 |
| 2.0050 → 2.0050 | E1: the Saginaw box is pending (about $690, no ship date). New gap | `bought.csv` E1; review §1 (action 5), §9 |
| 2.0051 → 2.0051 | The door: the M3 hole at 225° breaks into the latch cutout by 0.87 mm, and the cutout is a purge leak path to seal at assembly. The gap now says so. 2.0052 is unchanged and stays open | review §2; PR 504 |
| new → 2.0054 | "Port plate S: MK-07 redrawn for the Ø57 port", with a new still, `pps-port.png`: MK-07's face O-ring inside the port, against port plate S's Ø100 flange with its O-ring outside. Panel: drawn by Dec 28 (a run on PR 562, review §4); made in 117 EB Jan 6-8 on the ST-25Y and DM-1, about 6 h (3-13); fallback Xometry's US-made Fastest tier, about $320; needed for FT-0 in the box, about Tue Jan 26. New gap | review §1 (middle case, action 8), §4 |
| 2.0058 → 2.0059 | The floor port: the review adds the Ø57 port and PR 484's 10 × M5 to MK-01's DXF before it is ordered on Jan 4 | review §4 |
| 2.0059 → 2.0060 | Port plates S and T: port plate S still needs an owner (the review proposes a run on PR 562, by Dec 28), made Jan 6-8, about 6 h. Gap reworded | review §4 |
| 2.0061 → 2.0062 | The shallow Ø40: MK-03, MK-04 and MK-05 bought Dec 18, in hand about Wed Jan 6; the nozzle, collector and cup are laser cut, on the Jan 4 list | `bought.csv`; `jan4.csv` |
| 2.0064 → 2.0065 | The T3: MK-24-S bought Dec 18, in hand about Jan 5-8 (estimate). "First flat bars about Feb 2-10 in PR 562; not re-planned" is tagged gap | `bought.csv`; PR 562 |
| 2.0066 → 2.0067 | Was "When each module is ready". Now "...: the review's middle case": S1 checks Thu Jan 21, S2 Mon Jan 25, the BYU-built piston Mon Jan 25, FT-0 first tracks Thu Jan 28 (PR 562 said about Jan 14), FT-1 first coupons Mon Feb 8 (PR 562 said about Jan 26-27). The tall Ø40 and T3 rows keep PR 562's dates, tagged gap. New gap | review §1 (`jan4_v2.py`, middle case); PR 562 |
| 2.0067 → 2.0068 | Not drawn yet in PR 562: the port plate S row says a run on PR 562 "as the review proposes", by Dec 28; the "Who" fact says no owner is named; a new row says PR 484 uses the numbers MK-40 and MK-41 too, so one set needs renumbering. The narration says port plate S has a date but no owner | review §4 |
| 2.0069 → 2.0070 | What the vendors cut: a table of what is on the Jan 4 list, by vendor, with in-hand dates, and a "Not on the Jan 4 list" row (MK-22a, gap). This also fixes v2's "about about $800" | `jan4.csv` |
| 2.0071-2.0083 → 2.0072-2.0084 | Every flat piece's "In hand" now comes from the Jan 4 list: about Jan 8 (Jan 11 high) at OSH Cut, about Jan 13 (Jan 14 high) at SendCutSend, or "not on the Jan 4 list" (gap) | `jan4.csv` |
| 2.0071 → 2.0072 | MK-01: "Before Jan 4: add the Ø57 port and PR 484's 10 × M5 to the DXF" | review §4 |
| 2.0076 → 2.0077 | MK-02d: on the Jan 4 list as drawn (Ø92 at (0, −3)); the head tilt wants Ø94 at (0, −5). Sterling was to decide by Tue Dec 22: redraw, or buy as drawn and remake (about $80). The decision isn't recorded. New gap | review §2 |
| 2.0077 → 2.0078 | MK-02e: "Jan 4 list: OSH Cut $43.21; bore Ø92 or Ø94?"; the gap says "the Jan 4 list" in place of "the order list" | `jan4.csv`; review §2 |
| 2.0082 → 2.0083 | MK-22a: the narration and the gap say it isn't on the Jan 4 list (approved Dec 17 in `order-now.md`, "later" in bom-full) | `jan4.csv`; PR 562 |
| 2.0084 → 2.0085 | MK-15a and MK-15b: the Jan 4 list buys both (need-by Jan 28); the gap says the Jan 4 list, not `order-now.md` §5, against PR 562's budget | `jan4.csv`; PR 562 |
| 2.0092 → 2.0093 | Was "JLCPCB builds and assembles it". Now "...: bought Dec 18": five assembled boards, about $580 in all (about $390 boards and assembly, about $190 UPS shipping, duties and fees), in hand about Jan 4-7, no returns on a custom build | `bought.csv` A30 |
| 2.0093 → 2.0094 | Was "Before ordering: check every placement". Now "Ordered with Confirm Parts Placement on" (Dec 18); JLC's rotations are still unverified (gap) | `bought.csv` A30 |
| 2.0094 → 2.0095 | Was "Bring-up on the bench". Now "Bring-up on the bench, and the Jan 12 gate": with no RTC4 card to copy, the board passes on PR 556's checks (clean XY2-100 frames in sigrok's decoder, ±1,000 moves the spot about 2.7 mm, the head's status bits, the calibration grid with the guide beam, and the gate dropping on all three watchdog tests). If it misses, a used RTC4 is the fallback ($340-400, about a week), as chapter 4 says. The beat now carries PR 556's badge | review §1; PR 556 `README.md` and `PROTOCOL.md` §6; `budget-35k/README.md` |
| 2.0101 → 2.0102 | Gaps still open: the list is rewritten (9 rows) with port plate S, MK-05, the box, the bench days, the head tilt's bore and MK-22a. "Settled in v2.1": MK-07 left out of the Dec 18 order, MK-24-S bought on its own | all of the above |

No beat was removed. The beats not listed keep v2's content and get no badge.

## Gap banners

Added (7):

- 2.0017: "Not re-planned: the bench days, now that the pieces land Jan 8-13"
- 2.0029: "Missing: a blast cabinet for the discs' bead-blasted top (the 50 W first shot)"
- 2.0036: "Not drawn yet: port plate S, about 6 h on the ST-25Y and DM-1, Jan 6-8 (due Dec 28)"
- 2.0050: "Not confirmed: the Saginaw box's order and ship date (E1, pending since Dec 18)"
- 2.0054 (new beat): "Not drawn yet: port plate S (owner and drawing by Dec 28, PR 562)"
- 2.0067: "Not re-planned: the tall Ø40 and T3 dates (PR 562's predate the review)"
- 2.0077: "Not recorded: MK-02d/e redrawn for the head tilt, or remade later (about $80)"

Reworded (7):

- 2.0022: "Check: ..." → "Fix before Jan 4: SendCutSend's gussets are drawn with the M5 holes PR 504 changes"
- 2.0030: "Conflict: Xometry's MK-07 is the old gland; PR 562's port plate S isn't drawn" → "Not drawn yet: port plate S,
  which replaces MK-07 (due Dec 28 on PR 562)"
- 2.0051: adds "a purge leak path to seal at assembly"
- 2.0060: "Not drawn: port plate S's boss; ..." → "Not drawn yet: port plate S (due Dec 28); port plate T's relieved bore"
- 2.0078: "the order list buys OSH Cut's flat ring" → "the Jan 4 list buys OSH Cut's flat ring"
- 2.0083: "Conflict: approved Dec 17 in order-now.md, 'later' in bom-full" → "Not on the Jan 4 list: MK-22a, approved Dec 17
  in order-now.md, 'later' in bom-full"
- 2.0085: "order-now.md §5 approves MK-15a/b" → "the Jan 4 list buys MK-15a/b"

Removed: none.

## Pictures

- New: `assets/pps-port.png` (2.0054), drawn by `draw_pps()`.
- Redrawn: `assets/ch2-where.png` (2.0002), by `draw_where()`.
- Not regenerated: the G-code clips in `/tmp/es/ch2/` (MK-03, MK-22b, MK-10c; beats 2.0032, 2.0033, 2.0038-2.0040,
  2.0042, 2.0043) from `gcode_anim.py`. Those beats are unchanged, and `es.py check 2` reports them missing only
  because this machine hasn't rendered them.

## Where the sources disagree, or are silent

- MK-22a was approved Dec 17 in `order-now.md`, is "later" in bom-full, and isn't on the Jan 4 list. Shown as a gap
  (2.0017, 2.0070, 2.0083, 2.0102).
- PR 562's dates for the tall Ø40 (Jan 5-23), its vertical bars (about Jan 30 - Feb 5) and the T3's flat bars (about
  Feb 2-10) predate the review's middle case and weren't re-planned. Shown as gaps (2.0065, 2.0067).
- PR 545's bench days (Dec 23 and 30) weren't re-planned for pieces that land Jan 8-13 (2.0017).
- The review asks for port plate S's owner "this week" and proposes a run on PR 562. No owner is recorded, so v2.1
  says "proposed" (2.0054, 2.0060, 2.0068).
- MK-02d/e's bore (Ø92 as drawn, Ø94 for the head tilt) was Sterling's call by Tue Dec 22; the outcome isn't in the
  sources (2.0077, 2.0078).
- MK-15a/b: the Jan 4 list buys them; PR 562's budget has them wait (2.0085).

## After the merge (cross-chapter QA)

- 2.0017 and 2.0020: reworded so the narration doesn't say "13 inches the review's middle case" (es.py reads "13 in" as inches).
