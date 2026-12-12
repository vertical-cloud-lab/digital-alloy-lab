# L1d-box-t3-byu_shop-zab-t3_hopper-g4b-byu_shop-eksma-d100-c1

- Function score 0.819; weeks 4.8 / 7.1 / 11.1 (first print 2027-01-22 / 2027-02-09 / 2027-03-09, FT-1 FIRST COUPONS); all-in $49,524 / $66,860 / $85,570
- Safety: pass

## The levels

- **family**: assemble-only FT-1 family (quote; desktop-lpbf/fast-track/lean/README.md)
- **laser**: L1d: second YLR-400-SM-EOS (quote; desktop-lpbf/fast-track/parts.csv L1d; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row L1d)
- **chamber**: stock 304 NEMA 4X box, argon flow purge (FT-1) (simulation; desktop-lpbf/fast-track/README.md; analysis/out/cfd (purge CFD: 1000 ppm in ~3.1 min, 100 ppm in ~5 min))
- **bed**: T3 three-bar bed first (Ø40 kept as a hand swap) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row FT-1T3; desktop-lpbf/fast-track/fab/out/xometry-quotes.csv)
- **t3_route**: T3 pieces in BYU's shop (estimate; desktop-lpbf/fast-track/fab/out/xometry-quotes.csv in_house_h_low/expected/high for the T3 pieces (FreeCAD CAM + PR 266 allowances))
- **piston**: Zaber X-VSR20A (100 N) (quote; desktop-lpbf/fast-track/parts.csv M2; desktop-lpbf/fast-track/lean/README.md 'The X-VSR20A is a line')
- **powder**: T3 hopper as drawn (1.5 mm slit, pulsed) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv FT-1T3 dose_factor_pulsed (PR 355 DEM))
- **frame**: gantry braced (g4b) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv struct_f1_full_head_g4b_Hz (CalculiX, bolted joints))
- **route**: flat parts outside, the rest in BYU's shop (lean variant 2) (estimate; desktop-lpbf/fast-track/lean/README.md variant 2; flat/out/hours_flat.json)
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
| Bought parts (listing prices) | $29,286 | $34,151 | $39,016 | lines below |
| Freight inside listing prices (not taxed) | $554 | $554 | $554 | lasers' and scan head's freight |
| Made parts (outside vendors) | $1,233 | $1,233 | $1,233 | lean/out/made-parts.csv; T3, Ø25 and cube pieces: fab/out/xometry-quotes.csv lowest tier |
| Filament: 1 kg PC, 1 kg PETG | $41 | $49 | $57 | lean/prices.csv |
| Argon refills and cylinder rental | $1,556 | $3,500 | $5,444 | T3 at 86 L/min: 5 builds at 14.9-15.3 m3 (configurations.csv argon_per_build_m3) + commissioning; 147-355 std m3 (estimate) |
| AlSi10Mg powder | $140 | $264 | $388 | 1055-1681 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | $50 | $100 | $150 | estimate |
| Consumables | $100 | $200 | $300 | estimate |
| Shipping not in the listings (allowance) | $391 | $771 | $1,151 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $2,410 | $2,935 | $3,460 | on goods |
| BYU shop time at $65/h | $3,784 | $6,880 | $10,971 | 58.2 / 105.8 / 168.8 h |
| CB 154 circuit work (Facilities), estimate | $500 | $3,000 | $5,500 | space.CIRCUITS |
| Contingency, 10 % | $4,005 | $5,364 | $6,822 | not on labor |
| Used-laser risk allowance: used, with returns or a guarantee: time lost, price refunded (p = 0.15), estimate | $0 | $60 | $400 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $5,474 | $7,799 | $10,124 | 20.0-38.0 days x 8 h x 1, 11 h hand work, 3-6 h changes, 32 orders |

## BYU-side work

- Assembly, commissioning, orders and hand work: 182 / 260 / 337 h at $30/h
- BYU shop: 58.2 / 105.8 / 168.8 h at $65/h

## Critical chain (early end, working days from Mon Dec 14)

- used optics chain arrives: day 13
- S1 optics bench assembled: day 14.0
- S1 guide-laser and scanner checks: day 16.0
- S2 FULL POWER INTO THE DUMP: day 17.0
- FT-0 FIRST TRACKS: day 18.0
- FT-1 powder layers: dose, spread, pads: day 21.0
- FT-1 FIRST COUPONS: day 24.0

## Critical chain (late end)

- used optics chain arrives: day 23
- S1 optics bench assembled: day 24.0
- S1 guide-laser and scanner checks: day 28.0
- S2 FULL POWER INTO THE DUMP: day 30.0
- FT-0 FIRST TRACKS: day 32.0
- FT-1 powder layers: dose, spread, pads: day 37.0
- FT-1 FIRST COUPONS: day 43.0

## Function sub-scores

- coupon: 1.00 (three sub-size ASTM E8 flat bars a build (11 mm tall blanks))
- process: 1.00 (400 W: 13.65 cm3/h AlSi10Mg at the 76 um spot against the 13.65 cm3/h the head's speed allows (configurations.csv, simulated process window))
- shear: 0.38 (peak bed shear 0.106-0.142 Pa against 0.118 Pa (OpenFOAM, configurations.csv); 1 at <= 80 %, 0 at >= 120 %)
- sheet: 1.00 (81.8 % of the bed at >= 2.5 m/s (OpenFOAM); 1 at >= 80 %)
- fume: 0.66 (93 % of the fume caught at the outlet (OpenFOAM); 0 at 80 %, 1 at 100 %)
- layer: 0.90 (T3 hopper as drawn (1.5 mm slit, pulsed): 1.96 layers a stroke (PR 355 DEM where simulated))
- frame: 0.89 (first mode 55.4 Hz with the full head, bolted (CalculiX); 0.5 at 40 Hz, 1 at 60 Hz)
- o2: 0.90 (O2 100-1000 ppm (purge CFD / pump-purge))

Lines with vendor, status and source: [`L1d-box-t3-byu_shop-zab-t3_hopper-g4b-byu_shop-eksma-d100-c1.csv`](L1d-box-t3-byu_shop-zab-t3_hopper-g4b-byu_shop-eksma-d100-c1.csv)
