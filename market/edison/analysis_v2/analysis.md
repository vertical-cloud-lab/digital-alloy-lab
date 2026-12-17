# Edison audit of the final part_volumes.csv

Task `5d726f5e-f3fc-491f-9abd-d2b9fe1dcb7c`, status success.

I recomputed all **36 derived total-row values** and found no mismatch beyond rounding. All **18 included-segment sums** match exactly, and all **133 source-key references** resolve. The remaining differences are in the method text or its stated price rules.

| Part | Method check | Text or stored value | Recomputed, 3 significant figures |
|---|---|---:|---:|
| P3-fuelnozzle | Conventional price, mid / high: printed price ÷ 0.7 | $2,900 / $4,300 | $2,860 / $4,290 |
| P4-pylonbracket | Conventional price, low: $400 × 1.31 | $520 | $524 |
| P4-pylonbracket | Annual benefit in prose | $830,000 | $828,000 |
| P6-horn | Annual benefit in prose | $880,000 | $878,000 |

The P4 and P6 **stored** benefit values agree at three significant figures; their prose uses two. P3’s $700 low printed-price estimate uses the displayed 7.0 hours per tip; carrying the hours at full precision gives $704.

All six faster-qualification totals agree with the stored columns at three significant figures. The equations do not reproduce those totals if read literally using the rounded inputs printed in the prose. The [full audit tables](outputs/part_volume_audit/audit.md) list those differences and the other coarsely rounded supporting figures.

- I kept explicitly stated rounding rules and checked qualification arithmetic both with stored inputs and with the rounded inputs shown in the text.
