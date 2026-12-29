# Merge order for FT-1's open PRs, and what breaks that git does not flag

Part of the Dec 26 consistency audit (issue 660). Nothing here was merged or pushed: every trial merge is a set of
loose git objects made with `git merge-tree --write-tree` and `git commit-tree`, and a text-only scratch worktree
under `/tmp`. Heads audited: PR 294 `499a3a4`, 649 `24ce205`, 653 `43c39a4`, 504 `cf54bf0`, 508 `c7437d4`,
511 `cc3a034`, 498 `fe653cc`, 505 `59cf1d8`, 510 `bda5bdc`, 556 `6b4855a`, 562 `85ab455`, 506 `2837a3a`,
500 `7fdcf98`, 517 `4395741`. None had moved from the commit the audit was given.

## The answer

**Order:** 649 → 653 → 504 → 508 → 511 → 498 → 505 → 510 → 556 → 562 → 506 → 500 → 517.

- **The order does not change the amount of hand work.** Seven orders were tried, one of them greedy (at each step
  the PR with the fewest hand-resolved hunks). All give 47 files to resolve by hand and 129 to 133 hunks, plus 75
  to 79 generated files to rerun ([`out/orders-compared.csv`](out/orders-compared.csv)). So the order above is
  chosen by dependency, not by count:
  - 649 then 653: the scan controller, stacked, and clean against everything.
  - 504 and 508: clean.
  - 511, 498, 505: one hand file each.
  - 510 → 556 → 562: the three that edit `control/ftctl`. PR 510 first (it merges clean), then the XY2-100
    controller, then the build modules, which touches the most supervisor code.
  - 506 → 500 → 517: wiring, then power, then gas monitoring. PR 517's own text defers its box pressure
    transmitter "on the strength of" PR 506's Magnehelic gauge, so 506 goes first; 506 and 500 both edit
    `control/make_tables.py`.
- **Git's conflicts are the small part.** Four things break without a conflict (below): the BOM's row numbers
  shift, added-line ids collide, the Python that two PRs edited does not import after a mechanical merge, and the
  Jan 4 list is older than the ledger it is built from.
- **Regenerate once, at the end.** 75 of the 122 conflicted file instances are script outputs. Resolving them by
  hand at each step is wasted work.

## Conflicts at each step

Measured with [`chain_merge.py`](chain_merge.py) (`--order 649,653,504,508,511,498,505,510,556,562,506,500,517`).
"Regenerate" files are written by a script in the repo; the full list with each file's generator is in
[`out/chain-final-files.csv`](out/chain-final-files.csv).

| Step | PR | Head | Conflicted files | Regenerate | Resolve by hand | Hand hunks | Files to resolve by hand (hunks) |
|---|---|---|---|---|---|---|---|
| 1 | 649 (scan controller assembly checks) | `24ce205` | 0 | 0 | 0 | 0 | none |
| 2 | 653 (scan controller rev A1 (round 6)) | `43c39a4` | 0 | 0 | 0 | 0 | none |
| 3 | 504 (shop programs) | `cf54bf0` | 0 | 0 | 0 | 0 | none |
| 4 | 508 (commissioning marks) | `c7437d4` | 0 | 0 | 0 | 0 | none |
| 5 | 511 (hopper capacity) | `cc3a034` | 1 | 0 | 1 | 1 | `parts.csv` (1) |
| 6 | 498 (fasteners) | `fe653cc` | 12 | 11 | 1 | 1 | `bom-full/lines/monitoring-safety.csv` (1) |
| 7 | 505 (procedures) | `59cf1d8` | 16 | 15 | 1 | 4 | `budget-35k/README.md` (4) |
| 8 | 510 (ftctl features) | `bda5bdc` | 0 | 0 | 0 | 0 | none |
| 9 | 556 (XY2-100 controller, ftctl) | `6b4855a` | 14 | 7 | 7 | 16 | `README.md` (1), `bom-full/lines.py` (1), `budget-35k/README.md` (7), `control/ftctl/hw/sim.py` (1), `control/ftctl/logger.py` (1), `control/ftctl/supervisor.py` (3), `parts.csv` (2) |
| 10 | 562 (build modules) | `85ab455` | 18 | 6 | 12 | 39 | `README.md` (1), `budget-35k/README.md` (14), `budget-35k/adds.csv` (2), `budget-35k/budget.py` (4), `budget-35k/decisions.csv` (1), `control/README.md` (3), `control/ftctl/faults.py` (2), `control/ftctl/hw/interfaces.py` (1), `control/ftctl/hw/pinode.py` (2), `control/ftctl/hw/sim.py` (3), `control/ftctl/supervisor.py` (5), `parts.csv` (1) |
| 11 | 506 (wiring and gas) | `2837a3a` | 13 | 7 | 6 | 15 | `budget-35k/README.md` (10), `budget-35k/adds.csv` (1), `budget-35k/decisions.csv` (1), `budget-35k/reads-2026-12-17.csv` (1), `control/make_tables.py` (1), `parts.csv` (1) |
| 12 | 500 (installation, power, safety) | `7fdcf98` | 21 | 12 | 9 | 28 | `README.md` (1), `budget-35k/README.md` (10), `budget-35k/adds.csv` (1), `budget-35k/decisions.csv` (1), `control/README.md` (3), `control/diagrams/draw.py` (4), `control/make_tables.py` (4), `day0/cb154-facility.md` (1), `parts.csv` (3) |
| 13 | 517 (gas monitoring, powder, ordering) | `4395741` | 27 | 17 | 10 | 29 | `README.md` (3), `bom-full/lines.py` (1), `bom-full/lines/electrical.csv` (1), `bom-full/lines/monitoring-safety.csv` (1), `budget-35k/README.md` (14), `budget-35k/adds.csv` (1), `budget-35k/budget.py` (4), `budget-35k/decisions.csv` (1), `control/make_tables.py` (1), `parts.csv` (2) |

