# Mock orders and arrivals

For [issue #363](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/363), item 2: a dated mock of the fast
track's ordering, from one order day (Mon 2026-12-14; the repo names no date) to FT-1V's first coupons. Every
`../parts.csv` line the build path buys gets an order date, the date it goes out (a purchase order first waits for
BYU's 10-14 working days), a ship date (the vendor's own lead time) and an arrival date (transit to Provo), early and
late. A vendor's lines ordered together travel as one box, and each box gates a task in `../cad/ft_progression.py`'s
build path (scenario C), whose shop days and assembly estimates set each stage's start and finish.

```bash
/tmp/venv/bin/python desktop-lpbf/fast-track/orders/mock_orders.py
```

| File | What |
|---|---|
| [`out/schedule.md`](out/schedule.md) | the stages, every box in arrival order with the running total, the assumptions and each vendor's lead time and transit |
| [`out/gantt.png`](out/gantt.png) ([svg](out/gantt.svg)) | the Gantt chart: boxes under the stage they gate, PO processing, lead time and transit; each stage early to late |
| [`out/orders.csv`](out/orders.csv) | one row a parts.csv line: vendor, channel, order, out, ship and arrival dates, cost |
| [`out/boxes.csv`](out/boxes.csv) | one row a box: vendor, channel, dates, lines, cost, running total and a display string (the progression video reads this) |
| [`out/stages.csv`](out/stages.csv) | one row a stage: its last line in, what its start waits on, start, finish, milestone, spend |

Money is rounded to the nearest $500 wherever it is shown (a box under $250 reads "under $250"); totals are summed
before rounding. Every date is a mock: lead times are the vendors' statements in `../parts.csv` and the `live-reads-*`
files where read, and estimates (marked in `out/schedule.md`) where not.

![Mock orders and arrivals](out/gantt.png)
