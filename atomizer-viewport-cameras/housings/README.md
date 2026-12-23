# Housings for the three viewport cameras

Printed housings for the rePowder's three camera units (#147), drawn in CadQuery from Gage Erickson's measurements of
21 December ([readings](../measure/2026-12-21-photos/README.md)) and changed twice on 22 December after Gage's reviews.
First: one camera at the front, square to the window, with nothing screwed into the LED ring; and a Camera Module 3
on a magnetic arm over the lid window. Then, for printing the front and door casings: the lip that reached down the
side of the LED ring is gone, their STEP files hold only the printed parts, and each casing's bottom and top have a
print file of their own, the front's TPU sleeve a body of its own ([Printing](#printing-the-front-and-door-casings)).
Later that day the front's HQ Camera was redrawn to Raspberry Pi's drawing, and the plate given a hole and a slot for
its mount ([The HQ Camera in the front casing](#the-hq-camera-in-the-front-casing)). Then the front went back to **two
cameras** (Sterling, 22 December): a Camera Module 3 Wide square to the glass, and the HQ Camera on a cradle that tilts
so it can be aimed at where the stream lands ([Front](#how-each-one-goes-together)). The one-camera casing is kept in
[`exports/one-camera/`](exports/one-camera/) as a fallback. On 23 December the top unit's screen became the
**Raspberry Pi Touch Display 2, 5 in** that is already on the melt chamber Pi and running its live view (Sterling): its
box on the cabinet top was redrawn around the door casing's bezel, and the 2.8 in box is kept in
[`exports/top-2in8/`](exports/top-2in8/) as a fallback ([The top unit's screen](#the-top-units-screen)). Later that day
the box was redrawn around a **Raspberry Pi Active Cooler** for that Pi (Sterling): 3 mm deeper, with a grille and
funnel in the back that feed the fan, and louvers in the left wall that let the warm air out backward
([Cooling](#cooling-the-raspberry-pi-active-cooler)). The box works without the cooler too. Then came Gage's review
of the same day ([below](#gages-review-23-december)). In the front, the HQ now sits 6 mm higher and tilts about an
axis through its cradle, so the plate's only opening is the spigot's bore. The cradle is one flat print with one
clean arc slot. In the top screen's box, the magnet pockets open on the foot's inside, and the four bosses take
screws. Gage's second review that evening ([below](#gages-second-review-23-december)) brought back the cradle's round
tube, now resting in a half-circle holder on the plate, centered the TPU sleeve on the spigot, and routed the Camera
Module 3 Wide's ribbon away from the HQ ([The Wide's ribbon](#the-wides-ribbon)).
Each housing is built around its parts' published drawings: Raspberry Pi 5, HQ Camera, Camera Module 3, Touch
Display 2 (5 in), Raspberry Pi Active Cooler, and the Elecrow 5 in HDMI display.

| Unit | Window | Holds on by | Camera | Display |
|---|---|---|---|---|
| **Front** | the front port (DN100), through AMAZEMET's LED ring | a 12-sided spigot in a TPU sleeve in the ring's hole, and the plate on the ring's face; no screws, and nothing down the ring's sides | Camera Module 3 Wide, square to the glass; HQ Camera M12 + 16 mm lens on a cradle that tilts −10° to +25° | Elecrow 5 in HDMI |
| **Door** | the door window (DN40) above the stack ("back viewport") | a skirt over the window's nut and 4 magnets on its face | Camera Module 3 Wide | Touch Display 2, 5 in |
| **Top** | the lid window | a Neoteck 176 lb on/off magnetic base in a printed dock on the blue cabinet, its two arms, and a 3/8 in rod in its clamp | Camera Module 3 (standard lens), turned over in its pod | Touch Display 2, 5 in, sideways, in a box at the cabinet top's front edge, on Raspberry Pi's 500 mm camera cable; the Pi has an Active Cooler |

| Front | Door | Top |
|---|---|---|
| ![](renders/front_unit_assembly.gif) | ![](renders/door_unit_assembly.gif) | ![](renders/top_unit_assembly.gif) |

![All three on the machine model](renders/overall.png)

| Front, cut through the HQ Camera's axis | Door, cut through the window's axis |
|---|---|
| ![](renders/front_section.png) | ![](renders/door_section.png) |

![How the front unit's HQ Camera tilts](renders/front_tilt.png)

## Files

| | |
|---|---|
| [`exports/print/`](exports/print/) | **the print files**: one STEP for each casing's bottom (the box) and top (the bezel), the front's tilting HQ cradle, and the top screen's box (`top_screen_bottom.step`) and bezel (`top_screen_top.step`, the same part as `door_top.step`), laid on the bed the way it prints; see [Printing](#printing-the-front-and-door-casings) |
| [`exports/front_unit.step`](exports/front_unit.step), [`door_unit.step`](exports/door_unit.step) | each casing assembled, printed parts only (box, TPU sleeve, HQ cradle and bezel; box and bezel), named and colored. Imports into Onshape or any CAD |
| [`exports/one-camera/`](exports/one-camera/) | the fallback: the one-camera front casing's bottom, for the HQ Camera M12 (`front_bottom_1cam_hq.step`) or a Camera Module 3 (`front_bottom_1cam_cm3.step`), with the same sleeve; its top is `front_top.step` |
| [`exports/top_unit.step`](exports/top_unit.step) | the top unit with its bought parts too (Neoteck base, rod, camera, Pi 5 with its Active Cooler, the 5 in Touch Display 2, and the camera cable's center line) |
| [`exports/top-2in8/`](exports/top-2in8/) | the fallback: the 2.8 in display's box and bezel of 22 December (a STEP with its Pi and screen, and the two STLs), unchanged |
| [`exports/stl/`](exports/stl/) | one STL per printed part, in print orientation (GitHub shows them in 3D) |
| [`exports/parts.json`](exports/parts.json) | sizes, volumes, the measurements used, the overlap check and the lid's swing past the top unit |
| [`housings.py`](housings.py) | the model: every measured number in `MEAS` with its source; design choices as named constants |
| [`animate.py`](animate.py) | the GIFs, stills and sections, on the machine model in [`viz3d/`](viz3d/) |
| [`camera_views.py`](camera_views.py) | `renders/front_views.png`: what the front unit's two cameras see in each stack set-up (numbers in `front_views.json`); `renders/camera_views.png`: the top unit's camera; `renders/top_screen_orientation.png`: its picture on the 5 in screen, sideways and upright |
| [`tilt_views.py`](tilt_views.py) | `renders/front_tilt.png`: the HQ Camera's tilt, in section, the cradle's tube in its holder, and the 9 o'clock wall |
| [`print_views.py`](print_views.py) | `renders/print_files.png`: what is in each of the front and door casings' STEP files |
| [`cable.py`](cable.py) | the top unit's camera cable: its route from the Pi to the pod, its length against Raspberry Pi's 500 mm cable, the other ways it could go, and the arm's load ([`exports/cable.json`](exports/cable.json)) |
| [`cable_views.py`](cable_views.py) | `renders/cable_route.png`: the cable's route, from the side and from the operator |
| [`airflow.py`](airflow.py) | `renders/top_screen_airflow.png`: the Active Cooler's air through the top screen's box |
| [`hq_fit.py`](hq_fit.py) | `renders/hq_fit.png`: how the HQ Camera M12 sits in the one-camera casing's bottom (the fallback) |

## Printed parts

| Part | Size (mm) | Material | Print | ≈ g |
|---|---|---|---|---|
| [front_box](exports/stl/front_box.stl) | 138 × 138 × 77 | PETG, black | standing on the spigot (18 mm under the plate), supports under the plate and inside the spigot | 168 |
| [front_sleeve](exports/stl/front_sleeve.stl) | 65.4 across flats × 14 | TPU 95A | with the box (a body of `front_bottom.step`, starting 2 mm up the spigot), or alone, upright | 4 |
| [front_hq_cradle](exports/stl/front_hq_cradle.stl) | 74 × 43 × 33.5 | PETG, black | as drawn: its ring, the tube's underside and the lever's foot on the bed, the lever standing up; no supports | 11 |
| [front_bezel](exports/stl/front_bezel.stl) | 135 × 109 × 18 | PETG, black | face down | 80 |
| [door_box](exports/stl/door_box.stl) | 154 × 104 × 46 | PETG, black | standing on the skirt (12 mm under the back), supports under the back | 115 |
| [door_bezel](exports/stl/door_bezel.stl) | 154 × 102 × 19 | PETG, black | face down | 76 |
| [top_dock](exports/stl/top_dock.stl) | 91 × 67 × 14 | PETG | flat | 28 |
| [top_camera_pod](exports/stl/top_camera_pod.stl), [lid](exports/stl/top_pod_lid.stl) | 32 × 53 × 18, 32 × 32 × 5 | ASA | front face down, supports under the rod socket; lid flat | 17 |
| [top_screen_box](exports/stl/top_screen_box.stl) | 154 × 107 × 57.5 | PETG | on its back, walls up; no supports (the funnel leans 25° and the louvers 45°) | 128 |
| [top_screen_bezel](exports/stl/top_screen_bezel.stl) | 154 × 102 × 18.5 | PETG | face down; the same part as door_bezel | 76 |

About 554 cm³ in all, about 700 g solid (the front and door casings 357 cm³, about 450 g). The largest parts are
the door box (154 × 104 mm) and the top screen's box (154 × 107 mm), so everything fits an A1 mini's 180 mm bed as well as the H2D's. The one-camera fallback's
boxes are in [`exports/one-camera/`](exports/one-camera/) (138 × 138 × 63, about 150 g each).

## Printing the front and door casings

![What is in each STEP file of the front and door casings](renders/print_files.png)

Print from [`exports/print/`](exports/print/). Each file is one print, already the right way up, centered and on the
bed:

| File | What it is | Bodies | Lies on the bed | Supports |
|---|---|---|---|---|
| [`front_bottom.step`](exports/print/front_bottom.step) | front casing's bottom: the box | `front_box_PETG` and `front_sleeve_TPU`, the sleeve on the spigot where it goes, centered on its length | standing on the spigot; the sleeve starts 2 mm above the bed | under the plate, and inside the spigot |
| [`front_top.step`](exports/print/front_top.step) | front casing's top: the bezel that holds the 5 in screen | `front_bezel_PETG` | face down | none |
| [`front_hq_cradle.step`](exports/print/front_hq_cradle.step) | inside the front casing: the HQ Camera's tilting cradle | `front_hq_cradle_PETG` | as drawn, on its ring, tube and the lever's foot | none |
| [`door_bottom.step`](exports/print/door_bottom.step) | door casing's bottom: the box | `door_box_PETG` | standing on the skirt | under the back |
| [`door_top.step`](exports/print/door_top.step) | door casing's top: the bezel that holds the Touch Display 2 | `door_bezel_PETG` | face down | none |
| [`one-camera/front_bottom_1cam_hq.step`](exports/one-camera/front_bottom_1cam_hq.step), [`_1cam_cm3`](exports/one-camera/front_bottom_1cam_cm3.step) | the fallback: the one-camera casing's bottom, for the HQ Camera M12 alone or a Camera Module 3 alone; its top is `front_top.step` | as `front_bottom` | as `front_bottom` | as `front_bottom` |

**The TPU sleeve is a body of its own.** A slicer loads each body of a STEP file as a part of one object, named as in
the table, so in Bambu Studio right-click `front_sleeve_TPU` in the object list and set its filament to TPU. On the
H2D (two nozzles) the box and the sleeve then print together, PETG on one nozzle and TPU on the other, and the sleeve
comes off the bed already on the spigot. On a one-nozzle printer, print the sleeve alone from
[`front_sleeve.stl`](exports/stl/front_sleeve.stl) and slide it onto the spigot; its bore is the spigot's size, so it
is a snug fit. Leave 2 mm of bare spigot at each end. Printed with the box, the sleeve starts 2 mm above the bed: its
first layer builds out from the spigot's wall, and its lower outer edge is chamfered 45° (0.8 mm), so it needs no
support there. Check that corner in the slicer's preview before printing.

The two bodies touch along the spigot and don't overlap (`print_files` in `parts.json`). Read back with
OpenCASCADE's STEP reader, the one Bambu Studio, OrcaSlicer and PrusaSlicer use to import STEP, `front_bottom.step` has
two solids named `front_box_PETG` and `front_sleeve_TPU`. Bambu Studio's own command line doesn't take STEP files, so
the import was not tried in Studio itself.

Bambu Studio and OrcaSlicer import STEP directly. Other slicers can take the STLs, which are in the same print
orientation.

## How each one goes together

**Front.** Two cameras (Sterling, 22 December): the unit's main job is to show where the melt stream lands, and
square to the glass the HQ's 16 mm lens alone only just caught that spot in one stack set-up and missed it in the other
two. Nothing screws into the LED ring, and nothing reaches down its sides:

- A **12-sided spigot** reaches 18 mm into the ring's 12-sided 65 mm hole, which keys it so it can't turn. The ring's
  face dishes 6 mm toward the hole, so the spigot's last 12 mm are in the hole. A 14 mm **TPU sleeve** sits on the
  spigot, centered on its length with 2 mm of bare spigot at each end and 45° chamfers round both outer ends. It is
  0.2 mm a side bigger than the hole, so it grips (over about 10 mm, the dish's depth being an estimate) without
  marking the soft plastic.
- The 12-sided **plate** (138 mm across flats) sits on the ring's 140 mm face, clear of the switch pod at 3 o'clock and
  of the furnace foot, which touches the ring's back edge at 12 (D = 0).
- **The port slopes, so the unit's weight holds it on**: about two thirds of it presses the plate onto the ring's
  face, and the spigot takes the rest. It would only tip off with its center of mass more than 60 mm out from the
  ring's face; with both cameras it is about 40 mm out (about 470 g in all, with the Pi and screen; 36 mm before the box
  got 5.5 mm deeper in the review). To take it off, pull it straight out.

Inside, side by side in the spigot:

- **Camera Module 3 Wide**, square to the glass, 11 mm toward 3 o'clock. It screws (four M2 self-tapping screws, from
  the lens side) onto four bosses on a bridge from the spigot's 3 o'clock wall. Its lens stops 1 mm inside the spigot's
  end, 18 mm from the glass, so the unit can still be set down on its spigot. Its ribbon plugs into the back of the
  board and leaves toward 6 o'clock, away from the HQ ([The Wide's ribbon](#the-wides-ribbon)).
- **HQ Camera M12** with the 16 mm lens, 13 mm toward 9 o'clock, on a printed **cradle** that tilts it toward 12 or
  6 o'clock about a level axis. The cradle is one flat piece:
  - a 9 mm **ring** round the HQ's lens mount, with four bosses the board screws onto from behind (M2.5 self-tapping);
  - a 12 mm **round tube** on the tilt axis, from the ring out to the casing's 9 o'clock wall. It rests in an
    open-topped **half-circle holder** on the plate, 0.35 mm clear all round its lower half, which carries the
    cradle's weight and lets it turn;
  - a 6 mm **lever plate** against the inside of that wall, holding two M3 heat-set inserts.

  The tilt axis runs through the ring, 5 mm in front of the board, near the middle of the lens mount. So the HQ turns
  about its own middle, and nothing of it swings down onto the plate. Two screws through the wall hold the cradle:
  - an **M3 × 8 button-head screw** into the lower insert, on the axis, is the pivot;
  - an **M3 thumbscrew through an arc slot**, 22 mm above the axis, into the upper insert, sets the tilt and locks it.
    Loosen it, slide it along the slot while watching the screen, and tighten it. Raised ticks beside the slot read
    the tilt every 5° (long ones every 10°), from −10° to +25°. The thumbscrew's head is the pointer, and
    [the figure](renders/front_tilt.png) shows which end is which.

  The tube turns in its holder, and the two screws through the wall keep it there. When the thumbscrew is
  tightened, it clamps the lever to the wall.
  - The HQ sits with its tripod tab toward 12 o'clock, so its picture comes out upside down: rotate it 180° in
    software (picamera2's `Transform(hflip=1, vflip=1)`, which costs nothing).
- **The tilt it needs** (`renders/front_views.json`), aiming at where the stream lands in the model: **−7.5°** in the
  8 October set-up (how the lab runs the stack now; the casing is drawn at this angle), **+14°** in the training
  set-up and **+18°** in the 6 October one. The range, −10° to +25°, covers all three with room either way. If the port's 41° was
  read off the ring's face and its axis really rises 49°, the camera looks further down into the chamber and each
  angle is about 6° higher (−1.5°, +19.5° and +24°), still inside the range. At +24° the ring's hole, drawn in its
  worst case, would cut about 6% off the HQ's picture, at its top corners. The landing spot, at the center, stays
  clear. On 5 November, on the October model
  (port at 21.6°), the estimate was 24° down to 5° up; Gage's 41° is what moved it.
- **Focusing the HQ:** its lens sits about 13 mm inside the spigot's open end. Lift the unit off the ring, turn the lens with a
  fingertip through the spigot, put the unit back and look at the screen; or focus it on the bench first, at the
  distance it will work at (lens to landing spot: 237 mm in the 8 October set-up, 164 to 171 mm in the others). Each
  set-up needs its own focus, so refocus when the tilt changes.
- The **Pi 5** and its Active Cooler sit on four M2.5 inserts above both cameras, USB-C out through the bottom wall,
  and the **5 in HDMI screen** in the bezel closes the box with four M3 screws into inserts. The box is 14 mm deeper
  than the one-camera casing's (5.5 mm more than before the review), so the Pi clears the HQ's tripod tab and
  connector at +25°. The inserts are on the holes of Raspberry Pi's drawing, which are 10 mm off the board's center
  toward its USB-C end. Since the review they are centered on the casing, so all four bosses stand on the plate (two
  used to overhang the spigot's bore), and the board sits 10 mm toward 3 o'clock with the USB-C opening moved along
  with it. The Pi and its cooler are drawn to Raspberry Pi's drawings (`pi5_front()`): the cooler's top is 6.7 mm
  from the screen's back.

**To put it together** (the [front GIF](renders/front_unit_assembly.gif) shows each step):
1. Plug the Wide's ribbon (the Standard end of a Standard–Mini cable) into the Wide, then screw the Wide onto its
   bosses through the spigot, its connector toward 6 o'clock.
2. Lay the ribbon along the spigot's 6 o'clock wall and across the plate toward the 6 o'clock wall, and tape it to
   the plate.
3. Press the two M3 inserts into the cradle's lever and screw the HQ onto the cradle.
4. Lower the cradle in from the top, its tube into the half-circle holder and its lever against the 9 o'clock wall.
5. From outside the wall, put in the pivot screw and the thumbscrew.
6. Plug both ribbons into the Pi: the Wide's into CAM/DISP 0, over the Pi's 6 o'clock edge with a 45° fold, and the
   HQ's into CAM/DISP 1. The Pi's camera sockets are on its top face, so each ribbon loops up past the Pi's edge.
   Plug the screen into micro-HDMI 0; a plug in micro-HDMI 1 would sit where the Wide's ribbon comes up.
7. Screw the Pi on, then the bezel.

#### Gage's review, 23 December

Gage found it hard to see how both cameras fit, and some geometry looked unnecessary or complicated. Both were fair:

- **The odd opening in the plate.** The HQ tilted about its board's front face. At the ends of the range its lens
  mount and tripod tab swung below the plate, so a 51 mm circle and a notch were cut into the plate and the spigot's
  top. That is the irregular opening in Gage's screenshot. Now the axis runs through the cradle's ring, 5 mm in front of
  the board, and the HQ sits 6 mm higher. Nothing comes within 1.4 mm of the plate at any tilt, so the opening is just
  the spigot's 12-sided bore.
- **Parts that weren't needed.** The cradle's tube ran in an open-topped U bearing on the plate, out to a flag-shaped
  sector plate. The arc slot was drilled as 25 overlapping holes. Now the cradle is a ring, a straight arm and a lever
  plate, printed flat. It hangs from the wall on the pivot screw and the thumbscrew, with no bearing, and the slot is
  one smooth arc. (The round tube and a simpler holder came back in the [second review](#gages-second-review-23-december).)
- **Two of the Pi's bosses overhung the spigot's bore**, so they would have printed over a hole. The Pi's holes are
  now centered on the casing, and all four bosses stand on the plate.
- **The plate's corners at 12 and 6 o'clock** stick out past the box. These stay: the plate needs its full 12 sides
  to sit flat on the ring's face.
- **The tilt and collisions** were checked again (see [Checks](#checks)): no overlaps from −10° to +25°, and the
  nearest anything comes is 1.25 mm. The range was −15° to +25°. No set-up needs less than −7.5°, and −10° keeps the
  box 5.5 mm shallower than −15° would.

#### Gage's second review, 23 December

- **The TPU sleeve wasn't centered on the spigot.** Across the spigot it was: read back from `front_bottom.step`,
  both bodies are centered on the same axis. Along it, it wasn't: it ran from the spigot's end to 6.5 mm short of
  the plate. Now it is 14 mm long and centered on the spigot's 18 mm, with 2 mm of bare spigot at each end and 0.8 mm
  45° chamfers round both outer ends, the one at the spigot's end as a lead-in. In `front_bottom.step` it starts 2 mm
  above the bed (see [Printing](#printing-the-front-and-door-casings)).
- **The cradle's round form and the half-circle holder are back.** The flat arm is a 12 mm round tube again, on the
  tilt axis, from the lever plate into the ring's 9 o'clock side. It rests in an open-topped half-circle holder on
  the plate, 5 mm thick and 0.35 mm clear, whose arms reach 1 mm above the axis, so the tube can't drop out of it but
  lifts straight out. The holder carries the cradle's weight, so the two screws through the wall no longer hold it
  up. The ring is 2 mm thicker (9 mm), so its underside, the tube's underside and the lever's foot are one plane and
  the cradle still prints flat with no supports. Its outer bottom edge is chamfered 45°, which keeps it 1.37 mm off
  the plate at +25° (the [middle of the tilt figure](renders/front_tilt.png) is a slice through the holder).
- **The Wide's ribbon** leaves toward 6 o'clock and is now routed along the 6 o'clock side, at least 6.97 mm from the
  HQ and its cradle ([below](#the-wides-ribbon)).
- **Also fixed:** a corner of the Wide's bridge poked 0.75 mm out through the spigot's wall at 2 o'clock, where the
  longer sleeve now sits, so the bridge is trimmed to the spigot. The vents in the 6 o'clock wall of both front boxes
  (two cameras and one) cut only 1 mm into the 2.4 mm wall, so they didn't go through; now they do.

#### The Wide's ribbon

**Which way it attaches.** The Camera Module 3's ribbon connector is on the back of the board, at the edge farther
from the lens (Raspberry Pi's drawing). In the front casing that edge faces 6 o'clock, so the ribbon leaves the board
flat, heading toward 6 o'clock, about 3 mm behind the board, inside the spigot.

**Would it get in the way of the HQ?** Run straight up the bore toward the Pi, yes: at +17.5° to +20° the HQ's board
would come within 1.7 mm of it, too close for a ribbon that never lies exactly where it is drawn. So it goes the other
way, along the 6 o'clock side, which is behind both lenses and away from the HQ:

1. out of the connector toward 6 o'clock, then folded up along the inside of the spigot's 6 o'clock wall;
2. folded over at the spigot's top and laid across the plate toward 6 o'clock (tape it down);
3. folded up beside the box's 6 o'clock wall to the Pi, then over the Pi's 6 o'clock edge with a 45° fold into
   CAM/DISP 0, which is on the Pi's top face.

The model draws it (`cm3_wide_ribbon`, amber in the [GIF](renders/front_unit_assembly.gif) and the sections), 16 mm
wide, as far as the Pi's height: 82 mm. The rest, over the Pi's edge and into the socket, isn't drawn. In the tilt
sweep from −10° to +25° it stays at least 6.97 mm from the HQ and its cradle (nearest at +20°, the cradle), and
neither camera can see it. A 200 mm Standard–Mini cable uses about 130 mm of its length; fold the rest flat on the
plate in a Z and tape it. Keep micro-HDMI 1 empty (the screen on micro-HDMI 0): a plug there would sit where the
ribbon comes up.

### The HQ Camera in the front casing

The front casing is drawn for the **HQ Camera, M12 version** (PiShop, on ME Order 13653 with the Commonlands CIL160
16 mm lens), to the "Physical specification" page of Raspberry Pi's
[product brief](https://datasheets.raspberrypi.com/hq-camera/hq-camera-product-brief.pdf) (February 2025): a 38 × 38
board with four M2.5 holes 30 mm apart, and on its front a **34.8 mm round aluminum mount**, 10.64 mm deep, with a
**1/4-20 tripod tab** 13.97 mm wide that hangs 12.2 mm below the board. In the two-camera casing the mount drops through the cradle's ring (36.4 mm hole) and the tab through its slot,
toward 12 o'clock. The lens's length (about 13.5 mm past the lock ring, estimated: Commonlands gives no length in
text) is the number to check. In the one-camera fallback the plate itself has the hole and the tab's slot
([`hq_fit.png`](renders/hq_fit.png)).

The original **C/CS-mount HQ Camera** has the same board and holes but does not fit this casing: its 36 mm focus
ring (14.4 mm deep) is wider than the plate's hole, and its lenses are long enough to reach the glass (the 16 mm
C-mount lens is 39 × 50 mm, on a 5 mm adapter). `hq_camera(False)` draws it; with that lens the camera would have to
sit about 30 mm further from the ring, in a taller casing.

**Door.** A skirt (78.8 mm bore) slips 12 mm over the window's DN40 nut and centers the unit. Four 8 × 3 mm N52
magnets in the back wall sit on the nut's face, outside the PTFE ring. A shallow recess clears the PTFE ring. The
Camera Module 3 Wide sits on the window's axis, its lens 1 mm into the nut's opening. The Pi 5 screws onto the Touch
Display 2's back, as Raspberry Pi intends, and the bezel closes the box. The box is offset 12 mm toward the door's front
edge and 7 mm up, so that, seen along the axis, it clears the hinge plate (27 mm from the nut), the furnace (34.6 mm
above it) and the stack's flange (8 mm below it). Take it off before opening the door.

**Top.** The arm is Gage's pick, a **Neoteck 176 lb magnetic base for dial indicators**
([Amazon B08ZC5PCN4](https://www.amazon.com/dp/B08ZC5PCN4), $31.99 on 22 December): an on/off magnet, a 5 in lower arm
and a 4.5 in upper arm, and a clamp for 3/8 in (9.52 mm) indicator stems. Its 176 lb needs steel at least 30 mm thick;
on the cabinet's sheet steel it holds far less, which is still plenty for a 60 g camera. Its arms reach about 280 mm,
and the camera has to be 370 mm (level) from the base, so the clamp holds a **3/8 in steel rod, 10 in long**, with the
camera pod on its end. The Pi and screen stay by the arm's base, at the cabinet top's front edge, so that **Raspberry
Pi's own 500 mm camera cable** reaches the pod (see [The top unit's camera cable](#the-top-units-camera-cable)). To put
it together:

1. Set the printed dock on the cabinet top at its front-left corner, where Gage pointed (1603 mm off the floor). Four
   magnets in its underside hold it. It is a U of three walls with no floor, so the base's magnet sits on the steel.
2. Slide the base into the dock from the front and switch the magnet on.
3. Put the rod through the clamp and the pod on the rod's end; an M3 set screw (into a heat-set insert) holds the pod.
   The Camera Module 3 goes in the pod upside down, its connector toward the rod, so its cable leaves through the lid's
   slot on the rod's side. Turn its picture 180° in software (`--rotation 180`, or `Transform(hflip=1, vflip=1)` in
   picamera2).
4. Aim the camera at the window and lock the arm's knob. The pod's lens should be about 200 mm from the window, on
   the line through it to the melt: 68° below level, 23° off the window's normal.
5. Build the screen box ([below](#the-top-units-screen)) and stand it beside the dock, facing the operator, its foot
   against the cabinet top's front edge; four magnets in its foot hold it. Plug Raspberry Pi's 500 mm camera cable
   into CAM/DISP 0 and run it up out of the slot in the box's top, under the arm's clamp and along the top of the rod
   to the pod. Tape it to the rod in two or three places.

The furnace lid swings sideways about a front-to-back hinge. In the model it opens past the arm, rod, pod and cable
with at least 79 mm to spare, the rod being nearest at 45° open, so the arm can stay put while the crucible is loaded.
It passes the screen box by 52 mm; the dock comes nearest, 34 mm at 60°. Check that on the
machine before the first run. If it does need to come off, switch the magnet off and lift the base out of the dock: it
goes back in the same spot, aimed as before, as long as the knob stays locked.

### The top unit's screen

| From the operator's side | From behind, on the left: the Active Cooler's grille in the back and louvers in the left wall, the USB-C hole, the camera cable out of the top |
|---|---|
| ![](renders/top_screen.png) | ![](renders/top_screen_back.png) |

The screen is the **Raspberry Pi Touch Display 2, 5 in** (720 × 1280, portrait by default), the one on the melt
chamber Pi now. Its box is drawn to Raspberry Pi's product brief
([PDF](https://datasheets.raspberrypi.com/display/touch-display-2-product-brief.pdf)) and the Pi 5's mechanical drawing
([PDF](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf)). The bezel is the door casing's,
unchanged: `top_screen_top.step` is the same solid as `door_top.step`. The box is new: the bezel's outline, 27 mm
deep (24 before the Active Cooler), with a foot that reaches 30.5 mm in front of the screen. The Pi 5 screws onto the display's stand-offs as Raspberry
Pi intends, with its USB and Ethernet end toward the display's portrait bottom (as on the melt chamber Pi in the
22 December photos: its USB-C end toward the display's own connector). Its four holes take **M2.5 × 16 male-female
hex stand-offs** (5 mm across flats) in place of the display's four screws. Four bosses in the box's back reach to
0.2 mm short of the stand-offs' ends. An **M2.5 × 12 screw** goes through each boss into its stand-off, from a
counterbore in the back (Gage, 23 December: the bosses had no holes for screws). The box, the Pi and the screen are
then one piece, and the box holds the display against the bezel. The bosses stop behind the cooler's top, so they no
longer need cutting back round its push pins and FAN socket. In the model the stand-offs come 0.1 mm from the cooler's
heatsink, at its lobes round the push pins; check that on the real parts.

- **Sideways (landscape), not upright.** The Camera Module 3's picture is 16:9. Sideways it fills the 1280 × 720 screen;
  upright it is a 720 × 405 band across a third of the screen. Cropped to the lid window (about 1.35 : 1), it fills
  76% of the screen sideways and 42% upright (below, from [`camera_views.py`](camera_views.py)). Sideways the box also stands 107 mm tall rather than 159, on a
  cabinet top that is already 1603 mm off the floor. The display's portrait top is at the operator's left, so the desktop has to be
  turned: Control Centre → Screens → right-click DSI-1 → Orientation, **Left or Right**, whichever stands it upright
  (Raspberry Pi's [docs](https://github.com/raspberrypi/documentation/blob/develop/documentation/asciidoc/accessories/touch-display-2/about.adoc)).
  For a console with no desktop, add `video=DSI-1:720x1280@60,rotate=90` (or `270`) to `cmdline.txt`. Neither applies
  to apps that draw straight to the screen (DRM), such as `rpicam-hello` with no desktop, and those only flip 180°, so
  run the live view in a desktop window. The camera is turned over in its pod (so its cable leaves on the rod's side), so turn its
  picture 180°: `--rotation 180`, or `Transform(hflip=1, vflip=1)` in picamera2. Then the window's far side is at
  the top.

  ![The camera's picture on the 5 in screen, sideways and upright](renders/top_screen_orientation.png)
- **Openings:** USB-C power through the box's back, by way of a 90° USB-C adapter in the Pi's port (a straight plug
  would hit the bezel); USB and Ethernet through the right-hand wall; the camera cable from CAM/DISP 0 up through a slot
  in the box's top; and the Active Cooler's grille in the back and louvers in the left wall
  ([Cooling](#cooling-the-raspberry-pi-active-cooler)). The slot that was in the back, straight behind CAM/DISP 0, is
  gone: out of the back the 500 mm cable comes up 12 mm short, and the slot would let warm air out beside the cooler's
  intake. The display's ribbon goes to CAM/DISP 1 inside the box. The right side and the back face open cabinet top,
  so all of them can be reached with the box in place.
- **Magnets on the inside of the foot** (Gage, 23 December). Each magnet sits in a blind pocket that opens on the
  foot's top, with 0.8 mm of the foot left under it. Nothing shows underneath, and the steel pulls each magnet down
  into its pocket rather than out of it. The two at the back are put in from inside the box, through its bottom wall,
  before the bezel goes on. The two in front of the bezel go in from the foot's top face. Put a drop of glue in each
  pocket so the magnets stay put while the box is off the cabinet. The foot is 0.2 mm thicker (4.0 mm) to make room
  for the skin.
- **Stable, with its magnets.** The whole box weighs about 406 g with the cooler (about 20 g of it), its center of
  mass 48.5 mm up. By its weight alone it is not stable enough: about 1.0 N (105 g) pushed square to the screen at its
  top edge tips it back, 1.1 N tips it forward, and 1.2 N slides it, so a firm tap on the touch screen could knock it
  over. Four 8 × 3 mm N52 magnets in its foot raise that to about 4.2 N to tip it and 4.8 N to slide it. That
  assumes an estimated 3 N each through the foot's 0.8 mm skin, against about 5 N with the magnet on the paint
  itself. The deeper box is a little steadier than the 24 mm one (0.9 N and 6.1 N to tip
  it back), since its foot is 3 mm longer at the back. If the magnets hold weakly, put double-sided VHB tape under the
  foot instead.
- **The camera cable:** Raspberry Pi's own 500 mm cable, out of the box's top and along the rod; see
  [The top unit's camera cable](#the-top-units-camera-cable).
- **The fallback:** the 2.8 in box of 22 December is in [`exports/top-2in8/`](exports/top-2in8/), unchanged, and in
  `housings.py` as `top_display_2in8()`.

#### Cooling: the Raspberry Pi Active Cooler

![The Active Cooler's air through the box](renders/top_screen_airflow.png)

On an open bench, running only the live view, the melt chamber Pi was at 65 °C with no cooler. Here it will also send
a YouTube stream, from a closed box near the furnace. The Pi 5 has no hardware H.264 encoder, so the stream is
encoded on its CPU. So the Pi gets Raspberry Pi's **Active Cooler**, and the box is drawn around it
(`active_cooler()`, `t5_vents()` and the check `t5_cooling()` in `housings.py`).

- **The cooler** is drawn to Raspberry Pi's mechanical drawing
  ([RP-008187, PDF](https://pip-assets.raspberrypi.com/categories/993-raspberry-pi-active-cooler/documents/RP-008187-DS-1-raspberry-pi-active-cooler-mechanical-drawing.pdf)).
  It is 63.5 × 42.5 mm with a 30 mm blower fan, and clips into the Pi 5's two cooler holes. The Pi stays where it was,
  on the back of the Touch Display 2, and the cooler is on its back face, toward the box's back. The drawing gives one
  height, 13.7 mm from the push pins' tips to the fan's screw heads. The box takes that as the cooler's height above the
  board, which is the safe side. The pins pass through the board and latch under it, so the real cooler probably
  stands 1.5 to 2 mm lower.
- **Room over the fan:** the box is 3 mm deeper, 27 mm. That leaves 10.4 mm from the cooler's top (its screw heads) to
  the back wall, and 11.6 mm over the fan itself.
- **Air in, from behind the box.** The fan draws air in through the round intake on its top (21 mm across) and blows it
  sideways through the fins. Over the fan, a grille in the back wall (9 slots, 2 mm wide, 494 mm² open) feeds a
  printed funnel. The funnel narrows from 34 mm at the wall to 24 mm at the fan and stops 1 mm above it, 1.4 mm clear of
  the fan's screw heads. So the fan breathes the room's air from behind the box, not its own warm air (346 mm² is the
  intake's own area). The inside of the box is the warm side. The real cooler probably leaves a gap of 2.5 to 3 mm
  under the funnel. To close it, stick a ring of soft foam about 3 mm thick on the funnel's mouth, 24 mm inside and
  no more than 28 mm outside so it misses the fan's screws and stays off the intake.
- **Air out, back and to the left.** The fins blow toward the box's left wall. That wall has louvers: four rows of three
  upright slots (462 mm² open), each sloping 45° back toward the outside, so there's no straight line through them.
  The warm air leaves backward and to the operator's left, 135° away from the operator. The lid is in front of the
  cabinet, and on the left when it's open. In the model it stays at least 77 mm in front of the louvers at every angle,
  and its nearest point is 68° or more off their line: 92° or more up to 75° open, and 68° at 105°. They blow toward
  the dock and the arm's base, 12 to 41 mm away, which is harmless. Some air also leaves sideways through the right
  wall's opening for the USB and Ethernet plugs (1100 mm² before the plugs go in).
- **Off the top face.** The only opening on top is still the camera cable's slot (19 × 6.5 mm). A strip of foam tape
  round the ribbon there closes it. While the fan runs, the box's air comes in only through the grille and goes out
  through everything else, so powder can only get in at the grille. If that matters, tape or glue fine mesh, or a 40 mm
  fan filter, over the grille from outside.
- **Cables clear of the fan, and easy to reach.** None of them gets near the funnel:
  - The camera cable leaves CAM/DISP 0 and rises above the fan to the slot in the top: 8.2 mm from the fan, 14.9 mm
    from the funnel.
  - The USB-C plug and its 90° adapter go in from outside through the back: 14.1 mm from the fan, 16.5 mm from the
    funnel.
  - The fan's own lead plugs into the Pi's FAN socket, beside the fan toward the box's lower right (as the operator
    faces it): the socket is 6.9 mm from the fan and 15.2 mm from the funnel. The socket's place is scaled off the
    22 December photos, and the boss beside it is cut back 1 mm clear of it. The bosses are also cut back round the
    cooler's two push pins.
  - The display's ribbon arcs over the board from CAM/DISP 1 to the USB-C end, as in the photos. Keep it along the
    board's HDMI side, the top half of the box, where it passes above the funnel instead of across the fan.

  To get at any of them, take out the bezel's four screws and lift the display out with the Pi on it. The USB-C plugs
  in from outside.
- **Without the cooler** (it hasn't been found yet), the box fits as it is. Nothing touches: the nearest is still the
  0.2 mm between a boss and the side of the USB-C socket, and the funnel stands 5.6 mm clear of the Pi. The
  grille, louvers and side openings still let air through. But with no cooler, a Pi that ran at 65 °C on an open bench
  with only the live view will run hotter streaming in a closed box. It throttles at 80 °C. Until the cooler is on, run
  the live view only, or watch `vcgencmd measure_temp` and `vcgencmd get_throttled` (`0x0` means it has never
  throttled). With the cooler in, the Pi runs the fan itself, faster as it warms.

### The top unit's camera cable

![The cable's route](renders/cable_route.png)

Longer camera cables have given trouble on robot-arms, so the top unit uses Raspberry Pi's own **Camera Cable
Standard–Mini, 500 mm**, the longest it makes for the Pi 5. [`cable.py`](cable.py) follows its center line from the
Pi's CAM/DISP 0 to the Camera Module 3, rounds each corner to a 5 mm bend where there is room, and adds 30 mm of slack
for re-aiming the arm. About 9 mm of the cable is inside its two connectors, which leaves 491 mm.

| Stretch | mm |
|---|---|
| In the pod: off the camera's connector and out through the lid's slot onto the rod | 49 |
| Along the top of the rod, to just short of the arm's clamp | 177 |
| Under the clamp and across to the slot in the screen box's top | 180 |
| In the box: up off the Pi's socket, turning flat, to the slot | 36 |
| **Route** | **437** |
| Slack for aiming | 30 |
| **Needed, of 491** | **467: 24 mm to spare** |

The 24 mm depends on two choices. Each of the other ways comes out short:

| | Spare (mm) |
|---|---|
| Out of the box's top, camera turned over (drawn) | +24 |
| Out of the box's top, camera the right way up (its cable doubles back over the pod's lid) | −6 |
| Out through the box's back (it has no slot there now: the cooler's intake is there), camera turned over | −12 |
| Out through the box's back, camera the right way up | −42 |

24 mm is not much: it is about as large as the uncertainty in where the model puts the lid window relative to the
cabinet (taken from training videos). **Measure before printing** (see [Not done](#not-done-or-to-check)) and hold the
real cable along the route. CAM/DISP 0 is a vertical socket, so the cable leaves the Pi on edge and makes a quarter
twist on its way up to the box's top. The bends tighter than 5 mm are the two folds where the cable leaves the camera's
connector and goes up through the lid's slot, the one just above the Pi's socket, and (4.8 mm) the one at the box's top.
Those are normal for a camera ribbon, but fold it gently there.

**If it comes up short.** Moving things gains little, because pulling the box or the clamp toward the camera also
pulls the cable's far end away:

| Change | Spare (mm) | What it costs |
|---|---|---|
| Rod 25 mm shorter | +29 | the arm reaches 207 of its 241 mm |
| Rod 50 mm shorter | +32 | 221 of 241 mm, the knee bent 47° instead of 73° |
| Box 10 mm left, 2.4 mm from the dock | +27 | |
| Box 47 mm further left, right behind the clamp, with the base moved out of its way | +31 | a new spot for the base and dock, off where Gage pointed |
| Box hung on the rod's back end, behind the clamp | +162 | more than doubles the arm's load (below) |
| 15 mm of aiming slack instead of 30 | +39 | re-aiming the arm far may pull on the cable |

Of the changes asked about (moving the box partway along the arm, moving the base, shortening the rod),
**shorten the rod**. It is a saw cut, no part changes, and the arm still reaches. 2 in off gains 8 mm. Moving the base
gains 7 mm, not worth giving up Gage's spot. Hanging the box on the rod's back end gains 138 mm but more than doubles
the arm's load. Do that only if the cable is more than about 8 mm short, and only after a pull test of the magnet on
the cabinet. Less aiming slack gains up to 15 mm with no change at all, if the arm won't be re-aimed far.

**The arm's load** (torques from [`cable.py`](cable.py)). The Neoteck's 176 lb is for steel at least 30 mm thick. On the
cabinet's sheet steel this assumes 5 to 15% of that, acting 30 mm from the edge the base would tip over: about 1.2 to
3.5 N·m. The masses are estimates (the screen box 400 g with its Active Cooler, from `t5_stability`):

| | On the base (N·m) | On the knee (N·m) | Magnet's margin |
|---|---|---|---|
| As drawn: rod and camera pod (162 g, the pod 375 mm out) | 0.41 | 0.33 | 2.9 to 8.6× |
| Screen box hung on the rod's back end | 0.95 | 0.68 | 1.2 to 3.7× |
| Camera, Pi and screen as one unit over the lid | 1.88 | 1.62 | 0.6 to 1.9×: it could tip |

**Camera, Pi and screen as one unit over the lid: no.**
- *Weight at that reach.* It puts about 4.5 times the torque on the base, enough to tip it on thin sheet. The one
  locking knob is sized for a dial indicator.
- *Heat.* It would hang about 200 mm above the window, in the air rising off the lid and in the window's glow. The Pi 5
  and the Camera Module 3 are rated to 50 °C and the screen to 70 °C. The pod has only the camera to protect.
- *Reading it.* The screen would be closer to the operator (about 0.4 m instead of about 0.75 m), but it would hang
  over the window where the crucible is loaded, and in the lid's path.

**Reading the screen where it is.** It is about 0.75 m from the operator, its picture 1.63 to 1.69 m off the floor,
and the camera pod hangs in front of it.
- From half a meter or so in front of the lid, with eyes at 1.65 to 1.75 m, the pod and rod hide up to two fifths of
  the picture, its left side, when the operator stands square to the furnace or a little left.
- Eyes at 1.55 m see past them, and so does an operator 10 to 15 cm right of center.
- So put anything that must be read in the picture's right two thirds, and use large type: text needs to be at least
  4 mm tall (about 48 pixels) to read at 0.75 m.

## What the cameras see

![What the front unit's two cameras see in each stack set-up](renders/front_views.png)

Rendered from where the casing holds each camera ([`camera_views.py`](camera_views.py)), on the machine model, through
the measured LED ring, its 65 mm hole, the spigot and the DN100 nut. What's under the ring's lip, between its hole and
the glass 35 mm down, isn't measured, so the hole is drawn running all the way down to the glass: the worst case. Each
picture is rendered a second time with only the ring, the nut and the casing, to measure what they cut off
([`front_views.json`](renders/front_views.json)).

- **Camera Module 3 Wide (102° × 67°), square to the glass:** the plate, the landing spot and the upper sonotrode are
  in view in all three set-ups. The landing spot is 9° left and 9° down from the center in the 8 October set-up, and
  13° to 14° left and 17° to 22° up in the other two. **The ring's edge cuts off 2% of the picture**: a strip 1.4% of
  the width at the right edge (3 o'clock), wider at the two right-hand corners. Nothing there matters; the stack and
  the stream are left of center. In the training set-up the upper sonotrode's top end is right at the picture's top
  edge (33.4° up, the edge being 33.5°).
- **HQ Camera + 16 mm (22° × 17°), tilted at the landing spot:** at −7.5°, +14° and +18° the landing spot is 3° to
  4° left of the center and level with it, and **nothing is cut off**. It has about 5 times the Wide's detail there: about
  180 pixels per degree at full resolution, against about 33.
- The landing spot moves 31° between the set-ups, as seen from the port, while the HQ's picture is only 17° tall, which
  is why its tilt has to be adjustable.

![What the top camera sees](renders/camera_views.png)

- **Top, Camera Module 3:** the crucible's 57 mm bore is about 430 px across at full resolution, against about 1300 px
  for the HQ Camera and 16 mm lens it replaces. That is enough to see the charge, whether it has melted, and the melt's
  surface. The window takes up only the middle quarter or so of the picture's width, so crop the picture to it
  (`ScalerCrop` in picamera2): the stream and the screen then show just the window, with the crucible at the same
  430 px. Fix the exposure and focus: on auto, the dark lid
  around the window would overexpose the melt, and autofocus could settle on the glass.
- **Heat:** the pod sits 200 mm above the hot lid, as the HQ Camera did. Raspberry Pi rates the Camera Module 3 for 0 to 50 °C
  ([docs](https://www.raspberrypi.com/documentation/accessories/camera-module-3.html)), so check the pod's temperature on
  the first hot run.

## Measurements used

From `MEAS` in [`housings.py`](housings.py). "Est." values are not measured yet.

| | Value | Source |
|---|---|---|
| LED ring | 168 across flats, 49 deep, 140 face, 65 hole | IMG_0809/0810, A, IMG_0828, IMG_0812 |
| Ring face to the glass | 35 | Gage's "C" |
| Switch pod | 85 × 30 footprint, 46 deep, at 3 o'clock | IMG_0811, IMG_0827, IMG_0821 |
| Front port's nut, glass | 148.1, 99 | IMG_0813, IMG_0814 |
| Front port's slope | 41°, read as the axis rising from level; it no longer changes any printed part | comment |
| Room above the ring | none: the furnace foot touches its back edge | D |
| Door window's nut, opening | 78, 36.9 | IMG_0818, IMG_0816 |
| Door window: nut to the furnace / to the flange | 34.6 / 8 | IMG_0829, comment |
| Door window: nut to the hinge plate / to the star knob | 27 / 70 (est., scaled off IMG_0829) | |
| Door window's nut, stand-off from the door | 25 (est.) | |
| Lid window | 68 × 58 at 45° | J, K, slope |
| Cabinet top | 1603.4 (63⅛ in) | H |

The machine model in [`viz3d/`](viz3d/) is PR #189's copy of the lab's CadQuery rePowder with four numbers changed to
these: the port's axis rises 41° (was 21.6°); the lid's window facet slopes at 45° with a 68 × 58 opening (was 60°
and 66 × 50); the cabinet's top is 1603.4 (was 1600); and the door window sits 34.6 mm under the furnace's base (its
center 1056.4 high, was 1060). The lid window's height off the floor is still the model's estimate.

## Checks

- **No overlaps.** 113 pairs were checked with exact solids: every printed and bought part of each unit against the
  measured port parts, and against the unit's other parts (`checks` in `parts.json`). The overlaps left are meant: the
  TPU sleeve is 0.2 mm a side bigger than the ring's hole, and the top camera's cable, drawn as a 3 mm bar along its
  center line, touches what it plugs into or lies on (the camera, the pod and its lid, the rod and the Pi). Under the
  arm's clamp it clears it by 0.4 mm. The top screen's Active Cooler is a piece of its own, checked like the rest.
  The bought parts (Pi, cameras, screens, magnets, the cooler) are still
  in the model for this check and for the renders; they are just left out of the front and door STEP files.
- **The HQ's tilt:** the HQ, its cradle and the thumbscrew were turned through −10° to +25° in 2.5° steps against
  every other piece of the front unit and the measured port (`front_tilt_sweep` in `parts.json`).
  - Nothing overlaps at any angle. That includes the thumbscrew's shank in the arc slot and the pivot screw in its
    hole, so the slot covers the whole range.
  - Apart from the lever plate on the wall (0.4 mm, by design), the nearest anything comes is 1.25 mm, at +17.5°: the
    corner of the HQ's board to one of the Pi's bosses.
  - The tube stays 0.35 mm inside its half-circle holder at every angle (`holder_gap_mm`). Apart from that, nothing
    comes within 1.37 mm of the plate (the ring's chamfered edge, at +25°; `floor_gap_mm`). Before the first review
    the HQ needed the plate cut away under it.
  - The Wide's ribbon, as drawn, stays at least 6.97 mm from the HQ and its cradle (at +20°, the cradle;
    `ribbon_gap_mm`).
- **The print files:** each is valid, lies on the bed (lowest point at z = 0) and fits an A1 mini's 180 mm bed; in
  `front_bottom.step` the box and sleeve touch and don't overlap (`print_files` in `parts.json`).
- **The lid's swing:** the lid turned about its hinge in 15° steps up to 105° (as in the GIF), against every part of
  the top unit. The nearest the arm, rod, pod or cable comes is 79 mm, and the screen box 52 mm, at 45° open; the
  dock 34 mm, at 60° (`lid_swing_top_unit` in `parts.json`).
- **The top screen's box** (`top_screen` in `parts.json`): it stands inside the cabinet top's outline,
  83 mm in from its left edge, its foot 0.5 mm back from
  the front edge, and doesn't cut into it. It is 12.4 mm from the dock, 32.8 mm from the
  magnetic base and 41.1 mm from the arms as aimed, and 147 mm from the closed lid.
  Its bezel and the door's are the same solid: their vertices match to 0.003 mm (`vertex_max_diff_mm`; a boolean of
  the two leaves a 48 mm³ film along their coincident faces, so it can't show that). It takes 57.5 mm of the cabinet top front to back, foot included
  (3 mm more than before).
- **The Active Cooler in it** (`top_screen_cooling` in `parts.json`): nothing overlaps, with the cooler or without it.
  The box comes 1.0 mm from the cooler (the funnel's mouth over the fan) and 3.0 mm from the Pi. Its bosses now stop
  on the stand-offs, 0.2 mm short, behind the cooler's top. The check also gives the room over the fan, the
  areas, the cables' distances, which way the louvers blow, and where the lid is at each angle. All the numbers in
  [Cooling](#cooling-the-raspberry-pi-active-cooler) come from it.
- **On the machine:** the units sit where the stills show. The model away from the measured parts is an estimate from
  training videos, so clearances to it (other than those measured) are not checks. That includes the lid's swing.

## Not done, or to check

- **Nothing is printed.** Print the bottom 25 mm of `front_bottom.step` first (the spigot with its sleeve, the Wide's
  bridge and the plate): try it in the ring's hole and screw the Camera Module 3 Wide onto it. Likewise print a ring
  of the door skirt and try it on the nut. Print the cradle too, and check that the HQ's mount clears its ring. Once
  the whole box is printed, check that the tube turns freely in its holder, that the lever turns smoothly on the pivot
  screw, and that the thumbscrew locks it.
- **Without the lip,** only the spigot keeps the front unit from sliding down the ring's face. If it slides or rocks
  on the machine, the next things to try are a tighter sleeve or a longer spigot (`F_SLEEVE`, `F_SPIGOT`).
- **Under the ring's lip:** how the ring's 65 mm hole meets the glass, 35 mm down. The renders assume the worst (the
  hole runs straight down to the glass). If it opens out under the lip, the Wide loses less than 2%.
- **Bought parts the front now needs, on top of the one-camera list:** a Camera Module 3 Wide, a second Pi 5
  Standard–Mini camera cable, an M3 × 8 thumbscrew (knurled head about 10 mm), an M3 × 8 button-head screw for the
  pivot, two M3 heat-set inserts for the cradle, and four M2 × 6 self-tapping screws for the Wide. The top screen's
  box needs four M2.5 × 16 male-female hex stand-offs (5 mm across flats) and four M2.5 × 12 pan-head screws.
- **The front's ribbons past the Pi's edge aren't drawn,** nor is the screen's micro-HDMI plug. The Wide's ribbon is
  drawn up to the Pi's height; its last 50 mm or so, over the Pi's edge into CAM/DISP 0, is not. The HQ's isn't drawn
  at all: its connector is on the same edge as its tripod tab, toward 12 o'clock, while the Pi's camera sockets are
  by its 6 o'clock edge, so that ribbon has to come up past the Pi's 12 o'clock edge and cross over the Pi to
  CAM/DISP 1, between the cooler and the screen (6.7 mm). Try both with the real cables before closing the box, and
  keep the HQ's ribbon off the cooler's fan.
- **The HQ's version:** this casing is for the M12 HQ Camera (smooth round mount). If yours is the C/CS one (knurled
  ring), it doesn't fit; see [The HQ Camera in the front casing](#the-hq-camera-in-the-front-casing).
- **The 41° reading** no longer changes a printed part. It changes the tilt each set-up needs: at 49° each is about
  6° higher, and the range covers that, with 1° to spare in the 6 October set-up. Since the review the HQ's lens sits
  6.5 mm higher in the spigot, though. At +24° the ring's hole, in its worst case (straight down to the glass), would
  cut about 6% off the top corners of the HQ's picture. Nothing is cut off up to +21°.
- **Measure on the machine before printing the top unit.** The cable's 24 mm to spare rests on these:
  1. The lid window's center: how far it is in front of the cabinet's front edge (model 257 mm) and how far below the
     cabinet's top (model 133 mm). Each mm here is about a mm of cable.
  2. The window's center from the cabinet's left side (model 115 mm).
  3. How close the open lid comes to the cabinet's front (model about 33 mm).
  4. That the cabinet's top is clear along its front edge for the screen box, 155 × 58 mm, right of the dock.
  5. The cabinet's left side against the dock (below). Moving the dock and box 20 mm right leaves 17 mm of cable to
     spare.
  6. The Neoteck base's footprint (the dock assumes 50 × 60 mm, `T_BASE`; the listing gives none), the cabinet top's
     sheet thickness, and the magnet's pull on it (a luggage scale on the switched-on base). The arm's lengths are the
     listing's, read as joint to joint.
  7. The real 500 mm cable, end to end.
- **Unmeasured:** how far the door window's nut stands off the door (the skirt is 12 mm deep, so the nut must stand
  off more than that), and the lid window's height. The 2.8 in display's outline is assumed (62 × 86 × 8), and the
  Elecrow's depth (15).
- **The top screen:** the melt chamber Pi was off the tailnet, so its display's current rotation wasn't checked. Its
  Pi sits on the display the way the box assumes: in the 22 December photos the display's ribbon and power leads go in
  beside the Pi's USB-C end. The magnets' pull, 3 N each through the foot's skin, is an estimate. The door unit still needs a 5 in Touch
  Display 2 of its own.
- **The Active Cooler** hasn't been found or fitted. When it is:
  - Check its height over the board. The box assumes the drawing's 13.7 mm.
  - Check the gap between the funnel's mouth and the fan: 1 mm is drawn, and the real cooler probably leaves 2.5 to
    3 mm. The foam ring ([Cooling](#cooling-the-raspberry-pi-active-cooler)) closes it.
  - Check where the Pi's FAN socket is: it is scaled off a photo.
  - Measure the Pi's temperature while it streams (`vcgencmd measure_temp`, `vcgencmd get_throttled`).

  The air paths are reasoned from the cooler's layout, not simulated. The door casing still draws the old 10 mm
  cooler block on `pi5()`, while the real cooler stands up to 13.7 mm, so check the room over it there too.
- **The Pi 5 in the door casing:** `pi5()` puts the Pi's four holes on the board's center, but Raspberry Pi's drawing
  has them 10 mm toward the USB-C end (the board's center is 10 mm toward the Ethernet end). The top screen's box and
  the front box use the drawing (`pi5_rpi()`, `pi5_front()`). Since the review the front box's four Pi inserts are
  centered on the casing, and the bottom wall's USB-C opening is centered on the socket. The door box, on hold, still draws the Pi centered on the display, while the Touch
  Display 2's stand-offs are 8.8 mm off its center, so its Pi sits up to about 19 mm from where it's drawn.
- **The dock in the model** overhangs the cabinet's left edge by about 20 mm, with two of its four magnets off the
  cabinet. The cabinet's sides are the model's estimate, so check the dock's spot on the machine.
- **Not modeled:** cables other than the top camera's, most screws, the inserts and the pod's optional 25 mm cover
  glass. The front's two camera ribbons loop up past the Pi's edge to its sockets, and 200 mm cables leave plenty. The
  Pi 5's connectors and the Neoteck's joints are simplified.
- **The magnets' hold** depends on the nut: stainless steel often holds a magnet only weakly. Gage says the magnets
  can go on the nut or on the door the window looks through. They are on the nut here; if it holds weakly, the back
  wall can carry them out to the door instead.
- **Onshape:** this repo has no Onshape API key, so the October Onshape document (byu-vcl #198) is unchanged. The STEP
  files import into it.

## Rebuilding

```bash
pip install cadquery pyvista                  # plus xvfb and gifsicle for the renders
python housings.py                            # STEP, print STEPs, STL, parts.json and the checks (about 1 min)
python housings.py front door                 # only the front and door units' files
python housings.py top                        # only the top unit's files (and the 2.8 in fallback's)
xvfb-run -a -s "-screen 0 1920x1080x24" python animate.py          # stills, sections and the three GIFs (about 3 min)
xvfb-run -a -s "-screen 0 1920x1080x24" python camera_views.py     # front_views.png, camera_views.png, top_screen_orientation.png
xvfb-run -a -s "-screen 0 1920x1080x24" python tilt_views.py       # renders/front_tilt.png
xvfb-run -a -s "-screen 0 1920x1080x24" python print_views.py      # renders/print_files.png
python cable.py                               # the top camera cable's length and the other ways: exports/cable.json
python cable_views.py                         # renders/cable_route.png (about 1.5 min)
xvfb-run -a -s "-screen 0 1920x1080x24" python airflow.py          # renders/top_screen_airflow.png
xvfb-run -a -s "-screen 0 1920x1080x24" python animate.py stills:top_unit,top_screen   # only those stills
```
