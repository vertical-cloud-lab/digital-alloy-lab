# Dec 4 follow-up: tables

Best alloy demonstrated after $100k (and $50k), % of the optimum, mean ± SE over seeds; mean input-caused failures, repeats (an input-caused failure within 0.1 of an earlier one in scaled x) and spend on failed stages per campaign. **Bold**: the strategies added for the Dec 4 question. The other rows are the Nov 26 runs (same seeds, same failure draws).

## Across cells

Best alloy at $100k, % of the optimum, mean ± SE (seeds).

| Strategy | Al κ=1 | Al κ=0 | Cu, hand-written | Cu, physics | Al κ=1, edge | Al κ=1, mislabelled |
|---|---|---|---|---|---|---|
| no failures (reference) | 89.9 ± 2.5 (20) | 76.5 ± 6.9 (16) | 75.2 ± 7.4 (16) | 82.2 ± 5.7 (12) | 89.9 ± 2.5 (20) | 89.9 ± 2.5 (20) |
| drop: all FAILED | 64.5 ± 7.9 (20) | 24.1 ± 4.8 (16) | 55.2 ± 9.5 (16) | 72.3 ± 10.0 (12) | 51.1 ± 7.7 (16) | 64.5 ± 7.9 (20) |
| abandon: all ABANDONED (believer) | 62.5 ± 7.5 (20) | 37.9 ± 8.1 (16) | 44.7 ± 9.7 (16) | 53.8 ± 13.1 (12) | 51.2 ± 8.7 (16) | 62.5 ± 7.5 (20) |
| partial: Ax ≥ 1.2.4 (believer) | 64.7 ± 8.7 (20) | 35.7 ± 7.6 (16) | 49.0 ± 10.3 (16) | 58.5 ± 12.2 (12) | 50.8 ± 8.6 (16) | 64.7 ± 8.7 (20) |
| **partial, joint X_pending** | 79.6 ± 5.1 (20) | 54.7 ± 8.4 (16) | 62.1 ± 8.1 (16) | 87.3 ± 2.5 (12) | 61.3 ± 5.8 (16) |  |
| keep: partial data, nothing pending | 60.8 ± 7.8 (20) | 22.4 ± 5.2 (16) | 65.0 ± 7.3 (16) | 74.2 ± 10.3 (12) | 52.4 ± 8.0 (16) | 60.8 ± 7.8 (20) |
| **pend_node: the Dec 4 lean** | 76.4 ± 6.3 (20) | 55.2 ± 8.3 (16) | 53.2 ± 8.8 (16) | 79.1 ± 7.8 (12) | 59.5 ± 6.2 (16) | 80.5 ± 4.2 (20) |
| impute the worst value seen | 85.6 ± 4.1 (20) | 80.3 ± 6.5 (16) | 60.8 ± 9.2 (16) | 90.1 ± 1.5 (12) | 76.5 ± 5.4 (16) | 82.0 ± 4.1 (20) |
| impute far below the worst (a made-up penalty) | 82.2 ± 3.2 (20) |  | 72.2 ± 4.1 (12) |  |  | 70.7 ± 5.1 (20) |
| viab_x: Ax 1.3 AddExecutionViability | 89.4 ± 2.5 (20) | 57.0 ± 7.5 (16) | 62.9 ± 8.2 (16) | 86.2 ± 2.9 (12) | 77.1 ± 6.2 (16) | 85.3 ± 3.6 (20) |
| viab_node: node-level viability | 89.6 ± 2.3 (20) | 66.5 ± 7.5 (16) | 72.1 ± 5.9 (16) | 82.5 ± 8.0 (12) | 86.0 ± 2.6 (16) | 87.0 ± 2.9 (20) |
| **viab_node, other random numbers (control)** | 85.8 ± 3.2 (20) | 70.3 ± 7.6 (16) |  |  | 77.9 ± 4.0 (16) |  |
| **viab_node + the Dec 4 lists** | 81.6 ± 5.6 (20) | 75.7 ± 7.2 (16) | 71.5 ± 6.6 (16) | 88.0 ± 2.7 (12) | 76.5 ± 5.4 (16) | 84.1 ± 3.4 (20) |
| **viab_node + the lists until it switches on** | 86.4 ± 2.5 (20) | 63.5 ± 8.6 (16) | 72.3 ± 4.1 (16) | 87.8 ± 2.4 (12) | 80.7 ± 5.7 (16) |  |

