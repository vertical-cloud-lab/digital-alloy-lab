# Tables (simulated: DEM at real particle size, Chrono DEM-Engine 3.2, on BYU's ORC)

Late = the mean over the last 4 layers (layers 7–10 of 10; runs with fewer than 6 layers so far: layers 3 on, see the layers column). Layer 1 is the first stroke on the bare plate. Solid/step is the solid laid per layer over the layer step (the bed's packing once its surface keeps a steady depth below the land; a fully packed layer at 0.5 gives 0.50). Coverage and holes are seen from above (holes: wider than D50). Sa is the bed's arithmetic roughness. D50 is by volume. Dose on plate is the share of each layer's dose that ended on the plate. Fx is the tool's mean drag per meter of tool width. Thrown is the most particles above 3 mm at once. dt is the time step as a fraction of the smallest sphere's Rayleigh time.

| Case | layers | solid/step | coverage | holes | Sa (µm) | layer 1 coverage | D50 laid/dose (µm) | dose on plate | Fx (N/m) | thrown (max) | overflow (spheres) | dt | GPU wall (h) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn2_cord_chamber | 1 | 0.05 | 7% | 76% | 4.1 | 7% | 33.6/36.1 | 6% | 0.069 | 0 | 157 | 0.2 | 0.0 |
| cn2_steel_chamber | 3 | 0.04 | 8% | 72% | 8.1 | 3% | 33.3/35.5 | 10% | 0.001 | 0 | 4408 | 0.2 | 2.8 |
| cn_brush_doser | 3 | 0.05 | 7% | 80% | 6.9 | 0% | 30.7/36.1 | 9% | 0.002 | 0 | 3487 | 0.2 | 0.2 |
| cn_cord_chamber | 3 | 0.00 | 0% | 99% | 0.1 | 0% | 32.4/32.9 | 5% | 0.000 | 0 | 13 | 0.2 | 0.3 |
| cn_cord_sheet | 3 | 0.12 | 17% | 56% | 15.2 | 11% | 35.2/37.2 | 22% | 0.138 | 2 | 1906 | 0.2 | 0.7 |
| cn_cord_two-sided | 3 | 0.05 | 6% | 79% | 13.2 | 14% | 31.5/37.2 | 17% | 0.031 | 4 | 549 | 0.2 | 1.0 |
| cn_roller_pile | 3 | 0.03 | 3% | 92% | 5.5 | 5% | 36.1/37.2 | 15% | 0.255 | 1 | 901 | 0.2 | 0.2 |
| cn_steel_chamber | 3 | 0.00 | 0% | 100% | 0.0 | 0% | 29.8/32.1 | 0% | 0.000 | 0 | 67 | 0.2 | 0.2 |
| fl_d40_cord_sheet | 5 | 0.21 | 32% | 23% | 30.2 | 50% | 37.2/37.2 | 31% | 0.091 | 0 | 214983 | 0.2 | 0.0 |
| fl_d40_cord_sheet_dz20 | 6 | 0.16 | 25% | 32% | 27.5 | 23% | 36.4/37.2 | 34% | 0.123 | 194 | 170554 | 0.2 | 0.0 |
| fl_d40_steel_sheet | 6 | 0.33 | 36% | 26% | 34.2 | 6% | 37.9/37.2 | 37% | 0.034 | 2 | 276494 | 0.2 | 0.0 |
| fl_t3_cord_sheet | 2 | 0.36 | 45% | 13% | 24.9 | 56% | 37.2/37.2 | 43% | 0.877 | 0 | 96029 | 0.2 | 0.0 |
| m1_brush_doser | 10 | 0.41 | 40% | 21% | 47.1 | 2% | 37.2/36.1 | 45% | 0.010 | 1 | 126821 | 0.2 | 4.6 |
| m1_brush_pile | 10 | 0.41 | 40% | 22% | 47.0 | 3% | 37.9/37.2 | 43% | 0.011 | 1 | 131261 | 0.2 | 4.0 |
| m1_brush_sheet | 10 | 0.40 | 39% | 23% | 47.2 | 3% | 37.7/37.2 | 42% | 0.011 | 1 | 129660 | 0.2 | 1.4 |
| m1_brush_sheet_dz20 | 10 | 0.43 | 30% | 38% | 44.6 | 1% | 37.4/37.2 | 47% | 0.006 | 2 | 92164 | 0.2 | 3.5 |
| m1_brush_two-sided | 10 | 0.42 | 40% | 22% | 46.9 | 2% | 38.2/37.2 | 43% | 0.000 | 1 | 117397 | 0.2 | 5.4 |
| m1_cord_chamber_g05 | 10 | 0.67 | 60% | 4% | 24.6 | 0% | 37.9/37.3 | 66% | 0.024 | 1 | 23151 | 0.2 | 12.0 |
| m1_cord_doser | 10 | 0.49 | 50% | 9% | 33.8 | 37% | 36.4/36.1 | 56% | 0.039 | 1 | 92565 | 0.2 | 7.0 |
| m1_cord_pile | 10 | 0.49 | 50% | 9% | 33.4 | 40% | 37.4/37.2 | 54% | 0.043 | 1 | 93095 | 0.2 | 6.8 |
| m1_cord_sheet | 10 | 0.49 | 50% | 9% | 32.8 | 40% | 37.7/37.2 | 54% | 0.043 | 1 | 92230 | 0.2 | 6.7 |
| m1_cord_sheet_dz15 | 10 | 0.39 | 28% | 33% | 33.3 | 4% | 37.7/37.2 | 54% | 0.026 | 34 | 43902 | 0.2 | 13.0 |
| m1_cord_two-sided | 10 | 0.48 | 45% | 12% | 33.8 | 39% | 37.2/37.2 | 48% | 0.002 | 1 | 98634 | 0.2 | 10.0 |
| m1_roller_two-sided | 10 | 0.52 | 43% | 14% | 38.5 | 44% | 37.9/37.2 | 51% | 0.011 | 0 | 65449 | 0.2 | 8.8 |
| m1_rubber_doser | 10 | 0.41 | 41% | 19% | 41.1 | 3% | 37.2/36.1 | 45% | 0.011 | 1 | 125070 | 0.2 | 5.8 |
| m1_rubber_pile | 10 | 0.41 | 41% | 20% | 41.0 | 3% | 38.2/37.2 | 43% | 0.011 | 1 | 127871 | 0.2 | 5.2 |
| m1_rubber_sheet | 10 | 0.41 | 40% | 21% | 40.4 | 3% | 37.7/37.2 | 42% | 0.011 | 1 | 126176 | 0.2 | 4.7 |
| m1_rubber_sheet_dz20 | 10 | 0.43 | 30% | 35% | 39.0 | 1% | 37.7/37.2 | 46% | 0.007 | 2 | 87512 | 0.2 | 4.6 |
| m1_rubber_two-sided | 10 | 0.40 | 41% | 21% | 42.3 | 3% | 38.2/37.2 | 42% | 0.002 | 1 | 123766 | 0.2 | 6.5 |
| m1_steel_doser | 10 | 0.42 | 42% | 19% | 41.9 | 4% | 37.2/36.1 | 47% | 0.011 | 1 | 127392 | 0.2 | 5.5 |
| m1_steel_pile | 10 | 0.42 | 42% | 19% | 41.2 | 3% | 38.2/37.2 | 45% | 0.013 | 1 | 130850 | 0.2 | 5.1 |
| m1_steel_sheet | 10 | 0.42 | 41% | 20% | 42.0 | 3% | 37.9/37.2 | 44% | 0.012 | 2 | 127940 | 0.2 | 4.6 |
| m1_steel_sheet_dz20 | 10 | 0.42 | 30% | 35% | 39.5 | 1% | 37.7/37.2 | 47% | 0.008 | 1 | 91679 | 0.2 | 4.0 |
| m1_steel_two-sided | 10 | 0.40 | 40% | 21% | 43.0 | 4% | 38.2/37.2 | 41% | 0.000 | 2 | 124640 | 0.2 | 6.1 |
| x_cord_sheet_E5 | 4 | 0.18 | 32% | 24% | 30.0 | 33% | 37.2/37.2 | 31% | 0.059 | 47 | 47651 | 0.2 | 4.1 |
| x_cord_sheet_ref501 | 10 | 0.57 | 59% | 3% | 19.6 | 44% | 36.6/36.8 | 64% | 0.015 | 4 | 63753 | 0.2 | 13.7 |

## Hopper sweep

| Case | discharged (mg/mm) | rate early (mg/mm/s) | rate once flowing (mg/mm/s) | sheet top (mm) | f (Hz) | amplitude × 12 V |
|---|---|---|---|---|---|---|
| deme_d40_12V_slit0.0015_z_lip0.001_W0.00025_t_end0.3 | 10.12 | 70.2 | 34.8 | 0.88 | – | 1 |
| deme_d40_12V_slit0.0015_z_lip0.001_a_scale0.5_W0.00025_t_end0.3 | 9.42 | 69.4 | 34.2 | 0.93 | – | 0.5 |
| deme_d40_12V_slit0.0015_z_lip0.001_a_scale2_W0.00025_t_end0.3 | 11.08 | 62.8 | 41.0 | 0.77 | – | 2 |
| deme_d40_12V_slit0.0015_z_lip0.001_f_hz100_W0.00025_t_end0.3 | 9.92 | 59.3 | 35.7 | 0.88 | 100 | 1 |
| deme_d40_12V_slit0.0015_z_lip0.001_f_hz250_W0.00025_t_end0.3 | 10.49 | 76.9 | 36.2 | 0.87 | 250 | 1 |
| deme_d40_12V_slit0.0015_z_lip0.001_gamma_w2_W0.00025_t_end0.3 | 8.08 | 59.1 | 29.4 | 0.88 | – | 1 |
| deme_d40_12V_slit0.0015_z_lip0.001_t_off0.15_W0.00025_t_end0.3 | 6.79 | 65.1 | 5.9 | 0.91 | – | 1 |
| deme_d40_12V_slit0.0015_z_lip0.001_volts7.5_W0.00025_t_end0.3 | 8.73 | 67.2 | 32.8 | 0.96 | – | 1 |
| deme_d40_off_slit0.0015_z_lip0.001_W0.00025_t_end0.2 | 1.04 | 64.1 | 0.0 | 0.24 | – | 1 |
| deme_d40_off_slit0.0015_z_lip0.001_gamma_w0.5_W0.00025_t_end0.2 | 2.27 | 83.2 | 5.4 | 0.58 | – | 1 |
| deme_t3_12V_a_scale0.5_W0.00025_t_end0.3 | 10.88 | 59.3 | 40.4 | 0.95 | – | 0.5 |
| deme_t3_12V_a_scale2_W0.00025_t_end0.3 | 15.41 | 104.8 | 54.2 | 0.96 | – | 2 |
| deme_t3_12V_f_hz100_a_scale0.5_W0.00025_t_end0.3 | 8.70 | 75.7 | 32.4 | 0.94 | 100 | 0.5 |
| deme_t3_12V_f_hz100_a_scale1_W0.00025_t_end0.3 | 10.62 | 76.5 | 41.4 | 0.93 | 100 | 1 |
| deme_t3_12V_f_hz100_a_scale2_W0.00025_t_end0.3 | 12.66 | 122.1 | 55.2 | 0.91 | 100 | 2 |
| deme_t3_12V_f_hz250_a_scale0.5_W0.00025_t_end0.3 | 12.81 | 70.6 | 42.9 | 0.95 | 250 | 0.5 |
| deme_t3_12V_f_hz250_a_scale1_W0.00025_t_end0.3 | 15.74 | 100.6 | 43.9 | 0.96 | 250 | 1 |
| deme_t3_12V_f_hz250_a_scale2_W0.00025_t_end0.3 | 15.47 | 151.9 | 40.7 | 0.96 | 250 | 2 |
| deme_t3_12V_gamma_w0.5_W0.00025_t_end0.3 | 16.89 | 90.1 | 61.9 | 0.96 | – | 1 |
| deme_t3_12V_gamma_w2_W0.00025_t_end0.3 | 11.81 | 68.9 | 43.3 | 0.93 | – | 1 |
| deme_t3_6V_W0.00025_t_end0.3 | 8.79 | 86.0 | 33.2 | 0.95 | – | 1 |
| deme_t3_7.5V_W0.00025_t_end0.3 | 9.58 | 69.3 | 35.8 | 0.94 | – | 1 |
| deme_t3_9V_W0.00025_t_end0.3 | 13.31 | 68.4 | 47.9 | 0.94 | – | 1 |
| deme_t3_off_gamma_w2_W0.00025_t_end0.2 | 0.01 | 1.0 | 0.1 | 0.00 | – | 1 |
