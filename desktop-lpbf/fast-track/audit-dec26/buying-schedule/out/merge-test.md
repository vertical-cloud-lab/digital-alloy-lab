# The list rebuilt from its own inputs, and the change file merged (a scratch copy)

`checks/merge_test.py`: the list's builder run in a temporary copy of the branch's text files. Nothing in the repo is written.

## 1. The committed list against a rebuild from the committed inputs

| | lines | lines to buy | to buy |
|---|---:|---:|---:|
| `shop/out/jan4.csv` as committed | 414 | 384 | $25,571.41 |
| rebuilt in the copy | 413 | 385 | $26,124.10 |

Only on the committed list:

| priority | row | vendor | part | qty | each | note (start) |
|---|---|---|---|---:|---:|---|
| C1 | C3 (B0369) | eletechsup | 24DIA16_R | 1 | $20.00 | CONDITIONAL: order only if the Dec 18 order (C3) did not go through; lead 6-10 working day |
| C3 | C3 (B0361) | Waveshare | USB TO RS485 (SKU 17286) | 1 | $12.99 | CONDITIONAL: order only if the Dec 18 order (C3) did not go through; lead 2-4 working days |

Only on the rebuilt list:

| priority | row | vendor | part | qty | each | note (start) |
|---|---|---|---|---:|---:|---|
| 4 | A30 | JLCPCB | scan-controller rev A (control/scan-controller/kic | 1 | $552.69 | price note: estimate from live reads (control/scan-controller/kicad/out/jlc_assembled.json |

Lines on both whose priority, row, quantity, price or need-by differ: 1: A70 (row).

## 2. This audit's change file, merged as a fourth reviewer's file

The builder read all 154 of the file's 154 rows without an error.

| the builder's reading of the row | found its line | rows |
|---|---|---:|
| ADD | no: added as a new line | 31 |
| ALT | no: added as a new line | 3 |
| CHANGE | no: added as a new line | 13 |
| CHANGE | yes | 76 |
| DROP | no: added as a new line | 1 |
| DROP | yes | 2 |
| ONLY IF | no: added as a new line | 10 |
| ONLY IF | yes | 18 |

96 rows changed the line they name; 31 are adds and became new lines, as meant; 8 are conditional adds (ONLY IF rows that name no list line) and became new lines too, 0 of them counted in the total to buy; 19 name a line the builder does not take as a target, so it added them as new lines beside the old one. Those need a hand edit:

| list line | read as | row | part |
|---:|---|---|---|
| 12 | CHANGE | L7 (new) | CSMN25MM-10 |
| 13 | DROP | C3 (B0369) | 24DIA16_R |
| 14 | ALT | A06 alt | CW-5200 110V (SKU 400018) |
| 17 | ALT | E1 alt |  |
| 20 | ALT | L8b alt 1 | 29-605 |
| 22 | ONLY IF | L1 (new) | PPA00017-6FT |
| 23 | CHANGE | A30 (new) | 277-1011-ND (Phoenix Contact 1757019) |
| 24 | CHANGE | L6 (new) | 1655-15SQ045CT-ND (SMC Diode Solutions 1 |
| 91 | ONLY IF | F0a | port plate S (PR 562) |
| 155 | CHANGE | B0301 (L10w) | A-87582325 (Pure Life distilled water, 1 |
| 202 | CHANGE | new (cooling) | 4350K47 (or equal) |
| 205 | CHANGE | L1/C2 (new) | 768-1074-ND + TL672-ND + 5214-SCNM9FM1MB |
| 221 | CHANGE | L1 (new) | 277-4138-ND (Phoenix Contact 1663116 (SA |
| 261 | CHANGE | A30 (new) | 277-1163-ND (Phoenix Contact 1803594) |
| 262 | CHANGE | A30 (new) | 277-1164-ND (Phoenix Contact 1803604) |
| 263 | CHANGE | L7 (new) | 215ME-ND + 979-15MPE-ND + 501-1552-ND (N |
| 265 | CHANGE | new (optics) | 269571 (Staples 18224-CC) |
| 283 | CHANGE | new (optics) | iGaging AngleCube (35-222-6 per the sear |
| 373 | CHANGE | M1e (new: JB1) | HM1789-ND + AIO-CSM12-ND (x2) + CBB104-N |

The conditional adds, and the priority the builder gave each:

| row | part | priority on the merged list |
|---|---|---|
| G6 | Macurco OX-6 | C4 |
| G8 | Alpha Omega PMP-24 | C4 |
| K1 (tool) | 20685A14 | C4 |
| K11 (tool) | 8555T12 | C4 |
| K5 (tool) | 23585A111 | C4 |
| K6 (tool) | 23585A115 | C4 |
| K8 (tool) | 23585A121 | C4 |
| tool (new) |  | C4 |

The builder takes a change only on a line that comes from the cap plan and that it can find by a BOM id (B0000), an add id (A00) or the row and part number. A line that another reviewer's file added (its row says 'new'), an alternative ('alt'), or a line that is no longer on the rebuilt list is not a target.

| | lines | lines to buy | to buy |
|---|---:|---:|---:|
| rebuilt, before this file | 413 | 385 | $26,124.10 |
| with this file merged as it stands (the 19 loose rows doubled) | 471 | 410 | $24,875.93 |