Input-caused failures per campaign (of them, repeats: within 0.1 of an earlier one in scaled x).

| Strategy | Al κ=1 | Al κ=0 | Cu, hand-written | Cu, physics | Al κ=1, edge | Al κ=1, mislabelled |
|---|---|---|---|---|---|---|
| drop: all FAILED | 22.4 (9.2) | 29.2 (12.5) | 17.9 (8.8) | 14.2 (6.8) | 33.1 (18.2) | 22.4 (9.2) |
| abandon: all ABANDONED (believer) | 21.2 (7.0) | 26.4 (12.2) | 20.7 (12.8) | 22.9 (17.5) | 30.9 (20.1) | 21.2 (7.0) |
| partial: Ax ≥ 1.2.4 (believer) | 20.9 (4.2) | 28.2 (13.4) | 20.3 (13.6) | 19.9 (14.1) | 32.1 (17.2) | 20.9 (4.2) |
| **partial, joint X_pending** | 16.1 (0.5) | 22.5 (0.6) | 16.1 (5.6) | 9.7 (2.3) | 28.2 (1.2) |  |
| keep: partial data, nothing pending | 24.0 (9.2) | 31.5 (14.9) | 30.5 (14.6) | 15.5 (8.0) | 33.1 (17.1) | 24.0 (9.2) |
| **pend_node: the Dec 4 lean** | 15.5 (0.7) | 22.4 (0.4) | 15.8 (5.8) | 10.2 (3.8) | 29.8 (2.1) | 14.2 (0.9) |
| impute the worst value seen | 8.6 (0.0) | 16.1 (0.3) | 9.6 (3.0) | 6.2 (2.0) | 17.3 (0.7) | 8.0 (0.2) |
| impute far below the worst (a made-up penalty) | 8.6 (0.7) |  | 7.6 (2.1) |  |  | 11.1 (1.2) |
| viab_x: Ax 1.3 AddExecutionViability | 9.6 (0.2) | 16.2 (0.5) | 10.1 (3.2) | 7.5 (2.2) | 16.8 (0.7) | 11.1 (0.8) |
| viab_node: node-level viability | 9.0 (0.3) | 17.3 (0.3) | 10.1 (3.4) | 8.7 (2.8) | 17.7 (0.6) | 10.7 (0.7) |
| **viab_node, other random numbers (control)** | 10.2 (0.6) | 18.1 (0.4) |  |  | 17.6 (0.6) |  |
| **viab_node + the Dec 4 lists** | 10.3 (0.1) | 15.7 (0.4) | 9.7 (3.0) | 6.1 (1.6) | 17.6 (0.2) | 12.1 (0.5) |
| **viab_node + the lists until it switches on** | 9.8 (0.1) | 17.1 (0.2) | 7.6 (2.1) | 7.0 (1.8) | 16.4 (0.2) |  |

## Al, κ=1 (`al-k1/mixed`)

| Strategy | n | $100k | $50k | input-caused failures | repeats | spent on failed stages |
|---|---|---|---|---|---|---|
| no failures (reference) | 20 | 89.9 ± 2.5 | 73.8 ± 5.2 | 0.0 | 0.0 | $0k |
| drop: all FAILED | 20 | 64.5 ± 7.9 | 52.9 ± 7.4 | 22.4 | 9.2 | $51k |
| abandon: all ABANDONED (believer) | 20 | 62.5 ± 7.5 | 50.0 ± 8.0 | 21.2 | 7.0 | $39k |
| partial: Ax ≥ 1.2.4 (believer) | 20 | 64.7 ± 8.7 | 49.9 ± 8.4 | 20.9 | 4.2 | $33k |
| **partial, joint X_pending** | 20 | 79.6 ± 5.1 | 62.4 ± 5.6 | 16.1 | 0.5 | $37k |
| keep: partial data, nothing pending | 20 | 60.8 ± 7.8 | 52.7 ± 7.4 | 24.0 | 9.2 | $47k |
| **pend_node: the Dec 4 lean** | 20 | 76.4 ± 6.3 | 65.7 ± 6.2 | 15.5 | 0.7 | $39k |
| impute the worst value seen | 20 | 85.6 ± 4.1 | 71.5 ± 5.9 | 8.6 | 0.0 | $26k |
| impute far below the worst (a made-up penalty) | 20 | 82.2 ± 3.2 | 72.4 ± 4.2 | 8.6 | 0.7 | $27k |
| viab_x: Ax 1.3 AddExecutionViability | 20 | 89.4 ± 2.5 | 64.2 ± 6.5 | 9.6 | 0.2 | $25k |
| viab_node: node-level viability | 20 | 89.6 ± 2.3 | 73.6 ± 4.3 | 9.0 | 0.3 | $25k |
| **viab_node, other random numbers (control)** | 20 | 85.8 ± 3.2 | 68.1 ± 6.3 | 10.2 | 0.6 | $26k |
| **viab_node + the Dec 4 lists** | 20 | 81.6 ± 5.6 | 63.6 ± 7.4 | 10.3 | 0.1 | $27k |
| **viab_node + the lists until it switches on** | 20 | 86.4 ± 2.5 | 63.9 ± 7.2 | 9.8 | 0.1 | $26k |

