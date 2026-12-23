# A collection cup a UR10e can take off and put back (#646)

The atomizer has been down since the Nov 13 cup failure (#269). Since the cup has to be replaced anyway, this
folder asks whether the replacement can be one that a Universal Robots UR10e can unclamp, carry away and refit
with nobody at the machine. It starts from the lab-built cup B′ in [`../README.md`](../README.md), and changes
only what a robot needs.

**Recommendation: concept 2, the twist collar.** It is a bayonet with a radial O-ring.
- **The adapter** keeps B′'s top half: the KF-50 flange, the 50.0 bore, the clamp neck and the 45° cone. Its
  bottom becomes a socket with a captive FKM O-ring inside it, and a screwed-on skirt ring carries three helical
  slots.
- **The pot's top** is a turned spigot that slides up into the socket.
- **The collar** turns on the pot under its shoulder. Turning it 30° runs its three pins up the slots, draws the
  spigot 5 mm through the O-ring and drops the pins into a pocket.
- **Nothing on the machine moves or needs air or power.** The arm pushes only the pot's weight and turns 2–4 N·m.
- **By hand it is a push and a 30° twist,** so it works in January with the same adapter.

The four concepts below are options for Sterling, not a fixed requirement. Concepts 3 and 4 are good by hand; 1
keeps B′ exactly as drawn.

## What a robot-removable cup has to do

These are the issue's six points, with the number each one is held to.

1. **Heat:** B′'s margins. With 816 g of shot (the Nov 13 charge), B′'s tri-clamp gasket peaks at 129 °C and its
   KF O-ring at 63 °C (`../analysis/out/thermal_summary.md`). A new joint at the same height must stay under its
   seal's continuous rating (FKM 200 °C), with nothing in the bore that can catch metal.
2. **Seal:**
   - **Pressures:** from `../params.py`. Pump-down reaches 0.010 bar abs; the pour runs at +0.15 bar; the relief
     valve opens at +0.8 bar; the design case is +1.2 bar (1.5 × relief).
   - **Leak rate:** Edison's rate-of-rise targets for the 10–20 L chamber are 0.04 mbar/min gross and
     0.004 mbar/min to purge well (`../edison/literature_high_final_design_check.md`). In 15 L the purge target
     is 1 × 10⁻³ mbar·L/s for the whole chamber.
   - **Each cup joint gets a tenth of that, 1 × 10⁻⁴ mbar·L/s.** A soap test at +0.3 bar shows about that much,
     and the chamber's own 5-minute rate of rise is the check on every run. An FKM O-ring that is seated and
     clean leaks by permeation only, about 10⁻⁷ mbar·L/s of oxygen, so the number is about a clean, undamaged
     seal, not about the elastomer.
3. **One arm, no loose parts.** The byu-vcl cell has **no compressed air** (byu-vcl PR 353,
   `notes/atomizer_automation.md`). The UR10e's flange sensor reads to **±100 N and ±10 N·m**, accurate to
   ±5.5 N and ±0.5 N·m (byu-vcl PR 578). So the arm should push less than about 60 N and turn less than about
   6 N·m, and anything on the machine side should be passive or electric.
4. **Something to grip,** a check that the pot is seated and sealed, and a payload inside the arm's and the
   gripper's ratings. byu-vcl's cell uses a Robotiq 2F-85: 85 mm stroke, 5 kg rated.
5. **Reactive powder:** the pot closes before it leaves the argon if the alloy needs it, it stays grounded,
   it is cool before release, and it is safe if the arm stops while carrying it.
6. **By hand first,** in January, with the same adapter.

## The room the robot has

Facts from the threads; nothing new was measured for this:
- **Height:** the cone's KF-50 face is 240 mm above the concrete (Gage, 2026-12-04). B′ is 210 mm long, so its
  pot clears the floor by 26 mm.
- **The only open side is the front, low** (DAL PR 189's whole-machine model and Gage's Dec 4 photos).
  - **Behind:** the blue cabinet is about 165 mm back, with its underside at z 175.
  - **Right:** the cone's two water couplings hang 62–66 mm from the axis, down to about 70 mm under the KF face.
    Their hoses loop to the floor, and one coupling has come loose before (later SOP drafts on PR 325's issue).
  - **Left:** the ultrasonic tower and its cable.
  - **Front:** no rail and no door.
- **The arm:**
  - In byu-vcl's layout its base sits 800 mm up: the MiR250's 300 mm, a 480 mm cabinet and a 20 mm plate. The
    pot is then 560–775 mm below the base.
  - The UR10e reaches 1300 mm. Its wrists are rated 54 N·m, and "you cannot use the full value" (byu-vcl).
  - Built after June 2021, it carries 12.5 kg (now sold as the UR12e); built before, 10 kg (byu-vcl PR 578).

## Four concepts

The numbers are from [`concepts.py`](concepts.py) (`out/concepts.json`). "Design" is +1.2 bar.

| | 1. Actuated tri-clamp | **2. Twist collar (recommended)** | 3. Spring yoke | 4. Latches |
|---|---|---|---|---|
| **What it is** | B′ exactly as drawn. The hand tri-clamp is replaced by a two-jaw V-clamp on the adapter that closes itself, spring-shut and opened by an actuator | Adapter with a socket and a captive radial FKM O-ring, plus a skirt ring with 3 helical slots. The pot has a turned spigot; a collar turns on it with 3 pins. A 30° turn draws the spigot 5 mm in, and the pins drop into a pocket | The pot's top flange slides sideways into a yoke under the adapter. Disc springs on 2 guide rods pull the yoke up, pressing the pot's flat face onto a face O-ring held in a dovetail groove in the adapter. A cam lever or an electric actuator lowers it | Three over-center draw latches on a ring fixed to the adapter. Their hooks pull a lip on the pot up onto a face O-ring in a dovetail groove |
| **Seal** | 3 in PTFE tri-clamp gasket, as B′ | radial O-ring (2.62 mm FKM, about 18 % squeeze, set by the groove, not by a clamp) | face O-ring (3.53 mm FKM) | face O-ring (3.53 mm FKM) |
| **Pressure force on the joint** (run / relief / design) | 97 / 519 / 779 N | 75 / 402 / 603 N | 83 / 443 / 665 N | 83 / 443 / 665 N |
| **What the clamp must give, and what it gives** | A PTFE gasket seals by being crushed. A hand on the wing nut gives 3–6 kN, from 1–2 N·m, and an actuator has to do the same: about 1 kN of band tension | Only the pressure and the pot: 650 N, on three Ø8 pins (4.3 MPa shear). The O-ring needs no axial force once in, and the helix draws it in (75–176 N) | 1.19 kN (475 N of O-ring squeeze, 665 N of pressure, the pot); springs set to 1.8 kN | 1.19 kN, 0.4 kN a latch; standard latches hold 1–2 kN each |
| **Air or power lost** | Holds if spring-closed. An air- or motor-closed clamp opens and drops the pot | **Holds**: nothing on the machine is powered. Under pressure the pins sit loaded in their pocket and can't be turned out | Holds: the springs close it | Holds: over-center |
| **Misalignment it takes** | ±1.5 mm: the jaws pull the flanges into line | ±2 mm and ±1° with the arm in force mode. Lead-ins: a 20° chamfer on the socket mouth, a nose on the spigot, and slot mouths that catch ±6° | ±3 mm: the pot slides in against a V-stop | ±3 mm: the hooks catch the lip |
| **Powder on the seal** | The gasket's top faces up on the pot, so powder lands on it. Blow it off at the stand | The O-ring is on the machine, facing in, and nothing lands on it. The spigot's band is vertical: wipe it at the stand | The O-ring faces down and stays clean. The pot's flat face (up) is blown off | as 3 |
| **What the arm does** | Lift the pot and hold it while the clamp closes; reverse to remove | Lift 25 mm in force mode (under 60 N), turn the collar 30° (2–4 N·m), let go. Reverse to remove: the helix pushes the pot out of the O-ring | Slide the pot into the yoke and let go; the actuator lifts. The simplest arm motion | Hold the pot up and flip three levers with a finger. That needs two arms or a pre-catch |
| **By hand (January)** | yes: the hand tri-clamp on the same flange | yes: push up, turn 30° | yes: slide in, flip the cam | yes: three latches |
| **Room** (240 mm, couplings at r ≥ 62 mm) | the jaws and actuator stick out about 120 mm on one side, near the KF clamp and the side port | joint as B′'s (42 mm under the KF face); nothing wider than r 56 mm | the rods and springs sit at r ≈ 55–60 mm, at the couplings' height | the latches reach r 70–110 mm: they must miss the couplings |
| **Same adapter for both** | yes (B′'s) | yes (the new adapter, used by hand and by robot) | yes | yes |
| **Parts and cost** (catalogue lines being priced; the BOM comes later) | B′'s $1,228, plus a custom clamp mechanism and an actuator. No catalogue clamp found yet | B′'s machining, with the adapter from 4 in bar as before, plus a 4.5 in skirt ring cut on a 4th axis (or printed in 316L) and a collar. No air or valves | B′'s machining, a yoke, 2 rods, disc springs, and a cam or an electric actuator | B′'s machining plus 3 latches, about $20–60 each |
| **Main risk** | Building an automatic tri-clamp is a project of its own, and it needs air or a strong actuator at the cone. The gasket is loose on the pot | A new seal and mechanism, and the slots need a 4th axis. Pins galling in the slots: use hardened pins and a galling-resistant ring | The spring load is a pinch hazard; there are more moving parts; the rods sit next to the couplings | One arm can't do it; the latches are near the couplings |

**Also looked at, and dropped:**
- **An automatic KF clamp at the cone, swapping the whole cup.** It would open the chamber's only seal on
  every run, its centering ring is a loose part, and the side port 12.4 mm above the face leaves no room for an
  actuated clamp body. B′ keeps that joint made up between runs, which is right.
- **Contained-transfer valves and ports** (split butterfly valves, rapid transfer ports). These are the pharma
  standard for a container that docks and leaves sealed. They put a disc in the bore, which is what burned on
  Nov 13, and they add a valve's height to a stack that has 240 mm in all.
- **A Storz-style quarter-turn coupling,** whose two halves rotate on a face gasket. It is the right
  mechanism, but its gasket and bore steps aren't made for vacuum or for falling shot. Concept 2 is the same idea
  with a vacuum seal and a clean bore.

## Why the twist collar

- **It is the only concept one arm can do without air,** pushing and turning well inside the flange sensor's
  range.
- **It holds when everything is off,** and it can't be undone while the chamber is pressurized.
- **The seal doesn't depend on clamp force.** A radial O-ring's squeeze is set by the groove. Getting the pins
  into their pocket is the whole check that the pot is seated, and the chamber's rate of rise checks the seal.
- **The pot never turns against the O-ring.** The collar turns; the pot body is keyed to the skirt and only
  slides.
- **The same collar does three jobs:** it is the gripper's handle, a person's grip, and what locks the lid for
  carrying the pot under argon. The lid has the same socket and slots as the adapter.

Still to come in this folder: the CAD and interference sweep, the thermal and hand checks, the BOM, the build
plan and the animation, then the answer to build B′ now, build this now, or repair the stock cup.
