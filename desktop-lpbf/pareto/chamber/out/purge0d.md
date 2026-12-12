# Purge time and argon per option (0-D, calibrated on the repo's purge CFD)

Written by [`../sim/purge0d.py`](../sim/purge0d.py). Status: **estimate** (a 0-D model; its two constants come from the repo's buoyant purge CFD: k = 0.483 for the Saginaw box, 0.356 for the 12 in. cube, against perfect mixing k = 1).

| Option | Gas volume (L) | Purge flow (L/min) | Ports | To 1000 ppm, min (low / expected / high) | To 100 ppm, min (expected) | Argon to 1000 ppm, L (expected) | Leak floor at 27 L/min, ppm | Pump-purge (2 cycles to 1 mbar) |
|---|---:|---:|---|---|---:|---:|---|---|
| CH-01..03 Saginaw 16x12x8 (FT-1) | 24 | 20 | low diffuser, high vent | 2.3 / **3.1** / 6.4 | 4.4 | 62 | 2-6 |  |
| CH-04 Saginaw 20x16x10 | 50 | 20 | low diffuser, high vent | 4.8 / **6.5** / 13.4 | 9.2 | 129 | 2-7 |  |
| CH-07 acrylic glovebox, Cleatech 2500-2-A | 59 | 20 | low diffuser, high vent; gloves hang in it | 5.6 / **7.6** / 31.5 | 10.9 | 152 |  |  |
| CH-08 stainless glovebox, MTI VGB-1 | 100 | 20 | evacuate and backfill (rated < 6 Torr/h); or flow purge | 9.5 / **12.9** / 53.4 | 18.5 | 258 |  | 22.5 min, 203 L, ~2 ppm |
| CH-09 Ideal Vacuum 12 in. cube (FT-1V) | 22 | 20 | pump-purge; or flow purge low diffuser, high vent | 2.1 / **2.1** / 5.9 | 3.0 | 42 | 2-2 | 5.0 min, 45 L, ~2 ppm |
| CH-12 80/20 panel box 420 x 360 x 300 | 42 | 20 | low diffuser, high vent; T-slot channels inside | 4.0 / **5.4** / 22.4 | 7.8 | 108 | 2-16 |  |
| CH-13/14 made box 360 x 300 x 230 (sheet tub or weldment) | 23 | 20 | low diffuser, high vent | 2.2 / **3.0** / 6.1 | 4.2 | 59 | 2-6 |  |

Calibration (box average, 20 L/min, from cfd.json):

- box (`v2-buoyant-LH`, 23.88 L): 3.08 min to 1000 ppm against 6.38 min for perfect mixing, k = 0.483
- cube (`v2-ft1v-buoyant-LH`, 22.21 L): 2.11 min to 1000 ppm against 5.94 min for perfect mixing, k = 0.356
- box, nozzle into collector (`scalar-A`, 23.19 L): 33.16 min to 1000 ppm against 6.20 min for perfect mixing, k = 5.351
