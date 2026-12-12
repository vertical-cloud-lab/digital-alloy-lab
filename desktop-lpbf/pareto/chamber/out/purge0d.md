# Purge time and argon per option (0-D, calibrated on the repo's purge CFD)

Written by [`../sim/purge0d.py`](../sim/purge0d.py). Status: **estimate** (a 0-D model; its two constants come from the repo's buoyant purge CFD: k = 0.483 for the Saginaw box, 0.356 for the 12 in. cube, against perfect mixing k = 1).

| Option | Gas volume (L) | Purge flow (L/min) | Ports | To 1000 ppm, min (low / expected / high) | To 100 ppm, min (expected) | Argon to 1000 ppm, L (expected) | Leak floor at 27 L/min, ppm | Pump-purge (2 cycles to 1 mbar) |
|---|---:|---:|---|---|---:|---:|---|---|
| `box16128`: stock 16x12x8 in. box on its back (Saginaw SCE-16EL1208SSLP as FT-1; Wiegmann SSN4161208 the same size) | 24 | 20 | low diffuser, high vent | 2.3 / **3.1** / 6.4 | 4.4 | 62 | 2-6 |  |
| `box20168`: stock 20x16x8 in. box on its back (Wiegmann SSN4201608, Hammond 1418N4SSC8, Saginaw SCE-20H1608SSLP) | 40 | 20 | low diffuser, high vent | 3.8 / **5.2** / 10.7 | 7.4 | 103 | 2-7 |  |
| `box16148`: stock 16x14x8 in. box on its back (Saginaw SCE-16148CHNFSS) | 26 | 20 | low diffuser, high vent | 2.5 / **3.4** / 6.9 | 4.8 | 67 | 2-6 |  |
| `glovebox_acrylic`: acrylic glovebox (Cleatech 2500-2-A) | 59 | 20 | low diffuser, high vent; gloves hang in it | 5.6 / **7.6** / 31.5 | 10.9 | 152 |  |  |
| `glovebox_steel`: stainless vacuum glovebox (MTI VGB-1) | 100 | 20 | evacuate and backfill (rated < 6 Torr/h); or flow purge | 9.5 / **12.9** / 53.4 | 18.5 | 258 |  | 22.5 min, 203 L, ~2 ppm |
| `cube12`: Ideal Vacuum 12 in. cube (FT-1V) | 22 | 20 | pump-purge; or flow purge low diffuser, high vent | 2.1 / **2.1** / 5.9 | 3.0 | 42 | 2-2 | 5.0 min, 45 L, ~2 ppm |
| `ideal121216`: Ideal Vacuum welded 304 chamber 12 x 12 x 16 in. deep, hinged door | 35 | 20 | pump-purge; or flow purge low diffuser, high vent | 3.3 / **4.5** / 9.4 | 6.5 | 90 | 2-2 | 7.9 min, 71 L, ~2 ppm |
| `lesker_bx1616`: Kurt J. Lesker BX1616S 16 in. box chamber, hinged door | 64 | 20 | pump-purge; or flow purge low diffuser, high vent | 6.1 / **8.3** / 17.1 | 11.8 | 165 | 2-2 | 14.4 min, 130 L, ~2 ppm |
| `laco1820`: LACO 18 x 20 in. stainless top-loading chamber with a removable lid | 78 | 20 | pump-purge; or flow purge low diffuser, high vent | 7.4 / **10.1** / 41.7 | 14.4 | 201 | 2-2 | 17.6 min, 158 L, ~2 ppm |
| `panel8020`: 80/20 panel box (frame_fea panel_box: 460 x 380 frame, 400 x 320 x 300 inside) | 36 | 20 | low diffuser, high vent; T-slot channels inside | 3.4 / **4.6** / 19.2 | 6.7 | 93 | 2-16 |  |
| `madebox`: made box 360 x 300 x 230 mm inside (bent sheet tub or weldment) | 23 | 20 | low diffuser, high vent | 2.2 / **3.0** / 6.1 | 4.2 | 59 | 2-6 |  |
| `box20x16x10_upright`: stock 20x16x10 in. box standing upright, door at the front (Wiegmann SSN4201610 or Hammond 1418N4SSC10) | 48 | 20 | low diffuser, high vent | 4.6 / **6.2** / 12.8 | 8.9 | 124 | 2-7 |  |

Calibration (box average, 20 L/min, from cfd.json):

- box (`v2-buoyant-LH`, 23.88 L): 3.08 min to 1000 ppm against 6.38 min for perfect mixing, k = 0.483
- cube (`v2-ft1v-buoyant-LH`, 22.21 L): 2.11 min to 1000 ppm against 5.94 min for perfect mixing, k = 0.356
- box, nozzle into collector (`scalar-A`, 23.19 L): 33.16 min to 1000 ppm against 6.20 min for perfect mixing, k = 5.351
