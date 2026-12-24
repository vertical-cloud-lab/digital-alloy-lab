# UR10e reach, clearance and joint torques at the fixed base (160 mm case)

Written by `robot/ur_reach_r.py` from the base `robot/fixed_base_r.py` recommends (`out/fixed_base.md`): **Floor pedestal to the front left, further out**, its base flange at [-450, -1050, 162] mm (machine frame), 400 mm above the floor. Payload while carrying: 6.179 kg (the pot with a 1.6 kg charge, fingertips, 2F-85, camera, tool changer), plus the 0.5 kg lid once it is on.

- 199 frames, every one solved (largest IK error 0.0 mm); the largest joint step between frames is 12.93°, so the path has no flips.
- Shoulder to wrist 1, in the arm's plane: at most 0.968 m of the 1.184 m the upper arm and forearm give (82 %).
- Static joint torques (gravity, links and payload), the most along the path, against UR's ratings:

| Joint | Base | Shoulder | Elbow | Wrist 1 | Wrist 2 | Wrist 3 |
|---|---:|---:|---:|---:|---:|---:|
| Most (N m) | 0.0 | 162.5 | 47.1 | 19.3 | 0.0 | 0.0 |
| Rated (N m) | 330 | 330 | 150 | 54 | 54 | 54 |
| Use (%) | 0 | 49 | 31 | 36 | 0 | 0 |

## Smallest clearance of each link along the cycle

Links are capsules round UR's DH skeleton with the drawing's offsets; obstacles are boxes round the machine (the parts near the cone from the CAD, the rest from `params_r.ROOM`'s estimates), the lid station with a lid in it, the pot stand, the pedestal, and the pot itself. The gripper and pot are in `cad_r.py`'s sweeps.

| Link | Clearance (mm) | To | During |
|---|---:|---|---|
| base | 305.0 | floor | tool in |
| shoulder | 416.8 | pot stand | carry to the cone |
| upper arm | 121.9 | pedestal | slide in |
| elbow | 294.3 | chamber (estimated) | slide in |
| forearm | 53.4 | lid station fork | unlock |
| wrist 1 | 56.7 | lid station post | rise |
| wrist 2 | 56.7 | lid station post | rise |
| wrist 3 | 55.8 | lid station post | rise |

## By step

| Step | Frames | Tightest (mm) | Where |
|---|---:|---:|---|
| remove: tool in | 6 | 84.8 | wrist 1 to lid in the station, with its valve |
| remove: tool up | 2 | 81.2 | wrist 1 to lid in the station, with its valve |
| remove: close | 2 | 81.2 | wrist 1 to lid in the station, with its valve |
| remove: unlock | 12 | 53.4 | forearm to lid station fork |
| remove: drop | 5 | 54.0 | forearm to lid station fork |
| remove: slide out | 5 | 65.0 | wrist 2 to lid station foot |
| remove: rise in front of the cone | 5 | 69.1 | wrist 1 to lid station fork |
| remove: forward under the lid | 5 | 93.9 | wrist 3 to lid in the station, with its valve |
| remove: rise to the lid | 5 | 114.4 | wrist 3 to lid station fork |
| remove: up into lid | 5 | 108.7 | wrist 3 to lid station fork |
| remove: lock lid | 12 | 106.3 | wrist 3 to lid station fork |
| remove: lidded out | 5 | 128.4 | upper arm to pedestal |
| remove: carry to stand | 28 | 86.8 | wrist 3 to lid station fork |
| remove: into the nest | 5 | 71.7 | wrist 3 to pot stand |
| remove: let go | 4 | 69.5 | wrist 3 to pot stand |
| remove: tool out | 6 | 67.3 | wrist 3 to pot stand |
| refit: tool in | 6 | 67.3 | wrist 3 to pot stand |
| refit: tool up | 2 | 69.5 | wrist 3 to pot stand |
| refit: close | 2 | 71.7 | wrist 3 to pot stand |
| refit: carry to the cone | 28 | 87.2 | wrist 3 to pot stand |
| refit: down to the lane | 11 | 75.0 | wrist 2 to floor |
| refit: slide in | 11 | 55.8 | wrist 3 to lid station post |
| refit: rise | 5 | 53.4 | forearm to lid station fork |
| refit: lock | 12 | 60.8 | wrist 1 to lid in the station, with its valve |
| refit: let go | 4 | 81.2 | wrist 1 to lid in the station, with its valve |
| refit: tool out | 6 | 84.8 | wrist 1 to lid in the station, with its valve |
