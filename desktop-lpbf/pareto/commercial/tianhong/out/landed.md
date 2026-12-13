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
| Landed at CB 154's dock (machine, freight, duty and fees), low-high | $37,850-$43,450 | $47,350-$53,950 | $27,212-$39,903 | $26,735-$37,931 | $47,889-$67,155 | $47,431-$65,207 | $40,862-$60,621 | $38,393-$55,160 |
| Landed at CB 154's dock, expected | $40,500 | $50,500 | $31,989 | $31,013 | $55,146 | $54,191 | $48,295 | $44,830 |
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
| The maker's engineer on site to commission it (air fare, hotel, visa, service days), on top of commercial.py's install line | $0 | $4,000 | $12,000 | The listings offer online support; the maker's export site offers installation, commissioning and training, and its after-sales engineers do on-site work, but no price or US visit terms are published. Low: commissioning by video; high: two engineers, or a second trip |
| A 60 Hz chiller and 60 Hz motors, ordered with the machine | $0 | $500 | $3,000 | China's grid is 50 Hz and the maker publishes 220 V only. Chiller makers sell 50 Hz and 60 Hz versions, chosen at order; a 50 Hz single-phase motor may not start properly on 60 Hz |
| A 208-to-230 V buck-boost transformer, if CB 154's two-pole circuit is 208 V | $0 | $800 | $1,500 | A 208Y/120 V service gives 187-218 V at the outlet (ANSI C84.1 Range A, as PacifiCorp publishes it), up to 15 % under the maker's 220 V |
| Spares bought with the machine (protective windows, recoater blades, filters, seals) | $500 | $1,500 | $3,000 | No US stock or service center found for the maker; otherwise each part waits on air freight and a customs entry |
| Year-2 cover: the expected cost of a laser, scanner or controller fault in the second year, which Mastrex's 2-year warranty may cover and the maker's 1-year warranty doesn't | $0 | $500 | $6,000 | A part shipped from China by air, with about 40 % duty and a broker's entry; the weeks of downtime aren't costed. Mastrex's catalogs promise 2 years, but its earlier generic warranty covered the laser source and its power supply for 1 year only, so the difference may be smaller |
| Sum | $500 | $7,300 | $25,500 | |

`N-TH-M100DL-air` with these items (and 10% contingency on them): $37,826 / $57,896 / $103,737; the Mastrex MX100 (`N-MX100`) is $51,639 / $61,352 / $80,551.

`N-TH-M100D-air` with these items (and 10% contingency on them): $61,800 / $84,721 / $135,252; the Mastrex MX120 (`N-MX120`) is $62,867 / $73,171 / $92,962.

Mastrex's list price against the maker's own price for the same machine (expected values):

- `N-TH-M100DL` (LM-M100D Lite (300 W)) against the Mastrex MX100 ($39,000 list): the maker asks $18,000 FOB (120,251 CNY at the ECB rate of 2026-12-11), so Mastrex's list is 2.17 times it. Landed at CB 154's dock by air (40 % duty, MPF, broker, freight) the maker's one-unit price comes to about $29,462, which leaves $9,538 (24% of Mastrex's list) for Mastrex's US freight, install, training, warranty, support and margin, if Mastrex pays the maker's one-unit price and the same duty.
- `N-TH-M100D` (LM-M100D, dental (300 W, Ø120 x 100 mm)) against the Mastrex MX120 ($49,000 list): the maker asks $33,000 FOB (220,460 CNY at the ECB rate of 2026-12-11), so Mastrex's list is 1.48 times it. Landed at CB 154's dock by air (40 % duty, MPF, broker, freight) the maker's one-unit price comes to about $50,514, $1,514 more than Mastrex's list, so Mastrex must pay the maker less than its one-unit price (the maker's own ladder goes down for larger orders).
- `N-TH-M150` (TH-M150 / LM-M150 (500 W)) against the Mastrex MX150 ($89,000 list): the maker asks $25,000 FOB (167,015 CNY at the ECB rate of 2026-12-11), so Mastrex's list is 3.56 times it. Landed at CB 154's dock by air (40 % duty, MPF, broker, freight) the maker's one-unit price comes to about $44,787, which leaves $44,213 (50% of Mastrex's list) for Mastrex's US freight, install, training, warranty, support and margin, if Mastrex pays the maker's one-unit price and the same duty.

Sensitivity: the maker's Made-in-China showroom asks US$15,000 for an LM-M100D Lite listing that it describes with a 200 W laser (prices 116, 117). Costed the same way, by air:

| Price used | All-in, low / expected / high | Change, expected | With the direct-import items, expected |
|---|---|---|---|
| $18,000 (Alibaba, 300 W; `options.csv`) | $37,276 / $49,866 / $75,687 | | $57,896 |
| $15,000 (Made-in-China, 200 W) | $32,481 / $44,501 / $69,385 | -$5,365 | $52,531 |
