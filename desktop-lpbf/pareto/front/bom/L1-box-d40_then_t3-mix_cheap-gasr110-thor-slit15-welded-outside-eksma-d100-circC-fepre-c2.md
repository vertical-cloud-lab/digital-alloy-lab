# L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2

- Function score 0.979; weeks 4.5 / 6.7 / 15.1 (first print 2027-01-21 / 2027-02-05 / 2027-04-06, FT-1 FIRST BARS); all-in $74,962 / $100,293 / $139,375
- Safety: pass

## The levels

- **family**: assemble-only FT-1 family (quote; desktop-lpbf/fast-track/lean/README.md)
- **laser**: L1: used YLR-400-SM-EOS from OCO's store (the lean FT-1's laser) (quote; desktop-lpbf/fast-track/parts.csv L1; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row L1)
- **cooling**: building chilled water through a loop of its own (water-cooled lasers) (estimate; desktop-lpbf/fast-track/cooling/README.md (#411, PR 417))
- **chamber**: stock 304 NEMA 4X box, argon flow purge (FT-1) (simulation; desktop-lpbf/fast-track/README.md; analysis/out/cfd (purge CFD: 1000 ppm in ~3.1 min, 100 ppm in ~5 min))
- **bed**: Ø40 coupons, then the T3 bed (FT-1T3 as planned) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row FT-1T3)
- **t3_route**: T3 pieces, cheapest mix of vendors (outsourced-parts run) (quote; desktop-lpbf/pareto/outsourced-parts/options.csv (claude/pareto-outsourced-parts-20261212 c80cb04a): the 14 T3 pieces at the cheapest safe route each: $1,631-1,773, 24 days (17 wd))
- **t3_gas**: the gas run's T3 recipe at 110 L/min: 128 x 5 mm slot, deck as floor, laser-cut stack (OSH Cut) (simulation; desktop-lpbf/pareto/gas-cfd/options.csv (issue 389, PR 397; OpenFOAM, GCI on the finest three meshes) GAS-T3-OPT-PERF-LASER-110)
- **piston**: Thorlabs KMTS50E/M bundle, one O-ring (quote; desktop-lpbf/fast-track/lean/README.md 'Piston stage: Thorlabs'; desktop-lpbf/fast-track/analysis/out/fea/struct.md)
- **powder**: Ø40 hopper as re-cut in #413 (1.5 mm slit, 1.0 mm lips), pulsed (simulation; desktop-lpbf/fast-track/README.md §3.3 (#413, PR 418: AlSi10Mg 2.0 layers a stroke in the DEM); desktop-lpbf/pareto/bed-recoater (issue 388: 2.2 layers at 30 um))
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
- **crew**: two people on each assembly day (estimate; lean README: CREW = 2 adds about $6,400)

## The all-in lines (low / expected / high)

| Line | Low | Expected | High | Note |
|---|---:|---:|---:|---|
| Bought parts (listing prices) | $43,538 | $54,780 | $66,021 | lines below |
| Freight inside listing prices (not taxed) | $354 | $504 | $654 | lasers' and scan head's freight |
| Made parts (outside vendors) | $5,327 | $5,398 | $5,469 | lean/out/made-parts.csv; T3, Ø25 and cube pieces: fab/out/xometry-quotes.csv lowest tier |
| Filament: 1 kg PC, 1 kg PETG | $41 | $49 | $57 | lean/prices.csv |
| Argon refills and cylinder rental | $1,336 | $2,340 | $3,344 | T3 at 110 L/min: 5 builds at 19.1-19.6 m3 (configurations.csv argon_per_build_m3 at 86 L/min, scaled by the flow) + commissioning; 124-225 std m3 (estimate) |
| AlSi10Mg powder | $140 | $264 | $388 | 1055-1681 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | $50 | $100 | $150 | estimate |
| Consumables | $100 | $200 | $300 | estimate |
| Shipping not in the listings (allowance) | $716 | $1,456 | $2,196 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $3,761 | $4,696 | $5,631 | on goods |
| BYU shop time at $65/h | $0 | $0 | $0 | 0.0 / 0.0 / 0.0 h |
| CB 154 circuits and cabinet supplies, estimate | $670 | $991 | $1,688 | plan C: EL-CIRC-C, EL-PSU-RIGHT (desktop-lpbf/pareto/controls/options.csv (merged)) |
| Safety gate's fixes (SAF-BEAMCATCH, SAF-WIN-CAM, SAF-O2-STROBE), with tax and shipping | $448 | $462 | $490 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Safety gate's baseline items the lean FT-1 doesn't list (SAF-EXHAUST-RUN), with tax and shipping | $300 | $800 | $2,000 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Filter-change bag-out kit less its scoop (SAF-BAGOUT's bags and butyl gloves; S18 has the scoop), estimate | $84 | $116 | $149 | desktop-lpbf/pareto/safety/options.csv (merged) |
| Field evaluation by an approved agency (SAF-FIELD-EVAL), estimate | $2,500 | $6,000 | $20,000 | desktop-lpbf/pareto/safety/options.csv (merged); IFC 2024 319.3.2 |
| Contingency, 10 % | $5,937 | $7,816 | $10,854 | not on labor |
| Used-laser risk allowance: used, with returns or a guarantee: time lost, price refunded (p = 0.15), estimate | $0 | $60 | $400 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $8,166 | $11,796 | $15,426 | 13.0-26.0 days x 8 h x 2, 20 h hand work, 14-36 h changes, 48 orders, 18 h for the safety and circuit rows |
| Control cabinet build at $30/h: 50 / 82 / 139 h (controls run, estimate) | $1,494 | $2,466 | $4,158 | desktop-lpbf/pareto/controls/hours.py and schedule.py (staged build, 2 people at 6 h a day; out/controls-schedule.json crew_sensitivity) |

