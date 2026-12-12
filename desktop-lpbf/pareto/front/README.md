# The Pareto front for the assemble-only desktop LPBF

Issue [#394](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/394), for PR
[#294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294)'s fast track. Every design is checked
against a safety gate, then scored on function, weeks to first print and all-in price. The front is the
non-dominated set among the designs that pass the gate. It is seeded from `claude/desktop-lpbf-fast-track` at `e5b7b905`. Since 07:35 it also uses the safety run's gate and
the controls run's circuit plans; the sections below say which sibling results are in and what is still to come.

![The front](front.png)

## The answer so far (07:35 UTC: the front through the safety run's gate)

Prices are rounded to $500 here. Exact figures are in the CSVs. The safety run's `gate.py` 1.2 now decides pass/fail,
and its approval tracks sit in the order network (see [The objectives](#the-objectives-details-in-design_spacemd)).

1. **No design that passes the safety gate comes in under $35,000 all-in at expected prices.** The cheapest one on
   the front costs about $55,500 expected ($43,500 low). It is L1 on the Ø40 bed, with made parts from outside
   vendors, the EKSMA dump and one person per assembly day, and it takes 7.4 weeks. The lean FT-1 itself, run through
   the gate, costs about $56,000 expected and also takes 7.4 weeks.
2. **Nothing reaches the 3-week goal, even at the low end** (the best low end is 3.6 weeks). **Only 3 front designs
   reach the 6-week threshold at expected durations**, all at 5.7 weeks with first coupons about **Jan 29**. Each one
   pairs L1 (the lean FT-1's used YLR-400-SM-EOS, sold with a 30-day guarantee) and the Ø40 bed with:
   - made parts from BYU's shop;
   - the Ophir/MKS dump that is in stock;
   - two people on each assembly day;
   - no new circuit (plan C);
   - a field evaluation booked during procurement.
3. **The knee** is L1 on the Ø40 bed, with the Thorlabs piston, a slit hopper, the gantry braced (g4b), made parts
   from BYU's shop, the Ophir dump, the Ø50.8 window, circuit plan C, a prebooked field evaluation and a crew of two.
   It costs **about $61,000 expected** ($47,500 low, $79,500 high), takes **5.7 weeks** (3.6 to 12.1) and has a
   function score of 0.78. It was the knee in 91 % of 1,000 random weightings of the function score. The rest picked
   the same machine without the brace. See [`knee.md`](knee.md).
4. **What the gate changed since the 07:20 front:**
   - Before any powder, an approved agency must field-evaluate the assembled machine (IFC 2024 §319.3.2). That takes
     1.5/3/8 weeks, or 0.5/1.5/5 if it is booked during procurement.
   - The permit, the dust hazard analysis and the exhaust hookup run about 3 weeks each (up to 8) before powder.
   - Together these add about 1 to 2.5 weeks to the expected first print. The evaluation, the gate's fixes and PPE
     add about $6,000 expected.
   - Five lasers fail the strict gate until the seller shows a fact: L1d, L1g and L1h (fiber end not shown), and
     L1v9 and L1p3 (no documented interlock input). They stay in `pareto.csv` as *pass if confirmed*.
5. **Every front point uses circuit plan C:** the laser on 1PA-3,5 at 208 V with its receptacle changed, and the
   cabinet on 1PA-12. That needs Facilities to confirm both circuits are free. One new circuit (plan A) adds about
   0.8 weeks and $1,500 (controls run's `options.csv`).
6. **Sub-size E8 bars (T3 bed) give the best function score, 0.82**, at about $68,500 and 7.2 weeks. They depend on
   the unsettled T3 gas shear (0.106 to 0.142 Pa against the 0.118 Pa lift threshold).
7. **A new 120 V YLR-300-AC puts first print at about 16.5 weeks** (10 to 12 weeks ARO). The used one (L1v2) takes
   8.4 weeks.
8. **Bought machines (the commercial run's 38 rows, plus the field evaluation and the gate's tracks):**
   - The Mastrex MX100, MX120 and MX100 PRO fail the strict gate (LAS-03, LAS-07, LAS-13: no documented Class 1
     certification, interlock PL or window OD). If the maker confirms them, they take 9.5 weeks and cost about
     $66,000 (MX100) or $77,500 (MX120 and MX100 PRO).
   - Four used machines whose makers state Class 1 join the front at the high-function end, at 0.85 to 0.91:
     - an untested Mlab cusing 200R in Maryland: about $110,000, 11.2 weeks;
     - a ProX DMP 200: $139,500, 9.9 weeks;
     - an SLM 125 HL: $134,500, 15.1 weeks;
     - a ProX DMP 320: $147,500, 15.1 weeks.
   - The kits and crowdfunded machines are under $35,000 but fail the gate as published and don't ship before
     mid-2027.
9. **Sobol + NSGA-II over the whole space** (all 20 variables, including the six held toggles; [`nsga/`](nsga/))
   finds the same front. The only change is two toggles: CB 154's own glovebox and a lab PC for the RTC4 save about
   $800 to $1,400 at the same weeks. That holds if both are free for this machine.

## Files

| File | What it is |
|---|---|
| [`design_space.md`](design_space.md) | The variables, levels, constraints, safety rules and objective definitions, with a change log |
| [`space.py`](space.py) | The design space as code: levels with status and source, `feasible()`, `designs()`, `add_level()` for siblings |
| [`evaluate.py`](evaluate.py) | Design → safety (strict, if confirmed), function score and sub-scores, weeks (low/expected/high), all-in price (low/expected/high) with every line |
| [`ftlib.py`](ftlib.py) | Imports the fast track's own models read-only: `fast_track.py`, `cad/ft_progression.py`, `orders/mock_orders.py`, `lean/lean_cost.py`. `python ftlib.py` checks that the lean FT-1's README numbers come out exactly |
| [`run_front.py`](run_front.py) | Enumerates, evaluates and sorts the designs, then writes every output here |
| [`pareto.csv`](pareto.csv) | Every evaluated design: levels, safety, function and sub-scores, the three objectives, BYU hours, a dominated flag |
| [`front.csv`](front.csv) | Non-dominated designs that pass the safety gate, with a link to each one's BOM |
| [`front.png`](front.png) | Function score against weeks, price as color, with the 3-week, 6-week and $35,000 lines (1920×1080) |
| [`bom/`](bom/) | For each front point, every all-in line with its vendor, status and source, plus the BYU-side work and the critical chains |
| [`knee.md`](knee.md), [`knee_neighbors.csv`](knee_neighbors.csv) | The knee, and every one-variable change around it |
| [`sensitivity.csv`](sensitivity.csv) | Share of 1,000 function-weight draws in which each front point stays on the front, or is the knee |
| [`summary.json`](summary.json) | Counts, the knee, the held toggles and the weights of the last run |
| [`gatelink.py`](gatelink.py), [`siblings.py`](siblings.py) | The safety run's gate, the controls run's circuit plans and the commercial run's machines, wired into the evaluator |
| [`search_nsga.py`](search_nsga.py), [`nsga/`](nsga/) | Sobol + NSGA-II over the whole space, as a check on the enumeration |

Run: `python run_front.py` (about 25 s; it also runs `knee.py`). It needs the fast-track branch's
`desktop-lpbf/fast-track/` in the checkout, plus numpy, matplotlib and pandas.

## The objectives (details in `design_space.md`)

- **Safety, pass/fail.** This is the safety run's `gate.py` 1.2 (`desktop-lpbf/pareto/safety/`, merged into this
  branch), with 44 rules across laser, gas, powder and electrical. [`gatelink.py`](gatelink.py) describes each design
  in the gate's schema and merges it onto `gate.baseline()`. What a design leaves unknown stays unknown, so the gate
  fails it closed; that gives the strict pass. Unknowns include a used laser's fiber end, an undocumented interlock
  input and a maker's Class 1 data. With those facts assumed as hoped, the result is the pass *if confirmed*. Only
  strict passes are on the front.
- **Function score, 0 to 1.** This is a weighted geometric mean of eight sub-scores. The coupon type has weight 0.30
  (sub-size E8 bars 1.0, smaller bars 0.5, density cubes 0.25). Process window, gas shear against the 0.118 Pa lift
  threshold, and layer quality (the hopper's dose by DEM) have 0.15 each. Frame first mode has 0.10. Gas sheet
  speed, fume clearance and O₂ have 0.05 each. A geometric mean means a near-zero sub-score sinks the design.
  `sensitivity.csv` resamples the weights.
- **Weeks to first print.** These are working weeks (5 working days each) from a Monday Dec 14 order to first
  coupons. The gate's approval tracks replace the fast track's own approval tasks. Laser safety and SOP must finish
  before the guide-laser checks. The circuit plan must finish before them too. EHS, the dust hazard analysis, the
  permit, the exhaust hookup, the powder data and the respirator program must finish before first powder. The OSHA
  test record comes before full power, and the Class 1 measurement after it. The field evaluation runs on the machine
  as it will print (after FT-1 is re-commissioned) and comes before any powder. Each of these is timed at the gate's
  low / expected / high weeks. Dec 24, 25 and 31, Jan 1 and Jan 18 are not counted. They come from the fast track's order network
  (`lean_cost.network()`) with each design's changes to it. Lead times come from `orders/mock_orders.py`, the
  card-or-PO rule ($3,201 of goods), and the BYU assembly and commissioning tasks of `cad/ft_progression.py`.
- **All-in price.** This is the lean FT-1's line list (`lean_cost.costs()`) with each design's parts added or
  removed. It covers parts with freight and 7.45 % Provo sales tax, made parts, argon and powder for commissioning and
  5 builds, consumables, 10 % contingency, a used-laser risk allowance, BYU shop time at $65/h and assembly labor at
  $30/h. It also covers the circuit plan and right-sized cabinet supplies (controls run), plus the gate's fixes,
  PPE, the bonding and bag-out kits, and the field evaluation (safety run's `options.csv`). The two rates are constants at the top of `evaluate.py`.

## Status of the numbers

Every level in `space.py` and every price line in `bom/` carries a status (`quote`, `datasheet`, `simulation`,
`estimate`) and a source path or URL. Roughly:

- **Simulation:** gas sheet, shear and fume (OpenFOAM, `analysis/out/configurations/`), hopper dose (DEM), frame
  first mode (CalculiX), purge time (CFD).
- **Quote:** listing prices of the lasers and bought parts (`parts.csv`, read Dec 9 to 11), OSH Cut cart totals
  (`lean/README.md`) and Xometry instant quotes (`fab/out/xometry-quotes.csv`).
- **Datasheet:** vendor lead times and stock where the vendor publishes them.
- **Estimate:** BYU assembly durations, the CB 154 circuit, the used-laser risk, the new YLR-300-AC's price
  ($15,000 to $20,000, from IPG's 500 W quote), the MX machines' lead times, the crew factor, and the hopper
  variants' dose where no DEM was run.

## The search

- **Done:** a full enumeration of the trade-off variables, 92,966 designs at about 1 ms each. The six toggles
  that only add or remove a known line (site safety items, powder handling, cylinder restraint, sample pump, control
  PC, monitoring) are held at the lean FT-1's choice. With them free, the feasible space has about 8.9 million assembled designs (1,486,850 before the circuit plan and field evaluation were added, times 6).
- **Done:** Sobol + NSGA-II (pymoo 0.6.2; population 256, 100 generations, 3 seeds) over all 20 variables. That is
  about 78 million combinations before the constraints. It evaluated 23,323 designs in 29 s and found the same front
  shape ([`nsga/README.md`](nsga/README.md)).
- **To come in this run:** multi-objective BO (SAASBO with qNEHVI) over the T3 gas settings, with a few new OpenFOAM
  runs at its picks (the gas-cfd run sweeps nozzle shapes in 2D; this one runs the whole T3 chamber in 3D). Folding
  in the siblings' `options.csv` every 30 minutes.

## Limits

- The safety gate's approval durations are its own estimates: no BYU office publishes a timeline.
- Plan C needs 1PA-3,5 (planned for the atomizer's heat exchanger) and 1PA-12 (planned for the MX120) to be free.
  If either isn't, plan A adds about 0.8 weeks.
- Approvals with no published timeline (UL 2011 field evaluation, the laser safety committee) keep the fast track's
  durations (`execution-plan.md` §4). If one runs long it moves every design by the same amount.
- Holidays are the five days above. A longer BYU winter closure would push every design's date back.
- The function score's weights are a judgment call; `sensitivity.csv` shows how much they matter.
- Lead times are listing or quote figures read Dec 9 to 11, not confirmed by the vendors.
