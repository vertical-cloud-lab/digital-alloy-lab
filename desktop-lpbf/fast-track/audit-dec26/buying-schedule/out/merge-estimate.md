## The four open PRs applied to the Jan 4 list (an estimate at the level of list lines)

### Adds with no line on the list

| PR | lines | amount |
|---|---|---|
| 506 | 22 | $980.32 |
| 500 | 8 | $683.72 (of which the scan controller board, counted separately in budget.md: $406.92) |
| 562 | 7 | $383.02 |
| 517 | 2 | $61.00 |
| **all four** | **39** | **$2,108.06** ($1,701.14 without the board) |

Of these, 3 lines ($195.00) are in a PR's own 'later' or 'wait' group and are not needed on Jan 4; the rest, $1,506.14, are 'now' or 'soon'.

### List lines a PR's decision replaces, cuts or moves to later

| list line | row | vendor and part | extended | PR | decision |
|---|---|---|---|---|---|
| 38 | F1 (B0555) | Speedy Metals p-2464 | $9.24 | 517 | later |
| 102 | B1 (B0004) | Global Industrial 606987BL | $769.00 | 562 | lab |
| 120 | C6 (B0370) | AutomationDirect DN-EB35 | $79.00 | 506 | sub |
| 121 | C6 (B0371) | AutomationDirect DN-R35HS1 | $71.00 | 506 | sub |
| 122 | C6 (B0372) | AutomationDirect DN-R35S1 | $42.50 | 506 | sub |
| 123 | C6 (B0385) | AutomationDirect DN-LA100 | $66.00 | 506 | later |
| 173 | B0577 | MSC Industrial Supply 92513779 | $138.96 | 517 | sub |
| 178 | C3 (B0373) | Phoenix Contact  | $20.00 | 506 | drop |
| 182 | C2 (B0356) | AutomationDirect C6A-STPBL-S7 | $19.50 | 506 | later |
| 183 | C6 (B0354) | AutomationDirect FAZ-C20-2-NA | $79.00 | 500 | sub |
| 184 | C6 (B0355) | AutomationDirect FAZ-C6-1-NA-SP | $80.00 | 500 | sub |
| 185 | C6 (B0357) | AutomationDirect H11131403-1 | $27.00 | 500 | sub |
| 197 | C6 (B0405) | AutomationDirect DN-24J2Y | $66.00 | 506 | sub |
| 246 | S1 (B0426) | Digi-Key FB3W-413Z | $54.61 | 506 | drop |
| 249 | S5 (B0433) | Digi-Key Z4035-ND | $193.82 | 506 | drop |
| 252 | S1 (B0435) | IDEC HW1K-2PB11 | $235.61 | 506 | drop |
| 258 | S1 (B0425) | AutomationDirect L602012-1 | $71.20 | 506 | drop |
| 288 | E6 (B0101) | (vendor to choose)  | $100.00 | 506 | drop |
| 322 | G2b (B0236) | (vendor to choose)  | $15.00 | 517, 562 | later |
| 329 | G2b (B0235) | Harris Products (Lincoln Electric) 9103308 | $40.00 | 517, 562 | later |
| 330 | G2b (B0240) | Harris Products (Lincoln Electric) 9005708 | $25.00 | 517, 562 | later |
| 331 | G2b (B0248) | Harris Products (Lincoln Electric) 9103361 | $140.00 | 517, 562 | later |
| 332 | G2b (B0252) | Harris Products (Lincoln Electric) 9103310 | $200.00 | 517, 562 | later |
| 333 | G2b (B0262) | Harris Products (Lincoln Electric) 9005700 | $60.00 | 517, 562 | later |
| 344 | outside pieces (B0152) | SendCutSend MK-15b | $68.87 | 562 | later |
| 345 | outside pieces (B0154) | SendCutSend MK-15d | $15.98 | 562 | later |
| 389 | outside pieces (B0151) | OSH Cut MK-15a | $93.80 | 562 | later |
| 398 | S21 (B0500) | Uline S-7342 | $156.00 | 517 | sub |
| **28 lines** | | | **$2,937.09** | | |

$480.00 of that is on lines two PRs both cut (counted once here; each PR counts it for itself).

Quantity changes to check by hand (not in the total above):

- line 274 (S26 (B0522), Uline H-3435, qty 2, $40.00): PR 506 changes the quantity
- line 243 (G2 (B0247), local gas supplier , qty 2, $400.00): PR 562 changes the quantity
- line 243 (G2 (B0247), local gas supplier , qty 2, $400.00): PR 517 changes the quantity
- line 39 (F1 (B0556), Speedy Metals p-2467, qty 7, $33.67): PR 517 changes the quantity

Worked by hand from the decisions' new quantities:

- line 243: argon cylinders: one, not two, until the industrial hygienist allows a manifold (PRs 562 and 517): saves $200.00
- line 274: plug lockouts: one, not two (PR 506: Facilities' lockable disconnect locks the laser): saves $20.00
- line 39: 2-1/2 in. bar for the light-port blocks: 3 in., not 7 (PR 517): saves $19.24
- **quantity changes together: $239.24**

### Net

- adds not on the list, without the board: +$1,701.14
- list lines the PRs replace or cut: -$2,937.09
- quantity changes: -$239.24
- **net change to the list's total: -$1,475.19**

This is not a merge: where two PRs change the same row differently, or PR 294 has changed it since, a person has to choose. It shows the order of size, and that the PRs' cuts and adds roughly pay for each other only if the bench and second-cylinder cuts are taken.
