# UR10e reach, clearance and joint torques

Written by `robot/ur_reach_r.py`.

The arm's base at (0.0, -900.0, 562.0) mm (machine frame; 800 mm above the floor on byu-vcl's MiR250 cart). Payload while carrying: 6.179 kg (the pot with a 1.6 kg charge, fingertips, 2F-85, camera, tool changer), its CoG 203 mm out from the flange and 30 mm below the tool's axis.

- 89 frames, every one solved (largest IK error 0.0 mm); the largest joint step between frames is 29.66°, so the path has no flips.
- Shoulder to wrist: at most 0.944 m of the 1.184 m the upper arm and forearm give.
- Static joint torques (gravity, links and payload), the most along the path, against UR's ratings:

| Joint | Base | Shoulder | Elbow | Wrist 1 | Wrist 2 | Wrist 3 |
|---|---:|---:|---:|---:|---:|---:|
| Most (N m) | 0.0 | 129.6 | 57.9 | 19.9 | 0.0 | 0.0 |
| Rated (N m) | 330 | 330 | 150 | 54 | 54 | 54 |
| Use (%) | 0 | 39 | 39 | 37 | 0 | 0 |

## Smallest clearance of each link along the cycle

Links are capsules round UR's DH skeleton with the drawing's offsets; obstacles are boxes round the machine, the cart, the lid fork and its post, and the pot itself. The gripper and pot are in `cad_r.py`'s sweep.

| Link | Clearance (mm) | To | During |
|---|---:|---|---|
| base | 248.3 | lid fork | tool in |
| shoulder | 101.4 | lid fork | carry to fork |
| upper arm | 67.4 | cart (MiR250 + cabinet) | slide out |
| elbow | 86.8 | chamber (estimated) | lift |
| forearm | 12.7 | lid fork | carry to fork |
| wrist 1 | 12.7 | lid fork | carry to fork |
| wrist 2 | 47.6 | lid fork | carry to fork |
| wrist 3 | 76.1 | lid fork | carry to fork |

## By step

| Step | Frames | Tightest (mm) | Where |
|---|---:|---:|---|
| tool in | 6 | 104.7 | upper arm to cart (MiR250 + cabinet) |
| tool up | 2 | 105.1 | upper arm to cart (MiR250 + cabinet) |
| close | 2 | 105.5 | upper arm to cart (MiR250 + cabinet) |
| unlock | 12 | 87.4 | upper arm to cart (MiR250 + cabinet) |
| drop | 5 | 83.9 | upper arm to cart (MiR250 + cabinet) |
| slide out | 5 | 67.4 | upper arm to cart (MiR250 + cabinet) |
| lift | 11 | 85.4 | upper arm to cart (MiR250 + cabinet) |
| carry to fork | 15 | 12.7 | forearm to lid fork |
| into fork | 5 | 102.0 | shoulder to lid fork |
| up into lid | 5 | 106.1 | shoulder to lid fork |
| lock lid | 12 | 106.3 | wrist 3 to lid fork |
| let go | 4 | 107.2 | wrist 3 to lid fork |
| tool out | 5 | 110.7 | upper arm to lid fork |