| Paired comparison (a − b) | n | mean, points | 90 % CI | wins / losses | p | Holm |
|---|---|---|---|---|---|---|
| `pend_node` − `keep`: what the lists add, with no failure model | 20 | +15.6 | +4.8 to +27.4 | 12 / 8 | 0.064 | 0.382 |
| `pend_node` − `viab_node`: the lists instead of a failure model | 20 | -13.2 | -20.4 to -6.4 | 4 / 16 | 0.003 | 0.022 |
| `pend_node` − `impute`: the lists instead of worst-value imputation | 20 | -9.2 | -18.6 to -0.6 | 8 / 12 | 0.165 | 0.737 |
| `pend_node` − `impute_extreme`: the lists instead of a made-up penalty far below the worst | 20 | -5.8 | -15.4 to +3.7 | 9 / 11 | 0.498 | 0.996 |
| `viab_node_pend` − `viab_node`: the lists on top of node-level viability | 20 | -8.0 | -15.3 to -1.7 | 8 / 12 | 0.189 | 0.737 |
| `partial_joint` − `partial`: joint X_pending vs the Nov 26 believer (Ax ≥ 1.2.4) | 20 | +14.9 | +1.9 to +29.0 | 10 / 9 | 0.520 | 0.996 |
| `viab_node_pend3` − `viab_node`: the lists only until the viability model switches on | 20 | -3.2 | -6.9 to +0.2 | 7 / 12 | 0.147 | 0.737 |
| `viab_node_mc` − `viab_node`: control: the same strategy on other random numbers | 20 | -3.8 | -7.1 to -1.0 | 5 / 15 | 0.033 | 0.229 |

## Al, κ=0 (`al-k0/mixed`)

| Strategy | n | $100k | $50k | input-caused failures | repeats | spent on failed stages |
|---|---|---|---|---|---|---|
| no failures (reference) | 16 | 76.5 ± 6.9 | 55.0 ± 7.7 | 0.0 | 0.0 | $0k |
| drop: all FAILED | 16 | 24.1 ± 4.8 | 17.7 ± 5.6 | 29.2 | 12.5 | $72k |
| abandon: all ABANDONED (believer) | 16 | 37.9 ± 8.1 | 30.7 ± 7.0 | 26.4 | 12.2 | $62k |
| partial: Ax ≥ 1.2.4 (believer) | 16 | 35.7 ± 7.6 | 26.9 ± 6.5 | 28.2 | 13.4 | $59k |
| **partial, joint X_pending** | 16 | 54.7 ± 8.4 | 43.9 ± 8.5 | 22.5 | 0.6 | $55k |
| keep: partial data, nothing pending | 16 | 22.4 ± 5.2 | 19.7 ± 5.0 | 31.5 | 14.9 | $73k |
| **pend_node: the Dec 4 lean** | 16 | 55.2 ± 8.3 | 40.2 ± 8.2 | 22.4 | 0.4 | $55k |
| impute the worst value seen | 16 | 80.3 ± 6.5 | 54.7 ± 7.5 | 16.1 | 0.3 | $43k |
| viab_x: Ax 1.3 AddExecutionViability | 16 | 57.0 ± 7.5 | 37.6 ± 6.8 | 16.2 | 0.5 | $40k |
| viab_node: node-level viability | 16 | 66.5 ± 7.5 | 33.4 ± 7.7 | 17.3 | 0.3 | $43k |
| **viab_node, other random numbers (control)** | 16 | 70.3 ± 7.6 | 49.5 ± 7.3 | 18.1 | 0.4 | $45k |
| **viab_node + the Dec 4 lists** | 16 | 75.7 ± 7.2 | 40.5 ± 7.9 | 15.7 | 0.4 | $42k |
| **viab_node + the lists until it switches on** | 16 | 63.5 ± 8.6 | 40.7 ± 6.6 | 17.1 | 0.2 | $42k |

