# Desktop LPBF: the Pareto front for the machine BYU only assembles

This is the synthesis of the Pareto study on PR 294 (dispatch comment 7644314465, synthesis request 7657753724). It
puts the nine child runs on one front, together with the fast-track merges of 2026-12-12 and the requirements audit.
The objectives are ranked the way the request ranks them:

1. **Safety first, never traded away.** A design is on the front only if it passes the strict safety gate
   (`safety/gate.py` 1.15, which fails closed). The safety kit (#412) is in every point's bill.
2. **Printing a real part**, as a function score from 0 to 1. It is a weighted geometric mean of eight sub-scores,
   each from a simulation or a data sheet (coupon 0.30, process 0.15, shear 0.15, layer 0.15, frame 0.10, sheet 0.05,
   fume 0.05, O2 0.05).
3. **Weeks to first print**, in working weeks from a Monday Dec 14 order, with Dec 24, 25 and 31, Jan 1 and Jan 18
   off. The goal is 3 and the threshold is 6.
4. **Price, all-in**, with a $35,000 threshold: bought and made parts, sales tax, shipping, argon, powder and
   consumables for about five builds, labor at $30/h as its own line, and a 10 % contingency (R-ALLIN). CB 154's
   facility work (the circuits, the exhaust run and the field evaluation) is listed apart, as R-FACILITY-APART asks,
   and the tables also give the total with it. Every price here is rounded to the nearest $500.

The front is the same with facility work in the price or apart. The run ranks on the total with it. Leaving it out
adds 22 designs to the front, but each ties exactly with a point already on it: an L1v2 design on circuit plan A or
D, whose extra cost over plan C is all facility work.

"BYU only assembles" means every made part comes from an outside vendor: no BYU shop time. The laser the request
names is the 120 V, 300 W IPG YLR-300-AC on CB 154's circuits. It is in the run as three levels (L1v1 new, L1v2 and
L1v3 used), next to the 208 V used lasers the fast track already had.

