# L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1

- Function score 0.794; weeks 4.9 / 7.4 / 15.4 (first print 2027-01-25 / 2027-02-10 / 2027-04-08, FT-1 FIRST COUPONS)
- All-in $62,949 / $80,436 / $99,030, with CB 154's facility work apart (R-FACILITY-APART); with it $66,909 / $89,951 / $126,750
- Safety: pass

## The levels

- **family**: assemble-only FT-1 family (quote; [desktop-lpbf/fast-track/lean/README.md](../../../../desktop-lpbf/fast-track/lean/README.md))
- **laser**: L1: used YLR-400-SM-EOS from OCO's store (the lean FT-1's laser) (quote; [desktop-lpbf/fast-track/parts.csv](../../../../desktop-lpbf/fast-track/parts.csv) L1; [desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv](../../../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv) row L1)
- **cooling**: building chilled water through a loop of its own (water-cooled lasers) (estimate; [desktop-lpbf/fast-track/cooling/README.md](../../../../desktop-lpbf/fast-track/cooling/README.md) ([#411](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/411), [PR 417](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/417)))
- **chamber**: stock 304 NEMA 4X box, argon flow purge (FT-1) (simulation; [desktop-lpbf/fast-track/README.md](../../../../desktop-lpbf/fast-track/README.md); analysis/out/cfd (purge CFD: 1000 ppm in ~3.1 min, 100 ppm in ~5 min))
- **bed**: Ø40 bed (the lean FT-1) (simulation; [desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv](../../../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv) row FT-1-d40)
- **d40_gas**: the gas run's Ø40 recipe at 47 L/min: 55 x 5 mm slot, deck as floor (OSH Cut) (simulation; [desktop-lpbf/pareto/gas-cfd/options.csv](../../../../desktop-lpbf/pareto/gas-cfd/options.csv) ([issue 389](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/389), [PR 397](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/397); OpenFOAM, GCI on the finest three meshes) GAS-D40-OPT-OSHCUT-47)
- **piston**: Thorlabs KMTS50E/M bundle, one O-ring (quote; [desktop-lpbf/fast-track/lean/README.md](../../../../desktop-lpbf/fast-track/lean/README.md) 'Piston stage: Thorlabs'; [desktop-lpbf/fast-track/analysis/out/fea/struct.md](../../../../desktop-lpbf/fast-track/analysis/out/fea/struct.md))
- **powder**: Ø40 hopper as re-cut in #413 (1.5 mm slit, 1.0 mm lips), pulsed (simulation; [desktop-lpbf/fast-track/README.md](../../../../desktop-lpbf/fast-track/README.md) §3.3 ([#413](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/413), [PR 418](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/418): AlSi10Mg 2.0 layers a stroke in the DEM); [desktop-lpbf/pareto/bed-recoater](../../../../desktop-lpbf/pareto/bed-recoater) ([issue 388](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/388): 2.2 layers at 30 um))
- **frame**: welded g4b gantry (chamber run CH-03) (estimate; [desktop-lpbf/pareto/chamber/options.csv](../../../../desktop-lpbf/pareto/chamber/options.csv) CH-03 (claude/pareto-chamber-20261212 fdffba3d): 74.7 Hz (CalculiX, an upper bound), $4,556/6,629/9,922 against CH-02's $4,105/5,479/7,537, 10/18/30 days)
- **route**: all made parts outside (lean variant 1) (quote; [desktop-lpbf/fast-track/lean/README.md](../../../../desktop-lpbf/fast-track/lean/README.md) variant 1; [desktop-lpbf/fast-track/lean/out/made-parts.csv](../../../../desktop-lpbf/fast-track/lean/out/made-parts.csv))
- **dump**: EKSMA 1 kW dump (out of stock; lean L9) (quote; [desktop-lpbf/fast-track/parts.csv](../../../../desktop-lpbf/fast-track/parts.csv) L9)
- **window**: Ø50.8 window, stack redrawn (quote; [desktop-lpbf/fast-track/parts.csv](../../../../desktop-lpbf/fast-track/parts.csv) L8; lean README cut path)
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
| Bought parts (listing prices) | $40,358 | $49,858 | $59,359 | lines below |
| Freight inside listing prices (not taxed) | $354 | $504 | $654 | lasers' and scan head's freight |
| Made parts (outside vendors) | $3,696 | $3,696 | $3,696 | [lean/out/made-parts.csv](../../../../desktop-lpbf/fast-track/lean/out/made-parts.csv) |
| Filament: 1 kg PC, 1 kg PETG | $41 | $49 | $57 | [lean/prices.csv](../../../../desktop-lpbf/fast-track/lean/prices.csv) |
| Argon refills and cylinder rental | $592 | $1,761 | $2,929 | lean_cost.argon_powder() at 27 L/min, x 1.75 for the nozzle's flow: 64-198 std m3 |
| AlSi10Mg powder | $70 | $132 | $194 | 400-825 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | $50 | $100 | $150 | estimate |
| Consumables | $100 | $200 | $300 | estimate |
| Shipping not in the listings (allowance) | $686 | $1,381 | $2,076 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $3,342 | $4,149 | $4,957 | on goods |
| BYU shop time at $65/h | $0 | $0 | $0 | 0.0 / 0.0 / 0.0 h |
| CB 154 circuits, estimate (*facility work*) | $300 | $600 | $1,200 | plan C: EL-CIRC-C ([desktop-lpbf/pareto/controls/options.csv](../../../../desktop-lpbf/pareto/controls/options.csv) (merged)) |
| Safety gate's fixes (SAF-BEAMCATCH, SAF-WIN-CAM, SAF-O2-STROBE), with tax and shipping | $448 | $462 | $490 | [desktop-lpbf/pareto/safety/options.csv](../../../../desktop-lpbf/pareto/safety/options.csv) (merged) |
| Safety gate's baseline items the lean FT-1 doesn't list (SAF-EXHAUST-RUN), with tax and shipping (*facility work*) | $300 | $800 | $2,000 | [desktop-lpbf/pareto/safety/options.csv](../../../../desktop-lpbf/pareto/safety/options.csv) (merged) |
| Filter-change bag-out kit less its scoop (SAF-BAGOUT's bags and butyl gloves; S18 has the scoop), estimate | $84 | $116 | $149 | [desktop-lpbf/pareto/safety/options.csv](../../../../desktop-lpbf/pareto/safety/options.csv) (merged) |
| Field evaluation by an approved agency (SAF-FIELD-EVAL), estimate (*facility work*) | $2,500 | $6,000 | $20,000 | [desktop-lpbf/pareto/safety/options.csv](../../../../desktop-lpbf/pareto/safety/options.csv) (merged); IFC 2024 319.3.2 |
| Cabinet power supplies, right-sized (EL-PSU-RIGHT), with tax | $397 | $420 | $525 | [desktop-lpbf/pareto/controls/options.csv](../../../../desktop-lpbf/pareto/controls/options.csv) (merged) EL-PSU-RIGHT |
| CB 154 cooling work: Facilities' chilled-water tie-in, estimate (*facility work*) | $500 | $1,250 | $2,000 | [desktop-lpbf/fast-track/cooling/README.md](../../../../desktop-lpbf/fast-track/cooling/README.md) §4 ([#411](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/411)): an allowance |
| Contingency, 10 % | $5,382 | $7,148 | $10,074 | not on labor |
| Used-laser risk allowance: used, with returns or a guarantee: time lost, price refunded (p = 0.15), estimate | $0 | $60 | $400 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $6,215 | $8,799 | $11,382 | 18.0-35.0 days x 8 h x 1, 16 h hand work, 17-42 h changes, 45 orders at 0.25-0.5 h (lean_cost.py's allowance), 18 h for the safety and circuit rows |
| Control cabinet build at $30/h: 50 / 82 / 139 h (controls run, estimate) | $1,494 | $2,466 | $4,158 | [desktop-lpbf/pareto/controls/hours.py](../../../../desktop-lpbf/pareto/controls/hours.py) and schedule.py (staged build, 2 people at 6 h a day; out/controls-schedule.json crew_sensitivity) |
| **All-in, facility work apart** | **$62,949** | **$80,436** | **$99,030** | |
| **With facility work** | **$66,909** | **$89,951** | **$126,750** | |

## Vendors (each line's vendor; how the order is bought)

| Vendor | Lines | Low | High | Bought by | Line ids |
|---|---:|---:|---:|---|---|
| Laservision USA | 1 | $7,099 | $12,598 | purchase order | S9 |
| McMaster | 20 | $3,610 | $5,308 | card, 2 orders by stage (day 0, day 5) | F1, H3, H4, G1, G3, G4, G7, G9, G10, G10d, E6, E8 ... |
| Thorlabs | 5 | $3,787 | $3,862 | card, 3 orders by stage (day 0, day 5, day 10) | S2, S7, S10, TH1, TH2 |
| Chilled-water loop parts | 1 | $3,500 | $3,500 | purchase order | L10w |
| McMaster (dust vacuum) | 1 | $0 | $3,190 | card (day 3) | S20 |
| Zaber | 3 | $3,162 | $3,162 | card | M1d, C5a, ZU1 |
| OCO Industrial (laser, LTL) | 1 | $2,400 | $2,700 | card | L1 |
| Xometry | 11 | $2,603 | $2,603 | made-part order $2,603: card | MK-02a, MK-03, MK-04, MK-05, MK-06a, MK-07, MK-09c, MK-10a, MK-10c, MK-15c, MK-22b |
| Solutions Direct | 2 | $1,694 | $2,500 | card | C6, E1 |
| 80/20 Inc. | 4 | $1,368 | $2,468 | card | L12, E4, C6b, B10 |
| welder (chamber run CH-03, estimate) | 1 | $451 | $2,385 | card | FRW |
| Uline | 11 | $1,539 | $2,040 | card | S11, S12, S13, S14, S16, S21, S22, S24, S26, S27, S28 |
| Kele | 2 | $1,216 | $1,938 | card | G6, S4 |
| Digi-Key | 9 | $1,511 | $1,742 | card | L7, L11, S1, S5, S6, C4, E7, S8, JB1 |
| eBay: scan head | 1 | $1,286 | $1,360 | eBay (card) | L3 |
| Global Industrial | 3 | $1,251 | $1,251 | card | S15, S17, B1 |
| OSH Cut | 16 | $1,029 | $1,029 | made-part order $1,029: card | MK-01, MK-02b, MK-02c, MK-02d, MK-02e, MK-08d, MK-08e, MK-09a, MK-09d, MK-09e, MK-09f, MK-12 ... |
| OSH Cut (fixturing plates) | 4 | $592 | $999 | card | B2, B5, B9, GZD40 |
| Digilent | 1 | $815 | $965 | card | C3 |
| TRC Electronics | 2 | $598 | $918 | card | L6, H2b |
| Safety Emporium | 1 | $796 | $796 | card | S19 |
| Alpha Omega | 1 | $0 | $791 | card | G8 |
| eBay: O2 analyzer | 1 | $650 | $780 | eBay (card) | G5 |
| EKSMA Optics | 1 | $526 | $676 | card | L9 |
| JMAC Supply | 1 | $670 | $670 | card | S23 |
| Refurbished PC seller | 1 | $415 | $600 | card | C1 |
| eBay: f-theta lens | 1 | $0 | $540 | eBay (card) | L4 |
| Edmund Optics | 1 | $345 | $445 | card | L8 |
| eBay: RTC4 card | 1 | $400 | $400 | eBay (card) | L5b |
| PartsSource | 1 | $387 | $387 | card | S18 |
| Local gas supplier | 1 | $100 | $300 | card | G2 |
| AutomationDirect | 1 | $256 | $276 | card | H5 |
| LulzBot | 1 | $120 | $180 | card | H1 |
| Adafruit | 1 | $100 | $140 | card | C2 |
| Glove bag seller | 1 | $117 | $130 | card | GB1 |
| Mouser | 1 | $114 | $129 | card | C5b |
| Hopper bits seller | 1 | $30 | $80 | card | M3 |
| Tameson | 1 | $20 | $61 | card | M1e |
| Safety sign seller | 1 | $20 | $60 | card | S25 |
| SendCutSend | 3 | $39 | $39 | made-part order $39: card | MK-08a, MK-08b, MK-08c |
| Woodcraft | 1 | $15 | $35 | card | B8 |
| JLC3DP | 2 | $26 | $26 | made-part order $26: card | MK-11a, MK-11b |
| lab | 1 | $0 | $0 | BYU (no purchase) | MK-03s |
| lab H2D | 2 | $0 | $0 | BYU (no purchase) | MK-17b, MK-18a |

Before tax and the shipping allowance. A vendor's order whose goods reach $3,201 at the high price is a purchase order (10-14 working days in the weeks): a card's $3,500 less tax and $60 of shipping (lean_cost.py). R-CARDS-POS in requirements.md also tries each card order with its shipping allowance's ends, so an order just under the limit here can show there as on the edge. A vendor whose bought lines across stages reach the limit orders one stage at a time, a week apart (mock_orders.py's STAGGER: S1 and S2 on day 0, FT-0 on day 5, FT-1 on day 10), so each order stays on a card; the table lists those days, and the day of a line ordered on its own later (S20). A vendor with both made-part and T3 orders takes them as one card order while they fit; if not, the T3 pieces go a week later as their own card order (evaluate.STAGGER_WD), or on a PO if they alone are over. Prices of the T3 pieces on a mixed route are the outsourced-parts run's per-piece quotes; the all-in carries the set as its level's lump sum.

## BYU-side work

- The lab crew's hours in all: 257 / 375 / 518 h at $30/h, of which:
  - assembly, commissioning, orders and hand work: 207 / 293 / 379 h (18.0-35.0 days x 8 h x 1, 16 h hand work, 17-42 h changes, 45 orders at 0.25-0.5 h (lean_cost.py's allowance), 18 h for the safety and circuit rows)
  - the control cabinet build: 50 / 82 / 139 h (controls run, estimate)
- BYU shop: 0.0 / 0.0 / 0.0 h at $65/h
- Made by BYU's own hands, not bought: MK-03s Macor standoffs (4) (lab, hand: diamond saw, drill, lap (H4's Macor rod)); MK-17b FT-0 lead terminal bracket under the gland (bent sheet) (lab H2D, printed on the H2D (PC)); MK-18a Guide-laser target stand (lab H2D, printed on the H2D (PC))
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
- process: 1.00 (400 W: 13.65 cm3/h AlSi10Mg at the 76 um spot against the 13.65 cm3/h the head's speed allows ([configurations.csv](../../../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv), simulated process window))
- shear: 0.99 (peak bed shear 0.095-0.095 Pa against 0.118 Pa (OpenFOAM, [configurations.csv](../../../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv)); 1 at <= 80 %, 0 at >= 120 %)
- sheet: 1.00 (100.0 % of the bed at >= 2.5 m/s (OpenFOAM); 1 at >= 80 %)
- fume: 1.00 (100 % of the fume caught at the outlet (OpenFOAM); 0 at 80 %, 1 at 100 %)
- layer: 0.90 (Ø40 hopper as re-cut in [#413](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/413) (1.5 mm slit, 1.0 mm lips), pulsed: 2.0 layers a stroke ([PR 355](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/355) DEM where simulated))
- frame: 1.00 (first mode 74.7 Hz with the full head, bolted (CalculiX); 0.5 at 40 Hz, 1 at 60 Hz)
- o2: 0.90 (O2 100-1000 ppm (purge CFD / pump-purge))

Lines with vendor, status and source: [`L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.csv`](L1-box-d40-gasr47-thor-slit15-welded-outside-eksma-d508-circC-fepre-c1.csv)
