# Fast-track CAD: FT-0, FT-1 and FT-1V as one machine that grows

For [issue #260](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260). Round 1 (2026-11-26) answered
Sterling's request on PR 294 to "attempt the full FT-0, FT-1, and FT-1V modeling and progression, showing also the
progression of how we would move from one configuration to the next as parts become available". Round 2 (2026-11-27)
redraws the bought parts that decide fit from the makers' STEP files and drawings, adds the monitoring parts and the
PCard route's Thorlabs piston stage, and fixes what the other round-2 workers found. Round 3 (2026-11-28) re-runs
everything on the g3 gantry, the frame the structural FEA passed and now the model's default, and adds two checks: the
deck cassette through the cube's face, and taking the scan head off for service. FT-1T3 (2026-12-09, [below](#ft-1t3-2026-12-09-three-tensile-bars-a-build-on-ft-1)) makes FT-1's bed a 112 × 51 mm plate for three tensile bars, on an X-LSM150B, and adds a bed-swap check. Nothing has been bought or built.

- **The model:** one parametric CadQuery model with five states, S1 → S2 → FT-0 → FT-1 → FT-1V, each built from the
  one before in the order the parts arrive.
- **The checks:** interference, the scanned beam, recoater and piston sweeps (exact booleans and a python-fcl mesh
  sweep), the box door's swing, taking the beam tube off, fit, the layer camera's and lights' sight lines, gas volume;
  the cassette's way into the cube and the scan head's way off the gantry.
- **The schedule and spend:** when each state can start, and what it adds to the cost.
- **The images:** each state, each step between states, the monitoring parts, the camera's view, the Thorlabs variant,
  the head's mounts on the g3 gantry, and the cassette going into the cube.

It extends the study in [`../README.md`](../README.md).

| File | What it is |
|---|---|
| [`ft_model.py`](ft_model.py) | the model: parameters with sources (`P`, and FT-1T3's `T3`, `D25`, `RC150`), `build(state, pz, hx, lid_open, piston, monitoring, bed)`, the made parts (`MADE`, MK-01 to MK-30; MK-23 dropped), the monitoring parts (`MON`, MON1 to MON9), the diff between states, STEP export |
| [`ft_vendor.py`](ft_vendor.py) → [`out/vendor-verify.json`](out/vendor-verify.json) | the bought parts drawn to the makers' dimensions, with `measure` and `verify` modes against the vendors' STEP files |
| [`vendor-cad-manifest.csv`](vendor-cad-manifest.csv) | where each vendor file came from (URL, sha256, date); the files themselves are not committed |
| [`vendor/motion-powder/`](vendor/motion-powder/README.md) | #349: the stages, the build piston and bed, and the recoater as their real parts (Zaber's STEP, fab's made parts, catalog parts with their connectors and cables), swapped into every state by `mp_model.upgrade()`; each part graded in [`FIDELITY.md`](vendor/motion-powder/FIDELITY.md), fit checks in [`out/mp_checks.md`](vendor/motion-powder/out/mp_checks.md), before and after stills in `img/` |
| [`ft_checks.py`](ft_checks.py) → [`out/checks.md`](out/checks.md), [`out/checks.json`](out/checks.json) | all the checks above, by state; round 3: `gantry <name>` checks a gantry variant → [`out/checks-g4b.json`](out/checks-g4b.json), [`out/checks-g4.json`](out/checks-g4.json) ([g4b and g4](#g4b-and-g4-bracing-the-portals-round-3-not-the-default)) |
| [`ft_progression.py`](ft_progression.py) → [`out/progression.md`](out/progression.md), [`out/progression.csv`](out/progression.csv) | the schedule of the five states (three ordering scenarios), the spend by state, what each step adds, moves and removes, and the assembly order at each step |
| [`ft_cassette.py`](ft_cassette.py) → [`out/cassette.md`](out/cassette.md), [`out/cassette.json`](out/cassette.json) | round 3: what the deck cassette needs to get into the cube (envelope, the smallest square or round opening at every roll angle, the pocket it sits in, a python-fcl insertion through a parametric opening) |
| [`ft_head_service.py`](ft_head_service.py) → [`out/head-service.md`](out/head-service.md), [`out/head-service.json`](out/head-service.json) | round 3: taking the scan head off the g3 gantry (python-fcl and exact booleans along each route) |
| [`vendor/enclosure-frame/`](vendor/enclosure-frame/README.md) → [`out/ef-checks.md`](out/ef-checks.md), [`out/ef-checks.json`](out/ef-checks.json) | #350: the box, the cube, the T-slot frame, the interlocks and the fan from their makers' STEP files and drawings ([`FIDELITY.md`](vendor/enclosure-frame/FIDELITY.md) grades each part); `ef_checks.py` checks the doors' swings and the tool access to the latches, plate screws and KF clamps |
| [`ft_render.py`](ft_render.py) → [`../img/cad-*.png`](../img/), [`../img/cad-progression.gif`](../img/cad-progression.gif) | renders |
| [`vendor/laser-optics/`](vendor/laser-optics/) | #348: the laser source and beam path redrawn from drawings, listing photos and, for the beam dump, its maker's CAD (`lo_parts.py`, used by `ft_model.py` in every state; `lo_parts.py step` → `out/lo-*.step`), each part's grade and source ([`FIDELITY.md`](vendor/laser-optics/FIDELITY.md)), `fetch_sources.py` (URL + sha256 of every drawing, datasheet and photo, fetched to `/tmp`), `lo_render.py` → [`../img/lo-*.png`](../img/) (each part before and after), `lo_mass.py` → [`vendor/laser-optics/out/mass.md`](vendor/laser-optics/out/mass.md) (what MK-09 carries: 9.67 kg, not the FEA's 7.14), and `lo_keepouts.py` → [`vendor/laser-optics/out/keepouts.md`](vendor/laser-optics/out/keepouts.md) (where the head's and the laser's plugs and hoses go, for #352, and the room the laser's back and the fiber take behind the bench: 179 mm), and `lo_vendor_cad.py` → [`vendor/laser-optics/out/vendor_cad.md`](vendor/laser-optics/out/vendor_cad.md) (the dump against Standa's STEP, fetched to `/tmp`: its M8 × 1.25 ports, IoU 0.995) |
| [`ft_shutter.py`](ft_shutter.py) → [`out/shutter_check.json`](out/shutter_check.json) | #413: the Ø40 hopper's backup outlet shutter (parts.csv M3s), drawn with `build("FT-1", bed="d40", shutter=True)`; `check` runs it closed and lifted against the model ([above](#the-ø40-hoppers-slit-and-shutter-413-2026-12-12)) |
| [`ft_hopper_render.py`](ft_hopper_render.py) → [`../img/hopper_413_*.png`](../img/) | #413: the hopper's outlet before and after the re-cut (sections and views) |
| [`ft_doser.py`](ft_doser.py) | #363: FT-1's planned upgrade, #354's doser line on its fixed bridge, drawn with `build("FT-1", bed="t3", doser=True)` ([below](#the-merged-model-363-2026-12-10-the-doser-bridge-the-dumps-glands-and-what-is-still-open)) |
| [`vendor/enclosure-frame/ef_fixture.py`](vendor/enclosure-frame/ef_fixture.py) | #409: the bench (Global Industrial 606987BL) and what holds the machine to it and to the room (B1–B8, B10; B9 is in `ft_electrical.stand`), shared with the FE ([below](#fixturing-to-the-bench-and-the-room-409-2026-12-12)) |
| [`ft_fixture_check.py`](ft_fixture_check.py) → [`out/fixture-clashes.json`](out/fixture-clashes.json) | #409: the fixturing's clash check in every state (quick; `ft_checks.py`'s full run covers every part) |
| [`out/grades.md`](out/grades.md) | #363: every part the six reconstructions' `FIDELITY.md` files still grade C or D, with why and what would raise it |
| [`ft_cooling.py`](ft_cooling.py) → `out/ft-cooling.step`, [`out/cooling-route.json`](out/cooling-route.json), [`../img/cad-cooling.png`](../img/cad-cooling.png), [`../img/cad-cooling-skid.png`](../img/cad-cooling-skid.png) | #411: the building chilled-water option, a skid on a drip tray under the laser and its insulated route from the atomizer's chilled-water valves (the room layout is assumed; [`../cooling/README.md`](../cooling/README.md)) |
| `out/ft-0.step`, `out/ft-1.step`, `out/ft-1v.step`, `out/ft-1-thorlabs.step` | the machines as STEP assemblies |

```bash
python desktop-lpbf/fast-track/cad/ft_model.py                      # STEP files
python desktop-lpbf/fast-track/cad/ft_vendor.py verify              # needs the vendor files in /tmp/ft-vcad/
python desktop-lpbf/fast-track/cad/ft_checks.py                     # out/checks.*  (about 90 min with #352's parts)
python desktop-lpbf/fast-track/cad/ft_checks.py hopper              # #413: the hopper's dose alone (~1 min), into out/checks.*
python desktop-lpbf/fast-track/cad/ft_shutter.py check              # #413: out/shutter_check.json (~20 min)
python desktop-lpbf/fast-track/cad/vendor/laser-optics/fetch_sources.py --no-photos   # re-fetch #348's sources, check sha256
xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/vendor/laser-optics/lo_render.py   # img/lo-*.png
python desktop-lpbf/fast-track/cad/vendor/laser-optics/lo_keepouts.py   # out/keepouts.*: plugs, hoses, the room behind the bench
python desktop-lpbf/fast-track/cad/vendor/laser-optics/lo_mass.py       # out/mass.*: what MK-09 carries
python desktop-lpbf/fast-track/cad/vendor/laser-optics/lo_vendor_cad.py # out/vendor_cad.*: the dump against its maker's STEP
python desktop-lpbf/fast-track/cad/ft_progression.py                # out/progression.*, img/progression-gantt.png
python desktop-lpbf/fast-track/cad/ft_cassette.py                   # out/cassette.*  (~6 min)
python desktop-lpbf/fast-track/cad/ft_cassette.py estimates         # adds the estimated openings (~2 min)
python desktop-lpbf/fast-track/cad/ft_head_service.py               # out/head-service.*  (~2 min)
python desktop-lpbf/fast-track/cad/ft_cooling.py                    # out/ft-cooling.step, out/cooling-route.json (then re-run cooling/cooling.py)
xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/ft_cooling.py render   # img/cad-cooling*.png
python desktop-lpbf/fast-track/cad/ft_checks.py gantry four_post_braced_front_g4b,four_post_braced_front_g4   # ~9 min
xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/ft_render.py
xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/ft_render.py gantry_g4   # img/cad-gantry-g4.png
```

All of it is on the g3 gantry (`P["gantry"] = "four_post_braced_front_g3"`, the default since round 3): the checks,
the renders, the STEP files and the progression. `ft_vendor.py verify` was not re-run in round 3 (the vendor files
are not on this runner); [`out/vendor-verify.json`](out/vendor-verify.json) is round 2's and the vendor parts have not
changed.

The Python packages are in [`../../analysis/requirements.txt`](../../analysis/requirements.txt): CadQuery 2.8,
PyVista, python-fcl and trimesh.

![The five states](../img/cad-progression.png)

![Each state built up from the one before](../img/cad-progression.gif)

## Fixturing to the bench and the room (#409, 2026-12-12)

[`../analysis/out/fea/fixturing.md`](../analysis/out/fea/fixturing.md) has the parts, the FE and the stability checks.

**The bench.** Every state now stands on a real one, Global Industrial's 606987BL (B1): 72 × 36 in., a 1-3/4 in.
maple top, 2 in. square legs on glides, 36 in. high. It keeps the drawn bench's front and left edges and grows
124 mm to the back and 323 mm to the right.

**What holds things to it** (`ef_fixture.py`, one function a part, shared with `analysis/fea/ft_fixture.py`):

| ID | Part | What it holds | Drawn by |
|---|---|---|---|
| B2 | foot plates | the front posts, in place of round 3's L feet | `front_foot_plates` |
| B3 | M6 hold-downs | the base rails | `base_rail_bolts` |
| B4 | six chocks into B8's inserts | the laser | `laser_chocks` |
| B5 | a 1/2 in. base plate, and a tie from the wall onto the boom's back end (two M6) | the fiber mast | `mast_base`, `boom_wall_tie` |
| B6 | anchors and a chain for each cylinder | the argon stand | `gv_parts` |
| B7 | clips under the bench with Titen HD anchors | the bench, to the floor | `bench_floor_anchors` |
| B9 | base plates, one under every post | the cabinet stand's uprights and #408's table's legs | `ft_electrical.stand` (`STAND_PLATE`, `LEG_PLATE`) |
| B10 | eight knee braces | the base frame's support posts | `base_knee_supports` |

`lo_parts.fiber_supports` adds a tie from the drop to the mast and makes the reel's disc 1/4 in. on four M6.

**Clashes.** `ef_fixture.JOINTS` lists the designed contacts: bolts through plates, anchors through clips, brackets
on posts. `ft_checks.py` reads them. [`ft_fixture_check.py`](ft_fixture_check.py) intersects every fixturing part
with every part it touches ([`out/fixture-clashes.json`](out/fixture-clashes.json)). The parts are clash-free in
S1, S2, FT-0, FT-1 and FT-1V. These things moved to get there:
- the LED drivers on the bench went in front of the right foot plate (`mon_parts.BENCH`);
- B9's back plate got a 25 mm corner chamfer, for FT-1V's HEPA cradle;
- in the merge with #408 (2026-12-12), the table's two legs went onto B9 plates too: the uprights' plate turned end
  for end, its heel toward the bench's right end, which the old bench didn't reach (#408 drew its legs' 6 mm plates
  inside x 630, y 430). The left leg's plate is notched 39.5 × 14 mm and has no bracket on its inner face, so it
  stays 1.7 mm clear of the PicoScope. The interlock-station cable ran along the old bench's edge at x 635.5, where
  the left leg's foot now is; it runs at x 735 instead (`STATION_X`), past the plates.

**Assumed, not measured:**
- The wall is 146 mm behind the bench (`WALL_Y` 700).
- The Zaber 48 V cord is drawn lying over a chock, the right foot plate and its bolt heads; it is not rerouted.

## The Ø40 hopper's slit and shutter (#413, 2026-12-12)

PR 355's DEM found that MK-08's 3.0 mm slot kept flowing after the vibrator stopped: about 6 g a stroke, 90–120
layers' worth, so a full hopper lasted 7 strokes. Issue 388's DEM found the fix: a 1.5 mm slit with its lips 1.0 mm
above the powder plane, pulsed with the hopper parked. #413 puts it into the design.

![The hopper's outlet before and after #413, and the backup shutter](../img/hopper_413_section.png)

| Before | After | After, with the backup shutter |
|---|---|---|
| ![MK-08 before #413](../img/hopper_413_iso_before.png) | ![MK-08 re-cut](../img/hopper_413_iso_after.png) | ![MK-08 with the shutter](../img/hopper_413_iso_after_shutter.png) |

- **MK-08a/b re-cut** (`fab/parts.py` `mk08_hopper()`; `P["hopper_slit"]`, `P["hopper_lip_z"]`): each lip bends
  66.0° at z 6, so that the lips' tips are 1.5 mm apart and their lowest corners 1.0 mm above the powder plane, as on
  the T3 hopper. The walls, holes, rivets, arm, clamp and cord are unchanged. Tolerance: slit 1.5 ± 0.2 after
  riveting, set with a shim.
- **The flat now folds to the drawing.** fab's new `lip_fold()` solves each lip's bend for the brake's inside radius
  (r = t) and gives the lip's flat length with its bend allowance. Until #413 the lip's flat left out the arc, so the
  drawn 3.0 mm slot at z 2 would have folded to 1.9 mm at z 0.9, and the T3's 1.5 mm slit to 0.4 mm. MK-28 is
  otherwise unchanged; its lips now bend 25.3° (they were 26.2°). MK-08a's end walls now carry the V's trapezoids, as
  MK-28a's do. Before, the flat left the V's ends open, though the model drew them closed.
- **The bent STEPs** (`flat/flat_b.py`): `fold_wall()` folded every wall from its full width instead of #349's
  shortened panels, so the STEPs of MK-08a/b and MK-28a/b didn't match their DXFs, and OSH Cut couldn't convert
  MK-08a's. It now takes the panel's width from the outline. The four are re-made, and B's flanges nest inside A's end
  walls. Folded, the flats give a 1.50 mm slit at z 1.00 (MK-08) and 1.49 at z 1.00 (MK-28).
- **OSH Cut's design check** ([`../quotes/oshcut/hopper_413.md`](../quotes/oshcut/hopper_413.md), from
  `../quotes/oshcut_hopper_413.py`): the same findings before and after. MK-08a and MK-28a pass with warnings, and
  MK-08b and MK-28b flag "insufficient flange support" on their rivet flanges, as on 2026-12-11. The prices moved by
  cents.
- **Fit** (FT-1 on the Ø40, the hopper at both parks and over the plate): no clashes. The lips pass 1.0 mm over the
  block and the plate, and 3.2 mm from the slot nozzle.
- **The check** (`python ft_checks.py hopper`, section 10 of [`out/checks.md`](out/checks.md); part of the full run
  too) fails if a hopper's slit leaves 1.5 ± 0.2 mm or its lips leave 1.0 ± 0.15 mm, in the design or in the flat as
  folded. It also fails if the Ø40 or Ø25 bed stops dosing parked or pulses longer than the DEM ran, or if an AlSi10Mg
  lot's DEM dose (the pulse, the choke and what the stroke drags out) goes over 3 layers' worth a stroke, or its slit
  is still running at the end of the DEM's stroke.

**Dosing parked** ([`../control/README.md`](../control/README.md) §1.5): the vibrator pulses with the hopper at the
left park and is braked. The stage waits 0.24 s while the heap under the slit chokes it, then strokes with the vibrator
off. The pulse is set per powder lot on the bench (`commission.dose_calibration`). In the DEM the three AlSi10Mg lots
dose «AL_LAYERS» layers' worth a stroke at 30 µm and 316L runs free; the table is in
[`../README.md`](../README.md#33-the-powder-bed) §3.3 and
[`../analysis/out/configurations/README.md`](../analysis/out/configurations/README.md) (the powder section).

**The shutter, drawn as a backup** ([`ft_shutter.py`](ft_shutter.py), `build("FT-1", bed="d40", shutter=True)`;
parts.csv M3s, quantity 0) is for a powder lot that runs free through the 1.5 mm slit. It's a spring-closed gate in the
V, not a slide under the slit: under the slit there is only 1.0 mm to the powder, and a slide there would push the
parked dose's heap ahead of the cord.

- The gate is a V-bent 0.030 in. 304 strip, faced with 1/32 in. silicone, that seats on the lips' inner faces.
- A 1/16 in. wire frame hangs it from a 12 V pull solenoid (Adafruit 412). The solenoid sits on a strip bridge clipped
  over the hopper's top, so MK-08a/b need no new holes, and lifts the gate 3 mm.
- The solenoid's leads run to the vibration motor's terminals, in parallel with the motor. The VIBRATOR relay then
  opens the gate with the pulse, and its brake contact drops it. That needs no ninth Pi output and no new cable.
- Closing at the brake, while the hopper is still parked, the gate pushes powder out through the slit: at least the
  slit's own 0.09 g, and up to the ~1 g under the lifted gate if little of it escapes past the wings (estimates). It
  adds to the parked dose, about the same each stroke, so the bench calibration weighs it with the dose.
- Checked closed and lifted in FT-1 and FT-1V on the Ø40, at both parks and over the plate: no clashes. The
  tightest gap is 0.64 mm, from the lifted frame to the arm's screws.
- The parts come to well under $500 (parts.csv M3s).
- Fit it if the bench calibration's strokes with no pulse let out more than half a layer's worth. By the DEM, **316L
  does**: with the vibrator off it pours until its own heap chokes the slit, and a stroke with no pulse lets out about
  «NP_LAYERS» layers' worth. The three AlSi10Mg lots run don't. So fit it before a 316L build on the Ø40. How well it
  doses 316L is not simulated: closed, the slit's throat below the gate still empties (~0.27 g of 316L, ~1.8 layers'
  worth). It isn't drawn for the Ø25 bed, whose outlet inserts block the V's ends where the frame's legs run.

## The merged model (#363, 2026-12-10): the doser bridge, the dump's glands, and what is still open

#363 merged the six subsystem reconstructions (#357, #359, #362, #361, #356, #360) and the two DEM studies (#355,
#354) into one branch. This is what the merge added for the cross-notes and the recoater, and what it leaves open.

- **The doser line, drawn as FT-1's planned upgrade** ([`ft_doser.py`](ft_doser.py),
  `build("FT-1", bed="t3", doser=True)`; parts.csv M5, quantity 0 in every state). #354's stepped tube hangs from a
  load cell on a fixed y bridge, parked at y −73.5 in front of the gas nozzle. The hopper (MK-28a/b) and its vibrator
  come off the carriage, and the cord hangs from a low arm at z 24–32 that passes under the bridge. #354 stood the
  bridge's post at the box's front wall, but the merged model has no deck there (it starts at y −77.5) and the 3/8 in.
  argon feed tube runs along y −88. So the post stands on the deck's front edge (x −82 to −68, y −76 to −64) beside
  the slide, with a cross-arm at the slide's height. Checked at the lasing park and at both ends of the line (carriage
  at the dosing park, doser at y ±26): no clashes with the rest of the model and no beam hits. The slide is 5.0 mm from
  the scanned beam (#354: 5.9). Not drawn: the two NEMA 11 drivers, the NAU7802 and their cables, which need a third
  hole in the back wall's M8 gland insert or a new gland. #354's recommendation stands: buy it (~$1,000) once a bench
  day has proved the line tube. Until then MK-28's hopper, pulsed and braked, feeds the first builds.
- **Pulse-and-brake, the hardware side** (#355): no new part. The vibrator's relay is one of the eight Pi output
  relays (Phoenix PLC-RSC-24DC/21, one changeover contact, C3; VIBRATOR on GPIO 24). Wired as a brake, the motor sits
  between the relay's COM and 0 V, with +12 V on NO and 0 V on NC. The released relay then shorts the motor, which
  stops in 0.09 s instead of coasting for 0.46 s. ftctl's side (the timed pulse, `dose_s` per bed) is in
  [`../control/`](../control/README.md). **The Ø40's slot is re-cut, and its shutter drawn as a backup**
  ([#413, above](#the-ø40-hoppers-slit-and-shutter-413-2026-12-12)): braked at 0.15 s, the 3.0 mm slot kept leaking at
  78 mg/mm/s. MK-08 now has the T3's 1.5 mm slit with its lips 1.0 mm up, and the Ø40 doses parked.
- **The dump's water lines** (#357's note for the enclosure): two Ø25.5 holes in the box's right wall at y 0 and 115,
  19 mm above the deck, with M25 IP68 glands (13–18 mm clamping) for S2's 3/8 in. lines (Ø15.9). From FT-0 on, the
  dump is gone and blanking plugs close them (parts.csv E8). Exhaust bulkhead 1 (y 42–66) is 23 mm from the nearer
  gland, and nothing near the wall clashes in S2, FT-0 or FT-1.
- **MK-09 carries 9.67 kg, not 7.14** (#357's note for the frame,
  [`vendor/laser-optics/FIDELITY.md`](vendor/laser-optics/FIDELITY.md#what-the-head-plate-carries-for-350)): not
  applied. The structural FEA ([`../analysis/fea/ft_struct.py`](../analysis/fea/ft_struct.py)) still hangs 7.14 kg
  on MK-09, and its frame doesn't have #362's pivoted braces (80/20 14014 pivots at both ends of the side diagonals
  and the back knee braces). A re-run needs those modeled in `ft_struct.py` and `ft_joints.py` first. Scaling alone,
  if the head's mass dominated the first mode, would give 62.0 Hz × √(7.14/9.67) ≈ 53 Hz, under the 60 Hz minimum.
  That is an upper bound on the drop (the frame's own mass moves too), but it is enough that the FEA should be re-run
  before the frame is ordered. #409's `ft_fixture.py` runs the frame on its base frame and bench with the current
  10.37 kg: 42.9 Hz on a rigid base and 33.2 Hz on the anchored bench, for the first mode that moves the spot on the
  bed by half the motion or more ([`fixturing.md`](../analysis/out/fea/fixturing.md) §3).
  The head plate's window, the top flange's slot and notch, and the g2 gusset moved from
  y 15 to 22 are not in fab's MK-09a/d/e yet: their setups need re-posting in FreeCAD CAM.
- **#361's gas findings**, still open ([`vendor/gas-vacuum/FLOW.md`](vendor/gas-vacuum/FLOW.md)):
  - *The box sits at +21.3 mbar while lasing* with a clean HEPA, and +22.8 with a loaded one, so no relief fits
    under E6's +20 mbar and the door's +22. Measure the HEPA element's drop first: it is fast_track's estimate. A
    low-crack check valve (0.03 psi) brings the box to +14.8, but the CB75's tap to the AO 3000 then falls to +8.4
    while lasing and +2.0 in dwells, under the analyzer's 6.9 mbar, so the PMP-24 sample pump (G8) would be needed.
  - *The gas panel's order*: G-01 is drawn after the RMC-104 flowmeter, where it drops about 189 mbar and moves the
    meter's reading about 10 %. The panel should run regulator, G-01 (G-02's bypass around it), the main needle
    valve and the RMC-104, G-03's tee, then the feed. To make that change: re-plumb `gv_model.gas_panel()`, then re-run
    `gv_flow.py`, `ft_checks.py` and `gv_render.py zones`.
  - *The wrench-access findings in section 9 are cleared (#363, child 4).* The right-wall bulkhead's inside nut
    (union 1, 1/2 in.) sits under the box's 31 mm top flange, where no wrench, stubby or crowfoot turns it, and a
    10 mm longer inside end isn't enough: the nut would have to sit 15 mm farther in. It is made up on the bench on
    the right exhaust line, and the union goes in from inside with the bed out. Union 2's inside nut (FT-1) takes a
    7/8 in. crowfoot on a 3/8 in. drive, no extension: `gv_checks.py` now tries #361's crowfoot set on any nut neither
    wrench can swing on. The exhaust tee is made up before the cables are routed past it (`BEFORE_CABLES`); no
    cables moved. FT-1V's elbow clamp has its wing nut to the front, and the bellows clamp on the pump toward the
    room. Blocked nuts, backups and hand-turned joints are 0 in FT-0, FT-1 (each bed) and FT-1V. FT-1V's pump is
    fitted to McMaster's product image (`vendor/gas-vacuum/gv_pump_fit.py`: silhouette IoU 0.910, still C), which puts
    its intake under the grip: the flare adapter lies along +x on the cross's side branch, taken to be the 3/8 in.
    one. #363's integration moved the pump about 270 mm nearer, and the drawn bellows is Kurt J. Lesker's
    MH-QF-B80 (80 in., parts.csv E3), since no floor spot is within a stock 24-48 in. one.
  - *The argon supply is drawn from its makers' parts (#363, child 3).* The cylinders stand in a Justrite 35306
    stand, and their Sherwood GSV58061 valves fit under the 152 mm cap. FT-1's left-hand Harris 9103310 header sits
    on its 9103308 bracket, and McMaster's 7915A3 hose and adapters run from the 25GX to the RMC-104. In FT-0 and
    FT-1V, the 78595A5's own 10 ft hose runs to a 7919A26. The pigtails pass 30 mm to one side of each cylinder's
    CGA 580 nut, so a wrench swings on it. The 25GX's outlet points the way its photo shows, 70° from straight
    down and away from the inlet, and the 7915A3 runs straight out of it before turning down. Grades are in
    [`vendor/gas-vacuum/FIDELITY.md`](vendor/gas-vacuum/FIDELITY.md); the before-and-after clip is
    [unlisted on YouTube](https://youtu.be/yNWmoD8BWao) (it replaces `7uw-TsY7bZE`, made before the outlet was
    angled).
- **Grades:** [`out/grades.md`](out/grades.md) lists every part the six `FIDELITY.md` files still grade C or D (16
  rows whose worst grade is C, 2 whose worst is D, of 217, after #364's integration), with the reason and what would
  raise each. What to measure when parts arrive is one list in the fast-track README
  ([§3.10a](../README.md#310a-measure-on-arrival-364)).

- **Checks after #364's integration** (2026-12-12, model hash `c0b997bfa4a2`, [`out/checks.md`](out/checks.md)): 0
  clashes and 0 beam hits in all eight builds (S1 142 parts, S2 229, FT-0 438, FT-1 with the T3 bed 526, the Ø40 519,
  the Ø25 521, the Thorlabs piston 520, FT-1V 548; 38-176 designed contacts). Gas and vacuum: 18, 22, 20, 20 and 17
  routes in FT-0, FT-1 (T3, Ø40, Ø25) and FT-1V, none failing; 0 nuts, backups or hand-turned fittings blocked; 2-4
  nuts a build stubby only; union 2's inside nut (FT-1, every bed) takes the 7/8 in. crowfoot. The fiber runs
  1,869 mm (1,884 in FT-1V) with 3 bends at R 145: past the 100 mm unstressed minimum, under the 200 mm stressed one,
  as before (it is laid slack).
  The tail re-ran in parts afterwards (merged at 07:20 UTC; `checks.json`'s `tail_parts` lists them). The door still
  swings free to 25° (the lens collar at 26°). Each bed's plate and rod lift 104 mm clear, and each block still comes
  out only with the cover-slide holder off: the T3's collector meets the holder 172 mm up, the Ø40's and Ø25's meet
  the cover slide at 200 mm. FT-1V's recoater sweep has 0 clashes over 13 positions; its 0.0 mm gap is the vibration
  motor's cable at feedthrough 1's plug, which it is wired to. The apertures' need radii moved by at most 0.27 mm, and
  each build's limiting scan field is unchanged (Ø120.3 on T3, Ø106 on the Ø40, Ø49.0 in the cube, Ø62.1 into S2's
  dump, over the pivot range). Tube removal and the camera, travel, gas, purge and heat tables match the previous full
  run to within 0.01. The fit table puts the head's top 4.6 mm higher than that run did: 532.7 mm above the bed in the
  cube, 531.3 in the box. Two check artifacts were fixed first. The patches' thermocouple sockets and extension
  cables, counted as fixed parts, had stopped the door at 0°. The T3 cartridges' leads, moved as rigid parts, had met
  the argon feed tube. FT-1's, the Ø40's and the Ø25's recoater, piston, fcl and sight-line sweeps, and FT-1V's
  piston, fcl and sight-line sweeps, are still the previous full run's. `ft_electrical.py check` re-ran too
  ([`out/electrical.md`](out/electrical.md)): in all six builds every plug has 30 mm to pull it, the head's ±15 V plug
  included, with 0 cable issues.

## The enclosure, frame and gantry from their makers' files (#350, 2026-12-10)

The box, the cube, the T-slot frame, the two interlocks and the fan are now drawn from their makers' STEP files
and drawings, in every state. Before this, they were envelopes. The parts live in
[`vendor/enclosure-frame/`](vendor/enclosure-frame/README.md), and [`FIDELITY.md`](vendor/enclosure-frame/FIDELITY.md)
grades each one by its source:

- **A, the vendor's STEP, checked against it:**
  - Ideal Vacuum's frame P107540, plate P108171, hinge P106868, quick knob P107936 and KF-25 U-clamp P108102;
  - Saginaw's SCE-16EL1208SSLP, with its collar, door pan, poured bead, latch, concealed hinges and studs.
- **B, the maker's drawing:**
  - 80/20's 30-3030 and 45-4545 sections, the 30-4302 bracket, the 14014 pivot, the 30-2565 45° support and their
    T-nuts;
  - Omron's D4NS-2CF switch and D4DS-K1 key;
  - the enclosure fan, now a Noctua NF-F12 industrialPPC-24V-2000 SP IP67 PWM (`parts.csv` E7), drawn from
    Noctua's spec page.

What the real parts changed:

- **The box's lid is 15.7 mm higher.** The opening is a formed collar under a poured bead, so the door's inner face is
  226.5 mm off the floor, not 210.8. The lid and the window stack on it sit at z 163.8 / 165.7 mm in FT-0 and FT-1
  (148.1 / 150.0 before). The lens is where it was, so the window is 15.7 mm closer to it.
- **The lid turns about the hinges' L-pins** (y 188.0, z 154.6), not about its back top edge. It swings **21°** in
  FT-1 before the layer camera meets the head's input-mirror block (24° before), and 25° in S2. `P["door_open_deg"]`
  is now 21. (Issue 493: on the merged model, with the mirror block fitted to listing photos, the camera clears it
  and the lid swings free to 25° in FT-1 too, camera on or unclipped. `P["door_open_deg"]` stays 21, the angle the
  bed swap, the renders and the robot study open it to; `P["door_free_deg"]` holds the 25.)
- **Saginaw's one latch would sit under the window stack.** It is 88 mm off the box's centre line, which on this
  layout is 44 mm from the window's centre, inside the door's window bore. Two of the same latch now sit at the door's
  front corners, ±120 mm along the latch edge, each in a cutout we make.
- **The panel studs are 3/8-16 collar studs**, 28.6 mm tall with a Ø15.87 collar whose top is 12.7 mm up, not #10
  studs flush in the deck. The two back studs sit under the X-LSM150B's ends, so they are cut off flush. The deck
  clears the front two (Ø18, no longer the fab deck's #10 counterbores) and is held by two clamp cups and nuts.
- **The cube's plates are a 7.62 mm flange plus a 7.62 mm boss**, so FT-1V's floor is 13.3 mm above the box's, not
  21.0. FT-1V's whole stack, the head and the cross-beams sit 7.7 mm lower.
- **The box's deck does not pass the door's opening flat.** The collar's inside is 342.9 × 241.3 mm, and the deck is
  306 × 245, so it is 3.7 mm too wide. The bare deck goes in tilted 15° (1 mm a side), and the stage, well
  block and nozzle are fitted on it inside. A 237 mm deck would pass flat, but the cassette on it still spans 239.1 mm
  across (the argon feed tube to the X-LSM150B's far side), so it could not go in built either.
- **The cube's face opening is 256.54 mm square with R11.43 corners**, from Ideal Vacuum's STEP. This settles the
  question in [Will the cassette fit](#will-the-cassette-fit-through-the-cubes-face): the 245 mm deck clears it by
  5.8 mm a side, and `ft_cassette.py` passes the cassette through it.
- **The cube's door hinges on its left edge.** Two P106868 hinges sit there, because a bottom hinge's leaf would sit
  on the front rail. It swings a full 120°, and its interlock key is out of its head at 5°. Four P107936 knobs hold
  it, in the plate's own holes, so the door has no screws.
- **The cube's top plate (MK-13) is ours.** P108171's grips and finger pockets lie under the window ring, so MK-13 is
  machined to P108171's outline without them.
- **The frame:**
  - the profiles have 80/20's real sections;
  - the posts stand at the rails' ends, so their 26 30-4302 brackets go on the inner faces only. A leg on a 45 mm
    post takes a 45-series T-nut (13129) and an M6 × 16;
  - the posts are 20 mm taller than before, so the cross-beams' top brackets have 30 mm of post above FT-1V's beam;
  - the side diagonals and the back knee braces sit on 80/20 14014 pivots, cut square. Each pivot takes 68 mm of a
    diagonal and 54 mm of a knee brace;
  - the front knee braces are too short for two pivots, so they are 80/20's 45° support 30-2565, screwed square into
    the post and the beam at each end. Its 160 mm long edge reaches 91.9 mm each way from the corner (80 before),
    and at the beam it stops just short of the collimator;
  - our 3/8 in. L feet hold the front posts;
  - the box is screwed to its support rails through its back's four mounting holes;
  - the fan hangs on a 3 mm strip on the back left post, its two back corner holes on the post's slot line. In FT-1
    it blows on the box's left wall; in FT-1V it blows on the cube's left plate, not its back.

  `fab/out/bought.csv` and `parts.csv` E4 count these parts: $826 at 80/20's list prices before screws and freight.

The checks on the real parts (`out/checks.md`, [`out/ef-checks.md`](out/ef-checks.md)):

- **Interference:** 0 clashes in every state, on the final model:

  | State | S1 | S2 | FT-0 | FT-1 | FT-1V | FT-1, Thorlabs piston | FT-1, Ø40 bed | FT-1, Ø25 bed |
  |---|---|---|---|---|---|---|---|---|
  | Parts | 38 | 70 | 105 | 134 | 127 | 133 | 126 | 128 |

  No part is in the scanned beam's envelope, and the recoater's sweep is clear. The first full run on these parts
  caught FT-1V's fan 880 mm³ into the pump's KF-25 hose; the fan now hangs 30 mm higher.
- **Box lid:** free to 21° in FT-1 on its L-pins, until the layer camera meets the head's input-mirror block as then
  drawn (by eye; on the merged model the camera clears it and the lid reaches 25°, issue 493). Its front edge is then
  105.9 mm up. With the camera unclipped it reaches 25°, until the door's camera port meets the
  lens collar; in S2 it also reaches 25°. With the lid at 21°, FT-0's front gap is 110 mm high (the lid's front edge
  at z 249 mm, over the rim at 139), not 125, and 46 % of the straight lines into it get in clear (0.52 before).
- **Cube door:** it swings a full 120° on its two P106868 hinges, and its interlock key is out of its head at 5°.
- **Tool access** ([`out/ef-checks.md`](out/ef-checks.md), the tools' envelopes estimated):
  - the cube's plate screws: 43 of 80 with a 200 mm straight driver, 69 with an L-key;
  - the KF-25 clamp screws: 22 of 30 straight, all 30 with an L-key;
  - the door's four quick knobs: a hand fits round each;
  - the box's two latches: not from straight above with a 250 mm screwdriver. The head is in the way, and over the
    left latch the handle meets the layer camera 43 mm up, so they need a short driver or key.
- **Fit:** the box's deck is 3.7 mm too wide to pass the door's 241.3 mm collar flat; bare, it passes tilted 15°.
  The cassette passes the cube's 256.54 mm opening ([`out/cassette.md`](out/cassette.md)).
- **Head service:** the routes come out as before ([`out/head-service.md`](out/head-service.md)).
- **Window and apertures:** on the real box and lid the box's window sits 167.7 mm over the bed (152.0 on the
  envelope), so the beam there is 3.3 mm across and 4.7 kW/cm² at 400 W (2.99 mm and 5.7 before); the cube's window
  is 244.1 mm up (251.8). FT-1's apertures gained margin round the scanned beam: the door bore 10.2 mm (8.4), the
  inner clamp ring 7.7 (5.5), and the window flange's lower face 7.9 (5.2).
- **Bed swap:** every plate lifts out clear, and every well block comes out with the cover-slide holder off the lid.
  With the holder on, T3's exhaust collector hits the holder 172 mm along its path (194 before), and the Ø40 and Ø25
  collectors now touch the cover slide at the top of theirs (200 mm), so the holder comes off for every bed, not only
  for T3 as round 3 found. The check now starts each block's rise 5 mm behind the real door opening's collar, which
  is 7.8 mm further back than the old envelope's lip; with the old lip the blocks' nozzles caught under the collar.
  On the T3 block the exhaust collector's port stubs sit inside the exhaust lines' SS-810-6-6 reducing unions, so the
  unions come off the stubs before the block rises (the full run of 2026-12-11 counted 49 contacts from the first step
  with them on; `ft_checks.py swaps` re-runs the bed swap and the tube removal with them off: 0 with the holder off).
- **Tube removal:** each half-shell of the beam tube's center section slides clear of its own width plus 5 mm. In
  FT-1 the −x half (47.6 mm wide) slides 54 mm before it meets the camera port ring (MK-19b); the +x half and both
  of FT-1V's slide the full 60 mm.
- **g4b and g4 on these parts:** see [g4b and g4](#g4b-and-g4-bracing-the-portals-round-3-not-the-default). Their
  diagonals meet the lid interlock, the fan and the cube's door knobs.

Not settled here:

- the box's deck through the door (above): whether to narrow it and move the stage, so the cassette goes in built;
- the beam tube's own D4NS-2CF (optics) is still an envelope;
- the fab's deck piece (`fab/parts.py`, MK-01) still has the #10 studs' counterbores;
- the FEA has not been re-run: not on the 7.7 mm lower FT-1V stack, the real sections, the 20 mm taller posts, or the
  braces' pivots. Before it is, `analysis/fea/ft_struct.py` and `ft_joints.py` need one change. They take
  ft_model's brace solids and push each end 20 mm into the posts, but the pivoted braces now stop 68.1 mm
  (diagonals) and 54.3 mm (back knee braces) short of the faces. So each end has to reach through its pivot, or the
  pivots have to be modelled;
- the machines' STEP files (`out/*.step`) and the whole-machine renders (`../img/cad-*.png`) are not regenerated.
  The six subsystem reconstructions all change them, so regenerate them once they are merged.

| Before (PR #294) and after | |
|---|---|
| ![box](vendor/enclosure-frame/img/before-after-box.png) | ![box hardware](vendor/enclosure-frame/img/before-after-box-hardware.png) |
| ![cube](vendor/enclosure-frame/img/before-after-cube.png) | ![cube door](vendor/enclosure-frame/img/before-after-cube-door.png) |
| ![frame](vendor/enclosure-frame/img/before-after-frame.png) | ![T-slot sections](vendor/enclosure-frame/img/before-after-tslot.png) |
| ![post base](vendor/enclosure-frame/img/before-after-frame-post-base.png) | ![back knee brace](vendor/enclosure-frame/img/before-after-frame-knee.png) |
| ![front knee brace](vendor/enclosure-frame/img/before-after-frame-front-knee.png) | ![fan](vendor/enclosure-frame/img/before-after-fan.png) |
| ![interlock](vendor/enclosure-frame/img/before-after-interlock.png) | |

## FT-1T3 (2026-12-09): three tensile bars a build on FT-1

Sterling chose three sub-size ASTM E8 flat bars a build ([PR 339](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/339)'s
`tensile-bars.md`, §5.3, §5.4 and §10). This round draws that bed, "FT-1T3", as FT-1's default, keeps the Ø40 as a
hand swap, adds a Ø25 sleeve for small loads, and re-runs every check. `build("FT-1")` draws the T3 bed;
`build("FT-1", bed="d40")` and `bed="d25"` draw the swaps. FT-0 and FT-1V are always Ø40. The parameters are in `T3`,
`D25`, `RC150` and `P["win_t3"]`, and the made parts are MK-24 to MK-30 in `MADE`.

![FT-1's bed: FT-1T3](../img/cad-ft-1-bed-t3.png)

| | FT-1T3 (FT-1's default) | Round 3 (Ø40) |
|---|---|---|
| **Plate** | 112 × 51 mm R4.9 × 6 mm 6061 substrate (MK-26) on a 112 × 51 × 24 mm heater plate (MK-25), centered 8.5 mm behind the rod; three 104 × 13 mm bar blanks, 11 mm tall | Ø39.8 × 6 mm disc on a Ø39.8 × 24 mm heater plate |
| **Hold-down** | two Ø4 dowels and four M3 screws **from below**: the bars cover the top | three M2 countersunk from the top |
| **Heaters** | 4 × 50 W in the plate, 4 × 50 W in the block, two from each end face | 2 + 4 |
| **Well block** | 136 × 91 × 40 mm 6061 (MK-24; 132 as first drawn, lengthened so the collector's and nozzle's screws have land), 112.2 × 51.2 mm R5 bore by wire EDM, overflow slot 2 mm past the plate's +x end over its own cup (MK-30, 10.4 × 61, in an 11 × 62 cut-out in the deck) | 80 × 80 × 40 mm, Ø40.00 bore |
| **Rod** | stays on the Ø40's center (PR 339 §10.6), so it sits 8.5 mm in front of the T3 plate's center; the bore guides the plate | |
| **Recoater** | Zaber X-LSM150B-E03 (152.4 mm), mid-travel at x 6.25, y 106; the hopper parks at x −64 (dose) and 76.5 (lasing), 140.5 mm of the travel, 6 mm spare each end | X-LSM100B (101.6 mm) |
| **Hopper** | 30 × 57 × 95 mm hollow V, ~125 cm³ for the 164 g smallest load (~122 cm³), 57 mm cord blade, its clamp up the hopper's wall to z 42 (MK-28) | ~30 cm³, 46 mm blade |
| **Gas** | slot nozzle 120 × 4 mm with a plenum fed at its center and 30 × Ø1.5 distributor holes, a 10 × 10 plenum milled from below and fed at z 8, a Ø4 deflector pin in the plenum on the feed's axis (MK-27f), and three 100 mesh 304 screens across the slot channel 4 mm after the web (MK-27e), the CFD's fix for the streaky sheet the first drawing made ([`analysis/out/cfd/ft1t3.md`](../analysis/out/cfd/ft1t3.md)); collector 125 × 6 mm with a 25 × Ø3 baffle, a rear manifold and two Ø9.5 end ports at z 8.5 (MK-27). Both are 6061 bodies split at z 2 on 2 mm PEEK base plates, which close their channels from below and are the insulating spacers the thermal FE asks for; ½ in. branches to a tee at x 88, then a ¾ in. main to a new ¾ in. bulkhead; 86 L/min | 45 × 4 mm slot, one hose |
| **Window** | Edmund #29-606 (Ø100 × 5 mm fused silica, broadband NIR II) in a Ø120 ring, the stack held by 8 × M3 flat heads at r 55; the flange bored Ø90 about the window's center; a Ø120 cover-slide holder with a Ø92 opening for a Ø101.6 × 1.0 mm slide, 3 mm behind the window's center; the collar under the tube bored Ø80; beam tube Ø95 × Ø88, 3.5 mm behind it. The thinner glass moves the focus 1.86 mm; the head is set for 1.89 (`P["glass_head_box"]`, the 1.1 mm slide first drawn), so the lens's working distance in the box is 298.1 mm and the head sits 1.4 mm lower | Ø50.8 × 9.53 mm V-coat, Ø44 holder |
| **Deck** | 306 × 245 × 10 mm on the box's four panel studs (298 as first drawn; the fab's 306 keeps the studs' counterbores whole), nuts in counterbores, to carry the 290 mm stage and its controller (MK-23's clamps dropped) | 245 × 245 mm on MK-23 clamps |
| **Camera** | port at (−95, −50); an 8 mm lens over the T3 plate: 160 × 120 mm field, 39.5 µm/px across, tilt 36.6°, Scheimpflug wedge 1.7°; the 16 mm lens stays for the Ø40 and Ø25 | 16 mm lens |
| **Swaps** | **Ø40:** its own block, plate and rod, nozzle and collector (MK-11), cup (MK-16) and 46 mm hopper (MK-08). **Ø25:** a sleeve in the Ø40 well, flanged under the block (MK-29: a Ø60 flange with 3 × M3 at r 26 and a flat at x 19.75), a Ø24.8 plate with one cartridge, and a 30 mm insert in the Ø40 hopper's outlet, for 15 g loads | |
| **FT-1V** | unchanged. The cube is 289.6 mm inside and can't take the 290 mm stage, so it keeps the X-LSM100B on its own 245 mm deck and the Ø50.8 window stack | |

**The checks on FT-1T3** ([`out/checks.md`](out/checks.md)):

- **Interference and the beam:** 0 clashes and 0 beam hits in all eight runs (S1, S2, FT-0, FT-1 with each of its
  three beds, FT-1 with the Thorlabs piston, FT-1V).
- **Apertures over the three blanks** (the beam's envelope, counted to twice its 1/e² radius with the glass at t/n as
  the optics check counts it, at the CAD's pivot and over the pivot's 296–439 mm range): the window's clear aperture
  needs Ø75.0 of its Ø90 (7.5 mm a side to spare, 4.6 over the range). The tightest is the window flange's Ø88 bore
  about the beam tube's center, 5.2 mm (2.1 over the range), then the inner clamp ring (2.7 over the range) and the
  cover-slide holder's Ø92 (2.8). The tube's lower spigot, now Ø88, has 3.5.
- **Recoater and piston:** the T3 hopper over the X-LSM150B's whole travel and the plate over its stroke: no contact
  (exact booleans and python-fcl). The first run found the Ø40's arm touching the Ø40 block's leads at the stage's
  left travel end (x −70), past the Ø40's −31 park but where a homing move could go; the leads now run along x −95
  (`P["lead_x"]`), 2.1 mm clear.
- **Opening the box:** the door swings free to 26° with the camera on it or unclipped (#348, about an estimated axis:
  the latch then meets the lens collar; the camera had met the old mirror-block envelope at 26°. On the hinges' L-pins
  and the merged model it is 25°, the door's camera port meeting the collar at 26°: issue 493); the beam tube's
  half-shells slide out with no contact.
- **Swapping the bed by hand** (new, `bed_swap()`): each plate-and-rod lifts 104 mm straight out of its bore with no
  contact. The T3 block, with its nozzle and collector, comes out (60 mm up, forward to the rim's lip, then up past the
  rim) **only with the cover-slide holder off the door**: with it on, the collector hits the holder 176 mm up. The
  Ø40 and Ø25 blocks come out with the holder on.
- **The layer camera** sees all three blanks with the hopper at its lasing park; the −x raking light reaches all of
  them, the −y one 67 %.
- **Fit:** the 306 mm deck leaves 48 mm to the box's walls along x and 28 mm along y; the X-LSM150B's base sits 8 mm
  inside the deck at each end. At 400 W the beam is 3.0 mm across at the window, 5.7 kW/cm².
- **Gas volume:** 23.6 L in the box with FT-1T3's parts (24.1 L in FT-0).

**What the checks changed:** the first FT-1T3 interference run found four clashes, all fixed: counterbores under the
deck for the studs' bases; the window ring cut from Ø140 to Ø120 to clear the door's latch; the tee moved to x 88,
clear of the collector's boss; a flat on the Ø25 sleeve's flange, clear of the Ø40's overflow cup. Then the Ø40's
leads above.

**The as-made pass** (after `fab/` drew the pieces): the CAD took the fab's changes (306 mm deck, the collector's
ports on flat-sided tabs at z 8.5, the Ø25's Ø60 flange with its screws at r 26 and a flat at x 19.75, MK-30 at
10.4 × 61 in an 11 × 62 cut-out, Ø80 collar bores, a Ø120 cover-slide holder, M3 flat heads at r 55, MK-27 split at
z 2 onto 2 mm PEEK base plates, the 10 × 10 plenum, the cord clamp up the hopper's wall) and lengthened the block
to 136 mm so the nozzle's and collector's screws have land. It found three problems of its own, all fixed:

- the window flange (bored Ø90 about the window's center) left its Ø87 spigot hanging over the bore for 227° and
  a 1.0 mm crescent at +y open past the tube's outside, a light path out of the beam enclosure (found by `fab/`). It
  is now bored Ø88 about the tube's center with a Ø91 × Ø88 spigot in a Ø92 × 3.5 counterbore in the half-shells.
  This also lifts the worst beam margin from 1.0 mm (the old spigot's foot) to 2.1;
- the nozzle's and collector's cuts, made as one compound of overlapping tools, left faces inside the solid (found by
  the CFD worker); they are now cut one at a time;
- the bed swap left the new deflector pin and screen pack behind as fixed parts; they now lift with the block.

**What FT-1T3 asks of the person running it:**

- **Every build's bars come out with the plate-and-rod.** The substrate's screws are under the heater plate, so
  unloading a build is step 4 of the FT-1 → FT-1V sequence below: unplug the pigtail at the rod-end block, loosen the
  clamp, and lift the plate and rod 104 mm out of the bore (the check above), then unscrew the substrate on the
  bench. The well block doesn't depend on this, so it can be cut now; a top-screwed substrate would need room the
  three 104 mm blanks don't leave on a 112 mm plate.
- **Take the cover-slide holder off before lifting the T3 block out.** The Ø40 and Ø25 swaps don't need it.
- **Lay the screen pack (MK-27e) into the nozzle's roof groove with the body upside down, then fit the PEEK base
  plate,** which closes the pack's other groove. The pack must fill the channel's height: a 0.2 mm gap over it would
  pass about a fifth of the flow (CFD).
- **Home the X-LSM150B at either end:** both beds' arms now clear everything over the full travel.


## Short answer

- **Still one machine in five states, and nothing wasted.** The parts that drop out along the way are FT-0's rod
  collar and spreader bar, the box's rod and long beam-tube section (the cube takes a 21 mm longer rod and a short
  section), and the box itself when the cube arrives; it then becomes the spreadability rig.
- **Drawing the bought parts from the makers' files changed the cassette.** Zaber's STEP shows the X-LSQ075B recoater
  is 285.85 mm long, not ~241 mm, so it fits neither the deck nor the cube with room to load it. The **X-LSM100B-E03**
  (239.2 mm, 101.6 mm travel) replaces it, and the deck shrinks to **245 x 245 mm**. The hopper needs 66.6 mm of
  travel between its parks and has 101.6 mm.
- **The optics moved.** The lens axis is 30 mm in front of the plate centre (no specular return into the fibre), the
  head is SCANLAB's 206.9 x 140 x 180 mm housing hung by its entrance face, and the LINOS lens's datasheet puts its
  bottom 299.5 mm above the bed. The head's top is 528.1 mm above the bed.
- **The checks are clean in all five states and with the Thorlabs stage, on the g3 gantry:** no clashes and nothing
  in the scanned-beam envelope (29, 53, 88, 106, 108 and 105 parts); the hopper over its full 101.6 mm and the plate
  over its 20 mm stroke without contact (exact booleans and a python-fcl mesh sweep). The nearest parts to the beam
  are the cord clamp at the hopper's park (3.5 mm) and the cover-slide holder (5.6 mm); the tightest apertures keep
  6.2 mm round the beam. g3 changed none of these numbers: its new members sit above and beside the head, outside
  the enclosure and the beam.
- **The box opens now, but only to 25 degrees.** The beam tube's centre section is two half-shells that slide off
  sideways (no contact over 60 mm). The door then swings 25 degrees on the hinges' L-pins, with the layer camera on it
  or unclipped, before the door's camera port meets the lens collar at 26 (issue 493; round 3 had 24 / 26 about an
  estimated axis, #350 21 / 25), which lifts its front edge 124.8 mm: a tight opening for hand-spreading and plate
  changes.
- **The gantry is g3, the frame the structural FEA passed** (`P["gantry"] = "four_post_braced_front_g3"`, the
  default since round 3): 45 mm posts, front and back cross-beams carrying the head's flange plate (MK-09), a diagonal
  per side, knee braces at the back and the front, a top flange on both beams with three gussets under the head, and a
  **10 mm support plate on the head's far (+x) face from both cross-beams**, with angle brackets. The FEA gives
  62.0 / 100.6 / 179.4 Hz, over its 60 Hz minimum (50.0 Hz without the far-side plate, 43.1 Hz without the front
  braces and the flange). Its two new parts go in at S1 with the rest of the frame; the ±15 V supply moves behind the
  back post. Everything in this folder is now on g3 ([close-up](../img/cad-gantry-g3.png)).
- **The scan head still comes off for service on g3,** but not by lifting the head alone: its input turret passes
  through MK-09, so either MK-09 lifts off with the head on it (after the collimator comes off, or it catches under
  the front cross-beam), or the far-side plate and the mirror block come off and the head slides 46 mm toward +x
  before it lifts. Details in [the head section](#taking-the-scan-head-off-on-g3).
- **Bracing the portals (round 3, not the default) works in the box but not with the cube.** With bolted joints the
  FEA puts g3 at 47-57 Hz. g4b adds a lower front diagonal and a back diagonal (70.7 Hz feet fixed, 62.0 Hz on foot
  plates). It draws clean in FT-0, FT-1, S1 and S2, and leaves the box lid's front gap and swing as on g3. g4 adds
  an upper front diagonal as well (72.8 / 64.4 Hz); it cuts the clear height at the plate's x from 91-120 mm to
  50-70 mm. In FT-1V the back diagonal runs through the cube, and the front diagonal stops the cube's door at
  8 degrees. Details in [g4b and g4](#g4b-and-g4-bracing-the-portals-round-3-not-the-default).
- **Gas volume from the model:** FT-0 24.2 L, FT-1 24.0 L, FT-1V 22.6 L (Ideal Vacuum gives the empty cube 22.6 L).
- **Monitoring (MON1-MON9)** is drawn: a Raspberry Pi HQ layer camera through its own window port (17.8 µm per pixel
  across the plate in the box), two raking LED lights through wall ports, a coaxial photodiode behind the head's input
  mirror, an acoustic-emission sensor on the rod-end block, thermocouples, and a digitizer on the laser's sync.
- **The cube's face opening is 256.54 mm square with R11.43 corners** (#350, from Ideal Vacuum's STEP of frame
  P107540; see [the enclosure and frame section](#the-enclosure-frame-and-gantry-from-their-makers-files-350-2026-12-10)).
  Before that it was unverified (Ideal Vacuum's site blocked us), but round 3 pinned down what it
  must be. The cassette is 245 x 245 mm and 107.7 mm tall, and in the billet frame (one through-pocket per face, as
  drawn) its deck lies in the bottom face's pocket, which is as big as the face opening: so the opening must be
  **square, at least 245 mm plus clearance
  (247 mm with 1 mm a side) with sharp corners, and 245 + 0.586 r with corner radius r** (252.4 mm at r = 1/2 in.,
  259.9 mm at 1 in.; python-fcl insertion through a parametric opening). Tilting or rolling the cassette lets it
  through a 196-207 mm face but not onto the floor, so it doesn't help in this cube, and round 2's fallback (the bare
  deck edge-on through 180.3 mm, the cassette built inside) doesn't work either. At the live-reads worker's estimate
  (250-260 mm, most likely ~255 mm; an estimate until Ideal Vacuum's drawing) the deck goes in flat, at 255 mm with
  corner radii up to 17 mm; **rounding MK-01's corners to R 30 covers 250-260 mm at any radius up to 1 in.** At 243 mm
  (another reading of the brochure) it doesn't fit, but a deck cut to 240.2 x 197.3 mm does; under about 241 mm the
  X-LSM100B itself doesn't fit, and Kurt J. Lesker's BX1212S, with a full-face door, is the documented alternative.

## What round 2 changed, and why

Round 1 drew most bought parts as estimated envelopes. Round 2 draws the ones that decide fit from the makers' own
files, in our code (`ft_vendor.py`; no vendor geometry is copied or committed; URLs and sha256 in
[`vendor-cad-manifest.csv`](vendor-cad-manifest.csv)), and takes the other workers' findings.

| Item | Round 1 | Round 2 | Source |
|---|---|---|---|
| Recoater stage | Zaber X-LSQ075B-E01, ~241 mm long (estimate) | **Zaber X-LSM100B-E03**: 239.2 x 84.8 x 21.0 mm with its controller, 101.6 mm travel (parts.csv M1c) | X-LSM100A-E03 STEP (same body; Zaber offers no STEP of the B), datasheet |
| Why | | the X-LSQ075B measures **285.85 mm**: it fits neither the deck nor the cube's 289.6 mm inside with room to load it; the X-LSQ150B is 360.9 mm | Zaber STEPs |
| Deck cassette | 250 x 250 mm | **245 x 245 mm**: the X-LSM100B spans x -148.8 to 90.4 on a deck from -150.5 to 94.5 (1.7 and 4.1 mm spare); the cube's face opening must be >= 247 mm (round 3: 245 mm plus clearance with sharp corners, 245 + 0.586 r with corner radius r, because the deck lies in the bottom face's pocket) | this model |
| Piston stage | X-VSR20A, 120 x 80 mm footprint (estimate) | X-VSR20A-E01 **88 x 101 x 73 mm** retracted, 64 x 64 platform, M6 grid; drive housing turned to +y | Zaber STEP |
| PCard piston stage | not modelled | **Thorlabs MTS50/M-Z8 on end** beside the rod, an L-arm to the same rod-end block, a tower plate on the bracket plate: `build(..., piston="thorlabs")` | Thorlabs STEP |
| Box | "SCE-16128CHNFSS class" (not a real part) | **Saginaw SCE-16EL1208SSLP**: 16 x 12 x 8 in., 0.075 in. 304, door 15.50 x 11.63 in., usable depth 8.30 in., quarter-turn latch, concealed hinges, poured gasket, four panel studs that now hold the deck (MK-23) | Saginaw drawing (#350: Saginaw's STEP, `vendor/enclosure-frame/`) |
| Scan head | 160 x 140 x 115 mm on a plate (estimate) | hurrySCAN 20/30 housing **206.9 x 140 x 180 mm, 5.8 kg**, hung by its beam-entrance face from a flange plate (MK-09) on the gantry's two cross-beams; the unit's input turret and 45 deg mirror block drawn by eye from the listing photos | SCANLAB brochure drawing (the 25 sharing it is an assumption); seller's photos |
| f-theta lens | Ø110 x 66 mm, working distance 300 mm (estimates) | LINOS 4401-288-000-20: **Ø118 body, Ø119.8 ring, 69.2 mm long, WD 296.2 mm, FFL 344.8 mm**; with the window and cover slide in the beam the focus moves 3.3 mm, so the lens bottom is 299.5 mm and its flange 348.1 mm above the bed; the head's top 528.1 mm above the bed | LINOS datasheet; process worker |
| Lens axis | over the plate centre | **at (0, -30)**: on axis the plate's specular reflection would put ~342 W back into the fibre core, 30 mm off none. The window stack is centred at y -11 (box) and -21 (cube), the beam tube at y -17 / -24, the cover-slide holder opened from Ø40 to Ø44 | process worker (`../process/`) |
| Cover slide | under the window / the cube's top plate | **130 mm above the bed in both enclosures**; in the cube on a drop tube from the top plate (a sooted slide defocuses 2.3 mm there against 9.4 mm at 221 mm) | process worker |
| Heaters | 1/4 x 1 in. cartridges, length unverified (McMaster login wall) | **Ø6 x 20 mm, 24 V 50 W cartridges** (LulzBot KT-CP0013 class, H1): 2 in the plate in Ø6.1 x 21 mm holes, 4 in the well block from its -x face. The heater plate drops from 28 to **24 mm** | lead |
| Beam tube | one tube with a floor ring in the lens collar: captive once the lid is shut (video worker) | collar clamped on the lens, and a **centre section split in two half-shells** (2 toggle clamps) located by Ø50 spigots *inside* both its ends: each half slides off sideways, then the door opens | this model; checks below |
| Window-stack screws | not drawn | 6 x M4 x 12 flat heads, countersunk flush, so the half-shells slide over them | this model |
| Rod's lower end | open question | a **potted plug** (vacuum epoxy, 15 mm) in the hollow rod; the 6-wire pigtail leaves into a pocket in the **rod-end block** (MK-15: rod clamp, M4 screw, the AE sensor's face) and plugs into a 6-way terminal block on it | this model |
| FT-0 layer spreading | 70 mm film applicator (knobs to ±41 mm) | **48 mm spreader bar** (48 x 12 x 30 mm, ground edge), parked at +x out of the raking light: the slot nozzle and exhaust collector leave 54 mm on the block top (video worker) | this model |
| Gantry | two 30 mm uprights and a cross-beam at the back, the head cantilevered (13 Hz, structural FEA) | **four 45 mm posts, front and back cross-beams, a diagonal per side, knee braces at the back and the front**; the head's flange plate spans both cross-beams, with a 60 mm top flange bolted on both and three gussets (`P["gantry"] = "four_post_braced_front"`). **Round 3: g3 is the default** (`"four_post_braced_front_g3"`): the gussets under the head and a 10 mm support plate on the head's far face from both cross-beams, with angle brackets | structural FEA 4c and its addendum (43.1 / 59.7 / 67.2 Hz without the front braces and the flange; 50.0 Hz braced; **62.0 / 100.6 / 179.4 Hz on g3**) |
| Monitoring | none | MON1-MON9 (below) | PR 266/281 `monitoring.md`, adapted |
| Cables and fasteners | not drawn | recoater M8 to a back-wall gland (box) or a KF-25 feedthrough (cube); X-VSR20A M8; well-block leads; heater and TC cable; gland screws M5 x 25 with bonded seals, inside the gland's face seal at (±12.5, ±12.5) and into M5 taps in the deck (fab worker); deck clamps on the panel studs (box), M6 deck screws into the bottom plate (cube); bracket-plate screws into T-nuts | this model |

### The bought parts against the makers' files (`ft_vendor.py verify`, `out/vendor-verify.json`)

Our shapes are outer envelopes with the mounting features (holes, faces, connectors) at the measured places, so they
are fuller than the vendors' hollow bodies; the extents are what decides fit.

| Part | Maker's file | Extents, ours (mm) | Extents, maker's (mm) | Volume, ours vs maker's |
|---|---|---|---|---:|
| Zaber X-VSR20A-E01 | STEP | 73.0 x 88.0 x 101.0 | 73.0 x 88.0 x 101.0 | +13.9 % |
| Zaber X-LSM100A-E03 (the B's body) | STEP | 21.0 x 84.81 x 239.2 | 21.0 x 84.81 x 239.2 | +4.8 % |
| Thorlabs MTS50/M-Z8 | STEP | 22.0 x 43.0 x 163.45 | 22.0 x 43.0 x 163.45 | +7.5 % |
| Zaber X-LSQ075B-E01 (rejected) | STEP | 43.1 x 65.0 x 285.85 | 43.1 x 65.0 x 285.85 | envelope only |
| Zaber X-LSQ150B-E01 (rejected) | STEP | 43.1 x 65.0 x 360.9 | 43.1 x 65.0 x 360.85 | envelope only |
| SCANLAB hurrySCAN 20/30 housing | drawing | 140 x 180 x 206.9 | 140 x 180 x 206.9 | no STEP |
| LINOS 4401-288-000-20 | drawing | 69.1 x 119.8 x 119.8 | 69.2 x 119.8 x 119.8 | no STEP |
| Saginaw SCE-16EL1208SSLP | drawing (#350: STEP, `vendor/enclosure-frame/ef_verify.py`) | 203.2 x 304.8 x 406.4 | 203.2 x 304.8 x 406.4 | #350: ours − theirs 0.65 %, theirs − ours 0.41 % |

Not available this round: Ideal Vacuum's cube (its sites returned a Cloudflare block), McMaster parts (login wall),
the Lesker BX1212S (VacuCAD login). Those stay estimates, marked in `ft_model.P`.

## The checks (`out/checks.md`)

| State | Parts | Clashes | Designed contacts | Parts in the beam envelope |
|---|---:|---:|---:|---:|
| S1 | 29 | 0 | 6 | 0 |
| S2 | 53 | 0 | 8 | 0 |
| FT-0 | 88 | 0 | 10 | 0 |
| FT-1 | 106 | 0 | 10 | 0 |
| FT-1V | 108 | 0 | 11 | 0 |
| FT-1, Thorlabs MTS50/M-Z8 piston | 105 | 0 | 10 | 0 |

The last run (round 3, 2026-11-28) took 655 s (capped at 3 GB), on the g3 gantry. Each state has two more parts than
on round 2's braced frame (the far-side support plate and its angle brackets); every other number below is unchanged.
The far-side plate meets the head's far face and both beams' inner faces face to face, so those pairs show neither as
clashes nor as designed contacts (no shared volume).

- **Beam:** with the lens axis at (0, -30) the envelope is an oblique cone; the nearest parts are the cord clamp at
  the hopper's park (3.5 mm) and the cover-slide holder (5.6 mm). Margins round the envelope at the apertures:
  the window 7.54 mm (box) and 10.47 mm (cube), the cover-slide holder 6.17 mm, the tube's lower and upper spigots 7.4 and 11.79 mm (box), 12.11 and 14.54 mm (cube).
- **Recoater:** the hopper needs 66.6 mm of travel between its parks (-31.1 and +35.5 mm, where it clears the beam and
  its blade has passed the overflow slot); the X-LSM100B gives 101.6 mm, 14.7 mm spare at the left end and 20.3 mm at
  the right. Swept over the full travel, 13 positions with exact booleans and 41 with python-fcl: no contact; the
  closest is the carriage bracket to the stage shield's slot, 2.0 mm, at the left end.
- **Piston:** 20 mm of the X-VSR20A's 20 mm stroke (50 mm of the MTS50's); at the bottom the heater plate is 7.7 mm
  above the deck, at the top the rod-end block is 3.0 mm under the gland, and the rope wiper stays in the bore over the
  whole stroke. 21 fcl poses, no contact. Rods: 84.6 mm (box), 105.6 mm (cube). In the cube, 1 atm pushes the rod
  with 12.8 N against the stage's 100 N continuous thrust.
- **Box door:** with the tube's half-shells off, it swings free to **25 degrees**, with the layer camera on it or unclipped, until the door's camera port meets the beam-tube lens collar at 26 (its front edge then 124.8 mm up; `ft_checks.py`'s door swing on the merged model, re-run 2026-12-17 for issue 493). It turns about the hinges' L-pins (y 188.0, z 154.6), from Saginaw's STEP (#350: 21 degrees with the camera on, when it met the head's input-mirror block as then drawn, and 25 unclipped; before, 24 / 26 degrees about an estimated axis at the door's back top edge). The bed swap, the renders and the robot study open it to 21 (`P["door_open_deg"]`).
- **Beam tube removal:** FT-1: the 123.5 mm section's half-shells slide out along x, no contact over 60 mm; FT-1V: the 23.7 mm section's half-shells slide out along y, no contact over 60 mm.
- **Fit:** the deck has 78.8 and 28.0 mm to spare in the box (#350: but it is 3.7 mm too wide to pass the box door's
  241.3 mm collar flat; bare, it passes tilted 15 degrees), 11.5 mm through the cube's 256.54 mm face opening (#350,
  Ideal Vacuum's STEP; before, 21 mm through an estimated 266) (5.8 mm a side; before, 10.5, and the same on the cube's floor: the deck sits in the bottom face's pocket, see
  [below](#will-the-cassette-fit-through-the-cubes-face); round 2 gave 22.3 mm a side from the 289.6 mm plate-to-plate
  size), 29.9 mm a side in a Lesker BX1212S. The cassette stands 107.7 mm above the floor in a 289.6 mm tall cube (the
  vibration motor on the hopper's arm; round 2's 102.7 mm predates moving the motor up onto the arm). The window is 152.0 mm above the bed in the box (a 2.99 mm beam, 5.7 kW/cm² at 400 W) and
  251.8 mm in the cube (4.95 mm, 2.1 kW/cm²); the cover slide is 130 mm above the bed in both. M2 substrate screws fit
  (head edge at r = 19.0 mm on the 19.9 mm disc); M2.5 and M3 don't.
- **Gas:** FT-0 24.2 L, FT-1 24.0 L, FT-1V 22.6 L of gas. A 20 L/min flow purge of the box through G9's low diffuser
  reaches 1000 ppm in about 3.1 min (the purge CFD scaled to this volume, model; 6.4 min well mixed is the slow end;
  62-129 L of argon; issue 493 replaced the older 13-32 min); two pump-and-fill cycles to 1 mbar take the cube below
  100 ppm on paper in about 7 min with 45 L (pump speed 1 L/s through the KF-25 hose is an estimate).
- **Sight lines:** with the hopper parked at the right, where it waits while the laser runs, the camera sees all of the
  plate in FT-0, FT-1 and FT-1V, the -x light reaches all of it and the -y light 91-93 %. Parked at the left, the
  hopper shades the -x light completely and 17-22 % of the camera's view. Two round-2 changes got there: FT-0's
  spreader bar parks at +x (at -x it shaded the -x light completely), and the cube's camera port moved out to
  (-100, -50) (at (-70, -55) it saw 76 % of the plate, looking past the drop tube that hangs the cube's cover slide).
- **Two late round-2 fixes** (the vibration motor was 5 mm into the arm; the pump hose 17.7 mm into the pump's inlet,
  both found by the video worker's frame audit) are in the model, and the full runs since include them.
- **Heat (`fast_track.py`'s load):** box air 71 °C in still air, 39 °C with the fan; cube 61 °C and 36 °C. The stages
  are rated to 50 °C, so both need the fan.

## Monitoring (MON1-MON10)

Sterling asked to film what happens in the chamber at the highest resolution, frame rate and zoom that fit, and to
log as much metadata as possible. PR 266's `../../monitoring.md` (sections 9-10 on PR 281's branch) answers that for
the robot-built machine; here it is fitted to FT-0, FT-1 and FT-1V and drawn (purple in the renders). Prices are in
[`../parts.csv`](../parts.csv) (rows MON1, MON2 (both lights), MON4, MON5, MON6, MON8; the MCC 134 is in C3), read
live by the lead.

| Id | What | Suggested product | First state | In the model |
|---|---|---|---|---|
| MON1 | layer camera | Raspberry Pi HQ Camera (IMX477, 4056 x 3040, 1.55 µm); 8 mm Computar M0814-MP2 on FT-1T3, 16 mm on the Ø40 and Ø25 beds, 25 mm M2514-MP2 for FT-1V; Thorlabs FESH1000 short-pass in the port | FT-0 | on a post (MK-20a foot, TR/M post, SWC/M swivel clamp, TR30/M arm, AP25E6M) on the box door, looking through its own port block (MK-19b, issue 353: bored Ø23 along its axis, the window, cover slide and FESH1000 square to it) at the plate, 36.6 deg off vertical; on the cube's top plate at 24.1 deg; Scheimpflug wedge (MK-20c) |
| MON2 | raking light from -x, 15 deg | Thorlabs MCWHL7 mounted white LED on an SM1T2, a FESH1000 short-pass in the port (issue 353: no condenser), LEDD1B driver fired by the Pi | FT-0 | screwed into its port block (MK-21a) on the box's left wall; the cube's left plate |
| MON3 | raking light from -y, 30 deg, over the nozzle | as MON2 | FT-0 | MK-21a on the box's front wall; the cube's door |
| MON4 | coaxial photodiode | short-pass dichroic (DMSP1000) cut to replace the hurrySCAN's 45 deg input mirror: it still folds the 1070 nm beam into the head and passes 400-1000 nm back out of the mirror block's back port, into an SM1L15 with the FESH1000 and FBH700-40 and then the AC254-050-B, an ST1XY-S on four ER2 rods cut to 45, an SM1T2, and a PDA36A2 carrying the P500K pinhole in its own SM1 adapter | S1 (aligned once, used from FT-0) | on the input-mirror block's back face (MK-22a plate) |
| MON5 | acoustic emission | resonant 150 kHz sensor with integrated preamp (MISTRAS R15I-AST or Vallen VS150-RIC class), couplant, decoupler; an RG58C/U BNC cable (drawn as Pomona's BNC-C) | FT-1 | clamped on the rod-end block's +x face (it rides with the plate) |
| MON6 | thermocouples | Labfacility XE-3450-001 self-adhesive silicone patches (type K) on the beam tube and the window ring (S2); 1/16 in. sheathed type K in the plate and the well block, and a box-air probe through a Swagelok SS-100-61BT bulkhead union, bored through (FT-0) | S2 | drawn in their holes and on their faces |
| MON7 | laser and layer sync | the RTC4's (or RTC5's) laser gate and a job-list trigger bit, through an isolator to the digitizer and the Pi | FT-0 | no geometry |
| MON8 | digitizer | PicoScope 4824A, 8 channels on one clock (photodiode, AE, gate, layer sync) | FT-0 | on the bench, with the two LEDD1B drivers beside the safety relay box |
| MON9 | thermocouple logger | MCC 134 HAT on the Pi I/O node (parts.csv C3) | S2 | no geometry |
| MON10 | closed-loop box (option, qty 0; PR 266's closed-loop.md route A) | Red Pitaya STEMlab 125-14 Gen 2, our front-end board (0-10 V stage, power-ceiling clamp, watchdog, Finder 40.52 enable relay), key switch, 3 isolated BNC bulkheads (Pomona 3846), 2 DA-15 (NorComp 172 series), Hammond 1590E | FT-1 (when ordered) | on top of the PicoScope; [`../control/README.md`](../control/README.md) §12 |

The layer camera, from the model (`ft_model.camera_geometry`, `ft_checks.camera_numbers`; IMX477, f/2.8, circle of
confusion two pixels):

| | Box (FT-0, FT-1) | Cube (FT-1V) |
|---|---|---|
| C-mount lens | 16 mm | 25 mm |
| tilt off vertical | 30.7 deg | 24.1 deg |
| lens to plate centre | 199.4 mm | 298.7 mm |
| µm per pixel, across / along the tilt | 17.8 / 20.7 | 17.0 / 18.6 |
| field (full sensor) | 72.1 x 54.0 mm | 68.8 x 51.6 mm |
| Scheimpflug wedge | 2.96 deg | 2.34 deg |
| depth of field at f/2.8 | 2.48 mm | 2.27 mm |
| plate depth across the tilt | 20.4 mm | 16.3 mm |
| Rayleigh radius at f/2.8, 550 nm, on the plate | 21.5 µm | 20.6 µm |
| video 2028 x 1520 at 40 fps | 35.5 µm per pixel | 33.9 µm per pixel |

Sight lines (rays from 133 points on the plate to the camera's lens and to each light's port, hopper at either park; a blocked ray meets any part):

| State | Hopper | Camera sees | MON2 lights | MON3 lights |
|---|---|---:|---:|---:|
| FT-0 | right park (hx 37.5) | 100.0 % | 100.0 % | 90.8 % |
| FT-0 | left park (hx -33.1) | 100.0 % | 100.0 % | 90.8 % |
| FT-1 | right park (hx 37.5) | 100.0 % | 100.0 % | 90.8 % |
| FT-1 | left park (hx -33.1) | 78.0 % | 0.0 % | 90.8 % |
| FT-1V | right park (hx 37.5) | 100.0 % | 100.0 % | 92.7 % |
| FT-1V | left park (hx -33.1) | 82.6 % | 0.0 % | 92.7 % |

![What the layer camera sees in FT-1](../img/cad-camera-view-ft-1.png)

![Monitoring parts in FT-1](../img/cad-monitoring-ft-1.png)

![Under the box in FT-1](../img/cad-under-ft-1.png)

## Electronics, controls and wiring (#352)

Every electrical part is drawn as it is, from the makers' CAD or dimensioned drawings, in
[`../../cad/vendor/electronics/`](../../cad/vendor/electronics/) ([`FIDELITY.md`](../../cad/vendor/electronics/FIDELITY.md)
grades each part A to D with its source; none is D). [`ft_electrical.py`](ft_electrical.py) places them in every state
through one call at the end of `ft_model.build()`. It takes out the envelopes (the PC box, the head's supply box, the
safety box, the lamp, the fan, the head cables) and adds what the model didn't draw:

- **The control cabinet**, a Saginaw SCE-24H2408LP (24 x 24 x 8 in.), on its own T-slot stand toward the bench's
  right end with its door to +x. The stand is #408's table on #409's B9 plates (merged 2026-12-12). Its four DIN rails carry:
  - the breakers and terminals;
  - the Pi I/O node (a Pi 5 with the MCC 134 and MCC 128, on a DIN plate) and its eight Weidmüller MOS output modules;
  - the G9SE safety relay, the K1 and K2 contactors, the relays, and the SSRs on their heat sinks;
  - the Mean Well supplies: the HDR-150-15 pair for the head's ±15 V, and the heater supply, mounted on its side.

  The SOLO PIDs and the CN708 limit controller sit on the door.

  *Mounts checked by FEA in #408* ([`analysis/out/fea/cabinet.md`](../analysis/out/fea/cabinet.md)):
  - The stand's two uprights are braced into a table: front legs, a cross-bar the cabinet's bottom bolts to,
    and side rails. Since the merge with #409 (2026-12-12) every post stands on a B9 plate through-bolted to the
    bench ([`fixturing.md`](../analysis/out/fea/fixturing.md) §2a). On the uprights alone, the cabinet rocks at
    3.6 Hz. On the table it sags under 1 mm (10.9 Hz with rigid joints). With 80/20's bolted joints it still sways
    fore and aft at about 8.9 Hz (8.3-9.7 Hz; #408's 6 mm plates gave 7.9-9.4 Hz), under the stand's 10 Hz
    criterion. A tap test on the built table gives the real figure.
  - Rail A is TS35 x 15, 1.5 mm, for the SDR-240.
  - Rail C is screwed every 50 mm, for K1, K2 and the SSRs; the other rails every 100 mm. Every rail screw is an
    M6 pan head on a 12 mm washer, as AutomationDirect suggests for its slotted rails.
  - FT-0's LRS-350-24 sits on a bent 2 mm 5052 shelf screwed into its bottom-face M4 holes.
  - The cabinet ships in a crate, on foam or isolators of 4 Hz or softer (it sinks 16 mm or more into them,
    with 45 mm of travel). Bolted straight to a crate's floor, its back wall yields at the panel studs.
- **The PC** (Dell Pro Tower QCT1250) under the cabinet, the RTC4 in its slot 3, its rear (the XY2-100 and LASER
  plugs) to the back.
- **The interlock station** at the bench's front right: IDEC's FB3W-413Z box with the XW1E E-stop, HW1K key switch,
  HW1B RESET and HW1P EMISSION ON lamp.
- **The stack light** (PATLITE LR4) on a plate on top of the gantry's back-right post, where the model had its
  emission lamp.
- **The box fan** (ebm-papst 4414 F with its LZ30-4 guard) on the box's back wall in FT-1, or on the cube's back plate
  in FT-1V.
- **The harnesses**, routed as cables with their connectors and true bend radii: XY2-100, +-15 V, laser control and
  interlock, station, stack light, heater and thermocouples, fan, Ethernet, mains, and the head's water and purge
  hoses.

The makers' STEP files can't be passed on, so the repo holds their URL, size and sha256 and a drawn model of each;
`python -m vendor.electronics.fetch_vendor` (from `desktop-lpbf/cad`) fetches them into a local cache, and the build
uses them when they are there. **A STEP written with the cache in carries the makers' solids:** build with
`DAL_VENDOR_CAD=0` before committing `out/ft-*.step`.

```bash
python desktop-lpbf/fast-track/cad/ft_electrical.py check            # out/electrical.md, out/electrical.json
xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/ft_electrical.py render FT-1
xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/ft_electrical.py parts
python desktop-lpbf/fast-track/cad/ft_electrical.py step FT-1       # out/electrical-ft-1.step, drawn models only
```

**Results** ([`out/electrical.md`](out/electrical.md), [`out/checks.md`](out/checks.md)):

- **Fits.** With the real parts in, `ft_checks.py` finds no clashes and no beam hits in any state.
  - Fixing the station cable took two moves. Rising beside the PC, its bend cut into the case, so it now rises behind
    it. It also overlapped the MON8 digitizer's envelope, so it now runs at the bench's edge, 1 mm clear of it.
  - A device's own bodies and its designed contacts (a plug in its gland, a device on its rail) are listed as
    contacts, not clashes. The heater harness's plug rides the rod-end block, so the piston sweep finds the same
    contacts as before (5 in FT-1, none in FT-1V).
  - `out/checks.md` was run with the makers' CAD in the cache, so FT-1 has 261 parts and some names end in
    "[maker CAD]". A fresh checkout builds the drawn models instead (293 parts in FT-1). With those, every state,
    bed and piston has no clashes either (this subsystem's parts against everything).
  - On the g4 and g4b gantry variants (`ft_checks.py gantry ...`), FT-0, FT-1 and FT-1V have no clashes with this
    subsystem's parts either.
  - The scan-head service routes (`ft_head_service.py`) and the cassette's way out of FT-1V (`ft_cassette.py`) come
    out as before. For the head, its cables, their plugs and hoses (`ft_electrical.HEAD_CABLES`) are unplugged
    first, as the base model's "Head cables" envelope was.
- **Cables.** Every cable is at its design bend radius (7.5 x OD shielded, 5 x OD unshielded), which is wider than
  LAPP's rule. Each fits the stock length it is cut from, after 5 % slack and 150 mm at each end to terminate.
- **Plugs.** Every plug (eight in FT-1) has 30 mm free to pull it straight off. On the RTC4's bracket, the LASER plug
  needs a slim DE-9 hood (30.8 mm wide) beside the XY2-100's.
- **The head's ±15 V** drops 0.35 V each way over 2.4 m of 1.5 mm². The HDR-150-15s adjust up to 18 V to make that up.
- **Mains at 115 V.** S1 draws 6.2 A. FT-0, FT-1 and FT-1V peak at 12.3, 13.4 and 14.7 A in the warm-up (every
  heater on, the PC at its nameplate maximum), and draw at most 10.3 A once the heaters are held. A 15 A branch
  carries that peak only just. Use a 20 A branch, or give the Ø40 bed the HRP-600-24, whose PFC draws 2.3 A less than
  the LRS-350-24 for the same 300 W.
- **Cabinet heat (E2).** In FT-1, 139 W while every heater is on: +20 K over the room, with no fan. Once the heaters
  are held, 79 W and +12 K. That suits the SOLOs (rated 0-50 °C) and the supplies (full load to 50 °C) in a room up
  to 30 °C.

**Against the robot-built machine's I/O list** ([`../../electrical-io.csv`](../../electrical-io.csv), E3). The fast
track carries the same safety and heater signals where it has the same devices. Four differences are worth settling:

- H-02 to H-04 give the heated module three type K thermocouples: control, edge and limit. H-10 gives the CN708
  its own input. FT-1's plate has one thermocouple hole (MON6's probe), so the CN708 would share the SOLO's sensor,
  and a shared sensor isn't an independent limit. The plate needs a second hole and probe. The harness already
  carries two type K pairs.
- H-10's CN708 is discontinued (parts.csv H2): DwyerOmega's TSF-4040 reads only °F. The I/O list needs a successor
  too.
- S-07 asks for an illuminated RESET. The station's HW1B-M1F10-S isn't lit; IDEC's illuminated HW1L fits the same
  22 mm hole.
- U-05 gives the robot-built machine's cabinet a 120 mm filter fan. The fast-track cabinet has none: it runs +12 K over
  the room once the heaters are held, and +20 K only through the warm-up.

| Before (the envelopes) and after | |
|---|---|
| ![The cabinet](../img/electrical/cabinet.png) | ![The cabinet's back panel](../img/electrical/cabinet-panel.png) |
| ![The PC and the RTC4](../img/electrical/pc.png) | ![The head's +-15 V supply](../img/electrical/pm15.png) |
| ![The interlock station](../img/electrical/station.png) | ![The stack light](../img/electrical/lamp.png) |
| ![The box fan](../img/electrical/fan.png) | ![The head's cables and hoses](../img/electrical/cables.png) |
| ![The heater and thermocouple harness](../img/electrical/heater.png) | ![FT-1 with the electrical parts](../img/electrical/overview-ft-1.png) |
| ![The cabinet exploded along its panel's normal (E1)](../img/electrical/cabinet-exploded.png) | ![FT-1V's fan on the cube's back plate](../img/electrical/fan-ft-1v.png) |
| ![FT-1V with the electrical parts](../img/electrical/overview-ft-1v.png) | |

Each part alone: [as drawn](../img/electrical/parts-drawn.png) and
[from the makers' files](../img/electrical/parts-maker.png).

### The monitoring parts drawn to the makers' numbers (issue 353, 2026-12-10)

Every monitoring part is now built from its maker's STEP or drawing by our own code in
[`vendor/monitoring/mon_parts.py`](vendor/monitoring/mon_parts.py). [`FIDELITY.md`](vendor/monitoring/FIDELITY.md)
grades each part and names its source, and [`vendor/monitoring/README.md`](vendor/monitoring/README.md) says how to
fetch the makers' files and re-run the checks. `ft_model` takes them through `_add_camera`, `_add_light` and its
MON4, MON5 and MON8 blocks.

**The optics, checked against the real parts** ([`out/optics.json`](vendor/monitoring/out/optics.json)):
- **Camera.** On FT-1T3, MK-19's level Ø20 aperture cut the far corners of the blanks: margin -2.9 mm, with the 8 mm
  lens at 36.6 deg. The port is now MK-19b, bored along the camera's axis, and every aperture clears:
  - FT-1T3: at least 2.1 mm (the door's Ø28 hole, its inner face);
  - the Ø40 views, 2.5 deg off the port's axis: at least 5.3 mm;
  - the cube: at least 3.7 mm, at the 25 mm lens's own Ø17.8 front aperture (Computar's drawing; the first estimate's
    Ø20 gave 4.8).

  The real lenses' entrance pupils sit 34.1 mm (8 mm lens), 39.5 mm (16 mm) and 34.6 mm (25 mm) above the port, which
  the sight lines now use; `camera_geometry`'s distance still assumes 25 mm (the corrected numbers, left for the merge:
  [`extensions.md`](vendor/monitoring/extensions.md#the-cameras-distance-with-the-real-pupils-for-the-merge-session)).
- **Laser safety.** The fused-silica port windows pass 1070 nm. A FESH1000 (OD > 5) in each port, the camera's and both
  lights', keeps a port closed to the beam's scatter with the camera or LED off it. An open Ø22 port would pass on
  the order of 0.5 W from the plate (Lambertian estimate).
- **Lights.** The ACL2520U collimated each LED into a Ø22 beam that lit 0-39 % of the field. With the condenser and
  the SM1L10 dropped, each MCWHL7 sits on an SM1T2 in its MK-21a block, and its cone lights 100 % of the field in
  every state except MON3 on FT-1T3. That light reaches 71 %, because the T3's far corners at x ±52 fall outside the
  cone allowed by the block's Ø22 bore and the box wall's Ø28 hole; MON2 lights all of it.
- **Photodiode.** The Ø500 µm pinhole sees 2.54 mm on the plate through the f-theta. The dichroic's clear aperture
  leaves 4.3 mm round the 5 mm beam at 45 deg. Drawn to the makers' drawings, the branch's first draw could not be
  built: it put the PDA36A2 behind a 4 mm stub that isn't a real part, and drew the ST1XY-S's back plate on the far side
  as a carriage. Now the P500K sits in the PDA36A2's own SM1 adapter, foil side to the light, held on the PDA's boss
  by an SM1T2 that screws 3.9 mm into the ST1XY-S's carriage. Its foil is 2.69 mm in front of the 3.6 mm die, so even
  an f/2 cone leaves a Ø1.9 spot on it; the first draw's 7.2 mm would have left Ø4.2. The FESH1000 and FBH700-40 now
  sit in the collimated return ahead of the doublet, not in its f/2 cone, and the doublet's focus is on the foil.

**Second pass on the lowest grades** ([`FIDELITY.md`](vendor/monitoring/FIDELITY.md)). No D is left. MON10's key
switch, the last one, is now Comepi's ECX4410 with its flange and an N.O. block, drawn from AutomationDirect's
drawings (B). Its key comes out only in OFF, as §12 of the control README needs. The box's drafted wall is spot-faced
Ø32 inside for it.
- The 25 mm M2514-MP2 is drawn from Computar's drawing (B). The first estimate had it Ø34 with an M27 filter thread;
  it is Ø33.5 with M30.5 × 0.5.
- The 16 mm lens is drawn from its datasheet's drawing (B), which a reseller hosts. Drawn from a photo, it had 45 mm
  from the front face to the flange, but the drawing gives 50.00. So in FT-0 and with the Ø40 and Ø25 beds, the camera
  now sits 5 mm farther out along its axis. The lens's front face and pupil don't move.
- The camera's post is drawn as bought: a TR50/M with the 16 and 25 mm lenses, and a TR30/M on FT-1T3, where the 8 mm
  lens holds the camera lower. `parts.csv` listed "TR30/M or TR50/M" without saying which goes where, and on FT-1T3 a
  TR50/M runs into the camera. MON1 now has the TR50/M and MON1b the TR30/M.
- MON5's cable is RG58C/U with Pomona's BNC plug (B).
- MON6: omega.com and McMaster still block the runner, so the parts come from makers whose pages it can read:
  - Labfacility XE-3450-001 silicone patches, wrapped on the beam tube and the window ring (C);
  - the box-air probe through a Swagelok SS-100-61BT bulkhead union, bored through (B). The box's 1.9 mm wall can't
    carry a 1/8 NPT male connector, which needs a tapped hole.
- MON10: NorComp 172-series DA-15s, measured on their STEP files (A), and Pomona 3846 isolated BNC bulkheads (B).
  These take panels up to 4.45 mm, so the 1590E's 5.2 mm wall is spot-faced from inside at each one.

**L9b, the laser's step response at S2** (new; issue 353's extension E4; an option at qty 0 in `parts.csv`). A
Thorlabs DET10A2 with an SM1L20 hood looks into the beam dump's mouth from 25 deg up, 110 mm away, on a TR75/M post,
an SWC/M swivel clamp and a TR20/M arm. While S2 runs full power into the dump, it reads the laser's delay and rise off
the scatter, so the closed loop's model of the laser starts from a measurement. The expected signal is about 1 µA for
50 W in the dump, if the mouth scatters 1 % of the beam: no ND filter, and a VT2 terminator near 1 kΩ. The light
budget, the placement and its limits are in
[`FIDELITY.md`](vendor/monitoring/FIDELITY.md#l9b-the-step-response-fixture-at-s2-new-issue-353s-extension-e4).
`ft_checks.py S2`: 57 parts, 0 clashes, the same 9 designed contacts, 0 beam hits.

**Interference:** the monitoring parts against everything, in S1, S2, FT-0, FT-1 (T3, Ø40, Ø25, the Thorlabs piston)
and FT-1V: 0 clashes. The one contact is the AE cable on its sensor, as designed. The beam path is clear. Two fixes
came out of the full run:
- On full-length ER2 rods the restacked PDA36A2 reached 2.8 mm into the gantry's -x diagonal brace. The rods are now
  cut to 45 mm (the cut end in MK-22a's set-screw holes), which leaves it 3 mm clear.
- The AE hold-down's L lay on MK-15's top face, which comes within 3 mm of the rod gland plate at the top of the
  stroke, and left 1.0 mm. It is now a bridge screwed to the AE face above the sensor (MK-15d, one new M3 tap in
  MK-15c), 0.5 mm under the top face.

**The beam tube past MK-19b** ([`out/tube_path.json`](vendor/monitoring/out/tube_path.json)). `ft_checks` slides each
half-shell of the beam tube's center section straight out 60 mm. In FT-1 the -x half meets MK-19b 56 mm out: any port
whose window and filter sit square to a 36.6 deg line of sight rises to z 170-176 on the side facing the tube, above
the section's bottom at 163.5. The boss is already cut to an SM1 tube's wall (Ø30.5) and the thread to what the filter
and its ring need; the old flat ring let it pass, and vignetted the T3's corners. The +x half comes straight out, and
then the -x half turns 180 deg about the tube's axis, through the space the tube itself filled, and leaves the same
way: 0 contacts. The procedure is therefore +x half first, then the -x half turned and slid out +x.

**Doors:** the box door opens 26 deg before its latch meets the beam tube's lens collar (MK-10; this run, about an
estimated axis: on the hinges' L-pins and the merged model it swings free to 25 deg, when the door's camera port meets
the collar, issue 493); the camera on its post
no longer touches the hurrySCAN's mirror block, which stopped it at 25 deg. The cube's door opens to 90 deg.

**Sight lines** (the real pupil and LED emitters; hopper at the right park): the camera sees 100 % in every state, as
before. MON2 lights 100 %. MON3 lights 90.8 % (FT-0, the Ø40) and 66.7 % (FT-1T3), as before, and 90.8 % in FT-1V,
which was 92.7 % with the old emitter guess.

**Before and after** (`vendor/monitoring/render_parts.py`; gray is the model before, color after):

![MON1 camera, FT-1](vendor/monitoring/img/mon1-camera-ft-1.png)
![MON2 light, FT-1](vendor/monitoring/img/mon2-light-ft-1.png)
![MON4 photodiode, FT-1](vendor/monitoring/img/mon4-photodiode-ft-1.png)
![MON10 closed-loop box](vendor/monitoring/img/mon10-closed-loop-box.png)
![MON6 patch thermocouples, FT-1](vendor/monitoring/img/mon6-patches-ft-1.png)
![L9b step-response fixture, S2](vendor/monitoring/img/l9b-step-response-s2.png)

## Opening the box, and moving from the box to the cube

The video worker collision-checked assembly paths on round 1's model and found three problems. Round 2's answers:

1. **The beam tube trapped the lid.** Its lens collar had a floor ring inside the tube, so the tube could slide only
   14 mm up the lens, and the lid needs more than 15 mm to clear the gasket. Now the collar stays clamped on the lens
   and the tube's centre section is two half-shells held by two toggle clamps. Both of its ends sit over Ø50 mm
   spigots *inside* the bore (3 mm overlap, light-tight), one on the window flange and one under the collar, and the
   window-stack screws are countersunk flush. So each half-shell slides straight off sideways with no lift:
   FT-1: the 123.5 mm section's +x half-shell slides out along x with no contact over 60 mm; the -x half meets the
   camera's port block (MK-19b, issue 353) 56 mm out, so it turns 180 deg about the tube's axis and leaves the same
   way, with no contact ([`out/tube_path.json`](vendor/monitoring/out/tube_path.json)). FT-1V: the 23.7 mm section's
   half-shells slide out along y, no contact over 60 mm. Then the door swings free to 25 degrees on the hinges' L-pins, with the camera on it or unclipped, until its camera port meets the lens collar at 26 (issue 493; #350 had 21 / 25). `build(..., lid_open=True)` draws it at 21 (`P["door_open_deg"]`).
2. **FT-0's film applicator didn't fit between the nozzle and the collector** (70 mm against 54 mm). FT-0 spreads its
   layers with a 48 mm spreader bar (48 x 12 x 30 mm, ground edge) that rides on the block top between them, with the
   layer depth set by the plate's recess under the block top (shims under the FT-0 collar). parts.csv M4 should
   change from the film applicator to this bar (a short length of 1/2 x 1-1/4 in. ground flat stock, edge ground).
3. **The box couldn't slide off its rails with the gland under its floor.** The gland plate hangs 12.0 mm below the rail tops, and the rod reaches 22.0 mm into the rod-end block.. The FT-1 -> FT-1V order
   that avoids lifting the box:

   | Step | What | Numbers from the model |
   |---|---|---|
   | 1 | plate to the top of its stroke (pz +5), heaters off and cool, substrate off | |
   | 2 | beam tube half-shells off, door open | free to 25 deg with the camera on the door (issue 493) |
   | 3 | at the rod-end block: the pigtail's 6 wires out of the terminal plug, rod clamp (M4) loose | the rod is 22.0 mm into the block |
   | 4 | lift the heater plate and its rod straight up out of the bore | 103.6 mm lift; the rod (84.6 mm, box) passes the block, the gland's O-rings, the floor and the deck |
   | 5 | deck clamps off (4 stud nuts), recoater M8 and well-block leads unplugged at the glands, cassette lifted out through the door opening | deck 245 x 245 mm in a 402.6 x 301.0 mm box |
   | 6 | stage to the bottom of its stroke, gland plate (4 x M5) unbolted and taken out sideways | block top 23.0 mm under the gland (3.0 mm at the top of the stroke); the gland hangs 12.0 mm below the rail tops |
   | 7 | box unbolted from the support rails and slid forward off them | nothing hangs below its floor now |
   | 8 | cube onto the rails (its underside lands where the box's was), gland onto its bottom plate, the X-VSR20A untouched | |
   | 9 | hopper and overflow cup emptied; the cassette carried in level through the door at mid-height of the opening and set down on the floor, M6 deck screws into the bottom plate | the deck lies in the bottom face's pocket, as big as the face opening: at least 245 mm plus clearance with sharp corners (see [the cassette section](#will-the-cassette-fit-through-the-cubes-face)) |
   | 10 | the long rod's plate assembly down through the bore, the gland and into the rod-end block; plug in, clamp | rod 105.6 mm (cube) |
   | 11 | window stack on the top plate, cover-slide drop tube, short half-shells; cross-beam and optics up 21.0 mm | |

   **FT-1T3 changes steps 5 and 9:** the box keeps its 298 mm deck (on the panel studs) and the X-LSM150B, which
   the cube can't take. FT-1V gets its own 245 mm deck with an X-LSM100B and its shield, and what moves across is
   the Ø40 set (block, nozzle and collector, cup, hopper), its plate-and-rod and the gland. The bed-swap check in
   [FT-1T3](#ft-1t3-2026-12-09-three-tensile-bars-a-build-on-ft-1) covers lifting each block out.

   The pigtail's plug has to pass the gland's 12.9 mm bore (step 4): either screw terminals that are wired after the
   rod is through, as drawn, or a 6-pin circular plug of 12 mm or less (estimate: Lemo 0B or Binder 719 class, check
   its current rating against 2.1 A per heater). The leads are potted in the rod, so the cube's long rod is a second
   plate-and-rod assembly made ahead (2 more H1 cartridges and one more MK-04), or the leads are re-potted (a day for
   the epoxy).

## Will the cassette fit through the cube's face?

Round 3, [`ft_cassette.py`](ft_cassette.py) → [`out/cassette.md`](out/cassette.md). FT-1V moves the cassette (the
deck plate and everything bolted on it) into the Ideal Vacuum cube at step 9 above, with the heater plate and rod
already out, the recoater's M8, the well-block leads and both gas lines unplugged, and the deck screws not in. The
cube's face opening was not published, and the model drew an estimate (266 mm square, sharp corners). #350 read it off
Ideal Vacuum's STEP of the frame: **256.54 mm square with R11.43 corners**, which the model now draws. The cassette
passes it (`out/cassette.md`: the real opening, door_3d).

**What has to go in.** 245.0 x 245.0 mm (the deck; nothing overhangs it once the gas lines are off) and **107.7 mm
tall** from the deck's underside. The tallest part is the vibration motor on the hopper's arm, at any hopper position;
the hopper's top is at 97.7 mm, the nozzle and collector at 72.7 mm, the X-LSM100B under its shield at 40 mm. Seen
along the door's axis the cassette sweeps 245.0 x 107.7 mm, and the same along x.

**The frame decides it, not the door.** The P107540 frame is one billet with interchangeable 12 x 12 in. plates, so
each face's opening runs straight through as a pocket, and each plate's 7.6 mm boss sits in its pocket (the model
draws it so; the brochure's 11.4 in. plate to plate inside a 12 in. frame fits 0.3 in. bosses). The deck rests on the
bottom plate's boss, and the side pockets' lower edges are above it (11.8 mm above the floor with the 266 mm
estimate, over a 10 mm deck), so it lies in the bottom face's pocket, which is exactly as big as the face opening.
The opening therefore has to hold the deck's footprint, whichever way the cassette comes in, and has to be square (or
square with small corner radii). The deck's sharp corners meet the pocket's corner radius r first: the pocket needs a side of
**245 + 0.586 r** (zero clearance). A python-fcl run confirms it: the frame redrawn with a parametric pocket on all six
faces and the five closed plates' bosses, the cassette carried in through the door at mid-height of the opening
(2 mm steps), then lowered onto the floor (1 mm steps), bisection on the opening's side:

| Opening's corner radius (mm) | Smallest opening, fcl (mm) | With 1 mm a side (mm) | If slid in along the sill (mm) |
|---:|---:|---:|---:|
| 0 | 245.0 | 247.0 | 245.0 |
| 6.35 (1/4 in.) | 248.8 | 250.8 | 252.8 |
| 12.7 (1/2 in.) | 252.4 | 254.4 | 263.4 |
| 19.05 (3/4 in.) | 256.2 | 258.2 | 274.5 |
| 25.4 (1 in.) | 259.9 | 261.9 | 285.8 |
| 38.1 (1.5 in.) | 267.3 | 269.3 | over 289 |

![The cassette carried into the cube at mid-height](../img/cad-cassette-into-cube.png)

- **The model's 266 mm estimate** passes with 10.5 mm a side, and would take a corner radius up to 35.8 mm.
- **Carry it in at mid-height, not along the sill:** slid along the sill, the deck's lower corners meet the opening's
  own corner radii (the last column). With 10.5 mm a side or less there is no room for fingers beside the deck, so it
  needs two lifting handles or eye-bolt holes on its top face, at the front and back strips (23-25 mm free), and the
  hopper and the overflow cup emptied first.
- **A round opening would not do:** the bottom pocket would be round too, and the 245 mm square deck needs 346.5 mm
  across its corners, more than the 289.6 mm inside. (A round door alone would need 246.9 mm along y, 245.2 mm along
  x.)

**At the estimated openings (estimates until Ideal Vacuum sends P107540's drawing).** The live-reads worker couldn't
read the opening (idealvac.com refused the Pi and the runner) and estimates **250-260 mm, most likely about 255 mm**,
scaled from the rails of Ideal Vacuum's 6 in. cube manual and its 12 in. frame render; another reading of the 2019
brochure gives 243 mm. Checked with the same fcl insertion (carried in at mid-height, set down on the floor; zero
clearance; [`out/cassette.md`](out/cassette.md) section 5):

| Opening (estimate) | Clearance a side, sharp corners | The 245 mm deck as drawn goes in flat | With the deck's corners rounded | Fallback |
|---|---:|---|---|---|
| 243 mm (brochure reading) | -1.0 mm | **no**, at any corner radius | no (the deck's sides are the limit) | a deck cut to **240.2 x 197.3 mm** (the X-LSM100B's length plus 0.5 mm a side; nozzle to stage) with the stage shield cut back 2.1 mm: goes in flat with corner radii up to 25.4 mm (fcl), 1.4 mm a side; it needs 240.2 mm |
| 250 mm | 2.5 mm | yes up to r = 8.5 mm (fcl: yes at 6.35, no at 12.7) | R 15: yes up to r = 12.7; R 30: yes up to 25.4 | |
| 255 mm (most likely) | 5.0 mm | yes up to r = 17 mm (fcl: yes at 12.7, no at 25.4) | R 15 or R 30: yes up to 25.4 | |
| 260 mm | 7.5 mm | yes up to r = 25.6 mm (fcl: yes at 25.4) | yes | |

Edge-on insertion and taking parts off don't help at 243 mm: the deck gets through the door edge-on, but its own
245 mm sides can't lie in a 243 mm bottom pocket. So, before the drawing arrives: **round MK-01's four corners to
R 30** (no cost in the shop; the X-LSM100B's corner stays on the deck), which covers 250-260 mm at any corner radius up
to 1 in.; and if the drawing shows under about 247 mm, cut MK-01 to 240.2 x 197.3 mm instead (the box's deck clamps,
MK-23, then need re-checking; not done here). Under about 241 mm the X-LSM100B itself (239.2 mm) can't sit square in
the cube, and the Lesker box is the chamber.

**Tilting or rotating doesn't lower it in this cube.** Rolled about the insertion axis so that the deck runs along the
opening's diagonal, the cassette passes a much smaller square face: 207.3 mm at 39.3 deg through the door with the
hopper at its right park, **196.9 mm** with the hopper parked at the left (43.6 deg), 196.2 mm through a side plate
(50.8 deg); fcl confirms the first through a 19.4 mm wall (207.8 mm passes, 206.8 mm is blocked). But the deck then has
to lie flat in the bottom pocket, which is the same size as the face, so in a billet cube the roll gains nothing. The
same goes for round 2's fallback (the bare deck in edge-on through 180.3 mm, the cassette built inside): the bare deck
would get in but could not lie flat. The roll numbers matter only for a chamber whose inside is bigger than its door,
such as a welded box with a hinged door; there, taking parts off gains little more: hopper, arm and motor off 196.9 mm,
the shield too 192.6 mm, down to the bare deck's 180.3 mm.

**If the opening turns out smaller:**

1. **At least 245 mm but with larger corner radii than the table allows:** round the deck's four corners. With a deck
   corner radius R_d the pocket needs 245 + 0.586 (r - R_d). R_d can go to about 33 mm before the X-LSM100B's
   back-left corner (1.7 mm from the deck's left edge, 23.2 mm from its back) leaves the deck; the M6 deck-screw holes
   stay 7 mm inside the edge. Example: a 254 mm opening with 1 in. corners needs R_d of 10 mm or more (13.5 mm with
   1 mm a side).
2. **Under 245 mm:** the 245 mm deck can't lie in the cube with anything taken off it. A deck cut to the parts' own
   spread, 240.2 x 197.3 mm (the X-LSM100B's 239.2 mm plus 0.5 mm a side; nozzle to stage), with the stage shield cut
   back 2.1 mm to the stage's end, needs 240.2 mm with sharp corners (fcl) and takes a 243 mm opening with corner radii
   up to 25.4 mm. Under about 241 mm the X-LSM100B itself can't sit square in the cube; then the Lesker BX1212S
   (304.8 mm inside, a full-face door) or a welded cube with a door is the chamber.
3. **Whatever it is,** the P108171 plate's boss, which fits the opening, gives its size and corner radius, and so do
   the 12 x 12 in. faces of the short-cube frame P108364, which take the same plates. Both STEP files were read once,
   on 2026-11-25, for their outside sizes only
   ([`route-catalogue-chambers.csv`](../../robot-build/route-catalogue-chambers.csv)).

## FT-1V's chamber: the Ideal Vacuum cube or a Lesker box

**#350 settled the face opening: 256.54 mm square with R11.43 corners**, from Ideal Vacuum's STEP of the frame
(P107540, [`vendor/enclosure-frame/`](vendor/enclosure-frame/FIDELITY.md)); the 245 mm deck clears it by 5.8 mm a
side. Before that, Ideal Vacuum's sites blocked every fetch on 2026-11-27 and again in round 3, so the opening was an
estimate: the model drew 266 mm; round 3's live-reads worker estimates 250-260 mm, most likely about 255 mm (243 mm
on another reading). Round 3 worked out what the cassette needs ([previous section](#will-the-cassette-fit-through-the-cubes-face)): a
square opening of at least **245 mm plus clearance** (247 mm with 1 mm a side) if its corners are sharp, more if they
are radiused, because the deck lies in the bottom face's pocket, which is as big as the face opening. Round 2's
fallback for a smaller opening (the bare deck in edge-on through 180.3 mm and the cassette built inside) does not work
in a billet frame: the deck would get through the door but could not lie flat on the floor.

The documented alternative is Kurt J. Lesker's BX1212S box chamber (read by the lead on lesker.com): 12 x 12 x 12 in.
(304.8 mm) inside, 304 stainless, a hinged aluminium door over the whole front face, ports KF40 and ISO100-K
(positions not stated), $7,995, lead time not stated. It is not drawn in the model (its STEP needs a VacuCAD login);
on its published inside size the 245 mm deck loads through the door with 29.9 mm each side, the stage stays under its
floor (a machined or bored floor for the gland), and the window needs a machined top or a viewport on the ISO100-K
port if that port can sit on top.

**Which is less risky:** the Lesker box carries less fit risk (a full-face door; nothing depends on an unpublished
opening) and lists for less than the cube kit ($7,995 against parts.csv E2's $9,210-9,450, before machining either
one's top); the Ideal Vacuum cube carries less schedule risk ("Available now" on 2026-11-25, while Lesker's "KJLC will
contact you" suggests a made-to-order lead time). So: confirm the cube's face opening and its corner radius (a call,
a drawing, or the P108171 plate's boss, which fits the opening) against the table in the previous section, and order
the cube; if the opening is under 245 mm, ask Lesker for a lead time.

## Taking the scan head off on g3

Round 3, [`ft_head_service.py`](ft_head_service.py) → [`out/head-service.md`](out/head-service.md). On g3 the head is
held on both faces: MK-09 is bolted to its entrance face, with the input turret through MK-09's Ø52 hole (1 mm a side)
to the 45 deg mirror block, and the far-side plate presses on its far face. Each route moves a rigid group in 2 mm
steps against every fixed part, in FT-1 and in FT-1V (the same results in both). python-fcl flags contacts and an exact
intersection over 0.5 mm³ confirms them, so parts that slide along each other's faces (the head on the far-side pad,
MK-09's plate between the beams, its top flange off the beams) don't count. In every route the beam tube's
half-shells come off first (as for opening the lid), then the head's DB-9, DB-25, water and air, and the fibre at the
collimator.

| Route | Result |
|---|---|
| A1: MK-09 lifted straight up with the head, lens, lens collar, input stack and collimator on it | **blocked at 12 mm**: the collimator, which comes in from -y under the front cross-beam, meets the beam |
| A2: the same with the collimator off first | free over 160 mm |
| B1: the head alone (mirror block off its turret, head unbolted from MK-09) slid toward +x, far-side plate in place | **blocked at once** by the far-side plate |
| B2: the same with the far-side plate and its brackets off first | free: 46 mm toward +x takes the turret out of MK-09's hole, then 160 mm up |
| C: the head alone straight up | **blocked at 2 mm**: its turret in MK-09's hole |

Nothing traps the head for good, but on g3 it can't simply be lifted out of its frame:

- **The way to do it (A2):** take the collimator out of the mirror block's input port, unbolt MK-09's angle brackets
  and its top flange from both beams, loosen the far-side plate's brackets so its pad lets go, and lift MK-09 straight
  up with the head, lens, collar, input stack and photodiode branch on it (about 10 kg, estimate; the head alone is
  5.8 kg). The input mirror and the coaxial photodiode stay aligned to the head; only the collimator is re-seated.
- **The head on its own (B2):** the far-side plate and its brackets off, the mirror block (with the photodiode branch
  and the collimator) off the turret, the head unbolted from MK-09, slid 46 mm toward +x and lifted. The photodiode
  branch has to be re-aligned afterwards.
- **Refitting:** bolt the head to MK-09 first and bring the far-side pad up to its face last, so the pad does not push
  the head sideways (the pad or strap is an estimate: the head's far face has no published mounting points).

## g4b and g4: bracing the portals (round 3, not the default)

Round 3's joint FEA (`analysis/fea/ft_joints.py`, joints worker) models g3's bolted joints as springs rather than
bonded joints. That drops mode 1 from 62 Hz to 47-57 Hz, and diagonals in the portals (the frames between the two front posts
and between the two back posts) bring it back. Both variants below are g3 plus Ø30 mm diagonals in the portal planes,
drawn like g3's side diagonals (round stand-ins for 30 mm T-slot, tagged E4, square ends on the posts' inner faces).
`P["gantry"]` stays g3; set it to one of these to build them.

| Variant | Added diagonals: z on the left post → z on the right post | FEA mode 1, brace ends stiffened |
|---|---|---|
| `four_post_braced_front_g4b` (the joints worker's pick) | front portal -240 → 140 mm; back portal 185 → **255** mm | 70.7 Hz feet fixed, 62.0 Hz on thick foot plates |
| `four_post_braced_front_g4` (the FEA's "portals_braced") | front 160 → 285 and -240 → 140 mm; back 185 → 275 mm | 72.8 Hz feet fixed, 64.4 Hz on a thick foot plate |

g4b's back diagonal ends 20 mm lower on the right post than in the FEA (255 mm, not 275), because at 275 it grazed the
back right knee brace. The FEA has not been re-run with 255; the change should be small (estimate).

`python ft_checks.py gantry four_post_braced_front_g4b,four_post_braced_front_g4` writes
[`out/checks-g4b.json`](out/checks-g4b.json) and [`out/checks-g4.json`](out/checks-g4.json) (about 5 min each):

| Check | g3 (default) | g4b | g4 |
|---|---|---|---|
| clashes in FT-0, FT-1, S1, S2 (g4b and g4: 89, 107, 30, 54 parts) | 0 | 0 | 0 |
| clashes in FT-1V | 0 | **5: the back diagonal runs through the cube** (its frame and top, back, left and right plates) | 5, the same |
| parts in the scanned-beam envelope | 0 | 0 | 0 |
| box lid's free swing (FT-1), camera on / unclipped | 24 / 26 deg (#350: 21 / 25 on the hinges' L-pins; the merged model: 25 / 25, issue 493) | 24 / 26 deg (#350: 21 / 25) | 24 / 26 deg |
| beam-tube half-shells slid off (FT-1, FT-1V) | no contact over 60 mm | the same | the same |
| cube's door (FT-1V; round 3 on the old hinge along its bottom edge, #350 on two P106868 hinges on its left edge, about a vertical axis) | free to 120 deg (90 on the old hinge) | **8 deg** on the old hinge, then the lower front diagonal; **0** on the new | **2 deg** on the old hinge, then the upper front diagonal; **0** on the new |
| box lid's front gap (FT-0), clear at the plate's x: horizontal / 30 deg down / 45 deg down | 120 / 109 / 91 mm | the same as g3 | **70 / 50 / 59 mm** |
| the same gap, share of lines that get in clear (0 / 30 / 45 deg) | 0.52 / 0.54 / 0.53 | the same as g3 | 0.40 / 0.40 / 0.41 |

**#350 re-ran g4b and g4 on the real enclosure, frame and gantry parts** (`out/checks-g4b.json`,
`out/checks-g4.json`), with the same clashes for both:

- its front portal diagonal meets the box's real lid interlock (Omron D4NS-2CF on the front wall) in S2, FT-0 and
  FT-1 (1074 mm³);
- in FT-1V its back diagonal runs through the cube as before, and now also through the fan and its strip on the back
  left post (11 clashes);
- the cube's door, now hinged on its left edge, can't open at all: its quick knobs touch the front diagonal;
- the box lid opens to 21 degrees, as in g3 then (25 with the camera unclipped; g3 on the merged model: 25 either
  way, issue 493). With the lid at 21 degrees the front
  gap's clear share straight in is 0.46 for g3 and g4b and 0.36 for g4, and the lid's front lower edge is at z 249 mm,
  not 263.

g4 and g4b would need their diagonals moved before either could replace g3.

![g4b and g4 with the box lid open](../img/cad-gantry-g4.png)

**The box lid's front gap.** The lid is hinged at the back and opens 24 degrees before the layer camera meets the lens
collar (#350: 21 degrees on the hinges' L-pins, before the camera met the head's mirror block as then drawn; on the
merged model 25, issue 493; see above). Its front lower edge then sits at z 263 mm, 27 mm behind the box's front face, over the rim at z 139 mm:
hand-spreading (FT-0) and plate changes go in through this 125 mm high, 403 mm wide gap. The front portal's plane is
43 mm in front of the box. `front_gap_access` casts straight lines (a forearm's axis) from the front into the gap,
horizontal and 30 and 45 degrees down, on a 4 x 2 mm grid. It counts the lines that get in without touching any part,
with the diagonals and without them, and gives the clear height across each line.

- **g4b leaves the gap as it is on g3.** Its lower front diagonal stays under the rim across the whole box: the tube's
  top is at z 116 mm at the box's right inner wall and at -11 mm at the plate's x. It passes 57 mm under the MON3 light
  (bottom at z 60.7 mm) and 28 mm in front of the box's front face. The back diagonal passes 28 mm over the closed lid
  at the box's left edge and doesn't change the lid's swing.
- **g4's upper front diagonal gets in the way.** It crosses the gap from corner to corner: the tube spans z 159-190 mm
  at the box's left inner wall, 214-245 mm at the plate's x and 256-286 mm at the right wall. At the plate's x, the
  clear height drops to 50-70 mm from g3's 91-120 mm. The 48 x 12 x 30 mm spreader bar and a flat hand still pass, but
  a forearm is roughly 60-70 mm thick (estimate), so every reach to the plate has to thread under the tube.
  If g4 is wanted for its extra 2.1-2.4 Hz, put its upper front diagonal on quick-release pins: off for loading, back
  on before a run. The FEA would then need the stiffness of a pinned end, not "stiffened brace ends".

**FT-1V: neither variant fits the cube as drawn.**

- **The cube fills the back portal up to z 271 mm**, where the box filled it only up to z 150 mm. Its top plate is at
  z 248-271 mm and its back plate at y 190-213 mm, behind the back posts' centre plane (y 178 mm). So the back
  diagonal has to come off when the cube goes in. Over the cube, the back knee braces' lower ends are at about z 314 mm
  (the beams are clamped 21 mm higher in FT-1V). That leaves 43 mm: room for a horizontal tie but not a diagonal.
  Two options, neither checked: a back diagonal from the left post just over the cube (z ≈ 290 mm) up to the back
  cross-beam's underside, or the cube bolted to the back posts so it acts as the shear panel.
- **The cube's door was its front plate, hinged along its bottom edge** (y -128.7, z -27.8 mm as drawn; #350 moved
  the hinges to its left edge, and g4 and g4b were not re-checked with them). It drops
  forward through the front portal, and the lower front diagonal's tube is only 13 mm in front of it. The diagonal
  stops the door at 8 degrees, so in FT-1V it has to come off for every plate change (quick-release pins, or two
  bolts into T-nuts at each end). It is also in the way when the box slides forward off its rails and the cube slides
  on (steps 7 and 8 of the FT-1 → FT-1V order above): from x -73 mm to the box's right side, the tube is in the box's
  height range, 28 mm in front of its front face (from the model's coordinates, not a sweep).
- **The FEA so far is FT-1's frame only.** For FT-1V it needs the head and both cross-beams 21 mm higher, whatever back
  brace fits over the cube, and the front diagonal's ends as pinned.

Not drawn: the joints worker's 12-15 mm plate under each front post bolted to the bench, the back posts' end plates on
their base rail, and a second bracket or doweled end plate at all 16 brace ends. The checks count the diagonals' square
ends in the posts as a designed contact.

## The PCard route's piston stage: Thorlabs MTS50/M-Z8

`build(state, piston="thorlabs")` (and `out/ft-1-thorlabs.step`) puts the MTS50/M-Z8 (163.45 x 43 x 22 mm by
Thorlabs' STEP, 50 mm travel; with a KDC101 controller it is parts.csv M2b, $2,179-2,300 read by the lead) on end
beside the rod: its carriage faces -y, an L-arm (MK-15) carries the same rod-end block, and a tower plate on the
bracket plate holds the stage with its lower end through a cut-out. It checks clean (no clashes, nothing in the beam;
20 mm of its 50 mm used; the same 3.0 and 23.0 mm block-to-gland gaps). Its limit is force, not fit: the structural
FEA ([`../analysis/out/fea/struct.md`](../analysis/out/fea/struct.md), 4d) takes Thorlabs' 4.5 kg (44 N) vertical
rating and finds the gland as drawn (two O-rings at 15 % squeeze) not acceptable (up to 50 N at breakout in FT-1,
58 N in FT-1V), and one O-ring at 10 % acceptable (19 N and 27 N at breakout). So the MTS50 needs a one-O-ring gland.

## The five states

Weeks are scenario A's (stages on PCards, cube ordered on day 0); `out/progression.md` has B and C. The schedule is
this folder's own task graph (`ft_progression.py`), built on `fast_track.py`'s task durations: the orders and
approvals in its `COMMON` (the RTC4's eBay window, the 208/240 V circuit for the laser, the O₂ analyzers), and its
per-state shop days from the fabrication worker's hours ([`../fab/out/hours.json`](../fab/out/hours.json), at 8 h a
working day early and 5 h late; since round 3, the hours of the fabrication set on CAD v2: 81 / 166 h to FT-1, low /
expected). The upgrade steps (1-2 days each) are estimates.

| State | Starts | Needs these to have arrived (parts.csv) | Made parts first used | What it can do | Gate before the next state |
|---|---|---|---|---|---|
| **S1** optics bench | checks at 1.4-3.8 wk | laser chain L1-L7 (RTC4 L5b), water L10-L11, PC C1, T-slot frame E4, eyewear S2, coaxial photodiode MON4 | deck MK-01, target stand MK-18, the head's mounts MK-09 (flange plate, top flange, gussets, and g3's far-side support plate with its angle brackets) | guide laser only: the head and the RTC4 talk; field size and distortion on a target at the powder plane; the photodiode branch aligned | LSO registration; the laser's interface and the 208/240 V circuit |
| **S2** box round the beam | full power at 1.7-4.6 wk | box E1, window and cover slides L8, beam dump L9, safety relay and switches S1, S5, S6, the Pi and its I/O node C2-C4, thermocouples MON6 | window stack MK-02, beam tube MK-10 (long section), deck clamps MK-23 | full power into a water-cooled dump inside a closed Class 1 box: calorimetry, a focus ladder, interlocks proven | the laser makes its power and its spot, inside its return window |
| **FT-0** single-track bench | tracks at 2.4-6.9 wk | heater parts H1 (2), H2-H4, gas and O₂ G1-G8, extinguisher and room O₂ S3-S4, spreader bar M4, stock F1, glovebox P1, camera, lights and digitizer MON1-MON3, MON7-MON8 | well block MK-03, heater plate MK-04, substrates MK-05, rod MK-06, gland MK-07, nozzle and collector MK-11, overflow cup MK-16, collar and terminal bracket MK-17, camera and light ports MK-19-MK-21 | flow purge with an O₂ log, the plate at 200 °C, single tracks on hand-spread layers, pads | EHS review; O₂ log; stages and FT-1 parts in |
| **FT-1** purge-box LPBF | coupons at 3.6-9.8 wk | X-LSM100B M1c, X-VSR20A M2 (or the MTS50 M2b), hopper parts M3, second heater zone H5, stage supplies C5, AE sensor MON5 | arm and hopper MK-08, shield MK-12, bracket, riser and rod-end block MK-15 | multi-layer coupons at 100-1000 ppm O₂, plate and well at 200 °C | coupons made, or the O₂ log asks for FT-1V |
| **FT-1V** cube | coupons at 4.2-11.0 wk | cube frame and plates E2, pump-purge kit E3, feedthroughs E5 | cube top and bottom plates MK-13/14, long rod MK-06, short beam-tube section MK-10, cover-slide drop tube | the same coupons at < 100 ppm by pump-purge; the box becomes the spreadability rig | - |

Milestones in weeks, earliest to latest:

| Milestone | A: stages on PCards, cube ordered on day 0 | B: stages on PCards, cube ordered after FT-0's O2 log | C: both stages on one Zaber PO, cube after the O2 log |
|---|---|---|---|
| S1 guide-laser and scanner checks | 1.4-3.8 wk | 1.4-3.8 wk | 1.4-3.8 wk |
| S2 FULL POWER INTO THE DUMP | 1.7-4.6 wk | 1.7-4.6 wk | 1.7-4.6 wk |
| FT-0 FIRST TRACKS | 2.4-6.9 wk | 2.4-6.9 wk | 2.4-6.9 wk |
| FT-1 FIRST COUPONS | 3.6-9.8 wk | 3.6-9.8 wk | 3.6-9.8 wk |
| FT-1V FIRST COUPONS (< 100 ppm) | 4.2-11.0 wk | 5.9-13.3 wk | 5.9-13.3 wk |

Spend by the state that first needs each `parts.csv` line (round 3's file, with the shop time on v2's hours):

| State | Adds | Cumulative |
|---|---:|---:|
| S1 | $6.5k-11.2k | $6.5k-11.2k |
| S2 | $3.1k-4.0k | $9.7k-15.1k |
| FT-0 | $13.0k-24.6k | $22.7k-39.7k |
| FT-1 | $8.0k-10.1k | $30.7k-49.9k |
| FT-1V | $12.3k-14.8k | $43.0k-64.7k |

The FT-1 and FT-1V sums are the study's stand-alone totals (`fast_track.py`, from the same `parts.csv`) plus what
growing costs: FT-0's spreader M4 ($150-600) and, at FT-1V, the box E1 ($694-760), which then becomes the
spreadability rig.

![Schedule of the progression](../img/progression-gantt.png)

### The steps, in pictures

Green: added. Blue: moved. Red: removed (faint). Grey: unchanged. The part lists are in
[`out/progression.md`](out/progression.md).

| | |
|---|---|
| ![S1 to S2](../img/cad-step-s1-to-s2.png) | ![S2 to FT-0](../img/cad-step-s2-to-ft-0.png) |
| ![FT-0 to FT-1](../img/cad-step-ft-0-to-ft-1.png) | ![FT-1 to FT-1V](../img/cad-step-ft-1-to-ft-1v.png) |

### The three machines

| | |
|---|---|
| ![FT-0](../img/cad-ft-0.png) | ![FT-0 section](../img/cad-section-ft-0.png) |
| ![FT-1](../img/cad-ft-1.png) | ![FT-1 section](../img/cad-section-ft-1.png) |
| ![FT-1V](../img/cad-ft-1v.png) | ![FT-1V section](../img/cad-section-ft-1v.png) |

### Details

| | |
|---|---|
| ![FT-1 with the box door open](../img/cad-door-open-ft-1.png) | ![FT-1 with the Thorlabs MTS50/M-Z8](../img/cad-ft-1-thorlabs.png) |
| ![The layer camera's view in FT-1V](../img/cad-camera-view-ft-1v.png) | ![S1 and S2](../img/cad-s2.png) |
| ![The head's mounts on the g3 gantry, from +x](../img/cad-gantry-g3.png) | |

## How it is built

- **Frame:** the origin is the centre of the substrate's top face at the start of a build, in the box states; +X is
  the recoat direction and +Y points to the back. The bench stays put between states. In FT-1V the cassette, the rod
  and the optics sit 21.0 mm higher, because the cube's floor plate (22.9 mm) is that much thicker than the box's
  sheet floor; the cube's underside lands where the box's was, so the support rails and the X-VSR20A don't move.
- **Inside the enclosure, on the 245 mm deck (MK-01):**
  - **Well block (MK-03):** 80 x 80 x 40 mm on four Macor standoffs, four Ø6 x 20 mm cartridges from its -x face, a
    thermocouple beside them, and a 7 x 44 mm overflow slot at x = 22-29 mm over the overflow cup (MK-16) in a deck
    pocket.
  - **Plate stack:** the Ø39.8 x 6 mm substrate (three M2 countersunk screws at r = 17.1 mm) on the Ø39.8 x 24 mm heater
    plate (MK-04: two Ø6 x 20 mm cartridges in from below, a thermocouple, lead grooves to the rod socket, a fibreglass
    rope wiper in a groove), on the hollow 1/2 in. rod (MK-06) whose lower end is potted.
  - **Gas, on the block's top:** the 45 x 4 mm slot nozzle in front and the exhaust collector behind, so the
    cross-flow runs along +Y, across the recoat direction.
  - **Recoater:** the X-LSM100B runs behind the collector at y = 82 mm under a stainless shield (MK-12) with a slot for
    the carriage bracket; the arm (MK-08) reaches forward over the collector to the 20 x 46 mm hopper with its 3 mm
    silicone-cord blade. The hopper parks at x = +37.5 mm while the laser runs (it must be at +35.5 or beyond).
- **Under the enclosure:** the rod passes the deck, the floor and the gland plate (MK-07: two O-rings on the rod, a
  face seal, four M5 screws inside it) to the rod-end block (MK-15) on the X-VSR20A's platform. The stage sits on a
  riser on a bracket plate across the base rails. At the top of the stroke the block stops 3.0 mm under the gland.
- **On the enclosure:** the window stack (MK-02: ring, Ø50.8 x 9.53 mm fused-silica window, retaining flange; in the
  box also an inner clamp ring under the thin door) centred at y = -11 mm (box) or -21 mm (cube); the cover slide
  130 mm above the bed in a Ø44 holder (in the cube on a drop tube); the beam tube (MK-10) from the flange to the
  lens collar; one direct-opening Omron D4NS-2CF tongue switch per guard (S5): on the box's front for the lid
  (the cube's door in FT-1V) and on the lens collar for the beam tube.
- **Gantry (g3, the default):** four 45 mm T-slot posts, the back pair on the back support rail and the front pair on
  the bench in front of the front rail, a cross-beam between each pair at the head's height, a diagonal per side, knee
  braces at the back (120 mm) and at the front (80 mm, short enough to clear the collimator), the structural FEA's
  frame. In FT-1V both cross-beams slide up 21.0 mm with the head.
- **Optics:** the hurrySCAN hangs by its entrance face from a 12 mm flange plate (MK-09) bolted to both cross-beams
  with angle brackets, stiffened against the head's pitch by an 83 x 12 mm top flange (60 until #364's resume: it
  grew 23 mm so the ±15 V plug on POWER IN comes 30 mm straight off before the slot's bridge, and a notch now clears
  MK-22b's 84 mm flange by 1.5 mm) that lies on both beams and three
  8 mm triangular gussets between it and the plate, under the head's footprint (at y = -100.6, -15 and 22, clear of
  the input turret at y -55 and, since #348, of the POWER IN plug). A 10 mm support plate (MK-09) lies against the head's far (+x) face, x 149.6 to 159.6,
  from the front cross-beam to the back one, with its own angle brackets on both beams; the head's far face has no
  published mounting points, so the plate is a pad or a strap (estimate). The ±15 V supply sits behind the back
  post. The input turret passes through a Ø52 hole in MK-09, and the 45 deg mirror block on its end sticks out toward
  -x. Since #348 the block's input plate stands on its top face, as photographed, so the collimator comes straight
  down into it, held by MK-22b. MK-09's plate has a window for the head's DB-25 and DE-9 plugs, and its top flange
  a slot and a notch. The photodiode branch (MON4) sits on the block's back, 11 mm further out than before. The lens screws into the head (M85 x 1).
- **Beam envelope:** chief rays from a pivot 392.9 mm above the bed (estimate, inside the process worker's 296-424 mm)
  to the Ø40 field, plus the converging beam's own half-width; with the axis offset the envelope is an oblique cone,
  Ø40.2 at the bed and centred on the plate, Ø16.7 at the tube's upper end and 4.9 mm off the tube's axis there.


## Differences from fab/ (v1)

The fabrication worker's [`../fab/`](../fab/) (round 2) machined the made parts from this model's round-1 geometry and
changed some of them; it documents its delta to this v2 model on its side. Taken here: the rod gland's four M5 screws
moved inside the gland's face O-ring, to (±12.5, ±12.5) with M5 taps in the deck (at ±21 they left four open leak paths
from the box to the room). Still different, for the lead to settle:

| Part | This model (v2) | fab/ (v1) |
|---|---|---|
| Beam tube MK-10 | collar clamped on the lens; centre section split in two half-shells (2 toggle clamps) over Ø50 spigots inside both ends; slides off sideways | one-piece 2-3/8 in. tube in a 2 mm socket on the window flange and a 3 mm socket in the collar, held by four M4 tie rods; the collar's lens bore is 112 mm (round 1's Ø110 envelope; the lens is Ø118/119.8) |
| Window stack MK-02 | 6 x M4 flat heads, flush, on Ø80; flange aperture Ø44; 1.8 mm window recess | 8 x M5 flat heads on Ø84 clamping flange, window, ring and lid; aperture Ø38; 2.2 mm recess (window + 0.8 mm FKM cushion); AS568-030 and -140 face grooves; ring with a 4 mm lip, 12 mm tall |
| Cover-slide holder | one piece, the slide goes in from +x | split at the slide plane |
| Rod socket in the heater plate | Ø12.80 x 8 | Ø12.95 x 8 with a set screw (seamless 1/2 in. tube is 12.70 ± 0.13 mm) |
| Rod MK-06 | 1/2 in. x 0.035 in. 304 tube | 0.497-0.501 in. OD seamless |
| Macor standoffs | Ø6.35 | Ø7.94 |
| Slot nozzle and exhaust collector MK-11 | 55 x 19 x 8 mm and 60 x 13 x 10 mm | larger |
| Overflow cup MK-16 | 304 | 6061 |

With fab's window flange the beam keeps about 4.5 mm of margin at the window instead of 7.5 mm (aperture Ø38 against
Ø44). fab's one-piece tube can only come off if the collar slides up the lens body once the tie rods are out; this
model's checks cover the half-shell version only.

## Estimates, and what was not done

- **Still estimates, marked in `ft_model.P`:** the cube's face opening (266 mm) and frame; the hurrySCAN 25 using the
  20/30 housing, its beam displacement (30.4 mm) and input height; the input turret and mirror block (by eye from the
  listing photos); the IPG chassis depth, the PC, the pump, the beam dump, the digitizer, the camera and light stacks;
  the chief-ray pivot; the box door's hinge axis (taken as the door's back top edge). A clash or a fit against these
  means "check the maker's drawing", not a certainty.
- **The gantry is the structural FEA's frame** ([`../analysis/out/fea/struct.md`](../analysis/out/fea/struct.md), 4c:
  13 Hz for round 1's two uprights, 79 Hz for four posts with the head on a horizontal plate): four 45 mm posts (drawn as the 30 mm profile scaled up, an
  envelope), the front pair 25 mm in front of the front rail on L feet, a front cross-beam that carries the head
  plate's front end, a diagonal per side from the front post's top to the back post's base, and two knee braces at the
  back. The FEA's addendum ran that frame as drawn here (43.1 / 59.7 / 67.2 Hz: the front portal racking in x, and the
  head nodding on its 12 mm flange plate), so this model adds 80 mm knee braces in the front portal (above the lid's
  swing; the lid hinges at the back, so its front edge never comes forward of the box) and a top flange with three
  gussets on MK-09. The FEA ran that braced version (50.0 / 66.9 / 93.5 Hz, up from 43.1 / 59.7 / 67.2; the frame no
  longer racks, and the first modes are the head swinging on the flange plate's lower part, below the beams).
  `"four_post_braced_front_g2"` answers that: its three gussets (8 mm) sit under the head's footprint, at y = -100.6
  (between the front bracket and the mirror block), -15 and 15 (-55 is taken by the input turret), and run down to the
  plate's bottom edge. The FEA found g2 no better (49.8 / 66.8 / 92.7 Hz: the head's centre of mass sits ~95 mm out
  from a plate held near its top), so `"four_post_braced_front_g3"` adds a 10 mm support plate against the head's far
  face (x 149.6), spanning both cross-beams with its own angle brackets, and moves the ±15 V supply behind the back
  post. The FEA gives g3 **62.0 / 100.6 / 179.4 Hz**, over the 60 Hz minimum, so **g3 is the default since round 3**
  and everything in this folder is on it: the full checks (all five states and the Thorlabs variant, 0 clashes, 0 beam
  hits), the renders, the STEP files and the progression. The real head's far face has no published mounting points,
  so the plate is a pad or strap (estimate). `P["gantry"]` selects `"four_post_braced_front_g3"` (default),
  `"four_post_braced_front"` (50.0 Hz), `"four_post_braced_front_g2"`, `"four_post"` (the FEA addendum's model, 43.1 Hz)
  or `"two_post"` (round 1, 13 Hz).
- **The cube's inside** is drawn as the billet frame with one through-pocket per face, as big as the face opening,
  which a billet frame with interchangeable plates has to be unless it is undercut inside; the cassette's numbers
  rest on that. If the real frame's cavity is bigger than its openings, the rolled-insertion numbers in the cassette
  section apply instead (196.9-207.3 mm). The face opening and its corner radius are still estimates (266 mm, sharp).
- **Not drawn:** the Lesker BX1212S (no STEP without a login); the gas plumbing outside the enclosure; O-ring grooves;
  the face seal under the gland; the half-shells' toggle clamps and their seam; wiring outside the enclosure.
- **Not run here:** FEA, CFD and thermal FE are in [`../analysis/`](../analysis/) (round 2 workers). The heat numbers in
  `out/checks.md` are `fast_track.py`'s lumped model.
- **The door's swing** is checked with the hinge axis estimated at the door's back top edge; the Saginaw concealed
  hinges' real axis may sit lower and further back, which would change the free angle by a few degrees.
