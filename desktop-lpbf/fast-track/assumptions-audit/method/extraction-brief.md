# Extraction brief (issue 560): the shared instructions each area's extraction agent got

You are one of nine parallel extraction agents building a register of the load-bearing numbers and assumptions behind
FT-1, the fast-track desktop laser powder bed fusion (LPBF) machine in `desktop-lpbf/fast-track/` of this repo (branch
`claude/desktop-lpbf-fast-track`, checked out at `/home/runner/work/digital-alloy-lab/digital-alloy-lab`). FT-1 is
being bought under the $35,000 hardware `now` plan in `desktop-lpbf/fast-track/budget-35k/`. A load-bearing number is
one that a design, purchase, safety or schedule decision rests on.

## Your two output files

### 1. `desktop-lpbf/fast-track/assumptions-audit/parts/<AREA>.csv`

Write it with Python's `csv` module (UTF-8, minimal quoting). The header must be exactly:

`id,area,assumption,value,units,conditions,used_in,decisions,stated_source,type,citation_or_model,check_status,check_notes,open_prs,flip_threshold,consequence,confidence`

- `id`: `<AREA>-NN`, two digits, unique.
- `area`: your area's name (given in your prompt).
- `assumption`: a short noun phrase, e.g. "laser power at the plate, full set point".
- `value`: the number as the design uses it, with a range or ± if it has one (`400`, `30-40`, `0.35`). If two places
  use different values, put the current one here, give the other in `check_notes`, and set `check_status` to
  `inconsistent`.
- `units`.
- `conditions`: what the value holds for (alloy, powder or solid, wavelength, temperature, flow, configuration).
- `used_in`: `path:line` entries separated by ` | `, repo-relative, for files in THIS checkout. Most important use
  first, up to about four. The value should appear within 3 lines of each cited line (the checker warns otherwise).
  Places that exist only on an open PR's branch go in `open_prs`, not here.
- `decisions`: what we buy, build, set or schedule because of this number.
- `stated_source`: what the repo gives as the source (quote briefly), or `none stated`.
- `type`: one of `measured` (by us), `published` (citation in `citation_or_model`), `vendor` (spec sheet or listing),
  `simulated` (model in `citation_or_model`), `estimate`, `unsourced`.
- `citation_or_model`: DOI, URL or datasheet for published and vendor values; the script, model and key inputs for
  simulated ones.
- `check_status`: one of
  - `confirmed`: you re-read the source or model, and it matches how the design uses it;
  - `bounded`: an estimate or unsourced value for which you found a source or a bound, and it holds;
  - `unverified`: you couldn't check it;
  - `stale`: simulated on an older design or older inputs than the current design, or superseded;
  - `inconsistent`: used with different values in different places;
  - `mismatch`: the source says something different, or its conditions don't match our use.
- `check_notes`: what you checked and what you found, briefly. For `inconsistent`, cite both places and values.
- `open_prs`: open PRs that change the value, as `PR 511: <new value> (<path>)`, and which value is current.
- `flip_threshold`: how far off the value would have to be to flip the decision it drives. A bounding calculation is
  fine, e.g. "below 0.25 absorptivity, 400 W can't reach full density at 30 um above 600 mm/s: a bigger laser".
- `consequence`: `H` if a wrong value would change a purchase or a safety call, move the schedule by weeks, or move
  cost by more than $1,000; otherwise `M` or `L`.
