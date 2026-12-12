# L1v2-box-t3-mix_cheap-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c1

- Function score 0.947; weeks 6.3 / 9.1 / 16.7 (first print 2027-02-03 / 2027-02-23 / 2027-04-16, FT-1 FIRST COUPONS); all-in $71,078 / $95,906 / $136,462
- Safety: pass

## The levels

- **family**: assemble-only FT-1 family (quote; desktop-lpbf/fast-track/lean/README.md)
- **laser**: L1v2: used YLR-300-AC (quote; desktop-lpbf/fast-track/parts.csv L1v2; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row L1v2)
- **cooling**: building chilled water through a loop of its own (water-cooled lasers) (estimate; desktop-lpbf/fast-track/cooling/README.md (#411, PR 417))
- **chamber**: stock 304 NEMA 4X box, argon flow purge (FT-1) (simulation; desktop-lpbf/fast-track/README.md; analysis/out/cfd (purge CFD: 1000 ppm in ~3.1 min, 100 ppm in ~5 min))
- **bed**: T3 three-bar bed first (Ø40 kept as a hand swap) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row FT-1T3; desktop-lpbf/fast-track/fab/out/xometry-quotes.csv)
- **t3_route**: T3 pieces, cheapest mix of vendors (outsourced-parts run) (quote; desktop-lpbf/pareto/outsourced-parts/options.csv (claude/pareto-outsourced-parts-20261212 c80cb04a): the 14 T3 pieces at the cheapest safe route each: $1,631-1,773, 24 days (17 wd))
- **t3_gas**: best of the T3 gas BO's cases (bo06-1): 90.4 L/min, slot 5 mm, collector opening 7.92 mm, 4 screens (simulation; desktop-lpbf/pareto/front/bo_t3gas/runs.csv case bo06-1 (OpenFOAM, coarse mesh) and its medium- and fine-mesh re-runs in bo_t3gas/meshcheck.jsonl; shear as the range over the two finest meshes)
- **piston**: Thorlabs KMTS50E/M bundle, one O-ring (quote; desktop-lpbf/fast-track/lean/README.md 'Piston stage: Thorlabs'; desktop-lpbf/fast-track/analysis/out/fea/struct.md)
- **powder**: T3 hopper as drawn (1.5 mm slit, pulsed) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv FT-1T3 dose_factor_pulsed (PR 355 DEM))
- **frame**: gantry braced (g4b) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv struct_f1_full_head_g4b_Hz (CalculiX, bolted joints))
- **route**: all made parts outside (lean variant 1) (quote; desktop-lpbf/fast-track/lean/README.md variant 1; desktop-lpbf/fast-track/lean/out/made-parts.csv)
- **dump**: EKSMA 1 kW dump (out of stock; lean L9) (quote; desktop-lpbf/fast-track/parts.csv L9)
- **window**: Ø100 window stack (as drawn) (quote; desktop-lpbf/fast-track/parts.csv L8b)
- **circuits**: plan C: laser on 1PA-3,5 at 208 V (receptacle changed), cabinet on 1PA-12: no new circuit (estimate; desktop-lpbf/pareto/controls/options.csv (claude/pareto-controls-20261212) EL-CIRC-C / EL-CIRC-C; controls options.csv EL-CIRC-C lead 14 days (receptacle change); gate CIRCUIT_CONFIRM 0.5/1/2)
- **field_eval**: field evaluation booked during procurement for the week after assembly (estimate; desktop-lpbf/pareto/safety/gate.py, options.csv (claude/pareto-safety-20261212) NEED_WEEKS FIELD_EVAL_PREBOOKED 0.5/1.5/5 weeks; SAF-FIELD-EVAL $2,000/$4,000/$8,000)
- **site**: Class D extinguisher and room O2 monitor bought (S3, S4) (quote; desktop-lpbf/fast-track/parts.csv S3, S4)
- **handling**: glove bag (AtmosBag) (quote; lean/prices.csv glove_bag)
- **cylinder**: wall bracket and chain (estimate; lean README cut path)
- **pump**: sample pump for the trace analyzer (G8) (quote; desktop-lpbf/fast-track/parts.csv G8)
- **controls**: RTC4 PCIe in a refurbished tower (quote; lean/prices.csv refurb_pc)
- **monitoring**: monitoring deferred (glands and spaces kept) (quote; desktop-lpbf/fast-track/lean/README.md)
- **crew**: one person on each assembly day (estimate; desktop-lpbf/fast-track/lean/README.md)

## The all-in lines (low / expected / high)

