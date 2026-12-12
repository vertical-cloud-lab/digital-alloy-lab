# OSH Cut price model for laser-cut parts (issue 391)

Data, all OSH Cut Standard lead, read 2026-12-11 by the flat study (fast-track/quotes/quotes.csv): "set", the line price of each part in the one 45-file cart of the flat set (04:23 UTC; 04:34 at 2 of each), which is how the flat set would be ordered; and "one-part", each part in a cart of its own through the public API (03:34-03:58 UTC), the cart's Standard total with OSH Cut's $2.55 order charge in it. Only parts at quantity 1 are fitted; quantity is a separate factor. Each part's geometry is OSH Cut's own read of the upload (fast-track/quotes/oshcut/<part>.json, get_part_after): thickness and material, the box of the flat outline, the cut length (every contour and hole), pierces, taps, countersinks and bends. Model, in dollars, non-negative least squares weighted by 1/price (so it fits relative error):     price = c0 + c_al (box area x t, in3, aluminum) + c_ss (the same, stainless) + c_cut_t (cut length x t, in2)             + c_cut (cut length, in) + c_pierce pierces + c_tap taps + c_csk countersinks + c_bend bends with its leave-one-out error. The one-part model is then checked against the five one-part carts this study read on Dec 12 (oshcut_more.py, oshcut_cube.py), which it never saw.

| model | parts at qty 1 | c0 ($) | aluminum ($/in3) | stainless ($/in3) | cut x t ($/in2) | cut ($/in) | pierce ($) | tap ($) | countersink ($) | bend ($) | leave-one-out median error | 90th percentile |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| line price in the set cart | 34 | 5.39 | 2.75 | 2.56 | 0.18 | 0.13 | 0.73 | 0.00 | 0.00 | 0.18 | 16.8 % | 41.7 % |
| one-part cart, total | 55 | 10.54 | 3.01 | 5.90 | 0.90 | 0.00 | 0.82 | 1.82 | 1.22 | 8.61 | 11.4 % | 31.3 % |

Quantity: at 2 of each, the set cart's unit price is ×0.787 of the same part at 1 (median of 34 parts, 0.562 to 0.965).
A part in a cart of its own, less the order charge, costs ×1.279 its line in the set cart (median of 34, 0.787 to 2.796). OSH Cut prices a cart as a whole, so a part added to the set's order costs less than it does alone.

## Out of sample: the one-part carts read on Dec 12

| part | qty | OSH Cut Standard | predicted | error |
|---|---:|---:|---:|---:|
| MK-09g-F | 2 | $28.26 | $18.42 | -35 % |
| MK-15d | 1 | $32.92 | $30.99 | -6 % |
| MK-01c-F | 1 | $164.76 | $168.69 | +2 % |
| MK-08f-F | 1 | $13.23 | $15.38 | +16 % |
| MK-12b | 1 | $42.60 | $37.76 | -11 % |
