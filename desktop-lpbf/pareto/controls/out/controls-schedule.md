# Controls and circuits against the fast-track schedule (written by schedule.py)

## Each bundle in one line (expected case, 2 people)

| Bundle | Gate | Cost: low / exp / high | Without the safety run's parts | BYU hours | Cabinet ready for FT-0 / all | First coupons: parts limit -> same crew |
|---|---|---|---|---|---|---|
| as drawn, base Dell PC | pass | $7,181 / $9,010 / $12,278 | $4,416 | 109.3 (66.5-184.4) | 2027-01-05 / 2027-01-05 | 2027-01-27 -> 2027-01-27 |
| as drawn, the Dell that ships this week | pass | $8,653 / $10,482 / $13,750 | $5,888 | 109.3 (66.5-184.4) | 2027-01-05 / 2027-01-05 | 2027-01-21 -> 2027-01-21 |
| as drawn, lab spare PC, borrowed circuits | pass | $5,371 / $6,000 / $7,318 | $3,406 | 111.3 (68.5-186.4) | 2027-01-05 / 2027-01-05 | 2027-01-14 -> 2027-01-15 |
| premade cables, lab PC, borrowed circuits | pass | $5,687 / $6,435 / $7,823 | $3,842 | 104.0 (64.1-174.9) | 2027-01-05 / 2027-01-05 | 2027-01-14 -> 2027-01-15 |
| as drawn, staged build, lab PC, borrowed circuits | pass | $5,371 / $6,000 / $7,318 | $3,406 | 111.3 (68.5-186.4) | 2026-12-29 / 2027-01-05 | 2027-01-12 -> 2027-01-15 |
| staged build, the safety run's Dold relay and IDEM switches, lab PC, borrowed circuits | pass | $5,162 / $5,768 / $7,078 | $3,406 | 111.5 (68.6-186.7) | 2026-12-29 / 2027-01-05 | 2027-01-12 -> 2027-01-15 |
| as drawn, staged build, fast Dell, new cabinet circuit | pass | $8,653 / $10,482 / $13,750 | $5,888 | 109.3 (66.5-184.4) | 2026-12-29 / 2027-01-05 | 2027-01-21 -> 2027-01-21 |
| CLICK I/O, lab PC, borrowed circuits | pass | $5,652 / $6,256 / $7,609 | $3,662 | 125.1 (78.0-208.1) | 2027-01-07 / 2027-01-07 | 2027-01-19 -> 2027-01-19 |
| UL 508A panel shop, lab PC, borrowed circuits | pass | $5,855 / $8,595 / $12,915 | $7,266 | 84.1 (48.0-142.7) | 2027-01-26 / 2027-01-26 | 2027-02-04 -> 2027-02-04 |
| as drawn, lab PC, 1PA-3,5 at 208 V (no new circuit) | pass | $5,671 / $6,600 / $8,518 | $4,006 | 111.3 (68.5-186.4) | 2027-01-05 / 2027-01-05 | 2027-01-14 -> 2027-01-15 |

Cost: the bundle's rows in options.csv (circuits, PC, panel parts, I/O, safety relay and station, switches, O2 analyzers, box pressure, cord and lockouts), at each row's low, expected and high. The laser, the scan head and the safety run's own items are not in it. 'Without the safety run's parts' drops the rows whose parts the safety run's options.csv prices too (G9SE and station, D4NS, OX-6, the trace analyzer, a new circuit), for adding to that run's total. BYU hours: hours.py's total for all subsystems, plus the circuit and supply rows' own hours (estimates).

## A dedicated cabinet crew (as drawn, staged build, lab PC, borrowed circuits, expected hours)

