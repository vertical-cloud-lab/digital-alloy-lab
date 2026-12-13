# The design space and the evaluator

For [issue #394](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/394): the Pareto front of a desktop LPBF
that BYU only assembles. This file defines the variables, their levels, the constraints between them and the four
objectives, and logs every change to the space with its reason. The code is [`space.py`](space.py) (variables, levels,
constraints) and [`evaluate.py`](evaluate.py) (objectives); [`run_front.py`](run_front.py) enumerates and sorts.

**Status of every number.** Each level, line and sub-score carries one of: `quote` (a price or date read from a
vendor's page, cart or quote), `datasheet` (a maker's published figure), `simulation` (a model run in this repo:
OpenFOAM, CalculiX, DEM, the process window), or `estimate` (anything else, said so). The source column names the
file, the row and, where there is one, the URL. `pareto.csv.gz` and `bom/*.csv` carry them per design and per line.

## 1. How a design is built

A DIY design is the **lean FT-1** ([`fast-track/lean/`](../../fast-track/lean/README.md), variant 1: Ø40 bed,
Thorlabs piston, X-LSM150B recoater, used 400 W IPG, the stock NEMA 4X box, monitoring deferred, all made parts from
outside vendors) with each variable's level applied as a change: lines it removes, lines it adds (vendor, lead time,
price range, status, source), and the metrics the function score and the safety gate read. The baseline reproduces
the lean README to the dollar and the day: $40,307 / $48,359 / $56,411 and first coupons Tue Jan 19 to Mon Feb 15
(`python ftlib.py`).

A commercial machine is a level of `family`; its own price, lead time, coupon and conditions replace the DIY lines,
and the site's safety items (eyewear, Class D, room O₂ monitor, glove bag, argon) are added.

## 2. Variables and levels

