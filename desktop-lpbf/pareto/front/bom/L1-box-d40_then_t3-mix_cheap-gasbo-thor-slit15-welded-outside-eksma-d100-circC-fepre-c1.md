# L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1

- Function score 0.948; weeks 5.3 / 8.1 / 16.1 (first print 2027-01-27 / 2027-02-16 / 2027-04-13, FT-1 FIRST BARS); all-in $52,636 / $69,411 / $99,569
- Safety: pass

## The levels

- **family**: assemble-only FT-1 family (quote; desktop-lpbf/fast-track/lean/README.md)
- **laser**: L1: used YLR-400-SM-EOS from OCO's store (the lean FT-1's laser) (quote; desktop-lpbf/fast-track/parts.csv L1; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row L1)
- **chamber**: stock 304 NEMA 4X box, argon flow purge (FT-1) (simulation; desktop-lpbf/fast-track/README.md; analysis/out/cfd (purge CFD: 1000 ppm in ~3.1 min, 100 ppm in ~5 min))
- **bed**: Ø40 coupons, then the T3 bed (FT-1T3 as planned) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row FT-1T3)
- **t3_route**: T3 pieces, cheapest mix of vendors (outsourced-parts run) (quote; desktop-lpbf/pareto/outsourced-parts/options.csv (claude/pareto-outsourced-parts-20261212 c80cb04a): the 14 T3 pieces at the cheapest safe route each: $1,631-1,773, 24 days (17 wd))
- **t3_gas**: best of the T3 gas BO's cases (bo06-1): 90.4 L/min, slot 5 mm, collector opening 7.92 mm, 4 screens (simulation; desktop-lpbf/pareto/front/bo_t3gas/runs.csv case bo06-1 (OpenFOAM, coarse mesh) and its medium-mesh re-run in bo_t3gas/meshcheck.jsonl; shear scaled to the fine mesh by the drawn case's fine/medium ratio)
- **piston**: Thorlabs KMTS50E/M bundle, one O-ring (quote; desktop-lpbf/fast-track/lean/README.md 'Piston stage: Thorlabs'; desktop-lpbf/fast-track/analysis/out/fea/struct.md)
- **powder**: Ø40 hopper redrawn with the T3 hopper's 1.5 mm slit, pulsed (estimate; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv FT-1T3 dose_factor_pulsed 1.96 (DEM of the T3 hopper's slit))
- **frame**: welded g4b gantry (chamber run CH-03) (estimate; desktop-lpbf/pareto/chamber/options.csv CH-03 (claude/pareto-chamber-20261212 fdffba3d): 74.7 Hz (CalculiX, an upper bound), $4,556/6,629/9,922 against CH-02's $4,105/5,479/7,537, 10/18/30 days)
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
| Bought parts (listing prices) | $26,502 | $31,872 | $37,242 | lines below |
| Freight inside listing prices (not taxed) | $354 | $504 | $654 | lasers' and scan head's freight |
| Made parts (outside vendors) | $5,327 | $5,398 | $5,469 | lean/out/made-parts.csv; T3, Ø25 and cube pieces: fab/out/xometry-quotes.csv lowest tier |
| Filament: 1 kg PC, 1 kg PETG | $41 | $49 | $57 | lean/prices.csv |
| Argon refills and cylinder rental | $1,116 | $2,155 | $3,194 | T3 at 90.4 L/min: 5 builds at 15.7-16.1 m3 (configurations.csv argon_per_build_m3 at 86 L/min, scaled by the flow) + commissioning; 109-218 std m3 (estimate) |
| AlSi10Mg powder | $140 | $264 | $388 | 1055-1681 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | $50 | $100 | $150 | estimate |
| Consumables | $100 | $200 | $300 | estimate |
| Shipping not in the listings (allowance) | $411 | $811 | $1,211 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $2,475 | $2,975 | $3,475 | on goods |
| BYU shop time at $65/h | $0 | $0 | $0 | 0.0 / 0.0 / 0.0 h |
| CB 154 circuits and cabinet supplies, estimate | $670 | $1,241 | $2,438 | plan C: EL-CIRC-C, EL-PSU-RIGHT (origin/claude/pareto-controls-20261212 at 4d715cf8: desktop-lpbf/pareto/controls/options.csv); chiller receptacle, estimate |
| Safety gate's fixes (SAF-BEAMCATCH, SAF-WIN-CAM, SAF-SIGNS, SAF-O2-STROBE), with tax and shipping | $539 | $555 | $588 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Safety gate's baseline items the lean FT-1 doesn't list (SAF-SAND, SAF-BOND, SAF-BAGOUT, SAF-RESP, SAF-FR, SAF-EXHAUST-RUN), with tax and shipping | $1,429 | $2,093 | $3,526 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Field evaluation by an approved agency (SAF-FIELD-EVAL), estimate | $2,500 | $6,000 | $20,000 | desktop-lpbf/pareto/safety/options.csv (merged); IFC 2024 319.3.2 |
| Contingency, 10 % | $4,165 | $5,422 | $7,869 | not on labor |
| Used-laser risk allowance: used, with returns or a guarantee: time lost, price refunded (p = 0.15), estimate | $0 | $60 | $400 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $6,816 | $9,711 | $12,606 | 20.0-40.0 days x 8 h x 1, 20 h hand work, 15-39 h changes, 36 orders, 24 h for the safety and circuit rows |

## BYU-side work

- Assembly, commissioning, orders and hand work: 227 / 324 / 420 h at $30/h
- BYU shop: 0.0 / 0.0 / 0.0 h at $65/h

## Critical chain (expected durations; the gate's approvals at their expected weeks)

- window stack and beam tube made: day 11.0
- box cut and fitted: day 12.5
- FT-0 assembled in the box: day 14.0
- FT-0 purge and heat (O2 log): day 15.5
- FT-0 -> FT-1 upgrade: day 17.0
- FT-1 re-commission: day 18.5
- GATE: field evaluation by an approved agency (IFC 319.3.2): day 26.0
- FT-0 FIRST TRACKS: day 27.5
- FT-1 powder layers: dose, spread, pads: day 31.5
- FT-1 FIRST COUPONS: day 35.0
- FT-1T3 bed in, 86 L/min commissioning: day 37.0
- FT-1 FIRST BARS: day 38.5

## Critical chain (early end, working days from Mon Dec 14)

- FT-0 parts made: day 12
- FT-0 assembled in the box: day 13.0
- FT-0 purge and heat (O2 log): day 14.0
- FT-0 -> FT-1 upgrade: day 15.0
- FT-1 re-commission: day 16.0
- GATE: field evaluation by an approved agency (IFC 319.3.2): day 18.5
- FT-0 FIRST TRACKS: day 19.5
- FT-1 powder layers: dose, spread, pads: day 22.5
- FT-1 FIRST COUPONS: day 24.5
- FT-1T3 bed in, 86 L/min commissioning: day 25.5
- FT-1 FIRST BARS: day 26.5

## Critical chain (late end)

- LSO registration and SOP: day 40
- S1 guide-laser and scanner checks: day 44.0
- S2 FULL POWER INTO THE DUMP: day 46.0
- GATE: Class 1 emission measured at full power with the LSO: day 51.0
- FT-0 FIRST TRACKS: day 53.0
- FT-1 powder layers: dose, spread, pads: day 58.0
- FT-1 FIRST COUPONS: day 63.0
- FT-1T3 bed in, 86 L/min commissioning: day 66.0
- FT-1 FIRST BARS: day 68.0

## Function sub-scores

- coupon: 1.00 (three sub-size ASTM E8 flat bars a build (11 mm tall blanks))
- process: 1.00 (400 W: 13.65 cm3/h AlSi10Mg at the 76 um spot against the 13.65 cm3/h the head's speed allows (configurations.csv, simulated process window))
- shear: 1.00 (peak bed shear 0.070-0.092 Pa against 0.118 Pa (OpenFOAM, configurations.csv); 1 at <= 80 %, 0 at >= 120 %)
- sheet: 0.83 (66.7 % of the bed at >= 2.5 m/s (OpenFOAM); 1 at >= 80 %)
- fume: 0.74 (95 % of the fume caught at the outlet (OpenFOAM); 0 at 80 %, 1 at 100 %)
- layer: 0.85 (Ø40 hopper redrawn with the T3 hopper's 1.5 mm slit, pulsed: 2.0 layers a stroke (PR 355 DEM where simulated))
- frame: 1.00 (first mode 74.7 Hz with the full head, bolted (CalculiX); 0.5 at 40 Hz, 1 at 60 Hz)
- o2: 0.90 (O2 100-1000 ppm (purge CFD / pump-purge))

Lines with vendor, status and source: [`L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.csv`](L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.csv)