| Panel parts | Cabinet crew | Parts in | Cabinet ready for FT-0 / all | First coupons (goal Jan 8, threshold Feb 1) |
|---|---:|---|---|---|
| expected lead | 2 people | 2026-12-21 | 2026-12-29 / 2027-01-05 | 2027-01-12 |
| expected lead | 3 people | 2026-12-21 | 2026-12-28 / 2026-12-30 | 2027-01-08 |
| expected lead | 4 people | 2026-12-21 | 2026-12-23 / 2026-12-29 | 2027-01-07 |
| expedited panel parts | 2 people | 2026-12-18 | 2026-12-28 / 2027-01-04 | 2027-01-11 |
| expedited panel parts | 3 people | 2026-12-18 | 2026-12-23 / 2026-12-29 | 2027-01-07 |
| expedited panel parts | 4 people | 2026-12-18 | 2026-12-23 / 2026-12-28 | 2027-01-07 |

The crew is beside the schedule's own two people (the parts-limit knock-on). Expedited: the panel parts at their low lead in options.csv (2-day shipping, estimate). Crowding in one cabinet is not modeled; with three or four people the back panel, the door and the cables are built on the bench in parallel (estimate).

## Details

Orders out 2026-12-14; working days skip weekends and 2026-12-24, 2026-12-25, 2026-12-31, 2027-01-01, 2027-01-18 (flat/schedule_flat.py). Need-by dates are the starts of the schedule's tasks (expected case, its own 2 people). BYU hours exclude the safety chain and the supervisor bring-up, which the schedule already carries; 6 productive hours a person a day (estimate). Slack is calendar days: negative = late.

