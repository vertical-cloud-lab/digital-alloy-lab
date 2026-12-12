# The Pareto front for the assemble-only desktop LPBF

Issue [#394](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/394), for PR
[#294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294)'s fast track. Every design is checked
against a safety gate, then scored on function, weeks to first print and all-in price. The front is the
non-dominated set among the designs that pass the gate. This is the **first front** (seeded from
`claude/desktop-lpbf-fast-track` at `e5b7b905` only). The sibling `claude/pareto-*` branches had not landed when it
was run, and the search sections below say what is still to come.

![The front](front.png)

## The answer so far

Prices are rounded to $500 here. Exact figures are in the CSVs.

1. **No design that passes the safety gate comes in under $35,000 all-in at expected prices.** The cheapest one on
   the front costs about $49,500 expected ($38,000 low, $61,500 high). It uses the used YLR-500-WC sold with no
   returns (L1g) on the Ø40 bed, with one person per assembly day, and takes 6.6 weeks. The lowest *low-end* price of
   any safe design is $36,500 (L1v3, a listing that hasn't been opened). The lean FT-1's own cut path to about
   $34,000 (`fast-track/lean/README.md`) relies on things this front doesn't assume: tax exemption, labor that isn't
   charged, CB 154's own extinguisher and O₂ monitor, and a lab PC. `design_space.md` lists those as held toggles.
2. **Nothing reaches the 3-week goal at expected durations.** The fastest designs take 4.9 weeks expected (3.6 low,
   8.3 high), with first coupons about **Jan 25**. They use L1 (the lean FT-1's used YLR-400-SM-EOS, sold with a
   30-day guarantee) on the Ø40 bed, with two people on each assembly day and the Ophir/MKS beam dump that is in
   stock. 38 of the 75 front points come in within 6 weeks.
3. **The knee** is L1 on the Ø40 bed, with the Thorlabs piston, the Ø40 hopper redrawn with the T3 hopper's 1.5 mm
   slit, the gantry braced (g4b), made parts from outside vendors, the Ophir dump, the Ø50.8 window and a crew of
   two. It costs **about $56,000 expected** ($44,500 low, $68,000 high), takes **4.9 weeks** (3.6 to 8.3) and has a
   function score of 0.78. It was still the knee in 85 % of 1,000 random weightings of the function score. The other
   15 % picked the same machine without the brace. See [`knee.md`](knee.md) for what moves it.
4. **Sub-size E8 bars (the T3 three-bar bed) give the best function, 0.82**, at about $66,500 to $67,000 expected
   and 5.5 weeks. They depend on one unsettled number: the T3 gas sheet's wall shear is 0.106 Pa (0.106 to 0.142 Pa,
   mesh not settled), against a 0.118 Pa powder-lift threshold. That is the first target for new CFD (the search
   section below).
5. **The assumed new 120 V YLR-300-AC breaks the time objective.** IPG quoted 10 to 12 weeks ARO for the 500 W, so a
   new 300 W puts first print at about **16 weeks**. The used 120 V YLR-300-AC (L1v2) costs about the same as L1, but
   it ships from abroad as-is, which makes it 7.9 weeks. Every laser on the front needs a two-pole 208 V circuit in
   CB 154. That circuit is an estimate ($500 to $5,500 and 3 to 15 working days); 1PA-3,5 may already be free
   (`day0/cb154-facility.md`), which would take it to $0.
6. **The commercial machines fail the strict safety gate** until the maker's interlock and gas data are seen. Even if
   they pass, they take 10.2 weeks and cost $61,000 (MX100) to $73,000 (MX120) expected.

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

Run: `python run_front.py` (about 25 s; it also runs `knee.py`). It needs the fast-track branch's
`desktop-lpbf/fast-track/` in the checkout, plus numpy, matplotlib and pandas.

## The objectives (details in `design_space.md`)

- **Safety, pass/fail.** These are the rules in `fast-track/control/README.md` §2–3 and `execution-plan.md`, applied
  per design: Class 4 enclosure and interlock chain, a laser whose interlock input is documented, inert gas with
  room and chamber O₂ monitoring, powder handling, and the electrical circuit. A design that needs an unconfirmed
  fact (L1v9's and L1p3's interlocks, the MX machines' data) fails the strict gate. It is kept as *pass if
  confirmed* in `pareto.csv`. The safety run's `gate.py` will replace these rules when it lands.
- **Function score, 0 to 1.** This is a weighted geometric mean of eight sub-scores. The coupon type has weight 0.30
  (sub-size E8 bars 1.0, smaller bars 0.5, density cubes 0.25). Process window, gas shear against the 0.118 Pa lift
  threshold, and layer quality (the hopper's dose by DEM) have 0.15 each. Frame first mode has 0.10. Gas sheet
  speed, fume clearance and O₂ have 0.05 each. A geometric mean means a near-zero sub-score sinks the design.
  `sensitivity.csv` resamples the weights.
- **Weeks to first print.** These are working weeks (5 working days each) from a Monday Dec 14 order to first
  coupons. Dec 24, 25 and 31, Jan 1 and Jan 18 are not counted. They come from the fast track's order network
  (`lean_cost.network()`) with each design's changes to it. Lead times come from `orders/mock_orders.py`, the
  card-or-PO rule ($3,201 of goods), and the BYU assembly and commissioning tasks of `cad/ft_progression.py`.
- **All-in price.** This is the lean FT-1's line list (`lean_cost.costs()`) with each design's parts added or
  removed. It covers parts with freight and 7.45 % Provo sales tax, made parts, argon and powder for commissioning and
  5 builds, consumables, 10 % contingency, CB 154 circuit work, a used-laser risk allowance, BYU shop time at $65/h
  and assembly labor at $30/h. The two rates are constants at the top of `evaluate.py`.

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

- **Done:** a full enumeration of the trade-off variables, 15,490 designs at about 1 ms each. The six toggles
  that only add or remove a known line (site safety items, powder handling, cylinder restraint, sample pump, control
  PC, monitoring) are held at the lean FT-1's choice. With them, the feasible space has 1.49 million designs.
- **To come in this run:** Sobol sampling plus NSGA-II (pymoo) over the full 1.49 million as a check on the
  enumeration. Multi-objective BO (SAASBO with qNEHVI) over the T3 gas flow and nozzle settings, with a few new
  OpenFOAM runs at its picks, to pin down the shear that decides T3 against Ø40. Folding in the siblings'
  `options.csv` every 30 minutes.

## Limits

- The safety gate is this branch's reading of the control README, not the safety run's `gate.py`.
- Approvals with no published timeline (UL 2011 field evaluation, the laser safety committee) keep the fast track's
  durations (`execution-plan.md` §4). If one runs long it moves every design by the same amount.
- Holidays are the five days above. A longer BYU winter closure would push every design's date back.
- The function score's weights are a judgment call; `sensitivity.csv` shows how much they matter.
- Lead times are listing or quote figures read Dec 9 to 11, not confirmed by the vendors.
