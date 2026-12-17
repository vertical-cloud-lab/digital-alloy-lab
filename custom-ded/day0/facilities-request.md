# CB 154: circuits for two laser machines, following up Facilities' Dec 17 visit (request to BYU Facilities, draft)

For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512), 2026-12-17. **Not sent; nobody has
been contacted.** A draft for Sterling to send, citing work order R4939, in the style of the LPBF's day-0 requests
(`desktop-lpbf/fast-track/day0/` on PR 294's branch). Every question, with its reason, is in
[`facilities-questions.md`](facilities-questions.md). Who gets which circuit is in [`out/circuits.md`](out/circuits.md),
and the DED's routes are in [`out/routes.md`](out/routes.md).

**Why both machines:** BYU Facilities (a staff member and an electrician) visited CB 154 on the morning of 2026-12-17.
The aluminum LPBF (FT-1, PR 294) and the copper DED (CuDED-1) both need circuits there. One message lets Facilities
plan both in one work order and one visit. FT-1's part is Facilities' work, outside FT-1's $35,000 hardware cap (PR 294's
`budget-35k/README.md`, "Cooling"), so the message asks for the two machines' costs to be split.

**To:** BYU Physical Facilities, as a follow-up to the visit, through the college's representative (below).
Facilities' [Electrical Shop](https://pf.byu.edu/electrical) does the work. PF's pages refuse the runner, so they were
read on 2026-12-17 through the lab's BYU network link (read-only):
- **The route is a work order** ([pf.byu.edu/wo](https://pf.byu.edu/wo), [FAQ](https://pf.byu.edu/wo/faq)). The
  college's representative files an online request, PF assigns a project administrator, and PF's designers and
  engineers prepare a preliminary design and a cost estimate. **Estimates are free**, and work over $800 typically
  gets one.
- **Over $5,000, the work needs approval** as a priority project of the college's dean or director and a vice
  president. Plans II–IV (about $6,500–8,500 for both machines, estimate) would likely need it, and plan I (about
  $5,000) is at the line. A request canceled after the estimate is charged 1 %.
- So ask for the estimate early: it costs nothing, and the approval step adds time to every plan's lead time.

**Send with it:** the one-line diagram, [`out/one-line.png`](out/one-line.png), which shows what is there and
what each plan adds; byu-vcl PR 441's floor plan
([`plan.png`](https://github.com/vertical-cloud-lab/byu-vcl/blob/32cb492/docs/lab-tour/electrical/plan.png)), which
shows where each item is; and the chilled-water questions the LPBF drafted
(`desktop-lpbf/fast-track/day0/chilled-water-questions.md` on PR 294's branch), with the DED's numbers (2.0 L/min
typical, 3.8 L/min and 4.25 kW design). FT-1 has since moved to a chiller of its own and put its chilled-water loop
on the later list, so for now the tie-in is the DED's request alone.

**Before sending:** read FT-1's chiller nameplate (or TEYU's manual) for its minimum circuit ampacity. If it's over
20 A, the chiller needs a 25 or 30 A circuit, not the 20 A asked for below ([`out/circuits.md`](out/circuits.md)
section 6).

**What the answers decide:** two of them pick the plan, namely whether 1PA-3,5 is live (question 2) and whether the
twist-lock is free (question 3). The visit may already have answered both (question 1).

## The message

> **Subject:** CB 154 (work order R4939): circuits for two laser machines, following up your visit of December 17
>
> Thank you for visiting CB 154 on December 17. We'd like to ask, in one work order, for circuits for two laser
> machines beside the atomizer:
>
> - **FT-1, a powder-bed machine with a 400 W fiber laser,** needs three circuits: a 208/240 V 15 A two-pole circuit
>   for the laser (label 200–240 V, 10 A; its maker wants a breaker of 20 A or less) with a lockable disconnect within
>   reach; a dedicated 120 V 20 A circuit for its chiller (TEYU CW-6000DN, up to 17.4 A at 110 V), or what the
>   nameplate calls for; and a 120 V 20 A circuit with nothing else on it for the rest (up to 15.2 A). About 6 kVA.
> - **CuDED-1, a copper directed-energy-deposition cell with a 1 kW fiber laser,** draws up to about 6.5 kVA (7.5 kVA
>   with the laser in our parts list) for builds of four hours or more: 200–240 V single-phase for the laser, 120 V
>   for the powder feeders. It weighs about 625 kg on four feet and is designed for building chilled water
>   (questions attached).
>
> The attached one-line diagram shows what we read from drawing E1.0 and short videos of the room, and what we're
> asking for: the atomizer's 45 kVA transformer (Federal Pacific T48LH40-45, fed from panel 1LH, fused at 40 A), a
> 30 A twist-lock marked "120/208V 3Ø 5W" at the sink, and a blank cover where E1.0 shows 1PA-3,5's receptacle.
> Please correct anything we have wrong. Could you tell us:
>
> 1. **What you found on the 17th:** panel 1PA's directory, rating, present load, spare spaces and voltage under
>    load; 1PA-3,5's breaker and where it ends; the twist-lock's panel and breaker.
> 2. **1PA-3,5 for FT-1's laser:** if it's live on a 15 or 20 A two-pole breaker, could it get the laser's receptacle
>    and a lockable disconnect at the blank box?
> 3. **The twist-lock for CuDED-1** (with a JPT- or IPG-class laser; it can't carry the one in our parts list): is
>    its circuit free and dedicated, what was it installed for, and is it on a GFCI breaker? Could it be extended
>    about 9 m into the enclosure to an L21-30R at our machine, on a standard breaker, with the sink's receptacle
>    blanked off?
> 4. **New circuits from 1PA,** or from whichever panel can take them: 120 V 20 A for FT-1's chiller; 1PA-12 (if the
>    printer it was drawn for isn't there) or a new 120 V 20 A circuit for the rest of FT-1; and whatever 1PA-3,5 and
>    the twist-lock can't cover: two-pole 15 A for FT-1's laser, or two-pole 40 A with a neutral for CuDED-1 (50 A
>    for the laser in our parts list, 60 A for a 1.5 kW one).
> 5. **Or the transformer, for CuDED-1:** could it share the atomizer's supply, interlocked so only one runs (a shared
>    receptacle, a double-throw switch, or key-interlocked breakers)? Or could the fuses and the primary breaker go
>    from 40 to 60 A, with a small panel on the secondary, so both run at once?
> 6. **For each option you'd do:** cost and lead time; a revision to R4939 or a new work order; who designs, installs
>    and inspects; and whether it needs a permit. Please price FT-1's part separately, since the two machines have
>    different budgets.
> 7. **Also:** the clear widths of the room's door and the enclosure's strip doorway (CuDED-1's frame is 850 mm deep
>    and 1,600 mm tall); the floor's rated load where CuDED-1 would stand; whether the HVAC can take about
>    4–4.5 kW more with both machines running (7–9 kW if CuDED-1 needs a chiller of its own); and whether
>    the loose MC cable end with a wire nut on the enclosure's roof is live.
>
> We'd be glad to meet in the room again. Thank you.

## The plans in one table

Who gets which circuit, depending on what Facilities finds. FT-1's laser goes on 1PA-3,5: IPG wants a breaker of
20 A or less, and the twist-lock's 30 A is too big. The twist-lock goes to the DED, the only machine that can use a 30 A
three-phase circuit. Written by [`circuits.py`](circuits.py):

<!-- allocation-table:start -->
| If Facilities finds | FT-1's laser | FT-1's chiller | The DED | New spaces in 1PA | Both, one visit, estimate (expected) |
|---|---|---|---|---|---|
| 1PA-3,5 is live, and the twist-lock is free | 1PA-3,5 | new 120 V 20 A | the twist-lock, route (b''): a JPT- or IPG-class laser | 1 (2) | $2,000-10,000 ($5,000; $6,500) |
| 1PA-3,5 is live; the twist-lock is taken | 1PA-3,5 | new 120 V 20 A | new 208 V 40 A two-pole, route (b'); 50 A for the BOM's Raycus | 3 (4) | $2,500-15,500 ($7,500; $9,000) |
| 1PA-3,5 isn't there or is taken; the twist-lock is free | new 208 V 15 A two-pole | new 120 V 20 A | the twist-lock, route (b''): a JPT- or IPG-class laser | 3 (4) | $2,000-13,000 ($6,500; $8,000) |
| neither | new 208 V 15 A two-pole | new 120 V 20 A | new 208 V 40 A two-pole, route (b'); 50 A for the BOM's Raycus | 5 (6) | $3,000-18,500 ($8,500; $10,500) |

In brackets: with the rest of FT-1 on a new 120 V circuit too, if 1PA-12 isn't free. Estimates from public data (`circuits.py`), not quotes; Facilities' own figures replace them.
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
[`out/routes.md`](out/routes.md) §6), not quotes. Facilities' answer to question 6 replaces them.

**What the answers change:** each answer has a key in `power_budget.py`'s `FACILITY` table (listed in
[`facilities-questions.md`](facilities-questions.md)). Change the key, then rerun `python custom-ded/design/power_budget.py`,
`python custom-ded/day0/routes.py` and `python custom-ded/day0/circuits.py`.