| Paired comparison (a − b) | n | mean, points | 90 % CI | wins / losses | p | Holm |
|---|---|---|---|---|---|---|
| `pend_node` − `keep`: what the lists add, with no failure model | 16 | +32.8 | +18.5 to +46.6 | 13 / 2 | 0.004 | 0.026 |
| `pend_node` − `viab_node`: the lists instead of a failure model | 16 | -11.3 | -24.5 to +2.2 | 5 / 11 | 0.175 | 0.795 |
| `pend_node` − `impute`: the lists instead of worst-value imputation | 16 | -25.2 | -40.5 to -10.1 | 2 / 14 | 0.005 | 0.031 |
| `viab_node_pend` − `viab_node`: the lists on top of node-level viability | 16 | +9.2 | -2.7 to +20.3 | 10 / 6 | 0.193 | 0.795 |
| `partial_joint` − `partial`: joint X_pending vs the Nov 26 believer (Ax ≥ 1.2.4) | 16 | +19.0 | +2.0 to +35.4 | 11 / 5 | 0.159 | 0.795 |
| `viab_node_pend3` − `viab_node`: the lists only until the viability model switches on | 16 | -3.0 | -16.5 to +10.0 | 5 / 9 | 0.594 | 1.000 |
| `viab_node_mc` − `viab_node`: control: the same strategy on other random numbers | 16 | +3.8 | -7.8 to +16.1 | 7 / 9 | 0.860 | 1.000 |

## Cu, hand-written (`cu-toy-k1/mixed`)

| Strategy | n | $100k | $50k | input-caused failures | repeats | spent on failed stages |
|---|---|---|---|---|---|---|
| no failures (reference) | 16 | 75.2 ± 7.4 | 36.2 ± 8.8 | 0.0 | 0.0 | $0k |
| drop: all FAILED | 16 | 55.2 ± 9.5 | 34.4 ± 8.8 | 17.9 | 8.8 | $29k |
| abandon: all ABANDONED (believer) | 16 | 44.7 ± 9.7 | 31.2 ± 8.4 | 20.7 | 12.8 | $34k |
| partial: Ax ≥ 1.2.4 (believer) | 16 | 49.0 ± 10.3 | 27.7 ± 8.5 | 20.3 | 13.6 | $34k |
| **partial, joint X_pending** | 16 | 62.1 ± 8.1 | 37.6 ± 8.3 | 16.1 | 5.6 | $19k |
| keep: partial data, nothing pending | 16 | 65.0 ± 7.3 | 33.4 ± 7.5 | 30.5 | 14.6 | $26k |
| **pend_node: the Dec 4 lean** | 16 | 53.2 ± 8.8 | 26.2 ± 8.2 | 15.8 | 5.8 | $21k |
| impute the worst value seen | 16 | 60.8 ± 9.2 | 36.3 ± 8.4 | 9.6 | 3.0 | $17k |
| impute far below the worst (a made-up penalty) | 12 | 72.2 ± 4.1 | 38.0 ± 9.2 | 7.6 | 2.1 | $14k |
| viab_x: Ax 1.3 AddExecutionViability | 16 | 62.9 ± 8.2 | 30.2 ± 8.7 | 10.1 | 3.2 | $15k |
| viab_node: node-level viability | 16 | 72.1 ± 5.9 | 30.7 ± 7.7 | 10.1 | 3.4 | $16k |
| **viab_node + the Dec 4 lists** | 16 | 71.5 ± 6.6 | 27.2 ± 8.1 | 9.7 | 3.0 | $14k |
| **viab_node + the lists until it switches on** | 16 | 72.3 ± 4.1 | 36.9 ± 7.9 | 7.6 | 2.1 | $13k |

