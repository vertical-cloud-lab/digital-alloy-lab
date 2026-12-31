# The Dec 30 coverage check: is every audit must-fix accounted for?

A second agent, given the eight audit reports and this branch but not the reasoning behind it, checked on Dec 30
whether every must-fix, stop-ship item and named change in the audits is accounted for here: fixed, listed as open
with a reason, put to a decision, a measurement or a message, or made as an order-list change. It checked 131
items: 100 accounted for, 16 partly, 15 not. Of the 37 must-fix items, 22 were accounted for, 12 partly and 3 not
(audit 7 C-03 and C-04, audit 6 E15).

**What was done with each gap (Dec 30, same run):**

| Item | Done |
|---|---|
| C-03, the four scan programs the controller refuses (audit 7, must-fix; audit 1 C-21) | Open row in [`fixes.md`](fixes.md) section 4: waits on decision 16 and IPG's answer, then a run on `process/` |
| C-04, no command runs the real machine (audit 7, must-fix; audit 4 O-1) | Open row in section 4: the join of PRs 510, 556 and 562 is Sterling's to order |
| E15, the room monitor's alarm cores (audit 6, must-fix as a check), and the PR 506 wire list to regenerate (E1, E3 to E5, E8, E10, E14 to E18, S1, C4) | Open row in section 4 (a run on PR 506 before Jan 5), and the check as [measuring-sheet](measuring-sheet.md) row A1 |
| E11, the cabinet back panel | Open row in section 4 |
| C-18, C-15, P-1, G-10, H-2, F5 (second relief), G6b: Jan 4 adds on no list | On the order list: `C18-SHUNTS`, `C18-HOST-BITS`, `P1-PARK`, `G10-CROSSING`, `H2-STAGE-TC` as PICK at estimates; `C15-MODBUS`, `F5-RELIEF2`, `G6B-PRESSURE` as ONLY IF, each with what it waits on |
| H-1, the machining half | Noted on the [cut order](../../shop/cut-order.md) (MK-25, MK-04), and an open row for MK-25's drawing |
| B17 and the laser's guarantee (audit 8), B20, the students' hours | Drafted in [`messages.md`](messages.md) section 5 |
| C-08 (procedures), C-27 (bench gate lines), C-01's fourth thermocouple, G-2 (vent branch), F2 (deck blast under option b), B16 (window) | Open rows in section 4. MON6-TC's pointer to the "software switch" now has its row |
| C-14's PR 506 half, and G-1's shut-off test | The dangling pointer in section 1 now points to section 4's wire-list row; G-1 is in row A1 |
| Audit 4's by-date list | Read only in part: an open row says so (P-3 and G-5 at least are on no list) |

The report follows as the checker wrote it.

---

Audit numbers: 1 consistency, 2 mechanical, 3 optics-melt, 4 powder-gas-heat, 5 safety, 6 electrical-cooling, 7 controls, 8 buying-schedule. `<name>/README.md:N` means `origin/claude/audit-ft1-dec26-<name>:desktop-lpbf/fast-track/audit-dec26/<name>/README.md`, line N. Line numbers on this branch are as of the check, before the fixes above.

## 1. Not accounted for anywhere (at the time of the check)

