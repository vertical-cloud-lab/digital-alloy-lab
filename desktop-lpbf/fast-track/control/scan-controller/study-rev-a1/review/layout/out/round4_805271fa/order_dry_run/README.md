# Round 4 at `805271fa`: a dry run of its own export and order gate

**Superseded in two points at 12:16 UTC.** Round 4's commit `d8188339` took the override for the two bare test
pads into its own `order-overrides.json` and changed Q2 to Nexperia's BSS138P (C75547). The run on that commit is
in [`../../round4_d8188339/`](../../round4_d8188339/SUMMARY.txt). The patch linked below was rebuilt for it at
12:26 UTC and now holds the three body records only (C75547, C92651, C2859595); the version this note describes,
with the override entry and a record for C82045, is in the patch file's history. The rest of this note stands as
the record of the 11:59 UTC run.

Not order files. Round 4's board was pushed at 11:48 UTC on 2026-12-25 with its silkscreen still to do, and it had
no order files. This is what its own `export.py gerbers jlc` says in a scratch copy of `round4/` (with `kicad/lib`
and `design/board_spec.json` beside it), run at 11:59 UTC. Nothing in `round4/` was changed.

| Pass | What was in the scratch copy | The gate |
|---|---|---|
| 1 | `round4/` as pushed | **Refused.** `cpl_landing` 46 (there is no footprint fit yet, so every row has KiCad's rotation and origin) and `paste` 2 |
| 2 | and the footprint fit run on round 4's board (`jlc_footprint_check.py`, with JLC's library records for every number in its BOM) | **Refused.** `paste` 2 only: the Pico's two bare test pads, which are intended. Round 4's `order-overrides.json` is rev A's and has no entry for them |
| 3 | and the entry of [`../../../fixes/02-order-gate-bare-test-pads.patch`](../../../fixes/02-order-gate-bare-test-pads.patch) in `order-overrides.json` | **Passed**, with four rows it could not check (below) |
| 4 | and body records for the three new part numbers in `jlc_bodies.json` | **Passed, every row checked**: 190 of 190 land, 190 of 190 bodies, no collision ([`ORDER-CHECKS.md`](ORDER-CHECKS.md)). The same BOM and placement file as pass 3 |

So round 4 needs two things before its export writes order files: the footprint fit on its own board, and the
override for the two bare test pads. A third lets its gate check the parts that changed: the three body records.
[`../../../fixes/04-round4-order-gate.patch`](../../../fixes/04-round4-order-gate.patch) holds the override entry
and the three records as a patch against `round4/`. It was tested the way a person would use it, at 12:02 UTC: a
fresh copy of `round4/`, the patch applied with `git apply`, the fit run, then the export, which passed with the
same two files. The patch is not applied here.

What pass 3 shows:

- **The BOM** has 85 rows for the same 190 parts. Against the released BOM five rows change and one is added
  ([`bom_rows_differing_from_released.txt`](bom_rows_differing_from_released.txt)): U50's number, the optocouplers'
  value and number, Q1's row (Q2 gets its own, BSS138 C82045), and R8 and R9 move from the 100 kΩ row to R36's
  4.7 kΩ row. Round 4's `design.py` carries these numbers itself; no stored parts table is involved.
- **The placement file** differs from the released one in six rows
  ([`cpl_rows_differing_from_released.txt`](cpl_rows_differing_from_released.txt)): C4, C5, C10 and D3 (moved to L1
  by the placement review), Q2 by 0.08 mm and U50 by 0.04 mm (the new numbers' library footprints have their
  origins there). My own check of that file against the paste Gerber: 138 two-pad parts, none off by more than
  0.02 mm ([`cpl_vs_paste.json`](cpl_vs_paste.json)).
- **The gate could not check the four parts whose numbers changed.** `cpl_landing` says 186 land and lists Q2, U20,
  U21 and U50 as "unverified"; `jlc_body_collision` checked 186 of 190 with JLC's body and four "without JLC data".
  The cause is that `round4/jlc_bodies.json` is rev A's and has no record for C82045, C92651 or C2859595. The
  footprint fit, which does read JLC's library records, places all four: U50 with no flag, and Q2, U20 and U21 with
  a "residual" flag of 0.28, 0.22 and 0.22 mm, because JLC draws those land patterns with a different lead span
  than the board's footprints. That matches what this review read from the same records for round 2's rows
  (section 11 of the report). With the three records added (pass 4, patch 04) the gate checks them itself and all
  four land. The records were derived by the repo's own `assembly_checks.py --update-bodies` from JLC's library
  records; the 77 records already in the file came out unchanged in everything but their retrieval time.

To do again on the finished board: this run, then `scripts/check_board.sh`, then JLCDFM.
