# Desktop LPBF: the Pareto front for the machine BYU only assembles

This is the synthesis of the Pareto study on PR 294 (dispatch comment 7644314465, synthesis request 7657753724). It
puts the nine child runs on one front, together with the fast-track merges of 2026-12-12 and the requirements audit.
The objectives are ranked the way the request ranks them:

1. **Safety first, never traded away.** A design is on the front only if it passes the strict safety gate
   (`safety/gate.py` 1.15, which fails closed). The safety kit (#412, trimmed on 2026-12-13 for a sealed Class 1
   machine) is in every point's bill.
2. **Printing a real part**, as a function score from 0 to 1. It is a weighted geometric mean of eight sub-scores,
   each from a simulation or a data sheet (coupon 0.30, process 0.15, shear 0.15, layer 0.15, frame 0.10, sheet 0.05,
   fume 0.05, O2 0.05).
3. **Weeks to first print**, in working weeks from a Monday Dec 14 order, with Dec 24, 25 and 31, Jan 1 and Jan 18
   off. The goal is 3 and the threshold is 6.
4. **Price, all-in**, with a $35,000 threshold: bought and made parts, sales tax, shipping, argon, powder and
   consumables for about five builds, labor at $30/h as its own line, and a 10 % contingency (R-ALLIN). CB 154's
   facility work (the circuits, the cooling work, the exhaust run and the field evaluation) is listed apart, as
   R-FACILITY-APART asks, and the tables also give the total with it. Every price here is rounded to the nearest
   $500.

The front ranks on that all-in (`pobj` in [`run_front.py`](front/run_front.py)), and a tie on it goes to the design
with less facility work. Ranked on the total with facility work instead (`FRONT_PRICE_WITH_FACILITY=1`, as the 19:39
run was), the front has 50 points: these 42, and 8 more L1v3 points. Those 8 drop out here because the water-cooled
L1's Facilities tie-in now counts as facility work, so the L1 points beat them on the all-in.

"BYU only assembles" means every machined or cut part comes from an outside vendor, with no BYU shop time. BYU's
own hands make only small lab parts: four Macor standoffs cut and lapped from a bought rod (MK-03s), on the T3
points the T3 well block's standoffs from the same rod (MK-24s), and two prints on the lab's H2D on every point
(MK-17b and MK-18a). The laser the request
names is the 120 V, 300 W IPG YLR-300-AC on CB 154's circuits. It is in the run new (L1v1) and used (L1v2), with a
used 200 W YLR-200-AC (L1v3) as the other 120 V unit, next to the 208 V used lasers the fast track already had.

