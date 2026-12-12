# Head-mount first natural frequency per architecture (CalculiX, the repo's joint model)

Written by [`../sim/frame_fea.py`](../sim/frame_fea.py), which reuses [`ft_joints.py`](../../../fast-track/analysis/fea/ft_joints.py) unchanged. Status: simulated. The 60 Hz minimum is the repo's.

| Run | Geometry | Joints (kr N·mm/rad, kt N/mm) | Head + lens (kg) | Modes 1-3 (Hz) | Mode 1 moves the head along | Joints found |
|---|---|---|---:|---|---|---:|
| `cube_riser_middle_fullhead_h12` | cube as one bonded aluminum shell 320 mm outside, 15.24 mm walls; table of 12.7 mm 6061 plates | middle (3e+06, 2e+04) | 10.37 | 15.7, 43.5, 74.0 | y (fore-aft) | 4 |
| `cube_riser_middle_head_h12` | cube as one bonded aluminum shell 320 mm outside, 15.24 mm walls; table of 12.7 mm 6061 plates | middle (3e+06, 2e+04) | 7.14 | 19.1, 50.7, 82.5 | y (fore-aft) | 4 |
| `cube_riser_plate_edge_fullhead_h12` | cube as one bonded aluminum shell 320 mm outside, 15.24 mm walls; table of 12.7 mm 6061 plates | plate_edge (3e+07, 1e+05) | 10.37 | 49.2, 115.4, 226.7 | y (fore-aft) | 4 |
| `cube_riser_plate_edge_head_h12` | cube as one bonded aluminum shell 320 mm outside, 15.24 mm walls; table of 12.7 mm 6061 plates | plate_edge (3e+07, 1e+05) | 7.14 | 60.1, 134.6, 253.1 | y (fore-aft) | 4 |
| `cube_riser_rigid_fullhead_h12` | cube as one bonded aluminum shell 320 mm outside, 15.24 mm walls; table of 12.7 mm 6061 plates | rigid (1e+12, 1e+07) | 10.37 | 227.7, 424.1, 904.8 | x (along the cross-beams) | 4 |
| `cube_riser_rigid_head_h12` | cube as one bonded aluminum shell 320 mm outside, 15.24 mm walls; table of 12.7 mm 6061 plates | rigid (1e+12, 1e+07) | 7.14 | 263.1, 506.0, 1002.4 | x (along the cross-beams) | 4 |
| `cube_riser_soft_fullhead_h12` | cube as one bonded aluminum shell 320 mm outside, 15.24 mm walls; table of 12.7 mm 6061 plates | soft (1e+06, 1e+04) | 10.37 | 9.1, 25.9, 43.0 | y (fore-aft) | 4 |
| `cube_riser_soft_head_h12` | cube as one bonded aluminum shell 320 mm outside, 15.24 mm walls; table of 12.7 mm 6061 plates | soft (1e+06, 1e+04) | 7.14 | 11.1, 30.1, 47.9 | y (fore-aft) | 4 |
| `cube_riser_stiff_fullhead_h12` | cube as one bonded aluminum shell 320 mm outside, 15.24 mm walls; table of 12.7 mm 6061 plates | stiff (1e+07, 5e+04) | 10.37 | 28.6, 75.2, 133.8 | y (fore-aft) | 4 |
| `cube_riser_stiff_head_h12` | cube as one bonded aluminum shell 320 mm outside, 15.24 mm walls; table of 12.7 mm 6061 plates | stiff (1e+07, 5e+04) | 7.14 | 34.9, 87.7, 149.3 | y (fore-aft) | 4 |
