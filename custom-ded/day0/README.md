# Day 0 for the copper DED: the requests that need a person (issue 512)

For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512), ping 1 of the copper DED study
(issue 469, PR 471), 2026-12-17. In the style of the LPBF's `desktop-lpbf/fast-track/day0/` (PR 294's branch): what
each office needs from us, with the numbers, and what to ask them.

**Status: nothing here has been sent, and nobody has been contacted.** The requests are drafts for Sterling to send
from a BYU account, or to hand to whoever he names. Every number has a source link, comes from a model in this repo, or
is labeled an estimate. Prices over $1,000 are rounded to the nearest $500 in prose.

## The answer

**No circuit in CB 154 carries CuDED-1 today, but two cheap ones may be a question away.** Every cost below is an
estimate from public contractor, wage and distributor data ([`out/routes.md`](out/routes.md)), not a quote.

- **What's there:** 1PA-3,5, the only two-pole circuit on sheet E1.0, is spoken for by the aluminum LPBF (PR 294), and
  at its likely 20 A it would carry a 300 W laser at most. The atomizer's transformer is **45 kVA by its nameplate**
  (E1.0 drew 30 kVA), but its secondary's 40 A fuses leave only 6.4 A for the DED while the atomizer runs.
- **Ask first about the 30 A three-phase twist-lock in the sink backsplash** (route b''). It isn't on E1.0. If its
  circuit is free, it carries a 1 kW laser drawing up to about 3.2 kW from the wall (JPT, IPG or MAX class) with
  every load at its maximum, for about $1,500 ($400–2,500) and a few weeks. It doesn't carry the BOM's Raycus
  RFL-C1000, which draws 4.0 kW.
- **If a new circuit is needed, ask for 60 A rather than 40 A** (route b'60 against b'). Both come to about $4,500
  expected, since only the wire and the breaker differ. The 60 A circuit carries the RFL-C1000 and a 1.5 kW laser
  with every load at its maximum. The 40 A one carries the RFL-C1000 only with the heater managed. Either depends on
  panel 1PA having the room (question A3).
- **The cheapest route that carries everything** is to share the atomizer's receptacle, never at the same time
  (route c'1). It costs about $600 for Facilities, plus the DED's IEC 60309 plug (about $400) and a small control
  transformer. It carries up to 2,300 W (JPT class) or 1,750 W (Raycus class). The cost: the DED can't build while the
  atomizer melts, which the campaign twin puts at up to three days a week. A double-throw switch (c'2, about $7,000)
  or key-interlocked breakers (c'3, about $15,500) keep both machines plugged in.
- **Both at once on the 45 kVA transformer** (route c'') needs no new transformer, only 60 A fuses, a 60 A primary
  breaker and a small panel. It comes to about $16,000 ($9,500–24,500) and 4–12 weeks, and carries up to 1,600 W
  (JPT class) or 1,200 W (Raycus class).

The one-page message to Facilities is [`facilities-request.md`](facilities-request.md). Its answers go into
`power_budget.py`'s `FACILITY` table, and two reruns update every number here.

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
python custom-ded/day0/routes.py           # < 1 s: sizing, cost and lead time of each route; fills the tables
                                           #        in facilities-questions.md and facilities-request.md
python custom-ded/day0/lso_numbers.py      # < 1 s: the LSO's hazard numbers
```

## Open items for the rest of the study

Found here, but in files this ping doesn't own:

- **PR 471's 30 kVA numbers are still quoted** in `../README.md`, `../decisions.md` (decisions 2 and 3),
  `../design/architecture.md` §9, `../fast-track/inputs.py` (FW-ATOMPANEL), `../pareto/options.csv` and
  `../compare/twin.py`. The transformer is 45 kVA, and the limits are now its fuses and breaker
  ([`../design/out/power-budget.md`](../design/out/power-budget.md) §6).
- **BOM line F02** keeps $2,500 ($1,000–8,000), since several documents quote the BOM's totals. If the route is
  (b') or (b'60), it becomes about $4,500, and the with-facility totals rise by about $2,000.
- **The laser and the twist-lock:** route (b'') needs a laser drawing no more than about 3.2 kW from the wall (JPT,
  IPG, or MAX's MFSC-1000X at 3.2 kW). BOM line L01 is the Raycus RFL-C1000 at 4.0 kW. The PI's decision 3 (1 vs
  1.5 kW) should weigh this.
- **BOM line C08's note** says the Raycus asks for 230 V ±10 %. The RFL-C1000's own user guide (Table 5) says
  220 V ±10 % (198–242 V).
- **`../design/architecture.md` §6** asks for a window "rated OD 8+ at 1,080 nm". The study's own numbers need at most
  OD 5.5–5.7, and only if the mirror return can reach the window ([`lso-numbers.md`](lso-numbers.md)). What's
  missing is the window's damage rating.
- **`../safety/README.md` §1.4** sets the interlock chain at PL d from "the robot's own level". CuDED-1 has no robot,
  so the level should come from an ISO 13849-1 risk assessment.
- **`../safety/laser_hazard.py`** cites "Z136.1 Table 5a" and "Table 7" through the NIU manual. NIU reproduces
  Z136.1-2000 Tables A and B, and the values match ICNIRP 2013 Tables 5 and 7, which are public.
