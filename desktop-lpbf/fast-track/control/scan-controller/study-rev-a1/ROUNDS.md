# Rounds

Each round: fix what the last one found, rerun every check, then have reviewers who did not make the fix look again. Stop when a full round finds no must-fix and no should-fix item. Nothing here is ordered.

A finding is a **must-fix** if the board could fail, hurt someone, damage the laser or scan head, or be refused by the assembler. It is a **should-fix** if it would cost a day or more on the bench or a respin. Everything else is **later**.

| Round | Changed | Found afterward |
|---|---|---|
| 1 | 291 vias moved off pads | terminal holes too small, paste on unused test pads |
| 2 | those two fixed | **5 V buck's output capacitors C4 and C5 are 136-139 mm from L1** (two reviewers, re-measured from the board files; also true of rev A). Must-fix. U50's part has no stock |
| 3 | second path to the laser gate | dropped: adds hidden faults no start-of-day test can find |
| 4 | from the placement review's `round2b_no1`: the board items below | being built (issue 551, 11:22 UTC) |

## Open findings (09:15 UTC, Dec 25; reviews still running)

Round 4 starts from the placement review's `round2b_no1` (round 2b with No. 1 fixed) and adds the items marked "board". Off-board findings: `review/system/7-changes.md`; the firmware and supervisor ones are being fixed on PR #556.

| No. | Finding | Level | From | State |
|---|---|---|---|---|
| 1 | C4 and C5 beside U2 instead of L1. Three models: 32-50 mV of ripple, still stable | should (was must) | three reviews | fixed and checked in `round2b_no1` |
| 2 | U50 (C16360) out of stock | must | layout | C2859595, the same TI chip on a smaller reel |
| 3 | Round 3's second gate channel: open R51 or R52 blinds both channels, and neither channel can be tested alone | must, for round 3 only | gate | drop round 3 as drawn; one-gate second channel only if it gets its own request pin and read-back |
| 4 | U27 pins 4 and 5 bridged | closed | gate | doesn't turn the gate on with no request |
| 5 | Silkscreen: no test-point names, RESET, pin numbers or "5 V max" at IN4 | should | bring-up, layout, best practices | board |
| 6 | No GND_L tie to chassis at J3. Upset up to 2.3 us against about 5.4 us the laser needs (model) | should | installed | off the board: 4.7 nF 1 kV and 1 M from J3 pin 2 to the hood's stud. No chassis track can cross barrier B1 |
| 7 | Plain 6N137 has no rated noise immunity | should | installed | board: 6N137S-TA1-L (C92651); check JLCPCB's assembly library |
| 8 | Q2's threshold can let the gate on at power-up in the worst case | should | gate | board: BSS138-class part |
| 9 | 28 vias too close to a neighboring pad, including R2 at the buck's feedback pin | should | layout | done in round 2b |
| 10 | HASL finish under 0.5 mm pitch parts | should | best practices | order form: ENIG |
| 11 | RESET can't be pressed with the lid on | should | installed | button on the box wall, wired to J9 |

Edison (`edison/`): treat this gate chain as functional only. It can't be credited as a safety function under ISO 13849, so the separate E-stop, door and contactor circuit must be enough without it.
