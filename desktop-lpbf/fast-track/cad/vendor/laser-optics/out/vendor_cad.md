# The beam dump against the maker's CAD (`lo_vendor_cad.py`, #348)

Standa's STEP of the 10BDWC01-2 (EKSMA's 990-0820), fetched by `fetch_sources.py` (`standa_10bdwc_step`), sha256 checked, moved into `lo_parts.eksma_990_0820()`'s frame (back face on z = 0, aperture up, the second barb on +x). Not committed.

| | maker's CAD | `eksma_990_0820(elbows=False)` |
|---|---:|---:|
| volume, cm³ | 490.48 | 493.09 |
| in one and not the other, cm³ | 0.000 | 2.605 |
| overlap, cm³ (IoU) | 490.48 (0.9947) | |

Ours holds all of the maker's solid and leaves out only what is inside it: the water passages (a Ø23 chamber on the axis 10-13 above the back face, a Ø74 gap at 7-9, the ports' bores past the fittings), the room round the six screws' heads and shanks, and the drill points. The largest pieces of each difference (mm³; bounding box, mm):

| in | mm³ | x | y | z |
|---|---:|---|---|---|
| ours, not maker's | 907.1 | [-11.5, 11.5] | [-11.5, 11.5] | [10.0, 13.0] |
| ours, not maker's | 878.5 | [-37.2, 37.2] | [-37.2, 37.2] | [6.8, 9.0] |
| ours, not maker's | 428.7 | [26.7, 33.3] | [-3.3, 3.3] | [1.5, 18.0] |
| ours, not maker's | 151.1 | [-3.3, 3.3] | [-3.3, 3.3] | [1.5, 10.0] |
| ours, not maker's | 18.0 | [-38.0, 38.0] | [-38.0, 38.0] | [6.0, 6.39] |
| ours, not maker's | 13.9 | [-3.0, 3.0] | [-28.0, -22.0] | [11.0, 14.0] |
| ours, not maker's | 13.9 | [-3.0, 3.0] | [22.0, 28.0] | [11.0, 14.0] |
| ours, not maker's | 13.9 | [-24.7, -18.7] | [-15.5, -9.5] | [11.0, 14.0] |
| ours, not maker's | 13.9 | [18.7, 24.7] | [9.5, 15.5] | [11.0, 14.0] |
| ours, not maker's | 13.9 | [18.7, 24.7] | [-15.5, -9.5] | [11.0, 14.0] |

Measured on the maker's CAD:

- size [80.0, 80.0, 164.0] mm (bbox [-40.0, 40.0, -40.0, 40.0, -24.0, 140.0]), 490.48 cm³, 161 faces;
- the ports: drawn Ø6.647, the minor diameter of **M8 x 1.25** (Inventor draws a tapped hole at its minor diameter): M8 x 1.25 6.647, M8 x 1 6.917, M6 x 1 4.917, M10 x 1 8.917, G1/8 (BSPP) 8.566, 1/8-27 NPT (at the gauge plane) 8.760;
- the fittings (d, z from, z to; flats' distance from the axis): {"x 0": {"cylinders_d_zmin_zmax": [[4.0, -24.0, 8.0], [6.3, -20.0, -6.0], [6.3, 0.0, 2.0], [6.647, 1.5, 2.0], [6.647, 8.0, 10.0], [7.0, -22.0, -20.0], [10.0, 0.0, 1.5], [12.0, -6.0, 0.0]], "flats_from_axis": [5.0]}, "x 30": {"cylinders_d_zmin_zmax": [[4.0, -24.0, 8.0], [6.3, -20.0, -6.0], [6.3, 0.0, 2.0], [6.647, 1.5, 2.0], [6.647, 8.0, 18.0], [7.0, -22.0, -20.0], [10.0, 0.0, 1.5], [12.0, -6.0, 0.0]], "flats_from_axis": [5.0]}};
- the screw counterbores (d, radius, angle from the barbs' line, z from, z to): [(6.0, 25.0, 30.0, 0.0, 14.0), (6.0, 25.0, 90.0, 0.0, 14.0), (6.0, 25.0, 150.0, 0.0, 14.0), (6.0, 25.0, 210.0, 0.0, 14.0), (6.0, 25.0, 270.0, 0.0, 14.0), (6.0, 25.0, 330.0, 0.0, 14.0)];
- the M6 (d, x, y, z from, z to): [(4.917, -25.0, 0.0, 0.0, 6.5)];
- the cavity's cones (semi-angle, z from, z to, largest radius): [(8.0, 18.0, 131.141, 16.0), (8.0, 18.0, 140.0, 33.146)].
