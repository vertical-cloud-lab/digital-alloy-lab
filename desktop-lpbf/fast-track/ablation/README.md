# FT-1 ablation study: which parts and features earn their place (issue 558)

Question ([issue 558](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/558)): FT-1's full bill of materials
has 446 unique parts, 1,943 pieces (2,236 with spares) and 493 screws, and a `now` cost of $34,746. Is it
over-engineered? Each candidate was removed one at a time, plus factorials where parts interact and a Morris/Sobol
screening, using the lab's simulation suite on ORC. The result is a lean FT-1 that keeps every metric inside its limit.

Every number below carries a label. **Simulated** means a physics code ran (OpenFOAM, CalculiX, DEM, the back-reflection
tracer). **Model** means an engineering or statistical model built on simulated inputs (the reliability Monte Carlo,
Eagar–Tsai calibrated to laserbeamFoam, `ftctl`'s simulator, the system model). **Estimate** means a judgment or a
price read (costs, assembly hours, some limits). Safety items the LSO or EHS require (interlocks, the Class 1 enclosure,
the room O₂ monitor, the Class D extinguisher, relief, HEPA, PPE and lockout) were not ablated.

## The answer

1. **Not by much.** FT-1 is lean where the process depends on it. The removals with real `now` savings that touch the
   process (the bed heater, the cover slides, the hopper vibrator, the door vent, a smaller window) each break a limit. The lean FT-1 saves **$1,235 of the `now` hardware (3.6 %)**, 61 unique parts
   (14 %) and 155 pieces (8 %). The larger saving is **$12,124 of the `later` plan (49 %)**.

   | | FT-1 as drawn | Lean FT-1 |
   |---|---:|---:|
   | Unique parts | 446 | 385 |
   | Pieces (with spares) | 1,943 (2,236) | 1,788 (2,065) |
   | `now` hardware | $34,001 | $32,766 |
   | `now` with tax and shipping | $34,951 (the issue's $34,746 predates the scan-controller line) | about $33,700 |
   | `later` hardware | $24,946 | $12,822 |
   | Assembly and commissioning (estimate) | 134 h | 90 h |

2. **What can go.** For the `now` build:
   - the new maple bench ($769), if an existing lab bench can be anchored and passes a tap test;
   - 8 of the 10 80/20 45° supports ($218), the base frame's eight; the two front knee braces stay;
   - the exhaust check valve and its two fittings ($183), once the door seam passes a leak test. With a 30 µm gap
     along the whole seam and −2 mbar of exhaust suction, the bed would reach about 1,800 ppm O₂ at a 2 L/min hold
     (model). `ftctl` only needs the box's back-pressure for the deferred recirculation loop, so the valve comes back
     with the loop;
   - the Macor thermal break under the bed, with plain aluminum standoffs instead ($57). The fiberglass rope stays,
     because it is the plate-edge powder wiper;
   - half the screws on low-load joints: cabinet, monitoring, safety chain and beam dump (60 pieces, $20).

   Five items should stay off the `later` plan, because no supervisor decision would use them or they are deferred
   already:
   - acoustic emission and the PicoScope ($4,068);
   - the melt-pool photodiode ($3,228);
   - the chilled-water loop ($3,472; the chiller bought now stays);
   - the sample pump ($791);
   - the exhaust percent-O₂ transmitter ($554).

3. **What must stay**, because each breaks a limit when it goes:

   | Part | What happens without it | Label |
   |---|---|---|
   | Door-top vent ($104) | The purge to 100 ppm goes from 4.9 to 42 min, and the argon a purge from 99 to 847 L. On the T3 box, 1000 ppm takes 27 min against 2.5 | simulated |
   | Hopper vibrator | The hopper arches and stops: 35 → 0 mg/mm/s | simulated |
   | Silicone cord blade | A steel blade gives 20 % holes against 9 %, and 41 % coverage against 50 %. On issue 501's calibrated powder its first layer covers 4 % against 34 %, and it is still behind at layer 6 (holes 8 % against 5 %) | simulated |
   | Cover slides | −4.4 points of availability, and 0.6 W more into the fiber core | model |
   | Ø100 window | The T3 scan cone needs 72–95 mm, so a Ø50.8 window clips it | model |
   | Bed heater ($1,314, the largest single saving on offer) | Holding a cold plate steady stretches a T3 build from 9.6 to 16.3 h (model). The fusion margin shrinks: laserbeamFoam puts Tang at 0.97 against 0.82 mid-track, and at 1.23 against 0.70 where each track starts (simulated) | model, simulated |
   | Front two knee braces | The first head-to-bed mode drops from 33 to 24 Hz, and the spot error goes from 47 to 79 µm | model |

   Six more pass the metrics but are kept on judgment. Each removes a function no metric covers, or doesn't pay:
   - the **rotameter**, the only argon flow reading. `ftctl` never reads it, but the operator sets the purge and
     cross-flow with it;
   - two of the **three solenoids**. `ftctl` uses them to vent only below a 60 °C plate and to keep the trace cell
     isolated above 1.5 % O₂;
   - the **fender washers**, which clamp the M6 screws over the cabinet's 11.1 mm foot holes;
   - the **diffuser**: without it each purge takes twice the argon, about $141 over 100 purges, against $35 saved;
   - the **layer camera**, kept in the `later` plan: without it, lost builds go up 3.2 a year (model). Together with the
     other removals, that crosses the lost-builds limit;
   - the **recoater stage's thermocouple**: `ftctl` logs it but never acts on it. It should get a trip (point 4), not
     go.

4. **Where FT-1 is under-engineered** (this matters more than the savings):
   - **Back reflection into the fiber** (model): as drawn, the worst case puts **4.1 W into the fiber core**, against
     a fiber-fuse threshold of about 1 W. The source is the melt pool at 400 W on the T3 plate, with `ftctl`'s keep-out
     and hatch rules on. The **1° head tilt** FT-1 lacks brings this to 1.1 W, still just over 1 W. A **2° wedge on the
     window** as well brings it to **0.89 W**. Add both, the right way round: a tilt the wrong way puts 10.3 W into the
     core, and a wedge the wrong way 4.3 W. `ftctl`'s hatch rule is what keeps this low: with any scan direction allowed,
     the core could take 29 W as drawn. Also confirm with IPG that the used laser has back-reflection protection (README
     risk 1).
   - **The Ø100 window and the T3 plate** (model): at the low end of the scan head's k (0.58), the T3 scan cone needs
     94.6 mm at the window's lower face, against 90 mm of clear aperture. At k of 0.72–0.86 it clears.
   - **The floor** (model): on an ISO office floor, the as-drawn frame's 3σ head-to-bed spot error is 47 µm. That is
     over half the 76 µm spot (38 µm). On a VC-A lab slab it is 5.9 µm. Site the machine on a slab, or measure the floor.
     Meeting the 60 Hz rule would buy only 12 µm on an office floor, so the rule itself can go; the floor matters more.
   - **The recoater stage in still air** (simulated): with the box fan off, the stage sits at 64–67 °C even as drawn,
     over its 50 °C rating. The fan is load-bearing. The stage thermocouple is logged but never compared: give it a
     trip at 50 °C rather than removing it.

5. **The piece count is joining hardware, not features.** 1,502 of the 1,943 pieces (77 %) are screws, ferrules,
   T-nuts, washers, terminals, ties, brackets and nuts, and they cost about $2,300. Halving the low-load ones saves 60
   pieces. A welded scan-head frame (F2) would remove 95 pieces and 12 unique parts and cut the spot error threefold,
   but it costs $647 more. It is a candidate for FT-2, not a removal.

![What each ablation saves, and how much of its limit it uses](figures/savings-vs-margin.png)

## Ablation table

<!-- tables:ablation -->
Savings and assembly hours are estimates (cost model on `bom-full.csv` and `plan-rows.csv`). The metric is the one whose headroom the ablation uses most, as drawn → ablated, the system model's median with the stream's label. Verdicts: **remove** = in the lean FT-1; **keep** = breaks a limit alone; **keep** with a reason = inside every limit alone, but it removes a function no metric covers, its extra argon outweighs its saving, or the shared availability and lost-build limits were spent on better savings first; **not a removal** = a trade, rule, operating change or capability.

| ID | Ablation | Saves `now` | Saves `later` | Unique | Pieces | Assembly h | Worst metric: as drawn → ablated (limit) | Label | Verdict |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| G1 | No door-top purge vent | $104 | $0 | 1 | 2 | 0.9 | Purge, box to 100 ppm: 296 s → 2,540 s (≤ 900 s) | simulated | keep |
| G2 | Bare inlet port instead of the sintered diffuser | $35 | $0 | 1 | 1 | 0.1 | Purge, box to 100 ppm: 296 s → 602 s (≤ 900 s) | simulated | keep: its extra argon ($141 over 100 purges) outweighs the $35 it saves |
| G3 | No exhaust check valve | $183 | $0 | 3 | 3 | 0.9 | Availability: 58.6% → 58.4% (≥ 56.6%) | model | remove, after a leak test: with a 30 µm gap along the whole door seam and −2 mbar of exhaust suction, the bed would reach about 1,800 ppm O₂ at a 2 L/min hold, over the 1,000 ppm start (model) |
| G4 | No argon rotameter | $181 | $0 | 1 | 1 | 1.2 | Lost builds: 61.0 /yr → 62.5 /yr (≤ 67.1 /yr) | model | keep: keep for a function the metrics miss: the rotameter is the only argon flow reading (G1b is a pressure regulator): it is how the purge and cross-flow are set, even though ftctl never reads it; passes the metrics alone |
| G5 | Manual vent and purge-stage valves | $98 | $0 | −1 | 0 | 1.0 | Availability: 58.6% → 58.6% (≥ 56.6%) | model | keep: keep for a function the metrics miss: the solenoids let ftctl vent only below a 60 C plate (hot condensate meets air slowly) and keep the trace cell isolated above 1.5 % O2; manual valves hand both to the operator; passes the metrics alone |
| G6 | Never add the recirculation loop (deferred item) | $0 | $0 | 0 | 0 | 0.0 | no modeled effect |  | not a removal: saves nothing (a rule or operating change) |
| Gq | Purge at 10 L/min instead of 20 L/min | $0 | $0 | 0 | 0 | 0.0 | Purge, box to 100 ppm: 296 s → 465 s (≤ 900 s) | simulated | not a removal: saves nothing (a rule or operating change) |
| H1 | No bed heater (plate at room temperature) | $1,314 | $0 | 10 | 24 | 9.5 | T3 build: 9.62 h → 16.3 h (≤ 12.0 h) | model | keep |
| H2 | No Macor thermal break under the heated bed | $57 | $0 | 0 | −8 | 0.0 | Recoater stage, max: 39.0 °C → 43.7 °C (≤ 50.0 °C) | simulated | remove |
| H3 | Keep the chiller; never build the chilled-water loop (deferred item) | $0 | $3,472 | 33 | 46 | 10.0 | Availability: 58.6% → 58.6% (≥ 56.6%) | model | remove |
| O1 | No cover slides | $245 | $0 | 1 | 2 | 0.8 | Power into the fiber core: 4.10 W → 4.69 W (≤ 4.10 W) | model | keep |
| O3 | Ø50.8 mm window instead of Ø100 mm | $800 | $0 | 0 | 0 | 0.0 | Window margin, T3 cone: −4.63 mm → −44.0 mm (≥ −4.63 mm) | model | keep |
| S1 | No 45° base-frame supports (the front two knee braces stay) | $218 | $0 | 0 | 8 | 0.3 | Spot error, 3σ, office floor: 47.0 µm → 34.0 µm (better; no credit taken in the lean set) | model | remove |
| S2 | No foot plates and fender washers | $3 | $0 | 2 | 18 | 0.1 | Spot error, 3σ, office floor: 47.0 µm → 52.3 µm (≤ 55.0 µm) | model | keep: keep for a function the metrics miss: the fender washers are what clamps the M6 screws over the cabinet's 11.1 mm foot holes; without them the heads pull through; passes the metrics alone |
| S4 | Drop the 60 Hz rule | $0 | $0 | 0 | 0 | 0.0 | no modeled effect |  | not a removal: saves nothing (a rule or operating change) |
| S6 | An existing lab bench instead of the new maple bench | $769 | $0 | 1 | 1 | 1.0 | Spot error, 3σ, office floor: 47.0 µm → 31.9 µm (better; no credit taken in the lean set) | model | remove |
| F1 | Half the screws on low-load joints | $8 | $12 | 0 | 60 | 0.6 | Availability: 58.6% → 58.6% (≥ 56.6%) | model | remove |
| F2 | Welded steel scan-head frame instead of 80/20 | −$647 | $0 | 12 | 95 | 1.9 | Availability: 58.6% → 58.4% (≥ 56.6%) | model | not a removal: costs more than it saves (a trade) |
| M1 | No layer camera and lights (deferred item) | $0 | $1,620 | 7 | 10 | 9.1 | Lost builds: 61.0 /yr → 64.2 /yr (≤ 67.1 /yr) | model | keep: with the rest it breaks the limit on lost builds |
| M2 | No melt-pool photodiode and its optics (deferred item) | $0 | $3,228 | 17 | 36 | 17.9 | no modeled effect |  | remove |
| M3 | No acoustic-emission sensor and PicoScope (deferred item) | $0 | $4,068 | 5 | 7 | 10.0 | Availability: 58.6% → 58.6% (≥ 56.6%) | model | remove |
| M4 | No exhaust percent-O2 transmitter (deferred item) | $0 | $554 | 1 | 1 | 1.3 | Lost builds: 61.0 /yr → 61.3 /yr (≤ 67.1 /yr) | model | remove |
| M5 | Only the thermocouples that drive a decision: drop the stage thermocouple | $0 | $84 | 0 | 3 | 1.0 | Availability: 58.6% → 58.6% (≥ 56.6%) | model | keep: keep for a function the metrics miss: the structure stream's H2 run puts the recoater stage at 64-67 C in still air, over its 50 C rating: give the stage thermocouple a trip instead of removing it; passes the metrics alone |
| M6 | No sample pump for the trace analyzer (deferred item) | $0 | $791 | 1 | 1 | 1.7 | Availability: 58.6% → 58.5% (≥ 56.6%) | model | remove |
| C1 | Trim unused I/O modules | $0 | $0 | 0 | 0 | 0.0 | Availability: 58.6% → 58.5% (≥ 56.6%) | model | not a removal: saves nothing (a rule or operating change) |
| B1 | T3 bed only (skip the Ø40 bed) | $141 | $0 | 2 | 7 | 5.2 | Availability: 58.6% → 58.4% (≥ 56.6%) | model | not a removal: a capability: dropping the Ø40 bed leaves only T3 (4.5x the powder a layer) for first coupons and commissioning |
| R1 | No hopper vibration motor | $230 | $0 | 5 | 6 | 1.7 | Lost builds: 61.0 /yr → 164 /yr (≤ 67.1 /yr) | model | keep |
| R2 | Rigid steel blade instead of the silicone cord | −$13 | $0 | 0 | −1 | -0.1 | Holes in the layer: 9.00% → 20.0% (≤ 14.0%) | simulated | keep |
<!-- /tables:ablation -->

The seven safety items (X1–X7, in [`candidates.csv`](candidates.csv)) were not ablated. Five more are additions FT-1
doesn't have:
- **The 1° head tilt (O2): add it.** Power into the fiber core goes from 4.1 to 1.1 W and into the cladding from 16 to
  8 W (model), and availability rises 0.5 points (model).
- **A 2° wedge on the window (O5): add it with the tilt.** Alone it acts like a 0.5° tilt (1.4 W into the core). With
  the tilt the core gets 0.89 W and the cladding 7.3 W, the only cells of the factorial under 1 W (model). The wedge
  was traced in the optics factorial but not run through the system model.
- **Two-sided recoat (R3): don't add it.** It saves 1.5 s a recoat, but the plate's heat paces the layers, so a T3 build
  gets 0.03–0.15 h shorter (model). Its layers are worse: 45 % coverage and 12 % holes (simulated). On issue 501's
  calibrated powder its third and fifth layers cover 33 and 41 % against the cord's 36 and 45 % (simulated; the run
  reached 5 of 6 layers).
- **A doser line (R4): no gain.** Its layers are the same as the hopper's (simulated).
- **A return ring (O4): optional.** It leaves the fiber numbers unchanged, but cuts the stray return on the
  collimator housing from 58 W to 8.5 W at the worst melt-pool point (model). It clips under 0.15 W of the forward beam
  if its bore is within 1.5 mm of center.

## The lean FT-1

<!-- tables:lean -->
| | FT-1 as drawn | Lean FT-1 | Change | Label |
|---|---:|---:|---:|---|
| Unique parts | 446 | 385 | −61 | count from `bom-full.csv` |
| Pieces | 1,943 | 1,788 | −155 | count |
| Pieces with spares | 2,236 | 2,065 | −171 | count |
| `now` hardware | $34,001 | $32,766 | −$1,235 | estimate (plan rows) |
| `now` with tax and shipping | $34,951 | about $33,697 | | estimate |
| `later` hardware | $24,946 | $12,822 | −$12,124 | estimate |
| Assembly and commissioning hours | 134 | 90 | −44 | estimate |

The ablations in it: S6, S1, G3, F1, H2, M3, H3, M2, M4, M6.

**Its metrics** (system model, median and 90th percentile over the labels' uncertainty):

| Metric | As drawn | Lean FT-1, median (90th percentile) | Limit | Label | Limit from |
|---|---:|---:|---:|---|---|
| Purge, box to 100 ppm | 296 s | 296 s (296 s) | ≤ 900 s | simulated | README risk 3, 'soap-test the seals if > 15 min' |
| Argon a purge | 98.6 L | 98.6 L (98.6 L) |  | simulated | reported only |
| O₂ floor at the bed | 2.69 ppm | 33.9 ppm (42.7 ppm) | ≤ 1,000 ppm | model | ftctl o2_start_ppm |
| Layer coverage | 50.0% | 50.0% (50.0%) | ≥ 45.0% | simulated | assumed: within 5 points of the as-drawn silicone blade |
| Holes in the layer | 9.00% | 9.00% (9.00%) | ≤ 14.0% | simulated | assumed: within 5 points of the as-drawn silicone blade |
| Hopper discharge | 35.0 mg/mm/s | 35.0 mg/mm/s (35.0 mg/mm/s) | ≥ 2.30 mg/mm/s | simulated | estimate: a 2x dose of a 30 µm Ø40 layer at 1.35 g/cm3 is 2.3 mg per mm of slit, given in about 1 s |
| Spot error, 3σ, office floor | 47.0 µm | 47.0 µm (47.0 µm) | ≤ 55.0 µm | model | half the 110 µm spot (half the 76 µm spot, 38 µm, is already exceeded as drawn on this floor) |
| In-build curl | 14.3 µm | 14.3 µm (14.3 µm) | ≤ 30.0 µm | simulated | one 30 µm layer, the recoater's clearance |
| Plate bow after release | 666 µm | 666 µm (666 µm) |  | simulated | reported only |
| T3 build | 9.62 h | 9.62 h (9.62 h) | ≤ 12.0 h | model | assumed: a quarter longer than as drawn |
| Availability | 58.6% | 57.8% (57.9%) | ≥ 56.6% | model | assumed: 2 points below as drawn |
| Lost builds | 61.0 /yr | 63.3 /yr (63.6 /yr) | ≤ 67.1 /yr | model | assumed: 10 % above as drawn |
| Recoater stage, max | 39.0 °C | 43.7 °C (44.2 °C) | ≤ 50.0 °C | simulated | the X-LSM stage's 50 °C rating |
| Tang at the FT-1 point | 0.81 | 0.81 (0.81) | ≤ 1.00 | model | Tang ≤ 1, no lack of fusion |
| Power into the fiber core | 4.10 W | 4.10 W (4.10 W) | ≤ 4.10 W (absolute: 1.00 W, exceeded as drawn) | model | no worse than as drawn, because as drawn already exceeds the 1 W fiber-fuse threshold (see the under-engineered list) |
| Power into the cladding | 16.1 W | 16.1 W (16.1 W) |  | model | reported only |
| Window margin, T3 cone | −4.63 mm | −4.63 mm (−4.63 mm) | ≥ −4.63 mm (absolute: 0.000 mm, exceeded as drawn) | model | no worse than as drawn; as drawn the Ø100 window (90 mm clear) is 4.6 mm short at k 0.58 and clears at k 0.72-0.86 |
<!-- /tables:lean -->

**If the door seam fails its leak test,** the check valve stays (G3). The lean FT-1 then has 388 unique parts and
1,791 pieces, and saves $1,052 of the `now` hardware (estimate).

**How it was picked** ([`model/system_model.py`](model/system_model.py) `lean`):
1. Every candidate goes through the system model alone, then the set is grown one ablation at a time, keeping each one
   only if every judged metric stays inside its limit with at least 90 % probability over the labels' uncertainty.
2. Only removals that save money are taken. The welded frame cuts pieces but costs more, so it is a trade. The Ø40 bed
   is a capability, the plan's call.
3. A removal whose extra argon over 100 purges outweighs its saving is not taken: argon is $130 for 9.4 m³, from
   [`../lean/prices.csv`](../lean/prices.csv).
4. Candidates are tried by `now` saving per unit of headroom used alone, then the deferred items by `later` saving.
   Everything rejected is tried once more, because a factorial interaction can let a pair pass where one alone fails.
5. Removals that pass the metrics but take out a function no metric covers are kept by judgment. The four are listed
   in the answer, and `FUNCTION` in the script holds each reason.

**Sensitivity to the assumed reliability limits** (model). The lean set is the same with a 1-point availability limit
and 5 % more lost builds. At 4 points and 20 %, or with no reliability limit at all, it adds only the layer camera
(M1, $1,620 `later`). Runs: [`results/screening/lean_avail1.json`](results/screening/lean_avail1.json) and
[`lean_avail4.json`](results/screening/lean_avail4.json).

## Over- and under-engineered

**Over-engineered: remove, or keep off the `later` plan.**
- **Monitoring with no decision behind it** (all `later`): acoustic emission and PicoScope (M3), the photodiode (M2),
  the exhaust percent-O₂ transmitter (M4) and the sample pump (M6). Together they are $8,641.
- **The chilled-water loop** (H3, `later`, $3,472): the chiller bought now stays.
- **The maple bench** (S6, $769): a 1 in. particleboard bench gave 32 µm of spot error against 47 µm (model). The modes
  it lowers move head and bed together, so verify with a tap test before relying on it.
- **8 of the 10 45° supports** (S1, $218): without the base frame's eight, the spot error falls from 47 to 34 µm
  (model), as the repo's fixturing study found.
- **The exhaust check valve** (G3, $183), once the door seam passes a leak test: with a 30 µm × 20 mm seal defect,
  −2 mbar of exhaust suction and a 2 L/min hold, the O₂ at the bed stays at 34 ppm, against the 1000 ppm start
  (model). A 30 µm gap along the whole seam would let it reach about 1,800 ppm.
- **The Macor thermal break** (H2, $57): with aluminum standoffs and the fan on, the recoater stage reaches 43.7 °C,
  against its 50 °C rating (simulated), and the heater draws 8 W more.
- **Half the screws on low-load joints** (F1: 60 pieces).
- **The 60 Hz rule** (S4): FT-1 is at 33 Hz as drawn. Meeting the rule buys 12 µm on an office floor and 1.5 µm on a
  VC-A floor (model).

**Right-sized: keep.** The door vent, the diffuser, the hopper vibrator, the cord blade, the cover slides, the Ø100
window, the bed heater, the front two knee braces, the rotameter, the solenoids, the fender washers and the layer camera
(see the answer). The I/O is already lean: 12 of 73 channels are unused, but each sits on a board that is needed anyway,
and all 10 relays and all 8 output modules are in use (C1, model). `ftctl` reads neither flowmeter, and every
thermocouple except the stage's feeds a decision (M5, model).

**Safety (X1–X7): checked for redundancy beyond the requirement, and none found** (estimate, from the BOM rows and
the M5 fault injection):
- The interlock chain's two door switches and two safety contactors are the dual-channel layout the G9SE-201 safety
  relay is built for, not spares.
- The room O₂ monitor is the only room-level reading; the trace analyzer reads the box.
- The relief valve is the box's only over-pressure path if the exhaust line is blocked, with or without the check valve.
- With a thermocouple removed (M5, model), the CN708 limit controller catches a hot plate at 241 °C (the software limit
  is 225 °C), and the 75 °C bimetal switches catch the window and the beam tube. They are the second layer, not a spare.

**Under-engineered: add or change.**
- **Add the 1° head tilt** (O2) **and a 2° wedge on the window** (O5): fiber core power 4.1 → 0.89 W (model); the
  tilt alone gives 1.1 W. Confirm the laser's back-reflection protection.
- **Check the T3 scan cone against the window's clear aperture** at the scan head's real k. Below k = 0.72, use a window
  with at least 95 mm of clear aperture or trim the T3 field.
- **Site the machine on a slab, or measure the floor** before relying on the 76 µm spot: 47 µm of 3σ error on an office
  floor against 5.9 µm on VC-A (model).
- **Treat the box fan as load-bearing:** the recoater stage reaches 64–67 °C in still air (simulated). Give the stage
  thermocouple a trip at 50 °C.
- **Every number with an `assumed` limit in the metric table needs a requirement:** layer coverage and holes,
  availability, lost builds, and build hours.

## Recommended changes to `parts.csv` and the CAD (listed, not applied)

The row-by-row list, with each `bom-full.csv` row, today's quantity and the proposed one, is
[`results/recommended_changes.csv`](results/recommended_changes.csv).

| `parts.csv` | Change | Frees | Why |
|---|---|---:|---|
| B1 | Drop the maple workbench, if an existing lab bench can be anchored and passes a tap test (head-to-bed mode at or above 33 Hz) | $769 `now` | S6 |
| B10 / E4 | 30-2565 supports 10 → 2: drop B10's eight base braces and keep E4's two front knee braces | $218 `now` | S1 |
| G3b, G4 | Once the door seam passes a leak test, drop the exhaust check valve (B0300) and the reducer and connector that join it (B0273, B0268); the line may need one coupling instead. Put it back if the recirculation loop is built | $183 `now` | G3 |
| H4 | Macor rod (MK-03s, MK-24s standoffs) → 8 aluminum standoffs; keep the fiberglass rope wiper | $57 `now` | H2 |
| C6, C6b, S5, L9, MK-20/21/22/31, MON5, H2b | Two screws instead of four (and their washers and nuts) on low-load joints | 60 pieces, $20 | F1 |
| MON5, MON8, MON8b | Acoustic emission and PicoScope: off the `later` plan | $4,068 `later` | M3 |
| MON1, MON1b, MON2, MON4, MK-19 | Melt-pool photodiode and its optics: off the `later` plan | $3,228 `later` | M2 |
| L10w | Chilled-water loop: off the `later` plan; the TEYU chiller stays | $3,472 `later` | H3 |
| G6 | Exhaust percent-O₂ transmitter: off the `later` plan | $554 `later` | M4 |
| G8 | Sample pump: off the `later` plan unless the box can't push the sample | $791 `later` | M6 |
| (new) | **Add** a 1° tilt shim under the scan head, tilted the way issue 451's tracer has it (+1°) | about $50 (estimate) | O2 |
| (window row, B0095) | **Change** the plane Ø100 window to one with a 2° wedge, thick edge toward +y | to quote | O5 |

**CAD:**
- Base frame: delete the eight base 30-2565 supports (B10); keep the two front knee braces.
- Exhaust: delete the check valve after the HEPA (G3b).
- Bed: the MK-03s and MK-24s standoffs become aluminum; the wiper grooves and rope are unchanged.
- Scan-head mount: add the 1° tilt shim.
- Window: a 2° wedge, thick edge toward +y; the cell's seat takes the thicker edge.
- Cabinet, monitoring brackets and beam-dump mounts: two-screw patterns where four are drawn on non-structural joints.

**Control (`ftctl`):**
- Add a `STAGE_HOT` trip on `stage_C` at 50 °C.
- Leave `BOX_P_OK` on the loop only, as it is today.

## How it was done

**Candidates** ([`candidates.csv`](candidates.csv), [`model/ablations.py`](model/ablations.py)) were listed by subsystem:
28 to judge, 5 additions FT-1 lacks, and 7 safety items not ablated. Each candidate names its `bom-full.csv` rows and
the share removed. [`design.md`](design.md) has the design: one-at-a-time removals, factorials where parts interact,
and screening over all of them. Two items from the request have no candidate of their own. The gantry is covered by the
60 Hz rule (S4) and the welded frame (F2). The hinge and lid come with the NEMA box (B0093, concealed hinges and a
quarter-turn latch), which is both the Class 1 enclosure and the argon box (X2), so there is nothing separate to remove.

**The streams** (each folder has its scripts in `sims/<stream>/` and its results in `results/<stream>/`):

| Stream | What ran | ORC jobs | Labels |
|---|---|---|---|
| Gas | OpenFOAM v2506 `rhoReactingBuoyantFoam` purge of the Ø40 box: full 2³ factorial of door vent × diffuser × flow, a medium-mesh and Courant checks, the baseline within 1 % and 3 % of issue 503's LES (to 1000 and 100 ppm), results.md's wall vent reproduced (3.1 min to 1000 ppm), and the T3 box. A 0-D leak and mixing model for the check valve | 16498292, 16498293, 16498461, 16498575, 16498580, 16499511, 16500912, 16503209 | simulated; the leak model is model |
| Structure | CalculiX 2.24 modal on the repo's fixture model (13 cases plus a mesh check), base-excitation modal superposition to head-to-bed spot error on VC-A and ISO office floors; the bed thermal for H2; issue 503's CalculiX for H1 | 16499270, 16499473, 16498582, 16498773–16498777 | modes simulated, spot error model |
| Recoat and control | Issue 502's DEM for the blade, two-sided recoat and doser; a DEM hopper slice for the vibrator; 502's spreading DEM rerun on issue 501's `posterior_v1` medians (cord, steel, two-sided; 0.5 mm × 6 layers, two-sided 5) and the T3 hopper with and without vibration; the `ftctl` simulator for build hours, argon and fault injection; static reads of the supervisor and the I/O list | 16498442, 16498053, 16499771, 16499772, 16503608, 16504651 | simulated (DEM), model (`ftctl`) |
| Optics and melt pool | Back-reflection trace, 2⁵ (tilt × slide × wedge × ring × keep-out) on four surfaces; window-cone geometry; Eagar–Tsai maps calibrated to issue 503's laserbeamFoam; laserbeamFoam at 25 and 100 °C plates | 16498052, 16498783, 16498859, 16498862, 16497984, 16497985, 16502369 | model; laserbeamFoam simulated |
| Reliability | The repo's availability Monte Carlo (`desktop-lpbf/reliability/`), 28 variants × 5 seeds × 200,000 years on common random numbers; v2 reran G3 and M5 once the gas and control streams had numbers | 16498051, 16499867 | model |
| Cost and part count | [`model/cost_parts.py`](model/cost_parts.py) on `bom-full.csv` and `budget-35k/out/plan-rows.csv`; part counts follow `bom_full.py` | runner | estimate |
| System model and screening | [`model/system_model.py`](model/system_model.py): each ablation is a switch with its effect on each metric from one stream row ([`model/picks.json`](model/picks.json)), widened by its label's uncertainty (simulated ±15 %, model ±35 %, estimate ±60 %). The gas factorial is read whole, so its interactions are exact. Morris (r = 64, 4 levels) and Saltelli–Sobol (N = 2¹³) over 26 switches and their uncertainties, 8 seeds; the lean search | 16500135, 16501439 | model |

MuJoCo was tried for assembly time and reach (`control/mj` on ORC). Its step times are compute time, not modeled
operation time, so assembly hours stay an estimate, from minutes per piece by category in `cost_parts.py`.

**Metrics and limits.** Where the repo has a limit it is used. Where it has none the limit is marked as assumed:

| Metric | As drawn | Limit | Where the limit comes from |
|---|---:|---:|---|
| Purge, box to 100 ppm | 296 s | ≤ 900 s | README risk 3: soap-test the seals if the purge takes over 15 min |
| O₂ floor at the bed | 2.7 ppm | ≤ 1000 ppm | `ftctl` `o2_start_ppm` |
| Layer coverage, holes | 50 %, 9 % | ≥ 45 %, ≤ 14 % | assumed: within 5 points of the cord blade |
| Hopper discharge | 35 mg/mm/s | ≥ 2.3 mg/mm/s | estimate: a 2× dose of a 30 µm Ø40 layer in about 1 s |
| Spot error, 3σ, office floor | 47 µm | ≤ 55 µm | half the 110 µm spot (38 µm for the 76 µm spot is already exceeded as drawn on this floor) |
| In-build curl | 14 µm | ≤ 30 µm | one layer: the recoater's clearance |
| T3 build | 9.6 h | ≤ 12 h | assumed: a quarter longer |
| Availability; lost builds | 58.6 %; 61 a year | ≥ 56.6 %; ≤ 67 | assumed: 2 points; 10 % |
| Recoater stage | 39 °C | ≤ 50 °C | the stage's rating |
| Tang at the FT-1 point | 0.81 | ≤ 1 | no lack of fusion |
| Power into the fiber core | 4.1 W | ≤ 4.1 W | no worse than as drawn, which already exceeds the ~1 W fiber-fuse threshold |
| Window margin, T3 cone | −4.6 mm | ≥ −4.6 mm | no worse than as drawn, which is already short at k 0.58 |

Argon a purge, plate bow, and power into the cladding are reported without a limit.

**Screening.** Each metric is driven by one or two ablations. The Sobol total effects are in
[`results/screening/screen_summary.csv`](results/screening/screen_summary.csv), stable to ±0.00 across 8 seeds (job
16501439, rerun on the final inputs; the first run, 16500135, gave the same picture). The door vent and the diffuser
interact: their total effects on purge time are 0.76 and 0.53, which add up to more than 1. With a bare jet,
dropping the vent costs little (588 s to 100 ppm against 602 s), because the jet mixes the box. The uncertainty
multipliers carry at most 8 % of any metric's variance, so the verdicts don't hinge on the labels' widths.

![Sobol total-effect indices](figures/sobol-total-effects.png)

![FT-1's pieces by category](figures/pieces-by-category.png)

## ORC jobs, provenance and data

<!-- data:table -->
Everything below is either committed here or bundled from ORC. A file counts as kept once a copy with the same sha256 is off ORC.

**Committed in this repo** (188 files, 5.3 MB). The sha256 of every file but this README is in [`data/repo_files.csv`](data/repo_files.csv). [`orc-data/`](orc-data/) holds `MANIFEST.csv`, `REVIEW.json` and `BUNDLES` for `orc-data.yml`, which publishes the `results`, `sims`, `model`, `orc`, `figures` and `data` folders on Zenodo once Sterling dispatches it.

| Folder | What | Files | Size |
|---|---|---:|---:|
| `(top level)` | README, design, candidates, Slack draft | 3 | 14.1 kB |
| `figures/` | README figures | 3 | 430.2 kB |
| `model/` | system model, cost model, tables, figures | 14 | 105.2 kB |
| `orc/` | job wrapper, provenance, sbatch files, bundler, uploader | 9 | 24.5 kB |
| `results/cost/` | cost and part counts per ablation, the lean set | 3 | 12.1 kB |
| `results/` | effects, metrics, lookups, lean set, tables, recommended changes | 6 | 98.6 kB |
| `results/gas/` | purge factorial, T3 box, mesh check, leak model | 6 | 327.8 kB |
| `results/optics_melt/` | back-reflection factorial, window cone, Eagar–Tsai, laserbeamFoam sections | 11 | 1.5 MB |
| `results/recoat_control/` | DEM layers, hopper, ftctl runs, I/O reads | 31 | 403.4 kB |
| `results/reliability/` | Monte Carlo runs v1 and v2 (with their ORC bundles) | 4 | 70.6 kB |
| `results/screening/` | Morris and Sobol summary, sensitivity runs | 23 | 851.9 kB |
| `results/structure/` | modal cases, spot error, H1 and H2 thermal | 34 | 1.2 MB |
| `sims/gas/` | scripts | 12 | 30.2 kB |
| `sims/optics_melt/` | scripts | 8 | 63.8 kB |
| `sims/recoat_control/` | scripts | 10 | 37.4 kB |
| `sims/structure/` | scripts | 11 | 103.0 kB |

Run logs (`*.log`) are ignored by this repo's `.gitignore`; they are in the ORC bundles below.

**Bundled from ORC** (21 bundles, 8.8 GB): scrubbed per-job `tar --zstd` bundles, each also kept on ORC under `~/nobackup/archive/dal_hpc/runs/558-50184435306/bundles/`. Each campaign's `MANIFEST.csv` in `data/<campaign>/` lists every member with its sha256. The encrypted copies are the Actions artifact `orc-data-50184435306` (age, to the lab's ORC-data and transcript keys).

| Bundle | Jobs | Size | sha256 | Box | OneDrive | Artifact |
|---|---|---:|---|:---:|:---:|:---:|
| `control-ft.tar.zst` | 16498395 16498442 16498443 … (11 jobs, all in `bundles.csv`) | 368.3 kB | `0cef19bc270f7d99…` | ✅ | ✅ | ✅ |
| `dem-post.tar.zst` | 16498053 | 1.4 kB | `446c5cfa774c7d3a…` | ✅ | ✅ | ✅ |
| `gas-purge-a.tar.zst` | 16498461 16498462 16498463 … (10 jobs, all in `bundles.csv`) | 1.9 GB | `2dae973f9f0ebfc0…` | ✅ | ✅ | ✅ |
| `gas-purge-b.tar.zst` | 16498292 16498293 16498294 … (10 jobs, all in `bundles.csv`) | 1.4 GB | `18dfecb8b4ab1a2d…` | ✅ | ✅ | ✅ |
| `gas-purge-c.tar.zst` | n/a (no PROVENANCE.json) | 551.5 MB | `37d6efc0457944da…` | ✅ | ✅ | ✅ |
| `gas-purge-d-co800.tar.zst` | 16500912 | 1.1 GB | `9b1ec6686e61c748…` | ✅ | ✅ | ✅ |
| `gas-test-geom.tar.zst` | 16497934 16498286 16498390 16498536 | 13.8 MB | `9091face41c00af4…` | ✅ | ✅ | ✅ |
| `melt-et-xsec.tar.zst` | 16497984 16497985 16498281 … (10 jobs, all in `bundles.csv`) | 16.6 kB | `5a6495b15a14f2b3…` | ✅ | ✅ | ✅ |
| `melt-xsec-final.tar.zst` | 16497984 16497985 16498281 … (12 jobs, all in `bundles.csv`) | 10.7 kB | `bbbc66882aa723e3…` | ✅ | ✅ | ✅ |
| `melt-xsec-t2-t3b-T100.tar.zst` | 16497984 16497985 16498281 … (12 jobs, all in `bundles.csv`) | 1.3 GB | `f2da0a50d11380ed…` | ✅ | ✅ | ✅ |
| `optics-br.tar.zst` | 16498052 16498783 16498795 … (41 jobs, all in `bundles.csv`) | 521.1 kB | `caade7014fa8b2f6…` | ✅ | ✅ | ✅ |
| `optics-br_v1_no_mirror_metric.tar.zst` | 16498052 16498054 16498055 … (40 jobs, all in `bundles.csv`) | 459.4 kB | `9aac6dec78a88ee2…` | ✅ | ✅ | ✅ |
| `reliability-v1.tar.zst` | 16498051 16498074 16498075 … (141 jobs, all in `bundles.csv`) | 72.8 kB | `91811fc844242f6c…` | ✅ | ✅ | ✅ |
| `reliability-v2.tar.zst` | 16499867 16499868 16499869 … (15 jobs, all in `bundles.csv`) | 11.7 kB | `55e4dacb03fb0ab2…` | ✅ | ✅ | ✅ |
| `screening-v1-v2.tar.zst` | 16500135 16500136 16500137 … (18 jobs, all in `bundles.csv`) | 56.9 kB | `db11c1dc7d69a963…` | ✅ | ✅ | ✅ |
| `structure-ccxtest-logs.tar.zst` | 16497989 16498768 16498909 … (8 jobs, all in `bundles.csv`) | 351.3 MB | `4a866d2c21020ced…` | ✅ | ✅ | ✅ |
| `structure-h2.tar.zst` | 16497986 16498094 16498391 … (9 jobs, all in `bundles.csv`) | 1.1 MB | `73fda4c85e1948cb…` | ✅ | ✅ | ✅ |
| `structure-mesh.tar.zst` | 16499473 | 240.3 MB | `2841d04c3b373d75…` | ✅ | ✅ | ✅ |
| `structure-modal-a.tar.zst` | 16499270 16499273 16499274 … (7 jobs, all in `bundles.csv`) | 949.4 MB | `587b1b2328ad1e3e…` | ✅ | ✅ | ✅ |
| `structure-modal-b.tar.zst` | 16499270 16499271 16499272 … (7 jobs, all in `bundles.csv`) | 796.2 MB | `d3516527ebae0743…` | ✅ | ✅ | ✅ |
| `dem-cal.tar.zst` | 16498053 16499013 16499771 … (6 jobs, all in `bundles.csv`) | 74.0 MB | `436bd23625c51f07…` | ✅ | ✅ | ✅ |

**Jobs still running at 05:27 UTC** (2026-12-18), when this table was written. Their outputs are only on ORC until a later session bundles them:

| Job | Name | What | State | Folder on ORC |
|---|---|---|---|---|
| 16497984 | `abl558-melt-T25` | laserbeamFoam, 503 reference track on a 25 °C plate (both sections already settled) | running 4:29:06 of 1-12:00:00 | `~/nobackup/archive/dal_hpc/runs/558-50184435306/melt` |
| 16499772 | `abl558-dem-hop` | DEM-Engine hopper on 501 posterior_v1: T3 hopper at 12 V and off (both cases on one GPU) | running 3:05:08 of 2-00:00:00 | `~/nobackup/archive/dal_hpc/runs/558-50184435306/dem` |

**Not bundled, and still only on ORC:** see [`data/skipped.md`](data/skipped.md).
<!-- /data:table -->

## Caveats

- **The lean set stops where judgment starts.** The system model knows the 17 metrics. Four removals that pass them
  were kept for functions no metric covers. Others may hide functions too, so read the recommended changes as a list
  to check, not to apply.
- **Limits marked assumed are this study's.** Coverage and holes, availability, lost builds and build hours have no
  requirement in the repo. The sensitivity runs show what moves when they do.
- **The reliability effects are estimates** of how each removal changes the causes' rates and repair times
  ([`model/reliability_ablation.py`](model/reliability_ablation.py)), fed through the repo's Monte Carlo. Two (G3, M5)
  were revised from the streams' results in v2.
- **Spot error** is a modal-superposition model on generic floor spectra, since the repo has no floor survey. Damping
  of 1 % or 4 % scales every number by about 1.5× or 0.65×; the ranking holds.
- **The melt pool without the heater: Eagar–Tsai overstates the loss of fusion.** Calibrated to laserbeamFoam at
  200 °C and carried to a 25 °C plate, it gives a Tang sum of 1.32 (model); that is the number the system model uses.
  laserbeamFoam on 503's reference track at 25 and 100 °C plates checks it directly (simulated; the 100 °C run is
  complete, and the 25 °C one is settled at both sections but still running, job 16497984):

  | Plate | Track start (0.35 mm): width × depth, Tang | Mid-track (0.60 mm): width × depth, Tang |
  |---|---|---|
  | 200 °C (503) | 150 × 29 µm, 0.70 | 126 × 38 µm, 0.82 |
  | 100 °C | 120 × 24 µm, 1.00 | 121 × 27.5 µm, 0.96 |
  | 25 °C | 110 × 17.5 µm, 1.23 | 125 × 22.5 µm, 0.97 |

  Depth is below the plate's top, and Tang = (0.10 mm hatch / width)² + (30 µm / (depth + 30 µm))², as 503 forms it.
  Mid-track, a cold plate shrinks the margin but stays just inside Tang ≤ 1. Where each track starts, it fuses short.
  The heater's verdict doesn't change, because build time alone breaks its limit.
- **The purge CFD** is laminar and isothermal, with Sc = 1, no leaks and no powder; the vent and port sizes are the
  repo's assumptions. The T3 box uses an older CAD (23.1 L), because the T3 geometry script fails on today's CAD.
- **The DEM on issue 501's powder** is small: 0.5 mm × 6 layers and one seed instead of 502's 1 mm × 10 layers, cut
  to fit the session. The cord baseline (16499771) and the steel blade finished all 6 layers; the two-sided recoat hit
  its time limit after 5 (post-processing 16503608 and 16504651). The bed is still building up over these layers, so
  compare layer against layer, not with 502's late-layer numbers. Layer 5 (simulated): cord 45 % coverage and 15 % holes,
  steel 39 % and 21 %, two-sided 41 % and 15 %. Layer 6: cord 59 % and 5 %, steel 57 % and 8 %.
  Restitution was set by scaling the damping (model).
- **The bench (S6)** rests on a softer support model whose low modes move head and bed together (mode share 0.42–0.45,
  just under the 0.5 line). A tap test decides.
- Costs are the plan rows' `now` and `later` dollars; tax is taken off pro rata, and shipping is unchanged.