| Audit | ID | What the audit asks | Report file:line | Where it belongs |
|---|---|---|---|---|
| 7 and 1 | C-03 (must-fix, audit 7); C-21 (named change, audit 1) | Regenerate the four committed scan programs to fit the scan controller's limits; today it refuses all four. The rungs' lines run 305 to 400 W against a 300 W ceiling. Also add the firmware's check to the program generator | controls/README.md:119; consistency/README.md:27, :113, :732 | Open item (a run on `process/`); the ceiling waits on decision 2 and IPG's answer |
| 7 | C-04 (must-fix) | No command runs the real machine. The supervisor exists on three branches (PR 510, 556, 562), nothing calls `write_limits`, nothing calls `open_piston`/`open_chain`, and 13 procedure steps use commands that don't exist | controls/README.md:8-10, :120 | Open item. Decision 20 covers only one conflict in that join |
| 7 | C-18 (Jan 4 add) | Three 250 Ω 0.1 % shunt resistors for the MCC 128's 4-20 mA inputs | controls/README.md:62 | Order list |
| 7 | C-18 (Jan 4 add) | The Teensy's USB lead, PR 510's R490-01 to R490-03, the Pi's USB-C power pigtail, and the piston's 74AHCT125 buffer with its small board and resistors. L384 buys only the Teensy, and all three R6-USB leads are assigned to Picos | controls/README.md:66 | Order list |
| 7 | C-15 (Jan 4 add) | PR 510's 8-input Modbus module (R490-06), or a decision to run with `--no-di` | controls/README.md:67 | Order list or decision |
| 6 | E15 (must-fix) | The room monitor's alarm cores, which hold the argon permit K4, are named for its fan relay, which stays closed when the monitor has no power. Rename them "ALARM A / ALARM B", add "Arc = nC", and before the first argon pull the monitor's plug and watch K4 drop | electrical-cooling/README.md:192 (also :27-32, :196-198) | Patch or open item for PR 506's core map, plus a measuring-sheet row |
| 6 | Verdict: regenerate the wire list | Regenerate PR 506's wire list before the cabinet is wired: E1, E2, E3, E4, E5, E8, E10, E14 (the heater bus on the wrong SSR terminal, so the heaters stay on), E15 to E18, S1, C4 | electrical-cooling/README.md:10, :132-148 | Patch or open item |
| 6 | E11 (verdict's hole tables) | Cabinet back panel: breaker F1 doesn't fit on rail C, and the heater supply sits too close under K1 and K2 | electrical-cooling/README.md:10, :154-155 | Open item, or a fix to the panel layout |
| 4 | P-1 (in the five) | A switch or inductive sensor at the hopper's park, read before every scan; without it a stall lets 3 to 5 scans hit the hopper | powder-gas-heat/README.md:70-71, :109, :154, :766 | Order list (plus a software item for the read) |
| 4 | G-10 | A sealed crossing for the well block's nine leads at the box's back wall; as drawn the box fails its decay test | powder-gas-heat/README.md:71-72, :111-112, :140-141, :729 | Order list, plus a note on cut-order row 7 |
| 4 | H-1, the machining half | A second Ø2 thermocouple hole in MK-25, and one drilled by hand in MK-04 | powder-gas-heat/README.md:79, :135, :892 | Cut order |
| 5 | F5 order row | A second relief for the box, only if the lid proves tight at 60 mbar | safety/README.md:1140 | Order list (ONLY IF), tied to row B6 |
| 5 | F5 order row | The box-pressure transmitter (G6b); only the Magnehelic gauge is on the list | safety/README.md:1142 | Order list or decision |
| 8 | B20 (readiness line) | Ask each of the four students for their hours Jan 6 to Feb 12 and their 117 EB sign-offs | buying-schedule/README.md:723, :1874-1876, :1915, :1922 | Decision or message |

## 1b. Partly accounted for (at the time of the check)

| Audit | ID | What the branch had, and what differed | Report file:line | Where it belongs |
|---|---|---|---|---|
| 1 | C-08a, b, e, f (must-fix) | Decision 16 names the Ø0.5 mm circle at 200 mm/s and has Sterling approve each step over 300 W; L267 is held. Nothing fixes or lists rewriting the procedures in PRs 508, 505, 556, 510 and 563; the 49 ms gate bursts and the gate-timer bench test aren't mentioned; the firmware's 300 W limits block still refuses every step over 300 W | consistency/README.md:15-28, :112, :158-259; contradictions.md:7, 8, 10, 11 | Open item, plus decision 16's text |
| 1 | C-27 (must-fix) | The gate-input measurement is row L2. The one-line additions to round 6's bench gate (PR 653) and the bring-up kit (PR 649) are neither patched nor listed | consistency/README.md:25, :95, :323; controls/README.md:135 | Patch or open item |
| 7 and 4 | C-01 (must-fix); H-2 | MON6-TC buys three of the four thermocouples; the fourth, for the stage, has no part. MON6-TC points to a "software switch (fixes list)" that wasn't there | controls/README.md:57, :117; powder-gas-heat/README.md:57-59, :110, :943 | Order list or open item |
| 7 | C-14 (must-fix) | Fixed in `control/`; the row said PR 506's half is in section 3, which had only PR 556 patches | controls/README.md:121 | Patch or open item |
| 6 | E1 (must-fix) | The 10 AWG wire is on the list (E1-PE); the wiring change in PR 506's wire list isn't | electrical-cooling/README.md:20-26, :189 | Patch or open item |
| 4 | G-1 (must-fix) | The duct is held; Facilities and EHS are asked. A test of the whole shut-off (monitor, K4, both argon valves) before the first argon wasn't on the sheet | powder-gas-heat/README.md:37-47, :149, :171 | Measuring sheet |
| 4 | G-2 (must-fix) | G-VENT buys an air mover, a flow indicator and two ball valves; the needle valve and the housing-temperature watch the fix relies on, and drawing the vent branch, weren't listed | powder-gas-heat/README.md:48-53, :316-331 | Order list and open item |
| 4 | O-1 (must-fix) | Decision 5 and MON6-TC; "one supervisor branch that runs the bought set end to end" wasn't listed (the same gap as C-04) | powder-gas-heat/README.md:54-59, :145, :335 | Open item |
| 5 | F2, the deck half | The bead-blast note is in decision 9's redraw option; under the other option the cut order had no blast | safety/README.md:260, :1148 | Decision 9 text and cut-order row 7 |
| 8 | B16 | The window as ONLY IF #29-606, with #29-605 and #17-561 as fallbacks; not the #29-608 that audit 8's retry recommends. Audit 3 calls #29-605 good enough | buying-schedule/README.md:1857-1865, :1905 | Order list, plus a disagreement row or a decision |
| 8 | B17 and finding 3 | The drafts deferred to January the questions whose worst answer costs weeks: field evaluation, hot work and dust hazard analysis (EHS); Class 1 with no barrier and a day to witness S2 (Laser Safety Officer) | buying-schedule/README.md:1871-1879, :1904 | messages.md |
| 8 | Laser guarantee | The request to count the guarantee from first power-up was missing | buying-schedule/README.md:1892-1893, :1903 | messages.md |

## 2. Count per audit (at the time of the check)

| Audit | Items | Accounted for | Partly | Not accounted for |
|---|---|---|---|---|
| 1 consistency | 22 | 16 | 5 | 1 |
| 2 mechanical | 12 | 12 | 0 | 0 |
| 3 optics-melt | 6 | 6 | 0 | 0 |
| 4 powder-gas-heat | 15 | 8 | 4 | 3 |
| 5 safety | 20 | 17 | 1 | 2 |
| 6 electrical-cooling | 22 | 18 | 1 | 3 |
| 7 controls | 15 | 8 | 2 | 5 |
| 8 buying-schedule | 19 | 15 | 3 | 1 |
| **Total** | **131** | **100** | **16** | **15** |

Notes from the checker: optics-melt and safety have no single verdict line, so their must-fix findings and their
tables of Jan 4 and machining changes were used. Audit 1 and audit 7 both use the ID C-38 for different findings:
this branch fixed audit 7's (the stages moving with the laser unarmed); audit 1's (the switch bracket) is should-fix
and is on cut-order row 3.
