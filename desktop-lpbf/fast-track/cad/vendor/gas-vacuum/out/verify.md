# Our gas and vacuum parts against the vendors' STEP files

Extents and volumes are exact; IoU is estimated from 20,000 points sampled in the union of both bounding boxes (inside-tests on each part's tessellation). `bbox offset` is the largest difference between the two boxes' faces (mm), after moving the vendor's file into our frame.

| Part | Vendor file | Extents, ours (mm) | Extents, vendor's (mm) | bbox offset | Volume, ours vs vendor's | IoU |
|---|---|---|---|---:|---:|---:|
| mcm_8077K237 | 8077K237_Brass Body Compact Solenoid On-Off Valve.STEP | 41.92 x 94.01 x 80.91 | 41.91 x 94.01 x 80.91 | 0.0 | +6.7 % | 0.881 |
| mcm_7833K76 | 7833K76_High-Pressure Precision Flow-Adjustment Valve.STEP | 25.4 x 63.5 x 46.04 | 25.4 x 63.5 x 46.04 | 0.0 | -0.4 % | 0.904 |
| kf25_ring | 4518K63_Fluoroelastomer Rubber O-Ring for 1 Tube OD Quick-Clamp High-Vacuum Fitting.STEP | 39.16 x 39.16 x 7.98 | 39.17 x 39.17 x 7.98 | 0.0 | +2.7 % | 0.925 |
| kf25_tee | 4518K21_Quick-Clamp High-Vacuum Fitting.STEP | 39.88 x 69.94 x 100.0 | 39.88 x 69.95 x 100.03 | 0.02 | +0.1 % | 0.987 |
| kf25_elbow | P101225.step | 61.88 x 40.0 x 61.88 | 61.88 x 40.0 x 61.88 | 0.0 | +0.0 % | 0.993 |
| kf25_tube_ft_0.25 | P104210.step | 40.0 x 40.0 x 398.4 | 40.0 x 40.0 x 398.4 | 0.0 | +0.5 % | 0.993 |
| iv_kf25_ft_flange_0.375 | P103462.step | 40.0 x 40.0 x 5.1 | 40.0 x 40.0 x 5.1 | 0.0 | -0.1 % | 0.997 |
| iv_kf25_npt_half | P101972.step | 39.88 x 39.88 x 40.65 | 39.88 x 39.88 x 40.65 | 0.0 | -1.3 % | 0.932 |
| mcm_79215A713 | 79215A713_Hose Fitting for Compressed Gas.STEP | 17.46 x 20.16 x 33.34 | 17.46 x 20.16 x 33.34 | 0.0 | +12.0 % | 0.891 |
| mcm_50785K66 | 50785K66_High-Pressure Brass Pipe Fitting.STEP | 22.22 x 25.66 x 20.24 | 22.23 x 25.66 x 20.24 | 0.0 | +12.8 % | 0.821 |
| mcm_7919A26 | 7919A26_Hose Fitting for Compressed Gas.STEP | 35.18 x 22.0 x 19.05 | 35.18 x 21.49 x 19.05 | 0.25 | -1.9 % | 0.918 |
| mcm_7915A3_stub | 7915A32_Welding Gas Hose.STEP | 381.96 x 19.79 x 18.08 | 381.95 x 19.56 x 18.1 | 0.12 | +1.5 % | 0.885 |
