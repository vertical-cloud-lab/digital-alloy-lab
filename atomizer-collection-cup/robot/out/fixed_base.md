# Where to bolt down the UR10e in CB 154

Written by `robot/fixed_base_r.py`. Every position near the machine except the cone and its cup is an estimate (`params_r.ROOM`, from DAL PR 189's and byu-vcl PR 318's whole-machine models); the measuring sheet's items 10-13 and F1-F7 measure them.

Each candidate was solved over the fixed cell's whole cup cycle: remove (unlock, drop, slide out under the raised lid station, rise into the lid, lock it, out of the station, carry to the pot stand's 'full' nest) and refit (the clean pot from the 'clean' nest to the cone, slid in under the station, locked). Each was tried at three mounting heights; the table gives the best. Links are capsules round UR's DH skeleton; obstacles are boxes round the machine, the lid station (with a lid in it), the pot stand and the mount.

**How one is picked.** A candidate *works* when every pose of the cup cycle solves without a flip, every link stays 10 mm clear and the arm is under 95 % stretched; at each height that works, the other steps are tried too, and the height kept is the one with the arm under 93 % stretched that reaches the most. The recommendation asks first for the cup cycle with margin (25 mm of clearance, the arm at most 90 % stretched), then for the most of the four other steps (each counted as a whole: the touchscreen's five poses are one step), less one for each place a person works that its pedestal and parked arm stand in (more than 0.05 m² of it), then clearance.

![plan](img/fixed_base_plan.png)

| Candidate | Height (mm) | Cup cycle | Closest link | Most reach used (of 1.18 m) | Most torque (% of rated) | Other steps reached | Stands in | Static load on the mount | Verdict |
|---|---:|---|---|---:|---:|---|---|---|---|
| Floor pedestal in front of the cone (where the cart's base was) | 400 | every pose solves, but a link hits | -45.0 mm: forearm to lid station fork (drop) | 55 % | 56 | Furnace lid 2/3; Latch lever 1/1; Chamber door 4/4; Touchscreen 5/5 | the cup by hand (0.24 m²), the lid and its window (0.08 m²); touches the edge of the touchscreen | Mxy 134.3 N·m, Fz 392 N | fails: the cup cycle doesn't solve, or a link hits something |
| Floor pedestal to the front left | 600 | every pose solves, all links clear | 55.8 mm: wrist 3 to lid station post (rise) | 92 % | 50 | Furnace lid 3/3; Latch lever 1/1; Chamber door 4/4; Touchscreen 0/5 | the door and the stack (0.082 m²); touches the edge of the cup by hand, the lid and its window | Mxy 176.0 N·m, Fz 392 N | fair: stands in the door and the stack; can't reach all of touchscreen |
| Floor pedestal to the front right | 600 | every pose solves, all links clear | 55.8 mm: wrist 3 to lid station post (drop) | 93 % | 50 | Furnace lid 1/3; Latch lever 1/1; Chamber door 2/4; Touchscreen 5/5 | the touchscreen (0.06 m²); touches the edge of the cup by hand | Mxy 175.9 N·m, Fz 392 N | fair: stands in the touchscreen; can't reach all of furnace lid, chamber door |
| Floor pedestal further out in front | 600 | every pose solves, all links clear | 14.8 mm: forearm to lid station fork (unlock) | 90 % | 53 | Furnace lid 1/3; Latch lever 1/1; Chamber door 3/4; Touchscreen 1/5 | nothing; touches the edge of the cup by hand | Mxy 181.7 N·m, Fz 392 N | fair: can't reach all of furnace lid, chamber door, touchscreen |
| Floor pedestal further out, right of center | 400 | every pose solves, all links clear | 50.6 mm: wrist 1 to lid station post (slide in) | 88 % | 53 | Furnace lid 0/3; Latch lever 1/1; Chamber door 2/4; Touchscreen 2/5 | nothing; touches the edge of the cup by hand | Mxy 185.9 N·m, Fz 392 N | fair: can't reach all of furnace lid, chamber door, touchscreen |
| **Floor pedestal to the front left, further out** (recommended) | 400 | every pose solves, all links clear | 53.4 mm: forearm to lid station fork (unlock) | 82 % | 49 | Furnace lid 3/3; Latch lever 1/1; Chamber door 4/4; Touchscreen 0/5 | the cup by hand (0.075 m²); touches the edge of the lid and its window | Mxy 174.0 N·m, Fz 392 N | fair: stands in the cup by hand; can't reach all of touchscreen |
| Floor pedestal to the front right, further out | 600 | every pose solves, all links clear | 46.2 mm: forearm to lid station fork (lock) | 89 % | 50 | Furnace lid 1/3; Latch lever 1/1; Chamber door 2/4; Touchscreen 5/5 | the cup by hand (0.075 m²) | Mxy 175.1 N·m, Fz 392 N | fair: stands in the cup by hand; can't reach all of furnace lid, chamber door |
| Floor pedestal on the left, past the door | 400 | fails | no IK solution at the first pose |  | 0 | Furnace lid 3/3; Latch lever 0/1; Chamber door 4/4; Touchscreen 0/5 | the door and the stack (0.09 m²) |  | fails: the cup cycle doesn't solve, or a link hits something |
| Floor pedestal on the right, past the touchscreen | 400 | not every pose solves | -97.3 mm: forearm to the pot it carries (carry to stand) | 100 % | 55 | Furnace lid 0/3; Latch lever 1/1; Chamber door 0/4; Touchscreen 5/5 | nothing; touches the edge of the touchscreen | Mxy 186.9 N·m, Fz 392 N | fails: the cup cycle doesn't solve, or a link hits something |
| Wall or column mount on the right, the arm horizontal | 700 | not every pose solves | -65.0 mm: elbow to pot stand (carry to stand) | 100 % | 57 | Furnace lid 0/3; Latch lever 1/1; Chamber door 0/4; Touchscreen 5/5 | nothing; touches the edge of the touchscreen | Mxy 230.1 N·m, Fz 0 N | fails: the cup cycle doesn't solve, or a link hits something |
| Overhead, hanging from a frame over the front | 1700 | fails | no IK solution at the first pose |  | 0 | Furnace lid 3/3; Latch lever 1/1; Chamber door 4/4; Touchscreen 5/5 | the cup by hand (0.36 m²), the lid and its window (0.18 m²), the touchscreen (0.101 m²) |  | fails: the cup cycle doesn't solve, or a link hits something |

## Each of the other steps, from each base

A step counts as reached when a tool pose solves (the tool 200 mm long, coming in along one of the listed directions, rolled about it in 45° steps) with every link clear of the machine.

| Step | front | front_left | front_right | far_front | far_front_right | front_left_out | front_right_out | left | right | wall_right | overhead |
|---|---|---|---|---|---|---|---|---|---|---|---|
| furnace lid: knob, closed | yes | yes | yes | yes | no | yes | yes | yes | no | no | yes |
| furnace lid: knob, lid 50° open | yes | yes | no | no | no | yes | no | yes | no | no | yes |
| furnace lid: knob, lid 105° open | no | yes | no | no | no | yes | no | yes | no | no | yes |
| latch lever, on the furnace's right face | yes | yes | yes | yes | yes | yes | yes | no | yes | yes | yes |
| door: swing bolt's knob 1 | yes | yes | yes | yes | yes | yes | yes | yes | no | no | yes |
| door: swing bolt's knob 2 | yes | yes | yes | yes | yes | yes | yes | yes | no | no | yes |
| door: front edge, 45° open | yes | yes | no | yes | no | yes | no | yes | no | no | yes |
| door: front edge, 90° open | yes | yes | no | no | no | yes | no | yes | no | no | yes |
| touchscreen: center | yes | no | yes | no | no | no | yes | no | yes | yes | yes |
| touchscreen: left edge | yes | no | yes | no | no | no | yes | no | yes | yes | yes |
| touchscreen: right edge | yes | no | yes | no | yes | no | yes | no | yes | yes | yes |
| touchscreen: top | yes | no | yes | no | no | no | yes | no | yes | yes | yes |
| touchscreen: bottom | yes | no | yes | yes | yes | no | yes | no | yes | yes | yes |

## Heights tried

| Candidate | h = 1st | h = 2nd | h = 3rd |
|---|---|---|---|
| front | 400 mm: solves, -45.0 mm, 55 % reach, 12/13 other steps | 600 mm: solves, -45.0 mm, 66 % reach | 800 mm: solves, -45.0 mm, 78 % reach |
| front_left | 400 mm: solves, 0.8 mm, 85 % reach | 600 mm: solves, 55.8 mm, 92 % reach, 8/13 other steps | 800 mm: fails, None mm |
| front_right | 400 mm: solves, 38.6 mm, 86 % reach, 7/13 other steps | 600 mm: solves, 55.8 mm, 93 % reach, 9/13 other steps | 800 mm: fails, 55.5 mm, 100 % reach |
| far_front | 400 mm: solves, 18.4 mm, 82 % reach, 3/13 other steps | 600 mm: solves, 14.8 mm, 90 % reach, 6/13 other steps | 800 mm: solves, 32.1 mm, 99 % reach |
| far_front_right | 400 mm: solves, 50.6 mm, 88 % reach, 5/13 other steps | 600 mm: solves, 46.6 mm, 95 % reach, 9/13 other steps | 800 mm: fails, 56.3 mm, 100 % reach |
| front_left_out | 400 mm: solves, 53.4 mm, 82 % reach, 8/13 other steps | 600 mm: solves, 47.6 mm, 89 % reach, 8/13 other steps | 800 mm: solves, 52.0 mm, 98 % reach |
| front_right_out | 400 mm: solves, 52.2 mm, 82 % reach, 8/13 other steps | 600 mm: solves, 46.2 mm, 89 % reach, 9/13 other steps | 800 mm: solves, 50.2 mm, 99 % reach |
| left | 400 mm: fails, None mm, 7/13 other steps | 600 mm: fails, None mm | 800 mm: fails, None mm |
| right | 400 mm: fails, -97.3 mm, 100 % reach, 6/13 other steps | 600 mm: fails, -97.3 mm, 100 % reach | 800 mm: fails, -97.3 mm, 100 % reach |
| wall_right | 700 mm: fails, -65.0 mm, 100 % reach, 6/13 other steps | 900 mm: fails, -65.0 mm, 100 % reach | 1100 mm: fails, -65.0 mm, 100 % reach |
| overhead | 1700 mm: fails, None mm, 13/13 other steps | 1900 mm: fails, None mm | 2100 mm: fails, None mm |

The wall mount was also tried with its pot stand at four other spots round it (straight in front of it, toward the cone, further right, behind it); the cup cycle failed each time (a link into the wall or the carried pot).

**Loads.** The static load column is gravity only (the arm, 33.3 kg with its cable, and the heaviest payload). Design the pedestal and its anchors for what the arm does when it stops hard, not for these. UR's rule for the mounting surface (its 'important deployment points' article): at least ten times the base joint's full torque (3300 N·m) and five times the arm's weight (1633 N). UR's manuals give each arm's stand loads under 'Dimensioning the Stand'; the UR10e's table wasn't found online, so the README sizes the pedestal to the nearest one published, the UR10 g-series' (stop: Mxy 1,690 N·m, Fz 2,240 N, Fxy 1,380 N, Mz 1,310 N·m), and to UR's ten-times rule for Mz. Check against the UR10e manual before anything is built.
