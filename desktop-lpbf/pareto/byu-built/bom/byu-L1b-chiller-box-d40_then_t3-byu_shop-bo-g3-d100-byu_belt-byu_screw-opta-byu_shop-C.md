# Cheapest safe design that prints E8 bars: `byu-L1b-chiller-box-d40_then_t3-byu_shop-bo-g3-d100-byu_belt-byu_screw-opta-byu_shop-C`

- **Purchases $29,789 / $36,947 / $47,949** (low / expected / high), with CB 154's facility work apart: $3,600 / $8,650 / $25,200.
- Chance the purchases come in at or under $35,000: 1% with every price independent, 23% with half of each price's draw shared (Monte Carlo, each price drawn over its range with its mean on the expected price; median $36,944).
- Function score 0.844; prints E8 bars: yes.
- **Student hours 420 / 735 / 1313; weeks to first print 8.1 / 19.7 / 48.9** (first print 2027-02-16 / 2027-05-07 / 2027-11-29, at FT-1 FIRST BARS).
- Safety gate: pass (strict), pass (optimistic).
- Hours by kind (expected): assembly 328 h, machining 155 h, cabinet 136 h, BYU builds 68 h, orders, redraws, paperwork 49 h.

Owned items counted at $0 that need a check first (inventory.csv):