| Line | Low | Expected | High | Note |
|---|---:|---:|---:|---|
| Bought parts (listing prices) | $40,308 | $49,933 | $59,558 | lines below |
| Freight inside listing prices (not taxed) | $1,320 | $1,570 | $1,820 | lasers' and scan head's freight |
| Made parts (outside vendors) | $5,327 | $5,398 | $5,469 | lean/out/made-parts.csv; T3, Ø25 and cube pieces: fab/out/xometry-quotes.csv lowest tier |
| Filament: 1 kg PC, 1 kg PETG | $41 | $49 | $57 | lean/prices.csv |
| Argon refills and cylinder rental | $1,666 | $3,705 | $5,744 | T3 at 90.4 L/min: 5 builds at 15.7-16.1 m3 (configurations.csv argon_per_build_m3 at 86 L/min, scaled by the flow) + commissioning; 155-372 std m3 (estimate) |
| AlSi10Mg powder | $140 | $264 | $388 | 1055-1681 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | $50 | $100 | $150 | estimate |
| Consumables | $100 | $200 | $300 | estimate |
| Shipping not in the listings (allowance) | $706 | $1,431 | $2,156 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $3,545 | $4,436 | $5,328 | on goods |
| BYU shop time at $65/h | $0 | $0 | $0 | 0.0 / 0.0 / 0.0 h |
| CB 154 circuits and cabinet supplies, estimate | $670 | $991 | $1,688 | plan C: EL-CIRC-C, EL-PSU-RIGHT (desktop-lpbf/pareto/controls/options.csv (merged)) |
| Safety gate's fixes (SAF-BEAMCATCH, SAF-WIN-CAM, SAF-O2-STROBE), with tax and shipping | $448 | $462 | $490 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Safety gate's baseline items the lean FT-1 doesn't list (SAF-EXHAUST-RUN), with tax and shipping | $300 | $800 | $2,000 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Filter-change bag-out kit less its scoop (SAF-BAGOUT's bags and butyl gloves; S18 has the scoop), estimate | $84 | $116 | $149 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Field evaluation by an approved agency (SAF-FIELD-EVAL), estimate | $2,500 | $6,000 | $20,000 | desktop-lpbf/pareto/safety/options.csv (merged); IFC 2024 319.3.2 |
| Contingency, 10 % | $5,720 | $7,546 | $10,530 | not on labor |
| Used-laser risk allowance: used, as-is or no returns: time and the price lost (p = 0.25), estimate | $0 | $1,129 | $4,516 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $6,659 | $9,310 | $11,961 | 20.0-38.0 days x 8 h x 1, 20 h hand work, 12-33 h changes, 47 orders, 18 h for the safety and circuit rows |
| Control cabinet build at $30/h: 50 / 82 / 139 h (controls run, estimate) | $1,494 | $2,466 | $4,158 | desktop-lpbf/pareto/controls/hours.py and schedule.py (staged build, 2 people at 6 h a day; out/controls-schedule.json crew_sensitivity) |

## BYU-side work

- Assembly, commissioning, orders and hand work: 272 / 393 / 537 h at $30/h
- BYU shop: 0.0 / 0.0 / 0.0 h at $65/h

## Critical chain (expected durations; the gate's approvals at their expected weeks)

- used optics chain arrives: day 24.5
- S1 optics bench assembled: day 25.5
- S1 guide-laser and scanner checks: day 28.5
- S2 FULL POWER INTO THE DUMP: day 30.0
- GATE: Class 1 emission measured at full power with the LSO: day 32.5
- FT-0 FIRST TRACKS: day 34.0
- FT-1 powder layers: dose, spread, pads: day 38.0
- FT-1 FIRST COUPONS: day 42.5

## Critical chain (early end, working days from Mon Dec 14)

- FT-1T3 pieces made: parts in: day 2
- FT-1T3 pieces made: day 19
- FT-0 -> FT-1 upgrade: day 20.0
- FT-1 re-commission: day 22.0
- GATE: field evaluation by an approved agency (IFC 319.3.2): day 24.5
- FT-0 FIRST TRACKS: day 25.5
- FT-1 powder layers: dose, spread, pads: day 28.5
- FT-1 FIRST COUPONS: day 31.5

## Critical chain (late end)

- FT-1T3 pieces made: parts in: day 4
- FT-1T3 pieces made: day 22
- FT-0 -> FT-1 upgrade: day 24.0
- FT-1 re-commission: day 28.0
- GATE: field evaluation by an approved agency (IFC 319.3.2): day 58.0
- FT-0 FIRST TRACKS: day 60.0
- FT-1 powder layers: dose, spread, pads: day 65.0
- FT-1 FIRST COUPONS: day 71.0

## Function sub-scores

- coupon: 1.00 (three sub-size ASTM E8 flat bars a build (11 mm tall blanks))
- process: 0.97 (300 W: 13.65 cm3/h AlSi10Mg at the 76 um spot against the 13.65 cm3/h the head's speed allows (configurations.csv, simulated process window))
- shear: 1.00 (peak bed shear 0.070-0.093 Pa against 0.118 Pa (OpenFOAM, configurations.csv); 1 at <= 80 %, 0 at >= 120 %)
- sheet: 1.00 (90.7 % of the bed at >= 2.5 m/s (OpenFOAM); 1 at >= 80 %)
- fume: 0.72 (94 % of the fume caught at the outlet (OpenFOAM); 0 at 80 %, 1 at 100 %)
- layer: 0.90 (T3 hopper as drawn (1.5 mm slit, pulsed): 1.96 layers a stroke (PR 355 DEM where simulated))
- frame: 0.89 (first mode 55.4 Hz with the full head, bolted (CalculiX); 0.5 at 40 Hz, 1 at 60 Hz)
- o2: 0.90 (O2 100-1000 ppm (purge CFD / pump-purge))

Lines with vendor, status and source: [`L1v2-box-t3-mix_cheap-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c1.csv`](L1v2-box-t3-mix_cheap-gasbo-thor-t3_hopper-g4b-outside-eksma-d100-circC-fepre-c1.csv)
