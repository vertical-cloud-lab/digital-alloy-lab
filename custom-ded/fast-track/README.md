# Copper DED: the fast track and the Pareto study

For [issue 469](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/469), 2026-12-16. The ask: find the
cheapest directed-energy-deposition (DED) setup that makes a dense copper test wall in CB 154, and a Pareto table over
cost, weeks to the first part, density and risk, done the way
[PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294) did it for the aluminum desktop LPBF, with
per-subsystem option tables like that study's children (issues 386-394; here in [`../pareto/`](../pareto/README.md)).

**Status: nothing here has been bought, built, quoted by a person, or reviewed by BYU's Laser Safety Officer (LSO),
EHS or the Fire Marshal.** Prices are list prices read on public pages, or estimates. Every number is sourced in
[`options.csv`](options.csv) and [`evidence.csv`](evidence.csv) (URL or DOI per row), modeled in
[`pareto.py`](pareto.py), or labeled "estimate". "Dense" means at least 99 % relative density. The "first wall" is a
thin multi-layer wall big enough for an Archimedes density and a polished section.

| File | What it is |
|---|---|
| [`README.md`](README.md) | this note; the blocks between `BEGIN`/`END` markers are written by `pareto.py` |
| [`inputs.py`](inputs.py) | writes `options.csv`, `evidence.csv` and `inputs/` from the sources cited inline and the other workers' files; copies `options.csv` to [`../pareto/options.csv`](../pareto/options.csv) |
| [`options.csv`](options.csv) | every option, by subsystem: cost low / expected / high, lead weeks, build hours, wall power, compatibility tags, function metrics (JSON), status, source and read time |
| [`evidence.csv`](evidence.csv) | published density of Cu-alloy and pure-Cu DED walls by route, alloy class and power band, with DOIs |
| [`inputs/`](inputs/README.md) | the melt-pool worker's fusion power per alloy, heat source and preheat |
| [`pareto.py`](pareto.py) | enumeration, compatibility, safety and power gates, scores, fronts, figures, order lists and the generated parts of this README and of [`../pareto/README.md`](../pareto/README.md) |
| [`out/front_goal1_cu_alloy.csv`](out/front_goal1_cu_alloy.csv), [`out/front_goal2_pure_cu.csv`](out/front_goal2_pure_cu.csv), [`out/front_goal3_powder_gradient.csv`](out/front_goal3_powder_gradient.csv) | the three Pareto fronts, every column |
| [`out/order_list_goal1_cu_alloy.csv`](out/order_list_goal1_cu_alloy.csv) and the two like it | each pick's order list with sources |
| [`out/all_configs.csv.gz`](out/all_configs.csv.gz) | every configuration that passes the safety gate, with all its scores |
| [`out/summary.json`](out/summary.json) | counts, picks, alternatives and reference points (lowest risk, fastest, cheapest at any risk) |
| [`out/gate_failures.csv`](out/gate_failures.csv), [`out/option_frequency.csv`](out/option_frequency.csv) | safety-gate failures by rule; how often each option is on a front |
| `out/sensitivity_*/` | the five sensitivity runs (section 5.6) |
| [`img/cost_vs_weeks_fronts.png`](img/cost_vs_weeks_fronts.png), [`img/risk_vs_cost_fronts.png`](img/risk_vs_cost_fronts.png) | the fronts drawn |

## 1. Answer first

<!-- BEGIN answer -->
- **Cheapest dense Cu-alloy wall (goal 1):** pulsed MIG, machine MIG torch, ballscrew XYZ linear-module kit, welding-curtain booth + fume arm with HEPA + local shielding, arc safety kit (`MIGP/MIGWIRE/MIG/LINKIT/BOOTH/NONE/ARC/NONE`). About $36,000 expected ($15,500-$80,500), of which $23,000 is the machine with 10 % contingency and $13,000 facility work and approvals; first wall in 11.5 weeks (7.5-24.5); expected density 99.5 %; risk 0.23. Needs a new 208 V circuit: the welder's nameplate input, about 25 A at 208 V (NEC 630.11), plus 1.8 kW for the rest of the machine, is over 1PA-3,5's 3.3 kW (16 A continuous).
  - What sets the weeks: 140 build hours at 20 h/week, done by week 8.0 as parts arrive; the facility work takes 8 weeks (expected) alongside, so the build sets the start of commissioning; then 2 weeks of commissioning and 1.5 of approvals after the build.
  - Cheapest dense option with no new building circuit (1PA-3,5 or the atomizer panel): `MIGP/MIGWIRE/MIG/LINKIT/BOOTH/NONE/ARC/NONE@ATOM`. About $37,000 expected ($16,500-$80,500), of which $23,000 is the machine with 10 % contingency and $14,000 facility work and approvals; first wall in 11.5 weeks (7.5-24.5); expected density 99.5 %; risk 0.24. Runs on a new panel on the atomizer's 30 kVA transformer (the source on one 231 V phase (4.7 kVA of 7.6)), interlocked so the DED and the atomizer never run together.
  - Lowest-risk dense option within $10,000 of it: `MIGP/MIGWIRE/MIG/LINKIT/DIYBOX/NONE/ARC/HEAT400`. About $38,500 expected ($16,500-$81,000), of which $25,500 is the machine with 10 % contingency and $13,000 facility work and approvals; first wall in 14.8 weeks (9.9-29.5); expected density 99.6 %; risk 0.14.
  - If both (welder by its draw, auxiliaries on 120 V): `MIGP/MIGWIRE/MIG/LINKIT/BOOTH/NONE/ARC/NONE`. About $32,500 expected ($14,000-$73,500), of which $23,000 is the machine with 10 % contingency and $9,500 facility work and approvals; first wall in 11.5 weeks (7.5-24.5); expected density 99.5 %; risk 0.20. Runs on circuit 1PA-3,5 (2.5 kW of its 3.3 kW), with a receptacle change.
  - With two students (40 h/week): first wall in 11.5 weeks (5.5-24.0).
- **Cheapest dense pure-Cu wall (goal 2):** AC/DC pulse TIG, cold-wire feeder, machine TIG torch, ballscrew XYZ linear-module kit, DIY Class 1 steel box with argon flow purge, closed-loop torch cooler with air radiator, arc safety kit, 400 C heater plate (`TIG200/COLDWIRE/TIG/LINKIT/DIYBOX/RAD/ARC/HEAT400`). About $40,500 expected ($17,500-$88,500), of which $27,500 is the machine with 10 % contingency and $13,000 facility work and approvals; first wall in 15.6 weeks (10.4-30.6); expected density 99.5 %; risk 0.30. Needs a new 208 V circuit: the welder's nameplate input, about 22 A at 208 V (NEC 630.11), plus 2.6 kW for the rest of the machine, is over 1PA-3,5's 3.3 kW (16 A continuous).
  - What sets the weeks: 222 build hours at 20 h/week, done by week 12.1 as parts arrive; the facility work takes 8 weeks (expected) alongside, so the build sets the start of commissioning; then 2 weeks of commissioning and 1.5 of approvals after the build.
  - Cheapest dense option with no new building circuit (1PA-3,5 or the atomizer panel): `TIG200/COLDWIRE/TIG/LINKIT/DIYBOX/RAD/ARC/HEAT400@ATOM`. About $41,500 expected ($18,500-$88,500), of which $27,500 is the machine with 10 % contingency and $14,000 facility work and approvals; first wall in 15.6 weeks (10.4-30.6); expected density 99.5 %; risk 0.32. Runs on a new panel on the atomizer's 30 kVA transformer (the source on one 231 V phase (4.1 kVA of 7.6)), interlocked so the DED and the atomizer never run together.
  - Lowest-risk dense option within $10,000 of it: `CMT-USED/MIGWIRE/CMT/LINKIT/DIYBOX/RAD/ARC/NONE`. About $44,000 expected ($21,500-$94,000), of which $29,000 is the machine with 10 % contingency and $15,000 facility work and approvals; first wall in 15.8 weeks (10.6-31.4); expected density 99.8 %; risk 0.24.
  - With two students (40 h/week): first wall in 11.5 weeks (6.4-24.0).
- **Cheapest powder-fed machine that can print gradients (goal 3):** IR fiber laser 800 W CW, 2 Chinese single-hopper disc feeders, Chinese coaxial powder cladding head with optics, ballscrew XYZ linear-module kit, DIY Class 1 steel box with argon flow purge, closed-loop torch cooler with air radiator, Class 1 laser kit, 400 C heater plate (`IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400`). About $68,000 expected ($37,500-$148,000), of which $52,000 is the machine with 10 % contingency and $16,000 facility work and approvals; first wall in 21.3 weeks (13.8-38.0); expected density 99.5 %; risk 0.36. Needs a new 208 V circuit: the laser's nameplate input, 2.7 kW, plus 2.7 kW for the rest of the machine, is over 1PA-3,5's 3.3 kW (16 A continuous).
  - What sets the weeks: 266 build hours at 20 h/week, done by week 14.3 as parts arrive; the facility work takes 8 weeks (expected) alongside, so the build sets the start of commissioning; then 4 weeks of commissioning and 3 of approvals after the build.
  - Cheapest dense option with no new building circuit (1PA-3,5 or the atomizer panel): `IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400@ATOM`. About $69,000 expected ($38,500-$148,000), of which $52,000 is the machine with 10 % contingency and $17,000 facility work and approvals; first wall in 21.3 weeks (13.8-38.0); expected density 99.5 %; risk 0.37. Runs on a new panel on the atomizer's 30 kVA transformer (the source on one 231 V phase (2.4 kVA of 7.6)), interlocked so the DED and the atomizer never run together.
  - Lowest-risk dense option within $10,000 of it: `IR1500/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400`. About $75,500 expected ($41,000-$159,000), of which $57,500 is the machine with 10 % contingency and $18,000 facility work and approvals; first wall in 22.3 weeks (14.7-39.5); expected density 99.6 %; risk 0.25.
  - If the auxiliaries can go on an existing 120 V receptacle: `IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/NONE`. About $63,500 expected ($35,500-$138,500), of which $50,500 is the machine with 10 % contingency and $12,500 facility work and approvals; first wall in 20.7 weeks (13.4-37.0); expected density 99.3 %; risk 0.38. Runs on circuit 1PA-3,5 (2.7 kW of its 3.3 kW), with a receptacle change.
  - With two students (40 h/week): first wall in 15.0 weeks (8.9-28.0).
