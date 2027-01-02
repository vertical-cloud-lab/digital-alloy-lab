# Chapter 1: what changed since v1

- **Title and scope:** "Ordering" became "Ordering, receiving and incoming tests". Receiving and the tests of each
  bought part inside its return window are now part of the chapter, not an afterthought.
- **The order list is the $35,000 plan's now list**, not v1's fastener-level BOM (PR 473) and PR 466's order-by
  dates. Gone: v1's day-by-day order sections (Dec 17 to Jan 5) and its "waiting on a decision" list. The now list is
  shown vendor by vendor and route by route (ME Orders, Sterling's card, eBay), read from PR 562's
  `budget-35k/out/plan-rows.csv`.
- **New: the cap.** Before, now and later totals; the now total is about $34,000 on PR 562 with the three build
  modules (about $35,000 on the merged plan), with $971 of headroom; about $26,000 waits for a later budget. The
  cuts are ranked by dollars saved per unit of risk, what a safety review requires is kept, and every open PR's own
  re-run of the budget is compared (each re-ran it on its own branch; the total with every PR merged isn't computed yet).
- **New: how BYU places an order.** Three routes and their lags from `shop/byu_orders.py`, real approval-to-arrival
  records, and the office's calendar over the Dec 24 - Jan 3 closure.
- **New: what waits, and when it is bought** (the later list by trigger), stock and powder, and mock arrivals.
- **Receiving** follows PR 505's receiving procedure draft and PR 517's address and storage plan, box by box (the
  laser's crate, the scan head, the stainless, the 80/20 lengths, cylinders as a hazardous receipt).
- **New: incoming tests inside return windows** (PR 563): who pays return shipping, the laser's 30-day test in four
  steps, the scan head and RTC4 as a pair (the RTC4 is returnable insurance for the Jan 12 bench gate), the used Zaber
  recoater, the chiller's warranty, the board's complaint route, final-sale items, and the messages to send before
  paying.
- **Risks** from the assumptions audit (PR 561) that touch ordering.
- **Gap banners: 31 → 16.** Closed by open PRs: the receiving procedure, address and storage (505, 517), the build
  powder's order line (517), the stock part numbers (517). Still open: the ME office's break hours and the 350 EB
  dock, a seller's US ship date and return terms, EHS on powder and cylinder storage, a borrowed Windows PC for the
  RTC4 test, the vacuum's rating for aluminum dust, the chiller's price, freight and nameplate.
