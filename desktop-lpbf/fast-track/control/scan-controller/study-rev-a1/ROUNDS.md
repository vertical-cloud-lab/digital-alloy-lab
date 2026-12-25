# Rounds

Each round: fix what the last one found, rerun every check, then have reviewers who did not make the fix look again. Stop when a full round finds no must-fix and no should-fix item. Nothing here is ordered.

A finding is a **must-fix** if the board could fail, hurt someone, damage the laser or scan head, or be refused by the assembler. It is a **should-fix** if it would cost a day or more on the bench or a respin. Everything else is **later**.

| Round | Changed | Found afterward |
|---|---|---|
| 1 | 291 vias moved off pads | terminal holes too small, paste on unused test pads |
| 2 | those two fixed | **5 V buck's output capacitors C4 and C5 are 136-139 mm from L1** (two reviewers, re-measured from the board files; also true of rev A). Must-fix. U50's part has no stock |
| 3 | second path to the laser gate (circuit only) | under review |

## Open findings

| No. | Finding | Level | From | State |
|---|---|---|---|---|
| 1 | C4 and C5 beside U2 instead of L1; +5V is one 0.4 mm track | must | best-practices, layout | open |
| 2 | U50 (C16360) out of stock | must | order check | substitute being checked |
| 3 | Open R51 or R52 reads as "OK" part of the time | must | fault study | open |
| 4 | U27 pins 4 and 5 bridged: not proven safe | must | fault study | open |
| 5 | Silkscreen has no test-point names, RESET or pin numbers; TP43 and TP44 labels overlap | should | Pico bring-up run | open |

Edison (`edison/`): treat this gate chain as functional only. It can't be credited as a safety function under ISO 13849, so the separate E-stop, door and contactor circuit must be enough without it.