- G1: Read its make, CGA fitting and range: if it is a CGA-580 flowmeter regulator to at least 70 scfh it is G1; otherwise buy G1 ($330). Not G1b (86 L/min).
- S13: Each LPBF operator must already be fit-tested on one of these masks (they are the atomizer's), and the label must show NIOSH P100 approval; otherwise buy S13 and S14 ($131: two half masks and three filter packs).
- S14: Each LPBF operator must already be fit-tested on one of these masks (they are the atomizer's), and the label must show NIOSH P100 approval; otherwise buy S13 and S14 ($131: two half masks and three filter packs).
- S20: Two checks. Read the nameplate: it must list Class II, Division 1, Group E (with the hose and wands it is used with). And get Nilfisk's written approval for AlSi10Mg: its spec sheet footnotes Group E with '* Collection of commercial alloys is subject to individual approval by our application engineer'. If either fails, buy S20 ($3,190, in the high end).

## The levels

- **family**: assemble-only FT-1 family (quote; [desktop-lpbf/fast-track/lean/README.md](../../../../desktop-lpbf/fast-track/lean/README.md))
- **laser**: L1b: YLR-200-SM-EOS refurbished by IPG; its plate reads 230 VAC 10 A (quote; [desktop-lpbf/fast-track/parts.csv](../../../../desktop-lpbf/fast-track/parts.csv) L1b; [desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv](../../../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv) row L1b)
- **cooling**: TEYU CW-6000DN chiller on its own circuit (the fallback) (estimate; [desktop-lpbf/fast-track/cooling/README.md](../../../../desktop-lpbf/fast-track/cooling/README.md) ([#411](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/411), [PR 417](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/417)))
- **chamber**: stock 304 NEMA 4X box, argon flow purge (FT-1) (simulation; [desktop-lpbf/fast-track/README.md](../../../../desktop-lpbf/fast-track/README.md); analysis/out/cfd (purge CFD: 1000 ppm in ~3.1 min, 100 ppm in ~5 min))
- **bed**: Ø40 coupons, then the T3 bed (FT-1T3 as planned) (simulation; [desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv](../../../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv) row FT-1T3)
- **t3_route**: T3 pieces in BYU's shop (estimate; [desktop-lpbf/fast-track/fab/out/xometry-quotes.csv](../../../../desktop-lpbf/fast-track/fab/out/xometry-quotes.csv) in_house_h_low/expected/high for the T3 pieces (FreeCAD CAM + [PR 266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266) allowances))
- **t3_gas**: best of the T3 gas BO's cases (bo06-1): 90.4 L/min, slot 5 mm, collector opening 7.92 mm, 4 screens (simulation; [desktop-lpbf/pareto/front/bo_t3gas/runs.csv](../../../../desktop-lpbf/pareto/front/bo_t3gas/runs.csv) case bo06-1 (OpenFOAM, coarse mesh) and its medium- and fine-mesh re-runs in bo_t3gas/meshcheck.jsonl; shear as the range over the two finest meshes)
- **piston**: BYU-built ball-screw piston stage (estimate; [desktop-lpbf/pareto/byu-built/research/stage_parts.csv](../../../../desktop-lpbf/pareto/byu-built/research/stage_parts.csv) B; load from [desktop-lpbf/pareto/bed-recoater/options.csv](../../../../desktop-lpbf/pareto/bed-recoater/options.csv) worst_load_N_by_plate (D40 20.3 N, T3 33.1 N))
- **powder**: Ø40 hopper as re-cut in #413 (1.5 mm slit, 1.0 mm lips), pulsed (simulation; [desktop-lpbf/fast-track/README.md](../../../../desktop-lpbf/fast-track/README.md) §3.3 ([#413](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/413), [PR 418](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/418): AlSi10Mg 2.0 layers a stroke in the DEM); [desktop-lpbf/pareto/bed-recoater](../../../../desktop-lpbf/pareto/bed-recoater) ([issue 388](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/388): 2.2 layers at 30 um))
- **frame**: gantry as drawn (g3) (simulation; [desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv](../../../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv) struct_f1_full_head_Hz (CalculiX, bolted joints))
- **route**: flat parts outside, the rest in BYU's shop (lean variant 2) (estimate; [desktop-lpbf/fast-track/lean/README.md](../../../../desktop-lpbf/fast-track/lean/README.md) variant 2; [flat/out/hours_flat.json](../../../../desktop-lpbf/fast-track/flat/out/hours_flat.json))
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
- **crew**: two people on each assembly day (estimate; lean README: CREW = 2 adds about $6,400)
- **recoater**: BYU-built belt stage on an MGN12 rail (estimate; [desktop-lpbf/pareto/byu-built/research/stage_parts.csv](../../../../desktop-lpbf/pareto/byu-built/research/stage_parts.csv) A1; hours: CAD 6-12, brackets 3-6, assembly 3-6, ftctl backend 4-16 (controls run CTL-SW-STAGE-LX: 12 h))
- **frame_src**: frame cut and tapped by 80/20 (as drawn) (quote; [desktop-lpbf/fast-track/parts.csv](../../../../desktop-lpbf/fast-track/parts.csv) E4)
- **heater**: generic 24 V 50 W cartridges with spares (quote; [desktop-lpbf/pareto/byu-built/research/stage_parts.csv](../../../../desktop-lpbf/pareto/byu-built/research/stage_parts.csv) group D)
- **cab**: Dold LG5925 relay and IDEM INCH switches (the safety run's cheaper picks) (quote; [desktop-lpbf/pareto/controls/options.csv](../../../../desktop-lpbf/pareto/controls/options.csv) CTL-SAFE-LG5925, CTL-ILK-INCH)
- **io**: Arduino Opta micro PLC as the I/O node (estimate; [desktop-lpbf/pareto/controls/options.csv](../../../../desktop-lpbf/pareto/controls/options.csv) CTL-IO-OPTA: 50.2 h against 31.5 h)
- **shop**: students and the ME Prototyping Lab's assistants (no fee; make_buy.csv) (estimate; research/shops.csv: ME Prototyping Lab)
- **owned**: also owned equipment that needs a check (nameplate, fit test) at $0; its bought price in the high end (estimate; inventory.csv)
- **tax**: BYU's exemption: no tax on purchase orders and on orders of $1,000 or more; card orders under $1,000 taxed (estimate; BYU Financial Services, sales tax pages)
- **well**: well block left unheated: one heater zone, the bore drawn 0.12 mm longer (bed-recoater BR-H-STOCK) (estimate; [desktop-lpbf/pareto/bed-recoater/options.csv](../../../../desktop-lpbf/pareto/bed-recoater/options.csv) BR-H-STOCK-D40, BR-H-STOCK-T3; [desktop-lpbf/pareto/bed-recoater/README.md](../../../../desktop-lpbf/pareto/bed-recoater/README.md) answers 1 and 7)
- **edm**: T3 bore on PF Manufacturing Shop's wire EDM at $65/h (estimate; [desktop-lpbf/fast-track/parts.csv](../../../../desktop-lpbf/fast-track/parts.csv) F1e (wire time); [desktop-lpbf/pareto/byu-built/research/shops.csv](../../../../desktop-lpbf/pareto/byu-built/research/shops.csv) (PF Manufacturing Shop: wire EDM, $65/h academic when last published))

## Purchases

| Row | Low | Expected | High | Basis |
|---|---:|---:|---:|---|
| Bought parts (listing prices) | $25,767 | $31,150 | $36,532 | lines below |
| Freight inside listing prices (not taxed) | $54 | $54 | $54 | lasers' and scan head's freight |
| Made parts outside (make_buy.csv: flat pieces, sealing faces and H7 bores; 4 vendors) | $1,288 | $1,328 | $1,388 | [desktop-lpbf/pareto/outsourced-parts/out/best.csv](../../../../desktop-lpbf/pareto/outsourced-parts/out/best.csv) quotes, shipping allowance; [desktop-lpbf/pareto/byu-built/make_buy.csv](../../../../desktop-lpbf/pareto/byu-built/make_buy.csv) stock_usd |
| Filament: 1 kg PC, 1 kg PETG | $41 | $49 | $57 | [lean/prices.csv](../../../../desktop-lpbf/fast-track/lean/prices.csv) |
| Argon refills and cylinder rental | $346 | $1,170 | $1,994 | T3 at 90.4 L/min: 1 builds at 15.7-16.1 m3 ([configurations.csv](../../../../desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv) argon_per_build_m3 at 86 L/min, scaled by the flow) + commissioning; 43-136 std m3 (estimate) |
| AlSi10Mg powder | $70 | $132 | $194 | 451-896 g for commissioning and 1 builds |
| Powder's hazmat freight (not taxed) | $50 | $100 | $150 | estimate |
| Consumables | $100 | $200 | $300 | estimate |
| Shipping not in the listings (allowance) | $281 | $639 | $996 | lean_cost.SHIP_EST a vendor order |
| Safety gate's fixes (SAF-BEAMCATCH, SAF-WIN-CAM, SAF-O2-STROBE), with tax and shipping | $448 | $462 | $490 | [desktop-lpbf/pareto/safety/options.csv](../../../../desktop-lpbf/pareto/safety/options.csv) (merged) |
| Filter-change bag-out kit less its scoop (SAF-BAGOUT's bags and butyl gloves; S18 has the scoop), estimate | $84 | $116 | $149 | [desktop-lpbf/pareto/safety/options.csv](../../../../desktop-lpbf/pareto/safety/options.csv) (merged) |
| Cabinet power supplies, right-sized, all on DIN rail (EL-PSU-RIGHT-DIN), with tax | $287 | $303 | $378 | [desktop-lpbf/pareto/controls/options.csv](../../../../desktop-lpbf/pareto/controls/options.csv) EL-PSU-RIGHT-DIN |
| Tooling for BYU's machining: end mills, taps, inserts, saw blades (estimate) | $150 | $300 | $500 | the shops' own tools for the rest; stock is in F1 and F1t |
| Owned items bought after all (a check fails): high end only | $0 | $0 | $3,655 | G1; S13; S14; S20 |
| Sales tax (as BYU pays it) | $822 | $944 | $1,111 | 7.45 % on card orders under $1,000 (tested at each end), on tooling and on argon, powder, filament and consumables; none on purchase orders or orders of $1,000 or more (BYU's certificate) |
| **Total** | **$29,789** | **$36,947** | **$47,949** | |

## Kept apart (not purchases)

| Row | Low | Expected | High | Basis |
|---|---:|---:|---:|---|
| CB 154 circuits, estimate | $300 | $600 | $1,200 | plan C: EL-CIRC-C ([desktop-lpbf/pareto/controls/options.csv](../../../../desktop-lpbf/pareto/controls/options.csv) (merged)) |
| Safety gate's baseline items the lean FT-1 doesn't list (SAF-EXHAUST-RUN), with tax and shipping | $300 | $800 | $2,000 | [desktop-lpbf/pareto/safety/options.csv](../../../../desktop-lpbf/pareto/safety/options.csv) (merged) |
| Field evaluation by an approved agency (SAF-FIELD-EVAL), estimate | $2,500 | $6,000 | $20,000 | [desktop-lpbf/pareto/safety/options.csv](../../../../desktop-lpbf/pareto/safety/options.csv) (merged); IFC 2024 319.3.2 |
| CB 154 cooling work: a dedicated 20 A circuit for the chiller, estimate | $500 | $1,250 | $2,000 | [desktop-lpbf/fast-track/cooling/README.md](../../../../desktop-lpbf/fast-track/cooling/README.md) §4 ([#411](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/411)): an allowance |
| Contingency, 10 % of the purchases and the facility work | $3,339 | $4,560 | $7,315 | kept apart, not on labor |
| Used-laser risk allowance: used, with returns or a guarantee: time lost, price refunded (p = 0.15), estimate | $0 | $60 | $400 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $7,439 | $10,724 | $14,009 | 13.0-26.0 days x 8 h x 2, 11 h hand work, 1-3 h changes, 36 orders at 0.25-0.5 h (lean_cost.py's allowance), 18 h for the safety and circuit rows |
| Control cabinet build at $30/h: 50 / 82 / 139 h (controls run, estimate) | $1,494 | $2,466 | $4,158 | [desktop-lpbf/pareto/controls/hours.py](../../../../desktop-lpbf/pareto/controls/hours.py) and schedule.py (staged build, 2 people at 6 h a day; out/controls-schedule.json crew_sensitivity) |

Labor rows are the front's dollars at $30/h, shown for comparison only. This study counts labor in hours (above) and weeks.

## One change at a time

| Change | Purchases (expected) | Weeks (expected) | Note |
|---|---:|---:|---|
| as picked | $36,947 | 19.7 |  |
| tax paid on everything (as the front) | $38,516 | 19.7 |  |
| no tax at all (every seller has BYU's certificate) | $35,950 | 19.7 |  |
| owned items that need a check counted as bought (owned=fits) | $39,027 | 19.7 |  |
| nothing owned counted (owned=none) | $39,947 | 19.7 |  |
| the well heated as drawn (H5 back) | $37,241 | 19.6 |  |
| the T3 bore EDMed outside (F1e) | $37,328 | 19.7 |  |
| the Prototyping Lab won't take the CNC batch: made parts outside | $39,081 | 17.7 |  |
| ... and the T3 pieces outside too (cheapest mix) | $39,789 | 17.0 |  |
| PF's machinists make the pieces ($65/h) | $43,325 | 16.9 |  |
| Zaber and Thorlabs stages (as the front) | $41,375 | 18.7 |  |
| the Pi I/O node as drawn | $37,486 | 19.0 |  |
| three students in place of two | $36,947 | 15.8 | 750 h |
| two people full time (8 h a working day) | $36,947 | 11.2 | 760 h |

## What would push it over $35,000

| If | Purchases (expected) | Basis |
|---|---:|---|
| prices at the high end of every range | $47,949 (over) | each line's high price, as quoted or estimated |
| an owned item fails its check (G1; S13; S14; S20) | $40,602 (over) | the high price of each, from inventory.csv's checks |
| a 10 % contingency held inside the $35,000 | $40,642 (over) | the front keeps 10 % apart, on everything |
| the field evaluation paid from the $35,000 | $42,947 (over) | $2,500 / $6,000 / $20,000 (SAF-FIELD-EVAL, required by gate POW-11) |
| all of CB 154's facility work paid from the $35,000 | $45,597 (over) | circuits, exhaust run, field evaluation, cooling tie-in: $3,600 / $8,650 / $25,200 |
| the used laser fails on arrival (p = 0.15) | $37,347 (over) | the front's risk row, the loss in full ($400): used, with returns or a guarantee: time lost, price refunded (p = 0.15), estimate |

## Lines

Every bought line and made piece: [`byu-L1b-chiller-box-d40_then_t3-byu_shop-bo-g3-d100-byu_belt-byu_screw-opta-byu_shop-C.csv`](byu-L1b-chiller-box-d40_then_t3-byu_shop-bo-g3-d100-byu_belt-byu_screw-opta-byu_shop-C.csv).

| Vendor | Lines | Low | High |
|---|---|---:|---:|
| McMaster | F1, H3, H4, G3, G4, G7, G9, G10, G10d, E6, E8, M4, B3, B4, B6, B7, FIT1, G3b, G10c, H4b, CYLW | $3,133 | $5,294 |
| eBay: L1b refurbished 200 W | L1b | $2,450 | $2,600 |
| Solutions Direct | C6, E1 | $1,694 | $2,500 |
| 80/20 Inc. | L12, E4, C6b, B10 | $1,368 | $2,468 |
| TEYU CW-6000DN seller | L10c | $1,700 | $2,333 |
| Digi-Key | L7, L11, S1, S5, S6, C4, E7, JB1, C3 | $1,621 | $2,209 |
| Uline | S11, S16, S21, S22, S24, S26, S27, S28 | $1,320 | $1,821 |
| eBay: scan head | L3 | $1,286 | $1,360 |
| Kele | G6, S4 | $1,035 | $1,325 |
| Global Industrial | S15, S17, B1 | $1,251 | $1,251 |
| Edmund Optics | L8b | $1,041 | $1,150 |
| Local gas supplier | G2, G2b | $360 | $1,000 |
| Motion parts (Amazon, StepperOnline, Misumi) | PS-S, RC-B | $600 | $955 |
| TRC Electronics | L6, H2b | $598 | $918 |
| eBay: O2 analyzer | G5 | $466 | $866 |
| Safety Emporium | S19 | $796 | $796 |
| Alpha Omega | G8 | $0 | $791 |
| OSH Cut (fixturing plates) | B2, B5, B9 | $460 | $750 |
| Thorlabs | S2, S10 | $682 | $682 |
| EKSMA Optics | L9 | $526 | $676 |
| JMAC Supply | S23 | $670 | $670 |
| Wire-EDM shop | F1e | $370 | $637 |
| Refurbished PC seller | C1 | $415 | $600 |
| Speedy Metals | F1t | $421 | $600 |
| eBay: f-theta lens | L4 | $0 | $540 |
| Global Test Supply | G1b | $390 | $467 |
| eBay: RTC4 card | L5b | $400 | $400 |
| PartsSource | S18 | $387 | $387 |
| Glove bag seller | GB1 | $117 | $130 |
| Mouser | C5b | $114 | $129 |
| Heater cartridges (generic) | H1, H1t3 | $84 | $105 |
| Hopper bits seller | M3 | $30 | $80 |
| Safety sign seller | S25 | $20 | $60 |
| Woodcraft | B8 | $15 | $35 |
| lab (owned) | G1, S3, S13, S14, S20 | $0 | $0 |
