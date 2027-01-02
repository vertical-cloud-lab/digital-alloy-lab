# R14 result: build time and thermal dwell for three tensile bars

All numbers come from `recompute.py` (run it to reproduce). The model is lumped and first order, and several inputs are assumed (flagged below).

## Short answer (low / expected / high)

| Quantity | Low | Expected | High |
|---|---|---|---|
| Scan time per layer (3120 hatch vectors of 13 mm, 40.6 m, plus contour, jumps, galvo delays) | 33.7 s | 34.6 s | 44.3 s |
| Recoat per layer (300 mm at 26 mm/s = 11.5 s, plus piston and settle) | 11.5 s | 12.5 s | 14.5 s |
| Layer time, no dwell | 45 s | 47 s | 59 s |
| Build, no dwell (367 layers) | 4.6 h | 4.8 h | 6.0 h |
| Heat per layer, absorbed fraction 0.3 / 0.45 / 0.6 | 2.3 kJ | 3.5 kJ | 4.6 kJ |
| Temperature rise per layer (C = 415 to 522 J/K) | 4.4 to 5.6 K | 6.6 to 8.3 K | 8.8 to 11.1 K |
| Effective plate-to-block conductance G (block at set point) | 1.0 W/K | 2.5 W/K | 5.0 W/K |
| Mean dwell per layer, +5 K band, block at set | 26 s | 135 s | 554 s |
| Mean dwell per layer, +10 K band, block at set | 0 s | 65 s | 340 s |
| Total build, +5 K, block at set point | 7.3 h | 18.5 h | 62 h |
| Total build, +10 K, block at set point | 4.6 h | 11.4 h | 41 h |
| Total build, +5 K, block 20 K below set | 4.6 h | 5.4 h | 20.5 h |
| Total build, +10 K, block 20 K below set | 4.6 h | 4.8 h | 17.6 h |
| Argon per build (block at set, +5 K) | 18 m3 | 21 m3 | 41 m3 |
| Argon per build (block 20 K below, +5 K) | 18 m3 | 19 m3 | 28 m3 |

Dwell per layer at the expected G, scan and recoat (block at set point; averaged over the build):

| f | +5 K | +10 K | total build +5 K | total +10 K |
|---|---|---|---|---|
| 0.30 | 91 s | 34 s | 14.1 h | 8.3 h |
| 0.45 | 135 s | 65 s | 18.6 h | 11.4 h |
| 0.60 | 170 s | 91 s | 22.2 h | 14.1 h |

With the block 20 K below set point, expected G: f 0.3 needs no dwell (4.8 h); f 0.45 needs 6 s (5.4 h) at +5 K; f 0.6 needs 21 s (6.9 h) at +5 K and 11 s (5.9 h) at +10 K.

Conclusions for the decisions:
- A working day (about 8 h): only with the block run below the plate set point, or with a loose band and f at the low end. With the block at set point and the +5 K band as written, the expected build is about 18 h, so it needs an overnight, unattended run, and the high case is days.
- Argon is dominated by lasing at 86 L/min: 34.6 s x 367 layers = 18 m3 of the total. Expect about 19 to 21 m3 per build, so 2.5 to 3 full cylinders (8.5 m3 each, a size-200/300 cf cylinder; from memory, unverified) with the expected case, 5 in the high case. Dwell argon adds only 0.5 to 3 m3 in the expected cases.
- The controller band matters less than where the block sits: moving the block 20 K below set cuts the expected total from 18.5 h to 5.4 h at +5 K, more than moving +5 K to +10 K (to 11.4 h).

## Assumptions, sources, what is unknown