- **The design worker's CuDED-1, commercial feeders** (for comparison, goal 3): `IR1000/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400`. About $73,500 expected ($41,500-$153,500), of which $57,500 is the machine with 10 % contingency and $16,000 facility work and approvals; first wall in 22.3 weeks (14.7-39.5); expected density 99.5 %; risk 0.36. Needs a new 208 V circuit: the laser's nameplate input, 3.0 kW, plus 2.8 kW for the rest of the machine, is over 1PA-3,5's 3.3 kW (16 A continuous).
- **The design worker's CuDED-1, lab-built feeder** (for comparison, goal 3): `IR1000/POW2LAB/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400`. About $69,500 expected ($36,500-$146,500), of which $53,500 is the machine with 10 % contingency and $16,000 facility work and approvals; first wall in 28.5 weeks (19.1-49.2); expected density 99.4 %; risk 0.46. Needs a new 208 V circuit: the laser's nameplate input, 3.0 kW, plus 2.8 kW for the rest of the machine, is over 1PA-3,5's 3.3 kW (16 A continuous).
- **The design worker's CuDED-1 on the atomizer panel** (for comparison, goal 3): `IR1000/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400@ATOM`. About $74,500 expected ($42,500-$153,500), of which $57,500 is the machine with 10 % contingency and $17,000 facility work and approvals; first wall in 22.3 weeks (14.7-39.5); expected density 99.5 %; risk 0.37. Runs on a new panel on the atomizer's 30 kVA transformer (the source on one 231 V phase (2.7 kVA of 7.6)), interlocked so the DED and the atomizer never run together.
<!-- END answer -->

**Step 0, before any capital:** print first walls on machines that already exist (the Colorado School of Mines'
Fronius CMT cobot and FormAlloy X2, or the Utah MX-Lab) with the lab's atomizer powder or ERCuNiAl wire, to set the
process windows before buying anything. Access, cost and lead time have not been asked. The model below does not
count this step.

What the numbers say:

- **An arc is the cheap way to a dense copper-alloy wall.** Wire-arc walls of nickel-aluminum bronze (NAB) and
  copper-nickel come out fully dense in the published record (pulsed GMAW and CMT; [`evidence.csv`](evidence.csv)),
  and a pulsed-MIG welder costs less than any laser that can fuse copper. The arc needs no Class 1 enclosure, no LSO
  review and no chiller; it does need UV shielding, fume capture at the arc (nickel) and a circuit that carries the
  welder's nameplate input (NEC 630.11).
