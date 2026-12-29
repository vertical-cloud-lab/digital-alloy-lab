# The lid leak test: is the water tube its own relief?

Written by `checks/leak_test_relief.py`. *Calculated*; formulas in the script's header.

## The numbers in the advice

- Box volume (empty enclosure): 25.1 L. Rise at 2 L/min: 1.14 mbar/s if those are room liters, 1.34 mbar/s if standard liters. The README says about 1.2.
- 0.7 m of water: 68.5 mbar.
- Force on the lid, inside the collar, 343 x 241 mm: 496 N at 60 mbar, 2.9 kN at 345 mbar.
- Force on the lid, the whole door, 406 x 305 mm: 743 N at 60 mbar, 4.3 kN at 345 mbar.

## What an open tube passes at 70 mbar, once its water is gone (room L/min)

| Bore | 1 m, argon | 2 m, argon | 1 m, air | 2 m, air |
|---|---:|---:|---:|---:|
| 4 mm | 24 | 17 | 28 | 20 |
| 6 mm | 67 | 48 | 79 | 57 |
| 10 mm | 235 | 181 | 277 | 213 |
| 12.7 mm | 416 | 329 | 490 | 388 |

## What a needle valve opened wide could deliver from 30 psig (argon)

| Cv | std L/min | room L/min | box rise, mbar/s |
|---|---:|---:|---:|
| 0.02 | 10 | 11 | 6 |
| 0.05 | 24 | 28 | 16 |
| 0.1 | 48 | 56 | 32 |
| 0.2 | 95 | 113 | 64 |
| 0.4 | 191 | 225 | 128 |

## Where the box settles if the valve is wide open (mbar gauge; 'holds' = the tube keeps it at 70 or under)

Argon, tube 2 m long, no leak at the lid counted.

| Bore | Cv 0.02 | Cv 0.05 | Cv 0.1 | Cv 0.2 | Cv 0.4 |
|---|---:|---:|---:|---:|---:|
| 4 mm | holds | 186 | 788 | over 1,000 | over 1,000 |
| 6 mm | holds | holds | 92 | 354 | over 1,000 |
| 10 mm | holds | holds | holds | holds | 106 |
| 12.7 mm | holds | holds | holds | holds | holds |

The supply itself is at 30 psig, about 2,070 mbar, so nothing can exceed that. Above about 1,000 mbar the valve is no longer choked and this simple balance stops being valid, so those cells say only "over 1,000".

## A source that cannot outrun the tube

- 2 L/min of air through a 2 m tube needs (mbar): 4 mm: 1.97; 6 mm: 0.39; 10 mm: 0.05; 12.7 mm: 0.02.
- 5 L/min of air through a 2 m tube needs (mbar): 4 mm: 5.14; 6 mm: 1.01; 10 mm: 0.13; 12.7 mm: 0.05.
- 10 L/min of air through a 2 m tube needs (mbar): 4 mm: 20.68; 6 mm: 2.16; 10 mm: 0.28; 12.7 mm: 0.11.

## A fixed orifice in the supply line (argon at 30 psig, choked, discharge coefficient 0.8)

| Orifice | std L/min |
|---|---:|
| 0.10 mm | 0.2 |
| 0.15 mm | 0.4 |
| 0.20 mm | 0.8 |
| 0.30 mm | 1.8 |
| 0.50 mm | 4.9 |

## Where the largest wall starts to yield (406 x 305 mm, flat-plate bending, small deflections)

Coefficients for a/b = 1.33 from the usual plate tables, from memory: stress 0.42 (clamped edges, at the long edge's middle) and 0.43 (simply supported, at the center); 304's yield taken as 215 MPa (the standard's minimum; typical sheet is higher). Linear theory overstates the stress once the bow passes the sheet's thickness, so these are low estimates of first yield, and first yield is a permanent bow, not a burst.

| Wall | First yield, clamped | First yield, simply supported | Bow at 60 mbar, clamped to simply supported |
|---|---:|---:|---:|
| 14 gauge, 1.9 mm | 199 mbar | 194 mbar | 0.8 to 2.9 mm |
| 16 gauge, 1.5 mm | 124 mbar | 121 mbar | 1.7 to 6.0 mm |