**Scan.** Vector count: 104 mm / 0.1 mm = 1040 per bar, x3 = 3120, each 13 mm (the brief's "hatch vectors run across the bars"). Laser time 40.56 m / 1.25 m/s = 32.4 s; contour (one pass, 0.70 m) 0.56 s. Galvo: hurrySCAN 25 positioning speed 5 m/s, marking speed 0.8 m/s typical, tracking error 0.5 ms, step response 0.9 ms (1 %) / 3.2 ms (10 % of full scale), from SCANLAB's hurrySCAN product page and older catalog (https://www.scanlab.de/en/products/scan-systems/hurryscan, https://www.scanlab.de/sites/default/files/2020-08/06_hurrySCAN_scan%20head%20series.pdf), seen via search snippets only; the step-response numbers were not confirmed against the PDF table: from memory, unverified. Note the 1.25 m/s mark speed is above the 0.8 m/s "typical" figure; I assumed the head can do it and that 13 mm vectors give enough distance for acceleration. The per-vector jump, mark and polygon delay (0.2 / 0.5 / 1.0 ms, bidirectional hatch) is a set parameter, not a datasheet value; it adds 0.6 to 3.1 s. High case also covers unidirectional hatch with 13 mm returns at 5 m/s. Change point: if the true delay is 3 ms or the head cannot hold 1.25 m/s, scan time goes up by more than 10 s per layer.

**Recoat.** 2 x 150 mm / 26 mm/s = 11.5 s; "about 150 mm" taken as one-way. Added 1 / 3 s for piston and acceleration (assumed).

**Heat input.** Q = f x 0.87 x 255 W x scan time, taking the brief's f as the fraction of the power reaching the plate that ends up as heat. If f instead applies to the full 255 W, heat is 15 % higher. The laser is assumed on for the whole scan time (jumps with the laser off are small).

**Heat capacities.** 6061: density 2700 kg/m3, cp 896 J/kg/K, k 167 W/m/K (Aluminum Association typical values on the MatWeb sheet; found by search, https://www.matweb.com/ not opened; NIST cryogenic page https://trc.nist.gov/cryogenics/materials/6061%20Aluminum/6061_T6Aluminum_rev.htm covers 4 to 300 K only). Substrate 83 J/K, platen 332 J/K, bars 36 J/K at the start (3 mm base is the first 100 layers; per-layer capacity grows with height) to 108 J/K at the end. Cartridges, thermocouples and fasteners are not counted (small). Substrate and platen assumed isothermal: diffusion time over 30 mm is about 13 s, short against the layer cycle but not zero, and the bolted joint's contact resistance was not modeled. Fresh powder heating is under 40 J per layer, so ignored.

**Heat removal (G).**
- Argon gap: k_Ar = 17.7 mW/m/K at 300 K (NIST property table citing Lemmon and Jacobsen, Int. J. Thermophys. 25, 21 (2004), doi:10.1023/B:IJOT.0000022327.04529.f3; the 17.7 figure was seen only through a search snippet), scaled as T^0.72 to 24.6 mW/m/K at the 190 C mean gap temperature (the scaling exponent is from memory, unverified). Area: 163 mm perimeter x 30 mm engaged (24 mm platen plus 6 mm substrate, both in the bore) = 49 cm2, gap 0.1 mm per side: 2.4 W/K; with only the 24 mm platen 1.9 W/K. Gap range 0.05 to 0.2 mm gives 1.0 to 4.8 W/K. Gas rarefaction at 0.1 mm and 1 atm is negligible (mean free path is about 0.1 micrometer). Radiation across the gap about 0.01 W/K. The bore clearance is the dominant unknown: 112.2 vs 112 mm after thermal growth and machining tolerance could easily make it 0.05 or 0.2 mm. Heat expansion of the platen (hotter than the block) closes the gap if the block is colder, so run-time gap is likely smaller than cold gap for the cold-block case.
- Top surface to gas and walls: 0.03 / 0.06 / 0.15 W/K (assumed h = 5 to 25 W/m2/K plus radiation). Rod: assumed 304 stainless, 10 to 30 mm diameter, 80 to 150 mm long, 0.01 / 0.05 / 0.13 W/K (not given in the brief; k = 15 W/m/K from memory). Macor standoffs (k 1.46 W/m/K from memory, 4 x 12 mm x 15 mm assumed) load the block, not the plate: 0.04 W/K.
- Totals: G = 1.0 / 2.5 / 5.0 W/K. Block 20 K below set: the gap conductance is unchanged (2.4 W/K at expected), but the driving temperature difference adds a steady loss of about 50 W (20 to 100 W across the range) that the platen's 200 W of heaters must replace.
- Time constant C/G is about 190 s (expected); the dwell is exponential decay toward the block temperature.

**Dwell model.** Per layer: heat enters at constant power through the scan, loss G x (T - T_block) throughout, no heat during recoat, heaters off during the dwell and holding the set point from below. The dwell runs until the mean plate temperature is at or below the band. Without any dwell the plate would sit 20 / 30 / 39 K above the block at f 0.3 / 0.45 / 0.6 (expected G), so every f needs a dwell if the block is at set point and the band is +5 K. The "mean" is the plate's lumped mean; the actual melt-zone and substrate-top temperatures are higher (peak within a layer is about 6 K above the band at expected values).

**Argon.** 86 L/min during scan, 3.5 (2 to 5) L/min during recoat and dwell. I treated the recoat as at the dwell flow; if it flows at the lasing rate during recoat, add 367 x 12.5 s x 82.5 L/min = 6.3 m3.

## Thresholds at which the decisions change
- Fits a working day (under 8 h): in the runs here this happens only with the block 20 K below set (expected G, f up to 0.6: 4.8 to 6.9 h). With the block at set point no f in 0.3 to 0.6 gets under 8 h at expected G (best 8.3 h, f 0.3, +10 K), and even G = 5 W/K with f 0.45 and +5 K gives 9.7 h. Measure G directly: heat the platen to set point, switch the heaters off with the block at set point, and fit the decay time constant (expected about 190 s).
- Overnight run: needed when the mean dwell exceeds about 25 s per layer at the expected scan time; that is every case above except the cold-block cases with f up to 0.45 and the low-f cases at +10 K.
- Cylinders: lasing alone uses 18 m3 (2.1 cylinders of 8.5 m3); any scan time past 40 s per layer, or a dwell flow of 5 L/min with many hours of dwell, pushes the total past three cylinders.
- Band: +10 K saves about 7 h of the 18.5 h expected with the block at set point, but about 0.6 h when the block is 20 K below. A +5 K band is workable only with a cold block.
