# Does CuDED-1 fit? CadQuery CAD with clash, motion and reach checks (issue 469)

Part of the custom copper DED study in [issue 469](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/469)
(2026-12-16). The brief for this folder: a parametric CadQuery model of the leading design ("CuDED-1",
provisional) with interference and reach checks, and exports a video worker can render. The layout and the
bought-part outlines come from the design worker's `custom-ded/design/parts-for-cad.md` (v2, 21:52 UTC); this
folder changes that layout only where parts collided, and lists every change.

**Status:** a model and its checks. Nothing here has been bought, built, quoted by a person, or reviewed by BYU's
LSO or EHS. Every number has a source link, comes from the model in this folder, or is labeled an estimate.

| File | What it is |
|---|---|
| [`model.py`](model.py) | Parametric model: 101 named parts with color, subsystem, build state, motion group, mass and fidelity grade; UR12e kinematics; exports |
| [`checks.py`](checks.py) | Clashes per state, motion sweeps, stand-off, bend radii, glove reach, UR12e reach; writes `out/checks.md` and `out/checks.json` |
| [`render.py`](render.py) | PyVista stills from the exported meshes (tests the export format) |
| [`fidelity.py`](fidelity.py), [`FIDELITY.md`](FIDELITY.md) | A/B/C/D grade and source of every bought part |
| [`out/checks.md`](out/checks.md) | The full check report (generated) |
| `out/parts.json`, `out/stl/*.stl` | Per-part meshes and metadata for a renderer (5.1 MB; the folder is not `out/parts/` because the repo's `.gitignore` ignores every `parts/`) |
| `out/robot_poses.json` | UR12e joint angles and link transforms along a raster and a 10-layer wall |
| `out/cuded1.step` | Assembly STEP, solids only (2.4 MB) |
| `out/render-*.png` | Four stills: machine, head close-up, lower bay and fiber, robot variant |
| `out/variant-rack/` | The rack variant (section 8): STLs, `parts.json`, STEP, `render-rack.png`, `checks.md` |

## Answer first

- **It fits inside the 1000 x 850 mm frame with 0 clashes in all 7 build states and in the robot scene**, after
  eleven changes to the design notes' layout (listed in section 3). Without them it does not: as written, the
  bellows leaves nothing to clamp the head with, the full-width gas diffuser hits the Y module, the two feeders
  do not fit on the roof, and the laser's fiber bend has no room ([checks (a), (c)](out/checks.md)). 367 part
  pairs were intersected with exact OpenCascade booleans (manifold3d for tubes and robot links). 139 designed
  contacts are whitelisted by name, 120 in the machine and 19 in the robot scene; 115 and 12 of them touch with no
  shared volume, and the rest overlap on purpose (hoses on barbs and fittings, the heat exchanger drawn inside the
  cooling skid's envelope, adjacent robot link capsules).
- **No contact anywhere in the motion range.** The head group (head, clamp, arm, carriage, the hoses in the
  bellows, the re-shaped fiber and main powder hose, the bellows) over the full 200 mm Z stroke clears every
  fixed part by at least 5 mm (clamp plate inside the sunk collar). The bed over the full 300 x 300 mm travel
  clears everything by at least 15 mm (X module over the Y module); the power-meter head passes the glove
  ports at 28 mm. With the finished 40 mm test wall on the plate, the nozzle clears it over the whole XY
  travel from **Z = 30 mm** up, so rapid moves need the tip at least 2 mm over the wall top (12 mm at Z = 40).
  The door swings to 100 degrees with at least 1 mm to spare.
- **Stand-off:** the tip sits 12 mm over the substrate at the lowest Z and the powder focus (14 mm below the
  tip, the middle of the 12-16 mm range) 2 mm below the deposition surface; the 200 mm stroke builds walls up to
  200 mm with the bellows between 60 and 260 mm, exactly its rated range.
- **Fiber bend: 150 mm, which meets the brief's 150 mm but not the 200 mm the design notes estimate for the
  armored fiber.** The tight spot is the first bend at the laser's front panel. The rolling U-loop above the
  head has a 232 mm radius; the route uses 2.13 m of the 10 m fiber, and the rest coils (6.3 turns) on a
  Ø400 mm form in the lower bay. **The laser does not really fit across the lower bay:** a 727 mm Raycus
  RFL-C1000 box with ~90 mm for its rear water, power and signal connectors (estimate) leaves only a 67 mm fiber
  bend. A 200 mm bend needs a frame about 1,130 mm wide, or a laser rack beside the machine
  ([laser fit table](out/checks.md)).
- **Powder hose** S-span from the mixer to the moving head: 159 mm minimum radius over the stroke (100 mm is
  this folder's estimate of a safe minimum).
- **Glove ports reach every plate corner (490 mm at most, against an estimated ~600 mm reach) with the table
  centered or forward;** with the table at the back of its travel the far corners are 635 mm away. The back
  corners of the chamber floor are 816 mm away, so cleaning there needs the door open.
- **Robot variant:** the UR12e on a MiR250 reaches all 98 targets (7 x 7 over the 150 x 150 mm plate, at the
  substrate and at the top of a 40 mm wall) with the nozzle vertical, on one IK branch, within joint limits, with
  |sin q5| >= 0.87, |sin q3| >= 0.96 and every link at least 73 mm from the table, heater, MiR and the head
  itself. **All 27 docking errors (+-10 mm in X and Y, +-1 degree) keep the plate reachable with the same
  program**, and so do the corners of MiR's published accuracies, both VL-marker docking (+-3 mm, +-0.5 degree)
  and moving to a position without a marker (+-60 mm X, +-85 mm Y, +-4 degrees)
  ([MiR250 specifications](https://mobile-industrial-robots.com/products/robots/mir250/specifications)). The
  same program fails only past +-100 mm in X or +-360 mm in Y. But the plate moves up to 27 mm in the robot's
  frame across the +-10 mm, +-1 degree box, so every docking needs re-registration (fiducial or touch probe)
  before printing.
- **Footprint and height miss the targets.** The frame is 1000 x 850 mm, but with the feeder shelf, gas panel
  and O2 analyzer on the right side the machine takes **1,320 x 871 mm**, and the hood over the fiber loop
  reaches **2,142 mm** (target 2,000). The chamber is 0.383 m3. The 850 mm frame depth **fails the brief's
  < 0.8 m module rule**; a 36 in. door's clear opening is typically about 32-34 in. (813-864 mm, estimate), so
  the frame passes only a door whose clear width is measured at 34 in. or more. The hood (660 x 610 mm) and the
  feeder shelf (320 x 830 mm) pass easily.
- **A variant meets the 2.0 m height** ([section 8](#8-variant-rack-the-laser-in-a-19-inch-rack-1992-mm-tall)).
  The laser, controls, transformer and spare fiber go into a 19-inch rack beside the machine, which lets the lower
  bay be 150 mm shorter. The machine is then **1,992 mm** tall, with 0 clashes and a 200 mm minimum fiber bend. Its
  footprint with the rack is 2,460 x 871 mm, and it weighs about 687 kg (estimate).
- **Mass about 625 kg** (estimate): frame 177 kg, enclosure 127, lower bay 106, feeders and shelf 72,
  laser 57, motion 45, head 29, bed 13. Bought parts use the design notes' masses; made parts are volume x
  density.
- **Fidelity: B 12, D 58, M 31, A 0, C 0** ([FIDELITY.md](FIDELITY.md)). Only the laser is B among the head,
  laser, stages and feeders; the goal of no D there is not met until those parts are picked. FUYU's drawing of
  the FSL120 module the design names shows that the inline-motor version (735 mm long for a 300 mm stroke, its
  stroke off-center) would push its motor 87 mm through the chamber's front or back wall; the folded-motor
  version is needed, as modeled.

## 1. The model

Coordinates follow the design notes: origin at the front-left corner of the frame on the floor, X to the right,
Y to the back, Z up, millimeters. The frame is 1000 x 850 x 1600 mm (40 x 40 x 3 steel tube); the lower bay runs
to Z = 800; the chamber inside is 850 x 750 x 600 mm with its 10 mm floor plate's top at Z = 850 and a 6 mm roof.
The substrate top is at Z = 1092 (base plate 20 + two 80 mm modules + 25 mm insulation + 25 mm heater plate +
12 mm substrate). The head is fixed at X 500, Y 425 and moves only in Z; the Z module stands on the roof at the
back and carries the head on a 300 mm arm, and the head passes into the chamber through a fabric bellows.

Build states (the `state` field): 1 frame (feet, posts, rails, floor and roof plates); 2 motion (XY base plate,
Y and X modules, carriages, bellows covers); 3 bed and heater (insulation, standoffs, heater plate, cartridges,
substrate, clamps, thermocouple, power-meter head, the test wall); 4 head (nozzle with its powder-inlet block, window cartridge, focusing
module, collimator, QBH receiver and connector, clamp plate and block, Z arm, carriage, Z module, column,
gussets, sunk collar, bellows); 5 feeders and hoses (shelf, two feeders, Y mixer, hoses, gland, distributor
ring); 6 laser and lower bay (laser, shelf, cooling skid, HX, drip tray, electrical cabinet, HEPA, buck-boost
transformer, gas panel, O2 analyzer, exhaust hose, fiber and spare coil); 7 enclosure panels and door (walls,
front plate, door, window, glove ports, hinges, interlocks, light, diffusers, ports, lower-bay skins and doors,
hood). State 8 is the robot variant: a separate scene at X >= 1700 with the MiR250, a top module (estimate), the
UR12e, a fixed 700 x 700 mm table with the same heater stack, substrate and test wall, and the head with a local
shielding cup.

The UR12e uses Universal Robots' DH table (UR10e/UR12e,
[UR](https://www.universal-robots.com/articles/ur/application-installation/dh-parameters-for-calculations-of-kinematics-and-dynamics/))
and the joint limits of UR's ROS 2 description (elbow +-180 degrees,
[joint_limits.yaml](https://github.com/UniversalRobots/Universal_Robots_ROS2_Description/blob/rolling/config/ur12e/joint_limits.yaml)).
The analytic IK returns up to 8 solutions and is checked by forward kinematics: 0 bad of 2,000 random poses during
development and 0 of 500 in every check run. Links are capsules on the DH frames whose radii match UR's own
collision meshes within 2-3 mm (`FIDELITY.md`). The head hangs on the flange's side: its axis is 65 mm in front of
the flange face and the powder focus 264 mm below the flange center (estimate: 20 mm clamp plate). The robot
base sits 550 mm up on the MiR (300 mm MiR plus a 250 mm top module, estimate) and the plate center is 650 mm from
the base axis with the substrate top at Z = 812 (estimate: a 750 mm bench).

## 2. Checks (details in [out/checks.md](out/checks.md))

| Check | Result |
|---|---|
| (a) Clashes, states 1-7 and robot scene | 0 in every state; 120 + 19 designed contacts whitelisted, 115 + 12 at zero volume, the rest meant to overlap (hoses on barbs and fittings, HX inside the skid envelope, robot link capsules). Pairs found apart were re-checked as meshes (0 disagreed); a pair whose volume cannot be computed counts as a clash |
| (b) Head group over Z 0-200 mm (10 mm steps) | No contact; closest 5 mm (clamp plate in the collar at Z = 0), fiber 10 mm from the left wall and rails |
| (b) Bed over XY +-150 mm (25 mm steps) | No contact; closest 15 mm (X module over Y module), 28 mm power-meter head to glove port |
| (b) Head against the 40 mm wall over full XY | Clear from Z = 30 mm (2 mm over the wall) |
| (b) Door swing 0-100 degrees | No contact; 1 mm at 5 degrees near the hinge |
| (c) Stand-off and powder focus | 12 mm stand-off, focus 2 mm under the surface; bellows 60-260 mm over the stroke |
| (d) Fiber bend | 150 mm minimum (meets 150, not 200); loop radius 232 mm; 2.13 m used of 10 m |
| (d) Laser fit across the lower bay | Fails with rear connector room: 67 mm bend for the 727 mm box |
| (d) Powder hose S-span | 159 mm minimum radius |
| (e) Glove reach | All plate corners within 490 mm with the table centered or forward; 635 mm at the back of travel |
| (f) UR12e reach | 98 of 98 targets, 27 of 27 docking errors, MiR's spec corners all reachable; re-register after docking |

Run time 2 min 9 s for all checks, peak 0.79 GB (section 7).

## 3. Changes this model made to the design notes' layout

1. **Bellows seat:** the roof ring becomes an 80 mm deep collar sunk into the chamber (ID 320) with the bellows'
   lower flange at its bottom. As written (ring on the roof), the 60 mm compressed bellows puts its top flange at
   Z 1536 when the head's top is at Z 1524: the head sticks out of the roof only 68 mm at the lowest Z. With the
   collar the plate clamps the head 342 mm above the tip and leaves 68 mm of head above it for the clamp block.
2. **Ar diffuser** split into two plenums (X 100-370 and 630-900), clear of the Y module and base plate.
3. **Feeders** on a shelf outside the frame's right side (X 1000-1320, Z 1450), as the notes' "shelf on the right
   side of the frame" can be read: they do not fit on the roof inside the frame next to the hood.
4. **Laser** flat on a shelf above the cooling skid, front panel facing -X (front-facing, an 850 mm frame leaves
   no room for any bend). Its rear connectors then face the right side panel with 3 mm to spare: not workable,
   see the laser fit table.
5. **Fiber route** up the 32 mm gap between the chamber's left wall and the frame, through grommets in the floor
   and roof plates, then a rolling U-loop in the hood down to the QBH. The fiber never enters the argon: the
   bellows is the only gas seal around the head, so the brief's "sealed feedthrough" is the bellows.
6. **HEPA housing** in the lower bay, front right, so it stays inside the frame. The exhaust hose runs down the
   32 mm gap by the right wall, which takes a 3/4 in. hose (OD 27), not the notes' 1 in., then forward to Y 230
   above the floor plate (the laser, its shelf and the cooling skid fill the right side of the lower bay behind
   Y 300) and down into the housing's top.
7. **Powder inlets and window:** the notes put the four powder inlets (tip + 120) and the window cartridge in the
   same 30 mm of head. The inlets go on a 90 x 90 x 30 mm block on top of the nozzle (tip + 110-140), the window
   cartridge sits above it (tip + 140-170), and the focusing module is 30 mm shorter (estimate).
8. **Gas panel and O2 analyzer** outside the right side panel (the lower bay is full).
9. **Hood** over the Z tower and the fiber loop, X 40-700, its height set by the fiber loop.
10. **Power meter:** the table top's and insulation board's front-left corners are notched (R 56) so the Ø100 head
   at the table offset (-150, -150) clears them.
11. **Buck-boost transformer** on a shelf over the HEPA housing (notes: beside the electrical cabinet).

The powder path is a single hose from the Y mixer (beside the feeders, below the frame's top rail at Z 1560) to
an elbow on the clamp plate, then inside the bellows to a distributor ring around the head and four short hoses
to the jets; water, gas and head cables would ride a small Z energy chain that is not modeled.

## 4. Exports for the video worker

All meshes are binary STL in world millimeters at the home pose (x = y = 0, z = 40: the tip 12 mm over the
finished 40 mm wall). `out/parts.json`:

```
{ "model", "units": "mm", "frame": "...", "states": {"1": "frame", ..., "8": "robot variant (separate scene)"},
  "motion_groups": {"static", "y", "xy", "z", "bellows", "flexz", "flexy", "flexxy", "door": "<how to move each>"},
  "home_pose": {"x": 0, "y": 0, "z": 40, "note"}, "transform_note",
  "parts": [ {"name", "file": "stl/<slug>.stl", "subsystem", "color": "#rrggbb", "state": 1-8,
              "motion_group", "transform": 4x4 identity (row-major), "mass_kg", "grade", "source", "note",
              "bbox_mm": [[xmin, ymin, zmin], [xmax, ymax, zmax]]}, ... ],
  "flex": [ {"name": "fiber" | "main-powder-hose", "z_mm": 0 | 100 | 200, "file"} ],
  "robot_poses": "robot_poses.json", "robot_frames": "..." }
```

- Group `y` translates by (0, dy, 0) and `xy` by (dx, dy, 0), with dx and dy in -150..150; group `z` translates by
  (0, 0, z - 40) for z in 0..200; `bellows` stretches along Z between its fixed lower flange and the clamp plate;
  `flexz` parts (fiber, main hose) are re-shaped with z, so use the `flex` meshes at z = 0, 100, 200; `door`
  rotates about the vertical hinge axis given in `motion_groups`.
- Robot parts have `motion_group` `robot_frame_i`: a link mesh moves to pose k by T_i(k) @ inv(T_i(export)),
  with both 4x4 world transforms in `out/robot_poses.json` (133 poses: a 7-line raster over the plate, then ten
  4 mm layers of the 60 mm wall).
- `out/cuded1.step` holds the solids only (the fiber, hoses, distributor ring, fiber coil and robot capsules are
  meshes and are left out).
- The colors are per subsystem: frame gray, motion blue, bed and heater orange and red, head gold and copper,
  feeders green, laser purple, enclosure light gray, fiber yellow, hoses light blue.

## 5. Renders

`out/render-machine.png` (whole machine, enclosure ghosted), `out/render-head.png` (head, bellows, collar and the
nozzle over the test wall), `out/render-lower-bay-fiber.png` (lower bay with the front doors off: laser, coil,
fiber route), `out/render-robot.png` (UR12e on the MiR250 at the plate center). Each is under 70 KB.

## 6. Not done, or uncertain

- **The head, stages and feeders are envelopes (grade D)**, as in the design notes: no part has been picked, and
  this run's web-search budget was used up, so no new data sheets were found. The one maker drawing read, FUYU's
  inline FSL120, rules out inline motors (see `FIDELITY.md`); the folded FSL120-X drawing was not read. The laser box is B (Raycus single-
  module family, via the notes); the 1 kW box itself may differ.
- **Height 2,142 mm:** a straight head with the QBH on top needs the fiber to rise above the connector before it
  bends. At the top of the stroke the connector is at Z 1834, so even a 200 mm loop with a 50 mm strain relief
  tops out near Z 2,084 plus the hood. Options: lower the chamber floor about 140 mm (a ~660 mm lower bay; the rack
  variant in section 8 does this with 150 mm and is 1,992 mm tall), use a 90-degree beam-bender head (roughly
  300 mm less, not modeled), or run with the hood at ~2.15 m and take it off to move the machine.
- **The laser placement does not work as modeled** (no room for rear connectors); a separate 19 in. laser rack
  beside the machine (section 8), or a frame about 1,130 mm wide, is needed for a 200 mm fiber bend.
- **850 mm frame depth vs. the door:** CB 154's doors are not recorded; measure the clear opening.
- The XY cross table built from two 710 mm modules leaves the upper module cantilevered 295 mm on each side of the
  lower carriage; its stiffness and the bed's thermal growth were not checked.
- Not modeled: the gloves themselves (only the ports), cables and the Z energy chain, the chamber floor tray,
  pressure relief valve, HMI, Ar cylinders and the building exhaust run. Gloves hanging inside would reach the
  table's travel.
- The robot capsules, the 250 mm MiR top module, the bench height and the head's side mount are estimates; the
  robot's self-collision is checked only between the arm and the head, and the UR control box's position is not
  checked.
- Glove reach of ~600 mm is an estimate, not an anthropometric study.

## 7. How to re-run

```bash
PY=/tmp/venv312/bin/python      # cadquery 2.8, trimesh, manifold3d, python-fcl, pyvista
$PY custom-ded/cad/model.py     # 7 s, 0.75 GB peak: out/stl/*.stl, parts.json, robot_poses.json, cuded1.step
$PY custom-ded/cad/checks.py    # 2 min 9 s, 0.79 GB peak: out/checks.json, out/checks.md
$PY custom-ded/cad/checks.py robot fit    # one or more checks again, merged into checks.json
$PY custom-ded/cad/fidelity.py  # < 1 s: FIDELITY.md
xvfb-run -a $PY custom-ded/cad/render.py   # 6 s: out/render-*.png
$PY custom-ded/cad/model.py --variant rack     # 2 s: the rack variant, out/variant-rack/
$PY custom-ded/cad/checks.py --variant rack    # 38 s, 0.78 GB peak: out/variant-rack/checks.md
xvfb-run -a $PY custom-ded/cad/render.py --variant rack   # out/variant-rack/render-rack.png
```

Times are on the shared 4-core GitHub runner, 2026-12-16, with `ulimit -v 3500000`.

## 8. Variant "rack": the laser in a 19-inch rack, 1,992 mm tall

`model.py --variant rack` builds it and `checks.py --variant rack` checks it, writing everything to
[`out/variant-rack/`](out/variant-rack/checks.md). The baseline above is unchanged: same code path, same exports.

- **What moved.** Four things go into a 19-inch floor cabinet, 600 W x 1000 D x 24U (24 x 44.45 = 1,067 mm of rails,
  about 1,200 mm tall outside; size and mass are estimates). They are the laser (the Raycus box, 4U), the electrical
  cabinet's contents (as 8U of rack-mount controls, estimate), the buck-boost transformer and the spare fiber coil.
  The cabinet stands 140 mm to the left of the frame, its front facing away from the machine, with the laser's front
  panel toward the machine. What is left in the lower bay is the cooling skid, heat exchanger, drip tray and HEPA
  housing; the skid is the tallest (top at Z 550). So the lower bay is 150 mm shorter (top rail at Z 650). Everything
  above it (chamber, motion, head, feeders, enclosure, hood) is the baseline's geometry, 150 mm lower. The exhaust
  hose's run across the right gap drops with it.
- **Height 1,992 mm** (target 2,000; baseline 2,142). **Footprint with the rack 2,460 x 871 mm** (the machine alone
  is still 1,320 x 871). The chamber stays 0.383 m3 and the travel 300 x 300 x 200 mm. **Mass about 687 kg**
  (estimate), including 79 kg of rack and shelves (estimate).
- **Clashes: 0 in every build state** (1-7; 331 pairs, 116 designed contacts). The motion results match the
  baseline:
  - head over Z: at least 5 mm;
  - bed over XY: at least 15 mm;
  - the 40 mm wall is cleared from Z = 30 mm;
  - door swing: at least 1 mm.
- **Fiber bend: 200 mm minimum**, which meets the 200 mm estimated for the armored fiber. The fiber leaves the laser
  heading toward the machine at Z 700 and bends up at 200 mm into the frame's left gap. There it joins the baseline's
  rolling U-loop (232 mm). The route is 1.95 m, so the 10 m fiber that comes with the laser is long enough, with
  8.1 m coiled on a rack shelf.
- **BOM additions (estimates; no prices were read):**
  - the 24U 600 x 1000 cabinet with three fixed shelves, a brush panel and a power strip, about $1,000-1,500;
  - rack-mount cases for the controls, about $300;
  - about 3 m each of laser water hose and power and signal cable between the rack and the machine, about $150.

  No longer fiber is needed. The laser shelf and the electrical cabinet (design P12) leave the lower bay.
- **Trade-offs.**
  - The laser's front panel (key switch, emergency stop) faces the machine across the 140 mm gap. It needs remote
    wiring through its DB25 port (estimate).
  - The frame is still 850 mm deep, so it still fails the 0.8 m module rule. The rack (600 mm wide) passes.
  - The glove ports, stand-off and robot results are the baseline's: the parts above the lower bay moved as one
    rigid body.