Totals: 122 conflicted file instances; 75 are generated files to rerun; 47 need a person (25 hand-kept ledgers and text, 6 part-generated README, 16 scripts), 133 hunks.

**A second count (retry run, Dec 29).** [`../checks/merge_order_recount.py`](../checks/merge_order_recount.py)
chains the same order with its own code and another way of resolving each step (`git merge-tree -X theirs`:
every conflicting hunk takes the PR's side, where `chain_merge.py` union-merges the hand-kept files). Steps 1 to 4
are clean in both, and the files a person has to resolve agree step by step within one: 46 in all against 47.
The one-file differences are `parts.csv`, whose later conflicts depend on how its earlier ones were resolved.
The totals differ only in generated files (135 conflicted instances against 122), which are rerun at the end
either way. Merged alone into PR 294's head, which depends on no resolution rule, the PRs give 0 (649, 653,
504, 508), 1 (511, 510), 10 (505), 11 (506), 12 (498, 500), 13 (562), 15 (556) and 17 (517) conflicted files
([`../checks/merge_order_recount.txt`](../checks/merge_order_recount.txt)).

What a careful person does with each kind:

| File | Kind | Resolution |
|---|---|---|
| `parts.csv` | hand-kept, but `budget-35k/budget.py` rewrites its four phase columns on every row | Take the PR's hand-edited fields row by row (27 field changes and 13 new rows in all, listed in [`out/smart-merge-log.csv`](out/smart-merge-log.csv)); leave the phase columns for `budget.py --mark`. "Take both sides" is wrong here: a union merge repeats most rows (383 rows for 187 ids, 173 ids more than once, measured). |
| `budget-35k/adds.csv` | hand-kept | Take both sides' rows, then renumber: 18 ids collide (below). One real conflict: A30 (below). |
| `budget-35k/decisions.csv` | hand-kept | Take both, then merge two pairs of rows that decide the same thing (below). |
| `budget-35k/README.md` | hand text; tables between `BEGIN`/`END` markers come from `budget.py` | Keep PR 294's text for the Dec 18 buys, add each PR's paragraph, rerun `budget.py` for the tables. 57 to 59 hunks in all, the largest single piece of hand work. |
| `budget-35k/budget.py`, `bom-full/lines.py`, `control/make_tables.py`, `control/diagrams/draw.py`, six files in `control/ftctl` | scripts | Merge by hand and run the tests. 16 file instances, 38 hunks. |
| `README.md`, `control/README.md`, `day0/cb154-facility.md`, `bom-full/lines/*.csv`, `budget-35k/reads-2026-12-17.csv` | hand-kept | Take both sides' lines; one hunk each in most. |
| everything under `bom-full/` except `lines/`, `budget-35k/out/`, `shop/order-now.md`, `shop/out/`, `control/io-list.csv`, `control/power-budget.csv`, `control/diagrams/*.svg` and `.png`, `fab/out/`, `fab/drawings/` | generated | Take either side and rerun, in this order: `shop/order_list.py`, `bom-full/bom_full.py`, `bom-full/reconcile.py`, `bom-full/orders.py`, `budget-35k/budget.py`, `bom-full/check.py --cap`, `bom-full/report.py`, `shop/jan4_list.py`, `shop/jan4_summary.py`, `control/make_tables.py`, `control/diagrams/draw.py`, and the `fab/` scripts for PR 517's drawing changes. |

