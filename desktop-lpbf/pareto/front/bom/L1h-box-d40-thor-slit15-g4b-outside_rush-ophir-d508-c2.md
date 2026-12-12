# L1h-box-d40-thor-slit15-g4b-outside_rush-ophir-d508-c2

- Function score 0.779; weeks 3.9 / 6.1 / 9.6 (first print 2027-01-15 / 2027-02-02 / 2027-02-25, FT-1 FIRST COUPONS); all-in $47,407 / $60,382 / $75,732
- Safety: pass

## The levels

- **family**: assemble-only FT-1 family (quote; desktop-lpbf/fast-track/lean/README.md)
- **laser**: L1h: YLR-400 (LamonSurplus) (quote; desktop-lpbf/fast-track/parts.csv L1h; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row L1h)
- **chamber**: stock 304 NEMA 4X box, argon flow purge (FT-1) (simulation; desktop-lpbf/fast-track/README.md; analysis/out/cfd (purge CFD: 1000 ppm in ~3.1 min, 100 ppm in ~5 min))
- **bed**: Ø40 bed (the lean FT-1) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row FT-1-d40)
- **piston**: Thorlabs KMTS50E/M bundle, one O-ring (quote; desktop-lpbf/fast-track/lean/README.md 'Piston stage: Thorlabs'; desktop-lpbf/fast-track/analysis/out/fea/struct.md)
- **powder**: Ø40 hopper redrawn with the T3 hopper's 1.5 mm slit, pulsed (estimate; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv FT-1T3 dose_factor_pulsed 1.96 (DEM of the T3 hopper's slit))
- **frame**: gantry braced (g4b) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv struct_f1_full_head_g4b_Hz (CalculiX, bolted joints))
- **route**: all outside, OSH Cut Priority Rush (quote; desktop-lpbf/fast-track/lean/oshcut/lean_carts.csv (Priority Rush ships Dec 15))
- **dump**: Ophir/MKS 5 kW dump in stock (estimate; desktop-lpbf/fast-track/parts.csv L9 availability note)
- **window**: Ø50.8 window, stack redrawn (quote; desktop-lpbf/fast-track/parts.csv L8; lean README cut path)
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
| Bought parts (listing prices) | $28,254 | $32,047 | $35,840 | lines below |
| Freight inside listing prices (not taxed) | $554 | $554 | $554 | lasers' and scan head's freight |
| Made parts (outside vendors) | $4,159 | $4,159 | $4,159 | lean/out/made-parts.csv; T3, Ø25 and cube pieces: fab/out/xometry-quotes.csv lowest tier |
| Filament: 1 kg PC, 1 kg PETG | $41 | $49 | $57 | lean/prices.csv |
| Argon refills and cylinder rental | $338 | $1,005 | $1,672 | lean_cost.argon_powder(): 36-113 std m3 |
| AlSi10Mg powder | $70 | $132 | $194 | 400-825 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | $50 | $100 | $150 | estimate |
| Consumables | $100 | $200 | $300 | estimate |
| Shipping not in the listings (allowance) | $341 | $671 | $1,001 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $2,456 | $2,801 | $3,146 | on goods |
| BYU shop time at $65/h | $0 | $0 | $0 | 0.0 / 0.0 / 0.0 h |
| CB 154 circuit work (Facilities), estimate | $500 | $3,000 | $5,500 | space.CIRCUITS |
| Contingency, 10 % | $3,686 | $4,472 | $5,257 | not on labor |
| Used-laser risk allowance: used, as-is or no returns: time and the price lost (p = 0.25), estimate | $0 | $1,188 | $4,750 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $6,858 | $10,005 | $13,152 | 11.7-22.8 days x 8 h x 2, 16 h hand work, 17-42 h changes, 32 orders |

## BYU-side work

- Assembly, commissioning, orders and hand work: 229 / 334 / 438 h at $30/h
- BYU shop: 0.0 / 0.0 / 0.0 h at $65/h

## Critical chain (early end, working days from Mon Dec 14)

- used optics chain arrives: day 13
- S1 optics bench assembled: day 13.7
- S1 guide-laser and scanner checks: day 15.0
- S2 FULL POWER INTO THE DUMP: day 15.6
- FT-0 FIRST TRACKS: day 16.2
- FT-1 powder layers: dose, spread, pads: day 18.2
- FT-1 FIRST COUPONS: day 19.5

## Critical chain (late end)

- used optics chain arrives: day 23
- S1 optics bench assembled: day 23.6
- S1 guide-laser and scanner checks: day 26.2
- S2 FULL POWER INTO THE DUMP: day 27.6
- FT-0 FIRST TRACKS: day 28.9
- FT-1 powder layers: dose, spread, pads: day 32.1
- FT-1 FIRST COUPONS: day 35.4

## Function sub-scores

- coupon: 0.50 (smaller bars on the Ø40 plate (two or three ≤ 36 mm flat bars, non-standard) or five density cubes)
- process: 1.00 (400 W: 13.65 cm3/h AlSi10Mg at the 76 um spot against the 13.65 cm3/h the head's speed allows (configurations.csv, simulated process window))
- shear: 1.00 (peak bed shear 0.064-0.071 Pa against 0.118 Pa (OpenFOAM, configurations.csv); 1 at <= 80 %, 0 at >= 120 %)
- sheet: 1.00 (83.8 % of the bed at >= 2.5 m/s (OpenFOAM); 1 at >= 80 %)
- fume: 1.00 (100 % of the fume caught at the outlet (OpenFOAM); 0 at 80 %, 1 at 100 %)
- layer: 0.85 (Ø40 hopper redrawn with the T3 hopper's 1.5 mm slit, pulsed: 2.0 layers a stroke (PR 355 DEM where simulated))
- frame: 0.89 (first mode 55.4 Hz with the full head, bolted (CalculiX); 0.5 at 40 Hz, 1 at 60 Hz)
- o2: 0.90 (O2 100-1000 ppm (purge CFD / pump-purge))

Lines with vendor, status and source: [`L1h-box-d40-thor-slit15-g4b-outside_rush-ophir-d508-c2.csv`](L1h-box-d40-thor-slit15-g4b-outside_rush-ophir-d508-c2.csv)