| Paired comparison (a − b) | n | mean, points | 90 % CI | wins / losses | p | Holm |
|---|---|---|---|---|---|---|
| `pend_node` − `keep`: what the lists add, with no failure model | 16 | -11.8 | -27.4 to +4.4 | 4 / 11 | 0.125 | 0.751 |
| `pend_node` − `viab_node`: the lists instead of a failure model | 16 | -18.9 | -33.1 to -5.0 | 4 / 11 | 0.061 | 0.426 |
| `pend_node` − `impute`: the lists instead of worst-value imputation | 16 | -7.6 | -21.3 to +5.1 | 6 / 9 | 0.394 | 1.000 |
| `pend_node` − `impute_extreme`: the lists instead of a made-up penalty far below the worst | 12 | -14.9 | -29.0 to -1.5 | 3 / 9 | 0.129 | 0.751 |
| `viab_node_pend` − `viab_node`: the lists on top of node-level viability | 16 | -0.7 | -9.6 to +8.6 | 5 / 10 | 0.570 | 1.000 |
| `partial_joint` − `partial`: joint X_pending vs the Nov 26 believer (Ax ≥ 1.2.4) | 16 | +13.1 | +2.2 to +25.6 | 8 / 8 | 0.404 | 1.000 |
| `viab_node_pend3` − `viab_node`: the lists only until the viability model switches on | 16 | +0.1 | -9.5 to +10.9 | 6 / 9 | 0.532 | 1.000 |

## Cu, physics (`cu-phys-k1/mixed`)

| Strategy | n | $100k | $50k | input-caused failures | repeats | spent on failed stages |
|---|---|---|---|---|---|---|
| no failures (reference) | 12 | 82.2 ± 5.7 | 50.6 ± 10.7 | 0.0 | 0.0 | $0k |
| drop: all FAILED | 12 | 72.3 ± 10.0 | 50.3 ± 11.6 | 14.2 | 6.8 | $24k |
| abandon: all ABANDONED (believer) | 12 | 53.8 ± 13.1 | 29.0 ± 12.5 | 22.9 | 17.5 | $42k |
| partial: Ax ≥ 1.2.4 (believer) | 12 | 58.5 ± 12.2 | 39.4 ± 13.5 | 19.9 | 14.1 | $35k |
| **partial, joint X_pending** | 12 | 87.3 ± 2.5 | 48.4 ± 11.1 | 9.7 | 2.3 | $17k |
| keep: partial data, nothing pending | 12 | 74.2 ± 10.3 | 56.0 ± 12.3 | 15.5 | 8.0 | $25k |
| **pend_node: the Dec 4 lean** | 12 | 79.1 ± 7.8 | 51.3 ± 11.7 | 10.2 | 3.8 | $17k |
| impute the worst value seen | 12 | 90.1 ± 1.5 | 67.8 ± 5.3 | 6.2 | 2.0 | $12k |
| viab_x: Ax 1.3 AddExecutionViability | 12 | 86.2 ± 2.9 | 61.3 ± 9.4 | 7.5 | 2.2 | $15k |
| viab_node: node-level viability | 12 | 82.5 ± 8.0 | 64.1 ± 9.7 | 8.7 | 2.8 | $15k |
| **viab_node + the Dec 4 lists** | 12 | 88.0 ± 2.7 | 59.4 ± 10.5 | 6.1 | 1.6 | $12k |
| **viab_node + the lists until it switches on** | 12 | 87.8 ± 2.4 | 56.0 ± 9.9 | 7.0 | 1.8 | $13k |

| Paired comparison (a − b) | n | mean, points | 90 % CI | wins / losses | p | Holm |
|---|---|---|---|---|---|---|
| `pend_node` − `keep`: what the lists add, with no failure model | 12 | +5.0 | -12.1 to +23.0 | 8 / 4 | 0.733 | 1.000 |
| `pend_node` − `viab_node`: the lists instead of a failure model | 12 | -3.4 | -19.5 to +12.8 | 4 / 8 | 0.301 | 1.000 |
| `pend_node` − `impute`: the lists instead of worst-value imputation | 12 | -11.0 | -24.7 to -0.9 | 2 / 10 | 0.110 | 0.549 |
| `viab_node_pend` − `viab_node`: the lists on top of node-level viability | 12 | +5.5 | -4.0 to +18.1 | 6 / 6 | 0.910 | 1.000 |
| `partial_joint` − `partial`: joint X_pending vs the Nov 26 believer (Ax ≥ 1.2.4) | 12 | +28.8 | +10.1 to +48.1 | 9 / 3 | 0.052 | 0.313 |
| `viab_node_pend3` − `viab_node`: the lists only until the viability model switches on | 12 | +5.3 | -4.9 to +18.3 | 5 / 6 | 0.898 | 1.000 |

