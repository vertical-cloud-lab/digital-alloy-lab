# L1-box-t3-byu_shop-zab-t3_hopper-g4b-byu_shop-eksma-d100-c2

- Function score 0.819; weeks 3.6 / 5.8 / 9.7 (first print 2027-01-14 / 2027-01-29 / 2027-02-26, FT-1 FIRST COUPONS); all-in $48,705 / $65,867 / $84,404
- Safety: pass

## The levels

- **family**: assemble-only FT-1 family (quote; desktop-lpbf/fast-track/lean/README.md)
- **laser**: L1: used YLR-400-SM-EOS from OCO's store (the lean FT-1's laser) (quote; desktop-lpbf/fast-track/parts.csv L1; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row L1)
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
- **crew**: two people on each assembly day (estimate; lean README: CREW = 2 adds about $6,400)

## The all-in lines (low / expected / high)

| Line | Low | Expected | High | Note |
|---|---:|---:|---:|---|
| Bought parts (listing prices) | $27,891 | $32,506 | $37,121 | lines below |
| Freight inside listing prices (not taxed) | $354 | $504 | $654 | lasers' and scan head's freight |
| Made parts (outside vendors) | $1,233 | $1,233 | $1,233 | lean/out/made-parts.csv; T3, Ø25 and cube pieces: fab/out/xometry-quotes.csv lowest tier |
| Filament: 1 kg PC, 1 kg PETG | $41 | $49 | $57 | lean/prices.csv |
| Argon refills and cylinder rental | $1,226 | $2,585 | $3,944 | T3 at 86 L/min: 5 builds at 14.9-15.3 m3 (configurations.csv argon_per_build_m3) + commissioning; 122-257 std m3 (estimate) |
| AlSi10Mg powder | $140 | $264 | $388 | 1055-1681 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | $50 | $100 | $150 | estimate |
| Consumables | $100 | $200 | $300 | estimate |
| Shipping not in the listings (allowance) | $391 | $771 | $1,151 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $2,282 | $2,744 | $3,207 | on goods |
| BYU shop time at $65/h | $3,784 | $6,880 | $10,971 | 58.2 / 105.8 / 168.8 h |
| CB 154 circuit work (Facilities), estimate | $500 | $3,000 | $5,500 | space.CIRCUITS |
| Contingency, 10 % | $3,799 | $5,084 | $6,468 | not on labor |
| Used-laser risk allowance: used, with returns or a guarantee: time lost, price refunded (p = 0.15), estimate | $0 | $60 | $400 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $6,914 | $9,887 | $12,860 | 13.0-24.7 days x 8 h x 2, 11 h hand work, 3-6 h changes, 32 orders |

## BYU-side work

- Assembly, commissioning, orders and hand work: 230 / 330 / 429 h at $30/h
- BYU shop: 58.2 / 105.8 / 168.8 h at $65/h

## Critical chain (early end, working days from Mon Dec 14)

- S2 FULL POWER INTO THE DUMP: parts in: day 13
- S2 FULL POWER INTO THE DUMP: day 13.7
- FT-0 FIRST TRACKS: day 14.3
- FT-1 powder layers: dose, spread, pads: day 16.2
- FT-1 FIRST COUPONS: day 18.2

## Critical chain (late end)

- S2 FULL POWER INTO THE DUMP: parts in: day 26
- S2 FULL POWER INTO THE DUMP: day 27.3
- FT-0 FIRST TRACKS: day 28.6
- FT-1 powder layers: dose, spread, pads: day 31.9
- FT-1 FIRST COUPONS: day 35.8

## Function sub-scores

- coupon: 1.00 (three sub-size ASTM E8 flat bars a build (11 mm tall blanks))
- process: 1.00 (400 W: 13.65 cm3/h AlSi10Mg at the 76 um spot against the 13.65 cm3/h the head's speed allows (configurations.csv, simulated process window))
- shear: 0.38 (peak bed shear 0.106-0.142 Pa against 0.118 Pa (OpenFOAM, configurations.csv); 1 at <= 80 %, 0 at >= 120 %)
- sheet: 1.00 (81.8 % of the bed at >= 2.5 m/s (OpenFOAM); 1 at >= 80 %)
- fume: 0.66 (93 % of the fume caught at the outlet (OpenFOAM); 0 at 80 %, 1 at 100 %)
- layer: 0.90 (T3 hopper as drawn (1.5 mm slit, pulsed): 1.96 layers a stroke (PR 355 DEM where simulated))
- frame: 0.89 (first mode 55.4 Hz with the full head, bolted (CalculiX); 0.5 at 40 Hz, 1 at 60 Hz)
- o2: 0.90 (O2 100-1000 ppm (purge CFD / pump-purge))

Lines with vendor, status and source: [`L1-box-t3-byu_shop-zab-t3_hopper-g4b-byu_shop-eksma-d100-c2.csv`](L1-box-t3-byu_shop-zab-t3_hopper-g4b-byu_shop-eksma-d100-c2.csv)
