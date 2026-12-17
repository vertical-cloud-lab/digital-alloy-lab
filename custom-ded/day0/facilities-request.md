# CB 154: a circuit for the copper DED's 1 kW laser (request to BYU Facilities, draft)

For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512), 2026-12-17. **Not sent; nobody has
been contacted.** A draft for Sterling to send, citing work order R4939, in the style of the LPBF's day-0 requests
(`desktop-lpbf/fast-track/day0/` on PR 294's branch). Every question, with its reason, is in
[`facilities-questions.md`](facilities-questions.md); the routes' sizing and estimates are in
[`out/routes.md`](out/routes.md).

**To:** BYU Physical Facilities, as a work order (design and construction work; R4939 was one), through the college's
facility manager. Facilities' [Electrical Shop](https://pf.byu.edu/electrical) does the work; its pages refuse the
runner (HTTP 403), so the route is from a search engine's copy, 2026-12-17.

**Send with it:** the chilled-water questions the LPBF drafted (`desktop-lpbf/fast-track/day0/chilled-water-questions.md`
on PR 294's branch), with the DED's numbers added (2.0 L/min typical, 3.8 L/min and 4.25 kW design), if the LPBF hasn't
sent them yet. One request for both machines saves Facilities two site visits.

**Ask for first:** question 1. If the twist-lock is free, the DED has its circuit for a JPT- or IPG-class 1 kW laser at
almost no cost, and the rest becomes a choice for later (a Raycus RFL-C1000, the BOM's laser, or a 1.5 kW one).

## The message

> **Subject:** CB 154 (work order R4939): power for a second laser machine, about 6.5–7.5 kVA
>
> We're planning a second laser machine in CB 154, beside the atomizer: a copper directed-energy-deposition (DED)
> cell with a 1 kW fiber laser. At full load it draws about 6.5 kVA with the lasers we're comparing, 7.5 kVA with the
> one in our parts list, continuously for builds of four hours or more. The laser is single-phase 200–240 V (most
> ask for 220 V ±10 %); the powder feeders are 120 V. It stands in the containment enclosure on four feet, about
> 625 kg. Separately, the desktop powder-bed machine has asked for circuit 1PA-3,5.
>
> From drawing E1.0 and short videos of the room we read: the atomizer's transformer is a 45 kVA unit (Federal Pacific
> T48LH40-45, 480 V to 400Y/231 V), fed through disconnect 1LH-2,4,6 and fused at 40 A on the secondary; there is a
> 30 A twist-lock receptacle marked "120/208V 3Ø 5W" in the sink backsplash; and the Type F receptacle on 1PA-3,5 was
> never installed. Please correct anything we have wrong. Could you tell us:
>
> 1. **The twist-lock:** which panel and breaker feed it, whether the circuit is dedicated and free, and what it was
>    installed for. Could our machine use it, extended in conduit to our spot if needed?
> 2. **Panel 1PA:** its voltage (208Y/120 V?) and a reading under load; its rating, load and spare spaces; and
>    whether it can take a new 2-pole 40 A circuit with a neutral (or 60 A, for a 1.5 kW laser) to our spot, alongside
>    1PA-3,5 for the powder-bed machine. If not 1PA, which panel?
> 3. **The transformer's feeder:** panel 1LH's rating and spare capacity, the size of breaker 1LH-2,4,6 and of the
>    conductors to the transformer, and whether the breaker could go to 60 A.
> 4. **The transformer's secondary:** the conductor size, the tap setting and voltage, and the listed rating of the
>    atomizer's red IEC 60309 receptacle. Could the 40 A fuses go to 60 A, with a small panel after the fused switch
>    feeding the atomizer (40 A) and our machine (30 A) at once?
> 5. **If our machine may share the atomizer's supply but never run at the same time,** which arrangement you'd
>    accept: one receptacle that either machine plugs into, a double-throw switch with a second receptacle, or two
>    breakers with a key interlock. The atomizer runs about 6 h at a time, at most three days a week.
> 6. **For each option you would do:** the cost, the lead time, whether it's a revision to R4939 or a new work order,
>    who designs, installs and inspects it, and whether a permit is needed.
> 7. **Also:** the clear width of the room's entrance door and of the enclosure's strip-door opening (our frame is
>    850 mm deep and 1,600 mm tall), and the floor's rated load where the machine would stand.
>
> We'd be glad to meet in the room. Thank you.

## The routes in one table

What each route carries is from [`../design/power_budget.py`](../design/power_budget.py): strict means every load at its
maximum, "JPT-class" a 1 kW laser drawing 3.0 kW from the wall and "Raycus-class" one drawing 4.0 kW, as the BOM's
RFL-C1000 does. Written by [`routes.py`](routes.py):

<!-- routes-table:start -->
| Route | Carries (strict) | Both machines at once? | Facilities' cost, estimate (expected) | Lead time, estimate |
|---|---|---|---|---|
| (b'') The existing 120/208 V three-phase 30 A twist-lock, if its circuit is free | to 1,200 W JPT-class, 900 W Raycus-class | yes | $400-2,500 ($1,500) | 0.5-3 weeks |
| (b') A new 208 V 40 A two-pole circuit (with a neutral) from panel 1PA | to 1,050 W JPT-class, 800 W Raycus-class | yes | $1,500-8,500 ($4,500) | 2-8 weeks |
| (b'60) A new 208 V 60 A two-pole circuit (for a 1.5 kW laser) | to 2,100 W JPT-class, 1,600 W Raycus-class | yes | $1,500-9,000 ($4,500) | 2-8 weeks |
| (c'1) One receptacle, two plugs: the DED shares the atomizer's IEC 60309 receptacle | to 2,300 W JPT-class, 1,750 W Raycus-class | no: interlocked | $150-1,000 ($600) | 0.5-2 weeks |
| (c'2) A double-throw safety switch after the VH362, and a second receptacle | to 2,300 W JPT-class, 1,750 W Raycus-class | no: interlocked | $3,500-11,000 ($7,000) | 3-10 weeks |
| (c'3) A panel on the secondary with key-interlocked breakers | to 2,300 W JPT-class, 1,750 W Raycus-class | no: interlocked | $9,500-22,500 ($15,500) | 4-12 weeks |
| (c'') Both at once on the 45 kVA: a panel on the secondary, 60 A fuses, a 60 A primary breaker | to 1,600 W JPT-class, 1,200 W Raycus-class | yes | $9,500-24,500 ($16,000) | 4-12 weeks |
<!-- routes-table:end -->

Estimates from public electrical-contractor, wage and distributor data (`routes.py`, sources in
[`out/routes.md`](out/routes.md) §6); not quotes. Facilities' answer to question 6 replaces them. In short: the
twist-lock, if free, costs about $1,500 or less; a new 208 V circuit about $4,500; sharing the atomizer's supply from
nothing (one receptacle) to about $15,500 (key-interlocked breakers); and both machines at once on the 45 kVA
transformer about $16,000, all expected values with wide ranges.

**What the answers change:** each answer has a key in `power_budget.py`'s `FACILITY` table (listed in
[`facilities-questions.md`](facilities-questions.md)); change it and rerun `python custom-ded/design/power_budget.py`
and `python custom-ded/day0/routes.py`.
