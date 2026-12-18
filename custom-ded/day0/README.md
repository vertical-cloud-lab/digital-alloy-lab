# Day 0 for the copper DED: the requests that need a person (issue 512)

For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512), ping 1 of the copper DED study
(issue 469, PR 471), 2026-12-17. In the style of the LPBF's `desktop-lpbf/fast-track/day0/` (PR 294's branch): what
each office needs from us, with the numbers, and what to ask them.

**Status: nothing here has been sent, and nobody has been contacted.** The requests are drafts for Sterling to send
from a BYU account, or to hand to whoever he names. Every number has a source link, comes from a model in this repo, or
is labeled an estimate. Prices over $1,000 are rounded to the nearest $500 in prose.

## The answer

**Facilities' walkthrough settled FT-1's circuits, and the twist-lock at the sink now decides the DED's.** BYU
Facilities (their electrical designer and an electrician) walked CB 154 on the morning of 2026-12-17 ([issue 455](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/455#issuecomment-7810836166)):
208 V is the design voltage, since 220/240 V would need a transformer, and FT-1's laser gets a new 208 V circuit through
an existing conduit, about $1,000 and a day of work. Sterling's work order for FT-1 (Dec 17–18) asks for a 20 A two-pole
breaker on it, a lockable disconnect near the machine and a dedicated 120 V 20 A circuit for FT-1's chiller; Facilities
picks the laser's receptacle from its cut sheet (NEMA L6-20R was suggested, in [Sterling's follow-up](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512#issuecomment-7810837835)). Every cost below is an estimate from public
contractor, wage and distributor data ([`out/routes.md`](out/routes.md), [`out/circuits.md`](out/circuits.md)), not a
quote, given both as the model's expected value and scaled to Facilities' figure.

- **What's there:** the PI's videos of 2026-12-16 (byu-vcl PR 441) show the atomizer's transformer at **45 kVA by its
  nameplate** (E1.0 drew 30 kVA), fed from panel 1LH. They show a blank cover on the box where E1.0 puts 1PA-3,5's
  receptacle, and a 30 A 120/208 V three-phase twist-lock at the sink that isn't on E1.0, 208 V as Facilities confirmed.
  The walkthrough didn't name the panel for FT-1's new circuit; panel 1PA's 208Y/120 V is an inference. The
  transformer's 40 A secondary fuses leave only 6.4 A for the DED while the atomizer runs.
- **Who gets what** ([`out/circuits.md`](out/circuits.md)):
  - FT-1's laser and chiller get the work order's two new circuits, so FT-1 no longer needs 1PA-3,5. Its laser wants a
    breaker of 20 A or less (IPG), which the twist-lock's 30 A isn't.
  - The twist-lock goes to the DED if it is free (question A7), since the DED is the only machine that can use a 30 A
    three-phase circuit. Otherwise the DED gets a new 208 V two-pole circuit.
  - 1PA-12, if it is free (A9), takes the rest of FT-1. 1PA-3,5, if it is live, is nobody's: it could take the DED's
    own chiller if the chilled-water tie-in is refused.
- **The cost model against Facilities' figure** ([`out/circuits.md`](out/circuits.md) §5): for the job Facilities
  priced (the circuit, without the disconnect asked for afterward), the model gives $600–4,000, about $2,000 expected.
  Facilities' "day of work" matches the model's expected hours (about 8), so the difference is the rest: $1,000 less
  the materials leaves about $45–90/h for labor, where the model assumes $100/h, and an in-house job this size
  evidently carries no design hours, permit, markup or contingency (question E3). So each cost here is also given
  scaled to that figure, at 0.50 of the model's expected value (0.41 if the $1,000 included the disconnect). One data
  point, so these are estimates too.
- **The DED on the twist-lock** (route b'') carries a 1 kW laser that draws up to about 3.7 kW from the wall with
  every load at its maximum: a JPT or IPG laser (3.0 or 2.5 kW) fits. It costs about $1,500 ($600–3,000) by the
  model, about $850 scaled, and takes a few weeks, including a run of about 9 m into the enclosure. It doesn't carry
  the BOM's Raycus RFL-C1000, which draws 4.0 kW. Being at a sink, the twist-lock may be on a GFCI breaker, which can
  trip on a laser's leakage; moved into the enclosure, it needs none (question A7).
- **If the twist-lock is taken,** the DED needs one of these:
  - a new 208 V two-pole circuit: 40 A (b') for a JPT- or IPG-class laser, about $4,500; 50 A (b'50) for the BOM's
    RFL-C1000, about $4,500; or 60 A (b'60) for a 1.5 kW laser, about $5,000. Scaled, they are about $2,000, $2,000
    and $2,500. The 40 A circuit comes to about $1,500 if it can go through the conduit FT-1's circuit uses and on in
    a short spur (A11); 50 or 60 A that way needs #6 copper and a 1 in. conduit. The circuit feeds the whole machine,
    so its receptacle follows the DED's nameplate: a 50 A one (NEMA 14-50R, or the locking CS6369) or a hardwired
    feed through the lockable disconnect, and hardwired (or a 60 A pin-and-sleeve) at 60 A.
  - a share of the atomizer's receptacle, never running at the same time (c'1), about $600 plus the DED's plug, if
    question B3 allows it. At the receptacle's likely 30 A listing it carries a 1 kW laser but not a 1.5 kW Raycus.
  - both machines at once on the 45 kVA transformer (c''), about $16,000 ($9,500–24,500) and 4–12 weeks. The
    atomizer's transformer is the room's one 231 V supply; everything else is 208 V, as Facilities said.
- **Riding on FT-1's visit** saves only the DED's trip: about $100 for the twist-lock, or $150 for a new 40 A
  circuit, scaled. The cheap thing to do now is to ask Facilities, on that visit, whether the twist-lock is free and
  what conduit FT-1's circuit uses ([`facilities-request.md`](facilities-request.md) has a note for the work order).
  The DED's circuit can wait for its own work order; every 208 V route is under PF's $5,000 approval line scaled, and
  by the model too except the 60 A circuit, at about $5,000.
- **Cooling now bears on power.** FT-1 has moved to a chiller of its own, so the chilled-water tie-in is the DED's
  request alone. If Facilities refuses it, TEYU's CWFL-1000BNP (3.25 kW and 15.6 A at most, 220–240 V) needs a
  two-pole 20 A circuit of its own (about $2,500), or a circuit for the whole DED of 60 A with a JPT- or IPG-class
  laser (70 A with the BOM's Raycus). The room would then take
  4.6–5.8 kW from the DED instead of 1.5–1.6 kW, since everything the DED and its chiller draw stays in the room
  ([`../design/out/power-budget.md`](../design/out/power-budget.md) §7).
- **How Facilities takes it on** (PF's work-order pages, read through the lab's BYU network link because they refuse
  the runner): the college's representative files a work order and PF's estimate is free. Work over $5,000 needs the
  dean's or director's and a vice president's approval as a priority project; the walkthrough put FT-1's circuit at
  about $1,000, under that line, so it skips most of the approval and estimate steps.
- **FT-1's $35,000 hardware cap:** nothing here adds FT-1 hardware. Its circuits are Facilities' work, outside the cap
  (PR 294's `budget-35k/README.md`), and Facilities picks the laser's receptacle to suit its cord.

The one-page message to Facilities is [`facilities-request.md`](facilities-request.md), now the DED's alone. Its answers
go into `power_budget.py`'s `FACILITY` table, and rerunning the scripts below updates every number here. Setting
`twistlock_free` (A7) and `circuit_1pa12_free` (A9) to `True` or `False` makes `circuits.py` name the plan that
applies and drop the other from the request's table.

## What is here

| File | What it is |
|---|---|
| [`facilities-request.md`](facilities-request.md) | The one-page request to BYU Facilities for CuDED-1's circuit, following up the Dec 17 walkthrough: the message to send |
| [`circuits.py`](circuits.py) → [`out/circuits.md`](out/circuits.md) | Who gets which circuit, FT-1 or the DED, in two plans set by the answer to A7, after Facilities' walkthrough: new spaces in panel 1PA, load per phase, FT-1's work order and the DED's cost (the model, and scaled to Facilities' figure), a shared-conduit check, heat into the room |
| [`one_line.py`](one_line.py) → [`out/one-line.png`](out/one-line.png) ([svg](out/one-line.svg)) | One-line diagram of CB 154: what PR 441 saw and E1.0 draws, FT-1's work-order circuits, and what each plan adds for the DED |
| [`check_day0.py`](check_day0.py) | Reruns the generators in a scratch copy to catch stale outputs (and a PNG rendered from an older SVG), and checks 91 numbers typed in the requests, this README, the questions and BOM line F02's note against the models (a row in `../check_all.py`) |
| [`check_answers.py`](check_answers.py) | Sets A7 and A9 in `FACILITY` to yes, no or open (9 combinations) in a scratch copy, and checks that the generators run, that the request's table keeps only the plans the answers allow, and that `circuits.py` names the plan; it also lists the hand-typed numbers each answer would make wrong (a row in `../check_all.py`) |
| [`facilities-questions.md`](facilities-questions.md) | Every question for Facilities, why it matters, and which fact in the power budget it settles |
| [`routes.py`](routes.py) → [`out/routes.md`](out/routes.md) | The routes to a circuit: NEC sizing, the voltage at the laser, cost and lead time from public contractor data (estimates) |
| [`lso-request.md`](lso-request.md) | What BYU's Laser Safety Officer must review for a Class 1 enclosure around a 1 kW Class 4 laser, and the request (reviewed against its sources on 2026-12-18) |
| [`lso_numbers.py`](lso_numbers.py) → [`lso-numbers.md`](lso-numbers.md) | CuDED-1's hazard numbers at 1 and 1.5 kW, 1,080 nm |
| [`cb154-doors.md`](cb154-doors.md) | What is recorded about CB 154's doors, and what the 850 mm frame needs |
| [`digikey-2026-12-17.csv`](digikey-2026-12-17.csv), [`digikey-2026-12-18.csv`](digikey-2026-12-18.csv) | Digi-Key API reads (fuses, breakers, switches, receptacles, the L6-20R and CS6369) behind `routes.py`'s prices |
| [`../design/power_budget.py`](../design/power_budget.py) | The power budget, now with every CB 154 fact and its status in one table (`FACILITY`) |

## How to re-run

```bash
python custom-ded/design/power_budget.py   # < 1 s: the scenarios, from the FACILITY table
python custom-ded/day0/routes.py           # < 1 s: sizing, cost and lead time of each route; fills the tables
                                           #        in facilities-questions.md and facilities-request.md
python custom-ded/day0/circuits.py         # < 1 s: both machines' circuits, two plans; fills the request's
                                           #        allocation table
python custom-ded/day0/lso_numbers.py      # < 1 s: the LSO's hazard numbers
python custom-ded/day0/one_line.py --png   # ~2 s: out/one-line.svg, and the PNG with headless Chrome
python custom-ded/day0/check_day0.py       # < 1 s: outputs current? prose numbers = models? (writes nothing)
python custom-ded/day0/check_answers.py    # ~10 s: every combination of the answers A7, A9 (writes nothing)
```

## Open items for the rest of the study

Found here, but in files this ping doesn't own:

- **1PA-3,5 may be free again.** Since the walkthrough, FT-1's laser gets a new circuit, so 1PA-3,5 is nobody's if it
  is live (question A2), unless Facilities builds FT-1's new circuit from its breaker or conduit. `../README.md`,
  `../compare/README.md`, `../design/architecture.md` and the `FW-1PA35` option in `../fast-track/` and `../pareto/`
  still describe PR 294 claiming it. It carries only the study's low-power options (about 3.3 kW at 208 V, 16 A
  continuous), not a 1 kW laser with the rest of the machine.
- **PR 294's `control/power-budget.csv` row A** still reads "208/240 V 1-phase, 15 A 2-pole". The walkthrough and the
  work order make it a 208 V circuit with a 20 A two-pole breaker, a lockable disconnect and the receptacle Facilities
  picks (L6-20R suggested in Sterling's follow-up), as issue 455 notes. That file is the LPBF's.
- **FT-1's laser on a 208 V two-pole circuit (PR 294):** the IPG's label reads 1/N/PE 200–240 VAC. On 208 V
  line-to-line, its "N" terminal is 120 V to ground, which is safe only if the laser fuses and switches both lines.
  Read that in IPG's manual before the plug goes on; the same holds for the DED's 220 V ±10 % lasers. An L6-20R also
  needs the 20 A breaker Sterling asked for: on the "about 30 A" first mentioned it would be an L6-30R, over IPG's
  20 A.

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
  (b') or (b'50), it becomes about $4,500 by the model, or about $5,000 for (b'60), and the with-facility totals rise
  by about $2,000–2,500. Scaled to Facilities' figure, they are about $2,000–2,500, inside the $2,500 kept.
- **The laser and the twist-lock:** route (b'') carries a laser drawing up to about 3.7 kW from the wall, so a JPT or
  an IPG laser (3.0 or 2.5 kW) fits. BOM line L01, the Raycus RFL-C1000 at 4.0 kW, doesn't: it needs a new 50 A
  circuit (b'50). The PI's decision 3 (1 vs 1.5 kW, and which maker) should weigh this. (An earlier README said
  3.2 kW here, the draw it gave MAX's MFSC-1000X without a source, not the route's limit.)
- **The fiber's bend radius (`../cad/`, `../design/parts-for-cad.md` P1):** the parts list estimates 200 mm, and the
  CAD's laser fit leaves room for 150 mm and coils the spare cable on a Ø400 mm coil in the lower bay
  (`../cad/out/checks.md`). The RFL-C1000's
  [user guide](https://rustan.ru/sites/default/files/instructions/user-guide-raycus-rfl-c1000-1.pdf) (p. 19) allows
  20 cm idle but 30 cm while the laser runs, so the bend sweep should use 300 mm and the coil grow to Ø600 mm. Its
  delivery cable is 15 or 20 m (p. 13), not the 10 m the parts list assumes, unless a custom length is ordered.
  [`lso-request.md`](lso-request.md) R3 tells the LSO the route is to be redrawn for 30 cm.
- **BOM line C08's note**, `../design/architecture.md` §2 (the laser table and "Voltage") and `../decisions.md`
  decision 2 say the Raycus asks for 230 V ±10 % and that the RFL-C1000's wall draw is unread. The RFL-C1000's own
  user guide (Table 5) gives 220 V ±10 % (198–242 V) and 4,000 W, as `../design/power_budget.py` has.
- **`../design/architecture.md` §6** asks for a window "rated OD 8+ at 1,080 nm", and `../design/parts-for-cad.md`
  P9 says "1070 nm, OD 7+". The study's own numbers need at most OD 5.5–5.7, and only if the mirror return can reach
  the window ([`lso-numbers.md`](lso-numbers.md)). What's missing is the window's damage rating.
- **`../design/architecture.md` §10's laser chain** runs the Omron G9SE-201's outputs straight to the laser's
  hardware interlock. The G9SE-201 has two NO safety contacts with a 24 VDC 4 mA minimum load, and the RFL-C1000's
  interlock is a passive 5 V 20 mA loop (user guide Table 8): enough current, too little voltage. So the chain needs
  force-guided relays (EN 50205) with low-level (gold-clad) contacts in between, checked in the G9SE's feedback loop
  ([`lso-request.md`](lso-request.md) §1.3), and the BOM has no line for them. Their release time goes into the stop
  energy (25–35 ms, estimate).
- **`../design/architecture.md` §10 item 4** allows the guide laser with the door open, but item 1 drops the laser's
  mains contactor when the door opens, and the RFL-C1000's guide laser runs only while the laser is powered with
  emission off (user guide §4.7.6). The I/O table's "guide laser on" DB25 output has no pin in the user guide's Table
  10: the guide laser just follows LASER EN. Either the guide laser is used with the door closed, through the camera,
  or a keyed alignment mode keeps the mains on with the interlock loop open, if the laser's guide laser runs then (LSO
  request §1.3 and R1).
- **The thermal switches** (`../safety/README.md` hazard 5 and §1.5, budget line LZ-11) would make the
  chamber an IEC 60825-4 active guard only if they trip before the mirror return melts through the skin. Heat spreads
  only 5–17 mm along a 2–3 mm wall in the 1.4–6 s that takes ([`lso-numbers.md`](lso-numbers.md)), so switches
  would have to sit a few cm apart over every surface the return reaches. Whole-surface detection, such as a double
  wall with a sensor in the gap, may be simpler (LSO request §1.3 and R2).
- **The roof's fabric bellows (BOM E06)** closes the Ø250 mm opening right above the melt pool. It is silicone-coated
  glass fabric, so it is a guard surface for IEC 60825-4 like the steel skins, and it can't carry sensors: shroud it
  in steel that is itself part of the active guard, or rate it as a guard (LSO request R2).
- **`../safety/README.md` §1.4** sets the interlock chain at PL d from "the robot's own level". CuDED-1 has no robot,
  so the level should come from an ISO 13849-1 risk assessment.
- **`../safety/laser_hazard.py`** cites "Z136.1 Table 5a" and "Table 7" through the NIU manual. NIU reproduces
  Z136.1-2000 Tables A and B, and the values match ICNIRP 2013 Tables 5 and 7, which are public.