Everything below comes from [`front/`](front/): [`run_front.py`](front/run_front.py) (the sweep),
[`evaluate.py`](front/evaluate.py) (one design's price, weeks, function and gate),
[`requirements_check.py`](front/requirements_check.py), [`sensitivities.py`](front/sensitivities.py),
[`knee.py`](front/knee.py), [`video_configs.py`](front/video_configs.py), [`synthesis_plot.py`](front/synthesis_plot.py)
and [`synthesis_readme.py`](front/synthesis_readme.py). The last one writes this file's tables from the CSVs.

## The answer

<!-- BEGIN headline -->
Run of 2026-12-12 19:39 UTC: **380,211 designs where BYU only assembles, 207,361 pass the strict safety gate, 56 on the front** (all assembled; no bought machine is on it). With BYU's shop allowed as well, the run has 887,091 designs and 72 front points ([`front/with_shop/`](front/with_shop/)).

- **The pick once the requirements are applied:** [`L1-box-d40_then_t3-mix_cheap-gasr110-slit15-g4b-outside-d100-circC-c2`](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md), function 0.97, **6.7 weeks** to first E8 bars (4.5-15.1), **$90,500 all-in** ($71,000-$111,000) with CB 154's facility work apart; $99,000 with it.
- **The fastest real part:** [`L1-box-d40-gasr47-slit15-g3-outside-d508-circC-c2`](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md), function 0.75, 6.2 weeks to first coupons on the Ø40 plate, $81,500 all-in ($90,000 with facility work).
- **The knee by the optimizer's own rule** (nearest the ideal corner): [`L1-box-d40_then_t3-mix_cheap-gasbo-slit15-g4b-outside-d100-circC-c2`](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md), 6.7 weeks, $89,500 all-in, function 0.95. Its gas case isn't mesh-converged (below), so the pick above swaps in the gas run's recipe.
- **Fastest on the front:** [`L1c-box-d40-gas32-slit15-g3-outside-d508-circC-c2`](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md), 6.1 weeks, $90,500 all-in. **Cheapest:** [`L1v2-box-d40-gas32-slit15-g3-outside-d508-circC-c1`](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md), $77,000 all-in ($85,500 with facility work), 8.9 weeks.
<!-- END headline -->

- **Nothing on the front meets either threshold.** No design that passes the gate reaches first print in 6 weeks at
  its expected end, or costs under $35,000. The 3-week goal is out of reach even at the low end, where the best is
  4.2 weeks. The cheapest point is $77,000 all-in ($85,500 with facility work). Parts alone are well over $35,000: the safety kit is
  $11,500–21,000 and the lean FT-1's own bought parts are $22,000–28,500, before tax, labor, contingency, facility work and
  the field evaluation ([§ Price](#price-why-nothing-is-near-35000)).
- **The pick is the used 400 W laser (L1), Ø40 coupons first, then the T3 bed for three sub-size E8 bars.** It is
  the used YLR-400-SM-EOS from OCO with a 30-day guarantee, water-cooled from the building's chilled water, on
  208 V under plan C (no new circuit). It goes in the stock NEMA 4X box with argon flow purge, on the Thorlabs piston
  stage, with #413's re-cut hopper and the braced gantry (g4b). It uses the gas run's 110 L/min T3 recipe and the
  EKSMA dump, buys every made part outside, pre-books the field evaluation, and has two people on each assembly day.
  Its first Ø40 coupons come at about 6.2 weeks and its first E8 bars at 6.7.
- **The optimizer's own knee is the same machine on the BO gas case,** about $1,000 cheaper. But that case's sheet covers
  only 67 % of the bars on the medium mesh, and the request ranks a real part above weeks and price, so R-PART-GAS is
  judged on the worst mesh. The pick swaps in the gas run's mesh-checked recipe.
- **The 120 V YLR-300-AC isn't the pick.** Used, it is on the front twice. L1v3, an unverified eBay unit, reaches
  6.7 weeks but scores only 0.61 and is a $6,500 card order. L1v2, an as-is import on a purchase order, takes
  8.9 weeks and is the cheapest point. A new one (L1v1) is about 19 weeks out
  ([§ The 120 V laser](#the-120-v-ylr-300-ac)).
- **Four things each hold first print at days 20–23, so pulling in any one alone changes nothing:** Facilities'
  cooling tie-in, EKSMA's out-of-stock dump, the service barrier's purchase order and the field evaluation. With all
  four pulled in and the used laser passing its bench test, the fastest real part reaches **5.3 weeks** and the pick
  **5.7** ([§ Getting under 6 weeks](#getting-under-6-weeks)).
- **OSH Cut pickup changes no point's weeks,** and neither does a re-cut after fit-up. The flat parts have eight or
  more working days of slack, and the low end's path runs through machined parts, which OSH Cut doesn't make
  ([§ OSH Cut](#osh-cut-pickup-re-cuts-and-moving-parts)).

## The plot

![The front: function score and price against weeks to first print](front/synthesis_front.png)

Both panels share the weeks axis: function score on top, all-in price below. Each colored point is on the front,
grouped by laser: the used 400 W L1, the air-cooled used L1c, and the 120 V YLR-300-AC (L1v2 and L1v3). Gray points
are designs that pass the gate but are dominated. ★ is the pick once the requirements are applied, ◆ the fastest real
part, and ○ the optimizer's own knee. The dashed lines are the 3-week goal, the 6-week threshold and $35,000. The
run's own plot, colored by price, is [`front/front.png`](front/front.png).

## The front

Every point on the front, sorted by expected weeks. Each number links to where it comes from:

- **Function** links to the point's sub-scores, each with its simulation (OpenFOAM, CalculiX, LAMMPS DEM, the
  process window) or data sheet.
- **Weeks** links to its critical chains (early, expected and late) with each task's day.
- **Price** links to its all-in lines, each with its source and status (quote, data sheet or estimate).
- **With facility work** links to the BOM's CSV, which has every line's vendor, status and source.

"Facility work" is CB 154's circuits, the exhaust run and the field evaluation, with their contingency. ⭐ marks the
pick; "(knee)" marks the optimizer's knee.

<!-- BEGIN front -->
| # | Point (its BOM) | Laser | Bed | Gas | Frame | Crew | Safety | Function | Weeks: low / **exp** / high | All-in, facility work apart: low / **exp** / high | Facility work, exp. | With facility work, exp. | Hard thresholds failed | Goals and preferences missed |
|---:|---|---|---|---|---|---:|---|---:|---|---|---:|---:|---|---|
| 1 | [`L1c-box-d40-gas32-slit15-g3-outside-d508-circC-c2`](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | L1c | Ø40 | Ø40 as drawn, 32 L/min | g3, 43 Hz | 2 | pass | [0.66](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.1** / 14.4](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$73,000 / **$90,500** / $121,000](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$99,500](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 2 | [`L1c-box-d40-gas32-slit15-g4b-outside-d508-circC-c2`](front/bom/L1c-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md) | L1c | Ø40 | Ø40 as drawn, 32 L/min | g4b, 55 Hz | 2 | pass | [0.69](front/bom/L1c-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.1** / 14.4](front/bom/L1c-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$73,000 / **$91,000** / $121,500](front/bom/L1c-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$100,000](front/bom/L1c-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 3 | [`L1c-box-d40-gasr47-slit15-g3-outside-d508-circC-c2`](front/bom/L1c-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | L1c | Ø40 | Ø40 recipe, 47 L/min | g3, 43 Hz | 2 | pass | [0.75](front/bom/L1c-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.1** / 14.4](front/bom/L1c-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$73,000 / **$91,500** / $122,000](front/bom/L1c-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$100,000](front/bom/L1c-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 4 | [`L1c-box-d40-gasr47-slit15-g4b-outside-d508-circC-c2`](front/bom/L1c-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md) | L1c | Ø40 | Ø40 recipe, 47 L/min | g4b, 55 Hz | 2 | pass | [0.78](front/bom/L1c-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.1** / 14.4](front/bom/L1c-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$73,500 / **$92,000** / $123,000](front/bom/L1c-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$100,500](front/bom/L1c-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 5 | [`L1c-box-d40-gasr47-slit15-welded-outside-d508-circC-c2`](front/bom/L1c-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md) | L1c | Ø40 | Ø40 recipe, 47 L/min | welded, 75 Hz (est.) | 2 | pass | [0.79](front/bom/L1c-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.1** / 14.4](front/bom/L1c-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$74,000 / **$93,500** / $125,000](front/bom/L1c-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$102,000](front/bom/L1c-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-E8-3BARS, R-LASER-DEFAULT, R-USED-OK |
| 6 | [`L1-box-d40-gas32-slit15-g3-outside-d508-circC-c2`](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | L1 | Ø40 | Ø40 as drawn, 32 L/min | g3, 43 Hz | 2 | pass | [0.66](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.2** / 14.4](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$63,500 / **$80,500** / $99,000](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$89,000](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 7 | [`L1-box-d40-gas32-slit15-g4b-outside-d508-circC-c2`](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md) | L1 | Ø40 | Ø40 as drawn, 32 L/min | g4b, 55 Hz | 2 | pass | [0.69](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.2** / 14.4](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$63,500 / **$81,000** / $99,500](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$89,500](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 8 | [`L1-box-d40-gasr47-slit15-g3-outside-d508-circC-c2`](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | L1 | Ø40 | Ø40 recipe, 47 L/min | g3, 43 Hz | 2 | pass | [0.75](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.2** / 14.4](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$63,500 / **$81,500** / $100,000](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$90,000](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 9 | [`L1-box-d40-gasr47-slit15-g4b-outside-d508-circC-c2`](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md) | L1 | Ø40 | Ø40 recipe, 47 L/min | g4b, 55 Hz | 2 | pass | [0.78](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.2** / 14.4](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$64,000 / **$82,000** / $101,000](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$90,500](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 10 | [`L1-box-d40-gasr47-slit15-welded-outside-d508-circC-c2`](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md) | L1 | Ø40 | Ø40 recipe, 47 L/min | welded, 75 Hz (est.) | 2 | pass | [0.79](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.2** / 14.4](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$64,500 / **$83,000** / $103,000](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$92,000](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 11 | [`L1c-box-t3-mix_fast-gasbo-t3_hopper-g3-outside-d100-circC-c2`](front/bom/L1c-box-t3-mix_fast-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c2.md) | L1c | T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 2 | pass | [0.91](front/bom/L1c-box-t3-mix_fast-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **6.4** / 14.8](front/bom/L1c-box-t3-mix_fast-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$82,500 / **$102,500** / $135,000](front/bom/L1c-box-t3-mix_fast-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$111,000](front/bom/L1c-box-t3-mix_fast-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-USED-OK |
| 12 | [`L1c-box-t3-mix_fast-gasbo-t3_hopper-g4b-outside-d100-circC-c2`](front/bom/L1c-box-t3-mix_fast-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md) | L1c | T3 (E8 bars) | T3 BO case, 90 L/min | g4b, 55 Hz | 2 | pass | [0.95](front/bom/L1c-box-t3-mix_fast-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **6.4** / 14.8](front/bom/L1c-box-t3-mix_fast-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$82,500 / **$103,000** / $135,500](front/bom/L1c-box-t3-mix_fast-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$111,500](front/bom/L1c-box-t3-mix_fast-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-USED-OK |
| 13 | [`L1c-box-t3-mix_fast-gasr110-t3_hopper-g4b-outside-d100-circC-c2`](front/bom/L1c-box-t3-mix_fast-gasr110-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md) | L1c | T3 (E8 bars) | T3 recipe, 110 L/min | g4b, 55 Hz | 2 | pass | [0.97](front/bom/L1c-box-t3-mix_fast-gasr110-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **6.4** / 14.8](front/bom/L1c-box-t3-mix_fast-gasr110-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$83,500 / **$104,500** / $137,500](front/bom/L1c-box-t3-mix_fast-gasr110-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$113,000](front/bom/L1c-box-t3-mix_fast-gasr110-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-LASER-DEFAULT, R-USED-OK |
| 14 | [`L1c-box-t3-mix_fast-gasr110-t3_hopper-welded-outside-d100-circC-c2`](front/bom/L1c-box-t3-mix_fast-gasr110-thor-t3_hopper-welded-outside-eksma-d100-circC-fepre-c2.md) | L1c | T3 (E8 bars) | T3 recipe, 110 L/min | welded, 75 Hz (est.) | 2 | pass | [0.98](front/bom/L1c-box-t3-mix_fast-gasr110-thor-t3_hopper-welded-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **6.4** / 14.8](front/bom/L1c-box-t3-mix_fast-gasr110-thor-t3_hopper-welded-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$84,000 / **$106,000** / $140,000](front/bom/L1c-box-t3-mix_fast-gasr110-thor-t3_hopper-welded-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$114,500](front/bom/L1c-box-t3-mix_fast-gasr110-thor-t3_hopper-welded-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-LASER-DEFAULT, R-USED-OK |
| 15 | [`L1-box-t3-mix_fast-gasbo-t3_hopper-g3-outside-d100-circC-c2`](front/bom/L1-box-t3-mix_fast-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c2.md) | L1 | T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 2 | pass | [0.91](front/bom/L1-box-t3-mix_fast-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **6.6** / 14.8](front/bom/L1-box-t3-mix_fast-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$73,000 / **$92,500** / $113,000](front/bom/L1-box-t3-mix_fast-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$101,000](front/bom/L1-box-t3-mix_fast-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 16 | [`L1-box-t3-mix_fast-gasbo-t3_hopper-g4b-outside-d100-circC-c2`](front/bom/L1-box-t3-mix_fast-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md) | L1 | T3 (E8 bars) | T3 BO case, 90 L/min | g4b, 55 Hz | 2 | pass | [0.95](front/bom/L1-box-t3-mix_fast-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **6.6** / 14.8](front/bom/L1-box-t3-mix_fast-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$73,000 / **$93,000** / $113,500](front/bom/L1-box-t3-mix_fast-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$101,500](front/bom/L1-box-t3-mix_fast-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 17 | [`L1-box-t3-mix_fast-gasr110-t3_hopper-g4b-outside-d100-circC-c2`](front/bom/L1-box-t3-mix_fast-gasr110-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md) | L1 | T3 (E8 bars) | T3 recipe, 110 L/min | g4b, 55 Hz | 2 | pass | [0.97](front/bom/L1-box-t3-mix_fast-gasr110-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **6.6** / 14.8](front/bom/L1-box-t3-mix_fast-gasr110-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$74,000 / **$94,000** / $115,500](front/bom/L1-box-t3-mix_fast-gasr110-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$102,500](front/bom/L1-box-t3-mix_fast-gasr110-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 18 | [`L1-box-t3-mix_fast-gasr110-t3_hopper-welded-outside-d100-circC-c2`](front/bom/L1-box-t3-mix_fast-gasr110-thor-t3_hopper-welded-outside-eksma-d100-circC-fepre-c2.md) | L1 | T3 (E8 bars) | T3 recipe, 110 L/min | welded, 75 Hz (est.) | 2 | pass | [0.98](front/bom/L1-box-t3-mix_fast-gasr110-thor-t3_hopper-welded-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **6.6** / 14.8](front/bom/L1-box-t3-mix_fast-gasr110-thor-t3_hopper-welded-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$74,500 / **$95,500** / $118,000](front/bom/L1-box-t3-mix_fast-gasr110-thor-t3_hopper-welded-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$104,000](front/bom/L1-box-t3-mix_fast-gasr110-thor-t3_hopper-welded-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-LASER-DEFAULT, R-COOLING |
| 19 | [`L1-box-d40_then_t3-mix_cheap-gasbo-slit15-g3-outside-d100-circC-c2`](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md) | L1 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 2 | pass | [0.91](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **6.7** / 15.1](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$70,000 / **$89,000** / $109,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$98,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 20 | [`L1-box-d40_then_t3-mix_cheap-gasbo-slit15-g4b-outside-d100-circC-c2`](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md) (knee) | L1 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g4b, 55 Hz | 2 | pass | [0.95](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **6.7** / 15.1](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$70,000 / **$89,500** / $110,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$98,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 21 | [`L1-box-d40_then_t3-mix_cheap-gasr110-slit15-g4b-outside-d100-circC-c2`](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md) ⭐ | L1 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | g4b, 55 Hz | 2 | pass | [0.97](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **6.7** / 15.1](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$71,000 / **$90,500** / $111,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$99,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 22 | [`L1-box-d40_then_t3-mix_cheap-gasr110-slit15-welded-outside-d100-circC-c2`](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.md) | L1 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | welded, 75 Hz (est.) | 2 | pass | [0.98](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **6.7** / 15.1](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$71,500 / **$92,000** / $113,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$100,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-LASER-DEFAULT, R-COOLING |
| 23 | [`L1v3-box-d40-gas32-slit15-g3-outside-d508-circC-c2`](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | L1v3 | Ø40 | Ø40 as drawn, 32 L/min | g3, 43 Hz | 2 | pass | [0.61](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.7** / 14.4](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$59,500 / **$79,000** / $101,000](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$87,500](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 24 | [`L1v3-box-d40-gas32-slit15-g4b-outside-d508-circC-c2`](front/bom/L1v3-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md) | L1v3 | Ø40 | Ø40 as drawn, 32 L/min | g4b, 55 Hz | 2 | pass | [0.64](front/bom/L1v3-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.7** / 14.4](front/bom/L1v3-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$59,500 / **$79,500** / $101,500](front/bom/L1v3-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$88,000](front/bom/L1v3-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 25 | [`L1v3-box-d40-gasr47-slit15-g3-outside-d508-circC-c2`](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | L1v3 | Ø40 | Ø40 recipe, 47 L/min | g3, 43 Hz | 2 | pass | [0.70](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.7** / 14.4](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$59,500 / **$80,000** / $102,000](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$88,500](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 26 | [`L1v3-box-d40-gasr47-slit15-g4b-outside-d508-circC-c2`](front/bom/L1v3-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md) | L1v3 | Ø40 | Ø40 recipe, 47 L/min | g4b, 55 Hz | 2 | pass | [0.73](front/bom/L1v3-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#function-sub-scores) | [4.2 / **6.7** / 14.4](front/bom/L1v3-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$60,000 / **$80,500** / $103,000](front/bom/L1v3-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$89,000](front/bom/L1v3-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 27 | [`L1v3-box-d40_then_t3-mix_cheap-gasbo-slit15-g3-outside-d100-circC-c2`](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md) | L1v3 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 2 | pass | [0.84](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **7.2** / 15.1](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$66,000 / **$87,500** / $111,500](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$96,500](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-USED-OK |
| 28 | [`L1v3-box-d40_then_t3-mix_cheap-gasbo-slit15-g4b-outside-d100-circC-c2`](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md) | L1v3 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g4b, 55 Hz | 2 | pass | [0.88](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **7.2** / 15.1](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$66,000 / **$88,000** / $112,000](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$96,500](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-USED-OK |
| 29 | [`L1v3-box-d40_then_t3-mix_cheap-gasr110-slit15-g4b-outside-d100-circC-c2`](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md) | L1v3 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | g4b, 55 Hz | 2 | pass | [0.90](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#function-sub-scores) | [4.5 / **7.2** / 15.1](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$67,000 / **$89,000** / $113,000](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#the-all-in-lines-low--expected--high) | $8,500 | [$97,500](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-FRAME-60HZ, R-USED-OK |
| 30 | [`L1-box-d40-gas32-slit15-g3-outside-d508-circC-c1`](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) | L1 | Ø40 | Ø40 as drawn, 32 L/min | g3, 43 Hz | 1 | pass | [0.66](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.4** / 15.4](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$62,000 / **$78,500** / $96,500](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$87,000](front/bom/L1-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 31 | [`L1-box-d40-gas32-slit15-g4b-outside-d508-circC-c1`](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md) | L1 | Ø40 | Ø40 as drawn, 32 L/min | g4b, 55 Hz | 1 | pass | [0.69](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.4** / 15.4](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$62,500 / **$79,000** / $97,000](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$87,500](front/bom/L1-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 32 | [`L1-box-d40-gasr47-slit15-g3-outside-d508-circC-c1`](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) | L1 | Ø40 | Ø40 recipe, 47 L/min | g3, 43 Hz | 1 | pass | [0.75](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.4** / 15.4](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$62,500 / **$79,500** / $97,500](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$88,000](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 33 | [`L1-box-d40-gasr47-slit15-g4b-outside-d508-circC-c1`](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md) | L1 | Ø40 | Ø40 recipe, 47 L/min | g4b, 55 Hz | 1 | pass | [0.78](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.4** / 15.4](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$62,500 / **$80,000** / $98,000](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$88,500](front/bom/L1-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 34 | [`L1-box-d40-gasr47-slit15-welded-outside-d508-circC-c1`](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md) | L1 | Ø40 | Ø40 recipe, 47 L/min | welded, 75 Hz (est.) | 1 | pass | [0.79](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.4** / 15.4](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$63,000 / **$81,500** / $100,500](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$90,000](front/bom/L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-E8-3BARS, R-LASER-DEFAULT, R-COOLING |
| 35 | [`L1v3-box-d40-gas32-slit15-g3-outside-d508-circC-c1`](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) | L1v3 | Ø40 | Ø40 as drawn, 32 L/min | g3, 43 Hz | 1 | pass | [0.61](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.9** / 15.4](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$58,000 / **$77,000** / $98,500](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$85,500](front/bom/L1v3-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 36 | [`L1v3-box-d40-gas32-slit15-g4b-outside-d508-circC-c1`](front/bom/L1v3-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md) | L1v3 | Ø40 | Ø40 as drawn, 32 L/min | g4b, 55 Hz | 1 | pass | [0.64](front/bom/L1v3-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.9** / 15.4](front/bom/L1v3-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$58,000 / **$77,500** / $99,000](front/bom/L1v3-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$86,000](front/bom/L1v3-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 37 | [`L1v3-box-d40-gasr47-slit15-g3-outside-d508-circC-c1`](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) | L1v3 | Ø40 | Ø40 recipe, 47 L/min | g3, 43 Hz | 1 | pass | [0.70](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.9** / 15.4](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$58,500 / **$78,000** / $99,500](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$86,500](front/bom/L1v3-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 38 | [`L1v3-box-d40-gasr47-slit15-g4b-outside-d508-circC-c1`](front/bom/L1v3-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md) | L1v3 | Ø40 | Ø40 recipe, 47 L/min | g4b, 55 Hz | 1 | pass | [0.73](front/bom/L1v3-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [4.9 / **7.9** / 15.4](front/bom/L1v3-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$58,500 / **$78,500** / $100,000](front/bom/L1v3-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$87,000](front/bom/L1v3-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 39 | [`L1-box-d40_then_t3-mix_cheap-gasbo-slit15-g3-outside-d100-circC-c1`](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md) | L1 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 1 | pass | [0.91](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.3 / **8.1** / 16.4](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$68,500 / **$87,000** / $106,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$95,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 40 | [`L1-box-d40_then_t3-mix_cheap-gasbo-slit15-g4b-outside-d100-circC-c1`](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md) | L1 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g4b, 55 Hz | 1 | pass | [0.95](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.3 / **8.1** / 16.4](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$69,000 / **$87,500** / $107,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$96,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 41 | [`L1-box-d40_then_t3-mix_cheap-gasr110-slit15-g4b-outside-d100-circC-c1`](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md) | L1 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | g4b, 55 Hz | 1 | pass | [0.97](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.3 / **8.1** / 16.4](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$69,500 / **$88,500** / $108,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$97,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-LASER-DEFAULT, R-COOLING |
| 42 | [`L1-box-d40_then_t3-mix_cheap-gasr110-slit15-welded-outside-d100-circC-c1`](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md) | L1 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | welded, 75 Hz (est.) | 1 | pass | [0.98](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.3 / **8.1** / 16.4](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$70,000 / **$90,000** / $111,000](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$98,500](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-LASER-DEFAULT, R-COOLING |
| 43 | [`L1v3-box-d40_then_t3-mix_cheap-gasbo-slit15-g3-outside-d100-circC-c1`](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md) | L1v3 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 1 | pass | [0.84](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.3 / **8.6** / 16.4](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$64,500 / **$85,500** / $109,000](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$94,000](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-USED-OK |
| 44 | [`L1v3-box-d40_then_t3-mix_cheap-gasbo-slit15-g4b-outside-d100-circC-c1`](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md) | L1v3 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g4b, 55 Hz | 1 | pass | [0.88](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.3 / **8.6** / 16.4](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$64,500 / **$86,000** / $109,500](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$94,500](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-USED-OK |
| 45 | [`L1v3-box-d40_then_t3-mix_cheap-gasr110-slit15-g4b-outside-d100-circC-c1`](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md) | L1v3 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | g4b, 55 Hz | 1 | pass | [0.90](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.3 / **8.6** / 16.4](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$65,500 / **$87,000** / $110,500](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$95,500](front/bom/L1v3-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K, R-CARDS-POS | R-WEEKS-3, R-FRAME-60HZ, R-USED-OK |
| 46 | [`L1v2-box-d40-gas32-slit15-g3-outside-d508-circC-c1`](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) | L1v2 | Ø40 | Ø40 as drawn, 32 L/min | g3, 43 Hz | 1 | pass | [0.66](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [5.2 / **8.9** / 15.4](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$60,000 / **$77,000** / $97,000](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$85,500](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 47 | [`L1v2-box-d40-gas32-slit15-g4b-outside-d508-circC-c1`](front/bom/L1v2-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md) | L1v2 | Ø40 | Ø40 as drawn, 32 L/min | g4b, 55 Hz | 1 | pass | [0.69](front/bom/L1v2-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [5.2 / **8.9** / 15.4](front/bom/L1v2-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$60,000 / **$77,500** / $97,500](front/bom/L1v2-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$86,000](front/bom/L1v2-box-d40-gas32-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 48 | [`L1v2-box-d40-gasr47-slit15-g3-outside-d508-circC-c1`](front/bom/L1v2-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) | L1v2 | Ø40 | Ø40 recipe, 47 L/min | g3, 43 Hz | 1 | pass | [0.75](front/bom/L1v2-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [5.2 / **8.9** / 15.4](front/bom/L1v2-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$60,000 / **$78,000** / $98,500](front/bom/L1v2-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$86,500](front/bom/L1v2-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 49 | [`L1v2-box-d40-gasr47-slit15-g4b-outside-d508-circC-c1`](front/bom/L1v2-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md) | L1v2 | Ø40 | Ø40 recipe, 47 L/min | g4b, 55 Hz | 1 | pass | [0.78](front/bom/L1v2-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [5.2 / **8.9** / 15.4](front/bom/L1v2-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$60,500 / **$78,000** / $99,000](front/bom/L1v2-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$87,000](front/bom/L1v2-box-d40-gasr47-thor-slit15-g4b-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-E8-3BARS, R-USED-OK |
| 50 | [`L1v2-box-d40-gasr47-slit15-welded-outside-d508-circC-c1`](front/bom/L1v2-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md) | L1v2 | Ø40 | Ø40 recipe, 47 L/min | welded, 75 Hz (est.) | 1 | pass | [0.79](front/bom/L1v2-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md#function-sub-scores) | [5.2 / **8.9** / 15.4](front/bom/L1v2-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$61,000 / **$79,500** / $101,500](front/bom/L1v2-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$88,000](front/bom/L1v2-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-E8-3BARS, R-USED-OK |
| 51 | [`L1v2-box-t3-mix_cheap-gasbo-t3_hopper-g3-outside-d100-circC-c1`](front/bom/L1v2-box-t3-mix_cheap-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c1.md) | L1v2 | T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 1 | pass | [0.91](front/bom/L1v2-box-t3-mix_cheap-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [6.3 / **9.1** / 16.7](front/bom/L1v2-box-t3-mix_cheap-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$67,000 / **$87,000** / $110,000](front/bom/L1v2-box-t3-mix_cheap-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$95,500](front/bom/L1v2-box-t3-mix_cheap-gasbo-thor-t3_hopper-g3-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-USED-OK |
| 52 | [`L1v2-box-t3-mix_cheap-gasbo-t3_hopper-g4b-outside-d100-circC-c1`](front/bom/L1v2-box-t3-mix_cheap-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c1.md) | L1v2 | T3 (E8 bars) | T3 BO case, 90 L/min | g4b, 55 Hz | 1 | pass | [0.95](front/bom/L1v2-box-t3-mix_cheap-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [6.3 / **9.1** / 16.7](front/bom/L1v2-box-t3-mix_cheap-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$67,500 / **$87,500** / $110,500](front/bom/L1v2-box-t3-mix_cheap-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$96,000](front/bom/L1v2-box-t3-mix_cheap-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-USED-OK |
| 53 | [`L1v2-box-d40_then_t3-mix_cheap-gasbo-slit15-g3-outside-d100-circC-c1`](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md) | L1v2 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g3, 43 Hz | 1 | pass | [0.91](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.6 / **9.6** / 16.4](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$66,500 / **$85,500** / $107,500](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$94,000](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-USED-OK |
| 54 | [`L1v2-box-d40_then_t3-mix_cheap-gasbo-slit15-g4b-outside-d100-circC-c1`](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md) | L1v2 | Ø40, then T3 (E8 bars) | T3 BO case, 90 L/min | g4b, 55 Hz | 1 | pass | [0.95](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.6 / **9.6** / 16.4](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$66,500 / **$86,000** / $108,000](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$94,500](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-PART-GAS, R-FRAME-60HZ, R-USED-OK |
| 55 | [`L1v2-box-d40_then_t3-mix_cheap-gasr110-slit15-g4b-outside-d100-circC-c1`](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md) | L1v2 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | g4b, 55 Hz | 1 | pass | [0.96](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.6 / **9.6** / 16.4](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$67,500 / **$87,000** / $109,000](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$95,500](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-FRAME-60HZ, R-USED-OK |
| 56 | [`L1v2-box-d40_then_t3-mix_cheap-gasr110-slit15-welded-outside-d100-circC-c1`](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md) | L1v2 | Ø40, then T3 (E8 bars) | T3 recipe, 110 L/min | welded, 75 Hz (est.) | 1 | pass | [0.97](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md#function-sub-scores) | [5.6 / **9.6** / 16.4](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md#critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks) | [$68,000 / **$88,000** / $111,500](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.md#the-all-in-lines-low--expected--high) | $8,500 | [$97,000](front/bom/L1v2-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.csv) | R-WEEKS-6, R-PRICE-35K | R-WEEKS-3, R-USED-OK |
<!-- END front -->

## The picks, and what would change them

Each scenario re-evaluates the picks with one fact changed, in a fresh process
([`front/sensitivities.md`](front/sensitivities.md)). Changes are in expected weeks, with the high end noted when it
moves, and in the expected all-in. A change to facility work is noted separately.

<!-- BEGIN picks -->
| Scenario | [knee, requirements applied](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md) | [fastest real part](front/bom/L1-box-d40-gasr47-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | [knee (optimizer's rule)](front/bom/L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md) | [fastest](front/bom/L1c-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c2.md) | [cheapest](front/bom/L1v2-box-d40-gas32-thor-slit15-g3-outside-eksma-d508-circC-fepre-c1.md) |
|---|---|---|---|---|---|
| **The plan** (weeks low / exp / high; all-in expected, and with facility work) | 4.5 / **6.7** / 15.1; $90,500 ($99,000) | 4.2 / **6.2** / 14.4; $81,500 ($90,000) | 4.5 / **6.7** / 15.1; $89,500 ($98,000) | 4.2 / **6.1** / 14.4; $90,500 ($99,500) | 5.2 / **8.9** / 15.4; $77,000 ($85,500) |
| OSH Cut shipped, not picked up | no change | no change | no change | no change | no change |
| a re-cut after fit-up, picked up | no change | no change | no change | no change | no change |
| the re-cut shipped | no change | no change | no change | no change | no change |
| barrier only for service | no change | no change | no change | no change | no change |
| 3 on the cabinet | +0.00 wk (high -0.6) | +0.00 wk (high -0.6) | +0.00 wk (high -0.6) | +0.00 wk (high -0.6) | +0.00 wk (high -0.3) |
| chiller, not the loop | +0.00 wk, -$2,000 | +0.00 wk, -$2,000 | +0.00 wk, -$2,000 | no change | no change |
| Facilities in 2 weeks | no change | no change | no change | no change | no change |
| EKSMA dump in stock | no change | no change | no change | no change | no change |
| field evaluation as assembly ends | no change | no change | no change | no change | no change |
| the used laser passes | -0.38 wk (high -2.5) | -0.38 wk (high -2.5) | -0.38 wk (high -2.5) | -0.25 wk (high -2.5), -$1,500 | -0.62 wk (high -2.5), -$1,000 |
| all five at once | -0.98 wk (high -2.5) | -0.97 wk (high -2.5) | -0.98 wk (high -2.5) | -0.25 wk (high -2.5), -$1,500 | -0.62 wk (high -2.5), -$1,000 |
<!-- END picks -->

- **Why a single change does nothing.** On the expected chain, four tasks finish within days 20–23.5:
  - Facilities' cooling tie-in for the water-cooled laser (2–8 weeks, 4 expected; an estimate from #411), at day 20;
  - "S2 full power into the dump: parts in", at day 20, held by EKSMA's out-of-stock dump (L9, 10–20 days) and the
    service barrier's purchase order (S9, Laservision USA, 10–14 working days for the PO);
  - the field evaluation, at day 23.4, after FT-1's re-commission at day 15.9.

  Then come the Class 1 check at full power with the LSO (day 23.5), first tracks (24.5), FT-1's powder layers
  (27.1), first coupons (29.3) and, for the pick, first bars (31.6). L1 also carries a used-laser risk allowance of
  1.9 working days: p = 0.15 of losing 2.5 weeks.
- **The used laser passing its bench test** is the one single change that moves the pick's expected weeks: 6.7 →
  6.3. Three people on the control cabinet instead of two pull in only the high end (−0.6 weeks).
- **Facilities saying no to the chilled-water loop** puts the TEYU CW-6000DN on its own circuit. That costs about
  $2,000 less and takes the same weeks. The loop's gain is no third circuit and 0.3 kW into the room instead of
  1.9–2.5 kW (R-COOLING), not money or time. The chiller stays as the fallback level (`cooling=chiller`).
- **Weights.** In 1,000 random draws of the function weights, the optimizer's knee was the knee 32 % of the time.
  Its g3-frame twin was the knee 25 % of the time, and the Ø40-only points with the gas run's 47 L/min recipe 20 %
  and 19 % ([`front/knee.md`](front/knee.md)). The pick itself was the knee in 1.3 % of draws: the knee rule sees
  only function, weeks and price, and the BO case is about $1,000 cheaper for 0.016 less function. The pick comes
  from the requirements (R-PART-GAS on the worst mesh), not from the weights.
- **One variable at a time** (from the optimizer's knee; [`front/knee.md`](front/knee.md)):
  - If L1 is gone or not as described, the next laser is L1c: −0.1 weeks, +$10,000.
  - If Facilities can't free 1PA-3,5 and 1PA-12 (plan C): +0.4 weeks, and $1,500 more facility work.
  - If the field evaluation can't be booked before assembly: +2.5 weeks.
  - With one person instead of two: +1.4 weeks, −$2,000.
  - With the Zaber X-VSR20A piston instead of the Thorlabs stage: +1.1 weeks, +$500.
  - Swapping to the 120 V L1v2: +1.7 weeks, −$1,500. To L1v3: +0.5 weeks, −$1,500, function −0.07. To a new
    YLR-300-AC: +12.3 weeks, +$12,500.
  - If the Ø40 hopper had kept its 3.0 mm slot (before #413): function −0.27, from 2.0 layers a stroke to an
    overdose.
- **A preference for E8 bars by 6 weeks** isn't reachable either: the fastest E8-bar point is 6.6 weeks
  (`L1-box-t3-mix_fast-gasr110-g4b-c2`, $94,000 all-in).

## Getting under 6 weeks

None of these is in the plan, because each needs an answer from outside the lab, or from the laser on the bench.
Each one, and what it would take:

| Hold on the path | What would pull it in | Who decides |
|---|---|---|
| Facilities' cooling tie-in (2–8 weeks, #411's estimate) | Ask on day 0. Or use the air-cooled L1c, which needs no building water: it is the fastest front point, 6.1 weeks at $90,500 all-in | BYU Facilities |
| EKSMA's 1 kW dump, out of stock (10–20 days) | Back in stock (2–4 days). The Ophir dump costs $3,000 more and doesn't move the weeks alone | EKSMA |
| The service barrier's purchase order (S9, 10–14 working days) | The LSO allows alignment on the guide laser, so the barrier is needed only for service | BYU's Laser Safety Officer |
| The field evaluation (IFC 319.3.2) | Booked for the day assembly ends (0.5 weeks expected instead of 1.5) | An approved agency |
| The used laser's risk allowance (0.4 weeks for L1) | The bench test passes on arrival | The laser, on the bench |

With all five, the fastest real part is at 5.3 weeks, the fastest E8 bars at 5.4 and the pick at 5.7. That is
under the threshold at the expected end only. The high ends come down only to about 12 weeks, because the late chain
waits on the field evaluation's late end.

## Price: why nothing is near $35,000

Where the pick's money goes, line by line (from its [BOM](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md)):

<!-- BEGIN money -->
| All-in line | Low | Expected | High | Source |
|---|---:|---:|---:|---|
| Bought parts (listing prices) | $43,500 | $54,000 | $64,000 | lines below |
| Freight inside listing prices (not taxed) | $500 | $500 | $500 | lasers' and scan head's freight |
| Made parts (outside vendors) | $5,500 | $5,500 | $5,500 | lean/out/made-parts.csv; T3, Ø25 and cube pieces: fab/out/xometry-quotes.csv lowest tier |
| Filament: 1 kg PC, 1 kg PETG | under $250 | under $250 | under $250 | lean/prices.csv |
| Argon refills and cylinder rental | $1,500 | $2,500 | $3,500 | T3 at 110 L/min: 5 builds at 19.1-19.6 m3 (configurations.csv argon_per_build_m3 at 86 L/min, scaled by the fl |
| AlSi10Mg powder | under $250 | $500 | $500 | 1055-1681 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | under $250 | under $250 | under $250 | estimate |
| Consumables | under $250 | under $250 | $500 | estimate |
| Shipping not in the listings (allowance) | $500 | $1,500 | $2,000 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $3,500 | $4,500 | $5,500 | on goods |
| BYU shop time at $65/h | $0 | $0 | $0 | 0.0 / 0.0 / 0.0 h |
| Safety gate's fixes (SAF-BEAMCATCH, SAF-WIN-CAM, SAF-O2-STROBE), with tax and shipping | $500 | $500 | $500 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Filter-change bag-out kit less its scoop (SAF-BAGOUT's bags and butyl gloves; S18 has the scoop), estimate | under $250 | under $250 | under $250 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Contingency, 10 % | $5,500 | $7,000 | $8,500 | not on labor; on the facility rows it is listed with them |
| Used-laser risk allowance: used, with returns or a guarantee: time lost, price refunded (p = 0.15), estimate | $0 | under $250 | $500 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $8,000 | $11,500 | $15,500 | 13.0-26.0 days x 8 h x 2, 20 h hand work, 13-34 h changes, 47 orders, 18 h for the safety and circuit rows |
| Control cabinet build at $30/h: 50 / 82 / 139 h (controls run, estimate) | $1,500 | $2,500 | $4,000 | desktop-lpbf/pareto/controls/hours.py and schedule.py (staged build, 2 people at 6 h a day; out/controls-sched |
| **All-in, facility work apart** | **$71,000** | **$90,500** | **$111,000** | |
| Facility work: CB 154 circuits and cabinet supplies, estimate | $500 | $1,000 | $1,500 | plan C: EL-CIRC-C, EL-PSU-RIGHT (desktop-lpbf/pareto/controls/options.csv (merged)) |
| Facility work: Safety gate's baseline items the lean FT-1 doesn't list (SAF-EXHAUST-RUN), with tax and shipping | $500 | $1,000 | $2,000 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Facility work: Field evaluation by an approved agency (SAF-FIELD-EVAL), estimate | $2,500 | $6,000 | $20,000 | desktop-lpbf/pareto/safety/options.csv (merged); IFC 2024 319.3.2 |
| Facility work: its 10 % contingency | $500 | $1,000 | $2,500 | |
| **With facility work** | **$74,500** | **$99,000** | **$137,000** | |

Its bought and made lines by group (before tax and shipping; every line's vendor, status and source are in [`front/bom/L1-box-d40_then_t3-mix_cheap-g...csv`](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.csv)):

| Group | Lines | Low | High |
|---|---:|---:|---:|
| lean FT-1 | 54 | $22,000 | $28,500 |
| safety kit (#412) | 22 | $11,500 | $21,000 |
| cooling | 1 | $4,000 | $5,500 |
| bed | 7 | $2,000 | $4,000 |
| laser | 1 | $2,500 | $2,500 |
| made part: Xometry least | 11 | $2,500 | $2,500 |
| bench and fixturing (#409) | 10 | $1,500 | $2,000 |
| made part: T3 pieces (the outsourced-parts run's per-piece quotes) | 14 | $1,500 | $1,500 |
| made part: flat: OSH Cut | 16 | $1,000 | $1,000 |
| cabinet (#408) | 1 | $0 | $500 |
| t3_gas | 1 | $500 | $500 |
| frame | 1 | under $250 | $500 |
| cylinder | 1 | under $250 | under $250 |
| made part: flat: SendCutSend | 3 | under $250 | under $250 |
| made part: Al 6061, SLM (JLC3DP) (cheapest of 5 offers) | 2 | under $250 | under $250 |
| made part: hand: diamond saw, drill, lap (H4's Macor rod) | 1 | $0 | $0 |
| made part: printed on the H2D (PC) | 2 | $0 | $0 |

**Orders:** 51 in all. On purchase orders (10-14 working days before each goes out, in the weeks): Laservision USA ($14,500 at the high end with tax and shipping), Chilled-water loop parts ($6,000 at the high end with tax and shipping). The other 49 go on cards, $57,000 at the high end, so at least 6 cards' $10,000 monthly limits in December. The largest card orders: Zaber $3,500, McMaster (dust vacuum) $3,500, 80/20 Inc. $3,000, McMaster $3,000, OCO Industrial (laser, LTL) $3,000, Xometry $3,000.

**BYU-side work:** 474 h expected of assembly, commissioning, orders, hand work and the cabinet build (the controls run's 50 / 82 / 139 h are in it), at the $30/h placeholder; no BYU shop time. The point's [BOM](front/bom/L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-g4b-outside-eksma-d100-circC-fepre-c2.md#byu-side-work) splits the hours.
<!-- END money -->

The pick's all-in is $90,500. Without the labor line it is about $76,000, and without labor and sales tax about
$71,500: the three ways OQ-35K-COVERS asks for. Its bought parts, freight and made parts alone come to about $59,500
expected, which is the basis the decision video uses. The safety kit and the cabinet table are
in every point. The kit is $11,500–21,000 in parts before tax and shipping, and the barrier (S9) is $7,000–12,500 of
it. The price a vendor charges BYU is a **quote** (read from the vendor's page, with its date in `parts.csv` or the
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
| R-SAFE-GATE | hard | 56 | 0 |  | safety_pass == True, where safety_pass = safety_laser and safety_gas_o2 and safety_powder and safety_elec; drop every design with safety_pass != True  |
| R-SAFETY-KIT | hard | 56 | 0 |  | bom has eyewear rated at 1070 nm, a barrier over the strip doors and a do-not-enter sign, each with part, spec and price, and price_exp includes them |
| A-INERT-CYL | hard | 28 | 0 | 28 task | argon_cylinders_on_site <= 2 and not manifolded and no dewar; otherwise the industrial hygienist's review is a task in weeks_exp |
| R-WEEKS-6 | hard | 0 | 56 |  | weeks_exp <= 6 (working weeks, holidays excluded, from a Monday order to first coupons); report whether weeks_high <= 6 too |
| R-PRICE-35K | hard | 0 | 56 |  | price_exp < 35000 (all-in as R-ALLIN defines it, facility work left out per R-FACILITY-APART); report whether price_high < 35000 too |
| R-BYU-ASSEMBLES | hard | 56 | 0 |  | route in {outside, outside_rush} and byu_shop_h is minor (hand finishing, a few hours); route in {byu_shop, byu_shop_rush} fails |
| R-D40-OVERDOSE-FIX | hard | 46 | 0 | 10 n/a | if bed in {d40, d40_then_t3}: hopper in {slit15, shutter}, never 'slot3_as_drawn' |
| R-CLOSED-LOOP | hard | 0 | 0 | 56 partly | monitoring == 'full' or (monitoring == 'deferred' and ports_fitted == True: the mounts, ports and cables for camera, lights, coaxial photodiode, AE an |
| R-CARDS-POS | hard | 0 | 14 | 42 edge | for each order: pay in {card, po}; if pay == 'card': order_total (with tax and shipping) <= 3500 and the card's month total <= 10000; else pay == 'po' |
| R-SIEVE | hard | 56 | 0 |  | the hopper and recoater evidence (DEM) uses a 20-63 um cut; a commercial machine accepts 20-63 um powder |
| FM-NO-INHOUSE-LASER | hard | 56 | 0 |  | the laser source is a bought unit (every front design passes) |
| R-WEEKS-3 | goal | 0 | 56 |  | weeks_exp <= 3 |
| R-PART-POWER | goal | 56 | 0 |  | alsi10mg_in_window == True at laser_w and the design's spot size (process-window or melt-pool simulation at that power) |
| R-PART-GAS | goal | 28 | 28 |  | shear_pa_max <= 0.118 on every mesh of the convergence study (no powder lift), and the gas sheet covers the bed (study's mark: >= 2.5 m/s over >= 80 % |
| R-PART-SPREAD | goal | 56 | 0 |  | hopper != 'slot3_as_drawn', and DEM (or a measurement) shows about one layer's dose a stroke |
| R-FRAME-60HZ | goal | 9 | 47 |  | frame_hz >= 60 (first mode with the full head, as fixed to its table, worst mesh) |
| R-SPECIMEN | preference | 28 | 0 | 28 allowed | coupon == 'e8_subsize' (bed in {t3, d40_then_t3}); a design with coupon in {mini_bar, cube} (bed in {d40, d25}) counts only if no safe design with cou |
| R-E8-3BARS | preference | 28 | 28 |  | bed in {t3, d40_then_t3} and bars_per_build >= 3 (sub-size E8 flat bars) |
| R-LASER-DEFAULT | preference | 25 | 0 | 31 reason | default: laser_mains == '120V' and laser_w == 300 and circuits == 'existing'; any other laser carries a linked reason (simulation, quote or datasheet) |
| R-COOLING | preference | 34 | 22 |  | laser_cooling == 'air' preferred; if 'water', price and weeks include a chiller and its circuit (or a costed chilled-water tap, OQ-CHILLED-WATER) |
| R-USED-OK | process rule | 22 | 34 |  | laser_new_used == 'used' implies laser_returns == True (it can be tested inside a return window or guarantee), and weeks_high and price_high carry the |
<!-- END reqs -->

- **The two hard fails are the thresholds,** R-WEEKS-6 and R-PRICE-35K, on every point. The gate, the safety kit,
  BYU only assembles, the Ø40 overdose fix, the sieve and no in-house laser pass on every point. R-CLOSED-LOOP is
  partly met everywhere: monitoring is deferred, with its glands and MK-15c's AE face in place and the ports to come.
  A-INERT-CYL and R-CARDS-POS are below. Of the goals, power for a real part and spreading pass on every point.
- **R-PART-GAS misses on 28 points.** These are the Ø40 points on the drawn nozzle at 32 L/min, and the T3 points on
  the BO case, whose sheet is 67 % on the medium mesh. The pick uses the gas run's recipes (47 L/min for the Ø40,
  110 L/min for the T3), which pass on the worst mesh.
- **R-CARDS-POS fails on the 14 L1v3 points.** The eBay laser is $6,500, over a card's $3,500 limit, so buying it is
  a question for purchasing. The other 42 are "edge": Zaber's order is $3,438 with tax at the low shipping estimate
  and $3,518 at the high one. The pick has 49 card orders, $57,000 at the high end, so it needs at least six cards'
  $10,000 monthly limits in December (five to seven across the front).
- **A-INERT-CYL is a task on every T3 point.** The second cylinder on a manifold (G2b) needs the industrial
  hygienist's review. At 110 L/min a build uses about 2.0 cylinders (an estimate), so there's no margin. Asked on day
  0, the review is off the path to first print.
- **R-FRAME-60HZ:** only the 9 points with the welded frame (75 Hz, an estimate) reach 60 Hz. The braced gantry
  (g4b) is 55.4 Hz and the plain one (g3) 43 Hz. The chamber run's aluminum plate portal (CH-16) would add about
  $2,500 for 89 Hz, or 58 Hz, which its bench tap test decides.
- **R-USED-OK passes only for L1** (the 30-day guarantee); L1c, L1v2 and L1v3 have neither a return window nor a
  guarantee. **R-LASER-DEFAULT** (the 120 V YLR-300-AC) passes on the 25 L1v2 and L1v3 points and asks for a reason
  on the 31 L1 and L1c points. The pick's reason: the guarantee and 400 W, where the used 120 V units have no
  guarantee and L1v3's points that score over 0.9 take 7.2 weeks or more.
- **Open questions** that no run can answer: the purge's O2 level on real hardware (OQ-PURGE-O2), the 120 V circuit
  (OQ-120V-CIRCUIT), whether the building's chilled water can take the load (OQ-CHILLED-WATER), and what the
  $35,000 is meant to cover (OQ-35K-COVERS).

## Decision video v3.1's configurations A–F

Each configuration from decision video v3.1 (PR 414), evaluated here with today's facts and labeled with its
machine. Its "parts basis" is the same basis as the video's prices: bought parts, freight, made parts and shop time.
The all-in adds labor, tax, contingency, the safety kit and cooling, and "with facility work" adds CB 154's circuits,
the exhaust run and the field evaluation.

<!-- BEGIN video -->
| Config | Machine | What | Safety | Function | Weeks (low / exp / high) | All-in, facility work apart (low / exp / high) | With facility work, exp. | Parts, made parts and shop (the video's basis) | Video's cost and first coupons | First coupons here (low to high) | On the front? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **A** | FT-1 | used 400 W, machined at BYU | pass | 0.699 | 4.5 / 6.7 / 15.1 | $70,000 / $92,500 / $117,500 | $101,500 | $49,000-77,500 | $42,500-67,500; Jan 12 to Feb 3 | Jan 21 to Apr 6 | no: 10 front points beat it; the cheapest is $81,500 all-in at 6.2 weeks, function 0.751 |
| **B** | FT-1 | used 400 W, flat parts cut at rush | pass | 0.699 | 4.5 / 6.7 / 15.1 | $70,500 / $93,500 / $118,500 | $102,000 | $49,500-78,000 | $44,000-62,500; Jan 6 to Feb 3 | Jan 21 to Apr 6 | no: 11 front points beat it; the cheapest is $81,500 all-in at 6.2 weeks, function 0.751 |
| **C** | FT-1 | used 200 W backup, flat parts cut at rush | pass | 0.647 | 4.5 / 6.7 / 15.1 | $70,500 / $93,500 / $118,000 | $102,000 | $49,500-78,000 | $44,000-62,500; Jan 6 to Feb 3 | Jan 21 to Apr 6 | no: 15 front points beat it; the cheapest is $80,500 all-in at 6.2 weeks, function 0.66 |
| **D (used)** | FT-1 | IPG YLR-300-AC on 120 V, the used unit (the plan) | pass | 0.695 | 4.8 / 8.4 / 15.1 | $68,500 / $91,500 / $119,000 | $102,000 | $48,000-75,000 | $44,500-62,000; Jan 25 to Feb 25 | Jan 22 to Apr 6 | no: 25 front points beat it; the cheapest is $78,000 all-in at 7.9 weeks, function 0.695 |
| **D (new)** | FT-1 | IPG YLR-300-AC on 120 V, a new one (the plan) | pass | 0.695 | 15.2 / 19.0 / 22.9 | $77,500 / $106,000 / $136,500 | $116,000 | $55,500-93,500 | $44,500-62,000 + the new laser's price; Mar 24 to Apr 28 | Apr 6 to May 31 | no: 44 front points beat it; the cheapest is $78,000 all-in at 8.9 weeks, function 0.747 |
| **F** | FT-1V | vacuum cube, used 400 W, machined at BYU | pass | 0.692 | 4.6 / 8.0 / 16.7 | $83,500 / $106,000 / $130,500 | $115,500 | $60,000-87,500 | $49,000-71,500; Jan 20 to Feb 24 | Jan 22 to Apr 16 | no: 28 front points beat it; the cheapest is $78,000 all-in at 7.9 weeks, function 0.695 |
<!-- END video -->

None of A–F is on the front. The last column counts the front points that dominate each one (at least as good on
function, weeks and price, and better on one) and names the cheapest of them. Each configuration is the optimizer's
knee with the video's choices put in, so A and F keep BYU's shop for the machined parts, which "BYU only assembles"
rules out. E (a new PRC-made 500 W laser, by quote) has no price, so it isn't evaluated. The video's own prices are
lower than the all-in because the video leaves out labor, tax, contingency, the safety kit, cooling and the field
evaluation.

## The 120 V YLR-300-AC

The request names the 120 V, 300 W YLR-300-AC on CB 154's circuits. The process run (#390) found three ways to get one:

| Level | What it is | Best front point | Why not the pick |
|---|---|---|---|
| L1v1 | New, from IPG, by quote | not on the front | About 19 weeks to first print (IPG's lead); +$12,500 against L1 |
| L1v2 | Used, imported as-is, on a purchase order | 8.9 weeks, $77,000 all-in, function 0.66 (the cheapest point on the front) | The PO and the import hold it to 8.9 weeks; no guarantee or return window (R-USED-OK) |
| L1v3 | Used, an eBay listing, unverified | 6.7 weeks, $79,000 all-in, function 0.61 (the drawn Ø40 gas case); its best-scoring point is 0.90 at 7.2 weeks and $89,000 | One $6,500 order, over a card's limit; unverified, with no guarantee |

On the knee, swapping L1 for L1v2 costs 0.005 of function (300 W against 400 W), saves $1,500 and adds 1.7 weeks.
The 120 V lasers are air-cooled, so they need neither building water nor a third circuit: a CW-5000DI recirculator
cools the scan head and the dump. Which 120 V circuit the laser uses is still for Facilities to confirm
(OQ-120V-CIRCUIT).

## OSH Cut: pickup, re-cuts and moving parts

- **Pickup.** OSH Cut is in Spanish Fork, so BYU can pick parts up on OSH Cut's ship day: Standard ships Wednesday
  Dec 17 and Priority Rush Monday Dec 15, with no transit. The run uses pickup for every OSH Cut line. It changes
  no point's weeks; shipped instead, the price rises by under $500 and the weeks are the same. The flat parts are in
  hand by day 3–4, and the first task that needs them starts at day 12 or later.
- **A re-cut after fit-up** adds 2–3 days picked up (Priority Rush) or 3–5 shipped. Neither moves first print.
- **Moving more parts to OSH Cut.** The only made parts left elsewhere that OSH Cut's processes could make are
  SendCutSend's small flat pieces: the Ø40 hopper walls MK-08a/b/c, and the T3's MK-28a–d and MK-30 ($81 in all).
  The hopper walls are the parts most likely to be re-cut after #413, and one pickup counter would make a re-cut a
  2–3 day job instead of 3–5. OSH Cut has quoted only two of them (MK-28d and MK-30), and both cost a little more
  there because of its per-part minimum (under $25 each). The machined parts (Xometry, JLCCNC, JLC3DP) can't move: OSH Cut
  lists laser and tube cutting, bending, tapping, countersinking, PEM inserts, powder coating and welding, but no
  CNC milling or turning. The welded frame (75 Hz, an estimate) could be an OSH Cut weldment, but it needs a quote.

## The other fold-ins

- **Chilled water (#411, PR 417)** is the plan's cooling for the water-cooled lasers (L1 and the other 208 V
  water-cooled units). The loop is $4,000–5,500 with the tie-in, and the TEYU CW-6000DN on its own 20 A circuit is
  the fallback level, at about $2,000 less. The air-cooled YLR-300-AC needs only a CW-5000DI recirculator for the
  head and dump.
- **The safety kit (#412, PR 419)** is in every point's bill: eyewear, the service barrier, the lit door sign,
  powder handling, bonding, respirators, storage and signs (S7–S28). The gate reads the kit from the bill, and a design
  missing any of it fails. The kit replaces five of the gate's own add-on rows, so nothing is counted twice.
- **The cabinet table (#408, PR 420)** is in every point (C6b, H2c). Fixturing (#409, PR 421, not merged) is read
  from its branch at `79ef30dc`, where B9 is four base plates ($200–340). Its next commit, `35e3aa18` (19:48 UTC),
  only adds a spacer to C6b's description, at the same price.
- **The hopper fix (#413, PR 418)** is the `slit15` powder level: a 1.5 mm slit with 1.0 mm lips, pulsed, at 2.0
  layers a stroke in the DEM. The shutter is a separate level (function −0.03 on the knee). #413's not-done list
  says it is required for 316L.
- **CAD fidelity (#407, PR 415)** changes only how the CAD looks (the scan head's finish, the lens), so no number
  moves.
- **The CNT leads** ([`cnt-leads/`](cnt-leads/)) are leads, not swaps. Each was checked against its source, and none
  is a variable here. The suggested machined-vs-stock axis ([`stock_vs_machined.csv`](cnt-leads/stock_vs_machined.csv))
  matters mostly for FT-1V's cube, whose ports and window mount can be bought ported. The box on the front has no
  stock window mount. Mounting the gas panel's valves on the Justrite stand's own panel saves a few hundred dollars
  and 2–6 BYU hours (an estimate). The shared parts
  (the Macurco OX-6, IDEC operators) save nothing until someone reads a price break.
- **Two-sided recoating (issue 422)** was still running at this run's last check. Its draft recommends keeping the
  one-sided recoat: layers wait on the plate's heat, so a one-pass recoat saves 0–9 minutes on a three-bar build and
  0–4 on the Ø40. It would cost under $500 and 16–28 shop hours for the Ø40, and $1,000–5,000 and 20–35 shop hours
  for the T3. Added as a variable, it would be dominated at every point, since it costs money and weeks and moves no
  sub-score.

## What the children left open

The items from each child's not-done list that could move a number on this front:

| Child | Open items that bear on the front |
|---|---|
| Safety gate (#386, PR 395) | Nobody at BYU (the LSO, EHS, the Fire Marshal) has seen the gate; it is a design screen. Nine options are estimates (the field evaluation, the exhaust run, the bag-out kit, a new circuit and others), and so are the approval weeks. CB 154's ceiling, fresh air, rack space and 1PA-12 are unconfirmed |
| Chamber and frame (#387, PR 410) | The bench tap test decides 89 or 58 Hz for the flange. The flange's head holes and its weld aren't drawn or quoted |
| Bed and recoater (#388, PR 400) | The brush isn't simulated, multi-layer spreading isn't run, and the hopper DEM is coarse-grained. MISUMI, McMaster and Zoro prices weren't read |
| Gas CFD (#389, PR 397) | The T3's share at 2.5 m/s rises 3–7 points per mesh level and doesn't converge. The recommended nozzles have no quotes (priced from the nearest quoted parts), and the exit's evenness needs a bench check |
| Laser and process (#390, PR 399) | No live price for a new YLR-300-AC. The hurrySCAN's focusing lens is unknown, so the spot sizes assume a collimated beam. Running the hurrySCAN 25 dry at 300 W is unconfirmed. Most eBay prices come from snippets or mirrors |
| Outsourced parts (#391, PR 404) | JLCCNC's prices are references until a person reviews them. Protolabs and Fictiv need accounts. The `mix_cheap` level carries the early $1,631–1,773; the final per-piece picks sum to about $1,400 |
| Controls (#392, PR 403) | No UL 508A panel-shop quote, and every hour is an estimate. Facilities hasn't confirmed a circuit. IPG hasn't rated the YLR's interlock loops |
| Commercial machines (#393, PR 405) | No seller contacted. Class 1 isn't verified for any machine, and most lead times aren't published |
| Optimizer (#394, PR 396) | Superseded by this run, except the two gas knobs it left out (the slot's height and the gap) |
| Fixturing (#409, PR 421) | The wall, the slab and whether CB 154 is at grade need measuring. EHS hasn't confirmed the anchoring. The mast's 33.6 Hz is in the fans' band |
| Chilled water (#411, PR 417) | BYU's chilled-water figures aren't public. The tie-in and a new circuit are allowances ($500–2,000 each), and the route is assumed |
| Safety kit (#412, PR 419) | Nothing bought or sent. The barrier maker hasn't given protection times at our beam sizes. The doorway isn't measured |
| Hopper fix (#413, PR 418) | Four DEM cases were cut off, 316L with the shutter isn't simulated, and the shutter isn't yet marked required for 316L |

## How to re-run

From `desktop-lpbf/pareto/front/`, on the branch that has the children merged (fixturing is read from its branch at
the commit in `ftlib.FIX_REF`):

```bash
python run_front.py               # the sweep where BYU only assembles: pareto.csv.gz, front.csv, bom/, summary.json (about 3 min on 4 cores)
python run_front.py --with-shop   # every route, BYU's shop too (write it to with_shop/ by hand)
python run_front.py --bom-only    # bom/ again from front.csv, no sweep
python knee.py                    # knee.md, knee_neighbors.csv
python requirements_check.py      # requirements.md/.csv, requirements_summary.json (the picks)
python sensitivities.py           # sensitivities.md/.json (one process a scenario)
python video_configs.py           # video_configs.md/.csv (A–F)
python synthesis_plot.py          # synthesis_front.png
python synthesis_readme.py        # this README's generated blocks
```

Environment switches: `FRONT_OSH_PICKUP=0` (ship OSH Cut's parts), `FRONT_OSH_RECUT=1` (one re-cut after fit-up),
`FRONT_BARRIER_TASK=later` (the barrier for service only), `FRONT_PATCH=cool_fast,laser_ok,dump_fast,field_fast`.