## What breaks without a git conflict

### M1. The BOM's row numbers shift, and four ledgers point at rows by number (should-fix)

- **Place:** `bom-full/bom_full.py` numbers `bom-full.csv`'s rows by sort order. `budget-35k/bought.csv`
  (`covers`), `budget-35k/decisions.csv` (rows matched by `bom`), `budget-35k/adds.csv` (`replaces`) and
  `shop/out/jan4.csv` (row names) on PR 294 `499a3a4` refer to those numbers. `shop/jan4_list.py` line 121
  (`PENDING_BOM`) hardcodes five of them to mark the box, the 15 V supplies and the input board as conditional
  lines. PR 506's `adds.csv` A55 to A57 replace BOM rows by number too.
- **What goes wrong:** PRs 498, 505, 508, 510, 517 and 556 add or remove BOM lines. After they merge and
  `bom_full.py` reruns, the BOM has 617 rows in the trial merge in place of 578, and **362 of the 381 row numbers that other ledgers
  use point at a different row.** Example: `bought.csv` says the laser's purchase covers B0073. After the merge
  B0073 is the scan head and the laser is B0074. The f-theta lens's number becomes a printed part, the process
  box's a rivet nut, the 15 V supplies' a Unistrut nut. `budget.py` would then mark the wrong rows as bought and
  list bought parts as still to buy, and nothing fails.
- **How I know:** measured. [`bom_id_shift.py`](bom_id_shift.py) compares PR 294's committed BOM with the one
  `bom_full.py` writes on the merged tree ([`out/bom-id-shift.csv`](out/bom-id-shift.csv)). Second,
  independent: PR 517's own `budget.py` says the same in its header ("a line added to an earlier sub-assembly
  shifts every later bom_id") and adds `bom-guard.csv` for the decisions it knew of. `bought.csv` did not exist
  when PR 517 forked, so the guard does not cover it.
- **Smallest fix:** after the last merge, rerun `bom_full.py`, then re-key the four ledgers from
  `out/bom-id-shift.csv`'s last column (the row's new number), fix `PENDING_BOM`, and extend PR 517's guard to
  `bought.csv`.
  Better, later: key them by vendor and part number.
- **Who and when:** whoever merges; before the Jan 4 list is regenerated.

### M2. Eighteen added-line ids are used twice (should-fix)

- **Place:** `budget-35k/adds.csv`. PR 294 added A32 to A41 and A70 after the branches forked (cooling loop,
  beam dump). PR 517 `4395741` uses A32 and A33 (paint cans, isopropyl alcohol). PR 506 `2837a3a` uses A40 to
  A53 (wiring W01 to W14). PR 562 `85ab455` uses A40 to A53 (build-module interface, tall module).
- **What goes wrong:** git keeps both rows under one id. The ids are cited in `parts.csv` phase notes, in
  `budget-35k/README.md`, in `shop/order-now.md` ("A41-A43 and A45-A53") and in the Jan 4 list, so each citation
  becomes ambiguous: "A40" is a flow switch, a cable or a valve set depending on the branch.
- **How I know:** measured two ways: [`../ledger/threeway.py`](../ledger/threeway.py) (same id added by two
  branches with different content: 12 between 506 and 562; 6 against PR 294) and
  [`smart_merge.py`](smart_merge.py), which had to renumber 18 rows to run.
- **Smallest fix:** the later-merged PR renumbers its rows to free ids (A71 and up; the trial's mapping is in
  `out/smart-merge-log.csv`) and changes every citation in its own text.
