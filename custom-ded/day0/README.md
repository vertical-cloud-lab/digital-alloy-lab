# Day 0 for the copper DED: the requests that need a person (issue 512)

For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512), ping 1 of the copper DED study
(issue 469, PR 471), 2026-12-17. In the style of the LPBF's `desktop-lpbf/fast-track/day0/` (PR 294's branch): what
each office needs from us, with the numbers, and what to ask them.

**Status: nothing here has been sent, and nobody has been contacted.** The requests are drafts for Sterling to send
from a BYU account, or to hand to whoever he names. Every number has a source link, comes from a model in this repo, or
is labeled an estimate. Prices over $1,000 are rounded to the nearest $500 in prose.

## The answer

**Two circuits already in CB 154 may serve both machines, and one Facilities visit can settle them.** The aluminum
LPBF (FT-1, PR 294) needs circuits in the same room, and BYU Facilities (a staff member and an electrician) visited on
the morning of 2026-12-17, so the request now covers both machines and starts by asking what the visit found. Every cost
below is an estimate from public contractor, wage and distributor data ([`out/routes.md`](out/routes.md),
[`out/circuits.md`](out/circuits.md)), not a quote.

- **What's there:** the PI's videos of 2026-12-16 (byu-vcl PR 441) show the atomizer's transformer at **45 kVA by
  its nameplate** (E1.0 drew 30 kVA), fed from panel 1LH. They show a blank cover on the box where E1.0 puts 1PA-3,5's
  receptacle, and a 30 A 120/208 V three-phase twist-lock at the sink that isn't on E1.0. The transformer's 40 A
  secondary fuses leave only 6.4 A for the DED while the atomizer runs.
- **Who gets what** ([`out/circuits.md`](out/circuits.md)):
  - FT-1's laser goes on 1PA-3,5 if that circuit is live. IPG wants a breaker of 20 A or less, which 1PA-3,5's assumed
    20 A meets and the twist-lock's 30 A doesn't.
  - The twist-lock goes to the DED, the only machine that can use a 30 A three-phase circuit.
  - FT-1's chiller gets a new 120 V 20 A circuit in every case.

  Two answers pick one of four plans: whether 1PA-3,5 is live (question A2) and whether the twist-lock is free (A7).
  Both machines together cost **about $5,000 with one new breaker space if both answers are yes, up to about $8,500
  and five spaces if both are no**, in one visit. FT-1's share is about $3,500–5,000, or up to $6,500 if 1PA-12 isn't free.
- **The DED on the twist-lock** (route b'') carries a 1 kW laser that draws up to about 3.7 kW from the wall with
  every load at its maximum: a JPT or IPG laser (3.0 or 2.5 kW) fits. It costs about $1,500 ($600–3,000) and takes a
  few weeks, including a run of about 9 m into the enclosure. It doesn't carry the BOM's Raycus RFL-C1000, which draws
  4.0 kW. Being at a sink, the twist-lock may be on a GFCI breaker, which can trip on a laser's leakage; moved into the
  enclosure, it needs none (question A7).
- **If the twist-lock is taken,** the DED needs one of these:
  - a new 208 V two-pole circuit: 40 A (b') for a JPT- or IPG-class laser, about $4,500; 50 A (b'50) for the BOM's
    RFL-C1000, about $4,500; or 60 A (b'60) for a 1.5 kW laser, about $5,000.
  - a share of the atomizer's receptacle, never running at the same time (c'1), about $600 plus the DED's plug, if
    question B3 allows it. At the receptacle's likely 30 A listing it carries a 1 kW laser but not a 1.5 kW Raycus.
  - both machines at once on the 45 kVA transformer (c''), about $16,000 ($9,500–24,500) and 4–12 weeks.
