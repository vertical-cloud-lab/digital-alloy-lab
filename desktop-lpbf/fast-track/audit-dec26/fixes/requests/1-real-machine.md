@claude

**FT-1: one control program that runs the real machine (audit 7 C-04, must-fix; audit 4 O-1).** This goes on PR 556 because the join starts there: it has the scan driver (`write_limits`) and the PR 510 join test (`control/tests/pr510_join.py`), and PR 669's two patches are made against its head. Make `claude/ft1-joined-control` from `claude/xy2-100-linux-20261217` and open it as a new PR onto that branch (CLAUDE.md, "Opening a new PR").

PR 669's files named here are on its branch `claude/ft1-audit-fixes`, under `desktop-lpbf/fast-track/` (read them with `git show origin/claude/ft1-audit-fixes:<path>`).

**Read:**
- Audit 7 (`claude/audit-ft1-dec26-controls`, `desktop-lpbf/fast-track/audit-dec26/controls/`): README rows C-04, C-01, C-07 and C-14; `commissioning/lists-and-commands.md` K-02 and §C; `commands-results.json`.
- Audit 4's O-1.
- PR 669's `audit-dec26/fixes/patches/README.md`, and decision 20 in its `decisions.md`.

**Order:**
1. Apply PR 669's patches `pr-556/0001` and `0002`.
2. Merge PR 510 (`bda5bdc`): 5 conflicts in `hw/sim.py`, `logger.py` and `supervisor.py`. Settle them with `pr510_join.py`'s RESOLVE and EXTRA lists and patch 0002's rules, then retire that test.
3. Decision 20, as Sterling answers it.
4. Merge PR 562 (`85ab455`): audit 7 counted 14 more conflicts. Keep `--no-pct`.
5. Apply PR 669's `control/` diff against `499a3a4`: C-38, the Pi inputs on GPIO 5 and 6, and the focus ladder. It conflicts with PR 510's `supervisor.py`, `pinode.py` and `io-list.csv`.
6. Write `ftctl/machine.py`. Its `make_machine(ports)` calls `open_chain`, `open_piston` and `Xy2Scan`, and opens the laser and `RemoteIoNode`. Add these subcommands:
   - `run` (`--dry-run`; PR 510's resume);
   - `stop`, `jog`, `vent`, `valve`, `guide`, `lists` and `commission <routine>`;
   - `limits read` and `limits write --board-dwell <s>`.

**Done when:**
- `pytest control/tests` shows 0 failed, with every test from the four sources kept, including the 18 in `test_unarmed_stops.py` and PR 510's monthly `interlock_monitor_check` on the joined code (patch 0002's EXTRA rule for `commission.py`).
- `python -m ftctl run --ports ports.example.toml --dry-run` exits 0. With a device missing it exits 1, names the device and switches nothing on.
- `limits write` reads its block back from the firmware core (`control/xy2-100/firmware/test/xy2core.py`).
- A table gives a command for each of the 16 PR 505 steps in `commands-results.json`.
- `simulate --now --no-pct` runs the synthetic program from purge to vent with the "stage" thermocouple marked absent (C-01; audit 4's `supervisor_as_bought.py`).

**Don't:** merge; push to PRs 510, 556, 562 or 669; open real hardware; change the Jan 4 list.

**Waits on:**
- Decision 20 (option (c) is recommended: in a hold, an open lid, the E-stop or K1 off switches the heaters off until the resume's SAFETY RESET; PR 669's `audit-dec26/recheck/c38/opt_c.py` makes it on a joined tree). If it is unanswered, leave PR 510's two "1a hold, lid" cases failing and say so.
- PR 510's `link_wait_s`: on the joined code an I/O link lost holds for up to 300 s, and a Pi that answers with errors keeps its own watchdog fed, so `HEAT_EN` can stay on with the lid unread (PR 669's `c38-recheck.md` §6). Switch the heaters off at the start of that hold, or say why not.
- Sterling, if he wants another join order.
- Decisions 5 and 22 (Jan 4 and 5), which set the defaults of `--no-pct` and `--no-di`.
- The board's measured gate time (round 6 board, Jan 13 to 18), which `limits write` takes as an argument.

**Needed by Jan 19,** the S1 scanner checks. The purge follows about Jan 22.