| Variable | Levels | What a level changes | Status |
|---|---|---|---|
| `family` | `diy`, `mx100`, `mx120` | a DIY build, or a Mastrex MX100 / MX120 (120 V, 300 W; catalog prices $39,000 / $49,000) | catalog; lead time and safety features not published |
| `laser` | `L1` (used YLR-400-SM-EOS, OCO, 30-day guarantee), `L1b` (YLR-200-SM-EOS refurbished), `L1d` (second YLR-400, Houston), `L1g` (YLR-500-WC, no returns), `L1h` (YLR-400, no returns), `L1c` (YLR-500 air, $14,000), `L1p3` (PRC 500 W), `L1v1` (**new YLR-300-AC, 120 V**, by quote), `L1v2` (used YLR-300-AC, as-is, import), `L1v3` (used YLR-200-AC, listing unverified), `L1v9` (Raycus 350 W, 48 V) | the laser line (price, freight, vendor lead), the chiller (water-cooled only), the circuit (120 V 20 A, 208/240 V two-pole, 120 V 30 A), the process sub-score, the risk allowance | parts.csv reads (quote) + configurations.csv (simulation); L1v1's price and the lead times are estimates |
| `cooling` | `loop` (the building's chilled water through a loop of its own, $4,000–5,500 with the tie-in), `chiller` (TEYU CW-6000DN on its own 20 A circuit, $2,000–4,500; the fallback if Facilities says no) | a water-cooled laser's cooling line, a Facilities task (2/4/8 weeks, estimate) before first full power, and the chiller's circuit in the gate. Ignored for an air-cooled laser, which carries a CW-5000DI ($450–600) for the head and dump. Held at `loop` in the default run; `sensitivities.py` gives the fallback | #411's `cooling/README.md` (estimates) |
| `chamber` | `box` (stock 304 NEMA 4X, argon flow purge, 100–1000 ppm), `cube` (12 in. vacuum cube, pump-purge, < 100 ppm, after the box) | cube adds E2, E3, E5, L8, M1c and 13 cube pieces (Xometry or BYU shop), a pump circuit, and the FT-1V milestone | parts.csv (quote), Xometry (quote) |
| `bed` | `d40` (the lean FT-1), `d25` (Ø25 sleeve), `t3` (the 112 × 51 mm three-bar bed **first**), `d40_then_t3` (FT-1T3 as planned: Ø40 coupons, then bars) | the coupon type, the gas case, T3's 14 pieces and its lines (G1b, G2b, G3b, G10c, H4b, F1e, 8 cartridges), argon and powder | configurations.csv (simulation), Xometry (quote) |
| `t3_route` | `xometry` (lowest tier, $2,783, in hand by working day 13), `byu_shop` (29.5 / 63.7 / 97.3 h), `mix_cheap` (the outsourced-parts run's cheapest safe route per piece, $1,631-1,773, working day 17), `mix_fast` (its fastest, $3,925-4,271, working day 10-12), `na` | T3 pieces' price and date, or BYU shop hours | Xometry quotes; shop hours from FreeCAD CAM + PR 266 allowances; the outsourced-parts run's options.csv |
| `t3_gas` | `drawn` (the MK-27 nozzle with fix 2 at 86 L/min, the gas run's GCI numbers: 0.132 Pa on the bed, 0.140 at the side margins, 75 % of the bed at 2.5 m/s, 99 % fume), `recipe110` (the gas run's recipe: 128 × 5 mm slot with the deck as its floor, laser-cut stack, 110 L/min: 0.094 Pa, all of the bed at 2.5 m/s, all the fume; $279–477 and 2–4 h of drawing), `bo` (the SAASBO's best case `bo06-1`: 90.4 L/min, 5 mm slot, 7.92 mm collector opening, 4 screens; on its fine mesh 0.070-0.093 Pa over the two finest meshes, 91 % of the bars at 2.5 m/s, 94 % fume), `na` | the shear, sheet and fume sub-scores; argon per build (scaled by the flow); 1-3 h of drawing changes for `bo` | OpenFOAM: configurations results (drawn), this run's [`bo_t3gas/`](bo_t3gas/) (bo) |
| `d40_gas` | `drawn32` (MK-11 flat at 32.4 L/min: 93 % of the bed at 2.5 m/s, the rim at 0.119–0.124 Pa against the 0.118 Pa lift line), `recipe47` (the gas run's Ø40 recipe: 55 × 5 mm slot with the deck as its floor, 47.3 L/min: 0.095 Pa, all of the bed at 2.5 m/s, all the fume; +$35–152 over MK-11a), `na` (T3 beds) | the shear, sheet and fume sub-scores of the Ø40 and Ø25 beds; argon scaled by the flow. The drawn nozzle at 27 L/min puts none of the bed at 2.5 m/s on the gas run's meshes, so it isn't a level | the gas run's `options.csv` (OpenFOAM, GCI on the finest three meshes) |
| `piston` | `thorlabs` (KMTS50E/M, 44 N, one O-ring), `zaber_vsr20a` (X-VSR20A, 100 N) | the stage lines; Thorlabs adds 8–24 h of drawings and a ftctl backend; Zaber puts both stages on one purchase order | quote |
| `powder` | `slot3_as_drawn` (the Ø40 hopper before #413: 90 layers a stroke), `slit15` (the Ø40 hopper as re-cut in #413: 1.5 mm slit, 1.0 mm lips, 2.0 layers a stroke; now the drawing), `shutter` (M3s outlet shutter), `t3_hopper` (1.96 layers a stroke) | the layer sub-score; redraw hours | DEM (PR 355, #413, issue 388) for all but `shutter` (estimate) |
| `frame` | `g3` (as drawn, 43.1 Hz with the full head, bolted), `g4b` (braced, 55.4 Hz), `welded` (CH-03, 74.7 Hz, an upper bound), `portal` (CH-16: aluminum plate portal with the head's welded flange and the Wiegmann box, 89.2 Hz; 58.4 if both legs of every angle are joints), `portal_steel` (CH-18, 89.7 Hz; 55.4) | the frame sub-score; the frame's cost and hours | CalculiX (simulation); SendCutSend instant quotes for the portals' plates, the weld an estimate |
| `route` | `outside` (lean variant 1), `outside_rush` (OSH Cut Priority Rush), `byu_shop` (lean variant 2: 28.7–71.5 shop h), `byu_shop_rush` | made-parts price and in-hand days per state, BYU shop hours | OSH Cut, SendCutSend, Xometry, JLC quotes; shop hours estimate |
| `dump` | `eksma` (EKSMA 1 kW, out of stock), `ophir` (Ophir/MKS 5 kW BD5000W-BB-50, $2,744 read 2026-12-13, if in stock: the snapshot's "$3,162, In Stock" was its protective housing) | price and the S2 date | ophiropt.com, read 2026-12-13 |
| `window` | `d100` (as drawn), `d508` (Ø50.8, stack redrawn; Ø40 bed only) | L8b → L8, 4–8 h redraw | quote; redraw estimate |
| `crew` | `1`, `2` | assembly durations × 0.65 with two people (estimate), labor hours × 2 a day | estimate |
| `site` | `buy` (S3, S4), `cb154` (the room's own Class D and O₂ monitor) | removes S3, S4; adds two safety conditions | quote / condition |
| `handling` | `glove_bag`, `glovebox` (Cleatech, 10–20 working days), `cb154_glovebox` | the powder-handling line (holds FT-1's powder layers) | quote / condition |
| `cylinder` | `stand` (Justrite), `wall` (bracket and chain) | G10b or a $40–90 bracket | quote / estimate |
| `pump` | `yes` (G8), `no` | the sample pump; `no` adds a condition | quote / condition |
| `controls` | `rtc4_refurb_pc`, `rtc4_lab_pc` | C1, or a lab PC assumed free | quote / assumption |
| `monitoring` | `deferred`, `full` | the monitoring lines and pieces, 16–40 h | quote |

**Held in the default run** (`run_front.HELD`): `cooling=loop`, `site=buy`, `handling=glove_bag`, `cylinder=wall`, `pump=yes`,
`controls=rtc4_refurb_pc`, `monitoring=deferred`. Each other level of these either fails the strict safety gate
(it needs a confirmation that hasn't come), assumes something that isn't known (a free lab PC), or only adds cost
(monitoring, the glovebox, the stand). `python run_front.py --all-toggles` enumerates them too.

### Constraints (`space.feasible`)

1. A T3 bed needs a route for its pieces; a Ø40 or Ø25 bed has none.
2. `t3` uses the T3 hopper; the Ø40 beds use one of the Ø40 hopper levels.
3. The T3 bed keeps the X-VSR20A: Thorlabs' 44 N stage was checked only for the Ø40 rod (`struct.md`).
4. The T3 bed needs the Ø100 window.
5. The cube takes the Ø40 bed only: the X-LSM150B is 290 mm long and the cube is 289.6 mm inside.
6. Commercial machines carry no DIY levels.

## 3. The four objectives

### 3.1 Safety: pass / fail (never traded)

Until the safety run's `gate.py` lands, the rules are those of [`control/README.md`](../../fast-track/control/README.md)
§2–3 and [`day0/`](../../fast-track/day0/README.md), checked against the design's lines (`evaluate.RULES`):

| Rule | Requirement | Lines |
|---|---|---|
| L1-enclosure | Class 1 enclosure of the Class 4 beam: fiber to plate inside the box, window, beam tube, lid switch | the box, MK-10, S5 |
| L2-chain | two-channel safety relay with E-stop, lid, beam tube, key and two thermostats into the laser's two interlock loops; RTC /STOP through K3 | S1, S5, S6, C4 |
| L3-eyewear | eyewear for alignment and service | S2 |
| G1-chamber-o2 | trace O₂ (G5) and percent O₂ (G6); heaters start below 1 % O₂, lasing below 1000 ppm | G5, G6 |
| G2-room-o2 | a room O₂-deficiency monitor whose alarm relay holds K4 and closes the argon | S4 |
| G3-relief | box relief below +20 mbar, door hold-down | E6 |
| G4-exhaust | HEPA exhaust | G4 |
| G5-cylinder | the cylinder restrained | G10b or a wall bracket |
| P1-handling | powder loaded under argon | glove bag or glovebox |
| P2-classd | Class D extinguisher at the bench | S3 |
| E1-laser-circuit | the laser on a circuit rated for it | the circuit task |
| E2-branch | machine branch within 16 A continuous; the 600 W heater supply (the LRS-350 peaks at 15.3 A) | H2b |
| E3-hot | thermostats in the chain; heater bus behind K1/K2 | S6 |

A design **passes strictly** when nothing is missing and no condition is open. Conditions are safety functions that
rely on something not yet confirmed: CB 154's own extinguisher or O₂ monitor (EHS must confirm they reach the bench
and that the monitor's relay can hold K4), no sample pump (the analyzer's flow at +5 mbar must be shown), a laser
whose interlock input isn't documented (the PRC and 48 V units), and every commercial machine until its maker states
the enclosure class, interlocks and O₂ monitoring. `safety_pass_if_confirmed` in `pareto.csv.gz` shows the designs that
would pass once those come back. **`front.csv` uses the strict gate.**

### 3.2 Function score: does it print a real part

A weighted geometric mean, so that any sub-score near zero (a hopper that floods, gas that lifts powder) pulls the
whole score down:

F = Π sᵢ^wᵢ, with Σ wᵢ = 1

| Sub-score | Weight | Mapping | Source and status |
|---|---:|---|---|
| coupon | 0.30 | sub-size E8 bars 1.0; smaller bars 0.5; density cubes 0.25; tracks only 0.05. Sterling: "Sub-size ASTM E8 tensile bars if possible; smaller only if absolutely necessary" | the bed's coupon (estimate of value) |
| process | 0.15 | build rate / 13.65 cm³/h (the head's speed limit at the 76 µm spot) × a margin factor: 1.0 at ≥ 1.25 × 258 W, 0.9 at 258 W | configurations.csv `alsi10mg_build_rate_cm3_h` (Eagar–Tsai process window; simulation) |
| shear | 0.15 | peak shear on the bed / 0.118 Pa (the lift threshold's top): 1 at ≤ 80 %, 0 at ≥ 120 %, averaged over the mesh range (T3: 0.106–0.142 Pa, not settled) | OpenFOAM (simulation) |
| sheet | 0.05 | share of the bed at ≥ 2.5 m/s, 1 at ≥ 80 % | OpenFOAM (simulation) |
| fume | 0.05 | fume caught at the outlet: 0 at 80 %, 1 at 100 % | OpenFOAM (simulation) |
| layer | 0.15 | dose control: 0.10 for the Ø40 hopper before #413 (90 layers a stroke), 0.90 for the T3 hopper (1.96) and for the Ø40 hopper as re-cut in #413 (2.0), 0.75 with a shutter (estimate) | DEM, PR 355 and #413 (simulation) where simulated |
| frame | 0.10 | first mode with the full head, bolted: 0.5 at 40 Hz, 1 at 60 Hz | CalculiX (simulation) |
| o2 | 0.05 | 1.0 under 100 ppm, 0.9 at 100–1000 ppm | purge CFD / pump-purge |

**Sensitivity to the weights:** `run_front.sensitivity()` draws 1,000 weight vectors from a Dirichlet around the
defaults (concentration 20 × w) and the smaller bars' coupon value uniformly in 0.25–0.8, recomputes every design's
score, and reports how often each front design stays non-dominated and how often each is the knee
([`sensitivity.csv`](sensitivity.csv), `summary.json` `knee_shares`).

### 3.3 Weeks to first print

The fast track's own network: [`cad/ft_progression.py`](../../fast-track/cad/ft_progression.py)'s tasks (S1 optics
bench → S2 full power into the dump → FT-0 first tracks → FT-1 first coupons, and FT-1T3 / FT-1V after), with each
bought line held by its vendor's order through [`orders/mock_orders.py`](../../fast-track/orders/mock_orders.py)
(lead and transit in working days, card or purchase order at the $3,500 limit with tax and shipping, 10–14 working
days for a PO) and each state's made parts in hand on the day the route gives, as
[`lean/lean_cost.py`](../../fast-track/lean/lean_cost.py) `network()` does. Changes per design (`evaluate.task_patch`):

- the laser's circuit replaces the 208/240 V task: 0–10 working days for 120 V 20 A (CB 154's 1PA-12 if the MX120
  isn't coming, else a new circuit), 3–15 for 208/240 V (fast_track.py), 5–20 for 120 V 30 A; a water-cooled laser
  also needs a chiller circuit (0–10);
- `t3`: the T3 pieces, the wire-EDM bore and the 86 L/min argon gate the FT-0 → FT-1 upgrade; re-commissioning takes
  2–4 days and the first bars 3–6 (estimate: 4–6 h bar builds);
- `cube`: the cube is ordered on day 0;
- crew 2: every assembly task's duration × 0.65 (estimate);
- the glove bag or box holds FT-1's powder layers.

Weeks are **working weeks**: working days from Mon 2026-12-14 / 5, with Dec 24, 25, 31, Jan 1 and Jan 18 not counted
(lean_cost.py's holidays). Low = every task at its low duration; high = every task at its high duration; **expected =
every task at the middle of its range** (a forward pass of its own), which is the objective. Used lasers add a risk:
the expected value adds p × 2.5 weeks (execution-plan.md §4.3: "fails, no backup bought: +2–3 weeks"), the high end
the 2.5 weeks in full.

### 3.4 All-in price

lean_cost.py's lines, recomputed for each design (`evaluate.allin`): bought parts at listing prices with freight; made
parts (outside quotes); filament; argon (Ø40: lean_cost's; T3: 5 builds × 14.9–15.3 m³ at 86 L/min plus
commissioning); powder for 5 builds; hazmat freight; consumables; shipping allowances by vendor order; Utah sales tax
at 7.45 %; **BYU shop at $65/h** and **assembly and commissioning at $30/h** (`SHOP_RATE`, `LABOR_RATE` at the top of
evaluate.py); **CB 154 circuit work** (estimate, `INCLUDE_FACILITY`; lean_cost leaves it out); contingency 10 % on
everything but labor; and a **used-laser risk allowance**: p × the loss (the unit's price without returns, $400 with
them), with p = 0.02 new, 0.10 shown running, 0.15 with returns or a guarantee, 0.25 as-is, 0.35 unverified (estimate).

## 4. Change log

| UTC (Dec 12) | Change | Why |
|---|---|---|
| 07:00 | First space: 18 variables seeded from the lean FT-1, configurations.csv, parts.csv, Xometry quotes | the request's list of variables |
| 07:12 | Added a used-laser risk allowance to expected weeks and price | without it the front picked the no-returns (L1g) and unverified (L1v3) lasers for $1,000 less |
| 07:12 | Coupon ladder 1.0 / 0.5 / 0.25 (was 1.0 / 0.6 / 0.3) | "smaller only if absolutely necessary": smaller bars sit nearer cubes than E8 bars |
| 07:12 | Held the toggles at their cheapest strict-safe level in the default run | they either fail the strict gate, assume an unknown, or only add cost; costed one at a time instead |
- **07:25-07:35 UTC: the safety run's gate and the controls run's circuit plans (sibling check 1).**
  - The safety run's `gate.py` 1.2 replaced this branch's own rules (`gatelink.py`). Strict = unknowns fail closed;
    "if confirmed" = the unknowns as hoped.
  - The gate's approval tracks replaced the fast track's two approval tasks (LSO 5-15 wd, EHS 5-15 wd). They are
    timed at the gate's low / expected / high, and the expected run uses the gate's expected value, not the midpoint.
  - Three gate tasks were added: the OSHA test record before full power, the Class 1 measurement after it, and the
    field evaluation after FT-1's re-commission and before the first powder. Why: the gate says the field evaluation
    is of the assembled machine and comes before powder.
  - Two new variables. `circuits` (plans C / A / D, from the controls run's `EL-CIRC-*` and `EL-LASER-*` rows)
    replaced the old circuit estimate. `field_eval` (prebooked / after) comes from gate 1.2. Why: both sibling runs
    priced and timed them.
  - The price gained the gate's fixes, the gate baseline's PPE and powder items the lean FT-1 lacks, the field
    evaluation ($2,000 / $4,000 / $8,000, estimate) and the right-sized cabinet supplies (`EL-PSU-RIGHT`).
  - The knee now scales each objective over the whole front, not over the within-6-week points only. Why: with three
    near-identical points, a $460 difference counted as the full price range.
  - The front sort is vectorized (92,930 designs).

- **07:50-08:15 UTC: sibling check 2 (the siblings' own levels, gate 1.5, the commercial run's 38 machines).**
  - Bed-recoater `BR-Z-MTS50`: the Thorlabs MTS50 carries the T3 piston (33.5 N against a 25.6 N load, margin 1.31),
    so the rule that barred Thorlabs from T3 is gone.
  - Outsourced-parts: two new `t3_route` levels, `mix_cheap` (the cheapest vendor per piece, $1,631, about 24 days)
    and `mix_fast` (the fastest, $3,925, about 14 days), with BYU hand-finishing 3.3 h each.
  - Chamber `CH-03`: a new `frame` level `welded` (welded gantry, 74.7 Hz first mode), costed $451-2,385 with a
    welder's lead of 7-21 working days.
  - Process: the new 120 V YLR-300-AC (L1v1) at $12,000 / $16,000 / $23,000 and 55-75 working days (`LO-LAS-01`);
    150-250 W lasers capped at 9.05 cm³/h (`LO-LAS-03`). Why: the sibling runs priced or simulated each of these.
  - Commercial: the commercial run's 38 machines replace the two MX levels (`siblings.py`). Weeks come from its
    `time_to_first_print_weeks_lean_basis`, and Class 1 from its `class1` field. Only the Xact Metal XM200G states
    Class 1 on its spec sheet, so it is the one bought machine that passes the strict gate; the rest pass only if
    the maker's Class 1 report is read (the *if confirmed* front).
  - Gate 1.5 (safety `16588240`): the field evaluation is now 2 / 4 / 12 weeks after assembly (0.5 / 1.5 / 6 if
    booked during procurement) at $2,500 / $6,000 / $20,000; the BYU laser-safety review of a lab-built Class 1
    enclosure is its own track (`LSO_CUSTOM`, 1 / 3 / 8 weeks); and the exhaust run to the machine
    (`SAF-EXHAUST-RUN`, $300-2,000) is in every price.
  - `pareto.csv` became `pareto.csv.gz` (77 MB as plain text), the evaluation runs on 4 processes (about 4 minutes),
    and the README's answer is written by `answer.py` from the run, so it can't lag the CSVs.
- **08:22-08:35 UTC: sibling check 3 (gate 1.7; the BO's first batch).**
  - Gate 1.7 merged (safety `dac2b25f`, its 15 tests pass). Gate 1.6 fails closed: a change of enclosure type must
    restate every type-dependent field. The vacuum cube's encoding inherited the box's, so 3,456 cube designs per
    laser failed `LAS-00`. That was this branch's encoding, not the machine. `gatelink.gate_design` now restates the
    cube's walls (aluminum, about 22 mm, from the chamber notes) and keeps the box's scan cone, beam tube and camera
    port. It moves the lid's Omron D4NS-2CF to the cube's door: a design assumption, as in the box.
  - The commercial and controls runs' `options.csv` changed, and the front reads them live. Not folded:
    - The outsourced-parts run's FT-1 bundle ($4,885 for 43 pieces, in hand Jan 6) covers more pieces than the
      lean plan's variant 1 ($3,696, 35 pieces).
    - The process run's free-space isolator rows (`LO-ISO-*`) matter only if back reflection calls for one.
  - The T3 gas BO dropped `gap` (the nozzle's distance to the plate). Moving the nozzle's face loses the inlet,
    because the feed socket stays put in `gas_cases.build_t3`. Its two Sobol picks failed at the geometry step,
    after about 2 minutes each and before any mesh or solve.
- **08:45-08:55 UTC: the T3 gas setting becomes a variable (`t3_gas`).**
  - Levels:
    - `drawn`: the MK-27 nozzle at 86 L/min, scored as before, with peak shear 0.106-0.142 Pa by mesh.
    - `bo`: the best case so far of this run's SAASBO + qNEHVI (`bo_t3gas.py`), picked by the function score's own gas
      terms (shear 0.15, sheet 0.05, fume 0.05) among the cases whose peak shear, scaled to the fine mesh, stays under
      0.118 Pa with at least 80 % of the fume caught. Its peak shear is the coarse value times the drawn case's
      medium/coarse ratio (0.89) and fine/coarse ratio (1.16).
    - `na`: the Ø40 and Ø25 beds.
  - Argon (refills and commissioning) scales with the setting's flow. A setting that changes the slot, the collector
    opening or the screen count adds 1-3 h to update the MK-27 drawings before they are ordered.
  - Why: the BO's first four cases showed that the drawn nozzle at 70 L/min keeps the shear under the lift range's
    top (0.097 Pa scaled), where 86 L/min does not (0.143 Pa). It covers only 33 % of the bars at 2.5 m/s, against
    90 % at 86 L/min. On the function score's weights that trade wins, and it moved the T3 designs onto the front's
    high-function end.
- **09:03-09:10 UTC: sibling check 4 (gate 1.8).**
  - Gate 1.8 merged (safety `fc69da62`, its 16 tests pass). The safety run re-ran this branch's 132 distinct gate
    cases under 1.8 and got the same results as under 1.7. Its README asks that the cube be encoded as the chamber
    run's CH-07, because carrying FT-1's lid switch over to a front door would be a false pass. `gatelink.gate_design`
    now takes CH-07's enclosure and interlocks from `safety/out/sibling-chamber-gate.json`: the front door on knobs
    with the safety switch, the head on a bolted closed riser, 12.7 mm aluminum. This replaces the 08:30 restatement.
  - Not folded: the chamber run's CH-16 (a stock Wiegmann box with a bolted plate portal, 74 Hz, $5,641-9,405,
    4-21 days). It replaces box and frame together, and the chamber is not on the knee's critical path.
- **09:31-09:40 UTC: sibling check 5 (gate 1.9) and a fair score for the BO's gas cases.**
  - Gate 1.9 merged (safety `e4a70a13`, its 17 tests pass). The safety run re-ran this branch's 132 gate cases at
    `6069ad85` under 1.9: identical, with 72 strict passes and all 132 passing if confirmed. Bought machines here carry
    a generic 120 V 20 A cord-and-plug circuit, and the commercial run's all-in prices their real electrical work. So
    1.9's lockable-disconnect rule for hardwired circuits does not reach them.
  - The `bo` gas level now scores fume capture with the drawn case's fine-minus-coarse offset (+9.7 points, 86.1 %
    coarse against 95.8 % fine at 86 L/min). Why: the `drawn` level is scored on the fine mesh's 93 %, so the coarse
    BO cases were penalized about 10 points for the mesh alone. The BO's own constraint (fume >= 80 %) stays on the
    coarse value, the stricter of the two. Coverage at 2.5 m/s is not offset, because a share can't be scaled
    (the gas runs' note), so the BO cases' coverage is the coarse mesh's, which is lower than the fine mesh's.
- **09:45-09:50 UTC: the BO's sixth batch moves the `bo` gas level to `bo06-1`.**
  - The setting: 90.4 L/min, the slot 5 mm tall (drawn 4), the collector opening 7.92 mm (drawn 6), and 4 screens
    (drawn 3).
  - What it does on the coarse mesh, with the drawn 86 L/min nozzle in brackets: 86 % of the bars at 2.5 m/s, 3 mm
    up (90 %); peak shear 0.084 Pa coarse, 0.097 Pa scaled to the fine mesh (0.123 and 0.143); 86 % of the fume
    caught (86 %).
  - Effect on the front: the bar designs' gas sub-scores rise to about 1. The fastest bar design (Ø40 first, then
    T3) scores 0.90 at 6.2 weeks, against 0.83 with the 08:45 level.
  - No more BO batches after this one. The function score's gas terms are now near 1, so another pick can barely
    move the front. The CPU went to a medium-mesh check of `bo06-1` instead.
- **10:08-10:20 UTC: medium-mesh check of `bo06-1`; sibling check 6 (gate 1.10).**
  - `bo06-1` re-run on the medium mesh (823,048 cells, started from the coarse case's fields, 500 iterations,
    monitors flat). With the coarse values in brackets: peak shear over the bars 0.070 Pa (0.084), a medium/coarse
    ratio of 0.84 against the drawn case's 0.89; 0.092 Pa scaled to the fine mesh by the drawn case's fine/medium
    step (1.30), under the 0.118 Pa top of the lift range; 88.6 % of the fume caught (86.0 %). But 66.7 % of the
    bars at 2.5 m/s (85.7 %), with the mean speed 3 mm up 2.56 m/s (2.78). The drawn case's share rose with each
    refinement (90.5, 95.9, 100 %), so the 09:31 entry's reading, that a coarse share understates the fine one,
    does not hold for this case.
  - Change: the `bo` level takes the medium values where the chosen case has a medium re-run
    (`bo_t3gas/meshcheck.jsonl`): shear 0.070-0.092 Pa, 67 % of the bars at 2.5 m/s, and 88.6 % fume plus the drawn
    case's fine-minus-medium step (6.25 points), 94.9 %. The pick among the BO cases stays on the coarse mesh, since
    only this one was re-run. Why: score each level on the finest mesh this branch has for it.
  - Effect: the same 42 front points; the T3 designs' function falls by 0.006-0.007 (the best 0.956, the fastest
    bar design 0.897). Knee unchanged.
  - Gate 1.10 merged (safety `6a5774f5`, its 18 tests pass, 48 rules). Its new checks (whole powder names, argon
    for titanium, magnesium, zirconium and lithium, unique panel names, `inert_gas: "none"`) don't change this
    run's designs: 172,801 strict passes, as under 1.9.
  - Commercial (`1331d12e`): four more used machines (a 2013 Mlab cusing and a 2014 ProX 100 in Turkey, each by
    air and by ocean), 49 in all; none passes the strict gate.
  - Gas-cfd (`e4ece60d`): an even-slot T3 nozzle (128 x 5 mm on the deck, 100 L/min, 0.079-0.083 Pa, 69-82 % of
    the plate at 2.5 m/s, all the fume; about $310 and a week, laser-cut) and an even-exit check of the Ø40 (none of
    the plate at 2.5 m/s at 27 L/min, 90-92 % at 32.4 L/min). Not folded; see the README's Limits.
  - Started: a fine-mesh re-run of `bo06-1` (from the medium case's fields) to settle the coverage share.
- **10:41-10:57 UTC: fine-mesh check of `bo06-1`; sibling check 7 (gate 1.11); the used YLR-300-AC's lead.**
  - `bo06-1` re-run on the fine mesh (1,571,295 cells, started from the medium case's fields, 500 iterations,
    monitors flat). Over the three meshes (coarse, medium, fine): peak shear over the bars 0.084, 0.070, 0.093 Pa;
    fume caught 86.0, 88.6, 94.4 %; share of the bars at 2.5 m/s 85.7, 66.7, 90.7 %. The medium-based estimates
    held (0.092 Pa and 94.9 % against 0.093 Pa and 94.4 %); the share went down and back up. The plate's own peak,
    outside the bars, is 0.129 Pa on the fine mesh (0.098 and 0.116 Pa on the coarser two), over 0.118 Pa; the drawn
    nozzle's is 0.172 Pa on its fine mesh.
  - Change: the `bo` level takes the fine values (91 % of the bars, 94 % of the fume) with the shear as the range
    over the two finest meshes (0.070-0.093 Pa). Why: the finest mesh this branch has for the case. Effect: the bar
    designs' function rises by about 0.007 (the fastest bar design 0.904); same 42 front points, same knee.
  - Gate 1.11 merged (safety `888000b4`, its 19 tests pass). Strict passes unchanged at 172,801.
  - Process (`6c58f0b5`): its recommended laser is the used Seoul YLR-300-AC (`LO-LAS-02`, $4,266-4,883, 7-28 days
    to arrive, 12 expected), which is this space's L1v2. L1v2's transit now matches that lead (3-15 working days in
    place of 8-15). Effect: L1v2's first print moves from 8.4 to 7.9 weeks; L1 still dominates it.
  - Outsourced-parts (`5a63f2f2`): its FT-1 bundle is now $3,025 for 43 pieces with 28 BYU hours, the last in hand
    Jan 5. Not folded (the lean plan's 35-piece scope differs); see the README's Limits.
  - Chamber (`3657c765`), controls (`9636a605`), commercial (`8d4476d3`), gas-cfd (`c2c44ae9`): read; the controls
    and commercial tables are read live by the front run, and nothing else changed a level.
- **11:00-11:03 UTC: sibling check 8.** Commercial (`f4e750ca`: Mastrex's catalog re-read, prices unchanged),
  controls (`1942c304`: a one-channel E-stop module corrected, the process run's air-cooled head on one 48 V supply),
  outsourced-parts (`eabe9653`: JLCCNC quotes with drawings for nine more pieces) and process (`caa9f1d4`) moved.
  The front re-run at 11:03 is unchanged: the same 42 points, the same knee. The process run's new caveats (the
  Seoul laser has no plug and showed a "Fiber Interlock" error; the used head's input turret holds a focusing lens
  of unknown power) go in the README's Limits, not into a level: L1v2 is dominated either way, and the head is in
  every assembled design.
- **11:29-11:35 UTC: sibling check 9, the last.** Gate 1.13 merged (safety `9e82589b`, its 21 tests pass, 48 rules):
  1.12 credits a non-reactive powder only from a closed list of names, and 1.13 rates panels and windows with the
  EN 12254 beam-size factor. Commercial (`8765f8e0`): two more machines (Fusion X and a used AO A30), 51 in all,
  neither passing the strict gate. The others changed wording, checks and figures. The final run at 11:32: 316,851
  designs, 172,801 strict passes (unchanged), the same 42 front points and the same knee.
- **11:57-12:01 UTC: sibling check 10, the last.** Gate 1.14 merged (safety `f2639603`, its 22 tests pass, 48
  rules). The run at 12:00 is unchanged: 316,851 designs, 172,801 strict passes, the same 42 front points and knee.
- **19:00-19:30 UTC: the synthesis (PR 294 comment 7657753724).** Branch `claude/pareto-synthesis-20261212`.
  - The optimizer had stopped running on the fast-track branch: `lean_cost.py` refuses to run while `parts.csv` has
    FT-0 or FT-1 lines it doesn't place, and #408, #409 and #412 added 24. `ftlib.py` now places them in every
    assembled design, each on the build task that first needs it: the safety kit (S7-S28, S2 six pairs), the
    cabinet table (C6b; H2c is FT-0's shelf and goes with H2) and #409's bench and fixturing (B1-B10, read from its
    branch at `79ef30dc`, where B9 became four base plates). The dust vacuum (S20) is its own order, so McMaster's day-0 order stays on a card; the
    barrier (S9) is a Workday requisition.
  - The gate reads the kit from the bill (`gatelink.KIT_FIELDS`). SAF-SIGNS, SAF-RESP, SAF-FR, SAF-BOND and SAF-SAND
    are no longer added (the kit has them); SAF-BAGOUT is counted without its scoop. A bought machine gets the kit
    as one row.
  - OSH Cut is picked up in Spanish Fork on the ship day (Standard Dec 17, Priority Rush Dec 15): no transit.
  - The controls run's cabinet build (50 / 82 / 139 h, staged, two people at 6 h a day) is two tasks in the network,
    started when the cabinet's parts are in, with its hours as labor.
  - New variables `cooling` (#411) and `d40_gas` (the gas run's mesh-checked numbers); `t3_gas` gains the gas run's
    recipe and the drawn nozzle's GCI numbers; `frame` gains the chamber run's portals; `slit15` is the drawing.