## Al κ=1, boundary at the optimum (edge) (`al-k1/edge`)

| Strategy | n | $100k | $50k | input-caused failures | repeats | spent on failed stages |
|---|---|---|---|---|---|---|
| no failures (reference) | 20 | 89.9 ± 2.5 | 73.8 ± 5.2 | 0.0 | 0.0 | $0k |
| drop: all FAILED | 16 | 51.1 ± 7.7 | 48.0 ± 7.2 | 33.1 | 18.2 | $83k |
| abandon: all ABANDONED (believer) | 16 | 51.2 ± 8.7 | 47.7 ± 8.0 | 30.9 | 20.1 | $77k |
| partial: Ax ≥ 1.2.4 (believer) | 16 | 50.8 ± 8.6 | 42.5 ± 8.4 | 32.1 | 17.2 | $70k |
| **partial, joint X_pending** | 16 | 61.3 ± 5.8 | 55.3 ± 5.9 | 28.2 | 1.2 | $66k |
| keep: partial data, nothing pending | 16 | 52.4 ± 8.0 | 49.0 ± 7.8 | 33.1 | 17.1 | $76k |
| **pend_node: the Dec 4 lean** | 16 | 59.5 ± 6.2 | 55.5 ± 6.5 | 29.8 | 2.1 | $69k |
| impute the worst value seen | 16 | 76.5 ± 5.4 | 60.9 ± 8.2 | 17.3 | 0.7 | $43k |
| viab_x: Ax 1.3 AddExecutionViability | 16 | 77.1 ± 6.2 | 63.7 ± 6.7 | 16.8 | 0.7 | $43k |
| viab_node: node-level viability | 16 | 86.0 ± 2.6 | 57.9 ± 8.0 | 17.7 | 0.6 | $44k |
| **viab_node, other random numbers (control)** | 16 | 77.9 ± 4.0 | 59.1 ± 8.4 | 17.6 | 0.6 | $44k |
| **viab_node + the Dec 4 lists** | 16 | 76.5 ± 5.4 | 63.2 ± 7.3 | 17.6 | 0.2 | $43k |
| **viab_node + the lists until it switches on** | 16 | 80.7 ± 5.7 | 63.6 ± 6.9 | 16.4 | 0.2 | $40k |

| Paired comparison (a − b) | n | mean, points | 90 % CI | wins / losses | p | Holm |
|---|---|---|---|---|---|---|
| `pend_node` − `keep`: what the lists add, with no failure model | 16 | +7.1 | -1.7 to +16.5 | 8 / 5 | 0.422 | 0.747 |
| `pend_node` − `viab_node`: the lists instead of a failure model | 16 | -26.5 | -34.5 to -19.1 | 2 / 14 | <0.001 | 0.001 |
| `pend_node` − `impute`: the lists instead of worst-value imputation | 16 | -17.0 | -27.8 to -6.5 | 4 / 12 | 0.021 | 0.107 |
| `viab_node_pend` − `viab_node`: the lists on top of node-level viability | 16 | -9.5 | -15.1 to -4.4 | 3 / 13 | 0.003 | 0.020 |
| `partial_joint` − `partial`: joint X_pending vs the Nov 26 believer (Ax ≥ 1.2.4) | 16 | +10.6 | -1.1 to +21.8 | 7 / 6 | 0.249 | 0.747 |
| `viab_node_pend3` − `viab_node`: the lists only until the viability model switches on | 16 | -5.4 | -11.9 to +0.8 | 7 / 8 | 0.307 | 0.747 |
| `viab_node_mc` − `viab_node`: control: the same strategy on other random numbers | 16 | -8.1 | -13.7 to -2.1 | 5 / 11 | 0.044 | 0.177 |

## Al κ=1, 30 % mislabelled (`al-k1/mislabel`)

