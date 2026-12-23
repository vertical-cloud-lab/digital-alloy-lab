# Split versions that never merged back

As of 2026-12-12, compiled for [issue 401](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/401).
Nothing was merged, closed or retargeted: Sterling decides from these tables.

**How this was checked.**

- **Scope:** every branch on the remote (229), and every PR (192) with its base.
- **What was compared, for each pair:**
  - ancestry (`git merge-base --is-ancestor`) and the commits on each side;
  - the files each branch adds or changes, and whether shared files are identical;
  - a trial merge with `git merge-tree --write-tree --name-only --no-messages <A> <B>` (git 2.56). It exits 0 when the
    two merge cleanly; otherwise it lists the files that conflict.
- **Not pushed:** each trial merge would add hundreds of files to PR 402, so none was pushed. To repeat one, run
  `git fetch origin`, then the command above with `origin/<branch>` for each side.
- **Copies from byu-vcl:** many atomizer and corrosion PRs are one-commit copies of byu-vcl branches, made on Oct 22.
  Their dates are the original runs' dates; git can't see that history.

## The machine stacked vertically

Two versions of the machine are stacked vertically, and neither is on main, which has no `desktop-lpbf/` folder at
all. Both are on PR 266's branch `claude/issue-260-20261113-2332`, or on PR 294's `claude/desktop-lpbf-fast-track`,
which is stacked on it.

### 1. The tall cabinet of Nov 17, still the first picture of "the model" on PR 266

- **What it is:** the full machine's first concept. A 30 mm T-slot cabinet, 660 × 410 × 1010 mm plus feet (about
  1.2 m):
  - the galvo plate on top;
  - the chamber in the upper half;
  - the Z axis hung below the chamber floor;
  - the controls enclosure and gas loop sharing the lower bay.
- **Where it is:** on PR 266's branch, all from commit `5cae570d` (Nov 17):
  - the model, `desktop-lpbf/cad/lpbf_model.py`;
  - its export, `cad/out/desktop-lpbf.step`;
  - its renders in `cad/img/`: `assembly.gif`, `build-cycle.gif`, `overview.png`, `overview-open.png`,
    `section.png` and `exploded.png`.
- **Why it may look like the final version:**
  - README §1a, "The model", still opens with these renders, the first whole-machine pictures in the README.
  - §1's short answers and the file table still point to `lpbf_model.py` as "the model of the machine".
  - The status block says to read §1 to §4 as history, but the pictures carry no label.
  - The horizontal machine's renders come later, in `cad/img/low/`. They date from Nov 26, when it stood 580 mm.
  - No render shows today's 719.6 mm model, which is 140 mm taller since the M50C module (Dec 9).
- **What replaced it:** the same day, Sterling asked for "a set up that is more horizontally distributed ... i.e.,
  shorter overall with less constraints on width"
  ([PR 266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-6960904649)).
  - `low-profile.md` re-laid the machine out as three modules side by side on a VLM tray (`cad/lpbf_low.py`): the
    12U rack with the laser and controls, the process module, and the gas and vacuum module.
  - Every study since uses that model.
- **What it would take:** there is nothing to merge, because the tall cabinet lost to the horizontal layout. What's
  left is to stop it reading as the current machine, in one commit on PR 266's branch:
  1. Render `cad/lpbf_low.py` as it stands (719.6 mm, M50) with `cad/render_low.py`, and put those renders at the top
     of §1a.
  2. Move the tall-cabinet renders under a heading such as "History: the tall cabinet of Nov 17".
  3. Mark `cad/lpbf_model.py` and `cad/out/desktop-lpbf.step` as history in §1 and in the file table.

  PR 294 changes only the README's status block and two table rows, not §1a, so this adds no conflict with it.

### 2. FT-1, the fast track on PR 294: stacked in one column, and built first

- **What it is:** a bench machine stacked in one column inside a four-post T-slot gantry. From the bottom up:
  - the Zaber piston stage under the purge box;
  - the stainless purge box, with the hopper and blade inside;
  - the beam tube;
  - the hurrySCAN head, on the gantry.

  The laser stands on the bench or a cart, and the control cabinet on its own stand. Its README calls it "a bench
  machine" that doesn't fit a VLM tray.
