## Second reads of the vendor pages behind B2, B11 and B16, and of the program behind B18 (Dec 29)

Each page was fetched again by the audit itself, from the runner, about two and a half hours after the helpers'
reads of Dec 28, and the text below was cut from the page's own HTML. A second read of the same page cannot be
independent of the vendor; it shows that the status was not a one-time glitch and that the helper copied it right.

### B2: AutomationDirect, read 00:55 to 00:56 UTC Dec 29

| list line | part | the page's stock text | price | the page's structured-data flag | the helper's read, Dec 28 22:27 UTC |
|---|---|---|---|---|---|
| 317 | CWBS12-33-30C03 (K1, K2) | "Backordered 180 more, earliest 1/29/2027" | $120.00 | BackOrder | the same |
| 260 | LR4-302WJNW-RYG | "Backordered 53 more, earliest 1/19/2027" | $103.00 | BackOrder | the same |
| 185 | H11131403-1 | "Backordered More available 1/29/2027" | $1.35 a foot | BackOrder | the same ($27.00 for 20 ft) |
| 193 | BM-ENX-22-W | "Backordered 918 more, earliest 1/20/2027" | $4.50 | BackOrder | the same |
| 194 | BM-ENX-23-W | "Backordered 413 more, earliest 1/20/2027" | $5.75 | BackOrder | the same |
| 189 | V30AE000006 | "Backordered 93 more, earliest 1/26/2027" | $10.50 | BackOrder | 94 more, the same date |
| 192 | V30AE000055 | "Backordered 94 more, earliest 1/26/2027" | $19.00 | BackOrder | 95 more, the same date |
| 123 | DN-LA100 | "Backordered 77 more, earliest 1/15/2027" | $66.00 | BackOrder | the same |
| 124 | DN-G10-10 | "Backordered 105 more, delayed until 12/30/2026" | $46.00 | BackOrder | the same |
| (not on the list) | CWBS18-33-30C03, the 18 A unit of the same family | "34 Available" | $137.00 | InStock | not read by the helper; my read of Dec 28 showed the same |
| (not on the list) | CWBS9-33-30C03, the 9 A unit | "50 Available" | $108.00 | InStock | the same as my read of Dec 28 |

### B11: Speedy Metals, 1/4 in. 6061-T651 plate, read 00:56 UTC Dec 29

The page offers three sizes and no others: 12"x12" ($59.51), 12"x18" ($76.51) and 12"x24" ($89.26). Its text:
"Speedy metals can custom cut plate materials to size. Call or e-mail us for more info". The list's line 45 asks
for 20 x 20 in. at $75.

### B16: Edmund Optics, read 00:56 UTC Dec 29

| list line | stock number | the page's stock text | price each |
|---|---|---|---|
| 227 | #29-606 (NIR II) | "Contact Us" where the count goes | $905.00 |
| 20 | #29-605 (NIR I) | "1 In Stock" | $905.00 |
| 21 | #17-561 (uncoated) | "11 In Stock" | $595.00 |

The same three texts as on Dec 28 at 22:26 to 22:28 UTC (the helper) and 23:04 UTC (my first read).

### B18: the control program, read in the files (not run)

`control/ftctl/supervisor.py` at PR 294's head (`499a3a4`):

- lines 289 to 294: a percent-range reading (`o2_pct`) that is missing or not a number raises the fault "signal
  lost" on every pass of the safety check;
- lines 469 to 475: in the purge, the trace analyzer's sample valve opens only once `o2_pct` is below 1.5 %, and
  the purge's test returns "not purged" for as long as that valve is shut;
- line 891: after a build, "safe to open" waits for `o2_pct` to reach 19.5 %.

So on this copy a purge cannot start or end, and the box cannot be declared safe to open, without the
percent-range sensor. `--no-pct` does not appear anywhere in this copy; it is in PR 562's copy only
(`control/ftctl/__main__.py` at `85ab455`, lines 72 and 211, with `control/tests/test_no_pct.py`).

### The substitutes and the few-left parts, through the distributors' APIs, 01:11 UTC Dec 29

From `out/dk-final-recheck.jsonl` and `out/mouser-final-recheck.jsonl` (`checks/dk_mouser_read.py`). Against the
reads of Dec 28 only one count moved by more than the day's sales of a common part: the key switch's substitute
went from 26 to 24 at Digi-Key.

| part | for | Digi-Key | Mouser |
|---|---|---|---|
| Omega TC-T-NPT-U-72 | the power check's thermocouples (B19) | 3 at $102.73; maker's lead 4 weeks | not carried |
| Omega TC-K-NPT-U-72 | the type K twin | 26 at $102.73 | not carried |
| Mean Well HDR-150-15 | the head's ±15 V pair (B8) | 19 at $37.60; maker's lead 17 weeks | 38 |
| Bel HCC15-3-AG | the linear ±15 V option | 235 at $326.52 | - |
| Omron D4NS-4CF | PR 506's door switch | 139 at $96.91 | 36 |
| Schneider XB5AG21 | the key switch's substitute (B1) | 24 at $90.41 | 27 |
| Schneider ZBE101 | its contact blocks | 3,518 at $12.05 | 4,212 |
| IDEC XW1E-BV404M-R / XW1E-BV402M-R | E-stops of the listed family, 4 NC and 2 NC | 603 at $60.27 / 423 at $50.65 | - |
| IDEC XW1E-BV403M-R | the listed E-stop | 0; 27 weeks | 0; 149 days |
| IDEC HW1K-2PB11 | the listed key switch | 0; 27 weeks | 0 |
| IDEC FB3W-413Z / FB3W-512Z | the listed station box / PR 506's 5-hole box | 0; 27 weeks (both) | 0 (both) |
| Phoenix 1757019 / 1803594 / 1803604 | the board's J1, J3 and J4 plugs | 56,724 / 33,375 / 1,583 | - |
| FTDI US232R-100-BULK | the laser's USB to RS-232 cable | 631 at $26.80 | - |
| Raspberry Pi SC1631 (Pico 2) | the heartbeat adapter and the bench list | 17,785 at $6.12 | - |

### The last read before the final report, 02:08 to 02:10 UTC Dec 29

The same parts through the distributors' APIs (`out/dk-last-recheck.jsonl`, `out/mouser-last-recheck.jsonl`, read
02:08:21 to 02:08:39 UTC), compared field by field with the 01:11 UTC read: stock, price, lead and status are the
same on all 18 Digi-Key parts and all 8 Mouser parts, except the Pico 2's stock (17,785 to 17,773). The power
check's thermocouple is still at 3, the key switch's substitute at 24 and the head's supply at 19 and 38.

Five pages fetched again from the runner at 02:09 UTC, the same texts as at 00:55 to 00:56 UTC:

| part | the page's stock text | price |
|---|---|---|
| Edmund #29-606 (line 227) | "Contact Us" where the count goes | $905.00 |
| Edmund #29-605 (line 20) | "1 In Stock" | $905.00 |
| Edmund #17-561 (line 21) | "11 In Stock" | $595.00 |
| AutomationDirect CWBS12-33-30C03 (line 317) | "Backordered 180 more, earliest 1/29/2027" | $120.00 |
| AutomationDirect CWBS18-33-30C03 (the 18 A unit) | "34 Available" | $137.00 |