- **For pure copper, TIG with cold 99.99 % Cu wire in an argon box is the pick.** Williams et al. (RAPDASA 2019,
  found by the routes worker) built pure-Cu walls at 125-150 A in an argon tent below 800 ppm O2 that reached 102 %
  IACS with no visible pores; the same wire under a local torch shield was porous. The model takes 99.5 % in a tent,
  box or chamber and 97.5 % (estimate) under a local shield, from one conference paper, so the spread is wide. MIG and
  CMT walls of "pure" copper in the record use ERCu-type or Cu1897 welding wire (about 98-99 % Cu; ERCu gave about
  20 % IACS in the same study): dense, but not pure-copper conductors. The used CMT in a purge box is the lowest-risk
  dense option within $10,000 of the TIG pick. The 400 C plate matters: without it the 200 A TIG runs at its limit
  (1.08 times the melt-pool worker's fusion power for a pure-Cu wall, against the 1.3 the model asks), and the
  expected density falls to 99.2 % at risk 0.47. From 99.9 % powder, an IR laser needs 1.9 kW or more to reach 99.5 %
  (survey L-rows); the cheapest powder-fed pure-Cu machine is in `reference_points` of
  [`out/summary.json`](out/summary.json), at a risk near 0.7.
- **TIG is not on the Cu-alloy front** because nobody has published a density for a GTAW wall of NAB or Cu-Ni (the
  routes worker found only welding practice), so the model gives it 99.0 +/- 0.8 % against pulsed MIG's 99.5 +/-
  0.4 % (survey rows W08 and W17). At about the same price, pulsed MIG is then both denser and less risky. A GTAW NAB
  wall in step 0 would settle it.
- **What sets goal 1's 11.5 weeks.** Two things run side by side: 140 build hours at 20 h/week (done by week 8 as the
  parts arrive; the linear kit's 60 h is the largest share) and the new circuit (8 weeks expected, estimate). Then
  come 2 weeks of commissioning and 1.5 weeks of approvals after the build (EHS's review, and a field evaluation
  counted at 50 %). Shortening the build alone doesn't help while the circuit takes 8 weeks.
- **No new circuit.** Under the default, fail-closed reading (the welder counted at its nameplate I1eff, and every
  load on the one circuit, since the brief gives CB 154 "1PA-3,5 ... nothing else"), no dense configuration fits
  1PA-3,5 alone. Each pick's variant on the atomizer-transformer panel (the design worker's scenario c', interlocked
  so the DED and the atomizer never run together) costs about $1,000 more for the same weeks, as the answer's bullets
  show. If Facilities sizes the welder by its draw and the auxiliaries can use an existing 120 V receptacle, the goal 1
  pick runs on 1PA-3,5 for about $32,500 in the same 11.5 weeks. That receptacle is not a given: [PR 294's CB 154 note](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track/day0/cb154-facility.md) lists every
  120 V circuit in the room as assigned to other equipment (its own fast track also put the rest of its machine on
  one 120 V 20 A circuit), and a two-pole outlet has no neutral for 120 V loads (design worker's power budget). The transformer panel with the atomizer running
  (scenario c, about 11 A per phase at 231 V, so about 2.4 kW for the source) is not modeled: no welder at its
  nameplate and no laser that makes a dense wall fits it, though a TIG at its draw for Cu-alloy walls (about 1.9 kVA,
  routes worker) would.
- **Head to head with PR 294's LPBF.** PR 294's front starts at 4.2 weeks (low end) and its pick reaches first E8 bars
  at 6.7 weeks expected (4.7-15.1), for $75,500 all-in ($85,000 with CB 154's facility work), with used parts, stock
  enclosures, and a critical-chain schedule of task durations with the approvals as gates alongside. The basis here
  is slower by construction: one student at 20 h/week does every build hour, and approvals come after the build. On
  the closest basis (two students at 40 h/week, and the circuit question settled in 1PA-3,5's favor; run
  `sensitivity_lpbf_comparable`), the goal 1 pick reaches its first wall in 8.0 weeks (5.0-20.0) for about $32,500.
- **Powder-fed machines that can grade Cu-Ni-Al-Fe-Mn cost about twice as much and take about twice as long.**
  The laser, the Class 1 kit, the coaxial head, two feeders, the powder-handling set, the field evaluation and the
  LSO's review all add up, and the laser path has more build hours and a longer commissioning.
- **Goal 3 against the design worker's CuDED-1** ([`custom-ded/design/architecture.md`](../design/architecture.md),
  [`out/bom-totals.md`](../design/out/bom-totals.md): a 1 kW fiber laser, a Chinese coaxial head, two Chinese disc
  feeders, ballscrew XY + Z, a made chamber, a chilled-water loop and a 400 C heater; $26,000 / $53,000 / $171,500
  for the machine with contingency and $58,500 expected with Facilities, or $25,000 / $54,500 / $171,500 and $59,500
  after the design worker's two-round price audit of 2026-12-16 and 17, [`audit/totals-audited.md`](../design/audit/totals-audited.md)).
  The same machine in this model, with the audit's feeder listing (about $6,500 for two), is in the last lines of the answer
  above: about $73,500 expected, of which $57,500 is the machine, close to the audited BOM. The rest of the gap is two
  lines: this model's Class 1 laser kit is $11,000 expected (the safety worker's `controls-cost.csv`) against about
  $4,500 there, and facility work and approvals are $16,000 here (the field evaluation, and the safety worker's
  exhaust line with a HEPA stage and spark arrestor) against about $5,500 there. Both sets are estimates.
  - **The goal 3 pick is CuDED-1 with two changes:** an 800 W air-cooled source (JPT class; its price is an estimate)
    and a torch radiator, in place of the 1 kW water-cooled source and the chilled-water loop. On the 400 C plate both
    sources clear the model's 1.3 process margin on an NAB wall (1.65 and 2.06 times the melt-pool worker's fusion
    power), so they get the same density and risk, and the air-cooled machine is about $5,500 cheaper and a week
    sooner. Without the plate the 800 W source falls to 99.3 % at risk 0.43.
  - **With the lab-built feeder,** CuDED-1 comes to about $69,500 at risk 0.46, over the 0.4 ceiling. The melt-pool
    margin is not the reason; the published record is: laser-powder Cu-alloy walls at 700-1,300 W come out 99.5 +/-
    0.5 % ([`evidence.csv`](evidence.csv)), and the lab-built feeder's 0.1-point penalty takes the chance of 99 % to
    0.79.
  - **1.5 kW needs more than a 40 A circuit:** the Raycus source's 5.4 kW maximum input plus 1.6 kW for the rest of
    the machine (with the pump and the motion at the design worker's 400 W each) is 7.0 kW, over the 6.66 kW of a new
    40 A circuit, so it goes on the interlocked atomizer panel or a three-phase circuit, as in the design worker's
    budget. The lowest-risk dense goal 3 option within $10,000 of the pick is the 1.5 kW machine on a three-phase
    circuit: about $75,500, 22.3 weeks, risk 0.25.
- **Facility work is a large share of the cheap picks:** the exhaust tie-in and a new circuit. Section 4 lists the
  checks that could take them off.
- **The UR12e is never on a front.** Depositing from its MiR250 is ruled out by the lab-fit worker (docking error
  4-26 mm at the nozzle), so the model moves it onto a pedestal; even then the robot guarding, the sharing with other
  projects and the booth or robot cell it needs cost more than a ballscrew kit.

## 2. The picks and the Pareto fronts

Each goal's front holds the configurations that no other beats on all four of expected cost, expected weeks, risk and
density (rounded to $500, 0.25 week, 0.01 risk and 0.05 % before the comparison). The pick is the cheapest
configuration with expected density of at least 99 % and risk at most 0.4.

<!-- BEGIN picks -->
| Goal | Pick (cheapest with expected density >= 99 % and risk <= 0.40) | Cost, expected (low-high) | Weeks, expected (low-high) | Density, % | Risk |
|---|---|---|---|---|---|
| Goal 1: dense Cu-alloy (NAB) wall | `MIGP/MIGWIRE/MIG/LINKIT/BOOTH/NONE/ARC/NONE` | $36,000 ($15,500-$80,500) | 11.5 (7.5-24.5) | 99.5 | 0.23 |
| Goal 2: dense pure-Cu wall | `TIG200/COLDWIRE/TIG/LINKIT/DIYBOX/RAD/ARC/HEAT400` | $40,500 ($17,500-$88,500) | 15.6 (10.4-30.6) | 99.5 | 0.30 |
| Goal 3: powder-fed, 2+ feeders (gradients) | `IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400` | $68,000 ($37,500-$148,000) | 21.3 (13.8-38.0) | 99.5 | 0.36 |
<!-- END picks -->

<!-- BEGIN stats -->
846,720 combinations enumerated; 812,070 physically incompatible (feed, head, cooling or motion and enclosure don't fit); 34,650 checked by the safety gate, 28,334 fail it and 6,316 pass. Front sizes: goal 1, 28; goal 2, 50; goal 3, 69.
<!-- END stats -->

![Expected cost against expected weeks for every configuration that passes the safety gate (gray) and the three fronts colored by expected density; the picks are orange stars](img/cost_vs_weeks_fronts.png)

![Risk against expected cost for the three fronts, colored by expected density; the picks are orange stars](img/risk_vs_cost_fronts.png)

How to read the tables: the configuration is heat source / feed / head / motion / enclosure / cooling / safety /
preheat, in the option ids of [`options.csv`](options.csv) without their prefix. Cost is machine (with 10 %
contingency on expected and high) plus facility work and approvals; the low end has no contingency. Weeks run from
the day the orders go out to the first wall. Risk is the probability of not reaching 99 % density within twice the
expected weeks (section 5.5). "Circuit" is the facility work the power gate asks for.

### Goal 1: any dense Cu-alloy wall

<!-- BEGIN front-goal1_cu_alloy -->
28 configurations on the front; the 25 cheapest are shown, and all of them are in [`out/front_goal1_cu_alloy.csv`](out/front_goal1_cu_alloy.csv).

| # | Configuration (heat source / feed / head / motion / enclosure / cooling / safety / preheat) | Cost, expected (low-high) | Machine / facility + approvals, expected | Weeks, expected (low-high) | Density, % | Risk | Circuit | Powder / feeders |
|---|---|---|---|---|---|---|---|---|
| 1 | `MIGP/MIGWIRE/MIG/LINKIT/BOOTH/NONE/ARC/NONE` | $36,000 ($15,500-$80,500) | $23,000 / $13,000 | 11.5 (7.5-24.5) | 99.5 | 0.23 | NEW208 | no (wire) |
| 2 | `MIGP/MIGWIRE/MIG/LINKIT/DIYBOX/NONE/ARC/NONE` | $37,000 ($16,000-$78,500) | $24,000 / $13,000 | 14.2 (9.5-28.6) | 99.6 | 0.18 | NEW208 | no (wire) |
| 3 | `MIGP/MIGWIRE/MIG/LINKIT/TENT/NONE/ARC/NONE` | $38,000 ($16,500-$83,500) | $25,000 / $13,000 | 11.9 (7.8-25.1) | 99.6 | 0.19 | NEW208 | no (wire) |
| 4 | `MIGP/MIGWIRE/MIG/LINKIT/DIYBOX/NONE/ARC/HEAT400` | $38,500 ($16,500-$81,000) | $25,500 / $13,000 | 14.8 (9.9-29.5) | 99.6 | 0.14 | NEW208 | no (wire) |
| 5 | `MIGP/MIGWIRE/MIG/LINKIT/BOOTH/NONE/ARC/HEAT400` | $39,500 ($17,000-$86,500) | $24,500 / $15,000 | 12.1 (7.9-25.4) | 99.5 | 0.18 | NEW3PH | no (wire) |
| 6 | `MIGP/MIGWIRE/MIG/LINKIT/TENT/NONE/ARC/HEAT400@ATOM` | $40,500 ($18,000-$86,000) | $26,500 / $14,000 | 12.5 (8.2-26.0) | 99.6 | 0.16 | ATOMPANEL | no (wire) |
| 7 | `MIGP/MIGWIRE/MIG/LINKIT/SSGLOVEBOX/NONE/ARC/NONE` | $40,500 ($20,000-$81,500) | $27,500 / $13,000 | 13.2 (8.7-27.1) | 99.7 | 0.20 | NEW208 | no (wire) |
| 8 | `MIGP/MIGWIRE/MIG/LINKIT/TENT/NONE/ARC/HEAT400` | $41,500 ($18,000-$90,000) | $26,500 / $15,000 | 12.5 (8.2-26.0) | 99.6 | 0.15 | NEW3PH | no (wire) |
| 9 | `MIGP/MIGWIRE/MIG/LINKIT/SSGLOVEBOX/NONE/ARC/HEAT400` | $42,000 ($20,500-$84,000) | $29,000 / $13,000 | 13.8 (9.2-28.0) | 99.7 | 0.16 | NEW208 | no (wire) |
| 10 | `MIGP/MIGWIRE/MIG/LINKIT/TENT/RAD/ARC/HEAT400` | $42,500 ($18,500-$91,000) | $27,500 / $15,000 | 12.7 (8.2-26.3) | 99.6 | 0.14 | NEW3PH | no (wire) |
| 11 | `MIGP/MIGWIRE/MIG/PRECSTAGE/BOOTH/NONE/ARC/NONE` | $46,000 ($23,500-$104,000) | $33,000 / $13,000 | 11.5 (6.3-24.0) | 99.5 | 0.22 | NEW208 | no (wire) |
| 12 | `MIGP/MIGWIRE/MIG/PRECSTAGE/BOOTH/NONE/ARC/NONE@ATOM` | $47,000 ($24,500-$104,000) | $33,000 / $14,000 | 10.0 (6.3-24.0) | 99.5 | 0.28 | ATOMPANEL | no (wire) |
| 13 | `MIGP/MIGWIRE/MIG/PRECSTAGE/TENT/NONE/ARC/NONE` | $48,500 ($24,500-$107,500) | $35,500 / $13,000 | 11.5 (6.6-24.0) | 99.6 | 0.19 | NEW208 | no (wire) |
| 14 | `MIGP/MIGWIRE/MIG/PRECSTAGE/BOOTH/NONE/ARC/HEAT400@ATOM` | $48,500 ($25,000-$106,500) | $34,500 / $14,000 | 10.6 (6.8-24.0) | 99.5 | 0.22 | ATOMPANEL | no (wire) |
| 15 | `MIGP/MIGWIRE/MIG/PRECSTAGE/TENT/NONE/ARC/NONE@ATOM` | $49,500 ($25,500-$107,500) | $35,500 / $14,000 | 10.4 (6.6-24.0) | 99.6 | 0.24 | ATOMPANEL | no (wire) |
| 16 | `MIGP/MIGWIRE/MIG/PRECSTAGE/BOOTH/NONE/ARC/HEAT400` | $49,500 ($25,000-$110,500) | $34,500 / $15,000 | 11.5 (6.8-24.0) | 99.5 | 0.18 | NEW3PH | no (wire) |
| 17 | `MIGP/MIGWIRE/MIG/PRECSTAGE/TENT/RAD/ARC/NONE@ATOM` | $50,000 ($26,000-$108,500) | $36,000 / $14,000 | 10.6 (6.6-24.0) | 99.6 | 0.23 | ATOMPANEL | no (wire) |
| 18 | `MIGP/MIGWIRE/MIG/PRECSTAGE/TENT/NONE/ARC/HEAT400@ATOM` | $51,000 ($26,000-$109,500) | $37,000 / $14,000 | 11.0 (7.1-24.0) | 99.6 | 0.18 | ATOMPANEL | no (wire) |
| 19 | `MIGP/MIGWIRE/MIG/PRECSTAGE/SSGLOVEBOX/NONE/ARC/NONE` | $51,000 ($28,000-$105,500) | $38,000 / $13,000 | 11.7 (7.6-24.8) | 99.7 | 0.21 | NEW208 | no (wire) |
| 20 | `MIGP/MIGWIRE/MIG/PRECSTAGE/TENT/RAD/ARC/HEAT400@ATOM` | $51,500 ($26,500-$111,000) | $37,500 / $14,000 | 11.2 (7.1-24.1) | 99.6 | 0.17 | ATOMPANEL | no (wire) |
| 21 | `MIGP/MIGWIRE/MIG/PRECSTAGE/TENT/NONE/ARC/HEAT400` | $52,000 ($26,000-$113,500) | $37,000 / $15,000 | 11.5 (7.1-24.0) | 99.6 | 0.15 | NEW3PH | no (wire) |
| 22 | `MIGP/MIGWIRE/MIG/PRECSTAGE/SSGLOVEBOX/NONE/ARC/HEAT400` | $52,500 ($28,500-$107,500) | $39,500 / $13,000 | 12.3 (8.1-25.7) | 99.7 | 0.17 | NEW208 | no (wire) |
| 23 | `MIGP/MIGWIRE/MIG/PRECSTAGE/SSGLOVEBOX/RAD/ARC/HEAT400` | $53,000 ($29,000-$109,000) | $40,000 / $13,000 | 12.5 (8.1-26.0) | 99.7 | 0.16 | NEW208 | no (wire) |
| 24 | `MIGP/MIGWIRE/MIG/LINKIT/GLOVEBOX/NONE/ARC/NONE` | $68,000 ($36,000-$132,500) | $55,000 / $13,000 | 13.5 (8.3-29.0) | 99.8 | 0.20 | NEW208 | no (wire) |
| 25 | `MIGP/MIGWIRE/MIG/LINKIT/GLOVEBOX/NONE/ARC/HEAT400` | $69,500 ($36,500-$134,500) | $56,500 / $13,000 | 13.5 (8.8-29.0) | 99.8 | 0.16 | NEW208 | no (wire) |
<!-- END front-goal1_cu_alloy -->

### Goal 2: a dense pure-Cu wall

<!-- BEGIN front-goal2_pure_cu -->
50 configurations on the front; the 25 cheapest are shown, and all of them are in [`out/front_goal2_pure_cu.csv`](out/front_goal2_pure_cu.csv).

| # | Configuration (heat source / feed / head / motion / enclosure / cooling / safety / preheat) | Cost, expected (low-high) | Machine / facility + approvals, expected | Weeks, expected (low-high) | Density, % | Risk | Circuit | Powder / feeders |
|---|---|---|---|---|---|---|---|---|
| 1 | `MIGP/MIGWIRE/MIG/LINKIT/BOOTH/NONE/ARC/NONE` | $36,000 ($15,500-$80,500) | $23,000 / $13,000 | 11.5 (7.5-24.5) | 99.0 | 0.57 | NEW208 | no (wire) |
| 2 | `MIGP/MIGWIRE/MIG/LINKIT/DIYBOX/NONE/ARC/NONE` | $37,000 ($16,000-$78,500) | $24,000 / $13,000 | 14.2 (9.5-28.6) | 99.3 | 0.44 | NEW208 | no (wire) |
| 3 | `MIGP/MIGWIRE/MIG/LINKIT/TENT/NONE/ARC/NONE` | $38,000 ($16,500-$83,500) | $25,000 / $13,000 | 11.9 (7.8-25.1) | 99.3 | 0.44 | NEW208 | no (wire) |
| 4 | `TIG200/COLDWIRE/TIG/LINKIT/DIYBOX/RAD/ARC/HEAT400` | $40,500 ($17,500-$88,500) | $27,500 / $13,000 | 15.6 (10.4-30.6) | 99.5 | 0.30 | NEW208 | no (wire) |
| 5 | `MIGP/MIGWIRE/MIG/LINKIT/SSGLOVEBOX/NONE/ARC/NONE` | $40,500 ($20,000-$81,500) | $27,500 / $13,000 | 13.2 (8.7-27.1) | 99.4 | 0.43 | NEW208 | no (wire) |
| 6 | `CMT-USED/MIGWIRE/CMT/LINKIT/BOOTH/RAD/ARC/NONE@ATOM` | $42,500 ($21,000-$91,500) | $28,500 / $14,000 | 13.1 (8.6-27.4) | 99.5 | 0.34 | ATOMPANEL | no (wire) |
| 7 | `TIG200/COLDWIRE/TIG/LINKIT/TENT/RAD/ARC/HEAT400@ATOM` | $42,500 ($18,500-$93,500) | $28,500 / $14,000 | 13.3 (8.7-27.2) | 99.5 | 0.32 | ATOMPANEL | no (wire) |
| 8 | `CMT-USED/MIGWIRE/CMT/LINKIT/DIYBOX/RAD/ARC/NONE@ATOM` | $43,000 ($21,500-$90,000) | $29,000 / $14,000 | 15.8 (10.6-31.4) | 99.8 | 0.26 | ATOMPANEL | no (wire) |
| 9 | `CMT-USED/MIGWIRE/CMT/LINKIT/BOOTH/RAD/ARC/NONE` | $43,500 ($21,000-$95,500) | $28,500 / $15,000 | 13.1 (8.6-27.4) | 99.5 | 0.33 | NEW3PH | no (wire) |
| 10 | `TIG200/COLDWIRE/TIG/LINKIT/TENT/RAD/ARC/HEAT400` | $43,500 ($18,500-$97,500) | $28,500 / $15,000 | 13.3 (8.7-27.2) | 99.5 | 0.30 | NEW3PH | no (wire) |
| 11 | `CMT-USED/MIGWIRE/CMT/LINKIT/DIYBOX/RAD/ARC/NONE` | $44,000 ($21,500-$94,000) | $29,000 / $15,000 | 15.8 (10.6-31.4) | 99.8 | 0.24 | NEW3PH | no (wire) |
| 12 | `CMT-USED/MIGWIRE/CMT/LINKIT/TENT/RAD/ARC/NONE@ATOM` | $44,500 ($22,000-$95,000) | $30,500 / $14,000 | 13.5 (8.8-28.0) | 99.8 | 0.26 | ATOMPANEL | no (wire) |
| 13 | `CMT-USED/MIGWIRE/CMT/LINKIT/TENT/RAD/ARC/NONE` | $45,500 ($22,000-$99,000) | $30,500 / $15,000 | 13.5 (8.8-28.0) | 99.8 | 0.24 | NEW3PH | no (wire) |
| 14 | `MIGP/MIGWIRE/MIG/PRECSTAGE/BOOTH/NONE/ARC/NONE` | $46,000 ($23,500-$104,000) | $33,000 / $13,000 | 11.5 (6.3-24.0) | 99.0 | 0.56 | NEW208 | no (wire) |
| 15 | `CMT-USED/MIGWIRE/CMT/LINKIT/SSGLOVEBOX/RAD/ARC/NONE@ATOM` | $47,000 ($25,500-$93,000) | $33,000 / $14,000 | 14.8 (9.8-29.9) | 99.9 | 0.28 | ATOMPANEL | no (wire) |
| 16 | `MIGP/MIGWIRE/MIG/PRECSTAGE/BOOTH/NONE/ARC/NONE@ATOM` | $47,000 ($24,500-$104,000) | $33,000 / $14,000 | 10.0 (6.3-24.0) | 99.0 | 0.60 | ATOMPANEL | no (wire) |
| 17 | `CMT-USED/MIGWIRE/CMT/LINKIT/SSGLOVEBOX/RAD/ARC/NONE` | $48,000 ($25,500-$97,000) | $33,000 / $15,000 | 14.8 (9.8-29.9) | 99.9 | 0.26 | NEW3PH | no (wire) |
| 18 | `MIGP/MIGWIRE/MIG/PRECSTAGE/TENT/NONE/ARC/NONE` | $48,500 ($24,500-$107,500) | $35,500 / $13,000 | 11.5 (6.6-24.0) | 99.3 | 0.44 | NEW208 | no (wire) |
| 19 | `MIGP/MIGWIRE/MIG/PRECSTAGE/BOOTH/NONE/ARC/HEAT400@ATOM` | $48,500 ($25,000-$106,500) | $34,500 / $14,000 | 10.6 (6.8-24.0) | 99.0 | 0.59 | ATOMPANEL | no (wire) |
| 20 | `MIGP/MIGWIRE/MIG/PRECSTAGE/TENT/NONE/ARC/NONE@ATOM` | $49,500 ($25,500-$107,500) | $35,500 / $14,000 | 10.4 (6.6-24.0) | 99.3 | 0.47 | ATOMPANEL | no (wire) |
| 21 | `MIGP/MIGWIRE/MIG/PRECSTAGE/TENT/NONE/ARC/HEAT400@ATOM` | $51,000 ($26,000-$109,500) | $37,000 / $14,000 | 11.0 (7.1-24.0) | 99.3 | 0.46 | ATOMPANEL | no (wire) |
| 22 | `MIGP/MIGWIRE/MIG/PRECSTAGE/SSGLOVEBOX/NONE/ARC/NONE` | $51,000 ($28,000-$105,500) | $38,000 / $13,000 | 11.7 (7.6-24.8) | 99.4 | 0.43 | NEW208 | no (wire) |
| 23 | `MIGP/MIGWIRE/MIG/PRECSTAGE/TENT/RAD/ARC/HEAT400@ATOM` | $51,500 ($26,500-$111,000) | $37,500 / $14,000 | 11.2 (7.1-24.1) | 99.3 | 0.45 | ATOMPANEL | no (wire) |
| 24 | `CMT-USED/MIGWIRE/CMT/PRECSTAGE/BOOTH/RAD/ARC/NONE@ATOM` | $52,500 ($29,000-$115,500) | $38,500 / $14,000 | 11.6 (7.4-26.0) | 99.5 | 0.36 | ATOMPANEL | no (wire) |
| 25 | `TIG200/COLDWIRE/TIG/PRECSTAGE/TENT/RAD/ARC/HEAT400@ATOM` | $53,000 ($26,500-$117,500) | $39,000 / $14,000 | 11.8 (7.5-25.0) | 99.5 | 0.32 | ATOMPANEL | no (wire) |
<!-- END front-goal2_pure_cu -->

### Goal 3: powder-fed, two or more feeders, for Cu-Ni-Al-Fe-Mn gradients from atomizer powder

<!-- BEGIN front-goal3_powder_gradient -->
69 configurations on the front; the 25 cheapest are shown, and all of them are in [`out/front_goal3_powder_gradient.csv`](out/front_goal3_powder_gradient.csv).

| # | Configuration (heat source / feed / head / motion / enclosure / cooling / safety / preheat) | Cost, expected (low-high) | Machine / facility + approvals, expected | Weeks, expected (low-high) | Density, % | Risk | Circuit | Powder / feeders |
|---|---|---|---|---|---|---|---|---|
| 1 | `IR800AC/POW2LAB/LABNOZ/LINKIT/DIYBOX/RAD/LASER/NONE` | $59,500 ($30,000-$127,000) | $43,500 / $16,000 | 32.7 (21.6-56.5) | 99.0 | 0.70 | NEW208 | yes, 2 |
| 2 | `IR800AC/POW2LAB/LABNOZ/LINKIT/DIYBOX/RAD/LASER/HEAT400` | $61,000 ($30,500-$129,000) | $45,000 / $16,000 | 33.3 (22.1-57.5) | 99.2 | 0.62 | NEW208 | yes, 2 |
| 3 | `IR800AC/POW2LAB/CNCOAX/LINKIT/DIYBOX/RAD/LASER/NONE` | $63,000 ($32,000-$139,000) | $47,000 / $16,000 | 26.9 (17.8-46.8) | 99.2 | 0.54 | NEW208 | yes, 2 |
| 4 | `IR800AC/POW2CN/LABNOZ/LINKIT/DIYBOX/RAD/LASER/NONE` | $63,500 ($35,000-$133,500) | $47,500 / $16,000 | 26.5 (17.2-46.8) | 99.1 | 0.61 | NEW208 | yes, 2 |
| 5 | `IR800AC/POW2LAB/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400` | $64,500 ($32,500-$141,000) | $48,500 / $16,000 | 27.5 (18.2-47.8) | 99.4 | 0.46 | NEW208 | yes, 2 |
| 6 | `PTA/POW2LAB/PTA/LINKIT/BOOTH/RAD/ARC/NONE` | $64,500 ($33,000-$154,500) | $46,500 / $18,000 | 22.6 (15.3-39.9) | 98.7 | 0.71 | NEW3PH | yes, 2 |
| 7 | `IR800AC/POW2CN/LABNOZ/LINKIT/DIYBOX/RAD/LASER/HEAT400` | $65,000 ($35,500-$135,500) | $49,000 / $16,000 | 27.1 (17.7-47.6) | 99.3 | 0.53 | NEW208 | yes, 2 |
| 8 | `PTA/POW2LAB/PTA/LINKIT/DIYBOX/RAD/ARC/NONE` | $65,500 ($33,500-$152,500) | $47,500 / $18,000 | 25.3 (17.3-44.0) | 98.8 | 0.69 | NEW3PH | yes, 2 |
| 9 | `IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/NONE` | $66,500 ($37,000-$145,500) | $50,500 / $16,000 | 20.7 (13.4-37.0) | 99.3 | 0.43 | NEW208 | yes, 2 |
| 10 | `IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400` | $68,000 ($37,500-$148,000) | $52,000 / $16,000 | 21.3 (13.8-38.0) | 99.5 | 0.36 | NEW208 | yes, 2 |
| 11 | `PTA/POW2CN/PTA/LINKIT/BOOTH/RAD/ARC/NONE` | $68,500 ($38,000-$161,000) | $50,500 / $18,000 | 16.4 (10.9-30.1) | 98.8 | 0.65 | NEW3PH | yes, 2 |
| 12 | `PTA/POW2CN/PTA/LINKIT/DIYBOX/RAD/ARC/NONE` | $69,500 ($38,500-$159,000) | $51,500 / $18,000 | 19.1 (12.9-34.1) | 98.9 | 0.62 | NEW3PH | yes, 2 |
| 13 | `IR800AC/POW2CN/CNCOAX/LINKIT/SSGLOVEBOX/RAD/LASER/NONE` | $70,500 ($41,000-$148,500) | $54,500 / $16,000 | 19.7 (12.6-35.5) | 99.4 | 0.42 | NEW208 | yes, 2 |
| 14 | `PTA/POW2CN/PTA/LINKIT/TENT/RAD/ARC/NONE` | $70,500 ($39,000-$164,000) | $52,500 / $18,000 | 16.8 (11.2-30.7) | 98.9 | 0.62 | NEW3PH | yes, 2 |
| 15 | `IR1500/POW2LAB/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400` | $71,500 ($36,000-$152,000) | $53,500 / $18,000 | 28.5 (19.1-49.2) | 99.5 | 0.35 | NEW3PH | yes, 2 |
| 16 | `IR800AC/POW2CN/CNCOAX/LINKIT/SSGLOVEBOX/RAD/LASER/HEAT400` | $72,000 ($41,500-$151,000) | $56,000 / $16,000 | 20.3 (13.1-36.5) | 99.6 | 0.36 | NEW208 | yes, 2 |
| 17 | `IR1500/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/NONE@ATOM` | $73,000 ($40,500-$152,500) | $56,000 / $17,000 | 21.7 (14.3-38.5) | 99.6 | 0.30 | ATOMPANEL | yes, 2 |
| 18 | `PTA/POW2CN/PTA/LINKIT/SSGLOVEBOX/RAD/ARC/NONE` | $73,500 ($42,000-$162,000) | $55,500 / $18,000 | 18.1 (12.2-32.7) | 99.0 | 0.61 | NEW3PH | yes, 2 |
| 19 | `IR1500/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/NONE` | $74,000 ($40,500-$156,500) | $56,000 / $18,000 | 21.7 (14.3-38.5) | 99.6 | 0.29 | NEW3PH | yes, 2 |
| 20 | `IR1500/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400@ATOM` | $74,500 ($41,000-$155,000) | $57,500 / $17,000 | 22.3 (14.7-39.5) | 99.6 | 0.26 | ATOMPANEL | yes, 2 |
| 21 | `IR1500/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400` | $75,500 ($41,000-$159,000) | $57,500 / $18,000 | 22.3 (14.7-39.5) | 99.6 | 0.25 | NEW3PH | yes, 2 |
| 22 | `IR800AC/POW2CN/CNCOAX/PRECSTAGE/DIYBOX/RAD/LASER/NONE` | $77,000 ($45,000-$169,000) | $61,000 / $16,000 | 19.2 (12.2-34.8) | 99.3 | 0.46 | NEW208 | yes, 2 |
| 23 | `IR1500/POW2CN/CNCOAX/LINKIT/SSGLOVEBOX/PHX/LASER/NONE@ATOM` | $77,000 ($44,500-$155,500) | $60,000 / $17,000 | 20.7 (13.5-37.0) | 99.7 | 0.32 | ATOMPANEL | yes, 2 |
| 24 | `IR1500/POW2CN/CNCOAX/LINKIT/SSGLOVEBOX/PHX/LASER/NONE` | $78,000 ($44,500-$159,500) | $60,000 / $18,000 | 20.7 (13.5-37.0) | 99.7 | 0.30 | NEW3PH | yes, 2 |
| 25 | `IR2000/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/NONE@ATOM` | $78,000 ($44,500-$157,000) | $61,000 / $17,000 | 21.7 (14.3-38.5) | 99.6 | 0.26 | ATOMPANEL | yes, 2 |

The design worker's CuDED-1 ([`custom-ded/design/architecture.md`](../design/architecture.md)), scored by the same model for comparison (section 1):

| Reference | Configuration (heat source / feed / head / motion / enclosure / cooling / safety / preheat) | Cost, expected (low-high) | Machine / facility + approvals, expected | Weeks, expected (low-high) | Density, % | Risk | Circuit | Powder / feeders |
|---|---|---|---|---|---|---|---|---|
| CuDED-1, commercial feeders; beaten on all four by `IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400` | `IR1000/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400` | $73,500 ($41,500-$153,500) | $57,500 / $16,000 | 22.3 (14.7-39.5) | 99.5 | 0.36 | NEW208 | yes, 2 |
| CuDED-1, lab-built feeder; beaten on all four by `IR800AC/POW2LAB/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400` | `IR1000/POW2LAB/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400` | $69,500 ($36,500-$146,500) | $53,500 / $16,000 | 28.5 (19.1-49.2) | 99.4 | 0.46 | NEW208 | yes, 2 |
| CuDED-1 on the atomizer panel; beaten on all four by `IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400` | `IR1000/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400@ATOM` | $74,500 ($42,500-$153,500) | $57,500 / $17,000 | 22.3 (14.7-39.5) | 99.5 | 0.37 | ATOMPANEL | yes, 2 |
<!-- END front-goal3_powder_gradient -->

## 3. Build plan and order list for each pick

Each plan orders everything on day 0 and builds each part when it arrives (expected lead), earliest first, at 20
h/week; week N runs from N-1 to N weeks after the orders go out, so a part with a one-week lead is built in week 2.
Commissioning and the approvals that come after the build follow. The order lists, with sources, are in
`out/order_list_*.csv`.

### Goal 1 pick (the fast track)

<!-- BEGIN plan-goal1_cu_alloy -->
| Line | Item | Cost, expected (low-high) | Lead, weeks | Build h | Status |
|---|---|---|---|---|---|
| H-MIGP | Pulsed MIG, 200-250 A class, single-phase 208/240 V | $4,500 ($1,500-$5,000) | 1 | 8 | listing |
| D-MIG | Machine MIG torch, straight neck, with its mount (pulsed MIG) | $700 ($300-$1,500) | 1 | 8 | estimate |
| M-LINKIT | Ballscrew XYZ linear-module kit (300 mm, closed-loop steppers) + controller | $2,500 ($1,500-$5,000) | 3 | 60 | estimate |
| E-BOOTH | Welding-curtain booth + fume arm with HEPA + local shielding (arc only) | $5,500 ($3,000-$12,500) | 2 | 16 | estimate |
| S-ARC | Arc basics: helmets, FR gear, arc interlock, O2 monitor with argon cut-off, cylinder restraints, P100 masks | $5,000 ($3,000-$7,000) | 2 | 12 | estimate + listing |
| X-CONTROLS | PC, I/O and wiring between motion, source, feeder and interlocks | $1,000 ($500-$2,500) | 1 | 30 | estimate |
| X-GAS | Argon regulators, flowmeters, manifold and hoses | $700 ($300-$1,500) | 1 | 6 | estimate |
| X-CONS-WIRE | Consumables to the first wall, wire routes (Cu-alloy wire spools, argon, substrates) | $800 ($300-$1,500) | 1 | 0 | estimate |
| FW-NEW208 | New 208 V 40 A two-pole circuit (32 A continuous, 6.7 kW) with lockable disconnect | $4,000 ($2,000-$8,000) | 8 | 0 | estimate |
| FW-EXHAUST | Exhaust connection: chamber vent and fume exhaust ducted to the building exhaust | $6,000 ($3,000-$12,000) | 4 | 0 | estimate |
| AP-FIELDEVAL | Field evaluation of a lab-built AM machine (IFC 2024 section 319 / UL 2011) | $6,000 ($2,500-$20,000) | 3 | 0 | estimate |

| Week | What happens |
|---|---|
| Day 0 | Order everything in the order list; Facilities requests for FW-NEW208, FW-EXHAUST; first contacts with the LSO (if laser), EHS and the Fire Marshal. |
| 1 | waiting for parts: CAD, wiring diagrams, SOPs, G-code and the parameter plan |
| 2 | X-GAS (6 h, done); D-MIG (8 h, done); H-MIGP (6 h) |
| 3 | H-MIGP (2 h, done); X-CONTROLS (18 h) |
| 4 | X-CONTROLS (12 h, done); S-ARC (8 h) |
| 5 | S-ARC (4 h, done); E-BOOTH (16 h, done) |
| 6 | M-LINKIT (20 h) |
| 7 | M-LINKIT (20 h) |
| 8 | M-LINKIT (20 h, done) |
| 9-10 | Commissioning: dry runs, gas and interlock checks, bead-on-plate on steel, single tracks over a power-speed grid, then 3-5 layer walls; density by Archimedes and a polished section |
| 11-12 | Approvals after the build (EHS review; field evaluation if the Fire Marshal asks); first test wall for the record at week 11.5 |
<!-- END plan-goal1_cu_alloy -->

### Goal 2 pick (pure Cu)

<!-- BEGIN plan-goal2_pure_cu -->
| Line | Item | Cost, expected (low-high) | Lead, weeks | Build h | Status |
|---|---|---|---|---|---|
| H-TIG200 | AC/DC pulse TIG, 200 A class, single-phase 208/240 V | $4,000 ($1,500-$7,000) | 1 | 8 | listing |
| F-COLDWIRE | Cold-wire feeder (TIG wire or off-axis laser wire) | $1,500 ($618-$4,000) | 2 | 8 | listing |
| D-TIG | Machine TIG torch (water-cooled) + wire guide and mount | $600 ($250-$1,500) | 1 | 12 | listing + estimate |
| M-LINKIT | Ballscrew XYZ linear-module kit (300 mm, closed-loop steppers) + controller | $2,500 ($1,500-$5,000) | 3 | 60 | estimate |
| E-DIYBOX | DIY Class 1 steel box with argon flow purge (beam enclosed, window, HEPA vent) | $6,500 ($4,000-$11,000) | 3 | 70 | estimate |
| C-RAD | Closed-loop torch cooler with air radiator (no compressor) | $600 ($449-$1,000) | 1 | 4 | listing |
| S-ARC | Arc basics: helmets, FR gear, arc interlock, O2 monitor with argon cut-off, cylinder restraints, P100 masks | $5,000 ($3,000-$7,000) | 2 | 12 | estimate + listing |
| P-HEAT400 | 400 C heater plate (cartridge heaters, steel plate, PID, insulation) | $1,500 ($400-$2,000) | 2 | 12 | listing + estimate |
| X-CONTROLS | PC, I/O and wiring between motion, source, feeder and interlocks | $1,000 ($500-$2,500) | 1 | 30 | estimate |
| X-GAS | Argon regulators, flowmeters, manifold and hoses | $700 ($300-$1,500) | 1 | 6 | estimate |
| X-CONS-WIRE | Consumables to the first wall, wire routes (Cu-alloy wire spools, argon, substrates) | $800 ($300-$1,500) | 1 | 0 | estimate |
| FW-NEW208 | New 208 V 40 A two-pole circuit (32 A continuous, 6.7 kW) with lockable disconnect | $4,000 ($2,000-$8,000) | 8 | 0 | estimate |
| FW-EXHAUST | Exhaust connection: chamber vent and fume exhaust ducted to the building exhaust | $6,000 ($3,000-$12,000) | 4 | 0 | estimate |
| AP-FIELDEVAL | Field evaluation of a lab-built AM machine (IFC 2024 section 319 / UL 2011) | $6,000 ($2,500-$20,000) | 3 | 0 | estimate |

| Week | What happens |
|---|---|
| Day 0 | Order everything in the order list; Facilities requests for FW-NEW208, FW-EXHAUST; first contacts with the LSO (if laser), EHS and the Fire Marshal. |
| 1 | waiting for parts: CAD, wiring diagrams, SOPs, G-code and the parameter plan |
| 2 | C-RAD (4 h, done); X-GAS (6 h, done); H-TIG200 (8 h, done); D-TIG (2 h) |
| 3 | D-TIG (10 h, done); X-CONTROLS (10 h) |
| 4 | X-CONTROLS (20 h, done) |
| 5 | F-COLDWIRE (8 h, done); P-HEAT400 (12 h, done) |
| 6 | S-ARC (12 h, done); M-LINKIT (8 h) |
| 7 | M-LINKIT (20 h) |
| 8 | M-LINKIT (20 h) |
| 9 | M-LINKIT (12 h, done); E-DIYBOX (8 h) |
| 10 | E-DIYBOX (20 h) |
| 11 | E-DIYBOX (20 h) |
| 12 | E-DIYBOX (20 h) |
| 13 | E-DIYBOX (2 h, done) |
| 13-15 | Commissioning: dry runs, gas and interlock checks, bead-on-plate on steel, single tracks over a power-speed grid, then 3-5 layer walls; density by Archimedes and a polished section |
| 15-16 | Approvals after the build (EHS review; field evaluation if the Fire Marshal asks); first test wall for the record at week 15.6 |
<!-- END plan-goal2_pure_cu -->

### Goal 3 pick (powder-fed, gradients)

<!-- BEGIN plan-goal3_powder_gradient -->
| Line | Item | Cost, expected (low-high) | Lead, weeks | Build h | Status |
|---|---|---|---|---|---|
| H-IR800AC | IR fiber laser 800 W CW, air-cooled, new Chinese (JPT YDFLC-800-L-A class), no chiller | $4,000 ($2,500-$5,000) | 3 | 6 | estimate (price); data sheet (input); + import duty (estimate) |
| F-POW2CN | 2 Chinese single-hopper disc feeders (0.5-1 L hoppers, Ar carrier, 0-10 V speed input) | $6,500 ($6,500-$12,000) | 4 | 16 | listing (expected); high estimate |
| D-CNCOAX | Chinese coaxial powder cladding head with optics (QBH, collimator, focus lens, window drawer, 4-jet nozzle) | $5,000 ($3,000-$15,000) | 5 | 24 | listing (expected); range |
| M-LINKIT | Ballscrew XYZ linear-module kit (300 mm, closed-loop steppers) + controller | $2,500 ($1,500-$5,000) | 3 | 60 | estimate |
| E-DIYBOX | DIY Class 1 steel box with argon flow purge (beam enclosed, window, HEPA vent) | $6,500 ($4,000-$11,000) | 3 | 70 | estimate |
| C-RAD | Closed-loop torch cooler with air radiator (no compressor) | $600 ($449-$1,000) | 1 | 4 | listing |
| S-LASER | Laser Class 1 kit: interlock chain, key, lit sign, OD 7+ eyewear, camera window, back-reflection photodiode, beam dump, thermal switches, O2 monitor; LSO SOP | $11,000 ($6,500-$15,000) | 2 | 30 | estimate + listing |
| P-HEAT400 | 400 C heater plate (cartridge heaters, steel plate, PID, insulation) | $1,500 ($400-$2,000) | 2 | 12 | listing + estimate |
| X-CONTROLS | PC, I/O and wiring between motion, source, feeder and interlocks | $1,000 ($500-$2,500) | 1 | 30 | estimate |
| X-GAS | Argon regulators, flowmeters, manifold and hoses | $700 ($300-$1,500) | 1 | 6 | estimate |
| X-CONS-POWDER | Consumables to the first wall, powder routes (5-10 kg gas-atomized Cu-alloy or Cu powder, argon, substrates) | $1,500 ($800-$3,000) | 2 | 0 | estimate |
| X-POWDER | Powder handling set (powder-fed only): PAPR, grounding and bonding, sealed storage, combustible-dust vacuum and Class D extinguisher if the room's can't be shared | $6,500 ($3,500-$24,500) | 2 | 8 | estimate + listing |
| FW-NEW208 | New 208 V 40 A two-pole circuit (32 A continuous, 6.7 kW) with lockable disconnect | $4,000 ($2,000-$8,000) | 8 | 0 | estimate |
| FW-EXHAUST | Exhaust connection: chamber vent and fume exhaust ducted to the building exhaust | $6,000 ($3,000-$12,000) | 4 | 0 | estimate |
| AP-FIELDEVAL | Field evaluation of a lab-built AM machine (IFC 2024 section 319 / UL 2011) | $6,000 ($2,500-$20,000) | 3 | 0 | estimate |

| Week | What happens |
|---|---|
| Day 0 | Order everything in the order list; Facilities requests for FW-NEW208, FW-EXHAUST; first contacts with the LSO (if laser), EHS and the Fire Marshal. |
| 1 | waiting for parts: CAD, wiring diagrams, SOPs, G-code and the parameter plan |
| 2 | C-RAD (4 h, done); X-GAS (6 h, done); X-CONTROLS (10 h) |
| 3 | X-CONTROLS (20 h, done) |
| 4 | X-POWDER (8 h, done); P-HEAT400 (12 h, done) |
| 5 | S-LASER (20 h) |
| 6 | S-LASER (10 h, done); H-IR800AC (6 h, done); M-LINKIT (4 h) |
| 7 | M-LINKIT (20 h) |
| 8 | M-LINKIT (20 h) |
| 9 | M-LINKIT (16 h, done); E-DIYBOX (4 h) |
| 10 | E-DIYBOX (20 h) |
| 11 | E-DIYBOX (20 h) |
| 12 | E-DIYBOX (20 h) |
| 13 | E-DIYBOX (6 h, done); F-POW2CN (14 h) |
| 14 | F-POW2CN (2 h, done); D-CNCOAX (18 h) |
| 15 | D-CNCOAX (6 h, done) |
| 15-19 | Commissioning: dry runs, gas and interlock checks, bead-on-plate on steel, single tracks over a power-speed grid, then 3-5 layer walls; density by Archimedes and a polished section |
| 19-22 | Approvals after the build (LSO review, field evaluation); first test wall for the record at week 21.3 |
<!-- END plan-goal3_powder_gradient -->

## 4. Risks and fallbacks

| Risk | Check (day 0 unless noted) | Fallback |
|---|---|---|
| **The welder's circuit.** NEC 630.11(A) sizes a welder's supply conductors by the nameplate's effective input current (I1eff); the model takes 25 A at 208 V for a 200-250 A pulsed MIG (estimate; the TIG 200 A class is 21.9 A, and Everlast lists 38 A at 240 V for its Cyclone 263Pi), over 1PA-3,5's 16 A continuous. NEC 630.12 lets the breaker go to 200 % of I1max, so 1PA-3,5 might still serve a welder. | Ask Facilities whether 1PA-3,5 (or its conductors) can feed the chosen welder at its nameplate, and what a 30-50 A 208 V circuit costs and takes. | The sensitivity runs (section 5.6): if Facilities sizes the welder by its draw at the arc setting the alloy needs and the auxiliaries can use an existing 120 V receptacle, the goal 1 pick runs on 1PA-3,5 (either change alone is not enough). Otherwise build while the circuit goes in; its 8 expected weeks (estimate) overlap the build. |
| **The atomizer-transformer panel.** The design worker's scenario c' puts a panel on the atomizer's 30 kVA transformer, interlocked so the DED and the atomizer never run together. | Ask the PI and Facilities whether a panel may go on the transformer's secondary, and whether the atomizer's schedule allows the interlock. | A new 208 V 40 A circuit, about $1,000 less in the model (estimate) and the same weeks; a 1.5 kW Raycus source (7.0 kW with the rest of the machine) needs a three-phase circuit instead. |
| **The pure-Cu pick rests on one conference paper.** TIG with cold 99.99 % Cu wire in an argon tent gave 102 % IACS (Williams et al., RAPDASA 2019); no density was measured, and under a local shield the walls were porous. | Step 0: a TIG cold-wire wall in a tent on borrowed equipment, then Archimedes density and a section. Keep the O2 below 800 ppm and log it. | The used CMT in the purge box (the lowest-risk dense pure-Cu option within $10,000; dense, but with ERCu-type wire it is not a pure-Cu conductor). |
| **1PA-3,5 may not be free.** The lab-fit worker lists it as possibly free and nothing else. [PR 294's CB 154 note](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track/day0/cb154-facility.md): the sheet gives it a Type F receptacle for the atomizer's heat exchanger, which the atomizer's maker said plugs into the induction module instead, so it may be unused; panel 1PA's voltage (most likely 208Y/120 V) and the breaker on 3,5 are not on the sheet. The same note asks for 1PA-3,5 for the LPBF fast track's laser, so if both machines are built only one gets it. | Facilities confirms the panel schedule, the breaker and whether the receptacle is in use. | A new 208 V circuit (FW-NEW208, $2,000-8,000 and 4-12 weeks, estimate; the design worker's BOM allows $2,500 for a 40 A circuit, line F02) is already in every configuration the power gate sends there. |
| **Fume and exhaust.** Arc and laser deposition of Cu-Ni alloys makes nickel fume (NIOSH REL 0.015 mg/m3, safety worker). The model puts an exhaust tie-in (FW-EXHAUST, $3,000-12,000, 2-8 weeks, estimate) in every configuration. | Ask EHS whether a HEPA fume arm may recirculate in CB 154 or must be ducted out. | If recirculation is allowed, FW-EXHAUST drops out of every configuration, about $6,000 off each (estimate). If a duct alone will do, the design worker's BOM allows $500-3,000 for it (line F03). |
| **Field evaluation and permit.** The safety worker reads the 2024 IFC (enforced in Utah since 2026-07-01), section 319, as putting a lab-built AM machine that uses inert gas or metal powder through a UL 2011 field evaluation and an operational permit ($2,500-20,000, estimate). | Ask the Fire Marshal whether arc wire on argon counts (the model counts it at 50 %). | For lasers and powder it is counted in full, with its weeks after the build. |
| **Back reflection (IR lasers on copper).** Copper reflects most of a 1070 nm beam; the safety worker estimates about 810 W back at 1 kW. | Ask the laser seller for the source's back-reflection rating; put the photodiode trip in the interlock chain (S-LASER has it). | An anti-back-reflection source (H-IR1000AHR, estimate) or an isolator; risk multipliers in section 5.5. |
| **Cooling.** Water-cooled lasers and heads run on the plate-heat-exchanger loop on building chilled water (C-PHX, capped at 5.6 kW, from PR 294's cooling study); there is no chiller in the model. | Facilities confirms the chilled-water tap and its spare capacity (PR 294's `day0/chilled-water-questions.md`). | Air-cooled sources (H-IR800AC, H-IPG500AC) and a torch radiator (C-RAD) for the head. |
| **Small powder lots.** The atomizer makes about 0.5 kg lots (lab-fit worker); the goal 3 pick's Chinese disc feeders have 0.5-1 L hoppers (design worker's audit), and a heel can swallow much of a lot. | Ask the feeder seller for the smallest workable fill and heel. | The lab-built 2-hopper feeder (F-POW2LAB, 50-200 mL hoppers, estimate): about $3,500 less, 6 weeks later and risk 0.46 instead of 0.36 on the goal 3 pick (goal 3 front, row 5). |
| **Powder size for PTA.** PTA wants coarser powder (about 50-150 µm, routes worker) than the laser routes. | Sieve a test lot from the atomizer. | Laser powder routes. |
| **Used sources.** A used CMT or IPG source can arrive with faults. | Ask for a power-on video and a return window. | The risk model takes 8 % off the chance of success for a used source (estimate). |
| **Arc or laser inside a glove-port enclosure.** Gloves are not laser barriers, and an arc next to them meets spatter, UV and 3-5 kW of heat in a 0.3-0.4 m3 box. | Ask the LSO whether capped, interlocked glove ports are acceptable; ask EHS about an arc in a purge glovebox. | The lab-built purge box (E-DIYBOX), which has no glove ports; the model already charges glove-port enclosures x0.95. |
| **A used European CMT source on CB 154's supply.** Many European Fronius TPS units are three-phase 400 V only; a US building supply is 208 V or 480 V three-phase (estimate). | Read the nameplate (or ask for a multivoltage unit) before buying, and ask Facilities which three-phase voltage CB 154 can get. | A transformer (not costed), a US multivoltage unit, or the new CMT source (H-CMT-NEW). |

## 5. How the model works

### 5.1 Enumeration and compatibility

`pareto.py` takes one option from each of eight areas (heat source, feed, head, motion, enclosure, cooling, safety,
preheat) and adds the derived lines every machine needs (controls, gas, consumables, the powder-handling set for powder
routes, visible-light eyewear for blue and green). A configuration is physically incompatible if the feed and head
don't match the heat source (TIG takes cold wire and a TIG torch; MIG and CMT take their own wire and torch; PTA takes
powder; lasers take powder through a laser powder head or cold wire through an off-axis wire head), if the head can't
take the laser's power, if the motion doesn't fit the enclosure, or if a water-cooled source or head has no water loop.

### 5.2 The safety gate (fails closed)

Any requirement not positively met fails the configuration, with its rule:

| Rule | Requirement |
|---|---|
| LAS-1 | a laser runs only inside a Class 1 enclosure (CB 154 cannot become a laser-controlled area; safety worker) |
| LAS-2 | a laser needs the interlock chain, eyewear, and an LSO SOP (S-LASER or S-LASER-ROBOT) |
| ARC-1 | an arc needs the arc kit: helmets, FR gear, interlock, O2 monitor with argon cut-off |
| ARC-2 | an arc needs UV shielding and fume capture at the arc (Ni fume) |
| ROB-1 | a robot carrying a heat source needs guarding (S-*-ROBOT) |
| ROB-2 | a robot carrying a laser needs the Class 1 robot cell |
| GAS-1 | every configuration needs an O2 monitor with argon cut-off |

The gate's counts are in [`out/gate_failures.csv`](out/gate_failures.csv).

### 5.3 The power gate and facility work

CB 154 has one 20 A two-pole circuit at 208 V that may be free (1PA-3,5): 16 A continuous, 3.3 kW, and nothing else
(issue 469 brief). By default every load of the machine goes on its one circuit, as in the design worker's power
budget: the heat source plus the feeders, motion, enclosure fans, cooling pump, heater and controls. Every load counts
as continuous at its maximum input (a laser at its nameplate maximum), and the sum must fit 80 % of the breaker (NEC
210.19/210.20), which is the same as counting each load at 125 %. A welder counts its nameplate I1eff against the full
rating, because NEC 630.11 compares I1eff with the conductor ampacity directly. What doesn't fit
1PA-3,5 needs one of:

- a new 208 V 40 A two-pole circuit (FW-NEW208: up to 6.66 kW continuous, $2,000-8,000, 4-12 weeks, estimate);
- a new three-phase circuit (FW-NEW3PH), for three-phase sources or anything over 6.66 kW;
- a panel on the atomizer's 30 kVA 400Y/231 V transformer (FW-ATOMPANEL, the design worker's scenario c'), interlocked
  so the DED and the atomizer never run together: the source on one 231 V phase up to 7.6 kW, or a 400 V three-phase
  source (the Fronius CMT sets), the rest on the other phases ($3,000-8,000, 2-12 weeks, estimate; risk x0.90 for
  Facilities' schedule, the PI's agreement and the shared transformer). The model evaluates this variant beside the
  building circuit for every configuration that would need a new circuit; such rows carry `@ATOM` in their name.

Sensitivity runs relax the two strict readings: `--arc-rule process` counts a welder at its draw at the arc setting
the alloy needs (1.3 times the melt-pool model's fusion power, divided by 0.81 for inverter efficiency and power
factor; estimate), and `--aux-circuit 120v` puts the auxiliaries on an existing 120 V receptacle when they fit its
1.92 kW (otherwise they stay on the machine's circuit). Every configuration also gets the exhaust tie-in and the field evaluation
(section 4).

### 5.4 Cost and weeks

- **Cost:** the sum of the option lines' low / expected / high, with 10 % contingency on the machine's expected and
  high (PR 294's practice), plus facility work and approvals, reported apart and in the total.
- **Weeks:** a list schedule. Everything is ordered on day 0; each part's build hours start when it arrives, earliest
  first, at 20 h/week of one student (build hours times 0.75 / 1 / 1.5 for low / expected / high, estimate). The
  machine can't run before the facility work is done. Then commissioning (per heat source, plus 1-4 weeks for a
  lab-made head, 0.5-2 for a lab-built feeder, a used source or a robot) and the longest approval that comes after the
  build (LSO, EHS, robot review, field evaluation). Sharing the UR12e adds 1-4 weeks. The plain sum of longest lead,
  build, commissioning and approvals is also in the fronts (`weeks_sum_exp`).

### 5.5 Density and risk

- **Density:** [`evidence.csv`](evidence.csv) gives a density and spread for each route, alloy class (Cu alloy or
  pure Cu) and power band, from the survey worker's record of published walls. The melt-pool worker's model gives the
  power each source needs to fuse NAB (the Cu-alloy goal) or pure Cu onto a wall and onto a thick plate at 10 mm/s
  ([`inputs/meltpool_fusion_power.csv`](inputs/meltpool_fusion_power.csv)). If the source's power is below the wall
  value (margin m < 1), the density is capped at 99 - 8(1 - m) with a spread of at least 2 points; for 1 <= m < 1.3 it
  drops by 1.5(1.3 - m). The atmosphere shifts it (arc evidence is from local shielding, laser evidence from inert
  cells; shifts in `pareto.py`, estimates), a lab-made head takes 0.2 points and a lab-built feeder 0.1. An evidence
  row can hold for one atmosphere only (TIG pure Cu: a local shield or an inert tent, box or chamber); such a row
  already includes its atmosphere, so it gets no shift.
- **Risk** is 1 - P(density >= 99 %) x P(done within twice the expected weeks) x the product of the multipliers
  below. P(density >= 99 %) is from a normal with the evidence spread; the schedule part is a triangular distribution
  over the low / expected / high weeks.

| Multiplier on the chance of success (all estimates) | Value |
|---|---|
| used source | 0.92 |
| lab-made head / lab-built feeder | 0.85 / 0.90 |
| IR back reflection: pure Cu (anti-HR source) / Cu alloy (anti-HR source) | 0.85 (0.95) / 0.97 (0.99) |
| blue or green back reflection; single-source supply | 0.98; 0.90 |
| shared robot; powder hoses on the arm | 0.90; 0.95 |
| new circuit (Facilities' schedule); the atomizer-transformer panel; within 10 % of 1PA-3,5 | 0.92; 0.90; 0.95 |
| source can't fuse a thick same-alloy plate (start on steel or preheat) | 0.95 |
| LSO review; field evaluation | 0.95; 0.95 |
| laser in a glovebox; arc in a glovebox | 0.95; 0.95 |
| CNC conversion; heavy head on precision stages | 0.95; 0.95 |
| heat load over the chilled-water loop's 5.6 kW | 0.90 |
| `--arc-rule process`: a welder whose nameplate is over 20 A put on 1PA-3,5 | 0.95 |

### 5.6 Sensitivity runs

| Run | What changes |
|---|---|
| [`out/sensitivity_arc_process/`](out/sensitivity_arc_process/) | welders' circuits sized by the draw at the needed arc setting, not the nameplate |
| [`out/sensitivity_aux_120v/`](out/sensitivity_aux_120v/) | auxiliaries on an existing 120 V receptacle |
| [`out/sensitivity_power_best_case/`](out/sensitivity_power_best_case/) | both of the above |
| [`out/sensitivity_two_students/`](out/sensitivity_two_students/) | 40 h/week of build time instead of 20 |
| [`out/sensitivity_lpbf_comparable/`](out/sensitivity_lpbf_comparable/) | both power readings and 40 h/week: the closest basis to PR 294's schedule |

Each has its own fronts, picks and `summary.json`; the answer in section 1 quotes the first four where they change a
pick.

## 6. Inputs from the other workers

Read on 2026-12-16 from the other workers' folders of this study (they were still working; section 8 has the
refresh). Paths are as they will be in the repo.

| Worker | Files read | Used for |
|---|---|---|
| survey | `custom-ded/survey/cu-ded-record.csv` (67 published Cu DED results), `component-prices.csv`, `used-market.csv`, `systems.md` | density evidence and DOIs; laser, head, feeder, stage and enclosure prices; used CMT and IPG listings |
| routes | `custom-ded/routes/README.md`, `routes.csv`, `wall_power.csv`, `wall_power.py` | routes, PTA powder size, wall power of the sources; TIG cold wire in an argon tent for pure Cu (Williams et al. 2019) and the tent's cost |
| safety | `custom-ded/safety/controls-cost.csv`, `custom-ded/safety/README.md` | the arc, laser, robot, powder and gas kits; the code status (IFC 2024 section 319); back reflection; Ni fume; the exhaust line |
| melt pool | `custom-ded/sim/meltpool/process_windows.csv` | fusion power per alloy, source and preheat |
| lab fit | `custom-ded/lab-fit/robots.md`, `feedstock_use.csv` | the UR12e/MiR250 limits; atomizer lot size; CB 154's circuits |
| design | `custom-ded/design/architecture.md`, `parts-for-cad.md`, `bom.csv`, `out/bom-totals.md`, `out/power-budget.md`, and the price audit `audit/totals-audited.md` and `audit/bom_audited.csv` (read 23:37 UTC in the merged study) | CuDED-1 (1 kW fiber, coaxial head, two feeders, ballscrew XY + Z, 0.38 m3 chamber) and its bill of materials, to check the goal 3 pick against (section 1); the import-duty allowance on Chinese lasers (line L02); the circuit scenarios, including the atomizer-transformer panel (c') and the 40 A circuit (b'); the lasers' maximum inputs |

From earlier work: PR 294's facility options, CB 154 note and cooling study (branch `claude/desktop-lpbf-fast-track`,
`desktop-lpbf/pareto/controls/options.csv`, `desktop-lpbf/fast-track/day0/cb154-facility.md` and
`desktop-lpbf/fast-track/cooling/`), the lead's summary of how PR 294 was run (`custom-ded/process/README.md`, read
23:00 UTC), and the DED option survey of
[PR 245](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/245).

