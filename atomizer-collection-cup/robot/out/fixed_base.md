# Where to bolt down the UR10e in CB 154

Written by `robot/fixed_base_r.py`. Every position near the machine except the cone and its cup is an estimate (`params_r.ROOM`, from DAL PR 189's and byu-vcl PR 318's whole-machine models); the measuring sheet's items 10-13 and F1-F7 measure them.

Each candidate was solved over the fixed cell's whole cup cycle: remove (unlock, drop, slide out under the raised lid station, rise into the lid, lock it, out of the station, carry to the pot stand's 'full' nest) and refit (the clean pot from the 'clean' nest to the cone, slid in under the station, locked). Each was tried at three mounting heights; the table gives the best. Links are capsules round UR's DH skeleton; obstacles are boxes round the machine, the lid station (with a lid in it), the pot stand and the mount.

![plan](img/fixed_base_plan.png)

| Candidate | Height (mm) | Cup cycle | Closest link | Most torque (% of rated) | Other steps reached | Stands in | Static load on the mount | Verdict |
|---|---:|---|---|---:|---|---|---|---|
| Floor pedestal in front of the cone (where the cart's base was) | 400 | every pose solves, but a link hits | -45.0 mm: forearm to lid station fork (drop) | 56 | Furnace lid 2/3; Latch lever 1/1; Chamber door 4/4; Touchscreen 5/5 | the cup by hand (0.243 m²), the lid and its window (0.08 m²); touches the edge of the touchscreen | Mxy 134.3 N·m, Fz 392 N | fails: the cup cycle doesn't solve, or a link hits something |
| Floor pedestal to the front left | 600 | every pose solves, all links clear | 29.9 mm: wrist 2 to pedestal (tool out) | 50 | Furnace lid 3/3; Latch lever 1/1; Chamber door 4/4; Touchscreen 0/5 | the door and the stack (0.082 m²); touches the edge of the cup by hand, the lid and its window | Mxy 176.0 N·m, Fz 392 N | fair: stands in the door and the stack; can't reach all of touchscreen |
| Floor pedestal to the front right | 400 | every pose solves, all links clear | 29.9 mm: wrist 2 to pedestal (tool out) | 50 | Furnace lid 0/3; Latch lever 1/1; Chamber door 1/4; Touchscreen 5/5 | the touchscreen (0.06 m²); touches the edge of the cup by hand | Mxy 175.6 N·m, Fz 392 N | fair: stands in the touchscreen; can't reach all of furnace lid, chamber door |
| **Floor pedestal further out in front** (recommended) | 800 | every pose solves, all links clear | 29.9 mm: wrist 2 to pedestal (tool out) | 52 | Furnace lid 2/3; Latch lever 1/1; Chamber door 3/4; Touchscreen 5/5 | nothing; touches the edge of the cup by hand | Mxy 177.3 N·m, Fz 392 N | fair: can't reach all of furnace lid, chamber door |
| Floor pedestal further out, right of center | 400 | every pose solves, all links clear | 29.9 mm: wrist 2 to pedestal (tool out) | 53 | Furnace lid 0/3; Latch lever 1/1; Chamber door 2/4; Touchscreen 2/5 | nothing; touches the edge of the cup by hand | Mxy 185.9 N·m, Fz 392 N | fair: can't reach all of furnace lid, chamber door, touchscreen |
| Floor pedestal on the left, past the door | 400 | fails | no IK solution at the first pose | 0 | Furnace lid 3/3; Latch lever 0/1; Chamber door 4/4; Touchscreen 0/5 | the door and the stack (0.09 m²) |  | fails: the cup cycle doesn't solve, or a link hits something |
| Floor pedestal on the right, past the touchscreen | 400 | not every pose solves | -51.3 mm: forearm to the pot it carries (carry to stand) | 54 | Furnace lid 0/3; Latch lever 1/1; Chamber door 0/4; Touchscreen 5/5 | nothing; touches the edge of the touchscreen | Mxy 184.9 N·m, Fz 392 N | fails: the cup cycle doesn't solve, or a link hits something |
| Wall or column mount on the right, the arm horizontal | 700 | not every pose solves | -65.0 mm: elbow to pot stand (carry to stand) | 57 | Furnace lid 0/3; Latch lever 1/1; Chamber door 0/4; Touchscreen 5/5 | nothing; touches the edge of the touchscreen | Mxy 230.1 N·m, Fz 0 N | fails: the cup cycle doesn't solve, or a link hits something |
| Overhead, hanging from a frame over the front | 1700 | fails | no IK solution at the first pose | 0 | Furnace lid 3/3; Latch lever 1/1; Chamber door 4/4; Touchscreen 5/5 | the cup by hand (0.36 m²), the lid and its window (0.18 m²), the touchscreen (0.101 m²) |  | fails: the cup cycle doesn't solve, or a link hits something |

## Each of the other steps, from each base

A step counts as reached when a tool pose solves (the tool 200 mm long, coming in along one of the listed directions, rolled about it in 45° steps) with every link clear of the machine.

| Step | front | front_left | front_right | far_front | far_front_right | left | right | wall_right | overhead |
|---|---|---|---|---|---|---|---|---|---|
| furnace lid: knob, closed | yes | yes | no | yes | no | yes | no | no | yes |
| furnace lid: knob, lid 50° open | yes | yes | no | yes | no | yes | no | no | yes |
| furnace lid: knob, lid 105° open | no | yes | no | no | no | yes | no | no | yes |
| latch lever, on the furnace's right face | yes | yes | yes | yes | yes | no | yes | yes | yes |
| door: swing bolt's knob 1 | yes | yes | no | yes | yes | yes | no | no | yes |
| door: swing bolt's knob 2 | yes | yes | yes | yes | yes | yes | no | no | yes |
| door: front edge, 45° open | yes | yes | no | yes | no | yes | no | no | yes |
| door: front edge, 90° open | yes | yes | no | no | no | yes | no | no | yes |
| touchscreen: center | yes | no | yes | yes | no | no | yes | yes | yes |
| touchscreen: left edge | yes | no | yes | yes | no | no | yes | yes | yes |
| touchscreen: right edge | yes | no | yes | yes | yes | no | yes | yes | yes |
| touchscreen: top | yes | no | yes | yes | no | no | yes | yes | yes |
| touchscreen: bottom | yes | no | yes | yes | yes | no | yes | yes | yes |

## Heights tried

| Candidate | h = 1st | h = 2nd | h = 3rd |
|---|---|---|---|
| front | 400 mm: solves, -45.0 mm | 600 mm: solves, -45.0 mm | 800 mm: solves, -45.0 mm |
| front_left | 400 mm: solves, 7.3 mm | 600 mm: solves, 29.9 mm | 800 mm: fails, None mm |
| front_right | 400 mm: solves, 29.9 mm | 600 mm: solves, 29.9 mm | 800 mm: fails, 29.9 mm |
| far_front | 400 mm: solves, 18.4 mm | 600 mm: solves, 14.8 mm | 800 mm: solves, 29.9 mm |
| far_front_right | 400 mm: solves, 29.9 mm | 600 mm: solves, 29.9 mm | 800 mm: fails, 29.9 mm |
| left | 400 mm: fails, None mm | 600 mm: fails, None mm | 800 mm: fails, None mm |
| right | 400 mm: fails, -51.3 mm | 600 mm: fails, -51.3 mm | 800 mm: fails, -51.3 mm |
| wall_right | 700 mm: fails, -65.0 mm | 900 mm: fails, -65.0 mm | 1100 mm: fails, -65.0 mm |
| overhead | 1700 mm: fails, None mm | 1900 mm: fails, None mm | 2100 mm: fails, None mm |

The wall mount was also tried with its pot stand at four other spots round it (straight in front of it, toward the cone, further right, behind it); the cup cycle failed each time (a link into the wall or the carried pot).

**Loads.** The static load column is gravity only (the arm, 33.3 kg with its cable, and the heaviest payload). Design the pedestal and its anchors for what the arm does when it stops hard, not for these. UR's rule for the mounting surface (its 'important deployment points' article): at least ten times the base joint's full torque (3300 N·m) and five times the arm's weight (1633 N). UR's manuals give each arm's stand loads under 'Dimensioning the Stand'; the UR10e's table wasn't found online, so the README sizes the pedestal to the nearest one published, the UR10 g-series' (stop: Mxy 1,690 N·m, Fz 2,240 N, Fxy 1,380 N, Mz 1,310 N·m), and to UR's ten-times rule for Mz. Check against the UR10e manual before anything is built.
