# The laser guard's door: a hinge, or a rail that stays on the guard?

A student commented on the CB 154 installation animation ([youtu.be/OL2TOwaDejM at 1:00](https://youtu.be/OL2TOwaDejM?t=60),
byu-vcl issue 444):

> With this design, either we'd have long rails sticking out past the enclosure (which could be difficult to move), or
> we'd have to manually attach and reattach them every time. Could we do a hinge instead of rail?

**Answer (2026-12-16): keep the sliding door, but cut its rails to the guard's width.** That is option I below, and it
is now in the model, the BOM and the drawings.

- **When the door is shut, nothing sticks out past the guard.** The rails now end at the guard's sides (730 mm long).
  They were 1,060 mm long and ran 410 mm past the guard, across the front of the gas module. Rails, door and carriages
  all stay on the process module, so moving a module means nothing to take off and put back.
- **When it is open, only the door sticks out:** 394 mm past the guard's right side, in front of the gas module, which
  is where the old door went too. It now rides on two small carriage plates at its left end, with eight roller wheels.
  A 5/8 in. aluminum tube along its top and bottom edges keeps the free end from flapping.
- **A hinged door doesn't fit the bench or the robot.** Hinged at one side, the door swings 554 mm out in front of the
  guard. On the CB 154 bench that is 281 mm past the bench's edge, into the robot arm's base at two of the four places
  the robot opens the door from, and between a person at the opening and an E-stop. Hinged at the top, the door reaches
  387 mm past the bench edge, and its edge stops 1.57–1.73 m above the floor, over the robot. A lift-off door has to be
  carried away and hung back every time, which is the chore the student wanted to avoid. A bi-fold or telescoping door
  needs a second window and a moving seam, or a second switch.
- **Changed parts:** the rails are shorter, and the door has gained two carriage plates, four more wheels and two
  stiffener tubes. Unchanged: the door, its window, handle, guard lock and position switch, its 515 mm travel, and the
  robot's door jobs. Cost: +$49–59 on BOM line S9.

![The guard door shut and open, before and after, from the animation's 1:00 viewpoint](renders/compare.png)

## Before and after, from the animation's viewpoint

The renders use the camera of the animation's guard-door shot (byu-vcl `lpbf-videos/video2_install.py`, beat 7,
`CAM_GUARD`), with the machine standing as it does on the CB 154 bench. The before renders are the model as it was at
`207e9418`, and the after renders are today's model. Each strip shows the door shut, half open and open (515 mm):

| Before | After |
|---|---|
| ![before](renders/before_strip.png) | ![after](renders/after_strip.png) |
| [the door sliding open (GIF)](renders/before_slide.gif) | [the door sliding open (GIF)](renders/after_slide.gif) |

Full-size frames are in [`renders/`](renders/). The animation itself is in byu-vcl and still shows the long rail.
Re-rendering it is byu-vcl's job. Its `video2_install.py` puts the rail and door on "after both modules stand" because
the rail reached across the gas module. With the shorter rails, the door can arrive already on the process module.

## Where the door is, and why it slides

- **The machine is PR 266's full machine** (`cad/lpbf_low.py`), not the fast track's FT-1. FT-1 has no guard door,
  because its stainless box and beam tube are its Class 1 enclosure (`fast-track/README.md`, the table of what FT-1
  leaves out), so nothing in `fast-track/` changes.
- **The door** is the sliding guard door on the front of the Class 1 guard (`lpbf_low.py` section 12; drawing
  DLP-184): 520 × 646 mm, drawn as a 4 mm envelope for 0.063 in. 5052 sheet around the OD 7+ window. It slides 515 mm
  to the right, toward the gas module, so that it clears the opening (x -320 to 180) and the chamber door's right
  draw latch (`MOTION["gdoor"]`).
- **The rails ran top and bottom from x -340 to 720 mm**, 1,060 mm long. The guard ends at x 310, so the rails
  reached 410 mm past the process module, across the front of the gas-and-vacuum module. That is why byu-vcl's video
  script puts the rail and door on only after both modules stand on the bench (`video2_install.py`, its
  assumptions).
- **Why it slides** (`low-profile.md`, the process module's notes): "A UR10e on the aisle side has nothing swinging at
  it, and the guard-lock switch stays locked while lasing or off atmosphere." The robot opens and closes it with a
  straight 515 mm pull on a bar at the door's left end (`analysis/robot/ops.py`, jobs `guard_door` and
  `guard_door_close`). The guard lock (BOM S2: IDEC HS5L spring lock and HS9Z-A51 actuator) and the HS6B guard-position
  switch sit at the right jamb.
- **What comes out through the opening:** the reservoir slides straight out on its dovetail (hand step U1.2, y -125
  to -520), and so does the powder drawer (M1.2). The plate and the build module come out through it too. Any door has
  to clear the whole opening for these.
- **The guard is not the argon boundary.** The chamber door's O-ring, inside the guard, is. No door option touches the
  argon seal.

## The two places the machine stands

- **CB 154** (byu-vcl `lpbf-videos/lpbfvid/stage.py`, the "enclosure" layout). The bench is 2,700 × 940 mm with its
  top at 857 mm, 30 mm off the enclosure wall that faces the atomizer. The printer stands in the middle of the bench,
  front to the aisle, with the guard's face 275 mm behind the bench's front edge (y -540 in the machine frame). The gas
  module is on the west side: its far end is 360 mm from the bench's west end, and the west wall is 250 mm past that.
  The MiR docks in the aisle in front of the rack, with its back edge 180 mm off the bench (`PRINTER_DOCK`), so the
  arm's base is at about (-800, -880).
- **The robot cell** (`analysis/robot/cell.py`): the tray sits in the Kardex opening and the VLM's front skin is at
  y -532. The MiR250 carries the arm's base at y -772 and drives along x to each job. The guard-door jobs try arm
  x 450, 300, 150 and -450 mm.

## The options

[`door_options.py`](door_options.py) reads the guard, door, rail, handle, lock, E-stops, rack and gas module off the
built model. It sweeps each kind of door through its opening and checks the sweep against both layouts: the aisle, the
robot's base, the E-stops a person at the opening must reach, and the reservoir and plate paths.

![Plan view of the nine door options on the CB 154 bench and in the robot cell](out/options_plan.png)

| | Option | In front of the guard (mm) | Past the CB 154 bench edge (mm) | Robot cell: arm positions it blocks | Past the guard's sides, shut / open (mm) | Verdict |
|---|---|---:|---:|---|---|---|
| A | Slider on the 1,060 mm rail (before) | 58 | 0 | none | 408 / 408 | the student's complaint: the rail sticks out, shut or open |
| B | Side-hinged, right edge | 554 | 281 | 300, 150 | 0 / 0 | no: swings into the aisle and the robot; cuts a person off from two E-stops |
| C | Side-hinged, left edge | 554 | 281 | -450 | 0 / 7 | no: swings into the aisle and the robot; cuts a person off from the rack's E-stop |
| D | Top-hinged, on gas springs | 660 | 387 | none (passes over) | 0 / 0 | no: open, its edge is 1.57–1.73 m up, over the robot, and the robot has to lift the handle to 523 mm above the opening's top |
| E | Lift-off, hung on hooks | 118 | 0 | none | 0 / 424 (parked) | no: carried off and hung back every time, and the lock engages only if it is hung true |
| F | Bi-fold, two 260 mm leaves | 270 | 0 | none | 0 / 0 | workable, but two leaves and two windows, a full-height fold seam, and the lock moves to the other jamb |
| G | Two telescoping leaves | 68 | 0 | none | 0 / 144 | workable, but twice the leaves, windows and rails, and a second switch or a link between the leaves |
| H | Full-extension slides, one leaf | 71 | 0 | none | 0 / 394 | as I, but the door stands 13 mm off the panels, so the light overlaps need a lip and the lock moves |
| I | **Slider on rails no longer than the guard** | 58 | 0 | none | 0 / 394 | **chosen:** the same door, lock and robot jobs; nothing past the guard when shut |

The full table, with each option's interlock, light seal, cost and parts to change, is [`out/options.md`](out/options.md),
and the numbers are in [`out/options.json`](out/options.json).

- **Why not a hinge, the student's suggestion.** The door is 520 mm wide, so its handle swings on a 530 mm radius.
  Side-hinged, it needs 554 mm in front of the guard. The CB 154 bench edge is 275 mm away, and in the robot cell the
  arm's base is 506 mm away. Hinged on the right, the open door stands across the robot's positions at arm x 300 and
  150, and across the reach from the opening to the guard's right-side and gas-module E-stops. Hinged on the left, it
  blocks arm x -450 and the rack's E-stop. The robot would also have to follow the arc instead of pulling straight, and
  the lock and switch would move to the swinging edge. The hinge side would also leave a door-length gap that needs a
  lapped light seal.
- **Why not top-hinged.** It is clear of the robot's base, but open it hangs over the robot and over a person at the
  opening, its edge 1.57–1.73 m above the CB 154 floor, and it reaches 387 mm past the bench edge.
- **Why not lift-off.** It is compact on paper, but it turns every opening into "lift 20 mm, carry 545 mm, hang it on
  hooks", for a person or the robot, and the lock re-engages only if the door goes back true.
- **Why not bi-fold or telescoping.** Both keep everything within the guard's width or close to it. The price is a
  second leaf and window, plus a moving joint in the light seal (bi-fold) or a second rail pair and switch
  (telescoping). Option I gets the same result with one leaf.
- **E-stops when the door is open:** in A and E–I, the open door covers the guard's right-side E-stop, as it does
  today, and the rack's and the gas module's E-stops stay in reach. Option I leaves that as it was.
- **The reservoir and plate paths** (x -109 to -71 and x ±150 through the opening) are clear in every option.
- **The pump and the wall.** The pump stands at the back of the gas module (y 1 to 280), well behind the door's plane
  (y -272.5). The west wall is at x 1,600 in the machine frame, 610 mm past the gas module's far end. No option comes
  near either. What does sit in the door's way is the gas module's E-stop box, out in front at x 870–940: the old rail
  ended 150 mm short of it, and the open door now ends 165 mm short of it.

## The change (option I)

| Part | Before | Now |
|---|---|---|
| Guard door rail (top + bottom) | 2 × 1,060 mm of the frame's 20 mm T-slot, x -340 to 720 | 2 × 730 mm, x -420 to 310: the guard's width |
| Guard door carriages (new) | none | two 6061 plates, 210 × 26 × 6 mm, at the door's left end (an 85 mm tail past its edge and 125 mm onto it), each screwed to the door's face through a 7 mm spacer and carrying four wheels in the rail's slot, in pairs 190 mm apart |
| Guard door stiffeners (new) | none | two 5/8 in. square aluminum tubes, 1/16 in. wall, 395 mm, on the door's face along its top and bottom edges, butted to the carriages |
| Roller wheels, McMaster 5537T353 | 4 | 8 |
| Door, window, handle, guard lock, position switch | | unchanged: the same plane, travel (515 mm) and overlaps |

In the model (`lpbf_low.py` section 12, `GUARD_DOOR_CAR`), each carriage plate is 1 mm in front of its rail. The top
carriage and the top tube pass 4.0 and 4.1 mm above the guard lock, and the tubes stay 2 mm off the rails, as the
door's edges do. With the door open, both carriages end at x 310, with the rails.

**Wheel loads, door open** (the moving set is 1.86 kg in the model, taken as 2 kg; wheel positions at x 110 and 300; the
5537T353 is rated 23 lb, 102 N):

| Case | 4 wheels (1 per position per rail) | 8 wheels (2 per position per rail) |
|---|---:|---:|
| The door's own weight | 15.7 N (0.15 of the rating) | 7.9 N (0.08) |
| Plus 50 N down on the free end (a hand resting on it) | 94.0 N (0.92) | 47.0 N (0.46) |
| 50 N out of plane at the free end | | 32.9 N (0.32) |

Four wheels would carry the door, but a hand resting on its free end would take one wheel to 92 % of its rating, so
the carriages have eight.

**Stiffness, door open.** Open, the door is a 395 mm cantilever. As drawn, it is a 30 mm border of 0.063 in. sheet
around a 2 mm polycarbonate window, and its out-of-plane EI is about 2.4 × 10⁶ N·mm². A 50 N push on its free end would
bend that about 440 mm: in practice, it would flap. With the two tubes, EI is 4.3 × 10⁸ N·mm², the same push moves the
free end 2.4 mm, and the tubes see 25 MPa. Any play of the wheels in the slot comes on top of that.

**What stays the same:**

- **Interlock.** The lock and the position switch stay at the right jamb, and the door's free edge closes against
  them in the same plane as before. The model's lock part still carries the Omron D4JL name it had before BOM S2
  replaced it with IDEC's HS5L.
- **Light-tightness.** The door plane (2 mm off the panels) and its 10 mm overlaps don't change.
- **Robot.** The handle, its position and the straight 515 mm pull don't change. The handle is at the door's left end,
  over the carriages, so the robot's pull goes straight into them.
- **Moving the machine.** With the door shut, nothing is past the guard. The rails are on the guard's frame, so the
  process module moves with its door. Before, the rails crossed the gas module's front.

**Cost:** S9 goes up by $48.64 to $58.64. That is four more wheels ($9.66 each, fetched 2026-11-22) and the two tubes
($10–20, an estimate, not fetched). The carriage plates come from 6061 offcut, and the rails, 0.66 m shorter, still
come out of the same four 8 ft lengths of T-slot. **The BOM total is now $123,548 – $196,280** (it was
$123,499 – $196,221). [`cost-scenarios.md`](../cost-scenarios.md) has the other scenarios; at the design's spec it is
$135.0k all new.

**Mass:** 299.6 kg on the tray (it was 299.4 kg).

## Checks re-run on the new model

| Check | On the new model | Before (2026-12-09, after D8) |
|---|---|---|
| Interference, M50 ([`interference.md`](../analysis/out/interference.md)) | 0 interferences in all six states and every sweep. The door's sweep comes closest at 1.0 mm, each carriage plate to its rail, by design; the stiffeners pass 2.0 mm from the rails | 0; the door's sweep came closest at 2.0 mm, door to panels |
| Interference, S25 and L75 (`analysis/out/variants/`) | 0 interferences in all six states and every sweep, for both; the door's sweep comes closest at 1.0 mm, as for M50 | 0; 2.0 mm |
| Hand operations, M50 ([`results-M50-guard-door.md`](../analysis/out/ops/results-M50-guard-door.md)) | 112 pass, 2 warn, 22 fail, 0 errors: all 190 steps the same as on 2026-12-09, and none of the 22 fails is at the guard or a door. U1.2, the reservoir out through the guard door: PASS, 0.85 mm. M1.2, the drawer: PASS, 0.3 mm | the same ([`results-M50-d8.md`](../analysis/out/ops/results-M50-d8.md)) |
| Robot jobs, M50 ([`ops_guard_door.md`](../analysis/out/robot/ops_guard_door.md)) | all 14 jobs pass, each from the same MiR position and with the same tightest clearance and pair as on 2026-12-09. Opening the door: 5.4 mm, finger tip to the window; closing it: 18.8 mm | [`ops_d8_M50.md`](../analysis/out/robot/ops_d8_M50.md) |
| Completeness audit and BOM reconcile | the carriages and stiffeners are custom parts (106, was 104); every document that quotes the total agrees ([`bom-reconcile.md`](../analysis/out/audit/bom-reconcile.md)) | |
| Mass budget ([`mass.md`](../analysis/out/mass.md)) | 299.6 kg on the tray, the process module 103.6 kg | 299.4 kg, 103.4 kg |
| Drawings ([`drawings/`](../drawings/)) | 184 part sheets. Two are new: DLP-176, the carriages (two, one of each hand), and DLP-177, the stiffeners (two). The six guard-panel sheets and the door's move up two numbers, to DLP-178–184. The other 175 part sheets and the six assembly sheets are unchanged | 182 part sheets; the door was DLP-182 |

## Not done, and open

- **The open door still covers the guard's right-side E-stop** from a person at the opening, as it did before. The
  rack's and the gas module's stay in reach.
- **The door's open stop isn't drawn,** and it wasn't before. At full travel the carriages' right ends reach the
  rails' right ends (x 310), so a stop (a T-slot end cap or a bumper in the slot) has to hold the door at 515 mm.
- **The carriages are drawn as envelopes** (plate and wheels together). The wheels' fit in the slot, the plate's hole
  pattern and the tube-to-carriage joint are for the first build.
- **Wheel play now shows at the lock.** The lock's actuator, on the door's free edge, is about 400 mm from the
  nearest wheel, so the free edge moves 2–3 times the wheels' play in their slot (before, wheels at that end set it).
  Check the HS9Z-A51's alignment tolerance against that on the first build.
- **Machining hours** for the carriages and tubes aren't in `machining/hours.csv` (line X1).
- **The tube price is an estimate,** not fetched.
- **The animation still shows the long rail,** and re-rendering it is for byu-vcl.

## Reproduce

From the repo root:

```bash
/tmp/venv/bin/python desktop-lpbf/guard-door/door_options.py              # options figure, table, wheel loads, bending (about 40 s)
xvfb-run -a /tmp/venv/bin/python desktop-lpbf/guard-door/render_door.py --tag after \
    --title "After: rails no longer than the guard; the door hangs from carriages at its left end"   # about 2 min
/tmp/venv/bin/python desktop-lpbf/guard-door/compare_renders.py           # renders/compare.png
```

The before renders came from the same `render_door.py --tag before`, run on the model as it was at `207e9418`.