| Strategy | n | $100k | $50k | input-caused failures | repeats | spent on failed stages |
|---|---|---|---|---|---|---|
| no failures (reference) | 20 | 89.9 ± 2.5 | 73.8 ± 5.2 | 0.0 | 0.0 | $0k |
| drop: all FAILED | 20 | 64.5 ± 7.9 | 52.9 ± 7.4 | 22.4 | 9.2 | $51k |
| abandon: all ABANDONED (believer) | 20 | 62.5 ± 7.5 | 50.0 ± 8.0 | 21.2 | 7.0 | $39k |
| partial: Ax ≥ 1.2.4 (believer) | 20 | 64.7 ± 8.7 | 49.9 ± 8.4 | 20.9 | 4.2 | $33k |
| keep: partial data, nothing pending | 20 | 60.8 ± 7.8 | 52.7 ± 7.4 | 24.0 | 9.2 | $47k |
| **pend_node: the Dec 4 lean** | 20 | 80.5 ± 4.2 | 65.3 ± 6.6 | 14.2 | 0.9 | $36k |
| impute the worst value seen | 20 | 82.0 ± 4.1 | 70.9 ± 4.1 | 8.0 | 0.2 | $26k |
| impute far below the worst (a made-up penalty) | 20 | 70.7 ± 5.1 | 61.8 ± 6.2 | 11.1 | 1.2 | $31k |
| viab_x: Ax 1.3 AddExecutionViability | 20 | 85.3 ± 3.6 | 63.3 ± 6.4 | 11.1 | 0.8 | $29k |
| viab_node: node-level viability | 20 | 87.0 ± 2.9 | 69.8 ± 4.6 | 10.7 | 0.7 | $29k |
| **viab_node + the Dec 4 lists** | 20 | 84.1 ± 3.4 | 56.8 ± 7.1 | 12.1 | 0.5 | $31k |

| Paired comparison (a − b) | n | mean, points | 90 % CI | wins / losses | p | Holm |
|---|---|---|---|---|---|---|
| `pend_node` − `keep`: what the lists add, with no failure model | 20 | +19.7 | +10.3 to +29.7 | 15 / 5 | 0.005 | 0.024 |
| `pend_node` − `viab_node`: the lists instead of a failure model | 20 | -6.5 | -14.3 to +0.9 | 9 / 11 | 0.261 | 0.783 |
| `pend_node` − `impute`: the lists instead of worst-value imputation | 20 | -1.5 | -8.1 to +4.9 | 10 / 10 | 0.841 | 1.000 |
| `pend_node` − `impute_extreme`: the lists instead of a made-up penalty far below the worst | 20 | +9.8 | +2.2 to +17.7 | 15 / 5 | 0.040 | 0.160 |
| `viab_node_pend` − `viab_node`: the lists on top of node-level viability | 20 | -2.8 | -8.4 to +3.0 | 9 / 11 | 0.571 | 1.000 |

## Pooled over the four main cells (mixed scenario)

| Paired comparison (a − b) | n | mean, points | 90 % CI | wins / losses | p | Holm |
|---|---|---|---|---|---|---|
| `pend_node` − `keep`: what the lists add, with no failure model | 64 | +11.1 | +3.4 to +18.8 | 37 / 25 | 0.042 | 0.212 |
| `pend_node` − `viab_node`: the lists instead of a failure model | 64 | -12.3 | -18.7 to -6.0 | 17 / 46 | <0.001 | 0.003 |
| `pend_node` − `impute`: the lists instead of worst-value imputation | 64 | -13.1 | -19.2 to -6.5 | 18 / 45 | <0.001 | 0.003 |
| `pend_node` − `impute_extreme`: the lists instead of a made-up penalty far below the worst | 32 | -9.2 | -17.2 to -1.2 | 12 / 20 | 0.115 | 0.460 |
| `viab_node_pend` − `viab_node`: the lists on top of node-level viability | 64 | +0.7 | -4.3 to +5.8 | 29 / 34 | 0.821 | 0.821 |
| `partial_joint` − `partial`: joint X_pending vs the Nov 26 believer (Ax ≥ 1.2.4) | 64 | +18.1 | +10.6 to +26.5 | 38 / 25 | 0.005 | 0.029 |
| `viab_node_pend3` − `viab_node`: the lists only until the viability model switches on | 64 | -0.7 | -5.9 to +4.2 | 23 / 36 | 0.179 | 0.460 |
| `viab_node_mc` − `viab_node`: control: the same strategy on other random numbers | 36 | -0.4 | -6.0 to +5.5 | 12 / 24 | 0.119 | 0.460 |

## Fitted length scales of the print / Mines node

Median over the new runs, in the node's own input units (each input scaled to about [0, 1]); a pending point's bubble reaches about 0.78 of these to half strength and 1.85 to 90 % (`bubble.py`, RBF).

**al-k1/mixed**, node `rho`