| Bundle | Circuits | Case | Crew | Circuits ready | PC ready | Panel parts in / last plug-in part | Cabinet hours | Cabinet ready for FT-0 / all | Slack: S1 (laser, card, PC) | Slack: FT-0 heat | Slack: FT-1 re-commission | First coupons: schedule -> parts limit -> same crew |
|---|---|---|---:|---|---|---|---:|---|---:|---:|---:|---|
| as drawn, base Dell PC | EL-CIRC-A-PC | low | 1p | laser Dec 18, cabinet Dec 28 | 2027-01-11 | 2026-12-18 / 2026-12-19 | 49.8 | 2027-01-06 / 2027-01-06 | -21 | -15 | -9 | 2027-01-06 -> 2027-01-22 -> 2027-01-22 |
| as drawn, base Dell PC | EL-CIRC-A-PC | low | 2p | laser Dec 18, cabinet Dec 28 | 2027-01-11 | 2026-12-18 / 2026-12-19 | 49.8 | 2026-12-29 / 2026-12-29 | -21 | -7 | -1 | 2027-01-06 -> 2027-01-22 -> 2027-01-22 |
| as drawn, base Dell PC | EL-CIRC-A-PC | exp | 1p | laser Dec 21, cabinet Jan 11 | 2027-01-14 | 2026-12-21 / 2026-12-22 | 82.2 | 2027-01-14 / 2027-01-14 | -24 | -23 | -17 | 2027-01-06 -> 2027-01-27 -> 2027-01-27 |
| as drawn, base Dell PC | EL-CIRC-A-PC | exp | 2p | laser Dec 21, cabinet Jan 11 | 2027-01-14 | 2026-12-21 / 2026-12-22 | 82.2 | 2027-01-05 / 2027-01-05 | -24 | -20 | -14 | 2027-01-06 -> 2027-01-27 -> 2027-01-27 |
| as drawn, base Dell PC | EL-CIRC-A-PC | high | 1p | laser Dec 28, cabinet Feb 08 | 2027-01-21 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-02-03 / 2027-02-03 | -31 | -48 | -42 | 2027-01-06 -> 2027-02-17 -> 2027-02-17 |
| as drawn, base Dell PC | EL-CIRC-A-PC | high | 2p | laser Dec 28, cabinet Feb 08 | 2027-01-21 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-01-15 / 2027-01-15 | -31 | -48 | -42 | 2027-01-06 -> 2027-02-17 -> 2027-02-17 |
| as drawn, the Dell that ships this week | EL-CIRC-A-PC | low | 1p | laser Dec 18, cabinet Dec 28 | 2026-12-19 | 2026-12-18 / 2026-12-19 | 49.8 | 2027-01-06 / 2027-01-06 | +2 | -15 | -9 | 2027-01-06 -> 2027-01-15 -> 2027-01-20 |
| as drawn, the Dell that ships this week | EL-CIRC-A-PC | low | 2p | laser Dec 18, cabinet Dec 28 | 2026-12-19 | 2026-12-18 / 2026-12-19 | 49.8 | 2026-12-29 / 2026-12-29 | +2 | -7 | -1 | 2027-01-06 -> 2027-01-11 -> 2027-01-13 |
| as drawn, the Dell that ships this week | EL-CIRC-A-PC | exp | 1p | laser Dec 21, cabinet Jan 11 | 2026-12-19 | 2026-12-21 / 2026-12-22 | 82.2 | 2027-01-14 / 2027-01-14 | +0 | -23 | -17 | 2027-01-06 -> 2027-01-26 -> 2027-01-27 |
| as drawn, the Dell that ships this week | EL-CIRC-A-PC | exp | 2p | laser Dec 21, cabinet Jan 11 | 2026-12-19 | 2026-12-21 / 2026-12-22 | 82.2 | 2027-01-05 / 2027-01-05 | +0 | -20 | -14 | 2027-01-06 -> 2027-01-21 -> 2027-01-21 |
| as drawn, the Dell that ships this week | EL-CIRC-A-PC | high | 1p | laser Dec 28, cabinet Feb 08 | 2026-12-24 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-02-03 / 2027-02-03 | -7 | -48 | -42 | 2027-01-06 -> 2027-02-17 -> 2027-02-17 |
| as drawn, the Dell that ships this week | EL-CIRC-A-PC | high | 2p | laser Dec 28, cabinet Feb 08 | 2026-12-24 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-01-15 / 2027-01-15 | -7 | -48 | -42 | 2027-01-06 -> 2027-02-17 -> 2027-02-17 |
| as drawn, lab spare PC, borrowed circuits | EL-CIRC-BORROW | low | 1p | laser Dec 18, cabinet Dec 18 | 2026-12-14 | 2026-12-18 / 2026-12-19 | 49.8 | 2027-01-06 / 2027-01-06 | +3 | -15 | -9 | 2027-01-06 -> 2027-01-15 -> 2027-01-20 |
| as drawn, lab spare PC, borrowed circuits | EL-CIRC-BORROW | low | 2p | laser Dec 18, cabinet Dec 18 | 2026-12-14 | 2026-12-18 / 2026-12-19 | 49.8 | 2026-12-29 / 2026-12-29 | +3 | -7 | -1 | 2027-01-06 -> 2027-01-11 -> 2027-01-13 |
| as drawn, lab spare PC, borrowed circuits | EL-CIRC-BORROW | exp | 1p | laser Dec 21, cabinet Dec 21 | 2026-12-15 | 2026-12-21 / 2026-12-22 | 82.2 | 2027-01-14 / 2027-01-14 | +0 | -23 | -17 | 2027-01-06 -> 2027-01-26 -> 2027-01-27 |
| as drawn, lab spare PC, borrowed circuits | EL-CIRC-BORROW | exp | 2p | laser Dec 21, cabinet Dec 21 | 2026-12-15 | 2026-12-21 / 2026-12-22 | 82.2 | 2027-01-05 / 2027-01-05 | +0 | -14 | -8 | 2027-01-06 -> 2027-01-14 -> 2027-01-15 |
| as drawn, lab spare PC, borrowed circuits | EL-CIRC-BORROW | high | 1p | laser Dec 28, cabinet Dec 28 | 2026-12-17 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-02-03 / 2027-02-03 | -7 | -43 | -37 | 2027-01-06 -> 2027-02-12 -> 2027-02-12 |
| as drawn, lab spare PC, borrowed circuits | EL-CIRC-BORROW | high | 2p | laser Dec 28, cabinet Dec 28 | 2026-12-17 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-01-15 / 2027-01-15 | -7 | -24 | -18 | 2027-01-06 -> 2027-01-27 -> 2027-01-27 |
| premade cables, lab PC, borrowed circuits | EL-CIRC-BORROW | low | 1p | laser Dec 18, cabinet Dec 18 | 2026-12-14 | 2026-12-18 / 2026-12-19 | 46.8 | 2027-01-05 / 2027-01-05 | +3 | -14 | -8 | 2027-01-06 -> 2027-01-14 -> 2027-01-19 |
| premade cables, lab PC, borrowed circuits | EL-CIRC-BORROW | low | 2p | laser Dec 18, cabinet Dec 18 | 2026-12-14 | 2026-12-18 / 2026-12-19 | 46.8 | 2026-12-28 / 2026-12-28 | +3 | -6 | +0 | 2027-01-06 -> 2027-01-08 -> 2027-01-12 |
| premade cables, lab PC, borrowed circuits | EL-CIRC-BORROW | exp | 1p | laser Dec 21, cabinet Dec 21 | 2026-12-15 | 2026-12-21 / 2026-12-22 | 77.3 | 2027-01-13 / 2027-01-13 | +0 | -22 | -16 | 2027-01-06 -> 2027-01-25 -> 2027-01-26 |
| premade cables, lab PC, borrowed circuits | EL-CIRC-BORROW | exp | 2p | laser Dec 21, cabinet Dec 21 | 2026-12-15 | 2026-12-21 / 2026-12-22 | 77.3 | 2027-01-05 / 2027-01-05 | +0 | -14 | -8 | 2027-01-06 -> 2027-01-14 -> 2027-01-15 |
| premade cables, lab PC, borrowed circuits | EL-CIRC-BORROW | high | 1p | laser Dec 28, cabinet Dec 28 | 2026-12-17 | 2026-12-28 / 2026-12-28 | 130.9 | 2027-02-01 / 2027-02-01 | -7 | -41 | -35 | 2027-01-06 -> 2027-02-10 -> 2027-02-10 |
| premade cables, lab PC, borrowed circuits | EL-CIRC-BORROW | high | 2p | laser Dec 28, cabinet Dec 28 | 2026-12-17 | 2026-12-28 / 2026-12-28 | 130.9 | 2027-01-14 / 2027-01-14 | -7 | -23 | -17 | 2027-01-06 -> 2027-01-26 -> 2027-01-26 |
| as drawn, staged build, lab PC, borrowed circuits | EL-CIRC-BORROW | low | 1p | laser Dec 18, cabinet Dec 18 | 2026-12-14 | 2026-12-18 / 2026-12-19 | 49.8 | 2026-12-29 / 2027-01-06 | +3 | -7 | -9 | 2027-01-06 -> 2027-01-13 -> 2027-01-20 |
| as drawn, staged build, lab PC, borrowed circuits | EL-CIRC-BORROW | low | 2p | laser Dec 18, cabinet Dec 18 | 2026-12-14 | 2026-12-18 / 2026-12-19 | 49.8 | 2026-12-23 / 2026-12-29 | +3 | -1 | -1 | 2027-01-06 -> 2027-01-07 -> 2027-01-13 |
| as drawn, staged build, lab PC, borrowed circuits | EL-CIRC-BORROW | exp | 1p | laser Dec 21, cabinet Dec 21 | 2026-12-15 | 2026-12-21 / 2026-12-22 | 82.2 | 2027-01-05 / 2027-01-14 | +0 | -14 | -17 | 2027-01-06 -> 2027-01-22 -> 2027-01-27 |
| as drawn, staged build, lab PC, borrowed circuits | EL-CIRC-BORROW | exp | 2p | laser Dec 21, cabinet Dec 21 | 2026-12-15 | 2026-12-21 / 2026-12-22 | 82.2 | 2026-12-29 / 2027-01-05 | +0 | -7 | -8 | 2027-01-06 -> 2027-01-12 -> 2027-01-15 |
| as drawn, staged build, lab PC, borrowed circuits | EL-CIRC-BORROW | high | 1p | laser Dec 28, cabinet Dec 28 | 2026-12-17 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-01-14 / 2027-02-03 | -7 | -23 | -37 | 2027-01-06 -> 2027-02-10 -> 2027-02-10 |
| as drawn, staged build, lab PC, borrowed circuits | EL-CIRC-BORROW | high | 2p | laser Dec 28, cabinet Dec 28 | 2026-12-17 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-01-07 / 2027-01-15 | -7 | -16 | -18 | 2027-01-06 -> 2027-01-25 -> 2027-01-25 |
| staged build, the safety run's Dold relay and IDEM switches, lab PC, borrowed circuits | EL-CIRC-BORROW | low | 1p | laser Dec 18, cabinet Dec 18 | 2026-12-14 | 2026-12-18 / 2026-12-19 | 49.8 | 2026-12-29 / 2027-01-06 | +3 | -7 | -9 | 2027-01-06 -> 2027-01-13 -> 2027-01-20 |
| staged build, the safety run's Dold relay and IDEM switches, lab PC, borrowed circuits | EL-CIRC-BORROW | low | 2p | laser Dec 18, cabinet Dec 18 | 2026-12-14 | 2026-12-18 / 2026-12-19 | 49.8 | 2026-12-23 / 2026-12-29 | +3 | -1 | -1 | 2027-01-06 -> 2027-01-07 -> 2027-01-13 |
| staged build, the safety run's Dold relay and IDEM switches, lab PC, borrowed circuits | EL-CIRC-BORROW | exp | 1p | laser Dec 21, cabinet Dec 21 | 2026-12-15 | 2026-12-21 / 2026-12-22 | 82.2 | 2027-01-05 / 2027-01-14 | +0 | -14 | -17 | 2027-01-06 -> 2027-01-22 -> 2027-01-27 |
| staged build, the safety run's Dold relay and IDEM switches, lab PC, borrowed circuits | EL-CIRC-BORROW | exp | 2p | laser Dec 21, cabinet Dec 21 | 2026-12-15 | 2026-12-21 / 2026-12-22 | 82.2 | 2026-12-29 / 2027-01-05 | +0 | -7 | -8 | 2027-01-06 -> 2027-01-12 -> 2027-01-15 |
| staged build, the safety run's Dold relay and IDEM switches, lab PC, borrowed circuits | EL-CIRC-BORROW | high | 1p | laser Dec 28, cabinet Dec 28 | 2026-12-17 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-01-14 / 2027-02-03 | -7 | -23 | -37 | 2027-01-06 -> 2027-02-10 -> 2027-02-10 |
| staged build, the safety run's Dold relay and IDEM switches, lab PC, borrowed circuits | EL-CIRC-BORROW | high | 2p | laser Dec 28, cabinet Dec 28 | 2026-12-17 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-01-07 / 2027-01-15 | -7 | -16 | -18 | 2027-01-06 -> 2027-01-25 -> 2027-01-25 |
| as drawn, staged build, fast Dell, new cabinet circuit | EL-CIRC-A-PC | low | 1p | laser Dec 18, cabinet Dec 28 | 2026-12-19 | 2026-12-18 / 2026-12-19 | 49.8 | 2026-12-29 / 2027-01-06 | +2 | -7 | -9 | 2027-01-06 -> 2027-01-13 -> 2027-01-20 |
| as drawn, staged build, fast Dell, new cabinet circuit | EL-CIRC-A-PC | low | 2p | laser Dec 18, cabinet Dec 28 | 2026-12-19 | 2026-12-18 / 2026-12-19 | 49.8 | 2026-12-23 / 2026-12-29 | +2 | -6 | -1 | 2027-01-06 -> 2027-01-08 -> 2027-01-13 |
| as drawn, staged build, fast Dell, new cabinet circuit | EL-CIRC-A-PC | exp | 1p | laser Dec 21, cabinet Jan 11 | 2026-12-19 | 2026-12-21 / 2026-12-22 | 82.2 | 2027-01-05 / 2027-01-14 | +0 | -20 | -17 | 2027-01-06 -> 2027-01-22 -> 2027-01-27 |
| as drawn, staged build, fast Dell, new cabinet circuit | EL-CIRC-A-PC | exp | 2p | laser Dec 21, cabinet Jan 11 | 2026-12-19 | 2026-12-21 / 2026-12-22 | 82.2 | 2026-12-29 / 2027-01-05 | +0 | -20 | -14 | 2027-01-06 -> 2027-01-21 -> 2027-01-21 |
| as drawn, staged build, fast Dell, new cabinet circuit | EL-CIRC-A-PC | high | 1p | laser Dec 28, cabinet Feb 08 | 2026-12-24 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-01-14 / 2027-02-03 | -7 | -48 | -42 | 2027-01-06 -> 2027-02-17 -> 2027-02-17 |
| as drawn, staged build, fast Dell, new cabinet circuit | EL-CIRC-A-PC | high | 2p | laser Dec 28, cabinet Feb 08 | 2026-12-24 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-01-07 / 2027-01-15 | -7 | -48 | -42 | 2027-01-06 -> 2027-02-17 -> 2027-02-17 |
| CLICK I/O, lab PC, borrowed circuits | EL-CIRC-BORROW | low | 1p | laser Dec 18, cabinet Dec 18 | 2026-12-14 | 2026-12-17 / 2026-12-19 | 59.3 | 2027-01-06 / 2027-01-06 | +3 | -15 | -9 | 2027-01-06 -> 2027-01-15 -> 2027-01-21 |
| CLICK I/O, lab PC, borrowed circuits | EL-CIRC-BORROW | low | 2p | laser Dec 18, cabinet Dec 18 | 2026-12-14 | 2026-12-17 / 2026-12-19 | 59.3 | 2026-12-28 / 2026-12-28 | +3 | -6 | +0 | 2027-01-06 -> 2027-01-08 -> 2027-01-13 |
| CLICK I/O, lab PC, borrowed circuits | EL-CIRC-BORROW | exp | 1p | laser Dec 21, cabinet Dec 21 | 2026-12-15 | 2026-12-22 / 2026-12-22 | 96.0 | 2027-01-20 / 2027-01-20 | +0 | -29 | -23 | 2027-01-06 -> 2027-01-29 -> 2027-01-29 |
| CLICK I/O, lab PC, borrowed circuits | EL-CIRC-BORROW | exp | 2p | laser Dec 21, cabinet Dec 21 | 2026-12-15 | 2026-12-22 / 2026-12-22 | 96.0 | 2027-01-07 / 2027-01-07 | +0 | -16 | -10 | 2027-01-06 -> 2027-01-19 -> 2027-01-19 |
| CLICK I/O, lab PC, borrowed circuits | EL-CIRC-BORROW | high | 1p | laser Dec 28, cabinet Dec 28 | 2026-12-17 | 2026-12-28 / 2026-12-28 | 160.3 | 2027-02-08 / 2027-02-08 | -7 | -48 | -42 | 2027-01-06 -> 2027-02-17 -> 2027-02-17 |
| CLICK I/O, lab PC, borrowed circuits | EL-CIRC-BORROW | high | 2p | laser Dec 28, cabinet Dec 28 | 2026-12-17 | 2026-12-28 / 2026-12-28 | 160.3 | 2027-01-20 / 2027-01-20 | -7 | -29 | -23 | 2027-01-06 -> 2027-01-29 -> 2027-01-29 |
| UL 508A panel shop, lab PC, borrowed circuits | EL-CIRC-BORROW | low | 1p | laser Dec 18, cabinet Dec 18 | 2026-12-14 | 2027-01-04 / 2026-12-19 | 34.2 | 2027-01-12 / 2027-01-12 | +3 | -21 | -15 | 2027-01-06 -> 2027-01-22 -> 2027-01-22 |
| UL 508A panel shop, lab PC, borrowed circuits | EL-CIRC-BORROW | low | 2p | laser Dec 18, cabinet Dec 18 | 2026-12-14 | 2027-01-04 / 2026-12-19 | 34.2 | 2027-01-07 / 2027-01-07 | +3 | -16 | -10 | 2027-01-06 -> 2027-01-19 -> 2027-01-19 |
| UL 508A panel shop, lab PC, borrowed circuits | EL-CIRC-BORROW | exp | 1p | laser Dec 21, cabinet Dec 21 | 2026-12-15 | 2027-01-15 / 2026-12-22 | 61.2 | 2027-02-02 / 2027-02-02 | +0 | -42 | -36 | 2027-01-06 -> 2027-02-11 -> 2027-02-11 |
| UL 508A panel shop, lab PC, borrowed circuits | EL-CIRC-BORROW | exp | 2p | laser Dec 21, cabinet Dec 21 | 2026-12-15 | 2027-01-15 / 2026-12-22 | 61.2 | 2027-01-26 / 2027-01-26 | +0 | -35 | -29 | 2027-01-06 -> 2027-02-04 -> 2027-02-04 |
| UL 508A panel shop, lab PC, borrowed circuits | EL-CIRC-BORROW | high | 1p | laser Dec 28, cabinet Dec 28 | 2026-12-17 | 2027-01-28 / 2026-12-28 | 103.8 | 2027-02-23 / 2027-02-23 | -7 | -63 | -57 | 2027-01-06 -> 2027-03-04 -> 2027-03-04 |
| UL 508A panel shop, lab PC, borrowed circuits | EL-CIRC-BORROW | high | 2p | laser Dec 28, cabinet Dec 28 | 2026-12-17 | 2027-01-28 / 2026-12-28 | 103.8 | 2027-02-10 / 2027-02-10 | -7 | -50 | -44 | 2027-01-06 -> 2027-02-19 -> 2027-02-19 |
| as drawn, lab PC, 1PA-3,5 at 208 V (no new circuit) | EL-CIRC-C | low | 1p | laser Dec 21, cabinet Dec 18 | 2026-12-14 | 2026-12-18 / 2026-12-19 | 49.8 | 2027-01-06 / 2027-01-06 | +0 | -15 | -9 | 2027-01-06 -> 2027-01-15 -> 2027-01-20 |
| as drawn, lab PC, 1PA-3,5 at 208 V (no new circuit) | EL-CIRC-C | low | 2p | laser Dec 21, cabinet Dec 18 | 2026-12-14 | 2026-12-18 / 2026-12-19 | 49.8 | 2026-12-29 / 2026-12-29 | +0 | -7 | -1 | 2027-01-06 -> 2027-01-11 -> 2027-01-13 |
| as drawn, lab PC, 1PA-3,5 at 208 V (no new circuit) | EL-CIRC-C | exp | 1p | laser Dec 28, cabinet Dec 21 | 2026-12-15 | 2026-12-21 / 2026-12-22 | 82.2 | 2027-01-14 / 2027-01-14 | -7 | -23 | -17 | 2027-01-06 -> 2027-01-26 -> 2027-01-27 |
| as drawn, lab PC, 1PA-3,5 at 208 V (no new circuit) | EL-CIRC-C | exp | 2p | laser Dec 28, cabinet Dec 21 | 2026-12-15 | 2026-12-21 / 2026-12-22 | 82.2 | 2027-01-05 / 2027-01-05 | -7 | -14 | -8 | 2027-01-06 -> 2027-01-14 -> 2027-01-15 |
| as drawn, lab PC, 1PA-3,5 at 208 V (no new circuit) | EL-CIRC-C | high | 1p | laser Jan 11, cabinet Dec 28 | 2026-12-17 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-02-03 / 2027-02-03 | -21 | -43 | -37 | 2027-01-06 -> 2027-02-12 -> 2027-02-12 |
| as drawn, lab PC, 1PA-3,5 at 208 V (no new circuit) | EL-CIRC-C | high | 2p | laser Jan 11, cabinet Dec 28 | 2026-12-17 | 2026-12-28 / 2026-12-28 | 138.6 | 2027-01-15 / 2027-01-15 | -21 | -24 | -18 | 2027-01-06 -> 2027-01-27 -> 2027-01-27 |

