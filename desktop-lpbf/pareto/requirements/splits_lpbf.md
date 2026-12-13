# Desktop LPBF and fast track: split versions and branches not merged back

Taken from `docs/requirements/splits.md` on `origin/claude/issue-401-20261212-0746` (commit `ceec512b`). That file is
a snapshot from the morning of Dec 12, read to about 09:00 UTC. The "Now" column was re-checked read-only at about
19:10 UTC the same day, using `git merge-base`, `git rev-list` and the PR list. Nothing was merged, closed or pushed.

Line numbers refer to `splits.md`.

## The two machines are still off main

| What | Branches and PRs | What it contains | Recommendation (splits.md) | Now |
|---|---|---|---|---|
| **FT-1, the fast track, and the full machine** (lines 59-112, 119) | PR 294 `claude/desktop-lpbf-fast-track` → PR 266 `claude/issue-260-20261113-2332` → main | **PR 294:** FT-1, stacked in one column on a bench (`desktop-lpbf/fast-track/`, model `cad/ft_model.py`). Since Dec 12 it also holds the Pareto study under `desktop-lpbf/pareto/`. **PR 266:** the full machine, horizontal on a VLM tray, with `decisions.md` and `execution-plan.md`. The branches split on Nov 26 (merge base `65234e33`). | Let the running children land, relabel the tall cabinet, merge 266 into main (conflict: `.gitignore`), then retarget 294 to main (conflict: one hunk in `desktop-lpbf/README.md`; keep all four rows). "Two machines, two PRs" stays. | Both PRs still open, and main still has no `desktop-lpbf/`. PR 294's branch has 1,319 commits PR 266's lacks (803 in splits.md); PR 266 has 520 of its own. |
| **The tall cabinet shown as "the model"** (lines 25-57, 118) | PR 266's branch: `cad/lpbf_model.py`, `cad/out/desktop-lpbf.step`, `cad/img/` (`assembly.gif`, `build-cycle.gif`, `overview.png`, `overview-open.png`, `section.png`, `exploded.png`), all from `5cae570d` (Nov 17) | The first concept: a 660 × 410 × 1010 mm T-slot cabinet. It lost to the horizontal layout the same day, but README §1a still opens with its renders. No render shows today's 719.6 mm low model. | Relabel: render `cad/lpbf_low.py` for §1a, move the tall cabinet under a "History" heading, and mark the model and STEP as history. | Unchanged. PR 266's head is `207e9418` (Dec 11), and its README still cites `lpbf_model.py` 3 times. |

## Stale or frozen copies on the fast-track branch

| What | Branches and PRs | What it contains | Recommendation (splits.md) | Now |
|---|---|---|---|---|
| **The PRC rule** (lines 110, 120, 232-233) | PR 294's branch | `fast-track/README.md` and `day0/README.md` still say "no PRC-made laser, new or used" (Dec 9). The Dec 11 lift is in `fast-track/execution-plan.md` (PR 374), and D9 is in PR 266's `decisions.md` (PR 373). | Update both lines in the next run on PR 294. | Still stale at `45d776f7`: `fast-track/README.md:609` and `fast-track/day0/README.md:152`. |
| **Shared files frozen** (lines 105-108, 121) | `desktop-lpbf/bom.csv` and `low-profile.md`: PR 294 has PR 266's Nov 26 copies | PR 266's `bom.csv` has changed by +37/−30 lines since. Fast-track docs that read `../bom.csv` see the Nov 26 copy, which is the mismatch Sterling flagged. | Resolved by the merge above. | Both files still differ between the two branches. |
| **Two execution plans** (line 122) | `desktop-lpbf/execution-plan.md` (PR 266, Dec 11: v1 = B3 by hand) and `desktop-lpbf/fast-track/execution-plan.md` (PR 294, Dec 11: FT-1) | Same day, one plan per machine. Both predate the Dec 12 Pareto ping and its 120 V, 300 W default. | Leave both, and revise after the Pareto runs report. | Neither revised: the fast-track plan last changed Dec 11 at 16:15 UTC, PR 266's on Dec 11. |

## Branches and PRs not merged into their parent