- **Who and when:** whoever merges 562, 506 and 517; at merge.
- Also in `adds.csv`: **A30** (the scan controller board). PR 294 says 5 assembled (about $550), bought Dec 18
  and since refunded; PR 500 `7fdcf98` changed the same row to 2 assembled and 3 bare (about $400) to fit its
  own additions under the cap. Neither is current: see the ledger report, L02.

### M3. Two decisions are written twice (later)

`budget-35k/decisions.csv` rows `G2b | id | later` and `B0247 | bom | qty` are added by both PR 517 and PR 562
with different wording and different "when" (PR 517: the second FT-1 cylinder waits for EHS; PR 562: FT-1's own
third cylinder now, the second after the industrial hygienist clears a fourth). They agree in substance. Keep one
of each. `parts.csv` G2 and G2b's `phase_when` differ the same way and are rewritten by `budget.py`.

### M4. The scripts two PRs edited do not run after a mechanical merge (should-fix)

- **Place:** `budget-35k/budget.py` (PRs 562 and 517, 4 hunks each, against PR 294's Dec 18-22 changes for
  `bought.csv`), `control/ftctl/supervisor.py`, `hw/sim.py`, `hw/pinode.py`, `hw/interfaces.py`,
  `faults.py`, `logger.py` (PRs 556 and 562 against 510), `control/make_tables.py` (506, 500, 517),
  `control/diagrams/draw.py` (500), `bom-full/lines.py` (556, 517).
- **What goes wrong:** with both sides' lines kept, `budget.py` stops with an IndentationError at line 346,
  so `check.py --cap` cannot run, and `control/ftctl/hw/sim.py` has a SyntaxError at line 417, so no control
  test collects. **The merged plan's total against the $35,000 cap has not been computed by anyone.** Each PR
  balanced its own additions with its own cuts (506: about +$1,100 and −$1,100; 517: +$1,000 and −$1,000; 562:
  +$500 and −$1,800; 500: +$300 and −$300), each against the Dec 17 plan, and PRs 517 and 562 both carry a decision row for
  the same cylinder deferral, so its saving may be counted twice.
- **How I know:** measured ([`out/generators-merged-union.log`](out/generators-merged-union.log),
  [`out/pytest-summary.txt`](out/pytest-summary.txt), [`../ledger/out/plan-rows-delta.csv`](../ledger/out/plan-rows-delta.csv)).
  This shows a mechanical merge fails, not that a careful one would: I did not hand-merge the code.
- **Smallest fix:** hand-merge the ten scripts (38 hunks), run `python -m pytest tests` in `control/` and
  `check.py --cap`.
- **Who and when:** whoever merges 556, 562 and 517; the cap result before the Jan 4 order is placed.

### M5. The control tests, before and after

Run in one fresh environment (Python 3.14, numpy 2.6, pytest 9.2) on text-only checkouts:

| Tree | Passed | Failed | Skipped |
|---|---|---|---|
| PR 294 `499a3a4` | 169 | 7 | 2 |
| PR 510 `bda5bdc` | 291 | 7 | 3 |
| PR 556 `6b4855a` | 574 | 7 | 30 |
| PR 562 `85ab455` | 188 | 7 | 2 |
| PR 508 `c7437d4` | 186 | 6 | 2 |
| merged, both sides' lines kept in conflicted scripts | 0 collected | SyntaxError | |

The same seven fail on PR 294 and on each branch (`test_build_sim.py::test_argon_low_flow_in_dwells_and_block_offset`,
`test_custom_control.py::test_program_limits_table_is_current`, `test_faults.py::test_o2_hold_between_layers_then_resume`,
`test_faults.py::test_dwell_timeout`, and three in `test_loop.py`), so no branch adds a failure. I did not find
out why they fail. The checkouts had no binary files (`.npz`, `.h5`, `.png`), which may explain some; the
supervisor audit should rerun them on a full checkout.

### M6. The same part added twice under two vendors (later)

PR 517 and PR 508 both add the Ohaus STX223 balance as P4, from different vendors and with the part number
written two ways, so `bom_full.py` keeps two rows. PR 508 also adds BOM lines for P7 (an analytical balance and
a density kit) with no `parts.csv` row. Pick one vendor for P4 and add P7's row.

