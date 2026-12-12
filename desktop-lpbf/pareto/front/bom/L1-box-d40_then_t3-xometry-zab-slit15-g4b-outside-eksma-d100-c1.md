# L1-box-d40_then_t3-xometry-zab-slit15-g4b-outside-eksma-d100-c1

- Function score 0.812; weeks 4.6 / 7.1 / 11.5 (first print 2027-01-21 / 2027-02-09 / 2027-03-11, FT-1 FIRST BARS); all-in $48,721 / $61,573 / $74,705
- Safety: pass

## The levels

- **family**: assemble-only FT-1 family (quote; desktop-lpbf/fast-track/lean/README.md)
- **laser**: L1: used YLR-400-SM-EOS from OCO's store (the lean FT-1's laser) (quote; desktop-lpbf/fast-track/parts.csv L1; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row L1)
- **chamber**: stock 304 NEMA 4X box, argon flow purge (FT-1) (simulation; desktop-lpbf/fast-track/README.md; analysis/out/cfd (purge CFD: 1000 ppm in ~3.1 min, 100 ppm in ~5 min))
- **bed**: Ø40 coupons, then the T3 bed (FT-1T3 as planned) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row FT-1T3)
- **t3_route**: T3 pieces at Xometry's lowest tier (quote; desktop-lpbf/fast-track/fab/out/xometry-quotes.csv (MK-06c, MK-24, MK-25, MK-26, MK-27a, MK-27b, MK-27c, MK-27d, MK-28a, MK-28b, MK-28c, MK-28d, MK-28e, MK-30): xometry_ft1_least_usd, arrivals for a Dec 14 order)
- **piston**: Zaber X-VSR20A (100 N) (quote; desktop-lpbf/fast-track/parts.csv M2; desktop-lpbf/fast-track/lean/README.md 'The X-VSR20A is a line')
- **powder**: Ø40 hopper redrawn with the T3 hopper's 1.5 mm slit, pulsed (estimate; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv FT-1T3 dose_factor_pulsed 1.96 (DEM of the T3 hopper's slit))
- **frame**: gantry braced (g4b) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv struct_f1_full_head_g4b_Hz (CalculiX, bolted joints))
- **route**: all made parts outside (lean variant 1) (quote; desktop-lpbf/fast-track/lean/README.md variant 1; desktop-lpbf/fast-track/lean/out/made-parts.csv)
- **dump**: EKSMA 1 kW dump (out of stock; lean L9) (quote; desktop-lpbf/fast-track/parts.csv L9)
- **window**: Ø100 window stack (as drawn) (quote; desktop-lpbf/fast-track/parts.csv L8b)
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
| Bought parts (listing prices) | $27,220 | $31,696 | $36,171 | lines below |
| Freight inside listing prices (not taxed) | $354 | $504 | $654 | lasers' and scan head's freight |
| Made parts (outside vendors) | $6,479 | $6,479 | $6,479 | lean/out/made-parts.csv; T3, Ø25 and cube pieces: fab/out/xometry-quotes.csv lowest tier |
| Filament: 1 kg PC, 1 kg PETG | $41 | $49 | $57 | lean/prices.csv |
| Argon refills and cylinder rental | $1,116 | $2,155 | $3,194 | T3 at 86 L/min: 5 builds at 14.9-15.3 m3 (configurations.csv argon_per_build_m3) + commissioning; 105-212 std m3 (estimate) |
| AlSi10Mg powder | $140 | $264 | $388 | 1055-1681 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | $50 | $100 | $150 | estimate |
| Consumables | $100 | $200 | $300 | estimate |
| Shipping not in the listings (allowance) | $401 | $786 | $1,171 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $2,615 | $3,043 | $3,471 | on goods |
| BYU shop time at $65/h | $0 | $0 | $0 | 0.0 / 0.0 / 0.0 h |
| CB 154 circuit work (Facilities), estimate | $500 | $3,000 | $5,500 | space.CIRCUITS |
| Contingency, 10 % | $3,902 | $4,828 | $5,754 | not on labor |
| Used-laser risk allowance: used, with returns or a guarantee: time lost, price refunded (p = 0.15), estimate | $0 | $60 | $400 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $5,804 | $8,410 | $11,016 | 20.0-40.0 days x 8 h x 1, 20 h hand work, 5-10 h changes, 35 orders |

## BYU-side work

- Assembly, commissioning, orders and hand work: 193 / 280 / 367 h at $30/h
- BYU shop: 0.0 / 0.0 / 0.0 h at $65/h

## Critical chain (early end, working days from Mon Dec 14)

- FT-0 parts made: day 12
- FT-0 assembled in the box: day 13.0
- FT-0 purge and heat (O2 log): day 14.0
- FT-0 -> FT-1 upgrade: day 15.0
- FT-1 re-commission: day 16.0
- FT-1 powder layers: dose, spread, pads: day 19.0
- FT-1 FIRST COUPONS: day 21.0
- FT-1T3 bed in, 86 L/min commissioning: day 22.0
- FT-1 FIRST BARS: day 23.0

## Critical chain (late end)

- S2 FULL POWER INTO THE DUMP: parts in: day 26
- S2 FULL POWER INTO THE DUMP: day 28.0
- FT-0 FIRST TRACKS: day 30.0
- FT-1 powder layers: dose, spread, pads: day 35.0
- FT-1 FIRST COUPONS: day 40.0
- FT-1T3 bed in, 86 L/min commissioning: day 43.0
- FT-1 FIRST BARS: day 45.0

## Function sub-scores

- coupon: 1.00 (three sub-size ASTM E8 flat bars a build (11 mm tall blanks))
- process: 1.00 (400 W: 13.65 cm3/h AlSi10Mg at the 76 um spot against the 13.65 cm3/h the head's speed allows (configurations.csv, simulated process window))
- shear: 0.38 (peak bed shear 0.106-0.142 Pa against 0.118 Pa (OpenFOAM, configurations.csv); 1 at <= 80 %, 0 at >= 120 %)
- sheet: 1.00 (81.8 % of the bed at >= 2.5 m/s (OpenFOAM); 1 at >= 80 %)
- fume: 0.66 (93 % of the fume caught at the outlet (OpenFOAM); 0 at 80 %, 1 at 100 %)
- layer: 0.85 (Ø40 hopper redrawn with the T3 hopper's 1.5 mm slit, pulsed: 2.0 layers a stroke (PR 355 DEM where simulated))
- frame: 0.89 (first mode 55.4 Hz with the full head, bolted (CalculiX); 0.5 at 40 Hz, 1 at 60 Hz)
- o2: 0.90 (O2 100-1000 ppm (purge CFD / pump-purge))

Lines with vendor, status and source: [`L1-box-d40_then_t3-xometry-zab-slit15-g4b-outside-eksma-d100-c1.csv`](L1-box-d40_then_t3-xometry-zab-slit15-g4b-outside-eksma-d100-c1.csv)
