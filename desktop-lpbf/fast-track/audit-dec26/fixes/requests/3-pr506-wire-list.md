@claude

**FT-1: regenerate this PR's wire list for audit 6, before the cabinet is wired.** This goes on PR 506: the generators (`wiring/make_wiring.py`, `cores.py`, `make_drawings.py`) and their outputs (`wiring/out/`, `drawings/`) live on its branch. Work on `claude/ft1-wiring-gas-20261217`; no new PR.

PR 669's files named here are on its branch `claude/ft1-audit-fixes`, under `desktop-lpbf/fast-track/` (read them with `git show origin/claude/ft1-audit-fixes:<path>`).

**Read:** audit 6 (`claude/audit-ft1-dec26-electrical-cooling`, `desktop-lpbf/fast-track/audit-dec26/electrical-cooling/`): README lines 132 to 146 and the rows cited below, `actions.csv`, and `cooling-cold.md` lines 324 to 327. Also PR 500's `install/power.md` §1.

**Change, in order** (audit README line in brackets):
1. E4 [209], E1 [189]: PR 500's heater bus, with a pole of K1 and K2 a zone and a fuse a heater. G5 −V goes to PE in 10 AWG; drop `406-3`; `201-2` becomes 14 AWG (`make_wiring.py` lines 298 and 378 to 388).
2. E14 [212]: in rows `403-1` to `405-1`, the heater bus on SSR terminal 2 and the heaters on terminal 1. Add the lamp test to `BENCH-TESTS.md`.
3. E8 [234], S1 [214], E3 [208]: the 10 AWG bonds; X3:39 to X2:7; X2:12 to PE; `pm15` named as A3092012-1, by pin; the reverse diodes.
4. E2 [207] (`make_wiring.py` lines 393 to 429): opto 3 to X5:29 (GPIO 5) and opto 5 to X5:31 (GPIO 6), with their pull-ups; X5:36 and X5:38 empty. SIGN_LIT (`630-1`) gives up GPIO 5, as in PR 669's `control/ftctl/hw/pinode.py`. Make this branch's io-list rows P-01, P-03, P-04, L-12, T-08, S-17 and G-10 match PR 669's.
5. E5 [232], E10 [235]: fuses in the scan controller's 24 V lead and in `528-1`. No ferrules on Q1 to Q4 or F1.
6. E15 [192], E16 [238], E17 [213], E18 [239], in `cores.py`: `o2_room` cores 4 and 5 named ALARM A and ALARM B, with "Arc = nC"; the loop's minus on its own core; the stack light's gray lead to +24 V; both legs and colors of each thermocouple.
7. C4 [220]: the water string's three runs.
8. E11 [236]: move F1 (`make_wiring.py` lines 140 to 143) clear of the heater supply, give K1's and K2's lower terminals room, and redraw the back panel's holes.

**Done when:**
- Both generators rerun without errors.
- On the new `wiring/out/`, audit 6's `elec_wirelist_check.py`, `scanio_ground_graph.py` and `elec_conductor_protection.py` find no Pi pin on an MCC pin, no longer flag `201-2`, `400-1` or `406-3`, and show the 0 V groups and the ±15 V midpoint bonded.
- A table gives each item's rows before and after, and the check that closes it.

**Don't:** change the Jan 4 list (`E4-FUSE`, `E1-PE`, `E5-FUSES`, `R6-FUSE` and `C15-CAPS` are already on it), merge, or wire anything.

**Waits on:** decision 13 (Jan 4 at the latest) for E3, and decision 22 (Jan 5), which assumes this Pi board. Decisions 11 and 12 change rows later.

**Needed by:** the cabinet wiring, Jan 5 to 7. E15's own check is measuring-sheet row A1.
