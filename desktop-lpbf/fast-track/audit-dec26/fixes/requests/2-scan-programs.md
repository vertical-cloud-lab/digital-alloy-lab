@claude

**FT-1: scan programs the scan controller accepts (audit 7 C-03, must-fix; audit 1 C-21 and C-22).** This goes on PR 556 because the checks the programs must pass are only there: `check_list` (Python), `xy2_check_list` (C) and patch 0001's keep-out. `process/` is PR 294's and is the same on every branch. Make `claude/ft1-scan-programs` from `claude/xy2-100-linux-20261217`, apply PR 669's `audit-dec26/fixes/patches/pr-556/0001-calibration-grid-keep-out.patch`, and open it as a new PR onto PR 556's branch.

PR 669's files named here are on its branch `claude/ft1-audit-fixes`, under `desktop-lpbf/fast-track/` (read them with `git show origin/claude/ft1-audit-fixes:<path>`).

**Today** (rerun Dec 30 on `6b4855a3`: audit 1's `checks/programs_vs_controller.py`, and a count against the keep-out):
- Coupons: 298 of 500 layers refused as handed over (216 as stored), for RUN_SLOW: marks under about 27 µm.
- T3: 366 of 366 refused for GATE_LONG (292.7 ms contours against 67.77 ms).
- Rungs 1 and 2: refused for POWER, with lines at 400, 355 and 305 W against the 300 W ceiling.
- At the process plan's 30 mm keep-out (`process/README.md` lines 611 to 616), every layer of all four programs has a vector inside it.

**Read:**
- `process/scan_program.py`, `ladder_programs` (line 573), with rung 1's powers at line 580. Rung 2's come from `out/process_window.json`.
- `process/optics_t3.py`, `program` (line 545).
- PR 556's `control/ftctl/hw/xy2.py` (`default_limits`, `check_list`), `control/ftctl/backref.py` (`make_inward`) and `control/xy2-100/README.md` §5.3.

**Order:**
1. Write `process/check_programs.py`. It runs every layer through both checks under `default_limits()`, as stored and after `backref.inward_program`, then `backref.check_layer` at the keep-out. The keep-out is one setting, 30 mm until IPG answers, separate from `r_min_mm`. It exits 1 on any refusal, and the generators call it before they write.
2. Rungs: re-lay them beyond the keep-out. Lines over 300 W go in a separate file.
3. Coupons: no mark under the floor, including the pieces left after the turn. Try PR 556's sky-writing first. At 30 mm only coupons A and B clear the axis: propose what happens to C, d and e.
4. T3: contour runs under 67.77 ms, or state that T3 waits for the JP2 block.

**Done when:**
- `python process/check_programs.py` exits 0 for the rungs, the coupons and T3 (T3 under the JP2 block if step 4 says so). The over-300 W file fails on POWER alone.
- A before-and-after table gives each program's refusals by rule, coupon count and build time.
- PR 556's tests pass.

**Don't:** write a limits block, change `r_min_mm` or the ceiling, merge, or push to PR 294.

**Waits on:**
- IPG's back-reflection answer (asked by Jan 4) and decision 2 (Jan 4), for the keep-out and the ceiling.
- Decision 16 (Jan 6 and 13), which sets who approves the over-300 W file.
- The board's JP2 gate time (Jan 13 to 18), for T3.

**Needed by:** the rungs before the first track above 50 W, about Jan 20. The coupons before the first coupon build, Feb 3 in audit 8's base case.