| iteration | P | v | f | g | q |
|---|---|---|---|---|---|
| 10 | 0.336 | 0.757 | 0.789 | 0.726 | 0.767 |
| 20 | 0.170 | 0.171 | 0.490 | 0.713 | 0.914 |
| 30 | 0.164 | 0.169 | 0.451 | 0.612 | 0.870 |

**al-k0/mixed**, node `rho`

| iteration | P | v | f | g | q |
|---|---|---|---|---|---|
| 10 | 0.882 | 0.917 | 0.673 | 1.003 | 0.975 |
| 20 | 0.339 | 0.502 | 0.464 | 1.043 | 1.074 |
| 30 | 0.257 | 0.258 | 0.393 | 1.033 | 1.056 |

**cu-toy-k1/mixed**, node `rho_m`

| iteration | P | v | f | g | h | q | ρ_u |
|---|---|---|---|---|---|---|---|
| 10 | 1.169 | 0.646 | 1.079 | 1.049 | 0.749 | 1.106 | 0.720 |
| 20 | 0.196 | 0.274 | 1.163 | 1.558 | 0.748 | 1.239 | 1.006 |
| 30 | 0.182 | 0.223 | 1.315 | 1.749 | 1.147 | 0.994 | 1.247 |

**cu-phys-k1/mixed**, node `rho_m`

| iteration | P | v | f | g | h | q | ρ_u |
|---|---|---|---|---|---|---|---|
| 10 | 0.288 | 0.812 | 1.021 | 0.779 | 0.750 | 1.258 | 0.719 |
| 20 | 0.163 | 0.259 | 1.364 | 0.919 | 0.769 | 1.493 | 0.832 |
| 30 | 0.154 | 0.174 | 1.017 | 1.135 | 0.918 | 1.304 | 1.780 |

## How far apart successive failures land

For each input-caused failure of the print (Al) or Mines session (Cu) after the first: the distance to the nearest earlier one in that node's input space, in the length scales fitted when it was chosen. Inside 0.78 ℓ the pending bubble is above half strength; beyond 1.85 ℓ it has faded to under 10 %.

| Cell | Strategy | failures | median distance (ℓ) | < 0.1 ℓ | < r50 | r50 to r90 | ≥ r90 | reprint of a powder that already failed |
|---|---|---|---|---|---|---|---|---|
| al-k1/mixed | keep | 307 | 0.15 | 41 % | 76 % | 16 % | 8 % | 84 % |
| al-k1/mixed | pend_node | 227 | 1.10 | 3 % | 38 % | 41 % | 21 % | 66 % |
| al-k1/mixed | viab_node | 112 | 1.22 | 5 % | 38 % | 29 % | 32 % | 46 % |
| al-k1/mixed | viab_node_pend | 127 | 0.92 | 1 % | 43 % | 29 % | 28 % | 54 % |
| al-k1/mixed | partial_joint | 216 | 1.04 | 2 % | 37 % | 44 % | 20 % | 60 % |
| al-k1/edge | keep | 448 | 0.12 | 45 % | 91 % | 7 % | 3 % | 93 % |
| al-k1/edge | pend_node | 396 | 0.66 | 2 % | 61 % | 31 % | 8 % | 81 % |
| al-k1/edge | viab_node | 222 | 0.61 | 5 % | 63 % | 27 % | 10 % | 59 % |
| al-k1/edge | viab_node_pend | 221 | 0.75 | 1 % | 52 % | 31 % | 17 % | 57 % |
| al-k1/edge | partial_joint | 383 | 0.68 | 4 % | 60 % | 33 % | 8 % | 79 % |
| cu-toy-k1/mixed | pend_node | 109 | 0.42 | 11 % | 66 % | 25 % | 9 % | 51 % |
| cu-toy-k1/mixed | viab_node_pend | 47 | 0.85 | 11 % | 47 % | 30 % | 23 % | 26 % |
| cu-toy-k1/mixed | partial_joint | 94 | 0.63 | 3 % | 56 % | 33 % | 11 % | 44 % |

## Check: Nov 26 strategies re-run with the edited `policy.py`

| run set | seeds | identical spend curves | max |Δ final best| |
|---|---|---|---|
| al-k1/mixed/keep | 20 | 20 | 0.0 |
| al-k1/mixed/viab_node | 20 | 20 | 0.0 |
| al-k1/edge/viab_node | 16 | 16 | 0.0 |
| al-k1/edge/keep | 16 | 16 | 0.0 |