| What | Branches and PRs | What it contains | Recommendation (splits.md) | Now |
|---|---|---|---|---|
| **Fabrication gaps (MIT HTMAA crosswalk)** (line 123; desktop-lpbf.md:308) | PR 345 `claude/issue-344-20261209-1859` → PR 266 | PR 345's ranked list of fabrication gaps: a bench scope set, a vacuum welder and helium test, a leak-test kit, and a desktop CNC. Its questions are unanswered. | Merge into PR 266 if the list is wanted (trial merge clean). | Open. It has 11 commits not on PR 266, and PR 266 has 19 since it forked. |
| **GPU DEM results from ORC** (lines 93-94, 217) | No-PR `claude/pr-355-20261212-0307` | GPU DEM results for `powder-deposit.md` (issue 346, the hopper at real size) and `doser-line.md` (issue 347), which PR 355 merged without | Leave it until the ORC run finishes. | Not in the fast-track branch: now 15 commits (11 in splits.md). The last ones, Dec 12, include the real-size 112 mm plate and the doser-line reruns. |
| **Fixturing (issue 409)** (line 125) | PR 421 `claude/ft-fixturing-20261212` → fast-track | How FT-1 is fixed to its table and the room, with stiffness and stability checks. It touches `fab/parts.py`, `parts.csv` and 24 other files. | Leave it until it finishes. (splits.md: nothing pushed by 09:00.) | PR open, 8 commits, not merged. |
| **Commercial printer surveys** (line 124) | PR 166 `copilot/research-lpbf-printer-options`; PR 193 `unmerged/byu-vcl-issue-61`; PR 245 `claude/issue-133-20261109-2307`; PR 169 `copilot/add-3d-printing-setup`; PR 57 `copilot/create-list-metal-3d-printers` | PR 166: `lpbf-printer-options.md`. PR 193: `lpbf-parameter-openness.md`, `lpbf-vendor-company-histories.md`, and the Xact Metal Edison runs in `outputs/issue-61-xactmetal-lit/`. PR 245: `equipment/printer-survey/` (Nov 9). PR 169: the Aconity MIDI setup. PR 57's branch has no public files. These feed the commercial points (issue 393). | Merge 245 and 193, and supersede 166 with 245 after moving anything unique. Leave 169, close 57. All merge cleanly into main. | All five still open. The commercial Pareto run they bear on (PR 405) merged into the fast-track branch on Dec 12. |

## In flight in splits.md, merged since

splits.md lists these as running children to land before the big merge (lines 87-94, 125). All of them are now in
`claude/desktop-lpbf-fast-track`, merged Dec 12 between 18:41 and 18:49 UTC, so they are no longer splits from the
fast track, though they are still off main with it:

| PR | Branch |
|---|---|
| Pareto 395 | `claude/pareto-safety-20261212` |
| Pareto 396 | `claude/pareto-optimizer-20261212` |
| Pareto 397 | `claude/pareto-gas-cfd-20261212` |
| Pareto 399 | `claude/pareto-process-20261212` |
| Pareto 400 | `claude/pareto-bed-recoater-20261212` |
| Pareto 403 | `claude/pareto-controls-20261212` |
| Pareto 404 | `claude/pareto-outsourced-parts-20261212` |
| Pareto 405 | `claude/pareto-commercial-20261212` |
| Pareto 410 | `claude/pareto-chamber-20261212` |
| 414 | decision video v3.1 |
| 415 | CAD fidelity, issue 407 |
| 416 | video v4 |
| 417 | chilled water, issue 411 |
| 418 | Ø40 hopper fix, issue 413 |
| 419 | safety kit, issue 412 |
| 420 | cabinet FEA, issue 408 |

splits.md's ordering note was to merge PR 415 before the hopper fix's PR, or rebase that PR on 415. Both are now in.

## Related LPBF work, not the desktop machine

All of these merge cleanly into main.

| What | Branches and PRs | What it contains | Recommendation (splits.md) | Now |
|---|---|---|---|---|
| **How many process parameters** (line 178) | PR 20 `copilot/explore-24-parameters` vs PR 243's four-parameter Sobol (M2 pilot) | PR 20: Edison on issue 19's "24 or more" LPBF parameters. PR 243: the parameter choice for one study. They don't conflict. | Merge PR 20 as the record for issue 19. | PR 20 and PR 243 both open. |
| **Keyhole models** (line 161) | PR 249 → PR 238 | Open-source alternatives to the AM module for keyholing. PR 238 gained 6 commits (the same-time CFD comparison) after 249 forked. These bear on melt-pool checks. | Merge 249 into 238, then 238 into main (conflict: `.gitignore`). | Both open. |
| **Al LPBF network figure** (line 203) | No-PR `claude/issue-284-20261125-2157` (Nov 25) | The Al LPBF version of the workflow-network figure, which isn't in the paper branch | Open a PR. | Unchanged: 9 commits. |
| **Mg LPBF assessment** (line 205) | No-PR `claude/issue-319-20261202-1707` (Dec 2) | An assessment of Mg in LPBF | Open a PR. | Unchanged: 23 commits. |

## Process splits that affect fast-track runs

- **Push rule** (line 186). CLAUDE.md says "Use the wrapper for pushes to this run's own branch". His Dec 11 and
  Dec 12 pings say never use the push helper, only `git push origin HEAD:<branch>`. splits.md's recommendation is to
  update CLAUDE.md if the new rule is meant for every run.
- **Skills in two folders** (line 187). PR 294 has `.github/skills/assembly-animation`, but `.claude/skills/` is the
  folder Claude Code loads. splits.md's recommendation is to pick `.claude/skills/`.

## Checked: no split

These are from splits.md lines 219-234.

- PR 266's `r10-*` and `r11-*` study branches and `claude/issue-352-20261210-1406` are contained in it.
- The eight fidelity and subsystem PRs (354-357, 359-362) are merged into PR 294.
- PRs 364, 383 and 398 are one branch, merged into PR 294 three times.
- PR 175's sieve order (No. 60 scalp, 20-63 um) matches PR 266's `powder-spec.md`.
