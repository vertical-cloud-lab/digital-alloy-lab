# L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1

- Function score 0.979; weeks 5.3 / 8.1 / 16.4 (first print 2027-01-27 / 2027-02-16 / 2027-04-15, FT-1 FIRST BARS)
- All-in $69,669 / $88,885 / $109,206, with CB 154's facility work apart (R-FACILITY-APART); with it $73,629 / $98,400 / $136,926
- Safety: pass

## The levels

- **family**: assemble-only FT-1 family (quote; [desktop-lpbf/fast-track/lean/README.md](../../../../desktop-lpbf/fast-track/lean/README.md))
- **laser**: L1: used YLR-400-SM-EOS from OCO's store (the lean FT-1's laser) (quote; [desktop-lpbf/fast-track/parts.csv](../../../../desktop-lpbf/fast-track/parts.csv) L1; [desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv](../../../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv) row L1)
- **cooling**: building chilled water through a loop of its own (water-cooled lasers) (estimate; [desktop-lpbf/fast-track/cooling/README.md](../../../../desktop-lpbf/fast-track/cooling/README.md) ([#411](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/411), [PR 417](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/417)))
- **chamber**: stock 304 NEMA 4X box, argon flow purge (FT-1) (simulation; [desktop-lpbf/fast-track/README.md](../../../../desktop-lpbf/fast-track/README.md); analysis/out/cfd (purge CFD: 1000 ppm in ~3.1 min, 100 ppm in ~5 min))
- **bed**: Ø40 coupons, then the T3 bed (FT-1T3 as planned) (simulation; [desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv](../../../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv) row FT-1T3)
- **t3_route**: T3 pieces, cheapest mix of vendors (outsourced-parts run) (quote; [desktop-lpbf/pareto/outsourced-parts/options.csv](../../../../desktop-lpbf/pareto/outsourced-parts/options.csv) (claude/pareto-outsourced-parts-20261212 c80cb04a): the 14 T3 pieces at the cheapest safe route each: $1,631-1,773, in hand by working day 17-18)
- **t3_gas**: the gas run's T3 recipe at 110 L/min: 128 x 5 mm slot, deck as floor, laser-cut stack (OSH Cut) (simulation; [desktop-lpbf/pareto/gas-cfd/options.csv](../../../../desktop-lpbf/pareto/gas-cfd/options.csv) ([issue 389](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/389), [PR 397](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/397); OpenFOAM, GCI on the finest three meshes) GAS-T3-OPT-PERF-LASER-110)
- **piston**: Thorlabs KMTS50E/M bundle, one O-ring (quote; [desktop-lpbf/fast-track/lean/README.md](../../../../desktop-lpbf/fast-track/lean/README.md) 'Piston stage: Thorlabs'; [desktop-lpbf/fast-track/analysis/out/fea/struct.md](../../../../desktop-lpbf/fast-track/analysis/out/fea/struct.md))
- **powder**: Ø40 hopper as re-cut in #413 (1.5 mm slit, 1.0 mm lips), pulsed (simulation; [desktop-lpbf/fast-track/README.md](../../../../desktop-lpbf/fast-track/README.md) §3.3 ([#413](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/413), [PR 418](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/418): AlSi10Mg 2.0 layers a stroke in the DEM); [desktop-lpbf/pareto/bed-recoater](../../../../desktop-lpbf/pareto/bed-recoater) ([issue 388](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/388): 2.2 layers at 30 um))
- **frame**: welded g4b gantry (chamber run CH-03) (estimate; [desktop-lpbf/pareto/chamber/options.csv](../../../../desktop-lpbf/pareto/chamber/options.csv) CH-03 (claude/pareto-chamber-20261212 fdffba3d): 74.7 Hz (CalculiX, an upper bound), $4,556/6,629/9,922 against CH-02's $4,105/5,479/7,537, 10/18/30 days)
- **route**: all made parts outside (lean variant 1) (quote; [desktop-lpbf/fast-track/lean/README.md](../../../../desktop-lpbf/fast-track/lean/README.md) variant 1; [desktop-lpbf/fast-track/lean/out/made-parts.csv](../../../../desktop-lpbf/fast-track/lean/out/made-parts.csv))
- **dump**: EKSMA 1 kW dump (out of stock; lean L9) (quote; [desktop-lpbf/fast-track/parts.csv](../../../../desktop-lpbf/fast-track/parts.csv) L9)
- **window**: Ø100 window stack (as drawn) (quote; [desktop-lpbf/fast-track/parts.csv](../../../../desktop-lpbf/fast-track/parts.csv) L8b)
- **circuits**: plan C: laser on 1PA-3,5 at 208 V (receptacle changed), cabinet on 1PA-12: no new circuit (estimate; [desktop-lpbf/pareto/controls/options.csv](../../../../desktop-lpbf/pareto/controls/options.csv) (claude/pareto-controls-20261212) EL-CIRC-C / EL-CIRC-C; controls options.csv EL-CIRC-C lead 14 days (receptacle change); gate CIRCUIT_CONFIRM 0.5/1/2)
- **field_eval**: field evaluation booked during procurement for the week after assembly (estimate; [desktop-lpbf/pareto/safety/gate.py](../../../../desktop-lpbf/pareto/safety/gate.py), options.csv (claude/pareto-safety-20261212) NEED_WEEKS FIELD_EVAL_PREBOOKED 0.5/1.5/6 weeks; SAF-FIELD-EVAL $2,500/$6,000/$20,000 (safety options.csv))
- **site**: Class D extinguisher and room O2 monitor bought (S3, S4) (quote; [desktop-lpbf/fast-track/parts.csv](../../../../desktop-lpbf/fast-track/parts.csv) S3, S4)
- **handling**: glove bag (AtmosBag) (quote; [lean/prices.csv](../../../../desktop-lpbf/fast-track/lean/prices.csv) glove_bag)
- **cylinder**: wall bracket and chain (estimate; lean README cut path)
- **pump**: sample pump for the trace analyzer (G8) (quote; [desktop-lpbf/fast-track/parts.csv](../../../../desktop-lpbf/fast-track/parts.csv) G8)
- **controls**: RTC4 PCIe in a refurbished tower (quote; [lean/prices.csv](../../../../desktop-lpbf/fast-track/lean/prices.csv) refurb_pc)
- **monitoring**: monitoring deferred (glands and spaces kept) (quote; [desktop-lpbf/fast-track/lean/README.md](../../../../desktop-lpbf/fast-track/lean/README.md))
- **crew**: one person on each assembly day (estimate; [desktop-lpbf/fast-track/lean/README.md](../../../../desktop-lpbf/fast-track/lean/README.md))

## The price's lines (low / expected / high)

Lines marked *facility work* are CB 154's: the circuits, the cooling work, the exhaust run and the field evaluation. The all-in leaves them out, as R-FACILITY-APART asks; the 10 % contingency covers them too, so its facility share is left out of the all-in as well.

| Line | Low | Expected | High | Note |
|---|---:|---:|---:|---|
| Bought parts (listing prices) | $43,138 | $53,665 | $64,191 | lines below |
| Freight inside listing prices (not taxed) | $354 | $504 | $654 | lasers' and scan head's freight |
| Made parts (outside vendors) | $5,327 | $5,398 | $5,469 | [lean/out/made-parts.csv](../../../../desktop-lpbf/fast-track/lean/out/made-parts.csv); T3 pieces: the outsourced-parts run's cheapest quote for each piece ([desktop-lpbf/pareto/outsourced-parts/out/best.csv](../../../../desktop-lpbf/pareto/outsourced-parts/out/best.csv)) |
| Filament: 1 kg PC, 1 kg PETG | $41 | $49 | $57 | [lean/prices.csv](../../../../desktop-lpbf/fast-track/lean/prices.csv) |
| Argon refills and cylinder rental | $1,336 | $2,490 | $3,644 | T3 at 110 L/min: 5 builds at 19.1-19.6 m3 ([configurations.csv](../../../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv) argon_per_build_m3 at 86 L/min, scaled by the flow) + commissioning; 128-246 std m3 (estimate) |
| AlSi10Mg powder | $140 | $264 | $388 | 1055-1681 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | $50 | $100 | $150 | estimate |
| Consumables | $100 | $200 | $300 | estimate |
| Shipping not in the listings (allowance) | $716 | $1,456 | $2,196 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $3,731 | $4,624 | $5,517 | on goods |
| BYU shop time at $65/h | $0 | $0 | $0 | 0.0 / 0.0 / 0.0 h |
| CB 154 circuits, estimate (*facility work*) | $300 | $600 | $1,200 | plan C: EL-CIRC-C ([desktop-lpbf/pareto/controls/options.csv](../../../../desktop-lpbf/pareto/controls/options.csv) (merged)) |
| Safety gate's fixes (SAF-BEAMCATCH, SAF-WIN-CAM, SAF-O2-STROBE), with tax and shipping | $448 | $462 | $490 | [desktop-lpbf/pareto/safety/options.csv](../../../../desktop-lpbf/pareto/safety/options.csv) (merged) |
| Safety gate's baseline items the lean FT-1 doesn't list (SAF-EXHAUST-RUN), with tax and shipping (*facility work*) | $300 | $800 | $2,000 | [desktop-lpbf/pareto/safety/options.csv](../../../../desktop-lpbf/pareto/safety/options.csv) (merged) |
| Filter-change bag-out kit less its scoop (SAF-BAGOUT's bags and butyl gloves; S18 has the scoop), estimate | $84 | $116 | $149 | [desktop-lpbf/pareto/safety/options.csv](../../../../desktop-lpbf/pareto/safety/options.csv) (merged) |
| Field evaluation by an approved agency (SAF-FIELD-EVAL), estimate (*facility work*) | $2,500 | $6,000 | $20,000 | [desktop-lpbf/pareto/safety/options.csv](../../../../desktop-lpbf/pareto/safety/options.csv) (merged); IFC 2024 319.3.2 |
| Cabinet power supplies, right-sized (EL-PSU-RIGHT), with tax | $397 | $420 | $525 | [desktop-lpbf/pareto/controls/options.csv](../../../../desktop-lpbf/pareto/controls/options.csv) (merged) EL-PSU-RIGHT |
| CB 154 cooling work: Facilities' chilled-water tie-in, estimate (*facility work*) | $500 | $1,250 | $2,000 | [desktop-lpbf/fast-track/cooling/README.md](../../../../desktop-lpbf/fast-track/cooling/README.md) §4 ([#411](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/411)): an allowance |
| Contingency, 10 % | $5,946 | $7,840 | $10,893 | not on labor |
| Used-laser risk allowance: used, with returns or a guarantee: time lost, price refunded (p = 0.15), estimate | $0 | $60 | $400 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $6,726 | $9,636 | $12,546 | 20.0-40.0 days x 8 h x 1, 20 h hand work, 14-36 h changes, 48 orders at 0.25-0.5 h (lean_cost.py's allowance), 18 h for the safety and circuit rows |
| Control cabinet build at $30/h: 50 / 82 / 139 h (controls run, estimate) | $1,494 | $2,466 | $4,158 | [desktop-lpbf/pareto/controls/hours.py](../../../../desktop-lpbf/pareto/controls/hours.py) and schedule.py (staged build, 2 people at 6 h a day; out/controls-schedule.json crew_sensitivity) |
| **All-in, facility work apart** | **$69,669** | **$88,885** | **$109,206** | |
| **With facility work** | **$73,629** | **$98,400** | **$136,926** | |

## Vendors (each line's vendor; how the order is bought)

| Vendor | Lines | Low | High | Bought by | Line ids |
|---|---:|---:|---:|---|---|
| Laservision USA | 1 | $7,099 | $12,598 | purchase order | S9 |
| McMaster | 23 | $4,387 | $6,548 | card, 3 orders by stage (day 0, day 5, day 10) | F1, H3, H4, G1, G3, G4, G7, G9, G10, G10d, E6, E8 ... |
| Thorlabs | 5 | $3,787 | $3,862 | card, 3 orders by stage (day 0, day 5, day 10) | S2, S7, S10, TH1, TH2 |
| Xometry | 16 | $3,702 | $3,702 | made-part order $2,603: card; T3 pieces $1,099: its own card order a week after the made-part order | MK-02a, MK-03, MK-04, MK-05, MK-06a, MK-07, MK-09c, MK-10a, MK-10c, MK-15c, MK-22b, MK-06c ... |
| Chilled-water loop parts | 1 | $3,500 | $3,500 | purchase order | L10w |
| McMaster (dust vacuum) | 1 | $0 | $3,190 | card (day 3) | S20 |
| Zaber | 3 | $3,162 | $3,162 | card | M1d, C5a, ZU1 |
| OCO Industrial (laser, LTL) | 1 | $2,400 | $2,700 | card | L1 |
| Solutions Direct | 2 | $1,694 | $2,500 | card | C6, E1 |
| 80/20 Inc. | 4 | $1,368 | $2,468 | card | L12, E4, C6b, B10 |
| welder (chamber run CH-03, estimate) | 1 | $451 | $2,385 | card | FRW |
| Uline | 11 | $1,539 | $2,040 | card | S11, S12, S13, S14, S16, S21, S22, S24, S26, S27, S28 |
| Kele | 2 | $1,216 | $1,938 | card | G6, S4 |
| Digi-Key | 9 | $1,511 | $1,742 | card | L7, L11, S1, S5, S6, C4, E7, S8, JB1 |
| eBay: scan head | 1 | $1,286 | $1,360 | eBay (card) | L3 |
| Global Industrial | 3 | $1,251 | $1,251 | card | S15, S17, B1 |
| Wire-EDM shop | 1 | $350 | $1,250 | card | F1e |
| OSH Cut (fixturing plates) | 4 | $739 | $1,227 | card | B2, B5, B9, GZT3 |
| Edmund Optics | 1 | $1,041 | $1,150 | card | L8b |
| OSH Cut | 18 | $1,101 | $1,101 | made-part order $1,029: card; T3 pieces $72: with the made-part order (one card order) | MK-01, MK-02b, MK-02c, MK-02d, MK-02e, MK-08d, MK-08e, MK-09a, MK-09d, MK-09e, MK-09f, MK-12 ... |
| Local gas supplier | 2 | $360 | $1,000 | card | G2, G2b |
| Digilent | 1 | $815 | $965 | card | C3 |
| TRC Electronics | 2 | $598 | $918 | card | L6, H2b |
| Safety Emporium | 1 | $796 | $796 | card | S19 |
| Alpha Omega | 1 | $0 | $791 | card | G8 |
| eBay: O2 analyzer | 1 | $650 | $780 | eBay (card) | G5 |
| EKSMA Optics | 1 | $526 | $676 | card | L9 |
| JMAC Supply | 1 | $670 | $670 | card | S23 |
| Refurbished PC seller | 1 | $415 | $600 | card | C1 |
| eBay: f-theta lens | 1 | $0 | $540 | eBay (card) | L4 |
| Global Test Supply | 1 | $390 | $467 | card | G1b |
| LulzBot | 2 | $280 | $420 | card | H1, H1t3 |
| eBay: RTC4 card | 1 | $400 | $400 | eBay (card) | L5b |
| PartsSource | 1 | $387 | $387 | card | S18 |
| AutomationDirect | 1 | $256 | $276 | card | H5 |
| JLCCNC | 2 | $151 | $151 | T3 pieces $151: card | MK-27a, MK-27c |
| Adafruit | 1 | $100 | $140 | card | C2 |
| Glove bag seller | 1 | $117 | $130 | card | GB1 |
| Mouser | 1 | $114 | $129 | card | C5b |
| SendCutSend | 8 | $81 | $81 | made-part order $39: card; T3 pieces $42: with the made-part order (one card order) | MK-08a, MK-08b, MK-08c, MK-28a, MK-28b, MK-28c, MK-28d, MK-30 |
| Hopper bits seller | 1 | $30 | $80 | card | M3 |
| Tameson | 1 | $20 | $61 | card | M1e |
| Safety sign seller | 1 | $20 | $60 | card | S25 |
| Woodcraft | 1 | $15 | $35 | card | B8 |
| JLC3DP | 2 | $26 | $26 | made-part order $26: card | MK-11a, MK-11b |
| lab | 2 | $0 | $0 | BYU (no purchase) | MK-03s, MK-24s |
| lab H2D | 2 | $0 | $0 | BYU (no purchase) | MK-17b, MK-18a |

Before tax and the shipping allowance. A vendor's order whose goods reach $3,201 at the high price is a purchase order (10-14 working days in the weeks): a card's $3,500 less tax and $60 of shipping (lean_cost.py). R-CARDS-POS in requirements.md also tries each card order with its shipping allowance's ends, so an order just under the limit here can show there as on the edge. A vendor whose bought lines across stages reach the limit orders one stage at a time, a week apart (mock_orders.py's STAGGER: S1 and S2 on day 0, FT-0 on day 5, FT-1 on day 10), so each order stays on a card; the table lists those days, and the day of a line ordered on its own later (S20). A vendor with both made-part and T3 orders takes them as one card order while they fit; if not, the T3 pieces go a week later as their own card order (evaluate.STAGGER_WD), or on a PO if they alone are over. Prices of the T3 pieces on a mixed route are the outsourced-parts run's per-piece quotes; the all-in carries the set as its level's lump sum.

## BYU-side work

- The lab crew's hours in all: 274 / 403 / 557 h at $30/h, of which:
  - assembly, commissioning, orders and hand work: 224 / 321 / 418 h (20.0-40.0 days x 8 h x 1, 20 h hand work, 14-36 h changes, 48 orders at 0.25-0.5 h (lean_cost.py's allowance), 18 h for the safety and circuit rows)
  - the control cabinet build: 50 / 82 / 139 h (controls run, estimate)
- BYU shop: 0.0 / 0.0 / 0.0 h at $65/h
- Made by BYU's own hands, not bought: MK-03s Macor standoffs (4) (lab, hand: diamond saw, drill, lap (H4's Macor rod)); MK-17b FT-0 lead terminal bracket under the gland (bent sheet) (lab H2D, printed on the H2D (PC)); MK-18a Guide-laser target stand (lab H2D, printed on the H2D (PC)); MK-24s Macor standoffs for the T3 well block, cut by hand from H4's (lab, T3 (hand work, 2.3 h))
- BYU Facilities (not the lab crew; in the price as facility work): plan C: laser on 1PA-3,5 at 208 V (receptacle changed), cabinet on 1PA-12: no new circuit; Facilities' chilled-water tie-in (the loop's own parts, L10w, are a lab order inside the all-in); the building exhaust run (SAF-EXHAUST-RUN)
- Outside agency: field evaluation booked during procurement for the week after assembly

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

- cabinet wired: heaters, O2, gas (controls run): parts in: day 9
- cabinet wired: heaters, O2, gas (controls run): day 14.3
- the rest of the cabinet (controls run): day 20.6
- FT-1 re-commission: day 22.6
- GATE: field evaluation by an approved agency (IFC 319.3.2): day 52.5
- FT-0 FIRST TRACKS: day 54.5
- FT-1 powder layers: dose, spread, pads: day 59.5
- FT-1 FIRST COUPONS: day 64.5
- FT-1T3 bed in, 86 L/min commissioning: day 67.5
- FT-1 FIRST BARS: day 69.5

## Function sub-scores

- coupon: 1.00 (three sub-size ASTM E8 flat bars a build (11 mm tall blanks))
- process: 1.00 (400 W: 13.65 cm3/h AlSi10Mg at the 76 um spot against the 13.65 cm3/h the head's speed allows ([configurations.csv](../../../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv), simulated process window))
- shear: 1.00 (peak bed shear 0.094-0.094 Pa against 0.118 Pa (OpenFOAM, [configurations.csv](../../../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv)); 1 at <= 80 %, 0 at >= 120 %)
- sheet: 1.00 (100.0 % of the bed at >= 2.5 m/s (OpenFOAM); 1 at >= 80 %)
- fume: 1.00 (100 % of the fume caught at the outlet (OpenFOAM); 0 at 80 %, 1 at 100 %)
- layer: 0.90 (Ø40 hopper as re-cut in [#413](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/413) (1.5 mm slit, 1.0 mm lips), pulsed: 2.0 layers a stroke ([PR 355](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/355) DEM where simulated))
- frame: 1.00 (first mode 74.7 Hz with the full head, bolted (CalculiX); 0.5 at 40 Hz, 1 at 60 Hz)
- o2: 0.90 (O2 100-1000 ppm (purge CFD / pump-purge))

Lines with vendor, status and source: [`L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.csv`](L1-box-d40_then_t3-mix_cheap-gasr110-thor-slit15-welded-outside-eksma-d100-circC-fepre-c1.csv)
