# A collection cup a UR10e can take off and put back (#646)

**The current plan is the all-catalog cup in [`catalog/`](catalog/README.md)** (Sterling, PR 647, 2026-12-28).
- **What it is:** catalog parts joined by standard tri-clamps. A P109688 adapter stays on the cone; the pot is a
  3 × 4 in spool and an end cap, and it comes off at a toggle clamp.
- **Cost and build:** $439 of parts, no welds and one chamfer, used by hand from the start ($925 more for the robot).
- **The robot:** the UR10e can work its toggle clamp from the fixed base chosen below, with a bracket that holds
  the clamp's fixed half.
- **Why it changed:** the twist collar cost too much for what it did, and full charges of hot shot are no longer
  planned. A run that starts throwing shot is stopped.

**Everything else in this README is the twist-collar cup, which is not the current plan.** Its files stay here: the
`*_r.py` scripts, `BOM.md`, `drawings/` and the animation. Three parts still serve the catalog cup:
- "[Where the arm goes in CB 154](#where-the-arm-goes-in-cb-154)", the fixed base (`fixed_base_r.py`);
- the arm's model (`ur_reach_r.py`, and the arm, gripper and room in `params_r.py`);
- the measuring sheet, which now covers the catalog cup.

The atomizer has been down since the Nov 13 cup failure (#269). The cup has to be replaced anyway, so this folder
asks whether the replacement can be one that a Universal Robots UR10e can unlock, carry away and refit with nobody
at the machine. It starts from the lab-built cup B′ in [`../README.md`](../README.md) and changes only what a
robot needs.

**The twist collar's recommendation (not the current plan): build the twist-collar cup now and use it by hand from
January.** The robot can use the same cup and adapter later, with $815 of interlocks, sensors and bonding added (the
arm's pedestal isn't priced) and one target screw in the collar. In CB 154 the arm is bolted down beside the
atomizer, with no mobile base: see "[Where the arm goes in CB 154](#where-the-arm-goes-in-cb-154)".

![the UR10e on its pedestal unlocks the pot, slides it out under the lid station, locks the lid on and sets the full pot in the pot stand; then it brings a clean pot from the stand and locks it on the machine](out/img/ur10e_cycle.gif)

*The twist collar's animation follows its solved arm path (`out/ur_path.json`). The left view shows the whole cell and the right
view follows the pot. The machine, the lid station and the gripper are ghosted so that the pot (steel) and its
collar (bronze) stay in view. Full size: [`out/img/ur10e_cycle.mp4`](out/img/ur10e_cycle.mp4).*

## The twist collar's answer (not the current plan): B′ now and convert it, the robot-friendly cup now, or repair the stock cup?

| | **Twist-collar cup now** (was recommended) | B′ now, converted later | Repair the stock cup and wait |
|---|---|---|---|
| **Cost of catalog parts** | **$1,641** now ([`BOM.md`](BOM.md)). The robot adds **$815** later, plus its pedestal (not priced); the cup itself gains only a target screw in the collar. | $1,228 now (`../BOM.md`). Converting it adds about $770 of parts (lines R1, R2 and R6–R12). B′'s adapter ends 39.7 mm under the KF face, and the socket needs 56.5 mm, so the conversion is a new adapter, a new top on the pot, the collar and the lid. It also means a second round of machining, welding and testing. | Generic parts cost $260, if the measurements in `../repair.md` match. The glass has to be cut and ground to length. Or buy the manufacturer's parts (see its draft quote, in the Dec 23 status comment on this issue). |
| **Weeks to the first run** (my estimate) | **3–4.** Parts arrive in about a week. The lathe work is B′'s, plus a socket, and the collar's three slots need a 4th axis. Then two welds, finish-turning, and the hydro and leak tests. No CAM has been written yet. | 2–3. B′'s G-code is written (`../cam/gcode/`). Converting it later takes another 3–4 weeks. | The manufacturer's parts arrive in late January at the earliest, and the lab has no spare cup glass or cup seals (both from the Dec 23 status comment). |
| **Risk** | Moderate, and all in the first article: the helical slots, the female O-ring gland, and the H8/f7 fit. Plastic fit prints in week 1 test these before any metal is cut. The thermal margins are better than B′'s (below). | Lowest now: all of B′'s analysis and its CAM are done. But it is two builds instead of one. | Highest. The repaired cup is the design that failed: its valve seat and glass seals sit where hot metal lands. It can't be automated either, because the cup hangs on the KF clamp and has a valve in its bore. |
| **By hand in January** | Yes: push the pot up and turn the collar 45°. | Yes: the tri-clamp. | Yes. |

- **To run sooner:** catalog cup A ($198, `../BOM.md`) can be running in about a week. The folder's FEA puts
  cup A's hottest seal at 150 °C with about 120 g of shot and 200 °C with 220 g. That is enough for a run that makes
  powder, but not for a charge that turns to shot.
- **The fallback is B′.** Its drawings and G-code are ready. Switch to it if the fit prints show a problem, or if
  the shop can't cut the collar's slots in the first two weeks.

## What it is (the twist collar; not the current plan)

*From here to "Where the arm goes in CB 154", this README describes the twist-collar cup. The current plan is
[`catalog/`](catalog/README.md).*

![section through a pin, seated and locked](out/img/joint_section_zoom.png)

It is a bayonet with a radial O-ring. Turning the collar does the job of a clamp.

**The adapter (316L, turned from 4 in bar)** stays on the cone. The hand and robot versions use the same one.
- **Its top is B′'s, unchanged:**
  - the KF-50 flange;
  - the 50.0 bore, so nothing steps in under the cone's 48.88;
  - the neck, where the KF clamp and the top thermocouple sit;
  - inside, 45° out to 71.9.
- **Its bottom** is a socket, 80.0 H8, with a 30° lead-in. An AS568-235 FKM O-ring stays in a female gland
  inside it.
- **The pins:** three hardened Ø6 pins are pressed into a Ø100 band around the outside and stand 5 mm proud.
  They sit at 90°, 210° and 330°, with 90° pointing straight back.
- It weighs 0.71 kg and reaches 56.5 mm below the KF face.

**The pot** is B′'s pot, with a turned spigot ring in place of the tri-clamp ferrule. The ring is welded to B′'s
3 in tube and end cap.
- **The spigot ring has three parts, top to bottom:**
  - a spigot, 80.0 f7 and 17 mm long, with a 1.0 mm × 20° nose, turned to Ra 0.4;
  - a Ø92 shoulder;
  - a Ø82 band that the collar turns on.
- **Inside**, the 72.9 bore runs straight through. B′'s catch puck and liner go in it.
- **Length:** 210 mm from the KF face to the bottom, as for B′, so the pot hangs 26 mm above the floor.
- **Mass:** 2.84 kg empty, with the puck, liner, collar and ring.

**The collar (C95400 aluminum bronze)** turns on the pot's band, under the shoulder.
- **Its wall** rises around the adapter's pin band. Three helical slots, 6.4 mm wide, run through it.
- **The slots:** each has a 2 mm straight entry and then the helix. Over 40° of turn, at 10.7° on a 53 mm
  radius, the helix draws the pot up 7 mm, through the O-ring. After a 2° dwell, the collar drops 1 mm onto the
  pins at 45°, into a notch with a 20° wall.
- **The retaining ring:** a spiral ring under the collar's lip lets the collar pull the pot back down out of the
  O-ring as it unlocks.
- **The notches:** eight notches in its bottom face take the gripper's ribs.
- **Why bronze:** it won't gall against the stainless pins and adapter.
- **Nothing keys the pot against turning, and it doesn't need it:** it is round. The O-ring grips the spigot
  3.6–5.5 times as hard as the collar's lip drags on the shoulder, so the pot turns only 2–3° while the collar
  turns 45° (`out/handcalcs_r.md`).

**Seated, the spigot's top sits 1.0 mm under the socket floor,** with the pins in their notches. Under vacuum the
pot rises that 1 mm onto the floor, and the floor takes the 504 N.

**The lid (6061)** has the same socket, O-ring and pins, so the same collar locks it.
- It waits in the lid station, a fixed stand in front of the cone, hanging by a Ø125 flange in the station's fork.
  A notch in the flange's back edge sits on a 6 mm dowel in the fork. That holds the lid within ±1.4° of where the
  collar's slot mouths expect its pins (the mouths flare ±2.2°).
- A check valve in a 1/8 NPT port on its axis lets you purge the pot with argon once the lid is on.
- The fork's top plate sits 1 mm over the lid, so the lid can't ride up while the pot is pushed into its O-ring.
  A slot in the plate lets the port's boss through, and the valve stands clear above it.

**The fingertips (6061, for byu-vcl's Robotiq 2F-85)** hold the pot by shape, not by grip force.
- **Each fingertip has three features:**
  - a ledge under the collar's bottom face;
  - a rib that drops into one of the collar's notches;
  - a pad 1.4 mm off the tube, which stops the pot swinging.
- **Stroke:** the gripper works at the top of its stroke, between 79 mm closed and 85 mm open.

![cutaway of the cup on the cone](out/img/cutaway.png)
![exploded view](out/img/exploded.png)

**The files:**

| File | What it does |
|---|---|
| [`params_r.py`](params_r.py) | every size, in the frame of `../cad/parts.py`. z = 0 is the KF joint's mid-plane, the cup's KF face is at -2.0 and the floor at -238. x points to the operator's right and y away from the operator. Its `ROOM` and `MACHINE`, which the arm study loads, are byu-vcl's refined model since 2026-12-31 (the floor there at -244, the cone's face measured 246 up); the Dec 24 estimates are kept as `ROOM_DEC24` and `MACHINE_DEC24` |
| [`repowder_ref.py`](repowder_ref.py) | byu-vcl's refined rePowder model (`vertical-lab/repowder/export/`), pinned to one commit: change `SHA` there to move to a newer one. It fetches and caches the GLB and `repowder_dims.json`, and gives `scene3d.py` its meshes and `params_r.py` its `ROOM` and `MACHINE` |
| [`refined_compare.py`](refined_compare.py) | this PR's machine before (`scene3d.py`, `params_r.py` at 62cd0e46) against the refined model, part by part, with each value's status, and photo E's fit of the chamber's round end ([`photo_fit/`](photo_fit/)), in [`out/refined_compare.md`](out/refined_compare.md) |
| [`cad_r.py`](cad_r.py) | the parametric CadQuery parts, as `out/cad/*.step` and `*.stl`: adapter, pins, O-ring, pot body, retaining ring, collar, lid, the lid station (and its fork alone), fingertip and the pot stand. Also the assembly on the machine with the lid station (`out/twist_collar_cup.step`) and the interference sweeps ([`out/checks.md`](out/checks.md)). |
| [`handcalcs_r.py`](handcalcs_r.py) | pressure loads, pins, gland, torques, payload and the leak budget, in [`out/handcalcs_r.md`](out/handcalcs_r.md) |
| [`fixed_base_r.py`](fixed_base_r.py) | where to bolt the arm down: candidate bases compared on the cup cycle, the atomizer's other steps, what each stands in and the loads, in [`out/fixed_base.md`](out/fixed_base.md) |
| [`ur_reach_r.py`](ur_reach_r.py) | the UR10e's inverse kinematics, link clearances and joint torques along the cycle at the chosen base, in [`out/ur_reach.md`](out/ur_reach.md) and `out/ur_path.json` (`--short`: the 160 mm case, [`out/ur_reach_short.md`](out/ur_reach_short.md)) |
| [`thermal_r.py`](thermal_r.py) | the folder's thermal FEA (`../analysis/thermal.py`) with the new joint, in [`out/thermal/summary.md`](out/thermal/summary.md) |
| [`structural_r.py`](structural_r.py) | the folder's structural FEA (`../analysis/structural.py`) of the pot and of the adapter, with those temperatures, in [`out/structural_r.md`](out/structural_r.md) |
| [`render_r.py`](render_r.py) | the pictures and the animation, in `out/img/` |
| [`drawings_r.py`](drawings_r.py) | dimensioned shop drawings of the adapter, pot, collar, lid, and the lid station and pot stand, in [`drawings/twist_collar_drawings.pdf`](drawings/twist_collar_drawings.pdf) (and one PNG per sheet) |
| [`measuring_sheet.py`](measuring_sheet.py) | the printable sheet, [`measuring_sheet.pdf`](measuring_sheet.pdf), now for the catalog cup (items 1–17, F1–F7, O1–O8); the twist collar's version is at commit 4b624328 |
| [`scene3d.py`](scene3d.py) | the 3-D model of the machine and the floor around it (byu-vcl's refined model, with this PR's hose loop, Audrey's stay-out zone and the CAD's KF joint and stock cup), with the see-through rendering, calipers, tape and labels behind the measuring guides, the floor plan and the next-visit sheet's sketches |
| [`concepts.py`](concepts.py) | the forces for the four concepts, in `out/concepts.json` |
| [`bom_r.py`](bom_r.py) | the bill of materials, in [`BOM.md`](BOM.md) |
| [`vendor_research.md`](vendor_research.md) | the catalog search behind the concept table: clamps, couplings, latches, actuators, grippers and sensors, with links and how each price was read |

To rebuild, run these from `atomizer-collection-cup/`:

```bash
python robot/cad_r.py
python robot/handcalcs_r.py
python robot/concepts.py
python robot/fixed_base_r.py   # about 15 min
python robot/ur_reach_r.py     # then again with --short
python robot/thermal_r.py      # the 8 cases, about 20 min on 4 cores
python robot/structural_r.py   # uses the R_816 and hang-up temperature fields
xvfb-run -a -s "-screen 0 1920x1080x24" python robot/render_r.py   # and render_r.py anim-short
python robot/drawings_r.py
python robot/bom_r.py
python robot/measuring_sheet.py
xvfb-run -a python robot/readings.py                 # readings.md and the 3-D floor plan, out/img/measured_plan.png
xvfb-run -a python robot/kf_clamp_guide.py           # the 3-D measuring guides in out/img/
xvfb-run -a python robot/kf_spares_guide.py
xvfb-run -a python robot/visit2_guides.py            # the other five guides
xvfb-run -a python robot/measuring_sheet_visit2.py   # the next visit's sheet, with its two 3-D sketches
```

## Does it do what the issue asks?

### 1. Heat: B′'s margins, with nothing in the bore

Eight of B′'s eleven cases were run through the folder's own FEA (CalculiX, axisymmetric). The three left out are
B′'s 100 g of shot, which the 400 g case covers, and its two short-liner variants. The model includes the new joint
in detail:
- the socket, with the radial O-ring in its gland;
- the H8/f7 fit, as two gas layers;
- the 1 mm seat gap;
- the bronze collar, on a contact layer under the pot's shoulder;
- still gas in the gaps around the collar.

The three pins are left out, because an axisymmetric model can't hold them. Everything above the joint, and the
pot below it, is B′'s.

![seal temperatures against time, twist collar against B′](out/img/thermal_seals.png)

Peak temperatures in °C, with B′'s value in brackets:

| Case | Radial O-ring (B′: tri-clamp gasket) | KF O-ring (B′) | Collar | Pot bottom: peak, at 1 h |
|---|---:|---:|---:|---:|
| 816 g of shot lands in the pot (the Nov 13 charge) | **96** (129) | 61 (63) | 90 | 316, 145 |
| 816 g, the pile conducting 2 W/m·K | 99 (133) | 62 (65) | 93 | 294, 148 |
| 816 g, the pile conducting 20 W/m·K | 94 (119) | 60 (61) | 88 | 341, 142 |
| 816 g, with a 12 mm puck | 91 (117) | 58 (59) | 86 | 399, 140 |
| 400 g of shot | 55 (65) | 40 (40) | 52 | 235, 100 |
| a good run: 816 g of powder arriving at 400 °C | 42 (48) | 34 (34) | 41 | 85, 68 |
| 25 g of shot hung up at the KF joint | 42 (60) | 167 (167) | 31 | 26, 26 |
| 100 g hung up at the KF joint | **90** (163) | 346 (345) | 50 | 28, 28 |

- **The radial O-ring runs cooler than B′'s gasket in every case:** 33 °C cooler with 816 g of shot, and 73 °C
  cooler in the 100 g hang-up. It sits behind the spigot's wall, out of the pile's line of sight, where B′'s
  gasket faces the bore. Its limit is FKM's 200 °C continuous.
- **The KF joint is B′'s, so it has B′'s weakness.** Shot that hangs up right at the KF joint takes its O-ring
  past 200 °C. B′'s top alarm, and the O₂ and plate stop rules, still apply.
- **Nothing in the bore can catch metal.**
  - The bore only widens going down: 48.88 in the cone, 50.0 in the adapter, 45° out to 71.9, then the pot's
    72.9.
  - The 1 mm seat gap is a step down, shadowed by the 71.9 lip above it.
  - The O-ring is outside the spigot's wall.
- **The temperature fields:** [`out/img/thermal_field_R_816.png`](out/img/thermal_field_R_816.png) and
  [`out/img/thermal_field_R_hangup_100.png`](out/img/thermal_field_R_hangup_100.png).
- **Strength when hot** ([`out/structural_r.md`](out/structural_r.md), the folder's structural FEA with the 816 g
  field):
  - The pot's worst elastic stress is 74 MPa, five minutes after the shot lands. That is 0.56 of 316L's yield at
    the 154 °C there.
  - It sits at the foot of the spigot ring, where the thick ring meets the thin tube at weld W2b.
  - B′'s worst is 0.52 of yield, in the end cap. This pot has the same end cap, which reaches 0.54.
  - Pressure alone gives 4–5 MPa.
  - **The adapter,** in the same model as B′'s adapter check: shot fused just under the KF joint takes its bore
    past yield there 10 s in, at 2.0 × yield for 25 g and 5.0 × for 100 g. B′'s adapter has 2.0 × and 4.95 ×,
    because the KF end is B′'s. As B′'s README says, that is a self-limiting thermal stress: it leaves a small
    permanent set, not a crack. The new socket and pin band stay under yield: at most 92 MPa, 0.57 ×, at the
    gland's corner in the 100 g hang-up. With 816 g of shot in the pot the adapter sees under 0.1 × yield.

### 2. Seal: what it is designed to, and why

- **Pressures**, from `../params.py`:
  - pump-down reaches 0.010 bar abs;
  - the pour runs at +0.15 bar;
  - the relief valve opens at +0.8 bar;
  - the design case is +1.2 bar (1.5 × relief).
- **Leak rate:**
  - Edison's rate-of-rise targets for the 10–20 L chamber are 0.04 mbar/min gross and 0.004 mbar/min to purge
    well (`../edison/literature_high_final_design_check.md`).
  - In 15 L, the purge target is 1 × 10⁻³ mbar·L/s for the whole chamber. Each cup joint is allowed a tenth of
    that, 1 × 10⁻⁴.
  - Permeation through the O-ring is 2 × 10⁻⁷ mbar·L/s at 20 °C and about 6 × 10⁻⁶ at 150 °C: a five-hundredth
    of a joint's budget cold and a sixteenth at 150 °C. A nick, a hair or powder on the seal line uses all of it.
- **The gland** follows Parker ORD 5700, Design Table 4-2 (static radial, -2xx):

  | Check | Value |
  |---|---|
  | gland depth | 2.82 mm |
  | squeeze | 20 %; 16.8–22.5 % over the tolerances |
  | gland fill | 73 %; 77 % at worst |
  | stretch on the spigot | 1.3 % |
  | lead-in | 20°, starting inside the ring |

  Hold the groove root to +0.05 mm: that tolerance uses most of the squeeze margin.
- **Checks:**
  - Proof-test the pot with water at +1.2 bar, using the lid as its closure, on B′'s rig through the lid's port.
  - Soap-test the lidded pot on the bench with argon at +0.3 bar, in through the lid's check valve: both welds and
    the lid's joint, which has the adapter's gland.
  - On the machine, soap the KF joint, the adapter's joint and the welds at the run's +150 mbar, as in B′'s
    procedure (`../procedure.md` §4).
  - Check the chamber's 5-minute rate of rise on every run.

### 3. One arm, no loose parts, and the clamp options

The robot only pushes the pot's weight and turns the collar:

| Torque on the collar | Greased | Dry |
|---|---:|---:|
| to lock | 2.5 N·m | 6.6 N·m |
| to unlock, vented | 3.7 N·m | 8.9 N·m |

The UR10e's flange sensor reads to ±10 N·m, accurate to ±0.5 N·m (byu-vcl PR 578). So set a 9 N·m limit on the
twist, and grease the O-ring with PFPE.

The pins hold the pressure. At +1.2 bar the joint pushes with up to 734 N (the pressure, to the groove's root,
plus a full pot). That is 245 N on each pin, and 8.7 MPa in shear, under 10 % of yield. Nothing on the machine
moves or needs air or power.

The issue asked how each option compares on part numbers, prices, clamp force against the separating force, loss
of air or power, misalignment and powder on the seal. Prices were checked on 2026-12-23, and every part's source is
in [`vendor_research.md`](vendor_research.md). "Listing" marks a price read from a search result, because the
vendor's page blocks automated reads.

| | 1. An actuated clamp on the existing tri-clamp or KF flange | **2. Twist collar (recommended)** | 3. Lift table or spring yoke on a face seal | 4. Toggle or draw latches on a face seal |
|---|---|---|---|---|
| **What it is** | B′ as drawn, with a clamp the robot can close | the bayonet above, with a radial O-ring | the pot's flange slides into a yoke under the adapter, and springs or a cylinder press it onto a face O-ring | three over-center latches on the adapter hook a lip on the pot |
| **Commercial parts** | None of the vacuum vendors searched (MKS, Lesker, MDC, Ideal Vacuum, Edwards/Agilent) sells a pneumatic tri-clamp actuator or an automatic KF or ISO-K clamp; they sell only manual clamps. The nearest is a lever tri-clamp, the Dixon Clever Clamp 13SCC-300 (about $75–81, listing). GEA's BUCK MC docking ring comes only in DN100 and DN150. | No catalog bayonet does 3 in, vacuum and 130 °C. A Guillemin DN80 coupling (Tameson F24PU, $155.70, listing) has an NBR seal and no vacuum rating. So it's custom, from catalog stock: the AS568-235 FKM O-ring at $6.93, Ø6 416 pins at $15.45 for 10, and C954 bar at $95.42/in ([`BOM.md`](BOM.md)). | Festo ADN-S-32-5-I-P (€44.99, listing) or SMC CQ2B32-5DZ ($37.60, listing): two give about 1 kN at 6 bar, and no bore of 50 mm or more fits in 30 mm. The Schunk VERO-S NSE mikro 49-13 zero-point module (price not read) is spring-locked and opened by air. | DE-STA-CO 371 manual latch, 3.3 kN ($40.85, listing); DE-STA-CO 8051 pneumatic latch, 2.7 kN holding ($429.99, listing); Kipp K1548.01000 pneumatic clamp, 1.0–1.5 kN holding ($347.69, MRO Supply) |
| **Separating force at run / relief / design** | 97 / 519 / 779 N (the 3 in gasket, to its outer edge) | 75 / 402 / 603 N (the Ø80 seal) | 83 / 443 / 665 N (the Ø84 face seal) | 83 / 443 / 665 N |
| **Clamp force against it** | The PTFE gasket seals by being crushed. A hand on the wing nut gives 3–6 kN (1–2 N·m), and an actuator has to match it, with 0.5–1 kN of band tension. | Only the pressure and the pot: 734 N at design, on three pins. The O-ring's squeeze is radial and set by the groove, so it needs no clamp force. | 1.19 kN is needed (475 N of O-ring squeeze, plus the pressure and the pot); set the springs to 1.8 kN. | 1.19 kN, about 0.4 kN for each latch |
| **If air or power is lost** | A spring-closed clamp holds; an air- or motor-closed one drops the pot. The cell has no compressed air (byu-vcl PR 353, `notes/atomizer_automation.md`). | **It holds:** nothing is powered. Above +0.3 bar the pins sit loaded in their notch, and a 9 N·m twist can't turn them out. | Springs hold. A cylinder opens unless it is spring-return or locking, and none was found that fits. | Over-center latches hold. DE-STA-CO says its pneumatic toggle clamps stay locked on air loss; the 8051's page doesn't say. |
| **Misalignment it takes** | ±1.5 mm, but the robot has to wrap a hinged band around a hanging joint | ±3 mm from the collar's and band's chamfers; ±2° of collar angle from the flared slot mouths; a 20° nose on the spigot. The arm works in force mode. | ±3 mm against a V-stop | ±3 mm for the hooks |
| **Powder on the seal** | The gasket faces up on the pot, so powder lands on it. | **The O-ring is on the machine, facing in, and nothing lands on it.** The spigot's band is vertical: wipe it at the pot stand. | The O-ring faces down and stays clean; blow off the pot's flat face. | as for 3 |
| **Room in 240 mm** (couplings at r 62–66) | The jaws and an actuator stick out about 120 mm on one side, by the KF clamp and the side port. | Nothing is wider than r 55.5, 6.5 mm inside the couplings. The pot sits 26 mm above the floor seated and 7.5 mm while it slides out. | The rods and springs sit at r 55–60, at the couplings' height. | The latches reach r 70–110 and must miss the couplings. |
| **By hand (January)** | yes, with the hand clamp | yes: push up and turn 45° | yes: slide in and flip a cam | yes: three latches |
| **Main risk** | An automatic tri-clamp is a project of its own. | It is a new mechanism, so the risk is in the first article. | a pinch hazard, and more moving parts | One arm can't hold the pot up and flip a latch. |

**Also looked at, and dropped:**
- **An automatic KF clamp at the cone, swapping the whole cup.** It would open the chamber's only seal on every
  run. The side port, 12.4 mm above the face, leaves no room for one.
- **Contained-transfer valves** (split butterfly valves, rapid transfer ports). They put a disc in the bore, and a
  disc in the bore is what burned on Nov 13. They also add a valve's height to the stack.

### 4. Something to grip, a seated check, and the arm's reach

- **What the gripper holds:** the collar's bottom face and its eight notches, through the fingertips described
  above.
  - The pot hangs on the ledges with the ribs in two notches, so it can't slide off or turn.
  - At the full 85 mm opening the ledges are still under the collar. The tool lets go only by dropping 4.5 mm
    and backing out.

  ![the gripper holding the collar](out/img/gripper.png)
- **Lead-ins:**
  - a 2.5 mm chamfer on the collar's top and a 1 mm chamfer on the pin band, which together catch ±3 mm;
  - slot mouths that flare ±2 mm;
  - the spigot's 20° nose and the socket's 30° mouth.
- **The pot stand** (`out/cad/pot_stand.*`, drawing sheet 5) stands beside the arm's pedestal and is bonded through a
  lug. It has two nests: the full pot goes into one with its lid on, and the clean pot waits in the other until it
  is refitted.
- **The robot checks that the pot is seated and sealed in five ways:**
  1. Its force sensor feels the collar drop into the notch at the end of the twist.
  2. The turn ends at the full 45°.
  3. An inductive sensor sees a ferritic screw in the collar, which faces it only when locked (BOM line T2).
     It is rated to 150 °C, so it sits on a bracket off the machine's frame, not on the adapter's neck, which
     reaches 346 °C in a 100 g hang-up. The collar's outside peaks at 93 °C.
  4. As the tool drops 4.5 mm to let go, its force sensor sees the pot's weight come off: the pins carry it.
  5. The chamber's rate of rise after pump-down shows the seal.
- **Reach** (from `ur_reach_r.py`, at the fixed base chosen in
  "[Where the arm goes in CB 154](#where-the-arm-goes-in-cb-154)"). The base is on a floor pedestal 450 mm left of
  the cone's axis and 1.05 m in front of it, 400 mm up. All 195 poses solve.
  - The arm is at most 82 % stretched: 0.968 m from shoulder to wrist of the 1.184 m available.
  - The static joint torques are at most 49 % of rated: shoulder 163 N·m, elbow 47 N·m, wrist 1 19 N·m.
  - The closest links come within 53 mm of the lid station's fork (the forearm, while the collar turns) and 56 mm
    of its post (the wrist, as it slides the clean pot in under the station and lifts it into the socket). The pot
    stand and the pedestal are farther off.
- **The gripper and pot** clear everything in `cad_r.py`'s 129-state sweep ([`out/checks.md`](out/checks.md)).
  The sweep covers:
  - the cone, with the lid station in place;
  - the rise to the lid, locking it on, and the lidded pot sliding out of the fork with its valve;
  - the refit lane;
  - the 160 mm case;
  - the pot stand's nests.

  The carry between them is checked as link clearance in `ur_reach_r.py`, above.

  | Pair | Closest |
  |---|---:|
  | pins to slots | 0.18 mm |
  | collar to adapter | 0.5 mm |
  | pot to floor while it slides out | 7.5 mm |
  | tool to couplings | 6.1 mm |
- **Payload,** with a 2F-85, a tool changer and a camera:
  - 5.4 kg with the design's 816 g charge, and 6.2 kg with a heavy 1.6 kg one. From the lid station to the pot
    stand the lid adds 0.5–0.6 kg. The center of mass is about 200 mm out from the flange.
  - The UR10e carries 12.5 kg if it was built from 2021, and 10 kg before that. UR rates the 12.5 kg arm at full
    offset; for a 10 kg arm, check the manual's payload-offset chart.
  - That puts 10.5–12.4 N·m on the flange (about 13.6 N·m with the lid on), against 54 N·m for the wrist joints.
  - The pot and fingertips weigh 3.9–4.7 kg, against the 2F-85's 5 kg form-fit rating. **With the lid on** they
    weigh 4.5 kg with the design charge but 5.3 kg with 1.6 kg, 0.3 kg over the rating. Charges up to about 1.3 kg
    stay within it. For heavier ones, lighten the fingertips and the lid, or use a gripper rated for more. Neither
    is designed yet.

![six frames of the cycle](out/img/path_grid.png)

### 5. Reactive powder

- **Closing the pot:** the lid goes on at the lid station, right in front of the cone, locked by the same collar.
  - Between the adapter and the lid, the pot travels 0.47 m (`out/ur_path.json`): a 12.5 mm drop, the 260 mm
    slide out under the station, 180 mm up to the lid and 12.5 mm into its socket. At 0.1–0.25 m/s, careful speeds
    for an open pot, that is 2–5 s plus the corners and the 45° turn that pulls it into the lid's O-ring: about
    5–8 s from the cone's socket to the lid's. On the cart it was 3.0 m and 15–20 s. It hasn't been timed.
  - The chamber is vented with argon first. Argon is 1.4 times as dense as air, so an upright pot moved smoothly
    keeps a layer of it over the powder.
  - In still gas, oxygen diffuses about 1.5–2 cm into argon in 5–8 s (D ≈ 0.2 cm²/s, depth ≈ √(2Dt)). The top of an
    816 g pile sits 84 mm under the pot's rim. So the risk is in how much the motion stirs the gas, and that
    hasn't been measured (see "Not done yet").
  - B′ has the same gap: its procedure fits a tri-clamp cap after sliding the pot out (`../procedure.md` §8).
  - For powders that can take no air at all (fine Al, Mg, Ti or Zr), an argon nozzle over the lane, between the
    cone and the station, would keep the pot under flowing argon the whole way. It isn't designed. Otherwise, use
    the glovebox route.
  - After the lid is on, purge the pot through the lid's check valve.
- **Grounding:**
  - At the machine, the pot is bonded through metal: shoulder, collar, pins, adapter, KF clamp and cone. Keep the
    collar's bearing face bare or MoS₂-coated, because a PTFE washer there would insulate the pot. Check that pot
    to machine reads under 10 Ω.
  - At the lid station, the lidded pot is bonded through the collar, the lid's pins and the bare lid to the fork.
    The station and the pot stand are each bonded to the atomizer's bonding point (BOM line T4), and the arm's
    pedestal to the building ground (measuring-sheet item F6). Nothing drives away, so there is no parking-spot
    contact to trust.
  - By hand, use the clamp cable (BOM line R13) while emptying the pot.
- **Temperature interlock:** the robot unlocks only when the pot's bottom reads below 60 °C, which is B′'s rule.
  - The sensors are two washer thermocouples on a spring bracket behind the pot, which stays on the machine (BOM
    line T3). One goes to the second alarm of B′'s meter, as the pot's own thermocouple does by hand. The other
    goes through a 4–20 mA transmitter (T3b) to one of the UR control box's analog inputs, so the robot reads
    the temperature itself. The meter's two relays stay the top and bottom alarms.
  - By the FEA, a full 816 g charge of shot still leaves the bottom at 145 °C an hour later. A good powder run
    leaves it at 68 °C.
  - The fingertips hold the collar, and their pads can touch the tube. The collar's outside peaks at 90 °C
    (93 °C with a less conductive pile) 23–27 minutes after the pour. At an hour the bottom reads 145 °C, the
    tube at the pads 92 °C and the collar 69 °C. The bottom stays the hottest place, so when it reads 60 °C,
    what the fingertips touch is cooler still.
- **Pressure interlock:** unlock only when the chamber is vented, from a pressure switch on a chamber port into a
  UR input (BOM line T1).
  - Without the switch, the 9 N·m limit still can't open the collar above +0.3 bar.
  - Under vacuum, 504 N holds the pot up against the socket floor.
- **If the arm stops while carrying the pot:**
  - The UR10e's joint brakes hold the arm, whether it loses power or makes a protective stop.
  - The pot stays on the fingertips by shape, even if the gripper loses power or opens.
  - If the arm stops mid-twist, the helix holds the pot: by the hand calcs, it can't back-drive in any case.
  - To recover, a person finishes the twist by hand, lifts the pot 4.5 mm off the ledges and slides it out of the
    fingers.

### 6. By hand first, with the same adapter

By hand, it is B′'s routine with a twist in place of the tri-clamp.
- **To fit it,** push the pot up into the socket and turn the collar 45° to lock: counterclockwise as seen from
  above, so its front moves to your right.
- **To take it off,** turn the collar back, which lowers the pot 6 mm, then lower it another 12.5 mm and slide it
  toward you. Then put the lid on and turn its collar: on the bench, or in the lid station, which works by hand
  too (slide the pot out under it, lift it into the lid, turn the collar 45°, and slide the lidded pot out of the
  fork).
- B′'s lanyard and its clamp-on thermocouples stay for the hand version.
- The robot version adds one thing to the cup: a 430 stainless set screw in the collar's OD, the locked
  sensor's target. Its sensors sit on brackets off the machine's frame and behind the pot, and on a chamber
  port.

## Where the arm goes in CB 154

*This section still holds for the catalog cup: [`catalog/clamp_ur.py`](catalog/clamp_ur.py) works from the base chosen
here (`front_left_out`, the 400 mm pedestal), and only the steps at the cup were checked again.*

In CB 154 the UR10e is bolted down beside the atomizer, with no mobile base. [`fixed_base_r.py`](fixed_base_r.py)
compares eleven bases for one arm ([`out/fixed_base.md`](out/fixed_base.md)): floor pedestals in front of the cone,
to its front left and front right at two distances, further out, to its left and right, a wall mount and an overhead
mount, each at three heights. For each it solves the whole cup cycle (with `ur_reach_r.py`'s kinematics, link
capsules and gravity torques). It also checks whether the arm reaches the other atomizer steps in byu-vcl's
`notes/atomizer_automation.md`: the furnace lid's knob, closed and opening; the latch lever; the chamber door's knobs
and edge; and the touchscreen. Last, it notes what the pedestal and parked arm stand in, and what the floor or
structure carries. The positions of everything away from the cone are estimates (`params_r.ROOM`): from DAL
PR 189's and byu-vcl PR 318's whole-machine models, [`cb154-facility.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track/day0/cb154-facility.md) (on this repo's
`claude/desktop-lpbf-fast-track` branch) and byu-vcl's pre-renovation floor plan.
The measuring sheet's items 10–13 and F1–F7 replace them.

![plan of the candidate bases round the atomizer](out/img/fixed_base_plan.png)

**What a fixed arm changes in the cell:**
- **The lid station is at the machine.** A lid station at floor height right in front of the cone doesn't work:
  while the arm turns the collar, its wrist hangs about 75 mm above the floor and runs into the station. So the
  station is raised. The lid's axis sits 260 mm in front of the cone's, over the end of the pot's slide, and the
  fork's lower plate sits 140 mm above the KF face, 75 mm over the wrist. Its post stands 240 mm left of the lane,
  clear of the wrist, on a 200 × 200 mm foot (drawing sheet 5).
  1. The pot slides out under the lid and rises 180 mm into it.
  2. The arm turns the collar to lock the lid on.
  3. The lidded pot lifts 0.5 mm and slides 170 mm out of the fork.

  The pot is open for about 5–8 s instead of 15–20 s.
- **The pot stand** has two nests: the full pot goes into one, and the clean pot waits in the other.
- **What goes with the cart:** the cart itself, its parking-spot ground contact, and the fork's spring gate, which
  only held the pot while the cart moved.
- **By hand first** is unchanged (section 6). The station works by hand too.

**Recommendation: a floor pedestal 450 mm left of the cone's axis and 1.05 m in front of it, with the arm's base
400 mm above the floor and the pot stand 750 mm further left.**
- **The cup cycle, with margin** ([`out/ur_reach.md`](out/ur_reach.md)):
  - all 195 poses solve, with no joint stepping more than 13° between poses;
  - every link stays at least 53 mm from the machine, the lid station, the pot stand and the pedestal. The forearm
    passes closest, over the station's fork, while the collar turns;
  - the arm is at most 82 % stretched;
  - the most static torque is 49 % of rated, at the shoulder (163 N·m); the elbow and wrist 1 reach 31 % and 36 %.
- **The other steps:**
  - it reaches the furnace lid's knob closed, 50° open and fully open, and both of the door's knobs and its edge
    at 45° and 90°;
  - it reaches the latch lever, but its wrist passes only 1.5 mm from the chamber's estimated face, so measure
    that first;
  - it can't reach the touchscreen, which is on the other side of the machine. Pressing its keys could also be
    replaced by AMAZEMET's API, an open question in byu-vcl's notes.
- **What it stands in:** the parked arm takes a 0.3 × 0.25 m corner of the space where someone stands to fit the
  cup by hand: its front-left corner, furthest from the machine. It's clear of the door, the stack and the
  touchscreen.
- **Why this one:**

  | Base | What decides it |
  |---|---|
  | At the cart's old spot (0.9 m out, centered) | The forearm passes through the lid station. |
  | Further out, centered (1.25 m) | The forearm passes only 15–18 mm over the station's fork with the base 400 or 600 mm up. At 800 mm it clears by 32 mm, but the arm is 99 % stretched. |
  | Left, right, wall and overhead mounts | They can't do the cup cycle. From the left the collar is out of reach. On the right and on the wall the arm is fully stretched and runs into the pot it carries or the pot stand. Overhead, from 1.7 m up (head room), the pot near the floor is out of reach. |
  | The same spot on the right (450 mm right, 1.05 m out) | Nearly as good for the cup, with the base 600 mm up (46 mm, 89 % stretched). It reaches the touchscreen and the door's knobs, but not the furnace lid's knob once the lid is open, nor the door's edge. |

  If the floor on the left isn't free, use the right. Two spots there work, on about the same floor: the mirror
  image (450 mm right, 1.05 m out), which reaches the touchscreen, or 350 mm right and 1.2 m out, which stands in
  nothing but reaches less (none of the furnace lid, two of the door's four poses, two of the touchscreen's five).
  The study's ranking puts the second a little ahead; the sheet's sketch S3 marks the first.

| Base | Cup cycle | Reach used | Furnace lid / latch / door / touchscreen | Stands in |
|---|---|---:|---|---|
| **Front left, 1.05 m out (recommended)** | solves, 53 mm clear | 82 % | 3/3, 1/1, 4/4, 0/5 | a corner of the cup-by-hand space |
| Front right, 1.05 m out | solves, 46 mm | 89 % | 1/3, 1/1, 2/4, 5/5 | a corner of the cup-by-hand space |
| Front left, 0.9 m out | solves, 56 mm | 92 % | 3/3, 1/1, 4/4, 0/5 | the door and the stack |
| Front right, 0.9 m out | solves, 56 mm | 93 % | 1/3, 1/1, 2/4, 5/5 | the touchscreen |
| Centered, 1.25 m out | solves, 15 mm | 90 % | 1/3, 1/1, 3/4, 1/5 | nothing |
| Right of center, 1.2 m out | solves, 51 mm | 88 % | 0/3, 1/1, 2/4, 2/5 | nothing |
| Centered, 0.9 m out (the cart's spot) | the forearm hits the station | | | the cup by hand, the lid and window |
| Left, right, wall, overhead | can't do the cup cycle | | | |

**What could overturn it** (the sheet's items):
- **1 and 14, the lane and the station's space.** The station has to fit in front of the cone, over the lane. If
  only about 160 mm is clear, see below. If the station can't go there, the lid goes on at a bench and the pot is
  open longer.
- **F1, the floor at the spot.** The pedestal needs 0.45 × 0.45 m of floor, the parked arm about 0.6 × 0.6 m, and
  the pot stand (a 400 × 220 mm plate on a post) 0.75 m further left. That floor may hold the vacuum pump's lines, the argon cylinders, a
  walkway or the way out. The maker asks for 0.8–1.07 m round the machine to escape, and the pedestal stands about
  0.7 m in front of it, to the side of the lane. If it's not free, use the right-hand spot.
- **F7, 10 and 13, the other steps.** Where the lid knob, latch, door, chamber front and stack really are decides
  which other steps the arm can reach. The latch, with 1.5 mm to spare, is the first to check.
- **F4, the slab.** If anchors may not be drilled, the pedestal needs a ballast plate, a steel plate about 1 m
  square and 400 kg, in place of anchors.
- **F2 and F3, walls and ceiling.** A structural wall or column close on the left might carry a wall mount and free
  the floor. Only a wall on the right was tried, and it failed on reach.
- **2, the floor.** The pot clears it by 7.5 mm as it slides out.

**Loads.** Static (gravity only, the arm carrying the lidded pot with a 1.6 kg charge, 6.7 kg) is at most 174 N·m
of overturning moment and 392 N down. Size the pedestal and its anchors for what the arm does when it stops hard:
- **UR's rule** for the mounting surface: ten times the base joint's torque (3,300 N·m) and five times the arm's
  weight (1,633 N).
- **UR's stand tables** ("Dimensioning the Stand") give the loads per arm. The UR10e's wasn't found online. The
  nearest published one, the UR10 g-series, gives these emergency-stop loads: Mxy 1,690 N·m, Fz 2,240 N, Fxy
  1,380 N, Mz 1,310 N·m.
- **Envelope used here:** Mxy 1.7 kN·m, Fz 2.3 kN, Fxy 1.4 kN and Mz 3.3 kN·m. Apply the safety factor the
  UR10e's table gives once it's in hand.
- **Anchors:** on a 450 × 450 mm foot with four anchors on a 380 mm square, that is about 2.2 kN of tension and
  3.1 kN of shear on each (most of the shear from UR's Mz rule).
- **Stiffness:** a 200 × 200 × 6 mm steel tube 0.36 m tall, with the arm on top, has its first mode near 400 Hz,
  far above the 45 Hz UR asks of a stand. How stiffly the slab holds the anchors matters more (F4).

All of this is an estimate until the UR10e manual's table is in hand (BOM line T9 isn't priced, and no quote was
asked).

**If only about 160 mm is clear in front of the cone:**
- **If the obstacle is the cooling-water hose loop,** tie it back and nothing changes.
- **If it's low and fixed,** the arm takes a short path ([`out/ur_reach_short.md`](out/ur_reach_short.md),
  [`out/img/ur10e_cycle_short.mp4`](out/img/ur10e_cycle_short.mp4)):
  1. slide the pot out only 125 mm, enough to clear the adapter's pins (about 106 mm is the least);
  2. lift it 115 mm in front of the cone;
  3. carry it 135 mm forward under the station;
  4. lift it into the lid.

  Refit is the same path backwards: the clean pot comes in under the station at that height, drops 115 mm in front
  of the cone and slides 125 mm in.

  This needs the obstacle under about 65 mm tall and at least 190 mm out from the axis. The wrist, low while it turns
  the collar, is what limits the height: in the CAD and in the arm's model it clears a 65 mm obstacle by 10 mm. The
  normal 260 mm slide would run the pot into such an obstacle. At the recommended base the short path solves in 209
  poses. Apart from the wrist over the obstacle, every link stays at least 53 mm from everything.
  The lid station's 200 mm square foot, beside the lane, would stand where such an obstacle lies. It would have to
  move clear of it, or the station hang from the chamber's front or the frame. That isn't designed.
- **If it's taller or closer,** the pot can't leave toward the front. It would have to drop and slide out sideways,
  between the base rails (item 12), with the station moved to that side. That isn't designed.

## Bill of materials (twist collar; not the current plan)

The catalog cup's list is [`catalog/BOM.md`](catalog/BOM.md).

[`BOM.md`](BOM.md) lists every line with its link and the date it was checked. Nothing was ordered or quoted. The
machining is done in the lab's shop, as for B′, and isn't priced.

| | Lines | Total |
|---|---|---:|
| **Manual now:** the adapter, pot, collar and lid; seals, pins, rings, check valve, grease and grounding; and B′'s alarms, test rig, fixture and lanyard (lines R14–R25, unchanged) | R1–R25 | **$1,640.57** |
| **Robot later:** the pressure switch, the locked sensor, the two bottom thermocouples on the machine and the transmitter for the "cool" check, and bonding cables for the lid station and pot stand; the fingertips, lid station and pot stand from shop stock; the arm's pedestal (not priced) | T1–T5, T9 | **$814.58** |
| **Optional:** a tool changer pair, only if the arm swaps tools; and a second 2F-85 (byu-vcl's cell has one) | T6–T8 | $6,484.00 |

The largest lines are:
- T1, $360: the pressure switch;
- R1, $301.60: the 4 in 316 bar for the adapter and the spigot ring;
- R24, $290: B′'s hydro-test rig;
- R6, $238.55: the C954 bar for the collar;
- T2, $226: the locked sensor.

## Build plan (twist collar; not the current plan)

### Manual now (January)

1. **Week 1: fit prints and measurements, before any metal is cut.**
   - Print in PETG on the lab's printers:
     - the adapter's lower half, with three steel dowels pressed in;
     - the collar;
     - the top 60 mm of the pot.
   - Check the twist, the lead-ins and the notch by hand.
   - Fit the printed adapter on the cone with the KF clamp. It won't seal, but it checks the clamp, the side
     port, the couplings and the collar's room.
   - Take the measurements in the list below on the same visit.
2. **Order the R lines** in [`BOM.md`](BOM.md) through ME Orders.
3. **Machine the parts** from the drawings ([`drawings/twist_collar_drawings.pdf`](drawings/twist_collar_drawings.pdf)) and
   the STEP files (`out/cad/`). Have a machinist check the drawings first.
   - **On the lathe:**
     - the adapter: B′'s program for the KF end and neck, then the socket, the female gland and the 30° mouth;
     - the spigot ring, leaving 0.5 mm on the spigot and the band;
     - B′'s end cap, puck and liner;
     - the collar's profile, and the lid.
   - **On the mill:**
     - the collar's three helical slots, 6.4 mm wide, with a 1/4 in end mill on a 4th axis or a rotary table;
     - its eight notches, and a tapped hole for the ferritic target screw;
     - with an indexer, the three radial pin holes in the adapter and in the lid, then press the pins in;
     - the lid's 1/8 NPT port.
4. **Weld, then finish:**
   - Weld the spigot ring to the tube (W2b) and the end cap (W3) in B′'s fixture.
   - Then, in soft jaws, finish-turn the spigot (80.0 f7, Ra 0.4) and the band, and cut the ring groove. The
     welding heat can no longer move the sealing surface.
5. **Test:**
   - Proof-test the pot with water at +1.2 bar for 10 min, with the lid as its closure, on B′'s rig through the
     lid's port. Then drain, dry and passivate, as B′'s procedure does.
   - Soap-test the lidded pot on the bench with argon at +0.3 bar, in through the lid's check valve.
   - Fit the adapter on the cone, and soap the KF joint, the adapter's joint and the welds at the run's +150 mbar.
   - Pump down, and check the rate of rise against 0.004 mbar/min.
6. **Run by hand:**
   - Use B′'s alarms (top 85 °C, bottom 150 °C) and the lanyard.
   - After a run, wait for the bottom thermocouple to read below 60 °C. Then vent, turn the collar, lower the
     pot, slide it out and fit the lid.

### Robot later

1. **Tooling and the cell:**
   - the fingertips for the 2F-85: PETG first, then 6061;
   - the lid station at the machine and the pot stand beside the pedestal (drawing sheet 5): a PETG fit print of
     the fork first, then 6061. Set the station's height from the KF face once sheet items 2 and 14 are measured;
   - the arm's pedestal, anchored to the slab where "[Where the arm goes in CB 154](#where-the-arm-goes-in-cb-154)"
     says (BOM line T9);
   - bond the station and the stand to the atomizer (T4), and ground the pedestal.
2. **Interlocks, into the UR's inputs:**
   - "vented", from the pressure switch (T1);
   - "locked", from the inductive sensor (T2);
   - "cool", from the spring-bracket thermocouple through its 4–20 mA transmitter, into an analog input (T3,
     T3b).

   The meter's top alarm also stops the robot.
3. **Program the cycle shown in the animation:**
   1. bring the tool in, open and 4.5 mm low;
   2. touch off upward in force mode, into the notches;
   3. close the gripper;
   4. twist, with a 9 N·m limit, following the helix down;
   5. drop another 12.5 mm (18.5 mm below seated) and slide out 260 mm, under the lid station;
   6. rise 180 mm to the lid, push up into its O-ring in force mode, and turn the collar 45° to lock it;
   7. lift 0.5 mm and slide 170 mm out of the fork, toward the arm;
   8. carry the lidded pot round the base to the pot stand's "full" nest, set it in, and let go.

   Refit: take the clean pot from the other nest, carry it to the lane 170 mm in front of the station, lower it to
   the slide height, slide it in under the station to the cone, rise, lock and let go. Between runs a person takes
   the full pot away to empty it, puts the next lid in the station and a clean pot in the stand.
4. **Find the pot every time.** The cone swings out with the cup, so once the cone is latched, the robot finds the
   collar with a force-mode touch-off or a fiducial on the adapter. How well the cone returns to the same place
   is measurement 13 (sheet item 8).
5. **Commission it in three steps:**
   1. run the cycle with the PETG pot;
   2. then with the steel pot, empty;
   3. then after a powder run, checking the pot-to-machine resistance and the rate of rise each time.

## Dimensions the twist collar needed (not the current plan)

*The measuring sheet now covers the catalog cup, so its item numbers have changed. This table and its "Sheet" column
refer to the twist collar's version of the sheet: `git show 4b624328:atomizer-collection-cup/robot/measuring_sheet.pdf`.*

**To take them, print the twist collar's [`measuring_sheet.pdf`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/4b624328/atomizer-collection-cup/robot/measuring_sheet.pdf)** (one Letter page, front and back, made by
`measuring_sheet.py` as it was at that commit). It puts the two that could change the design first (the clear room in
front of the cone, and the floor), then the rest in the order you meet them at the machine, then what a fixed arm's
base needs (items F1–F7, which replace 24 and 25 below), and last the stock-cup items, marked optional.

Items 1–14 are from the lab's records (the Dec 23 status comment on this issue). Items 15–28 are what this design
and the robot add; with the arm fixed in CB 154, items 24 and 25 now cover its base instead of the cart. "Sheet" is
the item's number on the measuring sheet, and "Now" is what the CAD assumes.

| # | Sheet | What | Why | How | Now |
|---|---|---|---|---|---|
| 1 | 5 | The size stamped on the KF clamp, and its width | It must fit under the side port. The adapter keeps B′'s neck for it. | Read the stamp. Use calipers across the clamp at the hinge and at the wing nut. | B′'s check used McMaster's 26.4 mm clamp |
| 2 | 7 | The centering ring's bore, and its O-ring | A 44 mm bore would leave a step inside the cone's 48.88. | Take the ring out at the next cup change. Use calipers on the bore and on the O-ring's section. | photo ~44 (low confidence); standard 49.4–50 |
| 3 | 6 | The cone flange's OD at three angles | The KF clamp's fit. | Calipers at 0°, 60° and 120°. | 75.89 |
| 4 | O1 | The stock cup's height, from the KF face to the bottom | The room under the cone. | Calipers or a tape, with the cup off the machine. | ~225 (the records); the folder's stock-cup model is 220 |
| 5 | O2 | The glass: OD, wall, length and stamp | Only for repairing the stock cup. | Calipers; photograph the stamp. | 96–100 OD, 5–6 wall, ~110 long (`../repair.md`) |
| 6 | O3 | The plates' seal grooves: ID, OD and depth | Only for the repair. | Calipers and a depth gauge. | `../repair.md` |
| 7 | O4 | The tie rods: thread and bolt circle | Only for the repair. | A thread gauge; calipers across opposite rods. | — |
| 8 | O5 | The valve: markings, bore and seat | Only for the repair. | Read the body; calipers. | DN65 butterfly (`../README.md`) |
| 9 | O6 | The splash plate: its size, and which way it faces | Only for the repair. | Calipers; photograph it in place. | — |
| 10 | O7 | The two "Splash Catching Plates" in the cabinet | Are they the cone shields? | Compare them with the training video. | — |
| 11 | O8 | The stock cup's mass | Handling the old cup. | A bench scale. | ~6 kg |
| 12 | 1 | The clear room in front of the cone, and where the hoses hang | The pot slides 260 mm forward, and the arm works in front of it. | Tape forward from the cone's axis, at 30, 120 and 210 mm under the KF face. Photograph the hoses with a scale. | ~160 mm clear from photos (B′'s M3); the design needs about 320 mm, or see the 160 mm case below |
| 13 | 8 | Whether the cone face is level, and whether it comes back to the same place when latched | The robot needs ±2 mm and ±1°. | A level on a KF blank clamped to the face. A dial indicator on a magnetic base on the frame, touching the flange's OD and face, read over five swing-out-and-latch cycles. | assumed level, repeatable to ±2 mm |
| 14 | 18 | Whether the spare blanks and clamps are KF-50 | The test blank (R16). | Read the stamps; calipers on the flange OD. | — |
| 15 | 2 | Floor (or mat) to the KF face, at the cup's axis and 300 mm in front of it | At 18.5 mm below seated, the pot clears the floor by 7.5 mm while it slides out. | A tape from the floor to the face; a straightedge and feeler gauges for the floor's flatness in front. | 240 (photo 243.7) |
| 16 | 3 | The couplings: their inner edge, their angle around the axis and their lowest point | The collar (r 55.5) clears them by 6.5 mm. | Calipers from the cone's neck to the couplings; photograph from below with a scale. | r 62–66, on the +x side, down to 70 under the face |
| 17 | 13 | Where the ultrasonic tower and its cable are | The left side of the room. | Tape from the cone's axis; the height of the cable's lowest loop. | "left" only |
| 18 | 10 | The chamber's front face and its underside, from the cone's axis | The lid station stands just in front of it, and the arm reaches over the station to the cone. | Tape horizontally (y) and vertically from the KF face. | y -120; underside 176 above the KF joint in the cup's CAD, 182 in the arm study (estimates) |
| 19 | 11 | The blue cabinet's front and its underside | It is behind the pot. | Tape. | 165 back; 175 above the floor |
| 20 | 12 | The base rails: their x positions, heights, and where their fronts end | The pot slides out between them. | Tape. | x -388 and +326; 110–175 above the floor; fronts at y -150 |
| 21 | 9 | Which way the cone swings out, and its path | The Ø111 collar hangs 40–75 mm under the KF face, and must clear the frame as the cone swings. | Swing the cone slowly, with a Ø111 cardboard ring taped around the stock cup at that height. | — |
| 22 | 4 | The side port's angle around the axis | The KF clamp's wing nut goes on the -x side, away from the couplings. | Photograph from below, with a protractor card on the flange. | — |
| 23 | 14 | Free room in front of the cone for the lid station | The station, with a lid in it, sits 120–210 mm above the KF face, 175–345 mm in front of the axis and 180 mm wide, on a post 240 mm left of the axis with a 200 × 200 mm foot. | Tape; look for anything on the chamber's front, the cone's latches and the floor there. | nothing there |
| 24 | F1–F4, F7 | Room for the arm's pedestal, and the structure round the atomizer (replaces the cart's parking area) | The arm is bolted down; [the base study](#where-the-arm-goes-in-cb-154) puts its base about 1.05 m out and 450 mm to one side of the cone, and its pedestal and parked arm need about 0.6 × 0.6 m of floor, and the pot stand a post 0.75 m further over. | Tape the free floor at the spots in sheet sketch S3; the walls and ceiling near the atomizer; ask Facilities about the slab (work order R4939); and tape the lid knob, latch, door and touchscreen from Mark A. | assumed clear; `params_r.ROOM`'s estimates |
| 25 | F5–F6 | Power and ground for the arm (replaces the cart's ground point) | The UR control box needs one single-phase outlet; the pedestal, the lid station and the pot stand must be grounded or bonded. | The nearest 120 V outlet and its circuit; meter from the nearest building ground to the atomizer's frame. | — |
| 26 | 15 | A free chamber port for the pressure switch | The "vented" interlock (T1). | Look for a spare 1/4 NPT or KF port on the chamber or its vent line. | — |
| 27 | 16 | A mounting point behind the pot for the thermocouple bracket | The "cool" interlock (T3). | Tape from the axis to the frame members behind the pot, 190–210 mm under the KF face. | — |
| 28 | 17 | A mounting point on the frame for the locked sensor's bracket | T2 has to face the collar's OD (r 55.5) at 45–75 mm under the KF face, 3 mm off it, and stay under 150 °C, so not on the adapter. | Tape from the axis to the nearest frame member at that height, on the -x side, away from the couplings. | — |

## Not done yet (twist collar)

- **CAM for the new parts:** there is none yet. The collar's helical slots need a 4th-axis program. The drawings
  ([`drawings/`](drawings/)) haven't been checked by a machinist.
- **Fatigue at weld W2b:** the FEA's 74 MPa peak there is elastic, at a sharp corner in the model. Give the weld
  a smooth toe, and look at it after the first runs that make shot.
- **Pressure stress in the adapter's and lid's bodies has no FEA.** The adapter's thermal stress has (above). The
  hand calcs cover the pins, the collar's slots and lip, and the ring's groove. A quick estimate puts the bodies'
  pressure stresses at about 1–2 MPa at +1.2 bar (the socket wall in hoop, the lid's 14 mm top as a plate).
- **The argon layer in the open pot:** how much air reaches the powder in the 5–8 s between the cone and the lid.
  Measuring it needs an O₂ sensor in a pot on the bench.
- **An argon nozzle over the lane,** for alloys that can take no air, isn't designed.
- **A heavy charge with the lid on:** with 1.6 kg of powder the lidded pot and fingertips are 0.3 kg over the
  2F-85's 5 kg form-fit rating (section 4). Up to about 1.3 kg is within it; past that, the fingertips and lid need
  lightening or the gripper a higher rating.
- **The pedestal and its anchors** aren't designed past the loads above, and the UR10e manual's own stand-load
  table should be checked before anything is built.
- **The arm's other steps** (furnace lid, latch, door, touchscreen) were checked for reach only: a tool pose at each,
  from a few approach directions, with no forces and no gripper or tool designed for them.
- **The real UR program:** this is a feasibility path, not a program, and nothing was run on the arm. The base's
  spot, the room and every part of the machine away from the cone are estimates (sheet items 10–13 and F1–F7).
- **Quotes:** none were requested, including a machining quote for the collar and a price for the pedestal.
  Nothing was ordered.