- `confidence`: `H` (measured or vendor-confirmed, and the conditions match), `M`, or `L` (an estimate, unsourced,
  stale, or the conditions don't match).

### 2. `desktop-lpbf/fast-track/assumptions-audit/parts/<AREA>-notes.md`

Short and factual, with these sections:

- **Inconsistencies:** the same quantity with different values in different places: each place as `file:line` with
  its value, and which one is current. PR 509 (merged 2026-12-17) settled ten. Its "noticed, not changed" list is a
  starting point: the lean FT-1's chiller L10p1 at up to 25.1 A on a 20 A circuit; the loop's 24 V parts missing from
  circuit B's 24 V row; `day0/README.md` and the power single-line drawing giving circuit B as ~440 W and 14.4 A
  against `power-budget.csv`'s 558 W and 15.2 A; `analysis/configurations/power_table.py` and
  `pareto/controls/power_budget.py` still sizing a CW-5200 chiller; `analysis/out/configurations/` not regenerated;
  21° against 25° for the lid. Find the ones left in your area.
- **Open PRs:** which open PRs change numbers in your area, old → new, and which value is current.
- **Sources re-read:** URL or document, what it says, and whether its conditions match our use.
- **Blocked:** sources that block the runner and need the lab's Pi rig: the URL and what to check. Don't start the
  rig yourself.
- **Most consequential:** your area's 3-6 most decision-sensitive assumptions, each with its decision and flip
  threshold.
- **Cheap measurements:** what a cheap measurement on day 0 or 1 (minutes to hours, under $200) would settle.
- **Design facts:** the raw design inputs in your area (part numbers, geometry, set points, as designed), without the
  analyses' conclusions. These brief the independent recompute agents.

## How to work

- Be economical with tokens: use `grep -rn` and read line ranges (`sed -n 'a,bp'`), not whole long files. Many of the
  READMEs run past 1,000 lines.
- Trace each number to where it comes from: a script constant, a CSV, a vendor page, a paper.
- Re-read published and vendor sources with WebFetch or WebSearch. Check that the value and its conditions match how
  the design uses it, e.g. absorptivity measured on solid against powder, at 1064 against 1070 nm, or a vendor spec at
  a stated water temperature.
- For simulated values, check the model's inputs against the design as it stands now (the merged CAD model, flow,
  bed, laser), not an older version.
- For estimates or unsourced numbers, find a source or bound them.
- Aim for 20-40 rows: the numbers a decision rests on, not every number. One row per quantity, with all its uses in
  `used_in`.
- Write the CSV early and update it as you go. Run the checker on your file and fix its errors (look at the warnings,
  and fix line numbers where you can):
  `python desktop-lpbf/fast-track/assumptions-audit/check_register.py --csv desktop-lpbf/fast-track/assumptions-audit/parts/<AREA>.csv --out /tmp/check-<AREA>`
- Deadline: a complete first version of both files by 10:55 UTC; finish by 11:15 UTC at the latest (`date -u`).

## Ground rules: a shared checkout and a public repo

- Never run `git checkout`, `switch`, `reset`, `stash`, `commit`, `push` or `rebase`, and edit no file other than your
  two output files. Other agents share this working tree.
- To read another branch or an open PR, use `git fetch origin <branch>` then `git show origin/<branch>:<path>`, or
  `GH_TOKEN=$DEFAULT_WORKFLOW_TOKEN gh pr diff <n>`, `GH_TOKEN=$DEFAULT_WORKFLOW_TOKEN gh pr view <n> --json body`,
  `GH_TOKEN=$DEFAULT_WORKFLOW_TOKEN gh issue view <n> --comments`, or
  `GH_TOKEN=$DEFAULT_WORKFLOW_TOKEN gh api "repos/vertical-cloud-lab/digital-alloy-lab/contents/<path>?ref=<branch>" -H "Accept: application/vnd.github.raw"`.
  Always prefix `gh` with `GH_TOKEN=$DEFAULT_WORKFLOW_TOKEN`, since the default token expires during this run. Only
  read: never comment on, review or edit an issue or PR.
- This repository is public. Don't write per-person pay, personal contact details, names of staff at partner companies
  or national labs (use their role), partner quotes or license terms, credentials or private links. Never print
  environment variables or secrets.
- Use US spelling.
- Don't run long simulations (no OpenFOAM, CalculiX or DEM). Short Python bounding calculations are fine.
- Don't duplicate the running studies; cite them: PR 540 (DEM calibration on ORC, issue 501), PR 539 (3D spreading,
  issue 502), PR 535 (full-fidelity reruns including purge, issue 503), PR 564 (ablation, issue 558), PR 562 (build
  modules and bench stiffness, issue 544), PRs 556, 555 and 554 (scan controller, issues 549, 551 and 552), PR 563
  (returns, issue 559).

## Final reply

The paths you wrote, the row count, your area's 3-6 most consequential assumptions (one line each, with the flip
threshold), the inconsistencies found (one line each), and what you couldn't check. Under 400 words.
