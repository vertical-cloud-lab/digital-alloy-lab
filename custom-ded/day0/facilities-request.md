# CB 154: a circuit for the copper DED, following up Facilities' Dec 17 walkthrough (request to BYU Facilities, draft)

For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512), 2026-12-17, rewritten on 2026-12-18
after the walkthrough. **Not sent; nobody has been contacted.** A draft for Sterling to send, citing work order R4939,
in the style of the LPBF's day-0 requests (`desktop-lpbf/fast-track/day0/` on PR 294's branch). Every question, with
its reason, is in [`facilities-questions.md`](facilities-questions.md). Who gets which circuit is in
[`out/circuits.md`](out/circuits.md), and the DED's routes are in [`out/routes.md`](out/routes.md).

**Where things stand.** BYU Facilities (their electrical designer and an electrician) walked CB 154 with the PI on the
morning of 2026-12-17 ([issue 455](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/455#issuecomment-7810836166)):
- the sink's 30 A twist-lock is 208 V, and 220/240 V would need a transformer, so **208 V single-phase is the design
  voltage** for both machines;
- FT-1's laser (the aluminum LPBF, PR 294) gets **a new 208 V circuit inside the enclosure, through an existing
  conduit: about $1,000 and a day of work**, feasible before the end of the year. The record names neither the panel
  nor the conduit;
- Sterling's work order for FT-1 (Dec 17–18) asks for a 20 A two-pole breaker on it, a lockable disconnect near the
  machine and a dedicated 120 V 20 A circuit for FT-1's chiller. Facilities picks the laser's receptacle from its cut
  sheet; NEMA L6-20R was suggested ([Sterling's follow-up](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512#issuecomment-7810837835)).

So **this request is CuDED-1's alone.** FT-1 no longer needs 1PA-3,5, and one answer picks the DED's plan: whether the
twist-lock is free (question 1).

**When to send it.** Question 1 costs Facilities a look at a panel directory, and its answer picks the DED's plan,
so it is worth asking now, on FT-1's visit (the note below). The circuit itself can wait for its own work order when
CuDED-1 is funded: about $850 for the twist-lock, or $2,000 for a new 40 A circuit. Riding on FT-1's visit saves
only the DED's trip, about $100 or $150; going through FT-1's conduit as well, if it has room, brings a new 40 A
circuit to about $1,500. Those are the public-data model scaled to Facilities' $1,000 for FT-1's circuit
([`out/circuits.md`](out/circuits.md) §5); unscaled, the model gives about $1,500 and $4,500.

**To:** BYU Physical Facilities, as a follow-up to the walkthrough, through the college's representative (below).
Facilities' [Electrical Shop](https://pf.byu.edu/electrical) does the work. PF's pages refuse the runner, so they were
read on 2026-12-17 through the lab's BYU network link (read-only):
- **The route is a work order** ([pf.byu.edu/wo](https://pf.byu.edu/wo), [FAQ](https://pf.byu.edu/wo/faq)). The
  college's representative files an online request, PF assigns a project administrator, and PF's designers and
  engineers prepare a preliminary design and a cost estimate. **Estimates are free**, and work over $800 typically
  gets one.
- **Over $5,000, the work needs approval** as a priority project of the college's dean or director and a vice
  president. Every 208 V route for CuDED-1 is under that line scaled to Facilities' figure (about $2,500 for the
  largest), and by the public-data model too, except the 60 A circuit for a 1.5 kW laser, at about $5,000. Of the
  transformer routes, the double-throw switch (c'2) is under it scaled (about $3,500) but over it by the model (about
  $7,500). The interlocked panel (c'3) and the route that lets both machines run at once (c'') are over it either
  way: about $8,000 scaled, and $15,500 or $16,000 by the model. The shared receptacle (c'1) is under it either way
  (about $600). A request canceled after the estimate is charged 1 %.

**Send with it:** the one-line diagram, [`out/one-line.png`](out/one-line.png), which shows what is there, FT-1's new
circuits and what each plan adds for CuDED-1; byu-vcl PR 441's floor plan
([`plan.png`](https://github.com/vertical-cloud-lab/byu-vcl/blob/32cb492/docs/lab-tour/electrical/plan.png)), which
shows where each item is; and the chilled-water questions the LPBF drafted
(`desktop-lpbf/fast-track/day0/chilled-water-questions.md` on PR 294's branch), with the DED's numbers (2.0 L/min
typical, 3.8 L/min and 4.25 kW design). FT-1 has moved to a chiller of its own, so the tie-in is CuDED-1's request
alone. Facilities picks the receptacle from the machine's data, so once CuDED-1's laser is chosen (decision 3), send
the laser's cut sheet with the DED's nameplate loads (laser, heater, motion, feeders).

**For FT-1's work order, not this request:** read FT-1's chiller nameplate (or TEYU's manual) for its minimum circuit
ampacity. If it's over 20 A, the chiller needs a 25 or 30 A circuit, not the 20 A in the work order
([`out/circuits.md`](out/circuits.md) §8).

**A note for FT-1's work order (optional, now).** Facilities may be in CB 154 for FT-1's circuits before the end of
the year. Three checks on that visit would settle the DED's plan without a second trip (questions A7 and A11 in
[`facilities-questions.md`](facilities-questions.md)). If the work order is already filed, the note can go as a reply
to it:

> While you're in CB 154 for FT-1's circuits, could you also check three things for a second laser machine planned for
> the room (CuDED-1, a copper directed-energy-deposition cell with a 1 kW fiber laser, up to about 7.5 kVA at 208 V)?
>
> 1. The 30 A twist-lock at the sink: which panel and breaker feed it, is it in use, and is it on a GFCI breaker?
> 2. Which panel FT-1's new laser circuit comes from, and whether it uses the twist-lock's circuit or conduit.
> 3. The conduit FT-1's laser circuit runs in: its size and fill, and whether it could later carry a 208 V two-pole
>    circuit of 40–50 A (60 A for a 1.5 kW laser) for CuDED-1 as well.
>
> No work on CuDED-1's circuit yet; a rough estimate would help us plan. Thank you.

## The message

> **Subject:** CB 154 (work order R4939): a circuit for a second laser machine, following up the December 17 walkthrough
>
> Thank you for walking CB 154 with us on December 17, and for the plan for FT-1's laser. A second machine is
> planned for the same room, and we'd like your advice on its circuit while it is still being designed:
>
> - **CuDED-1, a copper directed-energy-deposition cell with a 1 kW fiber laser,** draws up to about 6.5 kVA
>   (7.5 kVA with the laser in our parts list) for builds of four hours or more: 208 V single-phase for the laser,
>   120 V for the powder feeders. It weighs about 625 kg on four feet and is designed for building chilled water
>   (questions attached).
>
> The attached one-line diagram shows what we read from drawing E1.0, short videos of the room and the walkthrough,
> with FT-1's new circuits. Please correct anything we have wrong. Could you tell us:
>
> 1. **The 30 A twist-lock at the sink** ("120/208V 3Ø 5W"): which panel and breaker feed it, what was it installed
>    for, is it free (and not the circuit you plan for FT-1's laser), and is it on a GFCI breaker? If it's free, could
>    it be extended about 9 m into the enclosure to an L21-30R at CuDED-1, on a standard breaker, with the sink's
>    receptacle blanked off? It carries a JPT- or IPG-class 1 kW laser, but not the one in our parts list.
> 2. **If it isn't free, a new 208 V two-pole 40 A circuit with a neutral** from panel 1PA (50 A for the laser in our
>    parts list, 60 A for a 1.5 kW one), to a lockable disconnect, then a 50 A receptacle or a hardwired feed
>    (hardwired at 60 A). It feeds the whole machine (laser, heater, motion, 120 V feeders), so we'll send its
>    nameplate data once the laser is chosen. Which panel and conduit are you using for FT-1's laser, and could this
>    circuit go through that conduit too?
> 3. **Panel 1PA:** its spare spaces and present load. FT-1's new circuits and CuDED-1 would add up to about 41 A
>    (44 A with the laser in our parts list) to its busiest phase.
> 4. **If no 208 V circuit can be had, the transformer:** could CuDED-1 share the atomizer's supply, interlocked so
>    only one runs (a shared receptacle, a double-throw switch, or key-interlocked breakers)? Or could the fuses and
>    the primary breaker go from 40 to 60 A, with a small panel on the secondary, so both run at once?
> 5. **For whichever you'd do:** cost and lead time; a revision to R4939, an addition to FT-1's work order, or a new
>    one; and who designs, installs and inspects it.
> 6. **Also:** the clear widths of the room's door and the enclosure's strip doorway (CuDED-1's frame is 850 mm deep
>    and 1,600 mm tall); the floor's rated load where CuDED-1 would stand; whether the HVAC can take about
>    4–4.5 kW more with both machines running (7–9 kW if CuDED-1 needs a chiller of its own); and whether
>    the loose MC cable end with a wire nut on the enclosure's roof is live.
>
> We'd be glad to meet in the room again. Thank you.

## The plans in one table

What the twist-lock decides for CuDED-1. FT-1's laser and chiller circuits are in its work order in every row; its
laser wants a breaker of 20 A or less (IPG), so the twist-lock's 30 A suits only CuDED-1, the one machine that can use
a 30 A three-phase circuit. Written by [`circuits.py`](circuits.py):

<!-- allocation-table:start -->
| If Facilities finds | The DED | New spaces in 1PA, with FT-1's | The DED's circuit, estimate: model (expected); scaled to Facilities' Dec 17 figure | Added to FT-1's visit, scaled |
|---|---|---|---|---|
| the twist-lock is free | the twist-lock, route (b''): a JPT- or IPG-class laser | 3 (4) | $600-3,000 ($1,500); $850 | $750 |
| the twist-lock is taken | new 208 V 40 A two-pole, route (b'); 50 A for the BOM's Raycus | 5 (6) | $1,500-9,000 ($4,500); $2,000 | $2,000 |

In brackets: with the rest of FT-1 on a new 120 V circuit too, if 1PA-12 isn't free (A9). FT-1's work order (laser and chiller) is in every row. Estimates from public data (`circuits.py`), scaled by the ratio of Facilities' figure for FT-1's laser circuit to the model's for the same job; not quotes.
<!-- allocation-table:end -->

## The DED's routes in one table

What each route carries is from [`../design/power_budget.py`](../design/power_budget.py). Strict means every load at its
maximum, "JPT-class" a 1 kW laser drawing 3.0 kW from the wall, and "Raycus-class" one drawing 4.0 kW, as the BOM's
RFL-C1000 does. Written by [`routes.py`](routes.py):

<!-- routes-table:start -->
| Route | Carries (strict) | Both machines at once? | Facilities' cost, estimate (expected) | Lead time, estimate |
|---|---|---|---|---|
| (b'') The existing 120/208 V three-phase 30 A twist-lock, if its circuit is free | to 1,200 W JPT-class, 900 W Raycus-class | yes | $600-3,000 ($1,500) | 0.5-3 weeks |
| (b') A new 208 V 40 A two-pole circuit (with a neutral) from panel 1PA | to 1,050 W JPT-class, 800 W Raycus-class | yes | $1,500-9,000 ($4,500) | 2-8 weeks |
| (b'50) A new 208 V 50 A two-pole circuit (for the BOM's Raycus) | to 1,600 W JPT-class, 1,200 W Raycus-class | yes | $1,500-9,000 ($4,500) | 2-8 weeks |
| (b'60) A new 208 V 60 A two-pole circuit (for a 1.5 kW laser) | to 2,100 W JPT-class, 1,600 W Raycus-class | yes | $2,000-10,000 ($5,000) | 2-8 weeks |
| (c'1) One receptacle, two plugs: the DED shares the atomizer's IEC 60309 receptacle | to 1,750 W JPT-class, 1,300 W Raycus-class | no: interlocked | $150-1,000 ($600) | 0.5-2 weeks |
| (c'2) A double-throw safety switch after the VH362, and a second receptacle | to 2,300 W JPT-class, 1,750 W Raycus-class | no: interlocked | $3,500-12,000 ($7,500) | 3-10 weeks |
| (c'3) A panel on the secondary with key-interlocked breakers | to 1,750 W JPT-class, 1,300 W Raycus-class | no: interlocked | $9,500-22,500 ($15,500) | 4-12 weeks |
| (c'') Both at once on the 45 kVA: a panel on the secondary, 60 A fuses, a 60 A primary breaker | to 1,600 W JPT-class, 1,200 W Raycus-class | yes | $9,500-24,500 ($16,000) | 4-12 weeks |
<!-- routes-table:end -->

These are estimates from public electrical-contractor, wage and distributor data (`routes.py`, sources in
[`out/routes.md`](out/routes.md) §6), not quotes. Facilities' $1,000 for FT-1's laser circuit is 0.50 of the model's
expected cost for the same job (without the disconnect asked for later; 0.41 if it included it), so scaled the same
way the 208 V routes come to about $850 for the twist-lock (b''), $2,000 for a new 40 or 50 A circuit (b', b'50) and
$2,500 for 60 A (b'60) ([`out/circuits.md`](out/circuits.md) §4 and §5).
Facilities' answer to question 5 replaces them.

**What the answers change:** each answer has a key in `power_budget.py`'s `FACILITY` table (listed in
[`facilities-questions.md`](facilities-questions.md)). Change the key, then rerun `python custom-ded/design/power_budget.py`,
`python custom-ded/day0/routes.py` and `python custom-ded/day0/circuits.py`.
