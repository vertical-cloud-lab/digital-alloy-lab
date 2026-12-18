### Ablation table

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

### Lean FT-1 against FT-1 as drawn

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

### The lean FT-1's metrics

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
