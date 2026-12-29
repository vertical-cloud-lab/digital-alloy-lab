# Patches for files that live on other open PRs

Some fixes belong in files that are not on this branch. This run does not push to another PR's branch, so each fix
is a patch here, made and tested against that PR's head. To take one, from the repository's root on that PR's branch:

```bash
git apply --check desktop-lpbf/fast-track/audit-dec26/fixes/patches/pr-556/0001-calibration-grid-keep-out.patch
git apply desktop-lpbf/fast-track/audit-dec26/fixes/patches/pr-556/0001-calibration-grid-keep-out.patch
```

(From another branch, read the patch with `git show origin/claude/ft1-audit-fixes:<path>` first.)

| Patch | Applies to | What it fixes | Checked how |
|---|---|---|---|
| [`pr-556/0001-calibration-grid-keep-out.patch`](pr-556/0001-calibration-grid-keep-out.patch) | PR 556 at `6b4855a3` | **The calibration grid's mark on the lens axis** (audit 3, F14; audit 7, C-26). `fieldcal.grid_points` leaves out every node whose cross would come within the back-reflection keep-out (15 mm about the lens axis, from the config): 101 crosses of 113 at a 5 mm pitch, 25 of 29 at 10 mm, and the check grid the same way (`shift_mm`). The orientation L moves from beside the lowest node, 2.1 mm from the axis, to beside the node farthest from it. `grid_layer` refuses to build a layer with a stroke inside the keep-out, and `Xy2Scan.load_layer` refuses to load one (refusal `BR_RULE`), so a bench script that skips the supervisor is stopped too. `calibration.md` and the README give the new snippet, counts and simulated residuals (8 µm RMS and 13 µm at worst, where they said 9 and 21) | `git apply --check` on a clean checkout of `6b4855a3`. Audit 3's own `pr556_grid_run.py` before and after: 25 of 228 marks inside the keep-out, the nearest on the axis, then 0 of 204, the nearest 15.24 mm away ([`checks/pr556-grid-before-after.json`](../checks/pr556-grid-before-after.json)). PR 556's control tests with the patch: 612 passed, 1 skipped, two of them new (610 passed, 1 skipped on a clean checkout of `6b4855a3`) |

Not in the patch: the RTC4 and RTC5 drivers' `load_layer` (the audits' finding is about the XY2-100 driver), and
making PR 508's check 7, PR 505's task A11 and `calibration.md` one procedure with one grid (audit 3's second half of
F14): that is a wording job across three PRs, listed in [`../fixes.md`](../fixes.md).