Each bundle as one design through the safety gate (1.8, origin/claude/pareto-safety-20261212:desktop-lpbf/pareto/safety/gate.py at fc69da62): its rows' changes merged onto gate.baseline(), checked over every area.

| Bundle | Gate | Failed rules | Rows merged |
|---|---|---|---|
| as drawn, base Dell PC | pass | - | EL-CIRC-A-PC, CTL-PANEL-DIY, CTL-SAFE-G9SE, CTL-ILK-D4NS, CTL-O2-TRACE-AO3000-USED, CTL-IO-*, CTL-O2-ROOM-OX6 |
| as drawn, the Dell that ships this week | pass | - | EL-CIRC-A-PC, CTL-PANEL-DIY, CTL-SAFE-G9SE, CTL-ILK-D4NS, CTL-O2-TRACE-AO3000-USED, CTL-IO-*, CTL-O2-ROOM-OX6 |
| as drawn, lab spare PC, borrowed circuits | pass | - | EL-CIRC-BORROW, CTL-PANEL-DIY, CTL-SAFE-G9SE, CTL-ILK-D4NS, CTL-O2-TRACE-AO3000-USED, CTL-IO-*, CTL-O2-ROOM-OX6 |
| premade cables, lab PC, borrowed circuits | pass | - | EL-CIRC-BORROW, CTL-PANEL-PREMADE, CTL-SAFE-G9SE, CTL-ILK-D4NS, CTL-O2-TRACE-AO3000-USED, CTL-IO-*, CTL-O2-ROOM-OX6 |
| as drawn, staged build, lab PC, borrowed circuits | pass | - | EL-CIRC-BORROW, CTL-PANEL-DIY, CTL-SAFE-G9SE, CTL-ILK-D4NS, CTL-O2-TRACE-AO3000-USED, CTL-IO-*, CTL-O2-ROOM-OX6 |
| staged build, the safety run's Dold relay and IDEM switches, lab PC, borrowed circuits | pass | - | EL-CIRC-BORROW, CTL-PANEL-DIY, CTL-SAFE-LG5925, CTL-ILK-INCH, CTL-O2-TRACE-AO3000-USED, CTL-IO-*, CTL-O2-ROOM-OX6 |
| as drawn, staged build, fast Dell, new cabinet circuit | pass | - | EL-CIRC-A-PC, CTL-PANEL-DIY, CTL-SAFE-G9SE, CTL-ILK-D4NS, CTL-O2-TRACE-AO3000-USED, CTL-IO-*, CTL-O2-ROOM-OX6 |
| CLICK I/O, lab PC, borrowed circuits | pass | - | EL-CIRC-BORROW, CTL-PANEL-DIY, CTL-SAFE-G9SE, CTL-ILK-D4NS, CTL-O2-TRACE-AO3000-USED, CTL-IO-*, CTL-O2-ROOM-OX6 |
| UL 508A panel shop, lab PC, borrowed circuits | pass | - | EL-CIRC-BORROW, CTL-PANEL-SHOP, CTL-O2-TRACE-AO3000-USED, CTL-IO-*, CTL-O2-ROOM-OX6 |
| as drawn, lab PC, 1PA-3,5 at 208 V (no new circuit) | pass | - | EL-CIRC-C, CTL-PANEL-DIY, CTL-SAFE-G9SE, CTL-ILK-D4NS, CTL-O2-TRACE-AO3000-USED, CTL-IO-*, CTL-O2-ROOM-OX6 |

Need-by dates (expected case): laser on a circuit, scan card and PC (S1 checks start): 2026-12-21; cabinet wired: heaters, O2, gas (FT-0 purge and heat starts): 2026-12-22; the rest of the cabinet (FT-1 re-commission starts): 2026-12-28

First coupons, parts limit: the schedule's expected early-end date (its 2 people) moved by the latest of the lateness figures, in working days, as if a second pair of hands built the cabinet. Same crew: moved by the larger of that and the cabinet's own working days, since the schedule's two people are busy cutting parts until about working day 4.9 (plan_flat.py) and then on the critical path. Both are rough knock-ons: they assume the delay passes straight down the critical path and nothing else moves.