- **Cooling now bears on power.** FT-1 has moved to a chiller of its own, so the chilled-water tie-in is the DED's
  request alone. If Facilities refuses it, TEYU's CWFL-1000BNP (3.25 kW and 15.6 A at most, 220–240 V) needs a
  two-pole 20 A circuit of its own (about $2,500), or a circuit for the whole DED of 60 A with a JPT- or IPG-class
  laser (70 A with the BOM's Raycus). The room would then take
  4.6–5.8 kW from the DED instead of 1.5–1.6 kW, since everything the DED and its chiller draw stays in the room
  ([`../design/out/power-budget.md`](../design/out/power-budget.md) §7).
- **How Facilities takes it on** (PF's work-order pages, read through the lab's BYU network link because they refuse
  the runner): the college's representative files a work order and PF's estimate is free. Work over $5,000 needs the
  dean's or director's and a vice president's approval as a priority project, so plans II–IV would likely need it and
  plan I is at the line. The request asks for the estimate early, since that step adds time to every plan.
- **FT-1's $35,000 hardware cap:** nothing here adds FT-1 hardware. Its circuits are Facilities' work, outside the cap
  (PR 294's `budget-35k/README.md`), and the request asks Facilities to price FT-1's part separately.

The one-page message to Facilities is [`facilities-request.md`](facilities-request.md). Its answers go into
`power_budget.py`'s `FACILITY` table, and rerunning the scripts below updates every number here. Setting
`circuit_1pa35_live` (A2), `twistlock_free` (A7) and `circuit_1pa12_free` (A9) to `True` or `False` makes
`circuits.py` name the plan that applies and drop the others from the request's table.

## What is here

| File | What it is |
|---|---|
| [`facilities-request.md`](facilities-request.md) | The one-page request to BYU Facilities, for both machines, following up the Dec 17 visit: the message to send |
| [`circuits.py`](circuits.py) → [`out/circuits.md`](out/circuits.md) | Who gets which circuit, FT-1 or the DED, in four plans set by the answers to A2 and A7: new spaces in panel 1PA, load per phase, one-visit cost and FT-1's share, heat into the room |
| [`one_line.py`](one_line.py) → [`out/one-line.png`](out/one-line.png) ([svg](out/one-line.svg)) | One-line diagram of CB 154: what PR 441 saw and E1.0 draws, and the circuits each plan adds for FT-1 and the DED |
| [`check_day0.py`](check_day0.py) | Reruns the generators in a scratch copy to catch stale outputs (and a PNG rendered from an older SVG), and checks 55 numbers typed in the requests, this README and the questions against the models (a row in `../check_all.py`) |
| [`check_answers.py`](check_answers.py) | Sets A2, A7 and A9 in `FACILITY` to yes, no or open (27 combinations) in a scratch copy, and checks that the generators run, that the request's table keeps only the plans the answers allow, and that `circuits.py` names the plan; it also lists the hand-typed numbers each answer would make wrong (a row in `../check_all.py`) |
| [`facilities-questions.md`](facilities-questions.md) | Every question for Facilities, why it matters, and which fact in the power budget it settles |
| [`routes.py`](routes.py) → [`out/routes.md`](out/routes.md) | The routes to a circuit: NEC sizing, the voltage at the laser, cost and lead time from public contractor data (estimates) |
| [`lso-request.md`](lso-request.md) | What BYU's Laser Safety Officer must review for a Class 1 enclosure around a 1 kW Class 4 laser, and the request |
| [`lso_numbers.py`](lso_numbers.py) → [`lso-numbers.md`](lso-numbers.md) | CuDED-1's hazard numbers at 1 and 1.5 kW, 1,080 nm |
| [`cb154-doors.md`](cb154-doors.md) | What is recorded about CB 154's doors, and what the 850 mm frame needs |
| [`digikey-2026-12-17.csv`](digikey-2026-12-17.csv) | Digi-Key API reads (fuses, breakers, switches, receptacles) behind `routes.py`'s prices |
| [`../design/power_budget.py`](../design/power_budget.py) | The power budget, now with every CB 154 fact and its status in one table (`FACILITY`) |

## How to re-run

```bash
python custom-ded/design/power_budget.py   # < 1 s: the scenarios, from the FACILITY table
python custom-ded/day0/routes.py           # < 1 s: sizing, cost and lead time of each route; fills the tables
                                           #        in facilities-questions.md and facilities-request.md
python custom-ded/day0/circuits.py         # < 1 s: both machines' circuits, four plans; fills the request's
                                           #        allocation table
python custom-ded/day0/lso_numbers.py      # < 1 s: the LSO's hazard numbers
python custom-ded/day0/one_line.py --png   # ~2 s: out/one-line.svg, and the PNG with headless Chrome
python custom-ded/day0/check_day0.py       # < 1 s: outputs current? prose numbers = models? (writes nothing)
python custom-ded/day0/check_answers.py    # ~25 s: every combination of the answers A2, A7, A9 (writes nothing)
```

## Open items for the rest of the study

Found here, but in files this ping doesn't own:

- **The Digi-Key secrets start with a byte-order mark.** `DIGIKEY_CLIENT_ID` and `DIGIKEY_CLIENT_SECRET` each begin
  with U+FEFF, so `scripts/vendor_api.py` gets "Invalid clientId" (HTTP 401). With the mark stripped (a wrapper in
  `/tmp`, not committed) the reads work. Re-saving both secrets without it fixes the script for every run.
- **FT-1's chiller nameplate (PR 294):** TEYU gives the CW-6000DN 7.5–17.4 A at 110 V. If its minimum circuit ampacity
  is over 20 A, its circuit is 25–30 A, not the 20 A in the LPBF's plan (question A8).
- **The DED's cooling (`../design/cooling.md`):** with FT-1 off the tie-in, the DED's chilled-water request stands
  alone. Its "last resort" chiller is now sized: a CWFL-1000BNP (or a CWFL-1500BNP for the 4.25 kW design duty) and its
  circuit ([`../design/out/power-budget.md`](../design/out/power-budget.md) §7).

- **PR 471's 30 kVA numbers are still quoted** in `../README.md`, `../decisions.md` (decisions 2 and 3),
  `../design/architecture.md` §9, `../fast-track/inputs.py` (FW-ATOMPANEL), `../pareto/options.csv` and
  `../compare/twin.py`. The transformer is 45 kVA, and the limits are now its fuses and breaker
  ([`../design/out/power-budget.md`](../design/out/power-budget.md) §6).
- **BOM line F02** keeps $2,500 ($1,000–8,000), since several documents quote the BOM's totals. If the route is
  (b') or (b'50), it becomes about $4,500, or about $5,000 for (b'60), and the with-facility totals rise by about
  $2,000–2,500.
- **The laser and the twist-lock:** route (b'') carries a laser drawing up to about 3.7 kW from the wall, so a JPT or
  an IPG laser (3.0 or 2.5 kW) fits. BOM line L01, the Raycus RFL-C1000 at 4.0 kW, doesn't: it needs a new 50 A
  circuit (b'50). The PI's decision 3 (1 vs 1.5 kW, and which maker) should weigh this.
- **The fiber's bend radius (`../cad/`, `../design/parts-for-cad.md` P1):** the parts list estimates 200 mm, and the
  CAD's laser fit leaves room for 150 mm and coils the spare cable on a Ø400 mm coil in the lower bay
  (`../cad/out/checks.md`). The RFL-C1000's
  [user guide](https://rustan.ru/sites/default/files/instructions/user-guide-raycus-rfl-c1000-1.pdf) (p. 19) allows
  20 cm idle but 30 cm while the laser runs, so the bend sweep should use 300 mm and the coil grow to Ø600 mm. Its
  delivery cable is 15 or 20 m (p. 13), not the 10 m the parts list assumes, unless a custom length is ordered. (The last run's README said 3.2 kW here, the draw it gave MAX's MFSC-1000X without a source, not the
  route's limit.)
- **BOM line C08's note** says the Raycus asks for 230 V ±10 %. The RFL-C1000's own user guide (Table 5) says
  220 V ±10 % (198–242 V).
- **`../design/architecture.md` §6** asks for a window "rated OD 8+ at 1,080 nm". The study's own numbers need at most
  OD 5.5–5.7, and only if the mirror return can reach the window ([`lso-numbers.md`](lso-numbers.md)). What's
  missing is the window's damage rating.
- **`../safety/README.md` §1.4** sets the interlock chain at PL d from "the robot's own level". CuDED-1 has no robot,
  so the level should come from an ISO 13849-1 risk assessment.
- **`../safety/laser_hazard.py`** cites "Z136.1 Table 5a" and "Table 7" through the NIU manual. NIU reproduces
  Z136.1-2000 Tables A and B, and the values match ICNIRP 2013 Tables 5 and 7, which are public.