## 7. What is still an estimate

Labeled "estimate" in [`options.csv`](options.csv) (the `status` column) or in `pareto.py`:

- prices: the linear-module kit, a used benchtop CNC, the dual-hopper commercial feeder and the lab-built one (the Chinese disc feeders are a listing from the design worker's audit), the Western
  coaxial head and the lab-made nozzle, the off-axis wire head, the anti-back-reflection premium, the 500 W and 800 W
  IR sources, the 500 W and 1 kW blue and the 1 kW green sources (quote only), PTA's expected and high, the
  lab-built box and chamber, controls, gas and consumables;
- the pulsed MIG's nameplate I1eff (25 A at 208 V), and the auxiliaries' wall power (the motion's 400 W as the
  design worker's load list; the pump's 400 W is the top of PR 294's 250-400 W);
- all facility work (circuits, the atomizer-transformer panel, exhaust tie-in) and the field evaluation, and every
  approval's weeks;
- the flexible argon tent ($1,000-3,000, routes worker) and the 25 % import duty on Chinese lasers (as the design
  worker's BOM);
- the TIG pure-Cu densities (99.5 % in a tent from 102 % IACS, 97.5 % under a local shield: one conference paper);
- build hours, commissioning weeks and the 0.75 / 1 / 1.5 build spread;
- the density shifts for atmosphere and lab-made parts, and every risk multiplier;
- the 10 % contingency (PR 294's practice) and the 1.3 process margin over the melt-pool fusion power.

## 8. How to re-run

```bash
cd custom-ded/fast-track
python inputs.py --meltpool ../sim/meltpool/process_windows.csv   # options.csv, evidence.csv, inputs/
# sensitivity runs first: the README quotes them
python pareto.py --arc-rule process --out sensitivity_arc_process
python pareto.py --aux-circuit 120v --out sensitivity_aux_120v
python pareto.py --arc-rule process --aux-circuit 120v --out sensitivity_power_best_case
python pareto.py --hours-per-week 40 --out sensitivity_two_students
python pareto.py --arc-rule process --aux-circuit 120v --hours-per-week 40 --out sensitivity_lpbf_comparable
python pareto.py                                                   # fronts, figures, order lists, both READMEs
```

Each run takes about 30-60 s (numpy, pandas, matplotlib). `pareto.py --max-risk 0.5` changes the picks' risk ceiling.
Change an option in `inputs.py` (not in `options.csv`, which it overwrites) and re-run.