- **Where it is:** PR 294, folder `desktop-lpbf/fast-track/`, with the model in `cad/ft_model.py`. The decision video
  compares its configurations ([PR 378](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/378),
  https://youtu.be/kzvd8kmrozY).
- **Status:**
  - On Dec 9 Sterling decided that FT-1 is built first, with the used laser chain (`decisions.md` items 1 and 2, on
    PR 266's branch).
  - The nine Pareto runs (issues 386–394) work on its branch.
- **Why it never reached the main line:** PR 294 targets PR 266's branch, not main.
  - The Dec 5 ping on PR 266, whose text came from the integration plan on byu-vcl PR 318, said "PR 294 (the fast
    track) is a second machine: don't merge it"
    ([PR 266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7442367727)).
  - His Dec 9 ping said "Leave FT-1's files to PR #294"
    ([PR 266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7567650073)).
  - The two branches split on Nov 26 (merge base `65234e33`). Since then PR 266 has 520 commits of its own and PR 294
    has 803.

**What it would take to bring both machines into the main line:**

1. **Let the runs still pushing to PR 294 land first:**
   - the nine Pareto runs, PRs 395, 396, 397, 399, 400, 403, 404, 405 and 410 (the decision video, PR 378, and the
     integration pass, PR 398, merged into PR 294 on Dec 12);
   - the fast-track runs started on the morning of Dec 12: PRs 414 (decision video version 3) and 415 (CAD
     fidelity, issue 407), and issues 408, 409 and 411–413 (cabinet FEA, fixturing, chilled water, safety kit, hopper
     fix);
   - the ORC run on `claude/pr-355-20261212-0307`. It holds 11 commits of GPU DEM results for `powder-deposit.md` and
     `doser-line.md` (issues 346 and 347) that PR 355 merged without.
2. **Relabel the tall cabinet on PR 266** (above).
3. **Merge PR 266 into main.** One conflict, in `.gitignore`: keep both sides' lines.
4. **Retarget PR 294 to main and merge it.** This keeps "two machines, two PRs", as the Dec 5 rule wants. Merging it
   into PR 266's branch first would need that rule lifted. Either way there is one conflict, a single hunk in
   `desktop-lpbf/README.md`'s table of files: PR 266 added the `powder-spec.md` and `drafts/` rows, and PR 294 added
   the `powder-deposit.md` and `doser-line.md` rows. Keep all four.
5. **What else changes:**
   - **Files outside `desktop-lpbf/fast-track/`:** PR 294 only adds them (the doser-line and powder-deposit studies,
     vendor electronics CAD, two Edison reviews, an `assembly-animation` skill). It changes two files: the README and
     `analysis/powder/dem_figures.py`.
   - **Shared files:** PR 294 still carries PR 266's Nov 26 copies of `bom.csv` and `low-profile.md`, the `bom.csv`
     mismatch Sterling flagged
     ([PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7632028024)). The merge
     takes PR 266's newer versions without a conflict.
   - **Files only on PR 266:** `decisions.md` and `execution-plan.md`.
   - **Stale on PR 294:** the PRC rule (see the table below).
6. **Size:** PR 294 adds 1,995 paths (335 MB, mostly PNG, MP4, GIF and STEP). With both PRs in, main grows from about
   650 files (0.1 GB) to about 4,800 files (0.95 GB). The largest file is 46 MB, under GitHub's 50 MB warning.

## Desktop LPBF

| What | Branches and PRs | Newer or better | Trial merge | Recommendation |
|---|---|---|---|---|
| **The tall cabinet shown as "the model"** | PR 266: `cad/lpbf_model.py`, `cad/out/desktop-lpbf.step` and the `cad/img/` renders (Nov 17) vs `cad/lpbf_low.py` and `cad/img/low/` (Nov 26) on the same branch | `lpbf_low.py` (719.6 mm since Dec 9; no render of it yet) | Same branch | **Relabel** the tall cabinet as history and render today's low model for §1a (see above) |
| **The machine:** FT-1 (stacked in one column, on a bench) and the full machine (horizontal, on a VLM tray) | PR 294 `claude/desktop-lpbf-fast-track` → PR 266 `claude/issue-260-20261113-2332` → main | Both current, for different questions. FT-1 is built first; PR 266 is the long-term machine | 294 into 266: `desktop-lpbf/README.md` (one hunk). 266 into main: `.gitignore` | **Merge 266 into main, then retarget 294 to main**, once the running children land |
| **The PRC rule on the fast-track branch** | PR 374 recorded the Dec 11 lift in `fast-track/execution-plan.md`, but `fast-track/README.md` §3.2 and `day0/README.md` §4 still say "no PRC-made laser, new or used" (Dec 9). D9 itself is only in PR 266's `decisions.md` (PR 373) | The Dec 11 lift | Same branch | **Update both lines** on PR 294 in the next run there |
| **Shared files frozen on the fast-track branch** | `desktop-lpbf/bom.csv`, `low-profile.md` on PR 294 vs PR 266 | PR 266's (`bom.csv` changed by +37/−30 lines since Nov 26) | No conflict: PR 294 never edited them | **Resolved by the merge above.** Until then, fast-track docs that read `../bom.csv` see the Nov 26 copy |
| **Two execution plans** | `desktop-lpbf/execution-plan.md` (PR 266, Dec 11, v1 = B3 by hand) and `desktop-lpbf/fast-track/execution-plan.md` (PR 294, Dec 11, FT-1) | Same day, one per machine. Both predate the Dec 12 Pareto ping that assumes the 120 V, 300 W laser | Different paths | **Leave both**; revise after the Pareto runs report |
| **Fabrication gaps (HTMAA crosswalk)** | PR 345 `claude/issue-344-20261209-1859` → PR 266 | PR 266 gained 19 commits after it forked | Clean | **Merge into PR 266** if the list is wanted; its questions are unanswered |
| **Commercial printer surveys** | PR 166 (`lpbf-printer-options.md`), PR 193 (`lpbf-parameter-openness.md`, `lpbf-vendor-company-histories.md`, and the Xact Metal Edison runs in `outputs/issue-61-xactmetal-lit/`), PR 245 (`equipment/printer-survey/`, Nov 9), PR 169 (Aconity MIDI setup); PR 57's branch has no public files | PR 245 for the survey; PR 193's two docs cover other questions | All clean into main | **Merge 245 and 193; supersede 166** with 245 after moving anything unique. Leave 169. Close 57. The Pareto commercial study (issue 393, PR 405) is still running |
| **Runs started on Dec 12 after this pass's snapshot** | Issues 407 (PR 415, `claude/ft-cad-fidelity-20261212`), 408 (`claude/ft-cabinet-fea-20261212`), 409 (`claude/ft-fixturing-20261212`, nothing pushed by 09:00), 411, 412 (`claude/ft-safety-kit-20261212`) and 413, and PR 414 (decision video version 3), all into `claude/desktop-lpbf-fast-track` | Not a split yet. PR 415 already edits `cad/ft_model.py` and `cad/ft_checks.py`, and issue 413 is told to update the checks too. Issue 413 takes its hopper fix from the Pareto bed-recoater run (PR 400), which keeps it in `pareto/bed-recoater/` | None yet | **Leave until they finish; merge PR 415 before issue 413's PR, or rebase that PR on it** |

## Atomizer

| What | Branches and PRs | Newer or better | Trial merge | Recommendation |
|---|---|---|---|---|
| **Training folder, three copies** | PR 173 `claude/issue-124-20261003-0335`; PR 190 `claude/issue-126-20261010-1948` (stacked on 173); PR 178 `claude/issue-126-20261013-2022` | PR 178: adds `manual.md`, `equipment.md` and `photos/`, a 420-line `sop.md` (173: 381), and a `SOP/lab-safety.md` that holds every line of 190's plus the O2 ruling. It lacks `atomizer-training/stack-model/` (18 files), and its training videos differ from 173's (both imported Oct 22; 178's run is the later one) | 173 vs 178: 77 files conflict; 190 vs 178: 78; 190 into 173: clean | **Merge 178**, after copying `stack-model/` in from 173; **supersede 173 and 190** |
| **The SOP in two places** | `atomizer-training/sop.md` (PR 178, Oct 13) vs `SOP/atomizer-sop.md` (PR 253 ⊂ PR 325 ⊂ PR 326, Dec 5, with PDF and figures); also `daily-sop.md` and `powder-dispensing-sop.md` (PR 187) | PR 326 | Different paths. 326 into 325 and 325 into main: clean | **Merge 326 → 325 → main** and make `SOP/atomizer-sop.md` the SOP. **Close 253** (all of it is in 325). Mark `atomizer-training/sop.md` superseded |
| **Run records spread over nine branches** | PRs 176, 182, 201, 220, 226, 230, 252, 286; no-PR `claude/issue-269-20261120-1407` (Nov 13 run, cup failure) and four `claude/issue-219-*` Edison fetches (Oct 27–31) | PR 286 (Nov 25): the run table that indexes the rest | All clean into main. One conflict between them: `atomizer-runs/README.md` (176 vs 286) | **Merge into one line:** 286 first, then the others, with README taken from 286. Bring the five no-PR branches in through 286's branch |
| **Cable holder** | PR 174 `claude/issue-256-20261005-1631` (byu-vcl PR 257, last Nov 2) vs PR 200 (two byu-vcl branches: Oct 5 finished part, Oct 8 V3 magnet slots) | PR 174 is the maintained one; PR 200 holds different files (`evidence/`, magnet slots, STL and 3MF) | Conflict in `atomizer-cable-holder/v3/README.md`; 44 shared files | **Merge 174, then 200**, combining the README by hand |
| **AirGradient and powder storage** | PR 188 (byu-vcl PR 247, Sep 29) vs PR 192 (byu-vcl branches of Jul 18 and Sep 30) | Mixed: 192's last branch is later, but its `check_status.py` is 450 lines against 188's 496 | Conflict in `scripts/airgradient/check_status.py`; 10 shared files | **Merge 188, then 192**, keeping 188's script and 192's July data and Edison notes |
| **Powder storage, two notes** | PR 198 `docs/powder-storage-without-a-glovebox.md` (issue 155) and PR 192's Edison answer `outputs/edison-powder-storage-temperature-2026-09-30/` (issue 131), both byu-vcl imports | Complementary: a how-to and its evidence | Clean | **Merge both**, and link the Edison answer from the doc |
| **Argon regulator** | PR 203 (`docs/argon-regulator.md`, Oct 20) vs no-PR `claude/issue-163-20261028-2048` (`argon-regulator.md`, Oct 28) | The Oct 28 branch | Clean | **Supersede both**: issue 163 is closed and the regulator is in |
| **rePowder integration** | PR 197 (HMI and generator specs, Oct 7) and no-PR `claude/issue-151-20261128-0910` (Nov 28, animated assembly), both for issue 151 | Complementary | Clean | **Merge both**: open a PR from the Nov 28 branch |
| **Cups and plugs; issue 160's two PRs** | PRs 172 (issue 222, stock sizes), 179 and 199 (issue 156) all add files to `atomizer-charge/` but share none. For issue 160, PR 181 is the SEM prep SOP and PR 202 holds the Advanced Materials runs plan (`atomizer-runs/plan-adv-mater/`), which exists nowhere else here | Complementary | Clean | **Merge** all three into `atomizer-charge/`; merge 181, and 202 with the run records (286) |

## Corrosion and the CubXL

| What | Branches and PRs | Newer or better | Trial merge | Recommendation |
|---|---|---|---|---|
| **Corrosion on the CubXL** | PR 264 `claude/corrosion-build-20261116` is stacked on PR 180 `claude/issue-213-20261013-2132` and holds all of it plus 81 commits; related: PRs 177, 195, 365 | PR 264 (Dec 11) | 264 into 180: fast-forward. 180, 177, 195 and 365 each merge clean into main and with each other | **Merge 264 into 180, then 180 into main**, then 177, 195 and 365 |
| **Stirrers** | no-PR `claude/issue-236-20261113-1817` (`cubos/stirrers`: a second stir module on the Uno, Nov 13) vs PR 264's `alloy-corrosion/stirrers` (under the deck, Dec 5) | PR 264's | Different paths | **Leave** the Nov 13 branch unless the Uno wiring is still wanted. The CubXL configs on `claude/issue-236-20261109-2247` belong with byu-vcl's `cubos/` or the CubOS fork |
| **Copies of byu-vcl PRs** | PR 239 (byu-vcl 291), PRs 240 and 241 (byu-vcl 274, 297), PRs 177 and 180 (byu-vcl 270, 278) | Unknown here; byu-vcl not compared | Clean in this repo | **Pick one home** for each and close the other copy |
| **Doser, plan A and plan B** | PR 241 (plan B: clip-in auger cartridges) → PR 240 (the miniature doser) | No pick recorded here | Clean | **Leave** until a plan is picked |

## BOFN, benchmarks and the twin

| What | Branches and PRs | Newer or better | Trial merge | Recommendation |
|---|---|---|---|---|
| **The BOFN article (folded into Advanced Materials)** | PR 122 `claude/issue-121-20261010-2326` (Oct) is an ancestor of no-PR `claude/issue-121-20261128-2037` (108 commits ahead), which also holds the three `claude/issue-120-*` article branches | Nov 28 branch: `adv-mater-article/`, `bofn-methods-article/`, `benchmarks/bofn-paper/` | Clean into main | **Fast-forward PR 122's branch to it** (or open a PR from it) |
| **The aluminum benchmark in two folders** | `benchmarks/bofn-prelim/` (292 runs) on PR 90's branch and everything built on it, in three versions that differ only by additions (PR 90: two DAG .pptx, Oct 16; PR 117: `checks/` and README tests, Nov 25); `benchmarks/bofn-paper/` on the Nov 28 branch reruns κ = 0 and 0.5 with 16 seeds, and its numbers differ; PR 297 reimplements the truth in numpy | `bofn-paper` for the article; `bofn-prelim` is frozen by rule | 117 into PR 90's branch: clean | **Keep both** (sibling folders by design). Bring the `bofn-prelim` additions in through 117 → 90. Each document should say which numbers it uses |
| **Copper benchmark** | no-PR `claude/issue-205-20261024-1942` (Oct 24) vs PR 206 (Oct 25 – Nov 25) | PR 206 | 4 `benchmarks/bofn-cu-ded/` files conflict | **Supersede** the Oct 24 branch |
| **ONR YIP stack (submitted Oct 30)** | PR 117 `claude/onr-yip-fy27` ← PR 206 ← PR 208 `onr-yip-figs-oct27` ← PRs 214–217 and PR 218 `onr-yip-figs-oct27-integrate` (holds 208, 214–217 and no-PR `claude/issue-209-*`); PR 224 → 206; PR 297 → 117 | PR 218 has the build that went in. PR 206 has 14 commits that never reached 208 or 218 (Oct 28 rerun, Nov 25 ratio check). PR 117 has 4 that aren't in 218 | 218 into 208 and 208 into 206: clean; 218 vs 206: `bofn-cu-ded/plot.py`; 206 into 117: 8 files (the copper PDF and its preview PNGs); 224 into 206, 297 into 117: clean | **Collapse into 117** as the record: 218 → 208 → 206, 224 → 206, 206 → 117 (rebuild the PDF instead of picking a side), 297 → 117 |
| **`gp_network.py` fixes on separate branches** | main's `benchmarks/partial_kgfn/`; PR 381 (input-transform fix, also `partial_kgfn.py`); no-PR `claude/issue-275-20261205-1704` and the `claude/issue-265-*` branches (`rsample` fix); older copies on PRs 58, 59, 66, 80 | PR 381 and the Dec 5 branch carry different fixes | 381 + Dec 5 branch: clean. 381 vs PR 58: `gp_network.py`, `partial_kgfn.py` | **After PR 381's ORC run, merge 381, then the Dec 5 branch** |
| **The issue 343 ORC run, re-posted** | PR 381 `claude/issue-343-20261212-0034` and no-PR `claude/issue-343-20261212-0748` (the ORC run re-posted on issue 343 after a push ended the first, as PR 406 now advises) | Each has commits the other lacks (4 on the re-post, 1 on PR 381) | Clean | **When the ORC run ends, merge the re-post into PR 381's branch** |
| **BOFN failures** | no-PR `claude/issue-274-20261120-1823`, `-20261205-1704` (holds `-20261126-0639`), and `-20261126-0642` (`benchmarks/twin-failures/`) | Dec 5: it re-applies the Nov 20 commits. The five Nov 20 benchmark files are identical, and its note is 49 lines longer | Nov 20 vs Dec 5: `README.md`, `bofn-failed-vs-abandoned.md`. 0642 + Dec 5: clean | **Open one PR** from the Dec 5 branch with 0642 merged in; drop the Nov 20 branch |
| **Keyhole models** | PR 249 → PR 238. 238 gained 6 commits (the same-time CFD comparison) after 249 forked | Both | 249 into 238: clean; 238 into main: `.gitignore` | **Merge 249 into 238, then 238 into main** |
| **HPC connection** | PR 4 (Thermo-Calc docs with HPC examples) vs PR 66 (ORC with 2FA, SLURM port of BOFN) | Both predate the ORC job on main (PR 333) | 4 vs 66: `hpc/README.md`, `hpc/__init__.py`, `.github/copilot-instructions.md`. 66 vs PR 58: three `benchmarks/` files | **Supersede both** with the ORC job; keep PR 4's Thermo-Calc notes if wanted |

## Proposals

| What | Branches and PRs | Newer or better | Trial merge | Recommendation |
|---|---|---|---|---|
| **Genesis (FLAIME) proposal, two versions** | main's `genesis-mission-proposal/flaime-genesis-proposal.tex` (2,179 lines) vs PR 58 `consolidation-2` (1,764 lines), both imported from the private repo on Oct 15. PRs 59 and 80 are stacked on PR 58, which has moved 9 commits since. PRs 68 (AM Bench) and 76 (budget audit) edit main's version. PR 55's Gantt has Edison reviews r9 and r10, which PR 58's copy lacks | PR 58: the Nov 13 public build was made from it. PR 55 for the Gantt | 58 into main: `.gitignore` only, and the `.tex` takes PR 58's version; 59 and 80 into 58: clean; 68 and 76 vs 58: the `.tex`; 55 vs 58: 9 Gantt files | **Merge 58, then 59 and 80**, taking PR 55's Gantt files. **Close 68 and 76** (re-apply AM Bench by hand if wanted). First remove the named partner's cost-share figure flagged on Nov 13 ([PR 58](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/58#issuecomment-6866231715)): main's `.tex` doesn't have it, PR 58's does |
| **Agency drafts on PR 90's branch** | PRs 114 (DARPA DSO), 115 (NSF CMMI), 116 (DOE SC), 117 (ONR YIP) and 118 (ARO) → `copilot/consider-air-force-award` (PR 90). PR 90 gained one commit after they forked; each carries PR 90's tree, `bofn-prelim` included | — | All clean into PR 90's branch and into main | **Merge PR 90 first**, then the drafts still live; close the rest |

## New alloy campaign

| What | Branches and PRs | Newer or better | Trial merge | Recommendation |
|---|---|---|---|---|
| **Campaign paper** | no-PR `claude/issue-277-20261127-2117` (`al-campaign-paper/`, 58 files) holds PR 285's branch (42 commits ahead) and `-1859` | Nov 27 branch | Clean into main | **Fast-forward PR 285's branch to it** (or open a PR from it) |
| **Schedule vs paper** | no-PR `claude/issue-256-20261112-2149` (`al-campaign-schedule/`, Nov 23) vs the paper branch above | The paper: the schedule predates the Nov 27 baselines (Al5X1, Al-HS1), which it never mentions | Different paths | **Merge the schedule, then update it** to the paper's baselines |
| **Element bounds in three places** | PR 72 (`edison-trajectories/element-bounds/02_finalized_bounds_table.md`, the #71 bounds), PR 58 (`figures/dag-thumbnails/periodic-table/alloy_element_bounds.csv`), and the #146 bounds | His Nov 30 ping: note where the #71 and #146 bounds disagree, "without choosing between them" ([PR 58](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/58#issuecomment-7279853900)) | Clean | **Leave** both sets; make sure every figure names which set it uses |
| **How many process parameters** | PR 20 `copilot/explore-24-parameters` (Edison on issue 19's "24 or more" LPBF parameters, open since the move) vs PR 243's four-parameter Sobol design for the M2 pilot | Both: PR 20 is the literature, PR 243 the choice for one study | Clean into main | **Merge PR 20** as the record for issue 19; it doesn't conflict with PR 243 |

## Repo setup

| What | Branches and PRs | Newer or better | Trial merge | Recommendation |
|---|---|---|---|---|
| **CLAUDE.md edits that never landed** | PR 303 (move procedures into `.claude/skills/`; approved Nov 28, "Yes, but do byu-finances too"); PRs 204, 229, 258; CLAUDE.md text on no-PR `claude/issue-163-20261028-2048` and both `claude/issue-305-*` branches | main: 14 commits to CLAUDE.md since PR 303 forked, the latest PR 406 (merged Dec 12, 08:48) | 303, 204, 229, 258 vs main: `CLAUDE.md` (204 also `claude.yml`) | **Decide on 303 first**, refreshed against main; then rebase or drop the others' CLAUDE.md hunks |
| **Tailscale tag set** | `claude.yml`, `claude-super.yml`, `claude-youtube.yml` (four tags since PR 242) vs CLAUDE.md and `tailscale-check.yml` (three) | The four-tag set | Same branch (main) | **Update CLAUDE.md and `tailscale-check.yml`** to four tags: the trust credential issues keys only for its exact set |
| **Push rule** | CLAUDE.md: "Use the wrapper for pushes to this run's own branch" vs his Dec 11 and Dec 12 pings: never the push helper, only `git push origin HEAD:<branch>` | His pings | — | **Update CLAUDE.md** if the new rule is meant for every run |
| **Skills in two folders** | main's `.github/skills/` (four proposal skills) and PR 294's `.github/skills/assembly-animation` vs `.claude/skills/` (PR 312's four skills, PR 303's five) | `.claude/skills/`, the folder Claude Code loads | Clean | **Pick `.claude/skills/`** and move the others when 303 lands |
| **Pi browser tooling in three places** | PR 191 `tools/headed-browser/` (issue 130) and PR 194 `docs/pi-tooling.md` (issue 146), both byu-vcl imports, vs CLAUDE.md's Onshape rig on main | The rig, on main | Clean | **Supersede both**; keep only what the rig lacks |
| **An all-projects infographic on PR 288** | PR 288 `claude/issue-282-20261125-2157`: `preliminary-data/infographic/` (16 files) beside this repo's own preliminary data (tensile, SEM/EDS) | He noted it "was on DAL" by mistake ([PR 288](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/288#issuecomment-7201150431)) | Clean | **Move the infographic** to a lab-wide repo; merge the rest of PR 288 |

## Work on branches with no PR

Every branch below merges into main cleanly.

| Branch | Last commit | What | Recommendation |
|---|---|---|---|
| `claude/issue-275-20261205-1704` | Dec 5 | BOFN seeding (first six seeds, Edison) and the EIFN synthetic test; holds the three `claude/issue-265-*` branches | Open a PR |
| `claude/issue-314-20261202-1428` | Dec 2 | CubXL livestream: README, set-up record, rollback (the only record of what was installed on the Pi) | Open a PR |
| `claude/issue-336-20261208-2004` | Dec 8 | DOE SBIR/STTR Fall 2026 call, due Dec 16 | Open a PR now |
| `claude/issue-305-20261130-1936` | Nov 30 | Export-control review, a proposed CLAUDE.md rule, a Genesis checklist item; holds `-1729` | Open a PR; the rule is his call |
| `claude/issue-307-20261201-1850` | Dec 2 | Atomistic tools (atomate2, DataBridge, MatClaw): scripts, results, Edison | Open a PR |
| `claude/issue-254-20261128-0845` | Nov 28 | Cryo and elevated-temperature testing (Edison, fact-checked); holds `-1637` | Open a PR |
| `claude/issue-284-20261125-2157` | Nov 25 | Al LPBF version of the workflow-network figure (not in the paper branch) | Open a PR |
| `claude/issue-317-20261202-1704` | Dec 2 | In-situ DED campaign literature table | Open a PR |
| `claude/issue-319-20261202-1707` | Dec 2 | Mg LPBF assessment | Open a PR |
| `claude/issue-250-20261110-2035` | Nov 10 | Feedstock cost: wire, powder, shot, bar | Open a PR |
| `claude/issue-268-20261118-1848` | Nov 18 | America Makes Additive in Steel notes | Open a PR |
| `claude/issue-126-20261119-2136` | Nov 19 | Class D extinguisher installation animation | Open a PR, or fold into the SOP |
| `claude/issue-234-20261103-2117` | Nov 3 | Edison answer on cleaning sieves between alloys | Fold into the SOP |
| `claude/issue-308-20261201-2037` | Dec 1 | Rocket model | Open a PR or leave |
| `claude/issue-324-20261204-1849` | Dec 4 | ME 372 simulation visuals; holds `-1832` | Leave (class material) |
| `claude/issue-323-20261204-1753` | Dec 4 | Flywheel GIF preview | Merge into PR 335 |
| `claude/issue-311-20261202-1401` | Dec 2 | Robot-arm poster, meant for the robot-arms repo | Move it there |
| `claude/issue-277-20261128-1913` | Nov 28 | Outlook quote-request drafts | Leave (drafts for Sterling) |
| `claude/issue-123-20261017-0509`, `-1830` | Oct 17 | `outbox/byu-vcl/` answers for byu-vcl | Leave |
| `claude/issue-121-20261128-2037`, `claude/issue-277-20261127-2117`, `claude/issue-274-*`, `claude/issue-269-20261120-1407`, `claude/issue-219-*` (4), `claude/issue-151-20261128-0910`, `claude/issue-163-20261028-2048`, `claude/issue-205-20261024-1942`, `claude/issue-236-*` (2) | | In the tables above | See those rows |
| `claude/pr-355-20261212-0307`, `claude/issue-343-20261212-0748` | Dec 12 | ORC runs in progress (see the tables above) | Leave until they finish |

## Checked: no split

- **Contained in their parent:** PR 266's `r10-*` and `r11-*` study branches and `claude/issue-352-20261210-1406`.
  The eight fidelity and subsystem PRs merged into PR 294 (354–357, 359–362) are contained too.
- **Superseded on purpose:**
  - collection cup: PR 302 closed, PR 331 merged;
  - project page: PR 315 closed, PRs 316 and 322 merged. PR 315's robot-arm page was dropped when he asked for
    "all things DAL".
  - PR 110, the partner-blinded narrative, was dropped with issue 107, and its branch has no public files.
- **Merged PRs whose branches show extra commits:** PRs 301, 316, 322, 331, 373, 380 and 384. Their content is on the
  base. The branches only differ because the base moved on or the PR was squash-merged.
- **PRs 364, 383 and 398:** one branch, merged into PR 294 three times; PR 398 merged on Dec 12, with PR 378.
- **PRs 10 and 12:** both edit `grant-targeting-analysis.md`, but they merge cleanly together (`.gitignore` only).
- **PRC parts on PR 266:** D9 is in `decisions.md` and the README's status block (PR 373). The fast-track branch
  still has two stale lines (table above).
- **Sieve cut:** PR 175's sieve order (No. 60 scalp, 20–63 µm) matches PR 266's `powder-spec.md`.
- **Duplicates on main:** none. The only repeated file name, in two `round1/` folders, belongs to two
  different TMS abstracts.
