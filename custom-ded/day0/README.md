# Day 0 for the copper DED: the requests that need a person (issue 512)

For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512), ping 1 of the copper DED study
(issue 469, PR 471), 2026-12-17. In the style of the LPBF's `desktop-lpbf/fast-track/day0/` (PR 294's branch): what
each office needs from us, with the numbers, and what to ask them.

**Status: nothing here has been sent, and nobody has been contacted.** The requests are drafts for Sterling to send
from a BYU account, or to hand to whoever he names. Every number has a source link, comes from a model in this repo, or
is labeled an estimate. Prices over $1,000 are rounded to the nearest $500 in prose.

## The answer

**CuDED-1's 1 kW laser needs one of three things in CB 154, and the cheapest is probably to share the atomizer's
400Y/231 V receptacle under a "never both at once" rule.** Work in progress; the routes' cost and lead time are being
priced in [`routes.py`](routes.py).

## What is here

| File | What it is |
|---|---|
| [`facilities-request.md`](facilities-request.md) | The one-page request to BYU Facilities: the message to send |
| [`facilities-questions.md`](facilities-questions.md) | Every question for Facilities, why it matters, and which fact in the power budget it settles |
| [`routes.py`](routes.py) → [`out/routes.md`](out/routes.md) | The routes to a circuit: NEC sizing, the voltage at the laser, cost and lead time from public contractor data (estimates) |
| [`lso-request.md`](lso-request.md) | What BYU's Laser Safety Officer must review for a Class 1 enclosure around a 1 kW Class 4 laser, and the request |
| [`lso_numbers.py`](lso_numbers.py) → [`lso-numbers.md`](lso-numbers.md) | CuDED-1's hazard numbers at 1 and 1.5 kW, 1,080 nm |
| [`cb154-doors.md`](cb154-doors.md) | What is recorded about CB 154's doors, and what the 850 mm frame needs |
| [`../design/power_budget.py`](../design/power_budget.py) | The power budget, now with every CB 154 fact and its status in one table (`FACILITY`) |

## How to re-run

```bash
python custom-ded/design/power_budget.py   # < 1 s: the scenarios, from the FACILITY table
python custom-ded/day0/routes.py           # < 1 s: sizing, cost and lead time of each route
python custom-ded/day0/lso_numbers.py      # < 1 s: the LSO's hazard numbers
```
