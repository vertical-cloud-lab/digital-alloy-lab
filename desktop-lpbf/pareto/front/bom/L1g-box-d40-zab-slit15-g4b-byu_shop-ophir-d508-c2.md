# L1g-box-d40-zab-slit15-g4b-byu_shop-ophir-d508-c2

- Function score 0.779; weeks 3.3 / 5.4 / 8.7 (first print 2027-01-12 / 2027-01-27 / 2027-02-19, FT-1 FIRST COUPONS); all-in $43,250 / $56,103 / $70,874
- Safety: pass

## The levels

- **family**: assemble-only FT-1 family (quote; desktop-lpbf/fast-track/lean/README.md)
- **laser**: L1g: YLR-500-WC (quote; desktop-lpbf/fast-track/parts.csv L1g; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row L1g)
- **chamber**: stock 304 NEMA 4X box, argon flow purge (FT-1) (simulation; desktop-lpbf/fast-track/README.md; analysis/out/cfd (purge CFD: 1000 ppm in ~3.1 min, 100 ppm in ~5 min))
- **bed**: Ø40 bed (the lean FT-1) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv row FT-1-d40)
- **piston**: Zaber X-VSR20A (100 N) (quote; desktop-lpbf/fast-track/parts.csv M2; desktop-lpbf/fast-track/lean/README.md 'The X-VSR20A is a line')
- **powder**: Ø40 hopper redrawn with the T3 hopper's 1.5 mm slit, pulsed (estimate; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv FT-1T3 dose_factor_pulsed 1.96 (DEM of the T3 hopper's slit))
- **frame**: gantry braced (g4b) (simulation; desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv struct_f1_full_head_g4b_Hz (CalculiX, bolted joints))
- **route**: flat parts outside, the rest in BYU's shop (lean variant 2) (estimate; desktop-lpbf/fast-track/lean/README.md variant 2; flat/out/hours_flat.json)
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
| Bought parts (listing prices) | $26,323 | $30,113 | $33,904 | lines below |
| Freight inside listing prices (not taxed) | $554 | $554 | $554 | lasers' and scan head's freight |
| Made parts (outside vendors) | $1,233 | $1,233 | $1,233 | lean/out/made-parts.csv; T3, Ø25 and cube pieces: fab/out/xometry-quotes.csv lowest tier |
| Filament: 1 kg PC, 1 kg PETG | $41 | $49 | $57 | lean/prices.csv |
| Argon refills and cylinder rental | $338 | $1,005 | $1,672 | lean_cost.argon_powder(): 36-113 std m3 |
| AlSi10Mg powder | $70 | $132 | $194 | 400-825 g for commissioning and 5 builds |
| Powder's hazmat freight (not taxed) | $50 | $100 | $150 | estimate |
| Consumables | $100 | $200 | $300 | estimate |
| Shipping not in the listings (allowance) | $321 | $631 | $941 | lean_cost.SHIP_EST a vendor order |
| Sales tax, 7.45 % (Provo) | $2,094 | $2,439 | $2,783 | on goods |
| BYU shop time at $65/h | $1,867 | $2,738 | $4,648 | 28.7 / 42.1 / 71.5 h |
| CB 154 circuit work (Facilities), estimate | $500 | $3,000 | $5,500 | space.CIRCUITS |
| Contingency, 10 % | $3,349 | $4,219 | $5,194 | not on labor |
| Used-laser risk allowance: used, as-is or no returns: time and the price lost (p = 0.25), estimate | $0 | $388 | $1,550 | expected value p x loss; the high end has the loss in full |
| Assembly and commissioning labor at $30/h | $6,410 | $9,302 | $12,194 | 11.7-22.8 days x 8 h x 2, 10 h hand work, 9-18 h changes, 28 orders |

## BYU-side work

- Assembly, commissioning, orders and hand work: 214 / 310 / 406 h at $30/h
- BYU shop: 28.7 / 42.1 / 71.5 h at $65/h

## Critical chain (early end, working days from Mon Dec 14)

- stages arrive: day 12
- FT-0 -> FT-1 upgrade: day 12.7
- FT-1 re-commission: day 13.3
- FT-1 powder layers: dose, spread, pads: day 15.2
- FT-1 FIRST COUPONS: day 16.6

## Critical chain (late end)

- stages arrive: day 22
- FT-0 -> FT-1 upgrade: day 23.3
- FT-1 re-commission: day 24.6
- FT-1 powder layers: dose, spread, pads: day 27.9
- FT-1 FIRST COUPONS: day 31.1

## Function sub-scores

- coupon: 0.50 (smaller bars on the Ø40 plate (two or three ≤ 36 mm flat bars, non-standard) or five density cubes)
- process: 1.00 (500 W: 13.65 cm3/h AlSi10Mg at the 76 um spot against the 13.65 cm3/h the head's speed allows (configurations.csv, simulated process window))
- shear: 1.00 (peak bed shear 0.064-0.071 Pa against 0.118 Pa (OpenFOAM, configurations.csv); 1 at <= 80 %, 0 at >= 120 %)
- sheet: 1.00 (83.8 % of the bed at >= 2.5 m/s (OpenFOAM); 1 at >= 80 %)
- fume: 1.00 (100 % of the fume caught at the outlet (OpenFOAM); 0 at 80 %, 1 at 100 %)
- layer: 0.85 (Ø40 hopper redrawn with the T3 hopper's 1.5 mm slit, pulsed: 2.0 layers a stroke (PR 355 DEM where simulated))
- frame: 0.89 (first mode 55.4 Hz with the full head, bolted (CalculiX); 0.5 at 40 Hz, 1 at 60 Hz)
- o2: 0.90 (O2 100-1000 ppm (purge CFD / pump-purge))

Lines with vendor, status and source: [`L1g-box-d40-zab-slit15-g4b-byu_shop-ophir-d508-c2.csv`](L1g-box-d40-zab-slit15-g4b-byu_shop-ophir-d508-c2.csv)
