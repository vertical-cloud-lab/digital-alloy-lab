Expected values; the low-high range is in `landed.csv`. Exact dollars here (the README rounds to $500).

| Line | `N-MX100` | `N-MX120` | `N-TH-M100DL-air` | `N-TH-M100DL-ocean` | `N-TH-M100D-air` | `N-TH-M100D-ocean` | `N-TH-M150-air` | `N-TH-M150-ocean` |
|---|---|---|---|---|---|---|---|---|
| Machine (price as listed, x the price-basis factor) | $39,000 | $49,000 | $19,800 | $19,800 | $36,300 | $36,300 | $27,500 | $27,500 |
| Freight, door to CB 154's dock | $1,500 | $1,500 | $3,500 | $2,500 | $3,500 | $2,500 | $9,000 | $5,500 |
| Duty, MPF, HMF (ocean) and the customs broker | $0 | $0 | $8,689 | $8,713 | $15,346 | $15,391 | $11,795 | $11,830 |
| Rigging into CB 154 | $500 | $500 | $500 | $500 | $500 | $500 | $2,500 | $2,500 |
| Facilities electrical | $3,000 | $3,000 | $2,500 | $2,500 | $2,500 | $2,500 | $20,000 | $20,000 |
| Install and commissioning visit | $2,500 | $2,500 | $2,500 | $2,500 | $2,500 | $2,500 | $2,500 | $2,500 |
| Build-preparation software | $0 | $0 | $0 | $0 | $0 | $0 | $0 | $0 |
| Argon regulator and flowmeter | $334 | $334 | $334 | $334 | $334 | $334 | $334 | $334 |
| Lab-side safety items the gate assumes | $3,034 | $3,034 | $3,034 | $3,034 | $3,034 | $3,034 | $3,034 | $3,034 |
| Argon, powder, plates and filters for the first builds | $1,500 | $1,500 | $1,500 | $1,500 | $1,500 | $1,500 | $4,700 | $4,700 |
| Provo sales and use tax (7.45 %) on goods | $3,042 | $3,787 | $1,612 | $1,612 | $2,841 | $2,841 | $2,424 | $2,424 |
| Contingency | $5,441 | $6,516 | $4,397 | $4,299 | $6,836 | $6,740 | $8,379 | $8,032 |
| BYU labor at $30/h | $1,500 | $1,500 | $1,500 | $1,500 | $1,500 | $1,500 | $1,500 | $1,500 |
| All-in (commercial.py's total) | $61,352 | $73,171 | $49,866 | $48,793 | $76,691 | $75,641 | $93,666 | $89,854 |
| All-in, low-high | $51,639-$80,551 | $62,867-$92,962 | $37,276-$75,687 | $36,751-$73,518 | $61,250-$107,202 | $60,745-$105,058 | $68,996-$140,777 | $66,280-$134,770 |
| Outside the total: field evaluation, exhaust run | $6,000 + $800 | $6,000 + $800 | $6,000 + $800 | $6,000 + $800 | $6,000 + $800 | $6,000 + $800 | $6,000 + $800 | $6,000 + $800 |
| Machine in hand, days from the order (exp.) | 44 | 44 | 86 | 116 | 79 | 109 | 90 | 120 |
| First print, weeks (low / exp / high, holidays not counted) | 4.6 / 12.0 / 30.6 | 4.6 / 12.0 / 30.6 | 7.9 / 17.9 / 39.3 | 11.1 / 22.1 / 45.0 | 6.1 / 16.9 / 39.3 | 9.2 / 21.1 / 45.0 | 8.9 / 18.4 / 39.3 | 12.1 / 22.6 / 45.0 |

Duty on a China-origin machine under HTS 8485.10.01.00, expected rate split (read 2026-12-13; sources in the README):

| Part | Rate | On the LM-M100D Lite at its expected value |
|---|---|---|
| MFN (column 1) rate, HTS 8485.10.01.00 'Machines for additive manufacturing: By metal deposit' | 2.5% | $495 |
| Section 301 List 3, heading 9903.88.03 (U.S. note 20(f) lists 8485.10.01) | 25.0% | $4,950 |
| Section 301 forced-labor action, heading 9903.05.31, on entries from 2026-07-24 | 12.5% | $2,475 |
| Total in commercial.py (low / exp / high) | 37.5% / 40.0% / 45.0% | $7,920 |

Direct-import items commercial.py's basis doesn't carry (this study's estimates; not in `options.csv`):

| Item | Low | Expected | High | Why |
|---|---|---|---|---|
| Sum | $0 | $0 | $0 | |

`N-TH-M100DL-air` with these items (and contingency on them): $37,276 / $49,866 / $75,687; the MX100 is $51,639 / $61,352 / $80,551.

`N-TH-M100D-air` with these items (and contingency on them): $61,250 / $76,691 / $107,202; the MX100 is $51,639 / $61,352 / $80,551.

`N-TH-M150-air` with these items (and contingency on them): $68,996 / $93,666 / $140,777; the MX100 is $51,639 / $61,352 / $80,551.

Mastrex's list price against the maker's own price for the same machine (expected values):

- `N-TH-M100DL` (LM-M100D Lite (300 W)) against the Mastrex MX100 ($39,000 list): the maker asks $18,000 FOB (120,251 CNY at the ECB rate of 2026-12-11), so Mastrex's list is 2.17 times it. Landed at CB 154's dock by air (40 % duty, MPF, broker, freight) it is about $29,462, which leaves $9,538 (24% of Mastrex's list) for Mastrex's US freight, install, training, warranty, support and margin, if Mastrex imports whole machines at the maker's one-unit price and the same duty.
- `N-TH-M100D` (LM-M100D, dental (300 W, Ø120 x 100 mm)) against the Mastrex MX120 ($49,000 list): the maker asks $33,000 FOB (220,460 CNY at the ECB rate of 2026-12-11), so Mastrex's list is 1.48 times it. Landed at CB 154's dock by air (40 % duty, MPF, broker, freight) it is about $50,514, which leaves $-1,514 (-3% of Mastrex's list) for Mastrex's US freight, install, training, warranty, support and margin, if Mastrex imports whole machines at the maker's one-unit price and the same duty.
- `N-TH-M150` (TH-M150 / LM-M150 (500 W)) against the Mastrex MX150 ($89,000 list): the maker asks $25,000 FOB (167,015 CNY at the ECB rate of 2026-12-11), so Mastrex's list is 3.56 times it. Landed at CB 154's dock by air (40 % duty, MPF, broker, freight) it is about $44,787, which leaves $44,213 (50% of Mastrex's list) for Mastrex's US freight, install, training, warranty, support and margin, if Mastrex imports whole machines at the maker's one-unit price and the same duty.