## BYU-side work

- Assembly, commissioning, orders and hand work: 322 / 475 / 653 h at $30/h
- BYU shop: 0.0 / 0.0 / 0.0 h at $65/h

## Critical chain (expected durations; the gate's approvals at their expected weeks)

- Facilities: the water-cooled laser's cooling (loop tie-in or chiller circuit): day 20.0
- S2 FULL POWER INTO THE DUMP: day 21.0
- GATE: Class 1 emission measured at full power with the LSO: day 23.5
- FT-0 FIRST TRACKS: day 24.5
- FT-1 powder layers: dose, spread, pads: day 27.1
- FT-1 FIRST COUPONS: day 29.3
- FT-1T3 bed in, 86 L/min commissioning: day 30.6
- FT-1 FIRST BARS: day 31.6

## Critical chain (early end, working days from Mon Dec 14)

- FT-0 parts made: day 12
- FT-0 assembled in the box: day 12.7
- FT-0 purge and heat (O2 log): day 13.3
- FT-0 -> FT-1 upgrade: day 14.0
- FT-1 re-commission: day 14.6
- GATE: field evaluation by an approved agency (IFC 319.3.2): day 17.1
- FT-0 FIRST TRACKS: day 17.8
- FT-1 powder layers: dose, spread, pads: day 19.7
- FT-1 FIRST COUPONS: day 21.0
- FT-1T3 bed in, 86 L/min commissioning: day 21.6
- FT-1 FIRST BARS: day 22.3

## Critical chain (late end)

- cabinet wired: heaters, O2, gas (controls run): parts in: day 9
- cabinet wired: heaters, O2, gas (controls run): day 14.3
- the rest of the cabinet (controls run): day 20.6
- FT-1 re-commission: day 21.9
- GATE: field evaluation by an approved agency (IFC 319.3.2): day 51.9
- FT-0 FIRST TRACKS: day 53.1
- FT-1 powder layers: dose, spread, pads: day 56.4
- FT-1 FIRST COUPONS: day 59.6
- FT-1T3 bed in, 86 L/min commissioning: day 61.6
- FT-1 FIRST BARS: day 62.9

## Function sub-scores

- coupon: 1.00 (three sub-size ASTM E8 flat bars a build (11 mm tall blanks))
- process: 1.00 (400 W: 13.65 cm3/h AlSi10Mg at the 76 um spot against the 13.65 cm3/h the head's speed allows (configurations.csv, simulated process window))
- shear: 1.00 (peak bed shear 0.094-0.094 Pa against 0.118 Pa (OpenFOAM, configurations.csv); 1 at <= 80 %, 0 at >= 120 %)
- sheet: 1.00 (100.0 % of the bed at >= 2.5 m/s (OpenFOAM); 1 at >= 80 %)
- fume: 1.00 (100 % of the fume caught at the outlet (OpenFOAM); 0 at 80 %, 1 at 100 %)
- layer: 0.90 (Ø40 hopper as re-cut in #413 (1.5 mm slit, 1.0 mm lips), pulsed: 2.0 layers a stroke (PR 355 DEM where simulated))
- frame: 1.00 (first mode 74.7 Hz with the full head, bolted (CalculiX); 0.5 at 40 Hz, 1 at 60 Hz)
- o2: 0.90 (O2 100-1000 ppm (purge CFD / pump-purge))

Lines with vendor, status and source: [`L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.csv`](L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c2.csv)
