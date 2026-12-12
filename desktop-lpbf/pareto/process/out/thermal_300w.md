# Thermal at 300 W: window, slide, plate drift and dwell, heat into the box

Made by [`thermal_300w.py`](../thermal_300w.py) from the configurations run's window model ([`window_lens.json`](../../../fast-track/analysis/out/configurations/thermal/window_lens.json)), this run's plate FE ([`thermal_results.json`](thermal_results.json)) and the process sets ([`process_results.json`](process_results.json)). YLR-300-AC, f = 254.4, 76 um spot, 30 um layers, the optics as drawn (transmission 0.870).

## Window and cover slide at 300 W (focus shift while a layer scans; Rayleigh range 3.88 mm)

| Stack | Element | Case | Absorbed (W) | Focus shift scanning (mm) | x z_R | Parked bound (mm) |
|---|---|---|---:|---:|---:|---:|
| d50.8-box | window | clean, 200 ppm a face (plausible) | 0.13 | 0.08 | 0.02 | 1.5 |
| d50.8-box | window | clean, 0.1 % a face (bound) | 0.61 | 0.40 | 0.10 | 6.8 |
| d50.8-box | slide | clean, 200 ppm a face (plausible) | 0.12 | 0.06 | 0.01 | 1.4 |
| d50.8-box | slide | clean, 0.1 % a face (bound) | 0.60 | 0.28 | 0.07 | 6.5 |
| d50.8-box | slide | contaminated, 1 % at the lower face | 3.00 | 1.40 | 0.36 | 27.2 |
| d50.8-box | slide | contaminated, 2 % at the lower face | 6.00 | 2.80 | 0.72 | 45.0 |
| d100-t3 | window | clean, 200 ppm a face (plausible) | 0.12 | 0.04 | 0.01 | 1.4 |
| d100-t3 | window | clean, 0.1 % a face (bound) | 0.60 | 0.19 | 0.05 | 6.8 |
| d100-t3 | slide | clean, 200 ppm a face (plausible) | 0.12 | 0.03 | 0.01 | 1.4 |
| d100-t3 | slide | clean, 0.1 % a face (bound) | 0.60 | 0.15 | 0.04 | 6.6 |
| d100-t3 | slide | contaminated, 1 % at the lower face | 3.00 | 0.74 | 0.19 | 27.3 |
| d100-t3 | slide | contaminated, 2 % at the lower face | 6.00 | 1.48 | 0.38 | 45.2 |

Uncoated slide: 10.1 W of ghost a face at 300 W (V-coated: 0.75 W), focusing inside the beam tube at about 442 kW/cm2; on the lens axis it would put 9.0 mW into the fiber core, but the plates are 10 mm or more off the axis.

## Plates at the 300 W sets

| Alloy | Plate | Layers | Layer energy (J) | Plate limit +10 K (W) | Heat, no dwell (W, 30 / 60 % absorbed) | Drift, no dwell (K, 30 / 60 %) | Build no dwell (h) | Build with dwell (h, 30 / 60 %) | Cooler block (h, 30 / 60 %) | Light into the box, no dwell (W) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| AlSi10Mg | d25 | 334 | 273 | 8.1 | 19.0 / 38.0 | 35.1 / 81.6 | 0.4 | 0.94 / 1.87 | 0.47 / 0.94 | 44 |
| AlSi10Mg | d40 | 334 | 747 | 14.5 | 34.8 / 69.6 | 40.6 / 108.0 | 0.6 | 1.43 / 2.87 | 0.78 / 1.56 | 81 |
| AlSi10Mg | t3 | 367 | 8329 | 45.5 | 63.2 / 126.5 | 18.9 / 62.6 | 4.03 | 5.6 / 11.21 | 4.03 / 6.24 | 148 |
| AlSi10Mg | bar1 | 367 | 2776 | 43.1 | 49.3 / 98.5 | 13.2 / 39.2 | 1.72 | 1.97 / 3.94 | 1.72 / 2.19 | 115 |
| AlSi10Mg | bar1n | 367 | 2776 | 30.4 | 49.3 / 98.5 | 16.2 / 32.4 | 1.72 | 2.79 / 5.59 | 1.72 / 3.03 | 115 |
| 316L | d25 | 334 | 436 | 8.1 | 26.5 / 53.0 | 53.6 / 118.6 | 0.46 | 1.49 / 2.99 | 0.75 / 1.5 | 62 |
| 316L | d40 | 334 | 1192 | 14.5 | 44.1 / 88.1 | 54.5 / 167.4 | 0.75 | 2.29 / 4.58 | 1.25 / 2.5 | 103 |
| 316L | t3 | 367 | 13295 | 45.5 | 68.5 / 137.0 | 21.5 / 78.7 | 5.94 | 8.94 / 17.89 | 5.94 / 9.96 | 160 |
| 316L | bar1 | 367 | 4432 | 43.1 | 57.4 / 114.9 | 17.5 / 47.8 | 2.36 | 3.14 / 6.29 | 2.36 / 3.5 | 134 |
| 316L | bar1n | 367 | 4432 | 30.4 | 57.4 / 114.9 | 18.9 / 37.8 | 2.36 | 4.46 / 8.92 | 2.42 / 4.84 | 134 |

Room: the YLR-300-AC is air-cooled: about 700 W of its 1,000 W input leaves through its own fans into the room, not the box (estimate from the 1,000 W consumption).