### M7. The Jan 4 list is older than the ledger (should-fix; detail in the ledger report, L06)

`shop/out/jan4.csv` was last written at `a308c8c4` (Dec 19). `budget-35k/bought.csv` and the plan were updated
at `154942fd` (Dec 22). Rerunning `shop/jan4_list.py` on PR 294's head, with no merge at all, changes the list.

## PR 294's own base

PR 294's base is `claude/issue-260-20261113-2332` (`1b0a4b0`), not `main`. Measured with `git merge-tree`:

| Merge | Text conflicts |
|---|---|
| PR 294 `499a3a4` into its base `1b0a4b0` (the base has 534 commits PR 294 lacks) | 1: `desktop-lpbf/README.md` |
| the base `1b0a4b0` into `main` `4e7123c` | none |
| PR 294 `499a3a4` straight into `main` | none |

The thirteen PRs above all target PR 294's branch (653 targets 649's), so they can merge into it in the order
given and reach `main` with it.

## Outside the list: the nine other PRs that target PR 294 (retry run, Dec 29)

Heads fetched at 02:41 UTC; `git merge-tree --write-tree --name-only` of each into PR 294's head (`499a3a4`) and
into the scratch merge of all thirteen (`435ae536`, local only, never pushed).

| PR | Head | Into PR 294's head | Into the scratch merge of the 13 | What it is |
|---|---|---|---|---|
| 484 | `50712992` | clean | clean | alternatives to the Zaber stages, `motion-alternatives/` only |
| 507 | `44784b04` | clean | clean | every-step video chapters, `video/` only |
| 535 | `8e572bc1` (draft) | clean | clean | simulation audit, `desktop-lpbf/analysis/` and 10 lines of `analysis/cfd/geom.py` |
| 539 | `b5143e9e` | clean | not run | spreading simulations, `desktop-lpbf/analysis/` and two parent-folder notes |
| 540 | `501dd45e` (draft) | clean | not run | powder calibration simulations, `desktop-lpbf/analysis/` |
| 545 | `9b9109f4` | clean | 7 files: the break plan and its outputs | the break staffing plan, `shop/` |
| 548 | `873536b0` (targets 545) | clean | 7 files, the same | the same plan, next revision |
| 563 | `de42c333` | `budget-35k/budget.py`, `shop/order-now.md` | `shop/order-now.md` | return terms and incoming tests: `shop/returns.md`, `returns.csv` |
| 620 | `05e4f50d` | clean | clean | every-step video v2, `video/` only (346 files) |

None of them changes a design-of-record file except PR 563's `budget.py` (the cap check) and `order-now.md`. PR 563
is Dec 18 and still plans the RTC4 card and a Cloudray CW-6000DN; its eBay late-package rule corrects this audit's
C-16. Merge it after the thirteen with `order-now.md` by hand, or carry its dates into PR 294 and close it. The
break-plan PRs conflict only with themselves and with the thirteen's edits of the same plan; they carry no design.

## Reproduce

```
python3 chain_merge.py --order 649,653,504,508,511,498,505,510,556,562,506,500,517 --tag final
python3 chain_merge.py --greedy --tag greedy
python3 report.py
python3 smart_merge.py --order 649,653,504,508,511,498,505,510,556,562,506,500,517
python3 bom_id_shift.py <PR 294 fast-track dir> <merged fast-track dir after bom_full.py>
```

The scripts read a clone that has the branches fetched (`FT1_REPO`, or the path at the top of each). On a
partial clone, fetch the text blobs first: a listing with sizes fetches them one at a time.

## Not checked

- A careful hand merge of the ten scripts, and so the merged cap total and the merged test results.
- Conflicts in binary files other than the two git reported (`control/diagrams/power-single-line.png`,
  `fab/drawings/MK-15c.pdf`); both are regenerated.
- PRs outside the audit's list that also target PR 294: surveyed by the retry run, below (561 and 564 were read
  as reviews, not merged).
- Cold rule: I did not open `shop/rubber-duck-dec18.md`, `shop/duck/`, `assumptions-audit/`, `ablation/` or
  `study-rev-a1/review/system/`. One early file-name search over `*.py` could have matched files in
  `shop/duck/`; it returned none, and no content from an excluded file was read.
