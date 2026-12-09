# Machining review: can BYU's shops make the machined parts? (issue #260, PR #266)

This is a review of the machined parts in `cad/lpbf_low.py` (M50 module) by open-source CAM and scripted
design-for-machining (DFM) rules. It covers what BYU's shops list, what a 3-axis mill, a 4th axis and a lathe can and
cannot reach, and the tools to buy. Nothing here has been quoted by a shop. A BYU machinist reviewed the build animation;
the first section answers him.

## D8 (2026-12-09): the 8 mm window and the zero-point clamps 44 mm lower, and the chain re-run

D8 ([decisions.md](decisions.md#d8-2026-12-09-the-window-b3-by-robot-no-prc-optics-or-control) items 1 and 2) changed four
machined parts of the default model (M50):

- **The window flange:** its seat is 3 mm deeper for the Ø100 × 8 mm window (73.7 cm³, was 80.8).
- **M50's zero-point arms:** the hangers are 44 mm longer, since the clamps hang 44 mm lower (pin faces at z −165). The
  pair's block grows from 100 × 105 to 100 × 149 mm of 3.5 in. plate, and their cutting time from 120 to 154 min.
- **The zero-point posts:** 115 mm long (were 71).
- **The zero-point module plates:** the same parts, 44 mm lower.

The frame and the floor plate are the same as D7's: the inventory's STL export of each is byte for byte the same. So
`freecad_cam.py`, `camotics_sim.py` and `holder_check.py` were not re-run, and their programs and results stand. B3's new
parts (its two arms, its plate's pull stud and the plunger holes in its heater block) are not in the inventory, which reads
the default model (M50).

**Re-run, in the order under "Run, in order":** `inventory.py` (76 machined parts, the same), then `dfm.py`,
`setup_plan.py`, `per_setup.py` and `hours.py`:

| | D7 (above) | D8 |
|---|---|---|
| Hours, 4th axis / 3-axis | 370.0 / 389.4 | **370.5 / 389.9** |
| M50's zero-point arms (h) | 4.8 | 5.3 |
| Setups, 3-axis / with a 4th axis (setup_plan) | 185 / 92 | 185 / 92 |
| Waste, frame / floor / lid (per_setup, cm³) | 2545.3 / 1063.5 / 725.2 | the same |

X1 stays 187.0 h: the arms, posts and plates are B3's line, and their machining is still not in X1's hours, as that
line's notes say.

## 2026-12-09 (later): the tensile-bar modules, and the chain re-run

The tensile-bar modules ([decisions.md](decisions.md) item 4, [tensile-bars.md](tensile-bars.md) §10: B3 and the M50C)
change the machined parts in four ways (the model is in `cad/lpbf_low.py`, `cad/joints.py`, `cad/module_params.py` and
`cad/modules_low.py`):

- **The floor port.** It is a 119 x 100 mm R12 rounded rectangle through the floor plate (was the Ø96 bore), with a
  135 x 129 R20 rebate, 6 mm deep, round it underneath. A new 6061 **port insert** fills it for S25, M50, the M50C and L75:
  a plug flush with the floor's top that carries the Ø96 spigot bore, on a 6 mm flange in the rebate. Four M4 flat heads
  hold it, into helical inserts in the rebate's ceiling, and the module dowels now press into that ceiling. B3's body
  fills the port itself. The floor's two M6 module-screw inserts are gone: x ±58 is inside the port now.
- **The 140 mm rise.** The legs, the optics bridge posts and the recoater motor bracket (drawn as a block up from the
  base plate) are 140 mm longer. The zero-point release valve stays at its height, on a new 6061 angle on the back-left
  leg, since the base plate it stood on is 140 mm lower.
- **The lid stack for B3's beam.** The lid's bore is Ø88 (was Ø56). The window flange is a Ø107 core with six screw lugs
  and a Ø85 bore, and the retaining ring opens to Ø80. The drawer is 104.4 mm wide for the Ø100 cover slide, and the
  frame's two front lid screws at x ±42 went with it, so the frame drills 16 lid-screw inserts (was 18).
- **Smaller changes.** The 161 mm hollow rod; the Z mounting flange and bracket for the KR2602A-0160; the overflow bin's
  left cam brackets, 7 mm wide (was 9); the zero-point arms, plates and posts; the M50 field-stop insert; and the LP
  blanking cap, which follows the adapter boss (Ø41.1, was Ø40.8).

**Script changes.**

| Script | Change |
|---|---|
| `freecad_cam.py` | Floor A: the Ø96 helical trepan is gone. The port is cut in the slots' Profile op, now "Port 119x100 R12 and slots 124x8 and 20x144 through" (T9, 3 mm a pass to z -23.2). Floor B: a new Adaptive op cuts the rebate round the port, on the edges `pick_edges("port_rebate")` returns: the rebate ceiling's outer wire and the port's wire, not the six drill holes' circles. It cuts one 6 mm level at 25 % stepover in 5.8 min; two 3 mm levels at 15 % took 16.3. Floor B's ID clamp now has its top 2 mm under the rebate's ceiling (z 12; was 15). Frame A's label says 16 M5 STI holes. |
| `setup_plan.py` | P-S1-4 is the 119 x 100 R12 port, profiled through with the slots (T5): the 106 x 87 slug, 0.5 kg, drops, so it is held, and its walls are the plug's 0.1 mm fit, so they are probed. P-S2-2b is new: the rebate (T5, 5.8 min programmed, Ra ≤ 0.8 µm on the ceiling, which is the plug flange's sealing face). P-S2's ID clamp grips the port's long walls (y ±50). F-S2-5 drills 16 lid-screw holes. The port's kerf and the rebate's volume come from `module_params` (`PORT_RECT`, `PORT_REBATE`). |

**Re-run, in the order under "Run, in order"** (both parts posted; then the floor alone again, with
`FREECAD_CAM_PARTS=floor`, after the rebate op and the clamp height), `camotics_sim.py`, `holder_check.py`, `dfm.py`,
`setup_plan.py`, `per_setup.py` and `hours.py`:

- **Inventory.** 76 machined parts, up from 74: the port insert and the zero-point valve bracket.
- **G-code.**
  - Floor A drops the trepan's 5.3 min. The port and slots' profile is 8.29 min (was 4.79 for the slots).
  - Floor B adds the rebate's 5.84 min, and four Ø4.2 holes with Ø3.3 tips for the port screws' inserts. The two
    Ø6.3 holes for the module screws' inserts are gone.
  - Frame A drops the two G83 holes at x ±42. Frame B was re-posted, and its Adaptive paths moved slightly; the other
    frame programs are the same apart from the time stamp.
  - Recount: floor A 49.94 min (was 51.73), floor B 23.55 (was 17.59).

| CAMotics | Before (the ribs' run, above) | After |
|---|---|---|
| Rapids through stock, all 8 setups | 0 | **0** |
| Frame: model / simulated (cm³), gouge > 1 mm, leftover > 1 mm | 1540.96 / 1547.53, none, 0.025 cm³ | 1541.51 / 1547.98, **none, 0.025 cm³** |
| Frame time, CAMotics (min; B / A / C0 / C90 / C180 / C270) | 7.37 / 41.81 / 11.11 / 2.84 / 10.61 / 1.59 | 7.28 / 41.74 / 11.11 / 2.84 / 10.61 / 1.59 |
| Floor: model / simulated (cm³) | 1097.12 / 1099.08 | 975.58 / 977.20 |
| Floor: gouge > 1 mm, leftover > 1 mm | none, 0.001 cm³ | **none, none** (the deepest leftover is 0.71 mm) |
| Floor time, CAMotics (A / B, min) | 51.87 / 18.19 | 50.09 / 24.33 |
| Loose pieces | port slug 52.6 cm³, slot core 18.3 cm³ | port slug 184.0 cm³, slot core the same |

- **The first floor B run left 33.6 cm³ and made six rapids through stock.** No op cut the rebate, so the drills' rapids
  crossed it. The rebate op fixed both.
- **Holder, spindle, fixture and travel check:** 0 collisions in all 8 setups. The tightest tool to a fixture is still
  2.76 mm (T7 to floor B's fixture plate). T9 passes the port's ID clamp at 3.25 mm.
- **`per_setup.py`:** the floor's waste is 1063.5 cm³ (was 942.1), the lid's 725.2 (was 658.3) and the frame's 2545.3
  (was 2545.9).
- **`dfm.py`, `setup_plan.py`, `hours.py`:**

| | Before (74 parts) | After (76 parts) |
|---|---|---|
| Hours, 4th axis / 3-axis | 359.1 / 377.3 | **370.0 / 389.4** |
| CAM / setups (4th / 3-axis) / cutting / deburr and inspect | 173.6 / 125.3 / 143.5 / 32.5 / 27.5 | 177.6 / 128.8 / 148.2 / 35.2 / 28.0 |
| Setups, 3-axis / with a 4th axis (setup_plan) | 180 / 89 | 185 / 92 |
| Vendor-feed minutes on the mill, frame / floor (setup_plan) | 108 / 54 | 108 / 60 |
| Chamber body, frame + floor (h) | 26.3 | 26.3 |
| Programmed run time, frame / floor (min) | 75.8 / 70.2 | 75.6 / 74.4 |

- **The 10.9 h added, part by part** (4th-axis plan): the port insert 4.2 (new; B1's) and the zero-point valve bracket
  3.5 (new; B4's), the recoater motor bracket +0.7 (920 to 1676 cm³), the LP blanking cap +0.6, the legs +0.5, the
  bridge posts +0.5, the window flange +0.3, the floor +0.2, the drawer +0.2, the zero-point arms +0.2, the rod and the
  retaining ring +0.1 each, and the frame -0.2 (123 holes, was 127).
- **X1** (bom.csv): G1 73.2 to 73.7 h, F5 30.5 to 31.0, M1 25.1 to 25.8. X1 is now 187.0 h (was 185.3), $8,080-21,700
  at the line's $40-100/h with its 15-30 h of sheet work (was $8,012-21,530). The port insert's 4.2 h are B1's (its
  machining estimate covers the modules' shop work) and the valve bracket's 3.5 h B4's. The window flange and ring,
  10.9 h (+0.4), are tagged L7, which prices only the window.
- **The recoater motor bracket is drawn as a block** from the base plate to the motor, now 140 mm taller. Built, it is a
  plate or a weldment, and its hours come down.

**Not re-run:** `cam_sim.py` (the sweep and the reach images), `residual_report.py`, `toolpaths.py`, `chamber_reach.py`
and `route_calcs.py`. The port insert and B3's body are lathe and wire-EDM parts, with no CAM here. B3's body, the M50C's
longer cylinder and the other modules' parts are not in the inventory, which reads the default model (M50).

## 2026-12-09: the ports, the upper slot and the cam brackets, and the chain re-run

Today's model changes the chamber's machined parts in three ways (decisions.md items 7, 8 and 16):

- the default model now draws the LW and BW ports with their windows, the LW purge, the LP blanking cap and the layer
  light behind the BW window;
- the upper inlet slot (FR-14) is cut, with its plenum;
- the overflow bin's cam brackets are screwed up through their legs.

The last CAM post was on c44d2ef's model. I compared the parts with boolean differences of the solids (the working tree
with the riser at x 16; de783ac, which moved it to x -24 and re-chamfered the BW window, changes no machined part):

- **Frame.** 1538.1 cm³ (was 1582.5): 44.6 cm³ more is cut away, and 0.28 cm³ is filled in.
  - Left wall:
    - the LW port, a Ø40.2 x 5.5 window seat and a Ø31 bore through (14.9 cm³);
    - four M4 x 10 tapped clamp holes;
    - the purge's SAE-4 port and its Ø4 passage (1.2 cm³).
  - Back wall:
    - the BW window's seat, 4.5 deep, and its obround slot R10.25 through (18.0 cm³ together);
    - five M4 x 10 tapped holes, three for the BW clamp frame and two for the layer light bracket;
    - the upper inlet slot, 100 x 6.35 for its outer 12 mm and 100 x 4 through the last 4 mm (8.8 cm³);
    - the upper plenum's four M4 STI holes and two Ø3 pin holes.
  - Top face: 18 lid-screw insert holes, down from 20. The two at x ±20 on the back wall, over the upper slot, are gone.
    Filling them is the 0.28 cm³.
- **Floor plate.** 1096.2 cm³ (was 1096.6). The bin brackets' eight M4 STI holes in the underside are 12 mm deep (was
  7.5): the insert's 6 mm, then Ø4 for the tip of the M4 x 50 screw that now comes up through the leg. The two holes of
  each pair are 8 mm apart (was 10).
- **Lid.** 967.8 cm³ (was 975.9). The LP port is a Ø24 bore through the lid, 28° off vertical (8.2 cm³), with a face
  O-ring groove round it (Ø31.2-35.8, 1.3 deep) and four M4 x 8 tapped holes for its blanking cap. The two screw holes at
  x ±20 are gone. The lid is not programmed in FreeCAD, so it changes only `dfm.py`'s numbers.

**Script changes.**

| Script | Change |
|---|---|
| `freecad_cam.py` | Frame C180 (the back wall) had one Profile of every inner wire of the outer face. On today's model that would have profiled the BW seat through the whole wall, and the 6.35 mm upper slot with a 6.35 mm tool. Each feature now has its own op, on its own loop of model edges (`EDGE_LOOPS`, `pick_edges`). The inlet slot is a Profile inside its loop (new kind `profile_edges`, T9). The BW seat is cut by Adaptive with T9, and the obround slot by Adaptive with T3 and a 5 mm entry helix (`helix_d`: with the default, the tool's diameter, Adaptive found no start point in a slot 20.5 wide). The upper slot's outer step is a straight slot down its centerline with T9, 3 mm a pass (new kind `slot_line`, a Custom op; FreeCAD paths carry feed in mm/s). Its 4 mm exit is a Profile with T15, 1 mm a pass. |
| `freecad_cam.py` (tools and holes) | T15 is new: a 1/8 in. 2-flute end mill 22 mm out of an ER16 collet, from a 2 in. OAL long-length one. T4's 12 mm can't reach 16.5 mm down, and tooling-bom A1's 1.5 in. OAL would leave 16 mm in the collet. `wall_ops`: a plain Ø4 step under an SAE-4 port is a gas passage, so it is drilled 4.2, not 3.3; the LW purge's 1/8 in. tube goes through its passage. Frame A's label says 18 M5 STI holes. |
| `holder_check.py` | `CUTTERS[15]`: T15 in the ER16 chuck, 1/2 in. of flute, 2 in. overall. |
| `inventory.py` | `kind()`: Thorlabs and SM1-class parts are bought, as in `render_build.kind()`. The layer light's SM1L05 lens tube, drawn as 6061, had counted as a machined part. The layer light's heat sink and clamp are drawn tilted, since the light looks in at an angle. They are now exported square to their own principal axes (`TILTED`, `square_up()`). Tilted, their bounding boxes gave `dfm.py` the wrong bar and plate and `cam_sim.py` the wrong reach directions. |
| `dfm.py` | `ROUND_KEYS` adds the heat sink: Ø1.625 in. bar x 46 mm, not 1.5 in. plate. |
| `setup_plan.py` | F-S2-5 drills 18 lid-screw holes. F-S3-2 (left) and F-S3-3 (back) list and time the new features. The ports are cut by `monitoring_parts.py`, not `lpbf_low.CHAMBER_OPS`, so their volumes come from the boolean difference above (`PORT_CM3`). T19 is the long 1/8 in. end mill, and `FC_TOOL` maps freecad_cam's T15 to it. |
| `hours.py` | `SEAL` adds the LP blanking cap, which sits on the lid's face O-ring. `LATHE` adds the layer light's heat sink. |

**Re-run, in the order under "Run, in order"** (`FREECAD_CAM_PARTS` unset, so both parts were re-posted), then
`cam_sim.py --only sweep`, `dfm.py`, `setup_plan.py`, `per_setup.py` and `hours.py`:

- **Inventory.** 74 machined parts, up from 68. The six added are the LW window clamp ring, the BW window clamp frame,
  the LP blanking cap, and the layer light's heat sink, clamp and bracket.
- **G-code.**
  - Frame C90 (left wall) adds the LW port's two steps (T3 helix, in rings from the outside in), the purge port, its
    passage and the clamp holes: 0.35 to 2.79 min.
  - Frame C180 (back wall) is 2.24 to 10.24 min, with 8 tool changes. The upper slot's exit, 1 mm a pass at 247 mm/min,
    is 4.2 min of it.
  - Frame C270: only the O2 port's passage changed (4.2 mm, so one tool change fewer).
  - Frame A drills 18 M5 STI holes (was 20). Floor B drills the bin brackets' holes 12 deep. Frame B, frame A and floor B
    were re-posted, so their Adaptive paths moved slightly. `frame_C0.ngc` and `floor_A.ngc` are byte-identical apart from
    the time stamp, and the committed copies are kept.
  - Recount: frame 73.59 min (was 63.12), floor 69.32 min (was 69.24).

| CAMotics | Before (c44d2ef) | After |
|---|---|---|
| Rapids through stock, all 8 setups | 0 | **0** |
| Frame: model / simulated (cm³), gouge > 1 mm, leftover > 1 mm | 1584.09 / 1589.98, none, 0.017 cm³ | 1540.11 / 1546.66, **none, 0.025 cm³** |
| Frame time, CAMotics (min; B / A / C0 / C90 / C180 / C270) | 7.28 / 41.90 / 11.11 / 0.36 / 2.41 / 1.58 | 7.37 / 41.81 / 11.11 / 2.84 / 10.63 / 1.59 |
| Floor: model / simulated (cm³) | 1097.59 / 1099.55 | 1097.12 / 1099.08 |
| Floor: gouge > 1 mm, leftover > 1 mm | none, 0.001 cm³ | **none, 0.001 cm³** |
| Floor time, CAMotics (A / B, min) | 51.87 / 18.09 | 51.87 / 18.19 |
| Loose pieces | port slug 52.6 cm³, slot core 18.3 cm³ | the same |

- The frame's leftover deeper than 1 mm is now at three SAE-4 ports (the LW purge's is new), where the port tool, which
  is not programmed, cuts the thread and the O-ring cone.
- **Holder, spindle, fixture and travel check:** 0 collisions in all 8 setups, as before. The tightest tool to a fixture
  is still 2.76 mm (T7 to floor B's fixture plate).
  - T15's shank passed 0.16 mm from the stock at the upper slot's two ends. The exit and the outer step both ended at
    x ±50, so a straight-shank 1/8 in. end mill brushed the step's end walls. A necked long-reach end mill would clear
    them, as would a step that ends 0.5 mm past the exit. The model now has that step: 0.58 mm (the re-run on the fixed
    model, below).
  - The stock model against CAMotics differs by 0.89 / 0.04 cm³ on the floor and 0.80 / 0.04 cm³ on the frame (was
    0.45 / 0.03).
- **`cam_sim.py --only sweep`:** the six new parts take two setups each, except the heat sink, which takes six with
  15.6 % of its skin unreached (the fins and the SM1 bore: it is a lathe part). The lid takes three (was two), for the
  LP port's tilted bore. The frame's sweep adds -x for the LW port. The cam brackets' setups are the same.
- **`per_setup.py`** (the five detailed parts): the frame's waste is 2546.8 cm³ (was 2502.3), the lid's 658.3 (was 650.3),
  the floor's 942.1 (was 941.6); the door and the build module are the same.
- **`dfm.py`, `setup_plan.py`, `hours.py`:**

| | Before (68 parts) | After (74 parts) |
|---|---|---|
| Hours, 4th axis / 3-axis | 331.0 / 346.4 | **359.1 / 377.3** |
| CAM / setups (4th / 3-axis) / cutting / deburr and inspect | 158.8 / 114.8 / 130.2 / 31.9 / 25.2 | 173.6 / 125.3 / 143.5 / 32.5 / 27.5 |
| Setups, 3-axis / with a 4th axis (setup_plan) | 162 / 80 | 180 / 89 |
| Frame, vendor-feed minutes on the mill (setup_plan) | 98 | 108 (F-S3-2 1.5 to 4.3, F-S3-3 7.7 to 15.8, F-S2-5 5.3 to 4.8) |
| Chamber body, frame + floor (h) | 25.7 | 26.3 |
| Programmed run time, frame / floor (min) | 65.0 / 70.1 | 75.8 / 70.2 |

- **The six added parts come to 26.8 h** (4th-axis plan): the heat sink 8.4, the LP blanking cap 4.3 (1 h of it
  inspecting a sealing face), the LW clamp ring 3.6, the BW clamp frame, the layer light bracket and its clamp 3.5 each.
  They are monitoring-bom.csv lines (M0-04, M0-13, M0-14, M3-02), not X1's. The first three are bought as cut flat parts;
  M3-02's estimate for the layer light's three made parts went from $50-100 to $150-400.
- **Changed parts:** the frame 16.2 to 16.8 h (127 holes, was 108), the lid 6.8 to 7.5 h (52 holes, was 48; 3-axis 7.3
  to 9.3 h with its third setup). The cam brackets' counterbores are gone (plain Ø4.5 holes, as the 2026-12-06 section
  asked): `dfm.py` counts 4 holes (was 6), and their hours are the same.
- **X1** (bom.csv): of X1's groups only G1 changed, by +1.3 h (frame +0.6, lid +0.7, floor 0). The 5.0 h X1 still
  carried for the funnel block, standing since 2026-12-06 for the overflow bin's 6061 shop parts, is now those parts' own
  hours: the cam brackets 3.7, the shaft's front support 4.1 and the sensor bracket 3.5, 11.3 h in all. X1 is now 185.3 h
  (was 177.7), about $8,000-21,500 at the line's $40-100/h with its 15-30 h of sheet work (bom.csv, 2026-12-09).
- The heat sink's hours are high for what it is: `setup_plan.py` and `hours.py` count it as a milled part with six
  setups. On a lathe it is two operations, and its fins and SM1 thread are drawn as an envelope.

**What the re-run found in the model** (the model is drawn in `cad/lpbf_low.py`, `cad/joints.py` and
`cad/monitoring_parts.py`, which this pass didn't change; three of these were fixed in the model later on 2026-12-09, and
the frame re-run on it below):

- **Layer light bracket: the screws sat on the arm. Fixed.** The flange's two Ø4.5 holes (z 69.2) bottomed out 0.1 mm
  above the arm's top face (z 66.85). `dfm.py` gave a 0.15 mm web, and an M4 socket head (Ø7) would have sat 1.15 mm
  into the arm. `frame_features.py`'s `BW_BRACKET` now puts both holes at z 72.25 (was 69.25), in the bracket and in the
  back wall's two tapped holes behind them. An ISO 4762 M4 head seated on the flange clears the arm by 1.9 mm, and
  `dfm.py`'s thinnest web on the bracket is 3.15 mm. The flange's sharp inside corner along the arm (24.5 mm) needs the
  cutter's radius; since the drawings' re-run on 2026-12-09 its sheet says so.
- **Upper slot under the lid gland.** The slot's outer step tops out at z 115.18, 2.2 mm under the lid O-ring groove's
  floor (z 117.35), where the groove (y ≈ 98-102.6) crosses the step (y 99-111). The 3.35 mm `lpbf_low.py`'s comment gave
  is true only of the 4 mm exit (z 114); the comment now gives both and points to decisions.md for the ledge over the
  slot. The O-ring's squeeze on that 2.2 mm web over 100 mm is not checked here. The chamber FEA later found the wall
  over the slot too weak in its worst case, so the slot now has two ribs (below, and decisions.md).
- **The upper slot's two steps ended at the same x ±50. Fixed.** `lpbf_low.py`'s `UPPER_SLOT` has `step_extra` 0.5: the
  6.35 mm step now ends at x ±50.5 and the 4 mm exit still at ±50, and `freecad_cam.py`'s slot runs to ±47.325. T15's
  shank clears the stock by 0.58 mm (was 0.16).
- **The BW obround slot** runs 0.94 mm past the inner left wall (x -140.94) and 0.5 mm into the chamber, so it notches the
  back-left R10 corner. The CAM follows the model there.
- **The heat sink** has 0 mm webs where its Ø2 hole and its Ø26.29 SM1 bore meet other faces: it is drawn as an envelope.
- **`lpbf_low.py` said the lid has 20 M5 screws. Fixed:** it says 18, as joints.py draws.
- **Tooling:** T15 (setup_plan's T19), a long-length 1/8 in. end mill, is now `tooling-bom.csv` line A15 (later on
  2026-12-09): Lakeshore Carbide's 1/8 x 3/4 LOC x 2 1/2 in. OAL, 2 flutes, uncoated, two at $13.45. The CAM and the holder
  check model a 1/2 in. LOC x 2 in. OAL tool at the same 22 mm stick-out; the longer flute and shank only change how much
  sits in the collet. The tooling to buy for this job is $3,745.60 (was $3,718.70).

**The frame re-run on the fixed model** (later on 2026-12-09): `inventory.py`; the frame alone into `freecad_cam.py`
(`FREECAD_CAM_PARTS=frame`) and `camotics_sim.py --parts frame`; then `holder_check.py`, `dfm.py`, `setup_plan.py`,
`per_setup.py` and `hours.py`. The floor plate came out of the inventory byte-identical, so it was not re-posted.

- **The frame** is 1538.07 cm³ (was 1538.15). Against the first run's frame, the boolean difference is the two tapped
  holes 3 mm higher and each end of the upper slot's step 0.5 mm longer (38 mm³ each).
- **G-code:** only `frame_C180.ngc` changed, and `frame_C_haas.nc` with it: the two holes' G83 moves to X72.25 and the
  slot's ends to Y±47.325. The other frame programs came out byte-identical apart from the time stamp. The frame's
  recount is 73.60 min (was 73.59), C180 10.25 (was 10.24).
- **CAMotics** (the frame's six setups): 0 rapids through stock; model / simulated 1540.03 / 1546.59 cm³; no gouge deeper
  than 1 mm, and 0.025 cm³ left deeper than 1 mm, as before; C180 10.64 min (was 10.63). The floor's results are kept.
- **Holder check:** 0 collisions in all 8 setups. T15's shank is now 0.58 mm from the stock at the exit's ends (was 0.16;
  the check works on a 0.5 mm grid), and its ER16 holder stays 5.5 mm off. The tightest tool to a fixture is still
  2.76 mm.
- **Hours and setups did not move:** 359.1 / 377.3 h, 180 / 89 setups, 108 vendor-feed minutes on the mill and 75.8 /
  70.2 programmed minutes; `hours.csv` and `hours.json` came out byte-identical. F-S3's recount is 25.04 min (was 25.03)
  and its CAMotics time 26.18 (was 26.17), and `per_setup.py` gives the frame 2546.9 cm³ of waste (was 2546.8).

**The ribs across the upper slot** (later on 2026-12-09): with the slot as one 100 mm window, the wall over it failed the
chamber FEA's worst case, so FR-14 now cuts it as three windows that leave two ribs at x ±17, 5 mm wide through the 4 mm
exit and 4 mm through the step (`lpbf_low.UPPER_SLOT` ribs; [decisions.md](decisions.md#what-the-2026-12-09-changes-moved)).
`freecad_cam.py` slots the outer step down each window's centerline (three `slot_line` ops) and profiles each window's exit
(three ops, on `EDGE_LOOPS` `upper_exit_1` to `_3`). The same frame-only chain as above, in the same order:

- **The frame** is 1539.1 cm³ (was 1538.1); FR-14 removes 8.17 cm³ (was 9.18). The floor plate came out of the inventory
  byte-identical again.
- **G-code:** `frame_C180.ngc` and `frame_C_haas.nc` changed; the other frame programs came out identical apart from the
  time stamp. The frame's recount is 73.55 min (was 73.60), C180 10.21 (was 10.25).
- **CAMotics:** 0 rapids through stock; model / simulated 1540.96 / 1547.53 cm³; no gouge deeper than 1 mm and 0.025 cm³
  left deeper than 1 mm, as before; C180 10.61 min (was 10.64).
- **Holder check:** 0 collisions in all 8 setups. T15's shank is still 0.58 mm from the stock, at the slot's outer ends
  (the windows' ends at the ribs have the same 0.5 mm of step past the exit). The tightest tool to a fixture is still 2.76 mm.
- **Hours and setups did not move:** `hours.csv` came out unchanged (359.1 / 377.3 h). F-S3-3 is 15.7 min (was 15.8),
  F-S3's recount 25.00 min (was 25.04) and its CAMotics time 26.15 (was 26.18); the frame cuts for 73.4 min (was 73.5)
  and `per_setup.py` gives it 2545.9 cm³ of waste (was 2546.9). `dfm.py` counts 354 faces (was 336); the step's square
  floor edges, which a flat end mill leaves anyway, are now in three pieces.

**Not re-run:** `cam_sim.py --only detailed` (the reach images of the five detailed parts), `residual_report.py`,
`toolpaths.py`, `chamber_reach.py` and `route_calcs.py`. The taps, reamers, STI taps and SAE port tools are still not
programmed.

## 2026-12-06: the overflow bin in place of the funnel block, and the chain re-run on e4f2088's model

The overflow funnel block, its KF-40 port, the jar and the jar's clamp are gone (decisions.md items 9 and 10,
[powder-recovery.md](powder-recovery.md)). A 316L bin on two cam shafts takes their place, with the 2.6 mm O-ring groove
that e4f2088 cut. The last CAM post was on 4599d9f's model. I compared the parts with boolean differences of the solids:

- **Floor plate.** The overflow slot is 20 x 144 (was 20 x 104). The bin brackets' eight M4 STI inserts replace the
  funnel's four. The plate is 1096.6 cm³ (was 1113.1).
- **Frame.** One hole moved: the inlet plenum's seventh M4 STI insert on the back wall, at z 34, from x 0 to x -8 (robot-build
  round 10, 1f83a2d). The volume and area are the same, and the boolean difference is 183 mm³ each way.
- **Door and lid.** Unchanged.

**Script changes.**

| Script | Change |
|---|---|
| `inventory.py` | `kind()`: the bin is a welded sheet part, like the plenums. It is bought finished with its groove cut (BOM M4), so `hours.py` doesn't cost it. Its shafts, cranks and lobes count as machined: they are 17-4 PH, which the model draws as `ss304` or `steel`, so `kind()` called them bought. |
| `dfm.py` | Those three parts are sized from round bar along their own axis (y). The round-part rule takes the diameter across x and y, which for these parts is their length. Stainless removal rates now cover `ss304`. |
| `setup_plan.py` | P-S1-5 cuts the 20 x 144 slot. P-S2-4 drills `J:bin_brackets` (eight inserts) in place of `J:funnel` (four), so 14 M4 STI holes in all. |
| `hours.py` | `SEAL` has `overflow_bin_316l` in place of `overflow_funnel`. `LATHE` adds the shafts (groove and flats) and the lobes (off-center bore). |
| `freecad_cam.py` | Labels only: the slot op says 20 x 144. |

**Re-run, in this section's order** (`FREECAD_CAM_PARTS` unset, so both parts were re-posted):

- **Inventory.** 65 machined parts, up from 57.
  - Added (12): the bin's cam shafts, left and right cranks, front and back lobes, four cam brackets, the right shaft's
    front support, the sensor bracket and the grip fin; and the door balance's cranks, right housing and left spring seat.
    The door balance's parts were never costed before.
  - Removed (4): the funnel block, the jar's grip fin, the jar's sensor bracket and the door drive's shaft and disc.
- **G-code.**
  - Frame: only `frame_C180.ngc` changed, where the moved hole's G83 is now at Y-8, so `frame_C_haas.nc` changed with it.
    The other five frame programs are byte-identical apart from the time stamp, and the committed copies are kept.
  - Floor A: the slot op runs 4.09 to 4.78 min.
  - Floor B: the bin brackets' 8 holes replace the funnel's 4, and the adaptive was re-posted.
  - Recount: frame 63.12 min (was 63.22), floor 69.24 min (was 68.39).

| CAMotics | Before (4599d9f) | After (e4f2088) |
|---|---|---|
| Rapids through stock, all 8 setups | 0 | **0** |
| Frame: model / simulated (cm³), gouge > 1 mm, leftover > 1 mm | 1584.09 / 1589.98, none, 0.017 cm³ | the same |
| Frame time, CAMotics (min; B / A / C0 / C90 / C180 / C270) | 7.37 / 41.90 / 11.11 / 0.36 / 2.41 / 1.58 | 7.28 / 41.90 / 11.11 / 0.36 / 2.41 / 1.58 |
| Floor: model / simulated (cm³) | 1114.12 / 1115.94 | 1097.59 / 1099.55 |
| Floor: gouge > 1 mm, leftover > 1 mm | none, 0.001 cm³ | **none, 0.001 cm³** |
| Floor time, CAMotics (A / B, min) | 51.18 / 17.93 | 51.87 / 18.09 |
| Loose pieces | port slug 52.6 cm³, slot core 12.7 cm³ | port slug 52.6 cm³, **slot core 18.3 cm³** (7 x 131 mm: hold it) |

- **Holder, spindle, fixture and travel check:** 0 collisions in all 8 setups, as before. The tightest tool to a fixture is
  still 2.76 mm (T7, the 4.2 mm drill, to floor B's fixture plate). The stock model against CAMotics differs by
  0.89 / 0.04 cm³ on the floor and 0.45 / 0.03 cm³ on the frame (unchanged).
- **`cam_sim.py --only sweep`** (the 1/8 in. reach that gives `dfm.py` its setup counts) now covers all 65 parts. Its last
  run predated rounds 5-6, so 29 parts were missing from it and dfm gave them 2 setups by default.
- **`dfm.py`, `setup_plan.py`, `per_setup.py`, `hours.py`:**

| | Before (57 parts) | After (65 parts) |
|---|---|---|
| Hours, 4th axis / 3-axis | 287.3 / 302.3 | **317.9 / 334.3** |
| CAM / setups (4th / 3-axis) / cutting / deburr and inspect | 132.1 / 98.6 / 113.6 / 33.2 / 23.2 | 150.0 / 110.6 / 127.0 / 32.5 / 24.5 |
| Setups, 3-axis / with a 4th axis (setup_plan) | 137 / 67 | 155 / 75 |
| Floor plate (h; vendor-feed minutes on the mill) | 8.7; 53 | 9.0; 54 (P-S1-5 5.3 to 5.9 min, P-S2-4 5.9 to 6.8) |
| Chamber body, frame + floor (h) | 25.4 | 25.7 |
| Programmed run time, frame / floor (min) | 65.1 / 69.3 | 65.0 / 70.1 |

- The 12 added parts come to 46.5 h. The bin's parts are 36.0 h: shafts and each lobe set 4.5 h each, each crank 3.5 h,
  brackets 3.8 h, front support 4.1 h, grip fin 4.1 h, sensor bracket 3.5 h. The door balance's three parts are 3.5 h
  each.
- The four removed parts were 16.2 h. The floor plate adds 0.3 h.
- All of these are `hours.py`'s estimates.
- The cranks are two pieces of Ø5 rod welded to the shaft. The hours give them a machined part's CAM and setup time,
  which stands in for the weld fixture. The weld itself is not costed.

**DFM on the new parts** (for the drawings; the parts are drawn in `cad/lpbf_low.py` and `cad/joints.py`, which this pass
didn't change):

- **Cam brackets: 0.5 mm walls in X, none in Y.** Each leg is 9 mm wide (X), with two Ø8 x 33 mm counterbores 5 mm
  either side of its middle (joints.py `bin_brackets`, M4's `CBORE`). They leave 0.5 mm walls in X.
  - The front pair's legs are 18 mm long (Y, `BIN["brackets_y"]` -56 to -38). Their counterbores, 4 mm from each end (Y 4
    and Y 14 in cad/drawings.py's feature table), are tangent to the leg's front and back faces, so the wall there is zero.
  - The back pair's legs are 16 mm long (Y 52 to 68). Their counterbores, 3 mm from each end, break 1 mm through the front
    and back faces, open over a 5.3 mm chord for the full 33 mm. `dfm.py` measured only the largest of the four solids, so
    it reported neither; since the second pass below it measures both pairs. A drawing of one bracket x 4 would be wrong
    for the back pair.
  - A wider leg alone doesn't fix this. A plain Ø4.5 hole, with the screw head on the foot, does.
  - Assembly run 16 also found the counterbores tight for the drivers: the screwdriver can't reach the heads, and the
    nutrunner touches the bracket ([assembly.md](assembly.md), round 11).
- **Grip fin: sharp inside corners.** The I-section is drawn with sharp concave edges (120 mm along y). The drawing needs
  the end mill's radius.
- **Not drawn yet:** the lobes' radial M3 set-screw holes; the shafts' E-clip grooves and set-screw flats; the crank grips'
  ring grooves.
- **Door balance's left spring seat:** an M8 thread in a 2.8 mm plate is about two threads.
- **The brush cartridge's holder** (two per machine, BOM M5) is not among the 65 (68 since the second pass). The
  inventory builds the default model, which has the blade holder; the brush holder is the same blank plus four M3 holes.

**Second pass, later on 2026-12-06: three more turned parts, and `dfm.py` on every piece of a part.**

| Script | Change |
|---|---|
| `inventory.py` | `kind()` counts each crank's grip (acetal, Ø8 x 14 with a Ø5.2 bore, drawn as mat `misc`) and the door balance shaft (a 303 shaft and arbor, plus its 6061 left arbor, drawn as `ss304`) as machined, as `cad/render_build.py` and the `EXTRA` list in `cad/drawings.py` already did. |
| `dfm.py` | Every distinct piece of a part drawn as several is measured once and timed once per copy (copies agree in volume, area, sizes and face count). Until now it measured the largest piece and took the rest for copies of it. 303 is timed at the table's stainless rates and acetal at its 6061 rates: both are estimates, not sourced. The three new parts are sized from round bar along their own axis. |
| `hours.py` | `LATHE` adds the grips and the door balance shaft. A part drawn as several pieces is set up by its largest piece: the 300 mm fixture-plate rule reads `dfm.json`'s `bbox_mm`, not the span of the pieces where they sit in the machine. |
| `route_calcs.py` | `STAINLESS` adds the door balance shaft. |

**Re-run, in this section's order:** `inventory.py`, `cam_sim.py --only sweep`, `dfm.py`, `setup_plan.py`,
`per_setup.py`, `hours.py`, then `route_calcs.py` ([manufacturing-route.md](robot-build/manufacturing-route.md)).

- **Inventory:** 68 machined parts, up from 65. Of the other parts only the left crank changed, to 655.4 mm³ (was 184.1),
  now that 813dbb8 makes it a valid solid.
- **Sweep:** the new parts and the left crank changed. The left crank still takes two setups, now -y and -x (were +x and
  +z).
- **`dfm.py`:** I ran the old and the new script on the same inputs, and 55 of the 68 rows are identical. The other 13 are
  the 11 parts whose pieces differ (the door balance shaft among them) and the two acetal grips.
- **`per_setup.py`** (the five detailed parts) came out the same.

| | Before (65 parts) | Second pass (68 parts) |
|---|---|---|
| Hours, 4th axis / 3-axis | 317.9 / 334.3 | **331.0 / 346.4** |
| CAM / setups (4th / 3-axis) / cutting / deburr and inspect | 150.0 / 110.6 / 127.0 / 32.5 / 24.5 | 158.8 / 114.8 / 130.2 / 31.9 / 25.2 |
| Setups, 3-axis / with a 4th axis (setup_plan) | 155 / 75 | 162 / 80 |
| Chamber body, frame + floor (h) | 25.7 | 25.7 |

- **The three added parts come to 14.9 h.**
  - Each grip is 4.5 h: CAM 2.7, setups 1.5, cutting 0.02, deburr 0.25.
  - The door balance shaft is 5.9 h: 3.3, 2.2, 0.17 and 0.25. The sweep gives it three setups (both ends and the side).
    `setup_plan.py` finds no 4th-axis saving because it swings the two pieces where they sit, 331 mm end to end (165 mm on
    the HRT210); held one piece at a time, one rotary setup would do, 0.75 h less. On a lathe it is two operations.
- **Measuring piece by piece, with the setup rule, takes 1.8 h off six parts:**
  - the legs, 4.6 to 4.2 h: vise setups, and the right-hand leg's eight holes counted;
  - the AprilTag plates, 4.0 to 3.5 h: vise setups;
  - the zero-point arms, 5.2 to 4.6 h: the smaller arm had been timed as the larger;
  - the cam brackets 3.8 to 3.7 h, the enclosed beam tubes 3.7 to 3.6 h, the guard-door handle 3.6 to 3.5 h.
  - The cam shafts, Macor rings, door balance cranks and door handle change by 0.05 h or less.
- **What measuring every piece finds:**
  - **Cam brackets.** The back pair has two holes each, its Ø4.5 clearances, with 0.75 mm webs. Its Ø8 counterbores read
    as open corners (r 4 mm, 33 mm tall, 277° of the circle), which is the breakout above. The front pair reads as before.
  - **Chamber legs.** The right-hand leg (18 x 36 x 140 mm, cut from 1 in. plate) has eight holes. Four of them are the
    tapped M4 for the bin sensor's bracket and the shaft's front support, which `dfm.py` had never seen. Its thinnest web
    is 3.0 mm (3.5 mm on the other three legs).
  - **Door balance cranks and shaft.** The left crank's Ø6 hole for the spring's end and the left arbor's Ø6 bore are
    counted now. `dfm.py` calls both "tapped M6", because Ø6 is a nominal size, but both are plain holes: 0.3 min of
    tapping each that isn't there.
  - The shaft's 303 piece has no holes drawn. Its M12 x 1 end thread is not modeled.
- **The two grips are the same part,** but `hours.py` costs CAM per part row, so their 2.7 h of CAM is counted twice, as for
  the left and right cranks. An acetal spacer of that size from a catalog may do (not checked), which would save 9.0 h.

**Not re-run:** `cam_sim.py --only detailed` (the 3-axis reach images of the five detailed parts; the floor's still shows
the 20 x 104 slot), `residual_report.py`, `toolpaths.py`, `chamber_reach.py`. The taps, reamers and STI taps are still not
programmed.

**The older sections below are kept as written** and still name the funnel block. Round 6's drill table gives the floor's
M4 STI holes as "outlet plenum 6, funnel 4", which are now outlet plenum 6 and bin brackets 8. The 37-part review's DFM
table and design-change list give the funnel block's sharp internal edges and match its radius to the overflow slot's.
Where they differ, this section is current.

## Round 6 (2026-11-25): setup C programmed, CAMotics and the holder check on the final programs, hours re-run

Sterling asked on 2026-11-25 for everything round 5 left undone. For machining that was three things:

- program the frame's setup C, the four walls on the rotary;
- run CAMotics on the final programs;
- regenerate `setup_plan.json` and the hours tables.

All three are done. Nothing here has been run on a machine, quoted, or reviewed by a machinist.

- **Setup C is programmed.**
  - FreeCAD 1.0.2 programs it as one job per A index, joined into one Haas program with the A moves,
    [`frame_C_haas.nc`](analysis/out/machining/gcode/frame_C_haas.nc).
  - It cuts every wall feature the model has: the door opening, the inlet slot, the bores, the SAE ports and the
    insert, pin, rail and through-beam holes.
- **CAMotics on all eight final programs:** 0 gouges and 0 rapids through stock.
  - The frame's leftover deeper than 1 mm falls from 31.8 cm³ in 27 places to 0.017 cm³. All of it is at the two SAE-4
    ports, where the port tool cuts the thread and the O-ring cone.
  - The floor plate is clean, apart from its two slugs.
  - CAMotics 1.2.0 ignores the A axis: a test hole programmed after `G0 A90` went in from the top face. So each index is
    simulated as its own 3-axis program.
- **Holder, spindle, fixture and travel check on the final programs:** 0 collisions in all eight setups.
  - The dummy-floor plate is now flush with the frame, 312 x 222 (was 330 x 240). On the rotary it had stood 9 mm proud of
    every wall, and the 1/4 in. end mill's ER16 holder came within 2.5 mm of it.
- **Phase 2, the merged model** (4e95878, with the zero-point clamp posts): the frame is unchanged. The floor plate gains
  four M6 STI post holes, and three other joints moved. Re-posted, re-simulated and re-checked, it is still clean: 0 gouges, 0
  rapids through stock, 0 collisions. Hours: 302.3 h with 3-axis setups, 287.3 h with a 4th axis, over 57 parts.
- **Drills fixed.** Reading the programs, not the checks, found this one: every modelled step was drilled with the largest
  drill that fits, and the model draws an STI hole at the insert's major diameter.
  - The lid's 20 M5 STI holes got a 6.0 mm drill. The insert's major is 6.04 mm, so the STI tap would have had nothing
    left to cut.
  - Insert and dowel holes now get the drill for their part number.

### Setup C: the four walls on the rotary

The frame sits on the dummy-floor plate on the HRT210's platter, with its z axis along A (machine X). A is 215.9 mm above
the table, on a 2-1/2 in. riser (setup_plan.json F-S3). [`freecad_cam.py`](analysis/machining/freecad_cam.py) programs
one FreeCAD job per A index, each in the machine frame at that index:

- X runs along the frame's z;
- the wall being cut faces +Z;
- work zero is on the A axis.

The rotations are setup_plan.json's `a_axis.index`. The four jobs are posted, then joined into one Haas program.

| Index | Wall up | What it cuts | Tools | CAMotics (min) |
|---|---|---|---|---|
| A0 | front | door opening 220 x 92 R6.5 through the 16 mm wall, adaptive | 1/2 in. end mill | 11.1 |
| A90 | left | recoater bore Ø18, helix-milled; the through-beam's Ø10.8 x 1.32 O-ring counterbore, helix-milled, and its M6 x 0.75 tap drill through | 1/2 and 1/4 in. end mills; 5.2 mm drill | 0.4 |
| A180 | back | inlet slot 120 x 8 through, profiled in 3 mm steps; argon SAE-4 port, helix-milled to its 25/64 in. tap drill, and its Ø4 passage; 7 M4 STI plenum holes; 2 Ø3 pin holes; 4 M4 rail holes tapped through | 1/4 in. end mill; 4.2, 3.3 and 2.9 mm drills | 2.4 |
| A270 | right | KF-25 bore Ø25.4 and recoater bore Ø18, helix-milled; the through-beam as on the left; O₂ SAE-4 port and passage; 4 M5 STI vacuum-adapter holes; 4 M4 STI bearing-cap holes; 4 Ø3 pin holes | 1/2 and 1/4 in. end mills; 5.3, 5.2, 4.2, 3.3 and 2.9 mm drills | 1.6 |

- **How the walls' features are found.** `wall_ops` reads them off the model: cylinders whose axis is the wall's normal,
  inside the wall, grouped per hole.
  - Steps wider than 9 mm are helix-milled. The 18 and 25.4 mm bores get the 1/2 in. end mill; the 10.8 mm counterbores
    and the SAE ports get the 1/4 in.
  - The rest are drilled with the hole's tap or STI drill, from the step at the hole's mouth to the hole's bottom.
  - The inlet slot is the one non-circular hole in the back wall's face. It is profiled with the 1/4 in. end mill.
- **The joined program.** Before each index it:
  - turns the coolant and spindle off;
  - sends Z to machine home with `G53 G00 Z0.`. The plate's corners swing 192 mm about A, so no work plane is safe for
    indexing;
  - unclamps, indexes and clamps: `M11`, `G00 A90.`, `M10`.

  Tool changes are written `T3 M06`. The program ends back at A0 with M30. The clearance planes are Z 130 at the front
  and back and Z 175 at the sides, above the plate's edge.
- **Not programmed:** the spot drills, the M4 and M6 x 0.75 taps, the STI taps, the 3 mm reamer, and the SAE-4 port tool
  (spot face, O-ring cone, 7/16-20 thread). setup_plan.json times them with its vendor model.
- **Check at the machine:**
  - the HRT210's direction parameter: A90 must bring the left wall up;
  - which side the motor box is on (assumed -Y);
  - the brake codes for the shop's control.

### CAMotics on the final programs

[`camotics_sim.py`](analysis/machining/camotics_sim.py) cut all eight programs at 0.5 mm, chained in the part frame as
before. Results are in [`camotics_sim.json`](analysis/out/machining/camotics/camotics_sim.json).

- **The A axis.** CAMotics 1.2.0 logs an A move as an XYZ move to the same point and goes on cutting as if A were 0
  ([`a_axis_test.json`](analysis/out/machining/camotics/a_axis_test.json): a 6 mm hole programmed after `G0 A90` went
  in from the top face).
  - So each index's block, which is the posted per-index program, is cut on the blank turned into that index's machine
    frame.
  - The result is turned back into the part frame and chained like any other setup.
  - The Haas program is those four blocks with the A moves between them.
- **Docker:** `--memory 3g --cpus 1.5`, 32 mm slabs; about 20 min for all eight on the shared runner.

| Setup | Cut away (cm³) | Rapids through stock | CAMotics (min) | Recount (min) | FreeCAD's estimate (min) |
|---|---|---|---|---|---|
| frame B, bottom up | 445.0 | 0 | 7.4 | 7.0 | 11.5 |
| frame A, top up | 426.3 | 0 | 41.9 | 41.6 | 47.3 |
| frame C, A0 front (door) | 323.2 | 0 | 11.1 | 10.5 | 15.9 |
| frame C, A90 left | 4.5 | 0 | 0.4 | 0.4 | 1.6 |
| frame C, A180 back | 17.7 | 0 | 2.4 | 2.2 | 6.0 |
| frame C, A270 right | 15.1 | 0 | 1.6 | 1.5 | 6.2 |
| floor A, top up | 426.6 | 0 | 51.2 | 51.0 | 58.9 |
| floor B, bottom up | 205.7 | 0 | 17.7 | 17.2 | 25.0 |
| **frame / floor plate** | | **0** | **64.7 / 68.9** | **63.2 / 68.2** | **88.4 / 84.0** |

| Part | Model (cm³) | Simulated (cm³) | Gouge deeper than 1 mm | Leftover deeper than 1 mm | Deepest leftover | Loose pieces |
|---|---|---|---|---|---|---|
| frame | 1584.1 | 1590.0 (+0.37 %) | none (deepest 0.5 mm, voxel noise) | 0.017 cm³ in 48 spots, all at the two SAE-4 ports (round 5: 31.8 cm³ in 27 places) | 1.22 mm | none |
| floor plate | 1115.8 | 1117.2 (+0.13 %) | none | 0.001 cm³ (single voxels at the port's lower edge) | 1.0 mm | port slug 52.6 cm³, slot core 12.7 cm³; both drop in setup A |

- **What the extra volume is.** Apart from the ports' 0.017 cm³, the 5.9 cm³ on the frame and the 1.4 cm³ on the floor
  plate lie within 1 mm of the model's surface. They are threads, the STI inserts' thread depth, reaming stock and voxel
  skins.
- **The SAE ports' leftover.** It is the O-ring cone (Ø12.89 to Ø11.11 over 1.6 mm) and the thread ring outside the
  9.92 mm tap drill. The port tool (tooling-bom H1) and the 7/16-20 tap (H3) cut them.
- **The walls, model beside CAMotics:**

  ![](analysis/out/machining/camotics/camotics_frame_walls.png)

- **Cutting time.** The frame is 64.7 min in CAMotics, up from 59.7 min (2026-11-22, with setup C cutting only the door).
  Of that, 4.4 min is the walls and 41.9 min is setup A, where the lid gland's 1/8 in. tool alone takes 35 min. The floor
  plate is 68.9 min, up from 61.2: round 5 moved its outline's bottom 8 mm into floor B, as a 1/4 in. adaptive. None of
  these counts include acceleration, tool changes or A indexing.

### Holder, spindle, fixture and travel check on the final programs

[`holder_check.py`](analysis/machining/holder_check.py) sweeps the whole tool assembly along every move, as on
2026-11-23. On the rotary:

- each index is a 3-axis setup in that index's machine frame;
- the dummy-floor plate turns with the part, while the platter, housing, motor box and riser stay put;
- the stock carries over from index to index.

Results are in [`holder_check.json`](analysis/out/machining/holder_check.json).

| Setup | Collisions | Tightest holder to stock (mm) | Tightest tool to fixture (mm) |
|---|---|---|---|
| frame B | 0 | 4.1 (T2's ER32 nut) | 5.0 (T2's flutes, edge clamp) |
| frame A | 0 | 4.0 (T2's ER32 nut) | 10 or more |
| frame C, A0 | 0 | 10 or more (T3 shank 8.9) | 10 or more |
| frame C, A90 / A270 | 0 | 10 or more | 3.85 (the 1/4 in. end mill's flutes from the plate's edge, cutting the through-beam counterbore 3.5 mm above the frame's bottom) |
| frame C, A180 | 0 | 10 or more | 6.65 (4.2 mm drill, plenum holes at z 4.5); the 1/4 in. end mill's holder 10 or more (2.5 with the 330 x 240 plate), its flutes 8.25 |
| floor A | 0 | 4.8 (T9's ER16 nut) | 3.0 (T2's flutes, edge clamp) |
| floor B | 0 | 10 or more | 2.76 (4.2 mm drill, fixture plate) |

- **Travels on the rotary.** The tool-centre span is at most 102 mm along X (the A axis) by 210 mm along Y. The spindle
  nose stays 393-489 mm above the table, inside the VF-4's 107-742 mm. At Z home every tool tip clears the part and the
  fixtures by 271 mm or more.
- **The stock model agrees with CAMotics.** This check's chained stock has 0.45 cm³ that CAMotics' doesn't, and CAMotics'
  has 0.03 cm³ that it doesn't, out of 1590 cm³ (frame). For the floor plate it is 0.89 and 0.04 cm³ of 1117 cm³.

### Drills for insert and pin holes

Until now `freecad_cam.py` drilled every modelled step with the largest of its 3.3, 4.2, 5.0 and 6.0 mm drills that fits.
The model draws an STI hole at the insert's major diameter, so CAMotics and the holder check, which compare against the
model, couldn't see the problem:

- the lid's 20 M5 STI holes and the floor's 4 Z-mount M5 STI holes got 6.0 mm. The M5 insert's major is 6.04 mm;
- the M6 STI holes (legs, module flange) got 6.0 mm, against the 6.3 mm STI drill;
- the 6 mm dowel holes got 6.0 mm, leaving nothing for the reamer.

The 2026-11-22 note that the six Ø7.3 steps of the legs and the module flange "need a 7.3 mm drill" was wrong for the same
reason. They are M6 STI holes, which take the 6.3 mm STI drill and an STI tap.

Each hole is now drilled once, from its mouth to its bottom, with the drill for what goes in it:

| What goes in the hole | Drill | Holes |
|---|---|---|
| M4 STI insert (McMaster 91732A656) | 4.2 mm (tooling-bom D9 is 4.22), now to the hole's bottom (the step under the insert had a 3.3 mm drill) | floor: outlet plenum 6, funnel 4; frame walls: plenum 7, bearing cap 4 |
| M5 STI insert (91732A261) | 5.3 mm (D10) | lid 20, vacuum adapter 4, Z mount 4 |
| M6 STI inserts (91732A262, 91732A782) | 6.3 mm (D11) | legs 4, module flange 2 |
| 6 mm dowel pin (93600A686) | 5.8 mm, then the 6 mm reamer (F1) | frame and floor dowels 2 + 2; the floor's module dowel and diamond-pin holes 2 (FP-07, a plain blind 6 mm hole) |
| 3 mm dowel pin (93600A304) | 2.9 mm, then the 3 mm reamer (F2) | frame walls 6 |

- **Where the rule comes from.** On the floor plate it is the part number joints.py cut each hole for (`PN_DRILL`, from
  inventory.py's parts.json). On the walls it is the diameter the model draws at the hole's mouth (`TAP_DRILL`). The lid
  and the frame's dowels are named in their ops.
- **Tapped holes.** A screw joint's hole drawn at the thread's nominal size is tapped and gets its tap drill (M4 3.3,
  M5 4.2, M6 5.0). No current hole is one, but the zero-point clamp posts may add some.
- **Everything else** keeps the old rule.
- **What it changes.** Re-posting changed only these drill ops. FreeCAD's Adaptive op isn't bit-for-bit repeatable: a
  re-post moves its paths by about 0.01 mm. So the committed results are from the posted programs that CAMotics cut.

### Setup plan and hours, re-run

This is the run on the round-5 model (4b2232e). The committed files are the merged model's, in
[phase 2](#phase-2-the-floor-plate-on-the-merged-model-with-the-zero-point-clamp-posts) below. Everything was re-run:
`inventory.py`, then [`dfm.py`](analysis/machining/dfm.py),
[`setup_plan.py`](analysis/machining/setup_plan.py), [`per_setup.py`](analysis/machining/per_setup.py) and
[`hours.py`](analysis/machining/hours.py).

- **53 machined parts, up from 48 in the committed tables.**
  - Rounds 4 and 5 added six: the door's draw-latch brackets, the overflow-jar sensor bracket, the PB1 stand rails, the
    recoater sensor clamps, the reservoir pull tab and the Z sensor bracket.
  - The rod end is now a 316L feedthrough block, not an end cap.
  - The door's robot lift lug is gone.
  - Nine others were renamed or reshaped.
- **Two counting errors fixed on the way.**
  - `inventory.py` counted Solid Sealing's weld-in feedthroughs, which are bought, as a machined part, because their name
    starts with "Rod end".
  - `dfm.py` timed every solid of a part as a separate piece. The rod end's block carries eight loose slivers (0-39 mm³)
    where its wire channel cuts between the feedthrough bores, so it was timed nine times: 8.7 h. It now counts pieces
    of at least 2 % of the largest. The slivers are a model artifact in `cad/modules_low.py`, left for the model's owner.
- **[`setup_plan.json`](analysis/out/machining/setup_plan.json).**
  - **Workholding:** it now describes what the holder check checked: edge clamps and no end tabs (F-S1, P-S1), the flush
    dummy-floor plate (F-S2, F-S3), and the port's expanding clamp (P-S2).
  - **Ops:** the floor's outline is split between P-S1 and P-S2. F-S3 is listed per index as programmed.
  - **`program`:** each frame and floor setup carries the FreeCAD jobs, the G-code recount, CAMotics' time and the
    rapids-through-stock count.
  - **Setups:** 130 with 3-axis setups only, 63 with a 4th axis, over 53 parts (was 118 and 58 over 48). hours.py counts
    65 with a 4th axis, because it fixes the frame at 3 and the floor plate at 2.
  - **Time on the mill at vendor feeds:** frame 98 min, was 112. The walls are now itemised at 27 min, against a
    41 min guess. Floor plate 50 min, was 51.
- **[`per_setup.json`](analysis/out/machining/per_setup.json):** re-run on the current model. The front still has the
  most that only it can reach (318.9 cm³, the door opening).

| | CAM | Setups | Run | Deburr + inspect | Total |
|---|---|---|---|---|---|
| Chamber body: frame (3 setups with a 4th axis) + floor plate (2) + waterjet | 8.3 h | 7.5 h | 7.2 h conservative / 3.2 h vendor feeds / 2.2 h programmed | 2 h | 25.0 h (was 24.8) |
| All 53 machined parts, 3-axis | 125.6 h | 108.3 h (130 setups) | 30.2 h | 22.2 h | **286.6 h** (48 parts: 263.8) |
| All 53, with a 4th axis where it helps | 125.6 h | 92.6 h (65 setups) | 30.2 h | 22.2 h | **270.9 h** (48 parts: 249.5) |

- **Why the total rose by 22.8 h (3-axis):**
  - the six new parts, 22.8 h;
  - the rod end's block, 6.7 h against the end cap's 6.0;
  - the legs, +1.0 h;
  - the module handle, now with a riser, +2.0 h;
  - the door's lift lug, gone: -3.5 h.

  The door (-1.1 h) and small changes elsewhere make up the rest. Nothing in the method changed.
- **Programmed run time** (the new `run_h_program` column) is the posted G-code's cutting time in CAMotics with the VF-4's
  rapids, plus 4.2 s per tool change and 3 s per A index (assumed):
  - frame 65.1 min: 63.1 min of cutting, 25 tool changes, 5 index moves;
  - floor plate 69.1 min.

  Taps, reamers and port tools aren't programmed, so these are a floor on the run time.
- **"About 1 h of cutting each"** holds: about 65 min for the frame and 69 min for the floor plate. The hours model's
  conservative removal rates give 5.1 and 2.2 h, and setup_plan's vendor feeds give 1.6 and 0.9 h.

### Phase 2: the floor plate on the merged model, with the zero-point clamp posts

The lead merged worker "layout"'s model into the PR branch (4e95878), and this branch merged that. I diffed both parts
against the round-5 model (4b2232e): boolean differences of the solids, and joints.py's cuts.

- **The frame didn't change:** 0 mm³ either way, same joints. Its programs and checks above stand.
- **The floor plate changed.** It lost 3.0 cm³ to new or moved holes and got 1.3 cm³ back where holes moved away.
  - **New:** four M6 STI holes (McMaster 91732A262, drawn Ø7.2 x 9 then Ø6 x 1.5) for the zero-point clamp posts, from
    below, at (-138, -28), (-80, -45), (64, 40) and (136, 40).
  - **Moved:** the funnel's two front holes, from y -40 to y -67 (x 79 and 116); two legs, to (141, 96) and (147, -93);
    one Z-mount hole, to (40, 66).
  - **Moved again on 4599d9f** (the layout worker's A2.36 fix): two of the Z flange's M5 STI holes, from (-33, 70) and
    (-33, 100) to (-37, 70) and (-37, 100). Nothing else changed, frame included. The floor plate was re-posted and
    re-checked on that model; the table gives those results.
  - **Still drawn:** the module flange's two M6 inserts at (±58, 0). This is on purpose: joints.py keeps them as the hand
    fallback now that the zero-point modules hold the module up (two plain M6 x 16). They are still programmed.

`freecad_cam.py` re-posted the floor plate alone (`FREECAD_CAM_PARTS=floor`; the frame's programs stay as CAMotics cut
them). Nothing in the program needed changing: the posts' holes are M6 STI by their part number, so they get the 6.3 mm
STI drill from below, in one new op in floor B. CAMotics and the holder check then re-ran on the floor plate:

| Floor plate | Before (round-5 model) | After (merged model) |
|---|---|---|
| Rapids through stock | 0 | **0** |
| Cutting time, CAMotics (A / B, min) | 51.2 / 17.7 | 51.2 / 17.9 |
| Model / simulated (cm³) | 1115.8 / 1117.2 | 1114.1 / 1115.9 (+0.16 %) |
| Gouge deeper than 1 mm | none | **none** |
| Leftover deeper than 1 mm | 0.001 cm³ | **0.001 cm³** |
| Loose pieces | port slug 52.6 cm³, slot core 12.7 cm³ | the same |
| Holder, spindle and fixture collisions | 0 | **0** |
| Tightest tool to fixture (mm) | 2.76 (4.2 mm drill, fixture plate) | 2.76; the 6.3 mm STI drill 6.5 from the fixture plate |
| Stock model against CAMotics (cm³ only here / only in CAMotics) | 0.89 / 0.04 | 0.89 / 0.04 |

The setup plan, DFM, per-setup and hours were re-run on the merged model as well ([above](#setup-plan-and-hours-re-run)
has the round-5 model's run):

- **57 machined parts.** The new ones are the 4 zero-point posts (6061, 16 x 16, M6 studs), the 2 module plates, the 2
  arms, and the overflow jar's grip fin. Renamed or reshaped: the field-stop insert, the galvo riser plate (now a 56 mm
  bore), the jar's sensor bracket (on the front-right leg) and the rod end's block.
- **Hours:** 302.3 h with 3-axis setups, 287.3 h with a 4th axis (137 / 69 setups). That compares with 286.6 / 270.9 h
  for the round-5 model's 53 parts, and 263.8 / 249.5 h for the 48 parts of rounds 4-5.
  - The zero-point posts, module plates and arms and the jar's grip fin add 16.3 h.
  - The jar's sensor bracket is 1.3 h less.
  - The floor plate's extra holes add 0.5 h.
  - The committed `setup_plan.json`, `dfm.json`, `per_setup.json` and hours files are this run's.
- **Chamber body:** 25.4 h. The floor plate's cutting time is 69.3 min programmed and 53 min at vendor feeds. The
  posts' holes are setup_plan.json's P-S2-5: `setup_plan.py` now adds any floor joint no op lists as an extra op in P-S2.
  It assumes the holes are drilled from below and times them as tapped (2.2 min).

### Still open after round 6

- **The zero-point clamp posts:** done in [phase 2](#phase-2-the-floor-plate-on-the-merged-model-with-the-zero-point-clamp-posts).
- **Not programmed:** the spot drills, the taps, the STI taps, the reamers and the SAE port tool. setup_plan.json times
  them, but no G-code drives them, and no simulation has checked them.
- **Tools the programs use that tooling-bom.csv doesn't list:**
  - a 2.9 mm drill for the 3 mm pin holes (F2, the 3 mm reamer, is now "buy for this job": the tooling to buy for
    this job is $3,718.70, was $3,695.03; L7, the dummy-floor plate, is cut to 312 x 222);
  - a 5.2 mm drill and an M6 x 0.75 tap for the through-beam heads;
  - a 5.8 mm drill to go under the 6 mm reamer.

  The metric set D16 steps by 0.5 mm, so it has none of these sizes. They are not looked up or priced.
- **The CAM blank is 5 in. thick** (317.5 x 228.6 x 127 mm, as in rounds 4 and 5). The plan's blank is 5-1/2 in. plate,
  chosen for its thickness tolerance. From that plate the two face ops take 7.9 mm a face, not 1.55 mm. That is 2-4 more
  passes at 1.55-2.7 mm each, about 1.8 min a pass, so roughly 4-7 min more per face. This is not programmed.
- **Edge clamps on the floor plate** (P-S1) grip only the bottom 7.7 mm of the 1 in. blank under adaptive cuts. Their
  clamping force against the cutting load is still not checked.
- **Assumed:**
  - the spindle nose and head;
  - each holder's body between its nose and the flange;
  - the face mill's body height;
  - the clamps' sizes;
  - the HRT210's platter thickness and which side its motor box is on.
- **The build video's chamber chapter** (`cad/render_machining.py`) now draws the fixtures from `freecad_cam.FIXTURES`,
  so it can't drift from the checked programs:
  - edge clamps and risers;
  - the 312 x 222 dummy-floor plate;
  - the HRT210 on its 2-1/2 in. riser, indexed as in the Haas program;
  - the port's expanding clamp.

  Its blanks are the CAM's 12.5 x 9 in. footprint, and its cut-volume check still reproduces both parts to 0.000 %.
  `analysis/shop/shop_checks.py`'s note on the tabbed blank is updated.

Run, in order (each under `/tmp/capmem 3`, `OMP_NUM_THREADS=1`; the inputs as in `freecad_cam.py`'s docstring, including
parts.json):

1. `inventory.py --out DIR`, then copy the frame's and floor plate's .brep and .stl and parts.json into `$CHAMBER_CAM_IN`;
2. `freecad_cam.py` with `FREECADCMD` set to FreeCAD 1.0.2's freecadcmd (about 1 min);
3. `camotics_sim.py` with `CAMOTICS_IMAGE`, `CAMOTICS_MEM=3g` and `CAMOTICS_CPUS=1.5` (about 20 min);
4. `holder_check.py` (about 3 min);
5. `dfm.py --parts DIR`, then `setup_plan.py` and `per_setup.py` with `MACH_PARTS=DIR`, then `hours.py`.

`camotics_sim.py --a-axis-test` repeats the A-axis test. `camotics_sim.py --render-walls` redraws the walls' figure from
`$CAMOTICS_WORK`.

## Tool holders, spindle, fixtures and travels checked (2026-11-23)

CAMotics models the cutter only. [`holder_check.py`](analysis/machining/holder_check.py) now sweeps the whole tool
assembly along every move of the frame and floor-plate programs. The assembly is the flutes, the shank, a real Haas CT40
holder, the CAT40 flange and the spindle nose. It is checked against three things:

- the in-process stock at that point in the program;
- the setup's fixtures;
- the VF-4's travels.

As programmed, with the fixtures `setup_plan.json` describes, it found 417 collisions in 4 of the 5 setups and two
clearances under 2 mm. After the fixes in [`freecad_cam.py`](analysis/machining/freecad_cam.py), all five setups are
clean, every holder clears the stock by 4.0 mm or more, and every tool clears the fixtures by 2.7 mm or more.

Frame setup C beyond the door opening is still not programmed, and CAMotics has not been re-run on the final programs
([below](#still-open-after-this-check)). Round 6 did both, and re-ran this check on the final programs
([above](#round-6-2026-11-25-setup-c-programmed-camotics-and-the-holder-check-on-the-final-programs-hours-re-run)).

### Method

- **Tool assemblies.** Haas Tooling CT40 holders, with dimensions read off each product page's technical specifications
  (haastooling.com, fetched 22:30 UTC through the lab tunnel). Flute lengths and overall lengths are from
  [`tooling-bom.csv`](tooling-bom.csv).

  | Tool | Cutter (BOM line) | Holder (Haas part number) | Holder dimensions | Stick-out (mm) |
  |---|---|---|---|---|
  | T1 | 2.5 in. face mill (body 40 mm tall, assumed) | 04-0015 shell mill holder, 3/4 in. pilot, 2 in. gauge length | body Ø1.69 in. x 1.25 in. | 40 |
  | T2 | 3/4 in., 1-1/2 in. flutes, 4 in. OAL (A5) | **04-0010 ER32 collet chuck, 2-1/2 in. gauge length** (was 04-0004 side-lock, 1-3/4 in.) | nut Ø1.97 in. (was body Ø1.75 in.) | **66** (was 63) |
  | T3 | 1/2 in., 1 in. flutes, 3 in. OAL (A4) | 04-0001 side-lock, 1-3/4 in. gauge length | body Ø1.25 in. x 1.0 in., shoulder Ø1.75 in. | 38 |
  | T4, T5-T8, T9 | 1/8 in. end mill (A1); 3.3, 4.2, 5.0 and 6.0 mm drills; 1/4 in. end mill (A2) | 04-0006 ER16 collet chuck, 2-1/2 in. gauge length | nut Ø1.1 in. x 1.12 in. | 12; 30-40; **28** (was 25) |

  The flange is taken as the CAT40 V-flange, Ø2.50 in. x 5/8 in. No Haas drawing of the spindle was found, so the
  spindle nose is assumed to be Ø150 mm for 100 mm above the gauge line, then a Ø300 mm head.
- **In-process stock.** The stock starts as the blank, minus the frame's waterjet core. Each setup starts from the
  stock the earlier setups left, seen from its own side. As the flutes pass, each column is cut down to the lowest tool
  tip over it. The stock is held on a 0.5 mm grid:
  - a voxel grid in the part frame between setups;
  - within a setup, a top-surface height map that also knows where the topmost layer of material ends. That way a
    layer standing over air empties its column when it is faced off. The floor plate's 2.2 mm web in the first plan
    was such a layer.

  At the end, this chained stock agrees with CAMotics' chained result on the same grid. CAMotics ran the pre-fix
  programs, which leave the same part. For the frame, this check
  has 0.07 cm³ that CAMotics doesn't and CAMotics 0.03 cm³ that it doesn't, out of 1626 cm³. For the floor plate it is
  0.89 and 0.04 cm³ out of 1117 cm³ (`stock_vs_camotics` in the JSON).
- **Why a height map is enough.** Every setup here has the tool vertical, and the assembly only gets wider going up. So
  a column is hit if, and only if, its top is above the tool tip plus the height of the lowest part of the assembly at
  least that wide. Each straight piece of each move is tested exactly against every column within reach. Arcs are split
  to a 0.25 mm chord.
- **What counts as a collision:**
  - anything above the flutes touching stock;
  - any part of the assembly touching a fixture, flutes included;
  - a rapid whose flutes go into stock. As in `camotics_sim.py`, the rapid's radius is reduced by 0.5 mm, so grazing a
    wall at the voxel size is not counted.
- **Clearance.** Clearance is the largest c for which the assembly, grown by c in radius and lowered by c, still
  misses. It is reported for each tool, setup and part of the assembly, with the G-code line of the tightest move.
- **What is not counted.** A same-diameter shank in its own kerf reads 0.0 mm, which is expected. Flutes against stock
  on rapids read 0.5 mm, the allowance.
- **Fixtures.** Each setup's fixtures are written out in `freecad_cam.FIXTURES`, in that setup's frame, from
  `setup_plan.json`'s fixture notes. The HRT210 is drawn from Haas' layout drawing `hrt210_10-2020.pdf` (Rev 1, 11 Nov
  2019): platter Ø210, centre height 152.4, housing 276.4 tall and 177.8 deep, 466.9 overall with the motor box.

Results are in [`holder_check.json`](analysis/out/machining/holder_check.json). The run before the fixes is in
[`holder_check_before_fixes.json`](analysis/out/machining/holder_check_before_fixes.json). Each setup takes 3-35 s.

| Setup (plan id) | Collisions as planned | Collisions after the fixes | Tightest holder clearance after (mm) | Tightest fixture clearance after (mm) |
|---|---|---|---|---|
| frame B, bottom up (F-S1, now first) | 213 | **0** | T2 4.1 (top of the stock) | T2 flutes 5.0 (edge clamp) |
| frame A, top up (F-S2) | 0 (T2's holder 1.0 mm over the top face) | **0** | T2 4.0 | 10 or more |
| frame C, door opening (F-S3) | 2 | **0** | T3 shank 8.9 | 10 or more |
| floor A, top up (P-S1) | 159 | **0** | T9 4.8 (was 1.8) | T2 flutes 3.0 (edge clamp) |
| floor B, bottom up (P-S2) | 43 | **0** | 10 or more | T7 2.8 (fixture plate); T1 5.0 and T8 4.3 (port clamp) |

**Travels.** Every setup is inside the VF-4's travels. The tool-centre span is at most 334 x 244 mm against
1270 x 508 mm. On the rotary the span is 94 mm along X (the A axis) and 207 mm along Y. The spindle nose stays 122-428 mm
above the table, inside the 107-742 mm range. At the tool change (Z home), every tool tip clears the highest point of
the part or fixtures by at least 319 mm (setup C).

### What it found, and the fixes in freecad_cam.py

1. **T2's holder had 1.0 mm over the frame's top face** at the mid-height meet line. It cut z 58 from the top (A) and
   z -58 from the bottom (B), with 62 mm of wall at 63 mm stick-out from a side-lock holder.
   - A side-lock also fixes how far the end mill sticks out.
   - Fix: T2 is now 66 mm out of an ER32 collet chuck (04-0010). A5's 4 in. OAL leaves 35.6 mm in the 40 mm collet,
     and the nut now clears the top face by 4.0-4.1 mm. That is 3.5:1 against 3.3:1 before.
2. **The opening's finish pass was one 62 mm pass** (58 from the bottom), but A5 has 38.1 mm of flutes. The shank above
   them would have rubbed the 0.3 mm finishing skin over the top 24 mm.
   - Fix: two 31 mm passes (29 mm from the bottom). Each pass's flutes cover its own depth, and the shank runs in the
     wall the pass above has already finished.
   - The 0.3 mm skin is under the grid's resolution, so this one is by arithmetic, not by the check.
3. **Frame F-S1: the toe clamps on 1 in. end tabs were in the way** (213 collisions). The face mill faces the bounding
   box plus its radius, out to x ±187.9, and ran into the clamps, which start at ±161.75.
   - T2's outside passes reach x ±175.7, into the tab roots, which the CAM's blank doesn't have.
   - With T2's tip at z -58, its holder came 0.45 mm under the tabs' top, and its holder and flange passed through the
     clamps.
   - Fix: no tabs. The blank sits on its risers, held by four low-profile edge clamps (BOM line L3, McMaster 2172A42)
     on the x-end faces, below z -63, 5 mm under B's deepest cut. The tightest point is T2's flutes, 5.0 mm over a clamp.
   - B now runs before A in `SETUPS`, as in the setup plan. A then sits on the dummy-floor plate, screwed down through
     the 18 holes B drilled.
4. **Frame setup C came down onto the fixture plate.** The dummy-floor plate (330 x 240) stands 9 mm proud of the
   frame's front face (z' 120 against 111). FreeCAD's clearance height, stock top + 5 = 116, brought T3 down into the
   plate's edge on the first move: lines 21-22, 1.6 mm deep.
   - Fix: clearance and safe heights of 130 in setup C (`clear_z`).
   - The plate's overhang also blocks any setup-C cut within about 10 mm of the frame's floor on every wall. Keep that
     in mind when the rest of setup C is programmed, or make the plate no bigger than the frame (312 x 222).
5. **Floor P-S2: the centre stud's Ø104 washer sat on the face this setup faces.** There were 43 collisions: the face mill
   went 20 mm into the washer and nut, and the 3.3-6.0 mm drills near the port 1.2-2.5 mm into the washer.
   - Fix: hold the port from inside. An expanding ID clamp, about Ø94, shop-made (assumed), its top 5 mm under the faced
     bottom, pulls the plate onto the fixture plate with the 2 dowel pins.
   - The tightest points are the face mill 5.0 mm and the 6.0 mm drill 4.3 mm from the clamp.
6. **T9's ER16 nut had 1.8 mm** over the floor's top face when profiling the slots to z -23.2.
   - Fix: 28 mm stick-out. A2's 2-1/2 in. OAL leaves 35.5 mm in the collet, and the nut now clears by 4.8 mm.
7. **Floor P-S1: the toe clamps on 1 in. end tabs were in the way** (159 collisions), as on the frame. The face mill ran
   into them, and T2's outside passes to z -20.5 ran through the tab roots, which FreeCAD's 317.5 mm blank doesn't have.
   - Moving the clamps out on 2-1/4 in. tabs cleared the face mill, but still left 26 rapids through the tab roots
     (lines 1387-1473).
   - Fix: A now cuts the outline only to z -12. The blank has no tabs: four edge clamps (L3) sit on its x-end faces
     under z -15, 3.0 mm below T2's flutes.
   - B, held by the port clamp and the pins, takes the whole blank as its stock. It cuts the rest of the outline, the
     ring outside it and the U-notches in one 1/4 in. adaptive.
   - That op is now 14.2 min, up from 5.8. Floor B is 17.4 min and the floor plate 68 min by the recount, up from
     9.2 and 60.

For the frame, the re-posted G-code differs from the 2026-11-22 run only in:
- setup C's clearance and safe heights;
- the finish passes;
- T2's tool length.

The floor plate's outline is now split between A and B. Its final shape, from this check's own stock on the 0.5 mm
grid, matches the model with no gouges. The only leftover deeper than 1 mm is 0.02 cm³ of single voxels at the port's
edge, as in CAMotics' run. For the frame, the leftover is the same 31.8 cm³ in 27 places that CAMotics found: setup C's
unprogrammed features.

CAMotics on the pre-fix G-code (re-run today on the current model, in Docker at 2 GB with 16 mm slabs) reproduced the
2026-11-22 numbers exactly:
- no gouges and no rapids through stock;
- frame leftover 31.8 cm³ in 27 places;
- floor plate clean, apart from the two slugs.

### Still open after this check

- **CAMotics was not re-run on the final programs.** (Done in round 6: 0 gouges, 0 rapids through stock.) The run waited
  29 min for one of the runner's three shared
  heavy-job slots, then was stopped by the session's time limit after two slabs. The material check of the final programs is this check's own
  chained stock (above). It agrees with CAMotics' result for the pre-fix programs to within 0.07 cm³ (frame) and 0.89 cm³
  (floor plate). Run `camotics_sim.py` on the new G-code before the shop does.
- **Edge clamps on 1 in. plate.** The floor plate's P-S1 relies on edge clamps gripping the bottom 7.7 mm of a 1 in.
  blank under adaptive cuts. Check the clamping force against the cutting load (not done).
- **`setup_plan.json` still describes the old workholding** for F-S1 and P-S1 (toe clamps on end tabs) and P-S2 (stud
  and washer), and the old floor op split (round 6: regenerated with the checked workholding). `freecad_cam.FIXTURES` is the checked version. `setup_plan.py` was not
  re-run, and neither were `hours.py` and the hours tables.
- **Assumed dimensions:**
  - the spindle nose and head;
  - each holder body between its nose and the flange (taken as wide as the nose or shoulder);
  - the face mill's body height;
  - the clamps' sizes;
  - the side the HRT210's motor box is on.

  No tailstock: the plan uses none.
- **Frame setup C beyond the door opening** (the walls' slots, ports, bores and through-beam holes) is still not
  programmed. So the check covers only the door opening on the rotary (round 6: programmed and checked).
- **Not modelled:** coolant lines and probes. Fixtures that sit under the part (risers, pins, screws from below) are
  drawn, but the tool can't reach them.

Run: `freecad_cam.py` (its docstring), then
`OMP_NUM_THREADS=1 /tmp/capmem 2 env CHAMBER_CAM_IN=/tmp/chamber-cam CAMOTICS_WORK=/tmp/cam-sim /tmp/venv/bin/python desktop-lpbf/analysis/machining/holder_check.py`
(`CAMOTICS_WORK` only for the cross-check against `camotics_sim.py`'s final voxels).
It takes about 1 min and under 1 GB.

## G-code simulated in CAMotics (2026-11-22)

Sterling asked for last round's CAMotics install error to be sorted out. It was a library problem on the runner, not a
CAMotics bug. CAMotics now runs in Docker and has cut every setup of the frame and the floor plate.

It found seven problems in the G-code, all caused by `freecad_cam.py`'s settings. All seven are fixed. The re-run shows no
gouges and no rapids through stock. What's left is the frame features that were never programmed, and two slugs that
drop out of the floor plate.

### The install error, and the fix

- **The error.** CAMotics' last release is 1.2.0, from February 2019.
  - Its `.deb` declares `libv8-3.14.5 | libv8-dev`. On the runner's Ubuntu 26.04, apt satisfies `libv8-dev` with Node
    22's `libnode-dev`, so the package would install.
  - The programs, though, are linked against V8 3.14 and OpenSSL 1.1, and don't start:
    `camsim: error while loading shared libraries: libv8.so.3.14.5: cannot open shared object file: No such file or directory`.
  - `ldd` also lists `libssl.so.1.1` and `libcrypto.so.1.1` as missing (Ubuntu moved to OpenSSL 3 in 22.04), plus the
    Qt 5 libraries.
- **The fix: a Docker image on Ubuntu 18.04**, the newest LTS that ships V8 3.14 (it left Ubuntu after 19.10) and
  OpenSSL 1.1 ([`camotics.Dockerfile`](analysis/machining/camotics.Dockerfile)).
  - It checks the `.deb`'s sha256.
  - The `.deb` also needs `libqt5websockets5`, which it doesn't declare. Without it, camsim stops with
    `libQt5WebSockets.so.5: cannot open shared object file`.
  - The command-line simulator `camsim` needs no display, so no xvfb. Building from source wasn't needed.
- **CAMotics 1.2.0's own limits,** worked around in the script:
  - **No G83.** It doesn't implement peck drilling: it logs `Not implemented: G83` and skips the hole. The script expands
    every canned cycle into G0/G1 moves the way LinuxCNC runs them.
  - **Start point.** The tool starts at (0, 0, 0), which is inside the blank. A `G92 Z1000` after the preamble starts it
    1 m above the part.
  - **Memory.** A whole frame blank at 0.5 mm needs more than the container's 3 GB, so each blank is cut in 32 mm slabs.
  - **Timing.** Every move takes length / F. Rapids run at a hard-coded 10 m/min (`src/gcode/Move.cpp`:
    `feed = 10000; // TODO FIXME`).

### Method

- **G-code.** FreeCAD 1.0.2 re-posted all five setups from the committed model (a snapshot of `cc1e0a1`), then again
  after each round of fixes.
- **Simulation.** [`camotics_sim.py`](analysis/machining/camotics_sim.py) cuts each setup in camsim on the full blank at
  0.5 mm, with each tool's diameter and stick-out from `freecad_cam.TOOLS`. All the tools are flat-ended cylinders:
  CAMotics has no drill-point shape, so the drill points are checked by arithmetic ([below](#drill-points)).
- **Chaining.** camsim's workpiece can only be a box, so a setup can't start from the last one's result.
  - Each setup's result is turned back into the part frame and intersected with the others. For the frame, it's also
    intersected with the blank minus the 274 × 184 waterjet slug.
  - The final shape is the same as chaining.
- **Compared with the model on a 0.5 mm voxel grid:**
  - gouges (material the part keeps that was cut away);
  - leftover (material that should be gone);
  - the deepest point of each.

  Differences within 1 mm of the model's surface are voxel noise and are not counted. Material no longer joined to the
  part is listed as loose.
- **Rapids through stock.** CAMotics cuts with rapids like any other move and doesn't flag them.
  - So the script sweeps every G0 against the stock in front of it: the chained result of the earlier setups, minus
    what this setup has cut so far (a z-map of the lowest tool tip).
  - It counts material more than 0.5 mm inside the tool's path.

### Results after the fixes

Results are in [`camotics_sim.json`](analysis/out/machining/camotics/camotics_sim.json). The first run, before the
fixes, is in [`camotics_sim_before_fixes.json`](analysis/out/machining/camotics/camotics_sim_before_fixes.json).

| Setup | Cut away (cm³) | Rapids through stock | CAMotics time (min) | Recount (min) | FreeCAD's estimate (min) |
|---|---|---|---|---|---|
| frame A, top up | 427 | 0 | 41.7 | 41.3 | 49.2 |
| frame B, bottom up | 445 | 0 | 6.9 | 6.5 | 11.0 |
| frame C, front up (door) | 323 | 0 | 11.1 | 10.5 | 15.9 |
| floor A, top up | 455 | 0 | 51.2 | 51.0 | 58.9 |
| floor B, bottom up | 177 | 0 | 10.0 | 9.2 | 23.9 |
| **frame / floor plate** | | **0** | **59.7 / 61.2** | **58.4 / 60.2** | **76.1 / 82.8** |

| Part | Gouge deeper than 1 mm | Leftover deeper than 1 mm | Deepest leftover | Loose pieces |
|---|---|---|---|---|
| frame | none | 31.8 cm³ in 27 places | 12.4 mm: the bore in the right wall at y 0, z 58-82 | none |
| floor plate | none (deepest 0.5 mm, voxel noise) | none (8 single voxels at the port's lower edge) | 1.0 mm (one voxel) | port slug 52.6 cm³, slot core 12.7 cm³; both drop in setup A |

- **All of the frame's leftover is setup-C work that `freecad_cam.py` never programmed:** the back-wall inlet slot
  (13.1 cm³), the side-wall bores (7.3 and 2 × 3.5 cm³), the ports, the rail holes and the plenum and insert holes.
  Setup C programs only the door opening, as before.
- **The floor plate is clean at this resolution.** One thing sits under the 1 mm threshold: the six Ø7.3 hole steps at
  (±135, ±90) and (±58, 0) are drilled 6.0 mm, the biggest drill in the set, which leaves a 0.65 mm wall. They need a
  7.3 mm drill or a helical end-mill pass. (Round 6: wrong. They are M6 STI holes drawn at the insert's major diameter,
  and take the 6.3 mm STI drill and an STI tap; [drills](#drills-for-insert-and-pin-holes).)

| Floor plate, first run | Floor plate, after the fixes |
|---|---|
| ![](analysis/out/machining/camotics/camotics_floor_before_fixes.png) | ![](analysis/out/machining/camotics/camotics_floor.png) |

| Frame, first run | Frame, after the fixes |
|---|---|
| ![](analysis/out/machining/camotics/camotics_frame_before_fixes.png) | ![](analysis/out/machining/camotics/camotics_frame.png) |

### What it found, and the fixes in freecad_cam.py

1. **The face mills left the corners and patches along the edges unfaced** (both parts, all four face ops).
   - The face op used the stock as its boundary, which keeps the 63.5 mm face mill inside the stock. FreeCAD's default
     45° zig-zag also touches the edges only at its turns.
   - CAMotics showed 1.55-2.7 mm of skin in patches up to 20 mm in from every edge.
   - Fix: face the face's bounding box plus the tool radius (`BoundaryShape = Boundbox` with `ClearEdges`), zig-zag along
     x. That adds 0.5-0.7 min per face op.
2. **The floor plate's bottom web was never faced off.**
   - Setup A cuts the outside down to z -20.5, 2.2 mm short of the blank's bottom. Setup B's stock was the 312 × 222
     outline, so its face mill stayed inside the outline and the web ring outside it stayed on.
   - Then 303 rapids of the 1/4 in. notch tool ran its shank through the ring (10 cm³ in all).
   - Fix 1 faces the web off.
3. **Two dowel holes that open on top were drilled up through the bottom** in setup B, because `drill_all` took every
   hole.
   - That cut two Ø6 × 5.5 mm holes into the underside (127 mm³ each). The drill also rapided 3.5 mm into solid stock.
   - Fix: holes that open only on top are drilled in setup A, and the rest from below.
4. **Inner hole steps were drilled before the step above them.**
   - The 5.0 mm step of four stepped holes went before their 6.0 mm counterbore, and the 3.3 mm step of ten M4 holes
     before their 4.2 mm step. So the drill rapided down to its R plane 4-5.5 mm inside solid stock, 14 times.
   - Fix: the step nearest the entry face goes first.
5. **Through holes stopped with the drill's tip at the far face.** That leaves the 118° point's cone in the exit: 1.3 mm
   for the 4.2 mm drill.
   - Fix: `ExtraOffset = Drill Tip` on steps whose far end opens at full diameter.
6. **The port and slot slugs were held by the web until setup B,** whose fixture needs the port open for its centre stud.
   - Fix: the trepan and the slot profiles go to z -23.2, 0.5 mm past the blank, so the slugs drop in setup A. The
     fixture must leave room under them.
   - The 20 × 104 slot is cut by its outline only, so its 7 × 91 × 20 mm core drops too. Hold it, or pocket the slot.
7. **The G-code's comments had nested parentheses.** The post writes each op's label into a comment, and labels like
   "rough (2.7 mm radial)" closed the comment early.
   - LinuxCNC rejects a nested comment, and another control may misread the rest of the line.
   - CAMotics logged 6-32 parse errors in every setup but frame C, and it dropped floor B's last two drill ops. That
     showed up as leftover in six stepped holes.
   - Fix: op labels without parentheses (`clean_label` in `freecad_cam.py`). `camotics_sim.py` also cleans comments and
     records any CAMotics error; the final run had none.

Before the fixes, floor setup B had 319 rapids through stock: 303 from the notch tool, 16 from the drills. The floor
plate had 0.25 cm³ of gouges and 71 cm³ of leftover deeper than 1 mm, 65 cm³ of it the two slugs. The frame had no
gouges and no rapids through stock, only the unfaced edges and the unprogrammed features.

### Drill points

The simulation's drills are flat, so it can't see their points. By arithmetic, from the programmed depths:

- **Blind steps still stop with the drill's tip at the model's flat floor.** So the full diameter ends 0.3 × D short:
  1.0 mm for the 3.3 mm M4 tap drill, 1.5 mm for the 5.0 mm pilot, 1.8 mm for the 6.0 mm drill.
- That matters for the frame's 18 M4 holes (thread depth) and the 20 lid inserts' 5.0 mm pilots. Drill to the thread or
  insert depth plus the point, or use a flat-bottom drill.
- Every drill op is listed under `drills` in `camotics_sim.json`.

### Cycle time

- **CAMotics' time and the recount agree to within the rapid speed:** 59.7 against 58.4 min for the frame, 61.2 against
  60.2 min for the floor plate. Both are length / F. CAMotics runs rapids at 10 m/min, the recount at the VF-4's
  25.4 m/min.
- **FreeCAD's own estimate is 15-140 % higher than CAMotics' per setup,** because it times every move that changes Z at
  the plunge feed (`freecad_notes` in [`freecad_cam.json`](analysis/out/machining/freecad_cam.json)).
- None of the three counts acceleration, tool changes or spindle ramp-up.
- The fixes changed the cutting time from 57 to 58 min for the frame and from 58 to 60 min for the floor plate.

### Not checked

- **Holder, spindle and fixture collisions.** CAMotics models the cutter only, and the rapid check treats the tool as a
  cylinder going up forever. Checked since by `holder_check.py`: see
  [Tool holders, spindle, fixtures and travels checked](#tool-holders-spindle-fixtures-and-travels-checked-2026-11-23).
- **Cutting loads:** chip load, deflection and chatter.
- **The taps, reamers, insert tools and chamfers,** which aren't programmed.
- **Anything under about 1 mm.** The 0.5 mm grid doesn't check the O-ring grooves' width and depth to tolerance.
- **Frame setup C beyond the door opening,** which isn't programmed.

Run: `docker build -t camotics:1.2.0 -f desktop-lpbf/analysis/machining/camotics.Dockerfile desktop-lpbf/analysis/machining`,
then `freecad_cam.py` (its docstring), then `/tmp/capmem 3 /tmp/venv/bin/python desktop-lpbf/analysis/machining/camotics_sim.py`.
It takes about 13 min.

## Update: the chamber as a through-frame, the 4th axis, and honest hours (2026-11-20, evening)

### The answer to the machinist

He is right on both counts.

- **The deep pocket was the worst part.** It needed 6 in. OAL end mills and a 3/8 in. tool at 13:1 for the R5 corners,
  and it turned 78 % of a 33 kg block into chips.
  - It is now a through-frame cut from 5-1/2 in. plate, with a 20 mm floor plate bolted under it on a second face O-ring
    ([`chamber-construction.md`](chamber-construction.md) is the decision record).
  - The core comes out as one 17 kg slug (waterjet or bandsaw), and the walls are finished from both sides at 63 mm
    stick-out. Nothing on the frame or the floor plate needs a tool longer than a standard 3/4 x 4 in. end mill (3.3:1).
- **Nothing in the machine needs 5-axis.** The earlier review used six fixed tool directions, which are 3-axis setups,
  never simultaneous 5-axis. On a mill with a 4th axis the frame takes three setups (bottom, top, then the four walls in one
  clamping on the rotary), down from six.
  - Across all 48 machined parts, the rotary takes the setup count from 118 to 60 where a part swings inside an
    HRT210. Most of that drop is two-setup plates, where a flip in the vise is just as quick, so setup time only falls
    from 99 h to 85 h.
  - Four details still need a special tool or a compound angle (below), and each has a fix.
- **"A few hundred hours of toolpathing and machining" is about right.** Counted honestly, the 48 parts are about 264 h
  with 3-axis setups (250 h with a 4th axis).
  - Only 28 h of that is the machine cutting. The rest is CAM (116 h), setups (99 h) and deburring and inspection.
  - The earlier "63 h of machine and setup time plus 30-40 h of CAM" for 37 parts left out most of the setup and
    programming time.
  - The levers that bring the total down to about 150 h are [listed below](#hours-for-the-whole-machine). The chamber
    redesign is one of them, but not the biggest.

### What changed and what was re-run

- **Model.** Section 5 of `cad/lpbf_low.py` (`FRAME`, `CHAMBER_OPS`) and `cad/joints.py`:
  - frame and floor plate;
  - floor O-ring;
  - 18 M4 floor screws and 2 dowels;
  - rail holes tapped through the back wall from outside, with sealed plugs;
  - a 260 mm rail;
  - the inlet plenum raised onto the frame;
  - R10 inside corners, an R6.5 door opening and round-ended slots;
  - the through-beam's 2-010 groove made a counterbore. Its inner wall had been 0.1 mm thick round the M6 thread, and that
    sliver also broke the FEA mesh.
- **Checks on the new model.** Interference (0 for M50, S25 and L75, all states and sweeps), CalculiX (cases 1, 1b, 1f: yield
  SF 5.1 open-top and 9.9 with the lid) and the
  Shigley floor-joint check: see [`chamber-construction.md`](chamber-construction.md).
- **Voxel stock removal** ([`cam_sim.py`](analysis/machining/cam_sim.py); the frame's stock is the blank minus the
  waterjet slug):

  | Part | Residual, standard tools | Residual, + long tools |
  |---|---|---|
  | frame | 1.05 cm³ | 0.56 cm³ |
  | floor plate | 0.09 cm³ | 0.09 cm³ |
  | old block | 29.1 cm³ | 3.4 cm³ |

  What's left on the frame is voxel slivers in the R10 corners (the 3/4 in. tool's R9.5 fits) and Ø3-4 holes the voxels
  can't resolve.

  | Frame, standard tools | Floor plate, standard tools |
  |---|---|
  | ![](analysis/out/machining/cam_process_chamber_body_std.png) | ![](analysis/out/machining/cam_chamber_floor_plate_std.png) |
- **Per setup** ([`per_setup.json`](analysis/out/machining/per_setup.json)): the frame needs all six directions, and the
  front alone has 319 cm³ only it can reach (the door opening).
- **Real CAM:** FreeCAD 1.0.2's CAM workbench, run headless ([`freecad_cam.py`](analysis/machining/freecad_cam.py),
  [`freecad_cam.json`](analysis/out/machining/freecad_cam.json)).
  - It programmed the frame (two flat setups plus the door opening) and the floor plate (two setups) with Adaptive,
    Profile, Pocket, Helix and Drilling, and posted LinuxCNC G-code.
  - Cutting time from the G-code: frame 60.0 min, floor plate 57.9 min. Its O-ring grooves used a slow 1/8 in. tool and
    account for 38 and 35 min of that; a 4 mm end mill does each in about 8 min.
  - Taps, reamers and tool changes are not timed.
  - Its 1.0 Adaptive op only sees the stock as a box, so the frame's opening was cut with Profile passes. Its Drilling and
    Helix ops needed work-arounds headless; both are documented in the script.
  - CAMotics now runs (in Docker) and has cut this G-code; seven fixes followed. See
    [G-code simulated in CAMotics](#g-code-simulated-in-camotics-2026-11-22) above. The times in this bullet are from
    before those fixes.
  - Use it as a head start and a check. The shop will still program and prove out in its own CAM.
- **Setup plan:** [`setup_plan.json`](analysis/out/machining/setup_plan.json) ([`setup_plan.py`](analysis/machining/setup_plan.py)).
  For the frame and the floor plate it gives:
  - the blank and the core removal;
  - every setup's machine, fixture, which face is up (as a rotation from the model frame) and the A-axis index angles;
  - per operation: the feature, the tool (type, diameter, stick-out), the cuts it makes as references to the model
    (`FR-xx`, `FP-xx`, `J:<key>`), and a time from vendor feeds;
  - and, for every other part, the 3-axis and 4th-axis setup counts.
- **Time on the mill at vendor feeds** (Helical's 1600-2400 SFM and chip loads for 3-flute carbide in 6061, Haas drill and
  tap charts, 60 % efficiency): frame 112 min, floor plate 51 min, plus 12-71 min on the waterjet.

### The frame, setup by setup

| Setup | Machine and fixture | Face up | Work |
|---|---|---|---|
| F-S0 | bandsaw; waterjet (a Ø12 start hole first) | top | saw the 15 x 9.5 x 5.5 in. blank; core out as one 274 x 184 slug |
| F-S1 | VF-4, 3-axis; blank on risers, toe clamps on 1 in. end tabs | bottom | face; outside and opening up to mid-height; rebate; 18 M4 holes; 2 dowel holes |
| F-S2 | VF-4, 3-axis; end tabs sawn off; a "dummy floor" plate that pins and screws the frame down through its own floor-screw holes | top | face; outside and opening down to mid-height; lid gland; 20 lid inserts |
| F-S3 | VF-4 + HRT210-class rotary on a 2-1/2 in. riser; the same dummy-floor plate on the platter, A along the frame's z | A = 0 front, 90 left, 180 back, 270 right | door opening; Ø18 bores and through-beams; inlet slot, argon port, plenum inserts, rail holes; KF-25 bore, vacuum and bearing-cap inserts, O₂ port |

- **Swing.** About its z axis the frame swings 188 mm, more than the HRT210's 152.4 mm centre height. Hence the riser,
  which puts A at 215.9 mm. The rotary carries 4.3 kg plus the plate, well inside its 38.6 kg unsupported rating.
- **The other way to hold it.** Putting A along the frame's x needs no riser (127 mm swing), but the side walls then need
  their own setups and the sealing faces are cut on the rotary. It still comes to three setups.
- **The rail holes** were the one feature still on an inside face: they had to be drilled and tapped through the door
  opening, 206 mm from the front face. They are now tapped through the back wall from outside, in the F-S3 back index,
  with an M4 plug screw on a bonded seal washer at each outer end. That is 4 small seals, worth about 0.02 ppm O₂/h.

### 4th axis and 5-axis, part by part

[`setup_plan.json`](analysis/out/machining/setup_plan.json) has every part's reachable directions, its 3-axis setups and
the best rotary axis with its swing.

- **Where the rotary saves setups** (3-axis → with a 4th axis):
  - the frame 6 → 3;
  - the piston head 6 → 3;
  - the build plate 5 → 2;
  - the camera viewport adapter 5 → 2;
  - the M50 module body 4 → 1;
  - the cover-slide drawer 4 → 1;
  - the gland plate, heater block and rod end 3 → 1;
  - the metering base 3 → 2.
  - The other parts are mostly plates with two setups (top, bottom). A rotary would do both in one clamping, but a
    flip in the vise takes as long, so the hours model gives the rotary no credit there.
- **Too big for an HRT210:** the base plates (swing 240-274 mm) and the optics bridge (184 mm) stay on the table.
- **Needs a special tool or a compound angle (5-axis or a fixture), with a fix for each:**

  | Part | Feature | Fix |
  |---|---|---|
  | camera viewport adapter | boss and bore on the line of sight from (75, −45) to the plate centre: two angles, so a single rotary can't square it up | a sine plate on the 4th axis, or turn the boss as its own part on a seat with one tilt |
  | chamber lid | the cover-slide drawer slot is enclosed (still drawn so) | mill it open from the underside, then a 1/4 in. keyseat cutter for the drawer's ledges, or sinker EDM |
  | chamber door, cover-slide drawer | half-dovetail O-ring grooves | a dovetail cutter, or plain grooves with moulded seals |
  | build plate, heater block, piston head, gland plate, module body | bayonet lugs, internal and radial grooves, the bore | lathe work (grooving tools) and outsourced honing, as before |

- **BYU's kit** (pages fetched 22:31-22:46 UTC):
  - Physics' Haas VF-2SS "provides new capabilities like a 4th axis" (rotary model not published).
  - The Physical Facilities shop lists a "multi-axis CNC mill" with no model.
  - No BYU page names a rotary table model, a trunnion, a 5-axis machine or a right-angle head.
  - The ME Prototyping Lab's "DM1 and VF4 CNC mills" was not on the live page at 22:44 UTC.

  The plan assumes a VF-4-class mill with an HRT210-class rotary, which matches the machinist's "one of our 4 axis
  machines". Check the rotary's centre height before planning F-S3.

### Hours for the whole machine

The method and per-part rows are in [`hours.py`](analysis/machining/hours.py) and
[`hours.csv`](analysis/out/machining/hours.csv). (Round 6 re-ran them: 302.3 h with 3-axis setups and 287.3 h with a 4th axis, over
the 57 machined parts of the merged model of 4e95878;
[above](#phase-2-the-floor-plate-on-the-merged-model-with-the-zero-point-clamp-posts). The table below is the 48-part run
of 2026-11-20.)

- **CAM hours are an estimate:** 0.5 h + 0.6 h per setup + 0.015 h per hole, +1 h for lathe-and-mill parts, and +8 h for the
  block's deep pocket. A search found no published rule of thumb.
- **Setups:** 0.75 h for vise parts and 1.25 h for parts over 300 mm. Modern Machine Shop's survey median is 68-90 min.
- **Run** uses the conservative removal rates of the review below.
- **Deburr and inspect:** 0.25 h a part, 1 h for a part with a sealing face.

| | CAM | Setups | Run | Deburr + inspect | Total |
|---|---|---|---|---|---|
| Chamber body before (block, 6 setups) | 12.8 h | 7.5 h | 15.5 h (3.5-5 h at vendor feeds) | 1 h | 36.8 h |
| Chamber body now (frame 3 setups with a 4th axis + floor plate 2 + waterjet) | 8.2 h | 7.5 h | 7.1 h (3.5 h at vendor feeds) | 2 h | 24.8 h |
| All 48 machined parts, 3-axis | 116 h | 99 h (118 setups) | 28 h | 21 h | **264 h** |
| All 48 machined parts, with a 4th axis where it helps | 116 h | 85 h (60 setups) | 28 h | 21 h | **250 h** |

**What drives the few hundred hours:** 48 parts each need a program, a fixture, setups and a first-article check. Cutting
is about a tenth of it. These levers bring the total down; the hours are estimates from the per-part rows:

1. **Buy instead of make, about 30-40 h.**
   - The window flange and retaining ring become a stock fused-silica viewport.
   - The f-theta adapter ring, field stop, beam tube and camera window ring become Thorlabs SM-series lens tubes and
     adapters.
   - The recoater motor standoff and bracket become a stock NEMA 23 bracket.
   - The door and guard-door handles become catalogue pulls.
   - The Macor rings and the striker become stock washers and discs.

   Those 12 parts take about 52 h to make here; buying them leaves about 1 h each to adapt.
2. **Waterjet the 2D plate parts, about 15-20 h.** That covers the two base plates, the optics bridge, the galvo riser, the
   Z flange, the legs, the damper bracket, the arm and the small lugs. Each profile becomes a DXF, and the mill only drills.
3. **Standardise:** one tool library and one insert family, a CAM template per part type, and the same holes everywhere.
   That cuts about 30 % of the remaining CAM time, roughly 20-25 h.
4. **Use the 4th axis where it saves a setup: about 14 h.**
5. **Order plate at the finished thickness, about 6-8 h:**
   - lid and door 5/8 in.;
   - base plates 5/8 in. MIC-6;
   - optics bridge 1 in.

   Only the sealing faces then need skimming.
6. **The chamber redesign, about 12 h** (37 → 25 h), plus no long tools, no 13:1 corners, and the core back as stock.
7. **Merge small parts, about 5 h:** the window ring into its flange, and the recoater arm with the blade holder.

Together, roughly 100-115 h of savings: from about 250-265 h to about 150 h. Ten of the 48 parts were added to the model
this week (robot-tending and adapter parts); without them the totals are about 40 h lower.

### Tooling after the redesign

[`tooling-bom.csv`](tooling-bom.csv):

- **Dropped to quantity 0, as not needed:**
  - the 6 in. OAL 3/4 in. end mill (X1, $307.93);
  - the long 1/2 in. (A6, $96.63);
  - the 5 in. OAL 3/4 and 1 in. options (A7, A8);
  - the ball and corner-radius mills for the coves (A11, A12, X2);
  - the extension holder (X3).
- **Added:**
  - a second standard 3/4 in. end mill (A5, roughing and finishing);
  - a 4 mm gland end mill (A14, optional);
  - the "dummy floor" fixture plate (L7, 1 in. MIC-6, McMaster 86825K914, $437.71);
  - a 2-1/2 in. riser for the rotary (L8);
  - the rotary itself (L9, the shop's).
- **Buy for this job: $3,695.03** (was $3,661.88). Optional: $3,905.60 (was $4,950.78).
- [`machines.csv`](machines.csv) has a 4th-axis row, and the waterjet and saw rows are updated for the 5-1/2 in. frame
  blank.

### Still open from the review below

- the lid's drawer slot (still enclosed);
- the lid inserts' 1.18 mm webs (the lid gland and inserts were left as they were);
- the door and drawer dovetail grooves;
- the thin webs in the heater block, piston head, striker and carriage block;
- honing, outsourced.

## Short answer (the 37-part review, before the frame redesign)

The review below is of the model before the chamber became a frame and a floor plate. Where it disagrees with the section
above, the section above is current.

- **Most of it can be made at BYU.** Every machined part fits BYU's Haas mills in one setup, except the
  590 × 550 mm gas-module base plate, which needs one re-position or a waterjet outline. The largest milled part is
  the optics bridge (605 × 370 × 25 mm). The chamber body is cut from a 13 × 9.5 × 6 in. block. The Haas VF-4 in
  the ME Prototyping Lab (EB 117) travels 50 × 20 × 25 in., and Physics' VF-2SS travels 30 × 16 × 20 in. The Physical Facilities
  Manufacturing Shop (108 CTB) lists a CNC lathe with live tooling, TIG welding and wire EDM. It works by fee-paid
  work order and is open to all departments ([BYU shops](#byus-shops)).
- **Outsource the honing.** The Ø50.80 H7 bore (Ra ≤ 0.4 µm) has to be honed after the 316L module body is welded.
  No BYU shop lists a honing machine, and no Utah shop was found that advertises small-bore precision honing. The
  same goes for the S25 and L75 bores.
- **Two features cannot be machined as drawn. Change them before anyone writes a CAM program:**
  1. **The lid's cover-slide drawer slot** is an enclosed slot, 72 × 6 mm, running 146 mm in from the front edge. No
     straight tool reaches it, with standard or long tools: 11 cm³ stays uncut (red in
     [`cam_chamber_lid_std_long.png`](analysis/out/machining/cam_chamber_lid_std_long.png)). The fix is to mill it
     open from the lid's underside, as below.
  2. **Two of the recoater rail's M4 insert holes** in the inside face of the back wall sit at x = ±115/125 mm. That
     is outside the door opening (±110 mm), so no drill can be lined up on them from outside. Move them to
     |x| ≤ 100 mm or bolt the rail to a bar.
- **The 120 mm deep chamber pocket needs long tools or an extension holder.**
  - Standard-length end mills in an ER32 holder leave 29 cm³ in a band along the walls, because the holder hits the
    wall top.
  - The longest uncoated 3/4 and 1 in. carbide end mills found (5 in. overall) still leave 15.3 cm³: they don't
    reach the lowest ~30 mm of the walls.
  - The long set with 6 in. OAL tools (e.g. a 3/4 in. McMaster 8745A19, AlTiN, $307.93) gets it to 3.4 cm³.
  - A slim 32 mm extension holder with a 1/2 or 3/8 in. tool at 150 mm stick-out gets it to 0.9 cm³ (finishing
    cuts only).
  - What is left is the drawn corner and floor radii:
    - the R5 vertical corners would need a 3/8 in. tool at 12.6:1 length to diameter. Specify R ≥ 9.6 mm (3/4 in.
      tool) or R ≥ 12.7 mm (1 in. tool);
    - the R5 floor coves need a corner-radius tool with 120 mm reach.
- **Thin walls to fix:**
  - the lid-screw insert holes leave 1.2 mm to the O-ring gland and to the outer wall;
  - the heater block and the piston head have 0.4 mm webs;
  - the striker's counterbores break through;
  - the carriage-block bore leaves a 0.5 mm wall;
  - the lid's six M4 × 4 mm inserts for the window flange end 0.5 mm above the drawer slot. That leaves no room for
    the insert's prong or the tap's lead, and a crack there is a leak into the gas envelope.
- **Machine time, roughly:** 63 h of machine and setup time for one machine's 37 parts, plus about 30-40 h of CAM
  programming. That is at conservative removal rates (16 cm³/min in 6061, 3 cm³/min in 316L). An adaptive (HEM)
  roughing path on the VF-4 would probably cut the chamber's 10 h of roughing to 2-4 h (an estimate, not run).
  The chamber body alone is 15.5 h, because 78 % of its 12.1 L block becomes chips.
- **Tooling:** see [`tooling-bom.csv`](tooling-bom.csv) (115 lines).
  - **Buy for this job: $3,662**, plus two items not priced: metric STI plug gauges and the honing service.
  - Shop-standard tools, if a shop had none: $5,132 more.
  - Optional routes: $4,951, most of it a $3,769 roughness tester.
  - Prices are from McMaster-Carr and Lakeshore Carbide, fetched 2026-11-20 14:05-14:41 UTC.

## What was run

All scripts are in [`analysis/machining/`](analysis/machining/), and results and images are in
[`analysis/out/machining/`](analysis/out/machining/). The scripts used a frozen copy of `cad/` from 2026-11-20
13:53 UTC. The seal grooves another agent was adding at the time are not in it; they are covered by rule
[below](#features-from-the-seal-changes-not-in-the-model-copy-used).

| Step | Script | What it does | Run time |
|---|---|---|---|
| 1 | `inventory.py` | Builds the model with every joint hole cut. Classifies the parts as `render_build.py` does: 37 machined, 12 sheet, 86 bought, 28 fastener sets. Exports each machined part as B-rep and STL. | 14 s |
| 2 | `cam_ocl.py` | **OpenCAMLib 2023.1.11** (`BatchDropCutter`, `Waterline`; run in a Python 3.11 container because there is no wheel for 3.14). Drop-cutter grids, with a second drop for the tool holder, and waterline contours for the chamber body, lid, door and module body. | 62 s |
| 3 | `toolpaths.py` | Turns the OCL grids into zig-zag raster finishing paths and G-code (20-34 k moves per part, kept in `/tmp`). Draws them, and checks the stock-removal simulation against OCL. | 30 s |
| 4 | `cam_sim.py`, `per_setup.py` | Dexel/voxel 3-axis stock-removal simulation, described below. Also a setup count for all 37 parts, and the removal per setup. | 7 + 2 + 4 min |
| 5 | `residual_report.py` | Sorts the chamber's residual stock by cause. | 5 s |
| 6 | `dfm.py` | DFM rules on every B-rep: stock, holes, internal radii, sharp corners, webs, time. | 2 min |

How the simulation works:

- It voxelizes the part at 0.4-0.5 mm.
- For each of the six setup directions and each flat end mill (diameter, stick-out, holder diameter) it computes:
  - the part's height map from that side;
  - the cutter-location surface, as a grey dilation of the height map by the cutter disk;
  - a holder check: the tip can go no lower than the holder's own drop minus the stick-out;
  - the finished surface, as an erosion by the cutter disk, which is the swept volume of a dense raster.
- Everything above the finished surface is removable from that setup. Residual = stock − part − everything removable
  from any setup with any tool.
- The cutter-location surface matches OpenCAMLib's drop-cutter: median difference 0.0 mm for the chamber and −0.2 mm
  for the lid, and 97.5-100 % of points within one voxel ([`toolpaths.json`](analysis/out/machining/toolpaths.json)).

Two tool sets were run (sizes in `cam_sim.py`):
- **standard** (usually on hand): 1/16, 1/8, 1/4, 3/8, 1/2 and 3/4 in. at stocked lengths;
- **+long** (buy): 1 in. × 6 in., 3/4 × 6, 1/2 × 6, 3/8 × 4, 1/4 × 4 and a 1/8 in. long-reach.

Limits:
- flat end mills only (no ball or bull-nose), 3-axis only;
- no fixturing in the setup count;
- a voxel can't resolve features under ~2 voxels (Ø3.2 holes show as residual; they are drilled anyway);
- coaxial holes in opposite walls are merged into one long "hole" by `dfm.py` (Ø18 and Ø3.2 through both side walls
  of the chamber).

| OpenCAMLib toolpaths on the old block (blue raster, orange waterlines) | Residual stock of the chamber body, standard vs long tools: these two images were re-run on the through-frame (about 1 cm³ left); the block's 29.1 / 3.4 cm³ versions are in the git history |
|---|---|
| ![](analysis/out/machining/toolpath_chamber_z.png) | ![](analysis/out/machining/cam_process_chamber_body_std.png) ![](analysis/out/machining/cam_process_chamber_body_std_long.png) |

## Residual stock (what 3-axis milling can't reach)

| Part | Stock | Residual, standard tools | Residual, + long tools | Where, and what does it |
|---|---|---|---|---|
| Process chamber body (6061-T6) | 13 × 9.5 × 6 in. block, 12.15 L; part 2.73 L | **29.1 cm³** | **3.4 cm³** | Standard tools leave:<br>- a band along the walls, z = 6-102 mm, 20.7 cm³: the holder hits the wall top, since the deepest standard stick-out is 63 mm and the pocket is 120 mm deep;<br>- R5 vertical corners, 5.7 cm³.<br>With long tools:<br>- corners 0.7 cm³;<br>- R5 floor coves 2.0 cm³ (a flat end mill cannot cut a cove);<br>- the two rail insert holes in the back wall that sit outside the door opening's reach, 0.12 cm³ each (see above);<br>- 8 mm³ slivers in the sharp corners of the door opening and the inlet slot (they take the radius of a 1/8 in. tool).<br>Split by cause in [`residual_chamber.json`](analysis/out/machining/residual_chamber.json). |
| Chamber body, with the tool lengths actually found for sale ([`chamber_reach.py`](analysis/machining/chamber_reach.py)) | same | – | 15.3 cm³ with 5 in. OAL 3/4 and 1 in. tools; 0.9 cm³ adding a 32 mm extension holder (1/2 and 3/8 in. at 150 mm) | With 5 in. tools, a 12.3 cm³ band along the lowest ~30 mm of the walls stays uncut. ![](analysis/out/machining/cam_chamber_reach_5in.png) |
| Chamber lid (6061-T6, 16 mm) | 0.75 in. plate | **11.9 cm³** | **11.2 cm³** | The enclosed drawer slot. A 6 mm tall slot only admits a ≤ 1/8 in. tool from the front edge, and it is 146 mm deep. ![](analysis/out/machining/cam_chamber_lid_std_long.png) |
| Chamber door (6061-T6, 15 mm) | 0.75 in. plate | 0 | 0 | As drawn (plain rectangular groove). The half-dovetail groove that replaces it is an undercut by definition, so it needs a dovetail cutter (below). ![](analysis/out/machining/cam_chamber_door_std.png) |
| M50 module body (316L weldment) | turned and welded | 0.25 cm³ | 0.06 cm³ | Slivers ≤ 0.8 mm thick at the tube-to-flange face (z = −30 mm). They come from the coincident faces of the fused weldment, and the post-weld boring removes them. The spigot's radial O-ring groove is reachable from the side, but it is turned on the lathe. ![](analysis/out/machining/cam_build_module_m50_spigot_std_long.png) |

**Stock removal per setup** ([`per_setup.py`](analysis/machining/per_setup.py),
[`per_setup.json`](analysis/out/machining/per_setup.json); standard + long tools). "Only from this setup" is the
volume no other setup can reach, which is what makes the setup necessary.

| Part | Setup | Removable, cm³ | Only from this setup, cm³ | What needs it |
|---|---|---|---|---|
| Chamber body (9,424 cm³ of chips) | +Z (top) | 8,669 | 2,217 | pocket, lid gland, lid-screw inserts |
| | −Y (front) | 6,035 | 320 | door opening |
| | +Y (back) | 2,112 | 11.8 | inlet slot |
| | +X (right) | 2,244 | 9.4 | KF-25 port, side ports and bores |
| | −Z (floor) | 3,440 | 6.9 | inserts and dowels for the module, Z flange and legs |
| | −X (left) | 2,102 | 0.8 | recoater-screw bore |
| Lid (642 cm³) | −Y (front edge) | 468 | 34 | mouth of the drawer slot |
| | +Z / −Z | 390 / 389 | 10.2 / 9.1 | top-face inserts and counterbores / underside features |
| Door (249 cm³) | +Y (seal face) | 154 | 7.5 | O-ring groove |
| M50 module body | all | 988-1,248 | < 0.7 | everything is reachable from several sides; it is turned |

So the chamber body needs all six setups: the top, the floor and all four sides. Plan it as a block on
a fixture plate with a probe, not in a vise.

**Setups and undercuts for all 37 parts** come from the sweep in `cam_sim.json`: a greedy cover of every skin voxel
by the six directions, with a 1/8 in. tool of unlimited reach.
- 30 parts need 2 setups.
- These need more:
  - chamber body 5 with a thin tool of unlimited reach, 6 with real tools (table above);
  - build plate 5;
  - piston head 6;
  - camera adapter 5;
  - heater block, cover-slide drawer and module body 3-4.
- Skin that no direction reaches (undercuts and turned grooves):
  - build plate 20 %: bayonet lugs and gripper groove, so turn and groove it;
  - piston head 9 %: seal grooves;
  - camera adapter 9 %;
  - heater block 8 %: the bayonet socket's lug undercut, so an internal grooving tool on the lathe plus three milled entry slots;
  - gland plate 6 %;
  - the welded square-tube bridge posts 43 %: the closed inside of the tube, which is expected.

## DFM over every machined part

Full results are in [`dfm.json`](analysis/out/machining/dfm.json). Time = roughing at the MRR above + finishing 50 %
of the area at 40 cm²/min (6061) or 10 cm²/min (316L) + 0.3-2.5 min per hole + 20 min per setup (40 for the chamber
body).

| Part | Mat. | Stock (standard size) | Setups | Holes (from `joints.py`) | Smallest internal R / sharp internal edges | Thinnest web | Time, min |
|---|---|---|---|---|---|---|---|
| Process chamber body | 6061 | 13 × 9.5 × 6 in. block, 78 % removed | 6 | 35 STI (24 M5, 6 M6, 5 M4), Ø96, Ø25.4, Ø18 ×2, Ø6.4 ×2, Ø3.2 ×2 | R5 × 120 deep (3/8 in. at 12.6:1); sharp vertical corners in the outlet and overflow slots (162 mm of edge); door-opening and inlet-slot corners sharp | **1.18 mm** (M5 lid inserts to gland and outer wall) | 930 |
| Chamber lid | 6061 | 0.75 in. plate (5/8 in. if the 16 mm becomes 15.9) | 2 + slot | 20 × Ø5.5, 10 STI M4, Ø56, Ø22, 2 × Ø8 sensor ports | drawer slot unmachinable | 1.45 mm (M5 clearance holes to the edge) | 121 |
| Chamber door | 6061 | 0.75 in. plate | 2 | hinge and latch holes not drawn | R6 | – | 60 |
| Optics bridge | 6061 | 1.25 in. plate (1 in. if 25 → 25.4 mm) | 2 | 8 × M6 clearance, Ø80, Ø96 | – | – | 250 |
| Base plates (2) | MIC-6 | 0.75 in. (5/8 in. if 15 → 15.9 mm) | 2 | 8 × M8 tapped, 16 × M6 clearance + 4 cbore | R8 | 3.2 mm | 256 + 218 |
| M50 module body | 316L | weldment: Ø4 in. bar + 3/4 in. plate + tube + collar | 4 | Ø50.8 bore (hone), 6 × M4 tapped (collar), 2 × Ø6 dowel, 2 × captive-screw | – | 1.35 mm (flange tab holes to the edge) | 115 + honing |
| Gland plate | 316L | Ø3.375 in. bar | 2 | 6 × M4 clearance, 2 × M4 tapped, Ø15.98 rod bore | 2-114 grooves to add | 2.0 mm | 66 |
| Heater block | 6061 | Ø2.125 in. bar | 3 | 3 STI M3, 3 × Ø6.1 cartridge, 3 × Ø1.2 thermocouple (12.5 deep, 10.4:1) | sharp bayonet lug corners (38 mm of edge) | **0.4 mm** (Ø4.2 hole), 0.7-0.75 mm (TC and cartridge) | 72 |
| Piston head | 6061 | Ø2.125 in. bar | 6 | 3 × M8, 3 × Ø3.2, M5 cbore, Ø15.9 rod bore, M4 set screws | R1.7 × 11.5 (1/8 in. tool) | **0.4 mm** | 127 |
| Rod end | 316L | Ø1.625 in. bar | 2 | 3 × M3 tapped, Ø12.7, Ø5.6 × 29 (5.2:1) | – | 0.75 mm | 49 |
| Striker disc | 416 | Ø1.125 in. bar | 2 | 3 × M3 countersunk | – | **0.0 mm: the counterbores break out** | 44 |
| Recoater carriage block | 6061 | 1.75 in. plate | 2 | Ø24 bore | R2 | **0.53 mm** at the Ø24 bore | 49 |
| Camera adapter | 6061 | 1.75 in. plate | 5 | Ø22 | – | 1.2 mm | 108 |
| Overflow funnel block | 316L | 1 in. plate | 2 | Ø38 | sharp internal edges (228 mm) | 3.0 mm | 75 |
| 22 other parts | 6061 / Macor / 316L | plate or bar | 2 (build plate 5, drawer 3) | few | – | ≥ 1.0 mm (the Z-flange counterbores sit 1.0 mm from its edge) | 41-135 each |

### Holes and threads

- **Helical inserts (STI)**: 48 per machine (35 in the chamber body, 10 in the lid, 3 in the heater block). The McMaster
  91732A insert pages list these STI drills: M2.5 No. 37 (2.64 mm), M3 3.2 mm, M4 No. 19 (4.22 mm), M5 5.3 mm,
  M6 6.3 mm.
  - `joints.py` draws each insert hole at the insert's length plus a 1.5-3 mm tip at the screw size: M5 is 7.5 + 3.0 mm.
  - **Pronged inserts need room below for the prong and for the tap's lead.** For the 7.5 mm M5 insert, plan
    7.5 + ~2.5 mm (prong, about half a diameter) + 2 pitches = 11.6 mm. The model has 10.5 mm. Deepen the drill by
    about 1 mm, or use bottoming STI taps (the ones priced in the BOM are bottoming).
  - This is a rule of thumb; check it against the insert maker's chart.
- **Insert depth as drawn, against that rule:**

  | Inserts | Count | Drawn: insert + tip, mm | Needed (L + D/2 + 2P), mm |
  |---|---|---|---|
  | chamber top, M5 × 7.5 (lid screws) | 20 | 7.5 + 3.0 | 11.6 |
  | chamber floor, M5 × 7.5 (Z flange) | 4 | 7.5 + 1.5 | 11.6 |
  | chamber floor, M6 × 9 (legs) | 4 | 9.0 + 2.0 | 14.0 |
  | chamber floor, M6 × 12 (module flange) | 2 | 12.0 + 1.5 | 17.0 (the floor is 20 mm, so 3 mm left) |
  | back wall, M4 × 6 (rail) | 5 | 6.0 + 1.5 | 9.4 |
  | lid, M4 × 6 (metering base) | 4 | 6.0 + 3.0 | 9.4 |
  | lid, M4 × 4 (window flange) | 6 | 4.0 + 0.5 | 7.4: **no room above the drawer slot** |
  | heater block, M3 × 4.5 | 3 | 4.5 + 1.5 | 7.0 |

- **Tapped holes**: M3, M4, M6 and M8, all at or under 2.5 × D. The piston head's two radial M4 set-screw holes
  show as one 50 mm "hole" in `dfm.json` because they are coaxial. **Dowels**: 6 mm m6 pins → Ø6 H7, reamed.
- **Deep holes**: one Ø1.2 thermocouple hole is 12.5 mm deep (10.4:1). Peck it with a carbide micro-drill, or go
  to a Ø1.6 (1/16 in.) sheath. The Ø5.6 × 29 hole in the rod end (5.2:1) needs pecking.

### Features from the seal changes (not in the model copy used)

| Feature | Where | How it is cut | Tool (BOM) |
|---|---|---|---|
| 1.78 mm cord half-dovetail grooves, 1.32 deep × 2.3 wide (Parker; depth 1.27-1.37) | door and drawer faces | Rough with a 2 mm (or 1/16 in.) end mill, then one dovetail pass on one wall. An undercut, so a special tool. | dovetail O-ring cutter (G1), 2 mm end mill |
| 1.78 mm face grooves (2.3-2.6 wide) | dock slot, plenums, window flange, camera adapter, metering base, gland plate | 2 mm or 1/16 in. end mill, two passes; corners ≥ 1.2 mm radius | A |
| 3.53 mm lid face gland, 4.6 × 2.65 | chamber top face | 1/8 in. end mill, two passes (gland corners R4/R6 allow it) | A1 |
| 2-238 radial groove on the spigot OD, root Ø90.5 × 4.8 wide | module body, after welding | external grooving insert (3.1 mm), two plunges and a finish pass; same setup as the bore so it runs true to it | G2 |
| two 2-114 rod-gland grooves, Ø20.0 in a Ø15.93 throat (2.04 deep, ~3.6 wide) | 316L gland plate | Micro 100 internal grooving tool (min. hole 9.4 mm, 1.57 mm wide), three side-stepped plunges per groove | G3 + X4 holder |
| SAE J1926 O-ring-boss ports (in place of NPT) | chamber body and lid sensor and gas ports | port counterbore-and-step-drill set (cuts the spot face, thread relief and O-ring cone), then the straight-thread tap | H1-H4 |

### Tolerances and finishes the design needs

| Feature | Requirement | Source |
|---|---|---|
| O-ring glands (lid, door, window, drawer, gland plate) | depth and width ±0.05 mm; sealing face Ra ≤ 0.8 µm, flanks Ra ≤ 1.6 µm | `analysis/out/seals/seals.md` (Parker ORD 5700 checks at ±0.05 mm); `low-profile.md` materials table |
| Chamber top face (lid seal) | flat within 0.05 mm over 312 × 222 mm (suggested: ±0.05 on gland depth is already 6 % of the 0.88 mm squeeze) | inferred from the gland check |
| Module bore | Ø50.80 H7 (+0.030/0), Ra ≤ 0.4 µm, honed after welding; plate keeps a 0.15 mm cold gap | `cad/module_params.py`, `modules.md`, `build-sequence.md` |
| Spigot in the Ø96 port | 0.10 mm radial clearance (H7/g6 seized hot in the FEA): port Ø96.00 H7, spigot Ø95.80 ±0.02 (suggested); groove root Ø90.5 × 4.8 | `cad/module_params.py` (`SPIGOT_FIT`), `seals.md` §6 |
| Rod gland | 2 × 2-114 grooves Ø20.0, throat Ø15.93; polished seamless rod | `seals.md` §8 |
| Bayonet ramps | 0.4 mm rise over 40°; the disc springs work at ≤ 0.10 mm, so hold the ramp height to about ±0.02 mm (suggested) | `hot-swap.md` (ii) |
| Dowel holes | Ø6 H7 for m6 pins | `fasteners.csv` (93600A686) |
| Spigot OD and groove to the bore | concentric within ~0.05 mm (suggested; cut in one setup after welding) | – |

### Welding and honing (the M50 module body)

1. Turn the spigot from Ø4 in. 316L bar. Waterjet and turn the flange from 3/4 in. plate. Cut the cylinder from tube
   and the collar from plate or bar. Leave ≥ 0.5 mm on the bore diameter and on the spigot OD.
2. Tack the parts on a fixture with a copper or aluminium chill mandrel in the bore. TIG-weld the three circumferential
   seams with ER316L, short balanced passes, and an argon back-purge so the bore doesn't sugar. 316L shrinks at
   circumferential welds and pulls the bore in locally. That is why the bore is finished after welding, not before.
3. Optional stress relief: ME's Project Support Center lists heat-treat furnaces. Then, in one lathe setup on the
   tube's OD or a fixture:
   - face the spigot and flange;
   - turn the spigot OD and the radial groove;
   - bore to Ø50.80 −0.05.
4. Send it out for honing to H7 and Ra ≤ 0.4 µm. Check it with a bore gauge at three depths and two angles; the
   build plate's 0.15 mm cold gap is the margin.
5. Drill and tap the 6 × M4 collar holes and the flange's dowel and screw holes on the mill, located from the bore.

## BYU's shops

From public pages, fetched 2026-11-20 13:59-14:14 UTC.

| Shop | Who runs it | Published equipment |
|---|---|---|
| ME Prototyping Lab, EB 117 ([me.byu.edu/me-prototyping-lab](https://www.me.byu.edu/me-prototyping-lab); booking site [byuprojectslab.simplybook.me](https://byuprojectslab.simplybook.me/v2/)) | Students and faculty for class, club, capstone, research and personal projects. For CNC, a lab assistant programs the part from a STEP file and cuts it at a later appointment. | "DM1 and VF4 CNC mills"; manual mills; a collet lathe (< 1 in. stock), a Harrison lathe and a "Moriseiki or Kent" chuck lathe; waterjet; plasma table; CNC press brake; welding. **Haas VF-4: 50 × 20 × 25 in.** ([Haas](https://www.haascnc.com/machines/vertical-mills/vf-series/models/medium/vf-4.html)) |
| PF Manufacturing Shop, 108 CTB (formerly the PML; [pf.byu.edu](https://pf.byu.edu/transportation-and-manufacturing-services)) | Staff, fee-for-service by work order, open to all departments | "Multi-axis CNC mill"; "CNC lathe with live turret spindle capacity"; "Wire EDM"; GTAW, SMAW and GMAW welding, and laser micro-welding. No models or rates published. |
| MFGEN 101 CTB Machining Lab ([mfgen.byu.edu/101-lab-schedule](https://mfgen.byu.edu/101-lab-schedule)) | Manual machines only for students who took MFGEN 220 or ME EN 382; the TA or supervisor runs CNC, EDM, grinder and waterjet | lathes, mills, CNC, surface grinder, wire EDM, waterjet (fee), metal shear |
| MFGEN Foundry and Welding Lab, 140 CTB ([mfgen.byu.edu/weld-lab](https://mfgen.byu.edu/weld-lab)) | After a welding class or with proof of experience | SMAW, TIG and MIG |
| Physics & Astronomy shop ([news](https://physics.byu.edu/department/news/2020-08-new-mill-becomes-part-of-the-p-a-family)) | Department machinist; use by other departments not stated | **Haas VF-2SS** with 4th axis and probes, 30 × 16 × 20 in. ([Haas layout](https://haascnc.com/content/dam/haascnc/pdp_feed/mld/VF-2-2SS-2TR_MLD_11_2021.pdf)); Bridgeport knee mill |
| ME Project Support Center ([capstone.byu.edu](https://capstone.byu.edu/physical-prototyping-resources)) | Lends instruments | optical measuring microscopes, heat-treat furnaces |

- **Not found anywhere:** a honing machine, a CMM, a roughness tester, the waterjet makes, any welder model, any lathe
  swing, or machining rates.
- The page counting "three multi-axis CNC mills" is a
  [2019 Wayback copy](http://web.archive.org/web/20240811023217/https://pml.byu.edu/pml-research-support).
- Utah shops that list related work:
  - Wheeler Machinery (Salt Lake City): hydraulic-cylinder honing;
  - LACO Technologies (Salt Lake City): vacuum chambers, certified welders, helium leak test;
  - JawsTec (Lehi): stainless TIG on sheet.

Machine needs against these shops are in [`machines.csv`](machines.csv).

## Design changes that make it cheaper to machine

In order of payoff.

1. **Lid drawer slot (blocker).** Mill it from the lid's underside as an open pocket, 60 mm wide and 11 mm deep. Then
   widen its top 6 mm to 72 mm with a 1/4 in. keyseat (T-slot) cutter, which leaves 6 mm ledges for the drawer.
   - The 5 mm skin under the slot seals nothing: the drawer seals on the lid's front face, and the slot is already
     inside the gas envelope.
   - Or screw two 316 strips under an open slot.
   - As drawn it needs a 150 mm sinker-EDM electrode.
2. **Rail insert holes (blocker).** Keep every hole in the inside faces of the back and side walls within
   |x| ≤ 100 mm of the door opening, or mount the rail on a bar bolted through holes drilled from outside.
3. **Pocket corners and coves.** R5 × 120 mm deep needs a 3/8 in. tool at 12.6:1.
   - Use R ≥ 9.6 mm (3/4 in. × 6 in. end mill, 6.3:1, still a long-reach job) or R ≥ 12.7 mm (1 in., 4.7:1).
   - Make the floor coves match a stocked corner radius on a long tool (e.g. a 1/2 in. ball end, R6.35), or drop them.
   - The bigger saving is a **four-wall frame plus a bolted floor plate**. The pocket becomes a through-opening cut
     60 mm deep from each side with standard tools, the frame comes from 5 in. plate (120 mm walls), and the floor is
     a 20 mm plate. The cost is one more 3.53 mm face O-ring and 20 screws.
4. **Plates to stock thickness.** Make these dimensions match the plate as delivered, so only sealing faces are
   skimmed:
   - base plates 15 → 5/8 in. (15.9 mm) MIC-6, flat and ±0.13 mm thick as cast;
   - lid and door 16 / 15 → 5/8 in.;
   - optics bridge 25 → 1 in.

   That saves about 6 h of facing.
5. **Thin webs:**
   - lid inserts: use M4 inserts (OD 4.91 mm, 1.75 mm webs), or widen the wall by 3 mm;
   - heater block and piston head: ≥ 1.0 mm between holes;
   - striker counterbores: don't break out;
   - carriage-block bore: ≥ 1.5 mm wall;
   - module flange tabs: ≥ 2 mm past the holes.

   Drills wander (a rule of thumb is about 0.05 mm per 10 mm of depth), and inserts swell the wall when they go in.
6. **Window-flange screws in the lid.** Six M4 × 4 mm inserts on the Ø80 bolt circle end 0.5 mm above the drawer
   slot (0.7 mm web). Two fixes:
   - put the window flange's O-ring outside its bolt circle, so the screw holes sit inside the sealed area and a hole
     that cracks into the slot is harmless;
   - or space the holes unevenly so they miss the slot (|x| > 40 mm or y > 40 mm).
7. **Sharp internal corners** of the door opening (220 × 92 mm), the inlet slot (120 × 8) and the outlet and overflow
   slots: draw R ≥ 3.2 mm (1/4 in. tool), and give the mating plenums and funnel block the same radius.
8. **Half-dovetail grooves** are costly and tolerance-critical (`notes/2026-11-20-pain-points.md` P23). A plain
   rectangular groove with a moulded press-in seal avoids the dovetail cutter and its extra passes.
9. **Heater-block thermocouple holes:** Ø1.6 instead of Ø1.2 brings the depth ratio from 10.4:1 to 7.8:1
   (12.5 mm deep).

## Tooling

[`tooling-bom.csv`](tooling-bom.csv) lists one real product per tool, with vendor, part number, URL, price and fetch
time. Each row is flagged "usually on hand in a prototyping shop" or "buy for this job" and says which parts need it.

| Flag | Lines priced | Cost if bought |
|---|---|---|
| buy for this job | 41 (+ 2 unpriced) | **$3,661.88** |
| usually on hand in a prototyping shop | 48 | $5,132.39 |
| optional (only if that route is chosen) | 8 with a quantity (12 more listed at quantity 0) | $4,950.78 |

The biggest "buy" lines:
- SAE J1926 -4 port counterbore and step drill: $475.96;
- dial bore gauge 35-60 mm: $436.04;
- metric go/no-go thread plug gauges: $420.73 for M3, M4 and M6;
- 3/4 in. × 6 in. OAL end mill: $307.93;
- internal grooving tool and its quick-change holder: $353.19;
- CNMG inserts for 316L: $223.24;
- two dovetail O-ring cutters: $177.46;
- STI taps, drills and insert tools: $263.96 in all.

What the run found about the tools:
- **McMaster's STI taps are straight-flute only.** The BOM uses bottoming taps.
- **The installation tools also break off the prongs**, so the separate punches are optional.
- **No metric STI plug gauge is on McMaster** (inch only); it needs a gauge maker.
- **No 6 in. OAL uncoated 3/4 or 1 in. end mill was found.** McMaster's are AlTiN steel grades.
- **The widest Micro 100 internal groover is 1.57 mm**, so each 3.6 mm rod-gland groove takes three plunges.
- **The 1-1/4 in. boring bar reaches 127 mm**, which is enough for the M50 bore (about 90 mm).
- **Argon purge plugs or dams** for the module seams weren't priced; buy them from a welding supplier.


## Not checked

- Fixturing (how the chamber block is held for the ±X and ±Y setups).
- Chatter and deflection of the long tools.
- Thread-mill options.
- Ball and bull-nose tools in the simulation.
- The S25 and L75 modules (same features, other bore sizes).
- The hinges, latches and plenum screws, which `joints.py` doesn't draw yet.
- Any shop's real rates or queue.

Programming time and the removal rates are planning assumptions, not measurements.
