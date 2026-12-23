# Part volumes audit

All **36 derived cells** match to the nearest dollar; all **18 segment sums** match exactly; and all **133 source-key references** across **31 rows** resolve. The exceptions are in the method text or its stated price rules.

## Differences tied to a column

| Part | Check | Text / stored | Recomputed to 3 significant figures |
|---|---|---:|---:|
| P3-fuelnozzle | Conventional price, mid / high: printed price ÷ 0.7 | $2,900 / $4,300 | $2,860 / $4,290 |
| P4-pylonbracket | Conventional price, low: $400 × 1.31 | $520 | $524 |
| P4-pylonbracket | Annual benefit in `benefit_method` | $830,000 text; $828,400 stored | $828,000 |
| P6-horn | Annual benefit in `benefit_method` | $880,000 text; $878,400 stored | $878,000 |
| P3-fuelnozzle | Low printed price anchor, if hours are carried at full precision | $700 | $704 |

These differences are consistent with coarser rounding. In particular, the P3 low printed price is exactly $700 if calculated from the explicitly rounded 7.0 hours per tip. The P4 and P6 benefit **columns** agree with their underlying benefit arithmetic at three significant figures; their prose uses only two.

## Faster qualification: literal equations with rounded inputs

All six prose totals agree with their columns at three significant figures when calculated from the unrounded qualification inputs. Multiplying the rounded intermediates shown in the prose gives different totals:

| Part | Using displayed inputs (3 significant figures) | Stated in text |
|---|---:|---:|
| P1-injector | $3,310,000 | $3,330,000 |
| P2-tank | $780,000 | $784,000 |
| P3-fuelnozzle | $5,130,000 | $5,120,000 |
| P4-pylonbracket | $315,000 | $317,000 |
| P5-kickbracket | $8,180,000 | $8,170,000 |
| P6-horn | $167,000 | $164,000 |

Likewise, the displayed qualification cost bounds give geometric means of $8.11M for P3 and $333,000 for P4, versus $8.12M and $332,000 in the prose; the latter match the unrounded source columns.

## Other supporting numbers displayed with fewer than three significant figures

| Part | Supporting expression | In text | Recomputed to 3 significant figures |
|---|---|---:|---:|
| P2-tank | Market spend ÷ number of tanks (range) | $300,000–$1.2M | $307,000–$1.22M |
| P3-fuelnozzle | 2017 engine tips cross-check | 8,500 | 8,490 |
| P3-fuelnozzle | Machine hours per tip | 7.0 | 7.04 |
| P4-pylonbracket | Cheaper printing / annual fuel benefit | $260,000 / $570,000 | $263,000 / $566,000 |
| P6-horn | Smallsats outside megaconstellations | 940 | 938 |
| P6-horn | Annual conversion benefit | $490,000 | $488,000 |
| P1, P2, P3, P4, P6 | Qualification months saved, respectively | 5.0 / 4.1 / 8.2 / 3.6 / 2.0 | 5.03 / 4.13 / 8.17 / 3.63 / 1.96 |
| P4-pylonbracket | Qualification time geometric mean | 9.1 months | 9.06 months |

The qualification months saved above are calculated from the stored bounds; calculating them from the rounded means shown in prose gives 5.04 / 4.12 / 8.16 / 3.64 / 1.96 months, respectively.

## Audit conventions

- I retained stated rounding, such as the nearest 100 units for P3, and whole units for the P2 estimates. I accepted exact rounding ties in either conventional direction.
- I checked the qualification prose with both full-precision column inputs and the rounded inputs printed in the expressions. I did not treat independent market anchors as additional column identities, or verify the cited sources externally.

## Input fingerprints (SHA-256)

- `part_volumes.csv`: `d0d133e61b6168ee5d2b2fd634607d453c4a6ccc00452aa5e0af3583400a7135`
- `sources.csv`: `d9c31686a3bc632a8db43b96ff3c6bf4bef48e1e839a64ea659d464bec83b033`
