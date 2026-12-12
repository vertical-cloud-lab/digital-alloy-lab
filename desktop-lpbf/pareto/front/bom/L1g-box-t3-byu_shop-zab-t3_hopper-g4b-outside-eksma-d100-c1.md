# L1g-box-t3-byu_shop-zab-t3_hopper-g4b-outside-eksma-d100-c1

- Function score 0.819; weeks 4.9 / 7.6 / 11.5 (first print 2027-01-25 / 2027-02-11 / 2027-03-11, FT-1 FIRST COUPONS); all-in $47,131 / $63,814 / $81,223
- Safety: pass

## The levels

- **family**: assemble-only FT-1 family (quote; desktop-lpbf/fast-track/lean/README.md)
- **laser**: L1g: YLR-500-WC (quote; desktop-lpbf/fast-track/parts.csv L1g; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row L1g)
- **chamber**: stock 304 NEMA 4X box, argon flow purge (FT-1) (simulation; desktop-lpbf/fast-track/README.md; analysis/out/cfd (purge CFD: 1000 ppm in ~3.1 min, 100 ppm in ~5 min))
- **bed**: T3 three-bar bed first (Ø40 kept as a hand swap) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row FT-1T3; desktop-lpbf/fast-track/fab/out/xometry-quotes.csv)
- **t3_route**: T3 pieces in BYU's shop (estimate; desktop-lpbf/fast-track/fab/out/xometry-quotes.csv in_house_h_low/expected/high for the T3 pieces (FreeCAD CAM + PR 266 allowances))
- **piston**: Zaber X-VSR20A (100 N) (quote; desktop-lpbf/fast-track/parts.csv M2; desktop-lpbf/fast-track/lean/README.md 'The X-VSR20A is a line')
- **powder**: T3 hopper as drawn (1.5 mm slit, pulsed) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv FT-1T3 dose_factor_pulsed (PR 355 DEM))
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
| Bought parts (listing prices) | $26,341 | $31,156 | $35,971 | lines below |
| Freight inside listing prices (not taxed) | $554 | $554 | $554 | lasers' and scan head's freight |
| Made parts (outside vendors) | $3,696 | $3,696 | $3,696 | lean/out/made-parts.csv; T3, Ø25 and cube pieces: fab/out/xometry-quotes.csv lowest tier |
| Filament: 1 kg PC, 1 kg PETG | $41 | $49 | $57 | lean/prices.csv |
| Argon refills and cylinder rental | $1,556 | $3,500 | $5,444 | T3 at 86 L/min: 5 builds at 14.9-15.3 m3 (configurations.csv argon_per_build_m3) + commissioning; 147-355 std m3 (estimate) |
| AlSi10Mg powder | $140 | $264 | $388 | 1055-1681 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | $50 | $100 | $150 | estimate |
| Consumables | $100 | $200 | $300 | estimate |
| Shipping not in the listings (allowance) | $411 | $811 | $1,211 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $2,375 | $2,895 | $3,416 | on goods |
| BYU shop time at $65/h | $1,918 | $4,142 | $6,323 | 29.5 / 63.7 / 97.3 h |
| CB 154 circuit work (Facilities), estimate | $500 | $3,000 | $5,500 | space.CIRCUITS |
| Contingency, 10 % | $3,768 | $5,037 | $6,301 | not on labor |
| Used-laser risk allowance: used, as-is or no returns: time and the price lost (p = 0.25), estimate | $0 | $388 | $1,550 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $5,682 | $8,022 | $10,362 | 20.0-38.0 days x 8 h x 1, 17 h hand work, 3-6 h changes, 36 orders |

## BYU-side work

- Assembly, commissioning, orders and hand work: 189 / 267 / 345 h at $30/h
- BYU shop: 29.5 / 63.7 / 97.3 h at $65/h

## Critical chain (early end, working days from Mon Dec 14)

- FT-1 parts made: day 10
- FT-1T3 pieces made: day 15.6
- FT-0 -> FT-1 upgrade: day 16.6
- FT-1 re-commission: day 18.6
- FT-1 powder layers: dose, spread, pads: day 21.6
- FT-1 FIRST COUPONS: day 24.6

## Critical chain (late end)

- FT-1 parts made: day 10
- FT-1T3 pieces made: day 28.1
- FT-0 -> FT-1 upgrade: day 30.1
- FT-1 re-commission: day 34.1
- FT-1 powder layers: dose, spread, pads: day 39.1
- FT-1 FIRST COUPONS: day 45.1

## Function sub-scores

- coupon: 1.00 (three sub-size ASTM E8 flat bars a build (11 mm tall blanks))
- process: 1.00 (500 W: 13.65 cm3/h AlSi10Mg at the 76 um spot against the 13.65 cm3/h the head's speed allows (configurations.csv, simulated process window))
- shear: 0.38 (peak bed shear 0.106-0.142 Pa against 0.118 Pa (OpenFOAM, configurations.csv); 1 at <= 80 %, 0 at >= 120 %)
- sheet: 1.00 (81.8 % of the bed at >= 2.5 m/s (OpenFOAM); 1 at >= 80 %)
- fume: 0.66 (93 % of the fume caught at the outlet (OpenFOAM); 0 at 80 %, 1 at 100 %)
- layer: 0.90 (T3 hopper as drawn (1.5 mm slit, pulsed): 1.96 layers a stroke (PR 355 DEM where simulated))
- frame: 0.89 (first mode 55.4 Hz with the full head, bolted (CalculiX); 0.5 at 40 Hz, 1 at 60 Hz)
- o2: 0.90 (O2 100-1000 ppm (purge CFD / pump-purge))

Lines with vendor, status and source: [`L1g-box-t3-byu_shop-zab-t3_hopper-g4b-outside-eksma-d100-c1.csv`](L1g-box-t3-byu_shop-zab-t3_hopper-g4b-outside-eksma-d100-c1.csv)
