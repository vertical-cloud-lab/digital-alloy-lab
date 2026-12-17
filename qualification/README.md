# How each anchor part gets qualified

**Status: draft 1 (2026-12-17, 22:00 UTC).** All six parts are in [`test_matrix.csv`](test_matrix.csv), but the
counts, costs and durations are first-pass estimates. Sourcing of each standard, the specimen counts and the
unit rates is under way in [issue 572](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/572);
rows whose numbers are still placeholders say so in `notes` or `estimate_method`.

Thread 3 of 5 of [DAL issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568). Thread 2
(renders, DAL issue 571) and thread 5 (twin campaigns, byu-vcl issue 579) read `test_matrix.csv` from this branch,
so its file name and columns stay fixed from this push on.

## Files

| File | What it holds |
|---|---|
| [`test_matrix.csv`](test_matrix.csv) | One row per part and test: level, gate, test order, standard, specimen counts (planned, A-basis, B-basis, reduced), cost and days (low, high), BYU or outside, dependencies, estimate method, sources |
| [`schedule.csv`](schedule.csv) | Start and end day of every row in the low and high case, and whether it is on the critical path |
| [`summary.csv`](summary.csv) | Per part: total cost, calendar time to approval, rows BYU can run, the critical path |
| [`rates.csv`](rates.csv) | The unit rates behind the "count x rate" cost estimates |
| [`sources.csv`](sources.csv) | Source keys used in the `source` column, with titles and links |
| [`build_matrix.py`](build_matrix.py) | Writes the three CSVs above it in this list; edit rows here, not in the CSV |
| [`plan.py`](plan.py) | Forward-pass schedule, critical path, totals and the figures |
| [`figures/`](figures/) | One Gantt chart per part and an overview |
| [`edison/`](edison/) | The one Edison literature query on specimen counts and costs (task id now; answer and trajectory when fetched) |

## Columns of `test_matrix.csv`

| Column | Meaning |
|---|---|
| `part_id` | `P1-injector` ... `P6-horn`, the IDs all five threads use |
| `row_id` | `P1-M02` and so on: M material, P process, T part |
| `level` | `material`, `process` or `part` |
| `kind` | `test`, `inspection`, `build`, `process`, `analysis` or `review` |
| `gate` | Qualification gate the row feeds: G1 feedstock accepted, G2 process locked, G3 design values, G4 part qualified, G5 approved for flight or service |
| `sequence` | Order in which the qualification unit sees its part-level tests (1 = first); blank for coupon work. Thread 2's test-sequence animations follow this |
| `test`, `standard` | What is done, and the test method and the requirement document that calls for it |
| `specimens`, `specimens_unit` | Count on the planned route (specimens, builds, units, campaigns) |
| `specimens_a_basis`, `specimens_b_basis`, `specimens_reduced` | Counts for a full A-basis or B-basis program, and for the reduced route (equivalence or point design). Fatigue rows hold ASTM E739 replication levels instead; `n/a` where it does not apply |
| `route` | Which route the planned count follows (B-basis, point design, protoflight, acceptance ...) |
| `cost_low_usd`, `cost_high_usd` | 2026 US dollars for the planned route |
| `days_low`, `days_high` | Calendar days for the step, queue included |
| `byu_or_outside` | `BYU`, `outside`, or `BYU+outside` (BYU can run it for development, an accredited lab for the record) |
| `lab` | The BYU instrument or the kind of outside lab |
| `depends_on` | Row IDs that must finish first (drives the schedule) |
| `estimate_method` | How the cost and days were set; every estimate says "estimate" |
| `source` | Keys into `sources.csv` |
| `notes` | Anything else, including the reduced route and open questions |

## Totals (draft 1, estimates)

Calendar time is the critical path of the forward-pass schedule with unlimited lab capacity; cost is the sum of
all rows. Low uses every row's low cost and duration, high every row's high.

| Part | Calendar time (days) | Cost | Rows BYU / BYU+outside / outside |
|---|---|---|---|
| `P1-injector` | 227-641 | $0.8M-$4.2M | 2 / 8 / 16 |
| `P2-tank` | 181-550 | $0.26M-$1.2M | 1 / 7 / 15 |
| `P3-fuelnozzle` | 365-1,060 | $2.7M-$24M | 0 / 6 / 17 |
| `P4-pylonbracket` | 157-481 | $0.13M-$0.85M | 0 / 8 / 9 |
| `P5-kickbracket` | 492-2,601 (in-service evaluation dominates) | $0.06M-$0.37M | 0 / 7 / 6 |
| `P6-horn` | 75-292 | $0.05M-$0.23M | 7 / 4 / 6 |

![overview](figures/overview.png)

## Gantt charts

![P1](figures/gantt_P1-injector.png)
![P2](figures/gantt_P2-tank.png)
![P3](figures/gantt_P3-fuelnozzle.png)
![P4](figures/gantt_P4-pylonbracket.png)
![P5](figures/gantt_P5-kickbracket.png)
![P6](figures/gantt_P6-horn.png)

## Still to do in this thread

- Verify each standard's current revision and the clauses that set the tests (NASA-STD-6030/6033, AC 33.15-3,
  EASA CM-S-008, EZ-SB-19-01, AFSPCMAN 91-710 and its successor, AIAA S-080, GEVS, ECSS-Q-ST-70-80C).
- Replace the specimen-count conventions with sourced numbers (MMPDS ch. 9 and its AM rules, NASA-STD-6030 MPS
  and PCRD, SDL's coupon program).
- Source the unit rates in `rates.csv`, especially hot fire, rigs and engine tests, which are placeholders.
- Per-part narrative: governing standards, route, what BYU can run, the critical path.