Everything below comes from [`front/`](front/): [`run_front.py`](front/run_front.py) (the sweep),
[`evaluate.py`](front/evaluate.py) (one design's price, weeks, function and gate),
[`requirements_check.py`](front/requirements_check.py), [`sensitivities.py`](front/sensitivities.py),
[`knee.py`](front/knee.py), [`video_configs.py`](front/video_configs.py), [`synthesis_plot.py`](front/synthesis_plot.py)
and [`synthesis_readme.py`](front/synthesis_readme.py). The last one writes this file's tables from the CSVs.

## The answer

<!-- BEGIN headline -->
Run of 2026-12-13 01:43 UTC: **380,211 designs where BYU only assembles, 207,361 pass the strict safety gate, 42 on the front** (all assembled; no bought machine is on it). With BYU's shop allowed as well, the run has 887,091 designs and 55 front points ([`front/with_shop/`](front/with_shop/)).

- **The pick once the requirements are applied:** [`L1-box-d40_then_t3-mix_cheap-gasr110-slit15-g4b-outside-d100-circC-c2`](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md), function 0.97, **6.7 weeks** to first E8 bars (4.7-15.1), **$75,500 all-in** ($60,500-$92,000) with CB 154's facility work apart; $85,000 with it.
- **The fastest real part, with the requirements applied:** [`L1-box-d40-gasr47-slit15-g3-outside-d508-circC-c2`](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md), function 0.75, 6.2 weeks to first coupons on the Ø40 plate, $66,500 all-in ($76,000 with facility work). Without R-USED-OK, [`L1c-box-d40-gasr47-slit15-g3-outside-d508-circC-c2`](front/bom/L1c-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) is 0.1 weeks faster, at $78,500 all-in, but its laser (L1c) has no return window or guarantee.
- **The knee by the optimizer's own rule** (nearest the ideal corner): [`L1-box-d40_then_t3-mix_cheap-gasbo-slit15-g4b-outside-d100-circC-c2`](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md), 6.7 weeks, $75,000 all-in, function 0.95. Its gas case isn't mesh-converged (below), so the pick above swaps in the gas run's recipe.
- **Fastest on the front:** [`L1c-box-d40-gas32-slit15-g3-outside-d508-circC-c2`](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md), 6.1 weeks, $77,500 all-in. **Cheapest:** [`L1v2-box-d40-gas32-slit15-g3-outside-d508-circC-c1`](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md), $63,500 all-in ($71,500 with facility work), 8.9 weeks.
<!-- END headline -->

- **Nothing on the front meets either threshold.** No design that passes the gate reaches first print in 6 weeks at
  its expected end, or costs under $35,000. The 3-week goal is out of reach even at the low end, where the best is
  4.2 weeks. The cheapest point is $63,500 all-in ($71,500 with facility work). The pick's bought parts alone are
  $34,500–48,500 at listing prices: the lean FT-1's own $21,000–28,000, the safety kit's $4,000–7,500, and the bed,
  the cooling loop and the rest. That is before tax, labor, contingency and facility work
  ([§ Price](#price-why-nothing-is-near-35000)).
- **The pick is the used 400 W laser (L1), Ø40 coupons first, then the T3 bed for three sub-size E8 bars.** It is
  the used YLR-400-SM-EOS from OCO with a 30-day guarantee, water-cooled from the building's chilled water, on
  208 V under plan C (no new circuit). It goes in the stock NEMA 4X box with argon flow purge, on the Thorlabs piston
  stage, with #413's re-cut hopper and the braced gantry (g4b). It uses the gas run's 110 L/min T3 recipe and the
  EKSMA dump, buys every machined and cut part outside (BYU's hands make only the Macor standoffs and two H2D
  prints), pre-books the field evaluation, and has two people on each assembly day.
  Its first E8 bars come at 6.7 weeks. Its Ø40 coupons come first, at about 6.2 weeks, but on the drawn MK-11
  nozzle, whose 32 L/min case misses R-PART-GAS at the bed's rim; the run scores only the T3 stage of a Ø40-then-T3
  point. So those coupons are a shakedown, and the bars are the real part. The gas run's Ø40 recipe nozzle (GZD40,
  about $140–270 more with tax, with 1–2 hours to redraw MK-11a) would make the coupons a real part too; it is a cheap add, though
  the run doesn't score it.
- **The optimizer's own knee is the same machine on the BO gas case,** about $1,000 cheaper. But that case's sheet covers
  only 67 % of the bars on the medium mesh, and the request ranks a real part above weeks and price, so R-PART-GAS is
  judged on the worst mesh. The pick swaps in the gas run's mesh-checked recipe.
- **The 120 V YLR-300-AC isn't the pick.** Used (L1v2, an as-is import on a purchase order), it is the cheapest
  point, at 8.9 weeks with one person. With two it reaches 7.9 weeks, off the front: the purchase order and the
  import put it 1.7 weeks after L1 on the same design. A new one (L1v1) is about 18.5 weeks out. The other 120 V
  unit, a used 200 W YLR-200-AC (L1v3, an unverified eBay listing), reaches 6.7 weeks but its front points score at
  most 0.70 there (0.61 on the drawn Ø40 gas case, 0.70 on the gas run's recipe; a welded-frame L1v3 design scores
  0.73 at those weeks but an L1 point beats it), and at up to $6,500 with tax it is
  over a card's $3,500 (R-CARDS-POS) ([§ The 120 V laser](#the-120-v-ylr-300-ac)).
- **BYU's shop would help mainly by freeing Xometry's card order.** With the shop allowed
  ([`front/with_shop/`](front/with_shop/front.csv), 887,091 designs), the front has 55 points: 38 of the 42 here and
  17 with 42 shop hours. Eight of the 17 are T3-first designs with every T3 piece at Xometry. With the shop making the
  other parts, Xometry's only order is the T3 pieces ($2,783), on a card on day 0, so their first E8 bars come at
  6.3 weeks (L1c) and 6.5 (L1, $76,000–79,500 all-in), against the pick's 6.7. They push the four L1c Ø40-then-T3
  points off. The other nine are one-person builds 0.4 weeks before their assemble-only twins (7.0 against 7.4 weeks
  to coupons, 7.7 against 8.1 to bars) at under $500 more. (Before the safety kit was trimmed on 2026-12-13, the eight
  were at 6.4 and 6.6 weeks and the nine 0.1 weeks ahead. The trim moves these shop points, not the assemble-only
  ones.) None of the 17 meets R-BYU-ASSEMBLES, so the pick stays.
- **Three things each hold the pick's first print at days 19.5–23.5, so pulling in any one alone doesn't move it:**
  Facilities' cooling tie-in, EKSMA's out-of-stock dump and the field evaluation. With all three pulled in and the used laser passing its acceptance test, the fastest real part reaches **5.3 weeks** and the pick
  **5.7** ([§ Getting under 6 weeks](#getting-under-6-weeks)).
- **OSH Cut pickup changes no point's weeks,** and neither does a re-cut after fit-up. The flat parts have eight or
  more working days of slack, and the low end's path runs through machined parts, which OSH Cut doesn't make
  ([§ OSH Cut](#osh-cut-pickup-re-cuts-and-moving-parts)).
- **BYU's card limit takes the T3-first points off the front.** Until the 21:21 run, the model placed two card orders
  with Xometry on day 0: the made parts ($2,603) and its share of the T3 pieces. The fast track's own order rule is
  one order a vendor, and a purchase order of 10–14 working days once the goods reach $3,201 at the high price (a
  card's $3,500 less tax and $60 of shipping). Under it, the T3 pieces now go in their own card order a week later,
  or on a PO if they alone are over ([`card_rule`](front/evaluate.py)). On the fastest mix, Xometry's share is
  $3,239, $38 over, so it goes on a PO. Its 8 T3-first points go from 6.4–6.6 weeks to 8.2–8.4 and leave the front,
  and four L1c Ø40-then-T3 points join it. The fastest T3-first designs in the run are now 7.3 weeks (L1c, every
  T3 piece at Xometry, from $87,500 all-in, function up to 0.98) and 7.5 (L1). The pick's expected weeks don't
  move, because its T3 pieces aren't needed until after the Ø40 coupons, but its low end goes from 4.5 to 4.7 weeks. "A week later" is the week `mock_orders.py`
  puts between a vendor's stage orders; its `STAGGER` table puts FT-1T3's own order on day 10, two weeks after the
  made parts. Read that way, the pick's low end is 5.7 weeks and its expected weeks are still 6.7
  ([`front/sensitivities.md`](front/sensitivities.md)).
  - A third review found the T3 pieces' arrival added on top of the T3 heaters' delivery (2–4 days), because the
    heaters were gated on the pieces, and the cube's pieces on top of the cube frame's. Both now run alongside. That
    takes 0.4 weeks off the low ends of the nine two-person Ø40-then-T3 points (the one-person ones wait on their
    Ø40 coupons) and up to 0.6 weeks off the T3-first designs (0.6 for three in four of them), and moves no front
    point's expected weeks. The cube designs, none of them on the front, gain up to 1.8 weeks at the low end. That
    follows Xometry's quote, which prices the cube's top and bottom plates (MK-13, MK-14) in its own 6061; if they
    must be cut from Ideal Vacuum's blanks, as their drawing says, they wait on the cube frame as before.
  - **What the rule costs** ([`front/whatif_card.md`](front/whatif_card.md): three what-ifs over the 25,920 safe T3-first
    designs on the outside routes, the third over the 8,640 on the fastest mix; none of them a level of the run):
    - If purchasing let Xometry's two orders go as one card order on day 0 (about $5,400 of goods), the T3-first
      designs would come to 6.4 weeks (L1c) and 6.6 (L1). Eight would join the front and the four L1c Ø40-then-T3
      points would leave. The knee, and the knee with the requirements applied, stay. The fastest E8 bars with the
      requirements applied would be a T3-first L1 on the 110 L/min recipe (6.6 weeks, $77,500 all-in, function
      0.97), 0.1 weeks before the pick for about $2,000 more. BYU's shop route frees the order the same way (above).
    - Ordering the T3 pieces first and Xometry's made parts a week later is slower (7.4 weeks at best), since FT-0
      waits on the made parts. No point joins.
    - The fastest mix could be kept on a card at the same arrival: MK-06c's 21 days set its arrival, and MK-24 at
      Xometry's 21-day tier is $432 less than expedited. It would still go a week behind the made-part order, so its
      T3-first points would come to 6.8–7.0 weeks. None would rejoin the front: each scores the same as its
      Ø40-then-T3 twin, which is sooner and costs less.
- **The cabinet's right-sized supplies are machine parts.** They (EL-PSU-RIGHT, $420 with tax) had been counted with
  CB 154's facility work. Moving them into the all-in adds about $500 to every assembled design, so it changes no
  ranking among them.

## The plot

![The front: function score and price against weeks to first print](front/synthesis_front.png)

Both panels have weeks on the x axis: function score on the left, all-in price on the right. Each colored point is on
the front, grouped by laser: the used 400 W L1, the air-cooled used L1c, and the used 120 V units (L1v2's YLR-300-AC
and L1v3's 200 W YLR-200-AC). Gray points are designs that pass the gate but are dominated. ★ is the pick once the
requirements are applied, ◆ the fastest real part, and ○ the optimizer's own knee. The dashed lines are the 3-week
goal and the 6-week threshold, and the solid line is $35,000. The run's own plot, colored by price, is
[`front/front.png`](front/front.png).

## The front

Every point on the front, sorted by expected weeks. Each number links to where it comes from:

- **Function** links to the point's sub-scores, each with its simulation (OpenFOAM, CalculiX, LAMMPS DEM, the
  process window) or data sheet.
- **Weeks** links to its critical chains (early, expected and late) with each task's day.
- **Price** links to its all-in lines, each with its source and status (quote, data sheet or estimate).
- **With facility work** links to the BOM's CSV, which has every line's vendor, status and source.

"Facility work" is CB 154's circuits, the cooling work, the exhaust run and the field evaluation, with their
contingency. ⭐ marks the
pick; "(knee)" marks the optimizer's knee.

<!-- BEGIN front -->
| # | Point (its BOM) | Laser | Bed | Gas | Frame | Crew | Safety | Function | Weeks: low / **exp** / high | All-in, facility work apart: low / **exp** / high | Facility work, exp. | With facility work, exp. | Hard thresholds failed | Goals and preferences missed |
|---:|---|---|---|---|---|---:|---|---:|---|---|---:|---:|---|---|
| 1 | [`L1c-box-d40-gas32-slit15-g3-outside-d508-circC-c2`](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | L1c | Ø40 | Ø40 as drawn, 32 L/min | g3, 43 Hz | 2 | pass | [0.66](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.1** / 14.4](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$63,000 / **$77,500** / $104,000](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $8,000 | [$85,500](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 2 | [`L1c-box-d40-gas32-slit15-g4b-outside-d508-circC-c2`](front/bom/L1c-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md) | L1c | Ø40 | Ø40 as drawn, 32 L/min | g4b, 55 Hz | 2 | pass | [0.69](front/bom/L1c-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.1** / 14.4](front/bom/L1c-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$63,500 / **$78,000** / $104,500](front/bom/L1c-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $8,000 | [$86,000](front/bom/L1c-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 3 | [`L1c-box-d40-gasr47-slit15-g3-outside-d508-circC-c2`](front/bom/L1c-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | L1c | Ø40 | Ø40 recipe, 47 L/min | g3, 43 Hz | 2 | pass | [0.75](front/bom/L1c-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.1** / 14.4](front/bom/L1c-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$63,500 / **$78,500** / $105,500](front/bom/L1c-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $8,000 | [$86,500](front/bom/L1c-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 4 | [`L1c-box-d40-gasr47-slit15-g4b-outside-d508-circC-c2`](front/bom/L1c-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md) | L1c | Ø40 | Ø40 recipe, 47 L/min | g4b, 55 Hz | 2 | pass | [0.78](front/bom/L1c-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.1** / 14.4](front/bom/L1c-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$63,500 / **$78,500** / $106,000](front/bom/L1c-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $8,000 | [$87,000](front/bom/L1c-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 5 | [`L1c-box-d40-gasr47-slit15-welded-outside-d508-circC-c2`](front/bom/L1c-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md) | L1c | Ø40 | Ø40 recipe, 47 L/min | welded, 75 Hz (est.) | 2 | pass | [0.79](front/bom/L1c-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.1** / 14.4](front/bom/L1c-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$64,000 / **$80,000** / $108,500](front/bom/L1c-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $8,000 | [$88,500](front/bom/L1c-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 6 | [`L1-box-d40-gas32-slit15-g3-outside-d508-circC-c2`](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | L1 | Ø40 | Ø40 as drawn, 32 L/min | g3, 43 Hz | 2 | pass | [0.66](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.2** / 14.4](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$53,000 / **$65,500** / $79,500](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $9,500 | [$75,000](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 7 | [`L1-box-d40-gas32-slit15-g4b-outside-d508-circC-c2`](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md) | L1 | Ø40 | Ø40 as drawn, 32 L/min | g4b, 55 Hz | 2 | pass | [0.69](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.2** / 14.4](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$53,000 / **$66,000** / $80,000](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $9,500 | [$75,500](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 8 | [`L1-box-d40-gasr47-slit15-g3-outside-d508-circC-c2`](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | L1 | Ø40 | Ø40 recipe, 47 L/min | g3, 43 Hz | 2 | pass | [0.75](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.2** / 14.4](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$53,500 / **$66,500** / $81,000](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $9,500 | [$76,000](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 9 | [`L1-box-d40-gasr47-slit15-g4b-outside-d508-circC-c2`](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md) | L1 | Ø40 | Ø40 recipe, 47 L/min | g4b, 55 Hz | 2 | pass | [0.78](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.2** / 14.4](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$53,500 / **$67,000** / $81,500](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $9,500 | [$76,500](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 10 | [`L1-box-d40-gasr47-slit15-welded-outside-d508-circC-c2`](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md) | L1 | Ø40 | Ø40 recipe, 47 L/min | welded, 75 Hz (est.) | 2 | pass | [0.79](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.2** / 14.4](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$54,000 / **$68,500** / $84,000](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $9,500 | [$78,000](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 11 | [`L1c-box-d40_then_t3-mix_cheap-gasbo-slit15-g3-outside-d100-circC-c2`](front/bom/L1c-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md) | L1c | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 2 | pass | [0.91](front/bom/L1c-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.7 / **6.6** / 15.1](front/bom/L1c-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$69,500 / **$86,000** / $114,500](front/bom/L1c-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $8,000 | [$94,000](front/bom/L1c-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-USED-OK |
| 12 | [`L1c-box-d40_then_t3-mix_cheap-gasbo-slit15-g4b-outside-d100-circC-c2`](front/bom/L1c-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md) | L1c | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g4b, 55 Hz | 2 | pass | [0.95](front/bom/L1c-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.7 / **6.6** / 15.1](front/bom/L1c-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$70,000 / **$86,500** / $115,000](front/bom/L1c-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $8,000 | [$94,500](front/bom/L1c-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-USED-OK |
| 13 | [`L1c-box-d40_then_t3-mix_cheap-gasr110-slit15-g4b-outside-d100-circC-c2`](front/bom/L1c-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md) | L1c | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | g4b, 55 Hz | 2 | pass | [0.97](front/bom/L1c-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.7 / **6.6** / 15.1](front/bom/L1c-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$70,500 / **$87,000** / $116,000](front/bom/L1c-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $8,000 | [$95,500](front/bom/L1c-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-LASER-DEFAULT, R-USED-OK |
| 14 | [`L1c-box-d40_then_t3-mix_cheap-gasr110-slit15-welded-outside-d100-circC-c2`](front/bom/L1c-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.md) | L1c | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | welded, 75 Hz (est.) | 2 | pass | [0.98](front/bom/L1c-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.7 / **6.6** / 15.1](front/bom/L1c-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$71,000 / **$88,500** / $118,500](front/bom/L1c-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $8,000 | [$97,000](front/bom/L1c-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-LASER-DEFAULT, R-USED-OK |
| 15 | [`L1-box-d40_then_t3-mix_cheap-gasbo-slit15-g3-outside-d100-circC-c2`](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md) | L1 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 2 | pass | [0.91](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.7 / **6.7** / 15.1](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$59,500 / **$74,500** / $90,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $9,500 | [$84,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 16 | [`L1-box-d40_then_t3-mix_cheap-gasbo-slit15-g4b-outside-d100-circC-c2`](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md) (knee) | L1 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g4b, 55 Hz | 2 | pass | [0.95](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.7 / **6.7** / 15.1](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$60,000 / **$75,000** / $91,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $9,500 | [$84,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 17 | [`L1-box-d40_then_t3-mix_cheap-gasr110-slit15-g4b-outside-d100-circC-c2`](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md) ⭐ | L1 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | g4b, 55 Hz | 2 | pass | [0.97](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.7 / **6.7** / 15.1](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$60,500 / **$75,500** / $92,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $9,500 | [$85,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 18 | [`L1-box-d40_then_t3-mix_cheap-gasr110-slit15-welded-outside-d100-circC-c2`](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.md) | L1 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | welded, 75 Hz (est.) | 2 | pass | [0.98](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.7 / **6.7** / 15.1](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$61,000 / **$77,000** / $94,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $9,500 | [$86,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 19 | [`L1v3-box-d40-gas32-slit15-g3-outside-d508-circC-c2`](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | L1v3 | Ø40 | Ø40 as drawn, 32 L/min | g3, 43 Hz | 2 | pass | [0.61](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.7** / 14.4](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$49,500 / **$65,500** / $84,000](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $8,000 | [$74,000](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 20 | [`L1v3-box-d40-gasr47-slit15-g3-outside-d508-circC-c2`](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | L1v3 | Ø40 | Ø40 recipe, 47 L/min | g3, 43 Hz | 2 | pass | [0.70](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.7** / 14.4](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$50,000 / **$66,500** / $85,500](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $8,000 | [$74,500](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 21 | [`L1v3-box-d40_then_t3-mix_cheap-gasbo-slit15-g3-outside-d100-circC-c2`](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md) | L1v3 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 2 | pass | [0.84](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.7 / **7.2** / 15.1](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$56,000 / **$74,500** / $94,500](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#the-prices-lines-low--expected--high) | $8,000 | [$82,500](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-USED-OK |
| 22 | [`L1-box-d40-gas32-slit15-g3-outside-d508-circC-c1`](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) | L1 | Ø40 | Ø40 as drawn, 32 L/min | g3, 43 Hz | 1 | pass | [0.66](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.4** / 15.4](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$51,500 / **$64,000** / $77,000](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $9,500 | [$73,500](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 23 | [`L1-box-d40-gas32-slit15-g4b-outside-d508-circC-c1`](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md) | L1 | Ø40 | Ø40 as drawn, 32 L/min | g4b, 55 Hz | 1 | pass | [0.69](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.4** / 15.4](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$52,000 / **$64,000** / $77,500](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $9,500 | [$73,500](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 24 | [`L1-box-d40-gasr47-slit15-g3-outside-d508-circC-c1`](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) | L1 | Ø40 | Ø40 recipe, 47 L/min | g3, 43 Hz | 1 | pass | [0.75](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.4** / 15.4](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$52,000 / **$64,500** / $78,500](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $9,500 | [$74,000](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 25 | [`L1-box-d40-gasr47-slit15-g4b-outside-d508-circC-c1`](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md) | L1 | Ø40 | Ø40 recipe, 47 L/min | g4b, 55 Hz | 1 | pass | [0.78](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.4** / 15.4](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$52,500 / **$65,000** / $79,000](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $9,500 | [$74,500](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 26 | [`L1-box-d40-gasr47-slit15-welded-outside-d508-circC-c1`](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md) | L1 | Ø40 | Ø40 recipe, 47 L/min | welded, 75 Hz (est.) | 1 | pass | [0.79](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.4** / 15.4](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$52,500 / **$66,500** / $81,500](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $9,500 | [$76,000](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 27 | [`L1v3-box-d40-gas32-slit15-g3-outside-d508-circC-c1`](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) | L1v3 | Ø40 | Ø40 as drawn, 32 L/min | g3, 43 Hz | 1 | pass | [0.61](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.9** / 15.4](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$48,000 / **$63,500** / $81,500](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $8,000 | [$72,000](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 28 | [`L1v3-box-d40-gasr47-slit15-g3-outside-d508-circC-c1`](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) | L1v3 | Ø40 | Ø40 recipe, 47 L/min | g3, 43 Hz | 1 | pass | [0.70](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.9** / 15.4](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$48,500 / **$64,500** / $83,000](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $8,000 | [$73,000](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 29 | [`L1-box-d40_then_t3-mix_cheap-gasbo-slit15-g3-outside-d100-circC-c1`](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md) | L1 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 1 | pass | [0.91](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.3 / **8.1** / 16.4](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$58,000 / **$72,500** / $87,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $9,500 | [$82,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 30 | [`L1-box-d40_then_t3-mix_cheap-gasbo-slit15-g4b-outside-d100-circC-c1`](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md) | L1 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g4b, 55 Hz | 1 | pass | [0.95](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.3 / **8.1** / 16.4](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$58,500 / **$72,500** / $88,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $9,500 | [$82,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 31 | [`L1-box-d40_then_t3-mix_cheap-gasr110-slit15-g4b-outside-d100-circC-c1`](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md) | L1 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | g4b, 55 Hz | 1 | pass | [0.97](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.3 / **8.1** / 16.4](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$59,000 / **$73,500** / $89,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $9,500 | [$83,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 32 | [`L1-box-d40_then_t3-mix_cheap-gasr110-slit15-welded-outside-d100-circC-c1`](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md) | L1 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | welded, 75 Hz (est.) | 1 | pass | [0.98](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.3 / **8.1** / 16.4](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$59,500 / **$75,000** / $92,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $9,500 | [$84,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 33 | [`L1v3-box-d40_then_t3-mix_cheap-gasbo-slit15-g3-outside-d100-circC-c1`](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md) | L1v3 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 1 | pass | [0.84](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.3 / **8.6** / 16.4](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$54,500 / **$72,000** / $92,000](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $8,000 | [$80,500](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-USED-OK |
| 34 | [`L1v2-box-d40-gas32-slit15-g3-outside-d508-circC-c1`](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) | L1v2 | Ø40 | Ø40 as drawn, 32 L/min | g3, 43 Hz | 1 | pass | [0.66](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [5.2 / **8.9** / 15.4](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$50,000 / **$63,500** / $80,000](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $8,000 | [$71,500](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 35 | [`L1v2-box-d40-gas32-slit15-g4b-outside-d508-circC-c1`](front/bom/L1v2-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md) | L1v2 | Ø40 | Ø40 as drawn, 32 L/min | g4b, 55 Hz | 1 | pass | [0.69](front/bom/L1v2-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [5.2 / **8.9** / 15.4](front/bom/L1v2-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$50,500 / **$64,000** / $80,500](front/bom/L1v2-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $8,000 | [$72,000](front/bom/L1v2-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 36 | [`L1v2-box-d40-gasr47-slit15-g3-outside-d508-circC-c1`](front/bom/L1v2-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) | L1v2 | Ø40 | Ø40 recipe, 47 L/min | g3, 43 Hz | 1 | pass | [0.75](front/bom/L1v2-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [5.2 / **8.9** / 15.4](front/bom/L1v2-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$50,500 / **$64,500** / $81,500](front/bom/L1v2-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $8,000 | [$72,500](front/bom/L1v2-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 37 | [`L1v2-box-d40-gasr47-slit15-g4b-outside-d508-circC-c1`](front/bom/L1v2-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md) | L1v2 | Ø40 | Ø40 recipe, 47 L/min | g4b, 55 Hz | 1 | pass | [0.78](front/bom/L1v2-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [5.2 / **8.9** / 15.4](front/bom/L1v2-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$51,000 / **$65,000** / $82,000](front/bom/L1v2-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $8,000 | [$73,000](front/bom/L1v2-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 38 | [`L1v2-box-d40-gasr47-slit15-welded-outside-d508-circC-c1`](front/bom/L1v2-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md) | L1v2 | Ø40 | Ø40 recipe, 47 L/min | welded, 75 Hz (est.) | 1 | pass | [0.79](front/bom/L1v2-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [5.2 / **8.9** / 15.4](front/bom/L1v2-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$51,000 / **$66,500** / $84,500](front/bom/L1v2-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $8,000 | [$74,500](front/bom/L1v2-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 39 | [`L1v2-box-d40_then_t3-mix_cheap-gasbo-slit15-g3-outside-d100-circC-c1`](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md) | L1v2 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 1 | pass | [0.91](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.6 / **9.6** / 16.4](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$56,500 / **$72,000** / $90,500](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $8,000 | [$80,000](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-USED-OK |
| 40 | [`L1v2-box-d40_then_t3-mix_cheap-gasbo-slit15-g4b-outside-d100-circC-c1`](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md) | L1v2 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g4b, 55 Hz | 1 | pass | [0.95](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.6 / **9.6** / 16.4](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$57,000 / **$72,500** / $91,000](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $8,000 | [$80,500](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-USED-OK |
| 41 | [`L1v2-box-d40_then_t3-mix_cheap-gasr110-slit15-g4b-outside-d100-circC-c1`](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md) | L1v2 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | g4b, 55 Hz | 1 | pass | [0.96](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.6 / **9.6** / 16.4](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$57,500 / **$73,500** / $92,500](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $8,000 | [$81,500](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-USED-OK |
| 42 | [`L1v2-box-d40_then_t3-mix_cheap-gasr110-slit15-welded-outside-d100-circC-c1`](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md) | L1v2 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | welded, 75 Hz (est.) | 1 | pass | [0.97](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.6 / **9.6** / 16.4](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$58,000 / **$75,000** / $95,000](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md#the-prices-lines-low--expected--high) | $8,000 | [$83,000](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-USED-OK |
<!-- END front -->

## The picks, and what would change them

Each scenario re-evaluates the picks with one fact changed, in a fresh process
([`front/sensitivities.md`](front/sensitivities.md)). Changes are in expected weeks, with the high end noted when it
moves, and in the expected all-in. A change to facility work is noted separately.

<!-- BEGIN picks -->
| Scenario | [knee, requirements applied](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md) | [fastest real part](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | [knee (optimizer's rule)](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md) | [fastest](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | [cheapest](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) |
|---|---|---|---|---|---|
| **The plan** (weeks low / exp / high; all-in expected, and with facility work) | 4.7 / **6.7** / 15.1; $75,500 ($85,000) | 4.2 / **6.2** / 14.4; $66,500 ($76,000) | 4.7 / **6.7** / 15.1; $75,000 ($84,500) | 4.2 / **6.1** / 14.4; $77,500 ($85,500) | 5.2 / **8.9** / 15.4; $63,500 ($71,500) |
| OSH Cut shipped, not picked up | no change | no change | no change | no change | no change |
| a re-cut after fit-up, picked up | no change | no change | no change | no change | no change |
| the re-cut shipped | no change | no change | no change | no change | no change |
| LSO asks for the curtain (S9a) before full power | +0.00 wk, +$3,000 | +0.00 wk, +$3,000 | +0.00 wk, +$3,000 | +0.00 wk, +$3,000 | +0.00 wk, +$3,000 |
| LSO asks for the PLSP-02 (S9b) before full power | +4.60 wk (low +4.1) (high +0.7), +$4,500 | +4.60 wk (low +4.3) (high +0.7), +$4,500 | +4.60 wk (low +4.1) (high +0.7), +$4,500 | +4.58 wk (low +4.3) (high +0.7), +$4,500 | +2.90 wk (low +3.8) (high +0.7), +$4,500 |
| the PLSP-02 for service only | +0.00 wk, +$4,500 | +0.00 wk, +$4,500 | +0.00 wk, +$4,500 | +0.00 wk, +$4,500 | +0.00 wk, +$4,500 |
| LSO asks for the lit door sign | +0.00 wk, +$500 | +0.00 wk, +$500 | +0.00 wk, +$500 | +0.00 wk, +$500 | +0.00 wk, +$500 |
| 3 on the cabinet | +0.00 wk (high -0.6) | +0.00 wk (high -0.6) | +0.00 wk (high -0.6) | +0.00 wk (high -0.6) | +0.00 wk (high -0.3) |
| chiller, not the loop | +0.00 wk, -$2,000 | +0.00 wk, -$2,000 | +0.00 wk, -$2,000 | no change | no change |
| Xometry's second card order two weeks after its first, not one | +0.00 wk (low +1.0) | no change | +0.00 wk (low +1.0) | no change | no change |
| Facilities in 2 weeks | -0.02 wk | -0.02 wk | -0.02 wk | no change | no change |
| EKSMA dump in stock | no change | no change | no change | no change | no change |
| field evaluation as assembly ends | no change | no change | no change | no change | no change |
| the used laser passes | -0.38 wk (high -2.5) | -0.38 wk (high -2.5) | -0.38 wk (high -2.5) | -0.25 wk (high -2.5), -$1,500 | -0.62 wk (high -2.5), -$1,000 |
| all four at once | -0.98 wk (high -2.5) | -0.97 wk (high -2.5) | -0.98 wk (high -2.5) | -0.25 wk (high -2.5), -$1,500 | -0.62 wk (high -2.5), -$1,000 |
<!-- END picks -->

- **Why a single change doesn't move the pick.** On the expected chain, three tasks finish within days 19.5–23.5,
  held by three things:
  - Facilities' cooling tie-in for the water-cooled laser (2–8 weeks, 4 expected; an estimate from #411), at day 20;
  - "S2 full power into the dump: parts in", at day 19.5, held by EKSMA's out-of-stock dump (L9, 10–20 days) alone.
    The service barrier's purchase order held it at day 20 until the kit was trimmed on 2026-12-13: a sealed Class 1
    machine needs no barrier, because no step fires above the guide laser with the box open
    ([`safety-equipment.md`](../fast-track/day0/safety-equipment.md)). S2 itself still waits for the cooling tie-in
    (day 20 + 1 day of work);
  - the field evaluation, at day 23.4, after FT-1's re-commission at day 15.9.

  Then come the Class 1 check at full power with the LSO (day 23.5), first tracks (24.5), FT-1's powder layers
  (27.1), first coupons (29.3) and, for the pick, first bars (31.6). L1 also carries a used-laser risk allowance of
  1.9 working days: p = 0.15 of losing 2.5 weeks.
- **The used laser passing its acceptance test** (the no-emission checks on arrival, then the power check at S2 in
  the closed box) is the one single change that moves the pick's expected weeks: 6.7 →
  6.3. Three people on the control cabinet instead of two pull in only the high end (−0.6 weeks).
- **Facilities saying no to the chilled-water loop** puts the TEYU CW-6000DN on its own circuit. That costs about
  $2,000 less and takes the same weeks. The loop's gain is no third circuit and 0.3 kW into the room instead of
  1.9–2.5 kW (R-COOLING), not money or time. The chiller stays as the fallback level (`cooling=chiller`).
- **The bench under the frame** (fixturing's FEA, PR 421) changes no pick. The front scores each
  frame on a rigid base (g3 43 Hz, g4b 55 Hz, welded 75 Hz). Fixturing finds the bench takes about 13 Hz off the
  design as drawn (46.5 → 33.7 Hz). [`front/bench_frames.py`](front/bench_frames.py) puts the bench in series
  with each frame, fitted to that pair (checked against fixturing's doubled-joint case: 35.0 Hz against its 35.6).
  Every frame then lands at 29–41 Hz. The function falls by 0.05–0.09 on every point (the pick 0.967 → 0.880; the
  welded points least), 16 welded and steel-portal points join the front and none leave, and R-FRAME-60HZ misses on
  every point ([`front/bench_frames.md`](front/bench_frames.md)). On fixturing's finer mesh (9/18 mm), the design as
  drawn is 47.8 Hz rigid and 38.8 Hz on the bench. Every frame then lands at 32–50 Hz, still short of 60, and the
  function falls by 0.03–0.06. There, the same rule with the requirements applied would pick a Ø40-only point with the
  steel portal (`L1-box-d40-gasr47-slit15-portal_steel-outside-d508-circC-c2`: 6.2 weeks, $68,500 all-in, function
  0.77 on that mesh, against the pick's 0.91 at 6.7 weeks and $75,500). The steel portal keeps more of its frame
  score than the g4b does. The pick stays the fastest E8 bars, and the request's order (a real part before weeks and
  price) still favors it. Fixturing's advice stands: build the frame as drawn, tap-test it on arrival, and keep the
  fans and the pump off its measured modes.
- **Weights.** In 1,000 random draws of the function weights, the optimizer's knee was the knee 27 % of the time, and
  its g3-frame twin 27 %. The Ø40-only points with the gas run's 47 L/min recipe were the knee 22 % (welded frame) and
  21 % (g4b) of the time ([`front/knee.md`](front/knee.md)). The pick itself was the knee in 0.7 % of draws: the knee
  rule sees only function, weeks and price, and the BO case is about $1,000 cheaper for 0.016 less function. The pick
  comes from the requirements (R-PART-GAS on the worst mesh), not from the weights.
- **One variable at a time** (from the optimizer's knee; [`front/knee.md`](front/knee.md)):
  - If L1 is gone or not as described, the next laser is L1c: −0.1 weeks, +$11,500.
  - If Facilities can't free 1PA-3,5 and 1PA-12 (plan D, two new circuits): +0.4 weeks, and about $3,500 more
    facility work.
  - If the field evaluation can't be booked before assembly: +2.5 weeks.
  - With one person instead of two: +1.4 weeks, −$2,000.
  - With the Zaber X-VSR20A piston instead of the Thorlabs stage: +1.1 weeks, +$500.
  - Swapping to the 120 V L1v2: +1.7 weeks at about the same all-in. To the 200 W L1v3: +0.5 weeks, the same
    all-in, function −0.07. To a new YLR-300-AC: +12.3 weeks, +$14,000.
  - If the Ø40 hopper had kept its 3.0 mm slot (before #413): function −0.27, from 2.0 layers a stroke to an
    overdose.
- **A preference for E8 bars by 6 weeks** isn't reachable either. With the requirements applied, the fastest E8 bars
  are the pick's, at 6.7 weeks. On the front as a whole, L1c's Ø40-then-T3 points reach 6.6 weeks ($86,000–88,500
  all-in), but L1c has no return window or guarantee (R-USED-OK). The T3-first points that were 6.4–6.6 weeks before
  the card rule (above) are now 8.2–8.4 weeks, and the fastest T3-first designs in the run are 7.3 weeks (6.4 with
  BYU's shop making the other parts, which R-BYU-ASSEMBLES rules out).

## Getting under 6 weeks

None of these is in the plan, because each needs an answer from outside the lab, or from the laser's acceptance test.
Each one, and what it would take:

| Hold on the path | What would pull it in | Who decides |
|---|---|---|
| Facilities' cooling tie-in (2–8 weeks, #411's estimate) | Ask on day 0. Or use the air-cooled L1c, which needs no building water: it is the fastest front point, 6.1 weeks at $77,500 all-in | BYU Facilities |
| EKSMA's 1 kW dump, out of stock (10–20 days) | Back in stock (2–4 days). The Ophir dump costs $3,000 more, its stock isn't shown, and it doesn't move the weeks alone | EKSMA |
| The field evaluation (IFC 319.3.2) | Booked for the day assembly ends (0.5 weeks expected instead of 1.5) | An approved agency |
| The used laser's risk allowance (0.4 weeks for L1) | The acceptance test passes: the no-emission checks on arrival, then the power check at S2, in the closed box | The laser itself |

With all four, the fastest real part is at 5.3 weeks, and the pick, which also has the fastest E8 bars with the
requirements applied, at 5.7. That is
under the threshold at the expected end only. The high ends come down only to 11.9 weeks for the fastest
real part and 12.6 for the pick, because the late chain
waits on the field evaluation's late end.

## Price: why nothing is near $35,000

Where the pick's money goes, line by line (from its [BOM](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md)):

<!-- BEGIN money -->
| All-in line | Low | Expected | High | Source |
|---|---:|---:|---:|---|
| Bought parts (listing prices) | $34,500 | $41,500 | $48,500 | lines below |
| Freight inside listing prices (not taxed) | $500 | $500 | $500 | lasers' and scan head's freight |
| Made parts (outside vendors) | $5,500 | $5,500 | $5,500 | [lean/out/made-parts.csv](../../desktop-lpbf/fast-track/lean/out/made-parts.csv); T3 pieces: the outsourced-parts run's cheapest quote for each piece ([desktop-lpbf/pareto/outsourced-parts/out/best.csv](../../desktop-lpbf/pareto/outsourced-parts/out/best.csv)) |
| Filament: 1 kg PC, 1 kg PETG | under $250 | under $250 | under $250 | [lean/prices.csv](../../desktop-lpbf/fast-track/lean/prices.csv) |
| Argon refills and cylinder rental | $1,500 | $2,500 | $3,500 | T3 at 110 L/min: 5 builds at 19.1-19.6 m3 ([configurations.csv](../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv) argon_per_build_m3 at 86 L/min, scaled by the flow) + commissioning; 124-225 std m3 … |
| AlSi10Mg powder | under $250 | $500 | $500 | 1055-1681 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | under $250 | under $250 | under $250 | estimate |
| Consumables | under $250 | under $250 | $500 | estimate |
| Shipping not in the listings (allowance) | $500 | $1,000 | $1,500 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $3,000 | $3,500 | $4,500 | on goods |
| BYU shop time at $65/h | $0 | $0 | $0 | 0.0 / 0.0 / 0.0 h |
| Safety gate's fixes (SAF-BEAMCATCH, SAF-WIN-CAM, SAF-O2-STROBE), with tax and shipping | $500 | $500 | $500 | [desktop-lpbf/pareto/safety/options.csv](../../desktop-lpbf/pareto/safety/options.csv) (merged) |
| Filter-change bag-out kit less its scoop (SAF-BAGOUT's bags and butyl gloves; S18 has the scoop), estimate | under $250 | under $250 | under $250 | [desktop-lpbf/pareto/safety/options.csv](../../desktop-lpbf/pareto/safety/options.csv) (merged) |
| Cabinet power supplies, right-sized (EL-PSU-RIGHT), with tax | $500 | $500 | $500 | [desktop-lpbf/pareto/controls/options.csv](../../desktop-lpbf/pareto/controls/options.csv) (merged) EL-PSU-RIGHT |
| Contingency, 10 % | $4,500 | $5,500 | $6,500 | not on labor; on the facility rows it is listed with them |
| Used-laser risk allowance: used, with returns or a guarantee: time lost, price refunded (p = 0.15), estimate | $0 | under $250 | $500 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $8,000 | $11,500 | $15,500 | 13.0-26.0 days x 8 h x 2, 20 h hand work, 13-34 h changes, 44 orders at 0.25-0.5 h (lean_cost.py's allowance), 18 h for the safety and circuit rows |
| Control cabinet build at $30/h: 50 / 82 / 139 h (controls run, estimate) | $1,500 | $2,500 | $4,000 | [desktop-lpbf/pareto/controls/hours.py](../../desktop-lpbf/pareto/controls/hours.py) and schedule.py (staged build, 2 people at 6 h a day; out/controls-schedule.json crew_sensitivity) |
| **All-in, facility work apart** | **$60,500** | **$75,500** | **$92,000** | |
| Facility work: CB 154 circuits, estimate | $500 | $500 | $1,000 | plan C: EL-CIRC-C ([desktop-lpbf/pareto/controls/options.csv](../../desktop-lpbf/pareto/controls/options.csv) (merged)) |
| Facility work: Safety gate's baseline items the lean FT-1 doesn't list (SAF-EXHAUST-RUN), with tax and shipping | $500 | $1,000 | $2,000 | [desktop-lpbf/pareto/safety/options.csv](../../desktop-lpbf/pareto/safety/options.csv) (merged) |
| Facility work: Field evaluation by an approved agency (SAF-FIELD-EVAL), estimate | $2,500 | $6,000 | $20,000 | [desktop-lpbf/pareto/safety/options.csv](../../desktop-lpbf/pareto/safety/options.csv) (merged); IFC 2024 319.3.2 |
| Facility work: CB 154 cooling work: Facilities' chilled-water tie-in, estimate | $500 | $1,000 | $2,000 | [desktop-lpbf/fast-track/cooling/README.md](../../desktop-lpbf/fast-track/cooling/README.md) §4 ([#411](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/411)): an allowance |
| Facility work: its 10 % contingency | $500 | $1,000 | $2,500 | |
| **With facility work** | **$64,500** | **$85,000** | **$119,500** | |

Its bought and made lines by group (before tax and shipping; every line's vendor, status and source are in [`front/bom/L1-box-d40_then_t3-mix_cheap-g...csv`](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.csv)):

| Group | Lines | Low | High |
|---|---:|---:|---:|
| lean FT-1 | 54 | $21,000 | $28,000 |
| safety kit (#412) | 18 | $4,000 | $7,500 |
| bed | 7 | $2,000 | $4,000 |
| cooling | 1 | $3,500 | $3,500 |
| laser | 1 | $2,500 | $2,500 |
| made part: Xometry least | 11 | $2,500 | $2,500 |
| bench and fixturing (#409) | 10 | $1,500 | $2,000 |
| made part: T3 pieces (the outsourced-parts run's per-piece quotes) | 15 | $1,500 | $1,500 |
| made part: flat: OSH Cut | 16 | $1,000 | $1,000 |
| cabinet (#408) | 1 | $0 | $500 |
| t3_gas | 1 | $500 | $500 |
| frame | 1 | under $250 | $500 |
| cylinder | 1 | under $250 | under $250 |
| made part: flat: SendCutSend | 3 | under $250 | under $250 |
| made part: Al 6061, SLM (JLC3DP) (cheapest of 5 offers) | 2 | under $250 | under $250 |
| made part: hand: diamond saw, drill, lap (H4's Macor rod) | 1 | $0 | $0 |
| made part: printed on the H2D (PC) | 2 | $0 | $0 |

**Orders:** 46 in all. On purchase orders (10-14 working days before each goes out, in the weeks): Chilled-water loop parts ($4,000 at the high end with tax and shipping). The other 45 go on cards, $56,000 at the high end, so at least 6 cards' $10,000 monthly limits in December. The largest card orders: Zaber $3,500, McMaster (dust vacuum) $3,500, 80/20 Inc. $3,000, McMaster $3,000, Thorlabs $3,000, OCO Industrial (laser, LTL) $3,000.

**BYU-side work:** 472 h expected of assembly, commissioning, orders, hand work and the cabinet build (the controls run's 50 / 82 / 139 h are in it), at the $30/h placeholder; no BYU shop time. The point's [BOM](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#byu-side-work) splits the hours.
<!-- END money -->

The pick's all-in is $75,500. Without the labor line it is about $61,500, and without labor and sales tax about
$57,500: the three ways OQ-35K-COVERS asks for. Its bought parts, freight and made parts alone come to about $47,500
expected, which is the basis the decision video uses. The safety kit and the cabinet table are
in every point. The kit is $4,000–7,500 in parts before tax and shipping (S10–S28 less S12; S2's three pairs of eyewear are
in the lean FT-1's lines). It was $11,500–21,000 before the 2026-12-13 trim, and the barrier (S9) was $7,000–12,500
of that. The price a vendor charges BYU is a **quote** (read from the vendor's page, with its date in `parts.csv` or the
child's `options.csv`), a **datasheet**, or an **estimate** (labor hours, facility work, the field evaluation,
allowances). Each BOM line says which.

## The requirements check

Sterling's cumulative requirements come from the audit on issue 401 (PR 402, not merged; branch
`claude/issue-401-20261212-0746`). They are copied into [`requirements/`](requirements/), where
[`requirements_front.csv`](requirements/requirements_front.csv) turns each one that bears on a design into a test.
[`front/requirements_check.py`](front/requirements_check.py) runs the tests on every front point. Per point, with
reasons: [`front/requirements.md`](front/requirements.md) and [`front/requirements.csv`](front/requirements.csv).

<!-- BEGIN reqs -->
| Requirement | Kind | Pass | Fail or miss | Other | Its test (the audit's words, shortened) |
|---|---|---:|---:|---|---|
| R-SAFE-GATE | hard | 42 | 0 |  | safety_pass == True, where safety_pass = safety_laser and safety_gas_o2 and safety_powder and safety_elec; drop every design with safety_pass != True  |
| R-SAFETY-KIT | hard | 42 | 0 |  | bom has eyewear rated at 1070 nm (three pairs), the NOTICE sign at the strip doors (S10) and the machine's labels (S25), and the rest of the kit, each |
| A-INERT-CYL | hard | 24 | 0 | 18 task | argon_cylinders_on_site <= 2 and not manifolded and no dewar; otherwise the industrial hygienist's review is a task in weeks_exp |
| R-WEEKS-6 | hard | 0 | 42 |  | weeks_exp <= 6 (working weeks, holidays excluded, from a Monday order to first coupons); report whether weeks_high <= 6 too |
| R-PRICE-35K | hard | 0 | 42 |  | price_exp < 35000 (all-in as R-ALLIN defines it, facility work left out per R-FACILITY-APART); report whether price_high < 35000 too |
| R-BYU-ASSEMBLES | hard | 42 | 0 |  | route in {outside, outside_rush} and byu_shop_h is minor (hand finishing, a few hours); route in {byu_shop, byu_shop_rush} fails |
| R-D40-OVERDOSE-FIX | hard | 42 | 0 |  | if bed in {d40, d40_then_t3}: hopper in {slit15, shutter}, never 'slot3_as_drawn' |
| R-CLOSED-LOOP | hard | 0 | 0 | 42 partly | monitoring == 'full' or (monitoring == 'deferred' and ports_fitted == True: the mounts, ports and cables for camera, lights, coaxial photodiode, AE an |
| R-CARDS-POS | hard | 0 | 6 | 36 edge | for each order: pay in {card, po}; if pay == 'card': order_total (with tax and shipping) <= 3500 and the card's month total <= 10000; else pay == 'po' |
| R-SIEVE | hard | 42 | 0 |  | the hopper and recoater evidence (DEM) uses a 20-63 um cut; a commercial machine accepts 20-63 um powder |
| FM-NO-INHOUSE-LASER | hard | 42 | 0 |  | the laser source is a bought unit (every front design passes) |
| R-WEEKS-3 | goal | 0 | 42 |  | weeks_exp <= 3 |
| R-PART-POWER | goal | 42 | 0 |  | alsi10mg_in_window == True at laser_w and the design's spot size (process-window or melt-pool simulation at that power) |
| R-PART-GAS | goal | 22 | 20 |  | shear_pa_max <= 0.118 on every mesh of the convergence study (no powder lift), and the gas sheet covers the bed (study's mark: >= 2.5 m/s over >= 80 % |
| R-PART-SPREAD | goal | 42 | 0 |  | hopper != 'slot3_as_drawn', and DEM (or a measurement) shows about one layer's dose a stroke |
| R-FRAME-60HZ | goal | 0 | 42 |  | frame_hz >= 60 (first mode with the full head, as fixed to its table, worst mesh) |
| R-SPECIMEN | preference | 18 | 0 | 24 allowed | coupon == 'e8_subsize' (bed in {t3, d40_then_t3}); a design with coupon in {mini_bar, cube} (bed in {d40, d25}) counts only if no safe design with cou |
| R-E8-3BARS | preference | 18 | 24 |  | bed in {t3, d40_then_t3} and bars_per_build >= 3 (sub-size E8 flat bars) |
| R-LASER-DEFAULT | preference | 9 | 0 | 33 reason | default: laser_mains == '120V' and laser_w == 300 and circuits == 'existing'; any other laser carries a linked reason (simulation, quote or datasheet) |
| R-COOLING | preference | 24 | 18 |  | laser_cooling == 'air' preferred; if 'water', price and weeks include a chiller and its circuit (or a costed chilled-water tap, OQ-CHILLED-WATER) |
| R-USED-OK | process rule | 18 | 24 |  | laser_new_used == 'used' implies laser_returns == True (it can be tested inside a return window or guarantee), and weeks_high and price_high carry the |
<!-- END reqs -->

- **The hard fails are the two thresholds,** R-WEEKS-6 and R-PRICE-35K, on every point, and R-CARDS-POS on the
  6 L1v3 points (below). The gate, the safety kit, BYU only assembles, the sieve and no in-house laser pass on every
  point, and so does the Ø40 overdose fix (every front point now starts on the Ø40 bed). R-CLOSED-LOOP is
  partly met everywhere: monitoring is deferred, with its glands and MK-15c's AE face in place and the ports to come.
  A-INERT-CYL and R-CARDS-POS are below. Of the goals, power for a real part and spreading pass on every point.
- **R-PART-GAS misses on 20 points.** These are the 10 Ø40 points on the drawn nozzle at 32 L/min, and the 10 T3
  points on the BO case, whose sheet is 67 % on the medium mesh. The pick's bars use the gas run's 110 L/min T3 recipe, and the
  fastest real part the 47 L/min Ø40 recipe; both pass on the worst mesh. (The pick's first Ø40 coupons run on the
  drawn nozzle and aren't scored; see the answer.)
- **R-CARDS-POS fails on the 6 L1v3 points.** The eBay laser is up to $6,500 with tax (its two search prices
  disagree), over a card's $3,500 limit, so buying it is a question for purchasing. The other 36 are "edge": Zaber's
  order is $3,438 with tax at the low shipping estimate and $3,518 at the high one. The pick has 45 card orders,
  $56,000 at the high end, so it needs at least six cards' $10,000 monthly limits in December (five to seven across
  the front).
- **A-INERT-CYL is a task on every T3 point.** The second cylinder on a manifold (G2b) needs the industrial
  hygienist's review. At 110 L/min a build uses about 2.0 cylinders (an estimate), so there's no margin. Asked on day
  0, the review is off the path to first print.
- **R-FRAME-60HZ misses on every point.** The test reads each frame as fixed to its table, which is fixturing's
  anchored bench (PR 421): 29–41 Hz on fixturing's 12/25 mm mesh, and 32–50 Hz on its 9/18 mm mesh
  ([`front/bench_frames.md`](front/bench_frames.md)). On a rigid base, the 8 front points with the welded frame
  (75 Hz, an estimate; fixturing's FEA gives 70.1 Hz) would reach 60 Hz. The braced gantry (g4b) is 55.4 Hz there in
  the chamber run's FEA, which fixed the back posts at the support rail; fixturing's rigid-base run of the design as
  drawn, on the real base frame, gives 46.5 Hz, and `bench_frames.py` scales the other frames by that ratio. The plain
  gantry (g3) is 43 Hz. The
  chamber run's aluminum plate portal (CH-16) adds about $2,500 for 89 Hz on a rigid base (58 Hz if its own bench tap
  test says so), and 41–50 Hz on the bench. R-FRAME-60HZ is a goal, so no pick changes.
- **R-USED-OK passes only for L1** (the 30-day guarantee); L1c, L1v2 and L1v3 have neither a return window nor a
  guarantee. **R-LASER-DEFAULT** (the 120 V, 300 W YLR-300-AC) passes on the 9 L1v2 points and asks for a reason
  on the other 33: L1, L1c, and L1v3, a 200 W YLR-200-AC. The pick's reason: the guarantee and 400 W. The used
  120 V units have no guarantee, L1v3's best-scoring point (0.84) takes 7.2 weeks, and L1v2's (0.97) takes 9.6.
- **Open questions** that no run can answer: the purge's O2 level on real hardware (OQ-PURGE-O2), the 120 V circuit
  (OQ-120V-CIRCUIT), whether the building's chilled water can take the load (OQ-CHILLED-WATER), and what the
  $35,000 is meant to cover (OQ-35K-COVERS).

## Decision video v3.1's configurations A–F

Each configuration from decision video v3.1 (PR 414), evaluated here with today's facts and labeled with its
machine. Its "parts basis" is the same basis as the video's prices: bought parts, freight, made parts and shop time.
The all-in adds labor, tax, contingency, the safety kit and cooling, and "with facility work" adds CB 154's circuits,
the cooling work, the exhaust run and the field evaluation.

<!-- BEGIN video -->
| Config | Machine | What | Safety | Function | Weeks (low / exp / high) | All-in, facility work apart (low / exp / high) | With facility work, exp. | Parts, made parts and shop (the video's basis) | Video's cost and first coupons | First coupons here (low to high) | On the front? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **A** | FT-1 | used 400 W, machined at BYU | pass | 0.699 | 4.0 / 6.7 / 15.1 | $59,500 / $78,000 / $98,500 | $87,500 | $40,000-61,500 | $42,500-67,500; Jan 12 to Feb 3 | Jan 15 to Apr 6 | no: 7 front points beat it; the cheapest is $66,500 all-in at 6.2 weeks, function 0.751 |
| **B** | FT-1 | used 400 W, flat parts cut at rush | pass | 0.699 | 4.0 / 6.7 / 15.1 | $60,000 / $78,500 / $99,000 | $88,000 | $40,500-62,000 | $44,000-62,500; Jan 6 to Feb 3 | Jan 15 to Apr 6 | no: 8 front points beat it; the cheapest is $66,500 all-in at 6.2 weeks, function 0.751 |
| **C** | FT-1 | used 200 W backup, flat parts cut at rush | pass | 0.647 | 4.0 / 6.7 / 15.1 | $60,000 / $78,500 / $99,000 | $88,000 | $41,000-62,000 | $44,000-62,500; Jan 6 to Feb 3 | Jan 15 to Apr 6 | no: 12 front points beat it; the cheapest is $65,500 all-in at 6.2 weeks, function 0.66 |
| **D (used)** | FT-1 | IPG YLR-300-AC on 120 V, the used unit (the plan) | pass | 0.695 | 4.8 / 8.4 / 15.1 | $58,500 / $78,500 / $102,000 | $88,000 | $39,500-61,500 | $44,500-62,000; Jan 25 to Feb 25 | Jan 22 to Apr 6 | no: 18 front points beat it; the cheapest is $64,500 all-in at 7.9 weeks, function 0.695 |
| **D (new)** | FT-1 | IPG YLR-300-AC on 120 V, a new one (the plan) | pass | 0.695 | 15.2 / 19.0 / 22.9 | $68,000 / $92,500 / $119,500 | $102,500 | $47,500-79,500 | $44,500-62,000 + the new laser's price; Mar 24 to Apr 28 | Apr 6 to May 31 | no: 32 front points beat it; the cheapest is $64,500 all-in at 8.9 weeks, function 0.747 |
| **F** | FT-1V | vacuum cube, used 400 W, machined at BYU | pass | 0.692 | 4.6 / 8.0 / 16.7 | $73,000 / $91,000 / $111,500 | $101,500 | $51,500-72,000 | $49,000-71,500; Jan 20 to Feb 24 | Jan 22 to Apr 16 | no: 20 front points beat it; the cheapest is $64,500 all-in at 7.9 weeks, function 0.695 |
<!-- END video -->

None of A–F is on the front. The last column counts the front points that dominate each one (at least as good on
function, weeks and price, and better on one) and names the cheapest of them. The count compares the unrounded
values, so it includes front points that tie a configuration's weeks to the hundredth (A–C's 6.695 weeks print as
6.7). Each configuration is the optimizer's
knee with the video's choices put in. So all six evaluated rows (A, B, C, D used, D new and F) have BYU's shop make the machined parts, as the video's lean variant
2 does (B, C and D with OSH Cut's Priority Rush for the flat parts), and A–D have it make the T3 pieces too. "BYU only
assembles" rules that out. E (a new PRC-made 500 W laser, by quote) has no price, so it isn't evaluated. The video's
own prices are lower than the all-in because the video leaves out labor, tax, contingency, the safety kit and cooling.

## The 120 V YLR-300-AC

The request names the 120 V, 300 W YLR-300-AC on CB 154's circuits. The process run (#390) found two ways to get
one, and a used 200 W YLR-200-AC as the other 120 V unit:

| Level | What it is | Best front point | Why not the pick |
|---|---|---|---|
| L1v1 | New, from IPG, by quote | not on the front | About 18.5 weeks to first print (IPG's lead); +$14,000 against L1 |
| L1v2 | Used, imported as-is, on a purchase order | 8.9 weeks, $63,500 all-in, function 0.66 (the cheapest point on the front); its best-scoring point is 0.97 at 9.6 weeks and $75,000 | The PO and the import put it 1.7 weeks after L1 on the same design (7.9 weeks at best, with two people, off the front); no guarantee or return window (R-USED-OK) |
| L1v3 | A used 200 W YLR-200-AC, not the 300 W; an eBay listing, unverified | 6.7 weeks, $65,500 all-in, function 0.61 (the drawn Ø40 gas case); its best-scoring point is 0.84 at 7.2 weeks and $74,500 | Up to $6,500 in one order, over a card's limit; 200 W; unverified, with no guarantee |

On the knee, swapping L1 for L1v2 costs 0.005 of function (300 W against 400 W) and adds 1.7 weeks, at about the
same all-in: it needs no water loop, and its facility work is less (no tie-in).
The 120 V lasers are air-cooled, so they need neither building water nor a third circuit: a CW-5000DI recirculator
cools the scan head and the dump. Which 120 V circuit the laser uses is still for Facilities to confirm
(OQ-120V-CIRCUIT).

## OSH Cut: pickup, re-cuts and moving parts

- **Pickup.** OSH Cut is in Spanish Fork, so BYU can pick parts up on OSH Cut's ship day: Standard ships Thursday
  Dec 17 and Priority Rush Tuesday Dec 15, with no transit. The run uses pickup for every OSH Cut line. It changes
  no point's weeks; shipped instead, the price rises by under $500 and the weeks are the same. The flat parts are in
  hand by day 3–4, and the first task that needs them starts at day 12 or later.
- **A re-cut after fit-up** adds 2–3 days picked up (Priority Rush) or 3–5 shipped. Neither moves first print.
- **Moving more parts to OSH Cut.** The only made parts left elsewhere that OSH Cut's processes could make are
  SendCutSend's small flat pieces: the Ø40 hopper's walls and cord clamp (MK-08a/b, MK-08c), and the T3's MK-28a–d and MK-30 ($81 in all).
  The hopper walls are the parts most likely to be re-cut after #413, and one pickup counter would make a re-cut a
  2–3 day job instead of 3–5. OSH Cut has quoted only two of them (MK-28d and MK-30), and both cost a little more
  there because of its per-part minimum (under $25 each). The machined parts (Xometry, JLCCNC, JLC3DP) can't move: OSH Cut
  lists laser and tube cutting, bending, tapping, countersinking, PEM inserts, powder coating and welding, but no
  CNC milling or turning. The welded frame (75 Hz, an estimate) could be an OSH Cut weldment, but it needs a quote.

## The other fold-ins

- **Chilled water (#411, PR 417)** is the plan's cooling for the water-cooled lasers (L1, the pick's, among them;
  L1c, L1v1, L1v2 and L1v3 are air-cooled). The loop is $3,500 of parts plus Facilities' tie-in, and the TEYU
  CW-6000DN is $1,700–2,333 plus a dedicated 20 A circuit. The tie-in and the circuit are #411's allowances
  ($500–2,000 each), and the run lists them as facility work. The run holds the loop as the plan and keeps the
  chiller as the fallback level: about $2,000 less all-in at the same weeks
  ([`front/sensitivities.md`](front/sensitivities.md)). Left free, the chiller would beat the loop at every
  water-cooled point, since cooling moves no sub-score. The loop's case is one circuit fewer and less heat in the
  room, not price. The air-cooled YLR-300-AC needs only a CW-5000DI recirculator for the head and dump.
- **The safety kit (#412, PR 419; trimmed for a sealed Class 1 machine on 2026-12-13)** is in every point's bill:
  three pairs of eyewear, the NOTICE sign at the strip doors, powder handling, bonding, respirators, storage, labels
  and the room items CB 154 may already have, priced $0 to new (S2, S10, S11 and S13–S28). #412's barrier ring (S9)
  is out. The LSO can ask for a fallback barrier (S9a, a ceiling curtain, or S9b, Newport's PLSP-02) or the lit door
  sign (S7, S8): `FRONT_BARRIER` and `FRONT_DOOR_SIGN` below. The eyewear dispenser (S12) is an option with no
  switch. The gate reads the kit from the bill, and a
  design missing any of it fails. The kit replaces five of the gate's own add-on rows, so nothing is counted twice.
- **The cabinet table (#408, PR 420)** is in every point (C6b). Its H2c shelf for FT-0's LRS-350-24 is left out,
  because the lean build runs H2b's 600 W supply from FT-0 on (`ftlib.py`).
- **Fixturing (#409, PR 421)** was merged into `claude/desktop-lpbf-fast-track` at 20:48 UTC. The 20:25 run read its
  branch at `79ef30dc` (B9 is four base plates, $200–340). This branch has the merge, `ftlib.py` reads B1–B10 from
  `parts.csv`, and every run since 21:21 is on it (the front here is from the 22:14 one). The merged `parts.csv` differs from what the run read only in C6b's part number and
  notes, and all 46 front points of the 20:25 run re-evaluated to the same function, weeks and price on it. Fixturing's later commits
  re-ran the clash checks and the FEA on the merged stand, and the FEA matters for the frame. On the anchored bench,
  the design as drawn moves the head against the bed at 33.7 Hz on the 12/25 mm mesh, or at 38.8 Hz on the finer
  9/18 mm mesh, where the 33.7 Hz mode moves the spot by only 0.43 of the motion. On a rigid base it is 46.5 Hz
  (47.8 Hz on the finer mesh).
  Nothing tried on the bench reaches 60 Hz; the best is 56.5 Hz, a welded steel frame on a 2 in. steel plate set
  into the top. The cabinet's table comes out at 8.3–9.7 Hz with 80/20's joints, under its 10 Hz comfort criterion.
  The front scores each frame on a rigid base, so [`front/bench_frames.md`](front/bench_frames.md) re-scores it on
  the bench (in the picks section above).
- **The hopper fix (#413, PR 418)** is the `slit15` powder level: a 1.5 mm slit with 1.0 mm lips, pulsed, at 2.0
  layers a stroke in the DEM. The shutter is a separate level (function −0.03 on the knee). #413 found 316L runs
  free through the slit, so a 316L build on the Ø40 needs the backup shutter or a narrower slit; neither is
  simulated, and the shutter isn't yet marked required for 316L.
- **CAD fidelity (#407, PR 415)** changes only how the CAD looks (the scan head's finish, the lens), so no number
  moves.
- **The CNT leads** ([`cnt-leads/`](cnt-leads/)) are leads, not swaps. Each was checked against its source, and none
  is a variable here. The suggested machined-vs-stock axis ([`stock_vs_machined.csv`](cnt-leads/stock_vs_machined.csv))
  matters mostly for FT-1V's cube, whose ports and window mount can be bought ported. The box on the front has no
  stock window mount. Mounting the gas panel's valves on the Justrite stand's own panel saves a few hundred dollars
  and 2–6 BYU hours (an estimate). The shared parts
  (the Macurco OX-6, IDEC operators) save nothing until someone reads a price break.
- **Two-sided recoating (issue 422)** finished after this synthesis started: PR 425, open, its branch
  `claude/ft-bidirectional-recoat-20261212` at `3a411508`. It recommends keeping the one-sided recoat and testing a
  plate step before the return. Layers wait on the plate's heat, so a one-pass recoat saves 0–9 minutes on a
  three-bar build and 0–4 on the Ø40. It would cost under $500 and 16–28 shop hours for the Ø40, and $1,000–5,000 and
  20–35 shop hours for the T3, whose stage would need re-centering or a longer one. Added as a variable, two-sided
  recoating would be dominated by each point's one-sided twin: it costs money and parts with their own lead, and the
  minutes it saves inside a build move no sub-score and no first-print date. Its DEM adds one finding for every point
  here. FT-1 runs the return stroke at the spread's height, which drags 99 % of the fresh layer's grains, and the
  two-layer stack ends 4 % thinner than a two-sided one. Stepping the plate before the return matches two-sided, at
  no cost in time or hardware: a change to ftctl's sequence for the first layers' shakedown. It moves no number here,
  since the layer sub-score comes from one stroke's DEM. What would reopen two-sided: FT-1 taking #354's doser line,
  after which a second line could save 39–52 minutes a three-bar build whenever the scan, not the heat, sets the pace.

## What the children left open

The items from each child's not-done list that could move a number on this front:

| Child | Open items that bear on the front |
|---|---|
| Safety gate (#386, PR 395) | Nobody at BYU (the LSO, EHS, the Fire Marshal) has seen the gate; it is a design screen. Nine options are estimates (the field evaluation, the exhaust run, the bag-out kit, a new circuit and others), and so are the approval weeks. CB 154's ceiling, fresh air, rack space and 1PA-12 are unconfirmed |
| Chamber and frame (#387, PR 410) | The bench tap test decides 89 or 58 Hz for the flange. The flange's head holes and its weld aren't drawn or quoted |
| Bed and recoater (#388, PR 400) | The brush isn't simulated, multi-layer spreading isn't run, and the hopper DEM is coarse-grained. MISUMI, McMaster and Zoro prices weren't read |
| Gas CFD (#389, PR 397) | The T3's share at 2.5 m/s rises 3–7 points per mesh level and doesn't converge. The recommended nozzles have no quotes (priced from the nearest quoted parts), and the exit's evenness needs a bench check |
| Laser and process (#390, PR 399) | No live price for a new YLR-300-AC. The hurrySCAN's focusing lens is unknown, so the spot sizes assume a collimated beam. Running the hurrySCAN 25 dry at 300 W is unconfirmed. Most eBay prices come from snippets or mirrors |
| Outsourced parts (#391, PR 404) | JLCCNC's prices are references until a person reviews them. Protolabs and Fictiv need accounts. The `mix_cheap` level carries the early $1,631–1,773; the final per-piece picks sum to about $1,400. The fastest mix's Xometry pieces ($3,239) are $38 over a card, so they go on a PO. A mix with the same arrival fits a card (MK-24 at Xometry's 21-day tier); it isn't a level |
| Controls (#392, PR 403) | No UL 508A panel-shop quote, and every hour is an estimate. Facilities hasn't confirmed a circuit. IPG hasn't rated the YLR's interlock loops |
| Commercial machines (#393, PR 405) | No seller contacted. Class 1 isn't verified for any machine, and most lead times aren't published |
| Optimizer (#394, PR 396) | Superseded by this run, except the two gas knobs it left out (the slot's height and the gap) |
| Fixturing (#409, PR 421) | The wall, the slab and whether CB 154 is at grade need measuring. EHS hasn't confirmed the anchoring. Merged at 20:48 UTC. On the anchored bench the gantry's head-against-bed mode is 33.7 Hz (38.8 Hz on the finer mesh; 33.2 Hz with MK-09's real 10.37 kg) against the 60 Hz minimum, and nothing tried on the bench passes; only a welded steel frame on a rigid base does (70.1 Hz). The cabinet's table is 8.3–9.7 Hz, a near-miss on its 10 Hz comfort criterion. The mast's 33.6 Hz is in the fans' band |
| Chilled water (#411, PR 417) | BYU's chilled-water figures aren't public. The tie-in and a new circuit are allowances ($500–2,000 each), and the route is assumed |
| Safety kit (#412, PR 419; trimmed 2026-12-13) | Nothing bought or sent. The LSO hasn't agreed that service with the box open is guide laser only, or said whether a barrier is wanted anyway (the curtain or the PLSP-02 are costed as options). Which room items CB 154 already has is unknown |
| Hopper fix (#413, PR 418) | Four DEM cases were cut off, 316L with the shutter isn't simulated, and the shutter isn't yet marked required for 316L |

## How to re-run

From `desktop-lpbf/pareto/front/`, on the branch that has the children merged (fixturing's B1–B10 come from
`parts.csv` since PR 421's merge; `ftlib.FIX_REF` is the fallback for an older checkout):

```bash
python run_front.py               # the sweep where BYU only assembles: pareto.csv.gz, front.csv, bom/, summary.json (192 s of evaluation on 4 cores)
python run_front.py --with-shop   # every route, BYU's shop too (420 s; it writes front/'s files, so run it in a copy and move them to with_shop/)
python run_front.py --bom-only    # bom/ again from front.csv, no sweep
python knee.py                    # knee.md, knee_neighbors.csv
python requirements_check.py      # requirements.md/.csv, requirements_summary.json (the picks)
python sensitivities.py           # sensitivities.md/.json (one process a scenario)
python bench_frames.py            # bench_frames.md/.json (fixturing's bench under every frame, from pareto.csv.gz)
python whatif_card.py             # whatif_card.md/.json (Xometry's two orders: three what-ifs over the T3-first designs, 83 s)
python video_configs.py           # video_configs.md/.csv (A–F)
python synthesis_plot.py          # synthesis_front.png
python synthesis_readme.py        # this README's generated blocks
```

Environment switches: `FRONT_OSH_PICKUP=0` (ship OSH Cut's parts), `FRONT_OSH_RECUT=1` (one re-cut after fit-up),
`FRONT_BARRIER=curtain|newport` (add a service barrier: S9a or S9b), `FRONT_BARRIER_TASK=later` (bought for
service only, not before full power), `FRONT_DOOR_SIGN=1` (the lit door sign, S7 and S8), `FRONT_PATCH=cool_fast,laser_ok,dump_fast,field_fast`, and
`FRONT_PRICE_WITH_FACILITY=1` (rank on the total with facility work).
