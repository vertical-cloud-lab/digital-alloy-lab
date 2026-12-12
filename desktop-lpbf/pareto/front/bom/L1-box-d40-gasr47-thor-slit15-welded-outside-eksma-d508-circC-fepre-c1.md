# L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1

- Function score 0.794; weeks 4.9 / 7.4 / 15.4 (first print 2027-01-25 / 2027-02-10 / 2027-04-08, FT-1 FIRST COUPONS); all-in $66,687 / $89,747 / $126,558
- Safety: pass

## The levels

- **family**: assemble-only FT-1 family (quote; desktop-lpbf/fast-track/lean/README.md)
- **laser**: L1: used YLR-400-SM-EOS from OCO's store (the lean FT-1's laser) (quote; desktop-lpbf/fast-track/parts.csv L1; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row L1)
- **cooling**: building chilled water through a loop of its own (water-cooled lasers) (estimate; desktop-lpbf/fast-track/cooling/README.md (#411, PR 417))
- **chamber**: stock 304 NEMA 4X box, argon flow purge (FT-1) (simulation; desktop-lpbf/fast-track/README.md; analysis/out/cfd (purge CFD: 1000 ppm in ~3.1 min, 100 ppm in ~5 min))
- **bed**: Ø40 bed (the lean FT-1) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row FT-1-d40)
- **d40_gas**: the gas run's Ø40 recipe at 47 L/min: 55 x 5 mm slot, deck as floor (OSH Cut) (simulation; desktop-lpbf/pareto/gas-cfd/options.csv (issue 389, PR 397; OpenFOAM, GCI on the finest three meshes) GAS-D40-OPT-OSHCUT-47)
- **piston**: Thorlabs KMTS50E/M bundle, one O-ring (quote; desktop-lpbf/fast-track/lean/README.md 'Piston stage: Thorlabs'; desktop-lpbf/fast-track/analysis/out/fea/struct.md)
- **powder**: Ø40 hopper as re-cut in #413 (1.5 mm slit, 1.0 mm lips), pulsed (simulation; desktop-lpbf/fast-track/README.md §3.3 (#413, PR 418: AlSi10Mg 2.0 layers a stroke in the DEM); desktop-lpbf/pareto/bed-recoater (issue 388: 2.2 layers at 30 um))
- **frame**: welded g4b gantry (chamber run CH-03) (estimate; desktop-lpbf/pareto/chamber/options.csv CH-03 (claude/pareto-chamber-20261212 fdffba3d): 74.7 Hz (CalculiX, an upper bound), $4,556/6,629/9,922 against CH-02's $4,105/5,479/7,537, 10/18/30 days)
- **route**: all made parts outside (lean variant 1) (quote; desktop-lpbf/fast-track/lean/README.md variant 1; desktop-lpbf/fast-track/lean/out/made-parts.csv)
- **dump**: EKSMA 1 kW dump (out of stock; lean L9) (quote; desktop-lpbf/fast-track/parts.csv L9)
- **window**: Ø50.8 window, stack redrawn (quote; desktop-lpbf/fast-track/parts.csv L8; lean README cut path)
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
| Bought parts (listing prices) | $40,661 | $50,876 | $61,092 | lines below |
| Freight inside listing prices (not taxed) | $354 | $504 | $654 | lasers' and scan head's freight |
| Made parts (outside vendors) | $3,696 | $3,696 | $3,696 | lean/out/made-parts.csv; T3, Ø25 and cube pieces: fab/out/xometry-quotes.csv lowest tier |
| Filament: 1 kg PC, 1 kg PETG | $41 | $49 | $57 | lean/prices.csv |
| Argon refills and cylinder rental | $592 | $1,761 | $2,929 | lean_cost.argon_powder() at 27 L/min, x 1.75 for the nozzle's flow: 64-198 std m3 |
| AlSi10Mg powder | $70 | $132 | $194 | 400-825 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | $50 | $100 | $150 | estimate |
| Consumables | $100 | $200 | $300 | estimate |
| Shipping not in the listings (allowance) | $686 | $1,381 | $2,076 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $3,364 | $4,225 | $5,086 | on goods |
| BYU shop time at $65/h | $0 | $0 | $0 | 0.0 / 0.0 / 0.0 h |
| CB 154 circuits and cabinet supplies, estimate | $670 | $991 | $1,688 | plan C: EL-CIRC-C, EL-PSU-RIGHT (desktop-lpbf/pareto/controls/options.csv (merged)) |
| Safety gate's fixes (SAF-BEAMCATCH, SAF-WIN-CAM, SAF-O2-STROBE), with tax and shipping | $448 | $462 | $490 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Safety gate's baseline items the lean FT-1 doesn't list (SAF-EXHAUST-RUN), with tax and shipping | $300 | $800 | $2,000 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Filter-change bag-out kit less its scoop (SAF-BAGOUT's bags and butyl gloves; S18 has the scoop), estimate | $84 | $116 | $149 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Field evaluation by an approved agency (SAF-FIELD-EVAL), estimate | $2,500 | $6,000 | $20,000 | desktop-lpbf/pareto/safety/options.csv (merged); IFC 2024 319.3.2 |
| Contingency, 10 % | $5,362 | $7,129 | $10,056 | not on labor |
| Used-laser risk allowance: used, with returns or a guarantee: time lost, price refunded (p = 0.15), estimate | $0 | $60 | $400 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $6,215 | $8,799 | $11,382 | 18.0-35.0 days x 8 h x 1, 16 h hand work, 17-42 h changes, 45 orders, 18 h for the safety and circuit rows |
| Control cabinet build at $30/h: 50 / 82 / 139 h (controls run, estimate) | $1,494 | $2,466 | $4,158 | desktop-lpbf/pareto/controls/hours.py and schedule.py (staged build, 2 people at 6 h a day; out/controls-schedule.json crew_sensitivity) |

## BYU-side work

- Assembly, commissioning, orders and hand work: 257 / 375 / 518 h at $30/h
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

## Critical chain (late end)

- cabinet wired: heaters, O2, gas (controls run): parts in: day 9
- cabinet wired: heaters, O2, gas (controls run): day 14.3
- the rest of the cabinet (controls run): day 20.6
- FT-1 re-commission: day 22.6
- GATE: field evaluation by an approved agency (IFC 319.3.2): day 52.5
- FT-0 FIRST TRACKS: day 54.5
- FT-1 powder layers: dose, spread, pads: day 59.5
- FT-1 FIRST COUPONS: day 64.5

## Function sub-scores

- coupon: 0.50 (smaller bars on the Ø40 plate (two or three ≤ 36 mm flat bars, non-standard) or five density cubes)
- process: 1.00 (400 W: 13.65 cm3/h AlSi10Mg at the 76 um spot against the 13.65 cm3/h the head's speed allows (configurations.csv, simulated process window))
- shear: 0.99 (peak bed shear 0.095-0.095 Pa against 0.118 Pa (OpenFOAM, configurations.csv); 1 at <= 80 %, 0 at >= 120 %)
- sheet: 1.00 (100.0 % of the bed at >= 2.5 m/s (OpenFOAM); 1 at >= 80 %)
- fume: 1.00 (100 % of the fume caught at the outlet (OpenFOAM); 0 at 80 %, 1 at 100 %)
- layer: 0.90 (Ø40 hopper as re-cut in #413 (1.5 mm slit, 1.0 mm lips), pulsed: 2.0 layers a stroke (PR 355 DEM where simulated))
- frame: 1.00 (first mode 74.7 Hz with the full head, bolted (CalculiX); 0.5 at 40 Hz, 1 at 60 Hz)
- o2: 0.90 (O2 100-1000 ppm (purge CFD / pump-purge))

Lines with vendor, status and source: [`L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.csv`](L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.csv)
