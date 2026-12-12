# OSH Cut's design check on the hopper walls, before and after #413's re-cut

Written by `../oshcut_hopper_413.py`: OSH Cut's public `check_manufacturability` on each wall's bent STEP (`flat/out/step/`) in its 0.036 in. 304 #2B (id 59), and, for `after`, a one-part cart's price at each lead time. The walls go to SendCutSend in 0.030 in. 304 (`flat/README.md` item 6); OSH Cut is the check.

| Files | Read (UTC) | Part | Manufacturable | Bends | Size | Findings | Standard | Standby |
|---|---|---|---|---|---|---|---:|---:|
| before | 2026-12-12T09:16:58Z | MK-08a | True | 3 | 49.33 mm x 34.17 mm x 20.09 mm | warning: Bend radii adjusted; warning: Missing bend relief; warning: Reduced flange support | - | - |
| before | 2026-12-12T09:16:58Z | MK-08b | False | 3 | 49.33 mm x 34.17 mm x 9.13 mm | warning: Narrow features; warning: Bend radii adjusted; warning: Missing bend relief; error: Insufficient flange support | - | - |
| before | 2026-12-12T09:16:58Z | MK-28a | True | 3 | 94.00 mm x 60.33 mm x 30.09 mm | warning: Bend radii adjusted; warning: Missing bend relief; warning: Reduced flange support | - | - |
| before | 2026-12-12T09:16:58Z | MK-28b | False | 3 | 94.00 mm x 60.33 mm x 14.90 mm | warning: Narrow features; warning: Bend radii adjusted; error: Insufficient flange support | - | - |
| after | 2026-12-12T09:20:49Z | MK-08a | True | 3 | 47.75 mm x 34.07 mm x 20.09 mm | warning: Bend radii adjusted; warning: Missing bend relief; warning: Reduced flange support | 43.07 | 28.51 |
| after | 2026-12-12T09:20:49Z | MK-08b | False | 3 | 46.17 mm x 34.07 mm x 9.35 mm | warning: Narrow features; warning: Bend radii adjusted; warning: Missing bend relief; error: Insufficient flange support | 40.39 | 27.86 |
| after | 2026-12-12T09:20:49Z | MK-28a | True | 3 | 94.02 mm x 58.75 mm x 30.09 mm | warning: Bend radii adjusted; warning: Missing bend relief; warning: Reduced flange support | 47.27 | 31.82 |
| after | 2026-12-12T09:20:49Z | MK-28b | False | 3 | 94.02 mm x 57.17 mm x 14.37 mm | warning: Narrow features; warning: Bend radii adjusted; error: Insufficient flange support | 43.48 | 30.57 |
