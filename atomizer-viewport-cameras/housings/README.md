# Housings for the three viewport cameras

Printed housings for the rePowder's three camera units (#147), drawn in CadQuery from Gage Erickson's measurements of
21 December ([readings](../measure/2026-12-21-photos/README.md)) and changed twice on 22 December after his reviews.
First: one camera at the front, square to the window, with nothing screwed into the LED ring; and a Camera Module 3
on a magnetic arm over the lid window. Then, for printing the front and door casings: the lip that reached down the
side of the LED ring is gone, their STEP files hold only the printed parts, and each casing's bottom and top have a
print file of their own, the front's TPU sleeve a body of its own ([Printing](#printing-the-front-and-door-casings)).
Later that day the front's HQ Camera was redrawn to Raspberry Pi's drawing, and the plate given a hole and a slot for
its mount ([The HQ Camera in the front casing](#the-hq-camera-in-the-front-casing)).
Each housing is built around its parts' published drawings: Raspberry Pi 5, HQ Camera, Camera Module 3, Touch
Display 2 (5 in), and the Elecrow 5 in HDMI display.

| Unit | Window | Holds on by | Camera | Display |
|---|---|---|---|---|
| **Front** | the front port (DN100), through AMAZEMET's LED ring | a 12-sided spigot in a TPU sleeve in the ring's hole, and the plate on the ring's face; no screws, and nothing down the ring's sides | HQ Camera M12 + 16 mm lens, on the port's axis ([`front_box_cm3`](exports/stl/front_box_cm3.stl) takes a Camera Module 3) | Elecrow 5 in HDMI |
| **Door** | the door window (DN40) above the stack ("back viewport") | a skirt over the window's nut and 4 magnets on its face | Camera Module 3 Wide | Touch Display 2, 5 in |
| **Top** | the lid window | a Neoteck 176 lb on/off magnetic base in a printed dock on the blue cabinet, its two arms, and a 3/8 in rod in its clamp | Camera Module 3 (standard lens) | Waveshare 2.8 in DSI, in a box on the cabinet top |

| Front | Door | Top |
|---|---|---|
| ![](renders/front_unit_assembly.gif) | ![](renders/door_unit_assembly.gif) | ![](renders/top_unit_assembly.gif) |

![All three on the machine model](renders/overall.png)

| Front, cut through the camera's axis | Door, cut through the window's axis |
|---|---|
| ![](renders/front_section.png) | ![](renders/door_section.png) |

## Files

| | |
|---|---|
| [`exports/print/`](exports/print/) | **the front and door casings' print files**: one STEP for each casing's bottom (the box) and top (the bezel), laid on the bed the way it prints; see [Printing](#printing-the-front-and-door-casings) |
| [`exports/front_unit.step`](exports/front_unit.step), [`door_unit.step`](exports/door_unit.step) | each casing assembled, printed parts only (box, TPU sleeve and bezel; box and bezel), named and colored. Imports into Onshape or any CAD |
| [`exports/top_unit.step`](exports/top_unit.step) | the top unit with its bought parts too (Neoteck base, rod, camera, Pi and screen), unchanged |
| [`exports/stl/`](exports/stl/) | one STL per printed part, in print orientation (GitHub shows them in 3D) |
| [`exports/parts.json`](exports/parts.json) | sizes, volumes, the measurements used, the overlap check and the lid's swing past the top unit |
| [`housings.py`](housings.py) | the model: every measured number in `MEAS` with its source; design choices as named constants |
| [`animate.py`](animate.py) | the GIFs, stills and sections, on the machine model in [`viz3d/`](viz3d/) |
| [`camera_views.py`](camera_views.py) | what the front and top cameras see from where the housings hold them |
| [`print_views.py`](print_views.py) | `renders/print_files.png`: what is in each of the front and door casings' STEP files |
| [`hq_fit.py`](hq_fit.py) | `renders/hq_fit.png`: how the HQ Camera M12 sits in the front casing's bottom |

## Printed parts

| Part | Size (mm) | Material | Print | ≈ g |
|---|---|---|---|---|
| [front_box](exports/stl/front_box.stl) | 138 × 138 × 63 | PETG, black | standing on the spigot (18 mm under the plate), supports under the plate and inside the spigot | 150 |
| [front_sleeve](exports/stl/front_sleeve.stl) | 65.4 across flats × 11.5 | TPU 95A | with the box (a body of `front_bottom.step`), or alone, upright | 4 |
| [front_bezel](exports/stl/front_bezel.stl) | 135 × 109 × 18 | PETG, black | face down | 80 |
| [door_box](exports/stl/door_box.stl) | 154 × 104 × 46 | PETG, black | standing on the skirt (12 mm under the back), supports under the back | 115 |
| [door_bezel](exports/stl/door_bezel.stl) | 154 × 102 × 19 | PETG, black | face down | 76 |
| [top_dock](exports/stl/top_dock.stl) | 91 × 67 × 14 | PETG | flat | 28 |
| [top_camera_pod](exports/stl/top_camera_pod.stl), [lid](exports/stl/top_pod_lid.stl) | 32 × 53 × 18, 32 × 32 × 5 | ASA | front face down, supports under the rod socket; lid flat | 17 |
| [top_display_box](exports/stl/top_display_box.stl), [bezel](exports/stl/top_display_bezel.stl) | 96 × 102 × 44, 96 × 98 × 11 | PETG | on its back; bezel face down | 118 |

About 463 cm³ in all, about 590 g solid (the front and door casings 334 cm³, about 425 g). The largest part is the
door box (154 × 104 mm), so everything fits an A1 mini's 180 mm bed as well as the H2D's.
[`front_box_cm3`](exports/stl/front_box_cm3.stl) replaces `front_box` if the front camera is a Camera Module 3.

## Printing the front and door casings

![What is in each STEP file of the front and door casings](renders/print_files.png)

Print from [`exports/print/`](exports/print/). Each file is one print, already the right way up, centered and on the
bed:

| File | What it is | Bodies | Lies on the bed | Supports |
|---|---|---|---|---|
| [`front_bottom.step`](exports/print/front_bottom.step) | front casing's bottom: the box | `front_box_PETG` and `front_sleeve_TPU`, the sleeve on the spigot where it goes | standing on the spigot, the sleeve's end on the bed too | under the plate, and inside the spigot |
| [`front_top.step`](exports/print/front_top.step) | front casing's top: the bezel that holds the 5 in screen | `front_bezel_PETG` | face down | none |
| [`door_bottom.step`](exports/print/door_bottom.step) | door casing's bottom: the box | `door_box_PETG` | standing on the skirt | under the back |
| [`door_top.step`](exports/print/door_top.step) | door casing's top: the bezel that holds the Touch Display 2 | `door_bezel_PETG` | face down | none |
| [`front_bottom_cm3.step`](exports/print/front_bottom_cm3.step) | `front_bottom` for a Camera Module 3 instead of the HQ Camera | as `front_bottom` | as `front_bottom` | as `front_bottom` |

**The TPU sleeve is a body of its own.** A slicer loads each body of a STEP file as a part of one object, named as in
the table, so in Bambu Studio right-click `front_sleeve_TPU` in the object list and set its filament to TPU. On the
H2D (two nozzles) the box and the sleeve then print together, PETG on one nozzle and TPU on the other, and the sleeve
comes off the bed already on the spigot. On a one-nozzle printer, print the sleeve alone from
[`front_sleeve.stl`](exports/stl/front_sleeve.stl) and slide it onto the spigot; its bore is the spigot's size, so it
is a snug fit.

The two bodies touch along the spigot and don't overlap (`print_files` in `parts.json`). Read back with
OpenCASCADE's STEP reader, the one Bambu Studio, OrcaSlicer and PrusaSlicer use to import STEP, `front_bottom.step` has
two solids named `front_box_PETG` and `front_sleeve_TPU`. Bambu Studio's own command line doesn't take STEP files, so
the import was not tried in Studio itself.

Bambu Studio and OrcaSlicer import STEP directly. Other slicers can take the STLs, which are in the same print
orientation.

## How each one goes together

**Front.** One camera, on the port's axis and square to the glass (Gage, 22 December). Nothing screws into the LED
ring, and nothing reaches down its sides (the lip that cupped its bottom facets came off on 22 December):

- A **12-sided spigot** reaches 18 mm into the ring's 12-sided 65 mm hole, which keys it so it can't turn. The ring's
  face dishes 6 mm toward the hole, so 12 mm of the spigot grip the hole. A **TPU sleeve** covers the spigot; it is
  0.2 mm a side bigger than the hole, so it grips without marking the soft plastic.
- The 12-sided **plate** (138 mm across flats) sits on the ring's 140 mm face, clear of the switch pod at 3 o'clock and
  of the furnace foot, which touches the ring's back edge at 12 (D = 0).
- **The port slopes, so the unit's weight holds it on**: about two thirds of it presses the plate onto the ring's
  face, and the spigot takes the rest, which pulls it down the slope. It would only tip off with its center of mass more
  than 60 mm out from the ring's face; it is about 35 mm out. To take it off, pull it straight out.

Inside: the HQ Camera M12 (16 mm lens) on four M2.5 bosses, its round mount and tripod tab down through the plate
([below](#the-hq-camera-in-the-front-casing)) and its lens about 20 mm above the glass; the Pi 5 with its Active
Cooler on four M2.5 inserts over it, USB-C out through the bottom wall; and the 5 in HDMI screen in the bezel, which
closes the box with four M3 screws into inserts.

### The HQ Camera in the front casing

![The HQ Camera M12 in the front casing's bottom](renders/hq_fit.png)

The front casing is drawn for the **HQ Camera, M12 version** (PiShop, on ME Order 13653 with the Commonlands CIL160
16 mm lens), to the "Physical specification" page of Raspberry Pi's
[product brief](https://datasheets.raspberrypi.com/hq-camera/hq-camera-product-brief.pdf) (February 2025): a 38 × 38
board with four M2.5 holes 30 mm apart, and on its front a **34.8 mm round aluminum mount**, 10.64 mm deep, with a
**1/4-20 tripod tab** 13.97 mm wide that hangs 12.2 mm below the board. Until 22 December the model had a generic
20 mm square lens holder instead, and the plate a 23 mm square hole, so the real camera would not have seated (left).
Now the plate has a 35.6 mm hole (0.4 mm a side, so it centers the camera on the port's axis) and a slot for the tab
toward 6 o'clock, and the bosses are 1.5 mm taller (`F_ZCAM_HQ`), so the mount's face sits 0.86 mm above the ring's
face, clear of the spigot. The four screws go in from behind the board. The tab's 0.3 mm end gap and the lens's
length (about 13.5 mm past the lock ring, estimated: Commonlands gives no length in text) are the numbers to check.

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
camera pod on its end. To put it together:

1. Set the printed dock on the cabinet top at its front-left corner, where Gage pointed (1603 mm off the floor). Four
   magnets in its underside hold it. It is a U of three walls with no floor, so the base's magnet sits on the steel.
2. Slide the base into the dock from the front and switch the magnet on.
3. Put the rod through the clamp and the pod on the rod's end; an M3 set screw (into a heat-set insert) holds the pod.
4. Aim the camera at the window and lock the arm's knob. The pod's lens should be about 200 mm from the window, on
   the line through it to the melt: 68° below level, 23° off the window's normal.
5. Stand the Pi and screen box beside the dock, facing the operator (four magnets in its foot), and run a 1 m camera
   cable from it along the arm to the pod. Raspberry Pi's own Pi 5 camera cables stop at 500 mm, so this is a
   third-party one; try the picture with it on the bench first.

The furnace lid swings sideways about a front-to-back hinge. In the model it opens past the arm with at least 79 mm
to spare, the rod being nearest at 45° open, so the arm can stay put while the crucible is loaded. Check that on the
machine before the first run. If it does need to come off, switch the magnet off and lift the base out of the dock: it
goes back in the same spot, aimed as before, as long as the knob stays locked.

## What the cameras see

![What the front and top cameras see](renders/camera_views.png)

Rendered from where the housings hold each camera ([`camera_views.py`](camera_views.py)), on the machine model.

- **Front, HQ Camera + 16 mm, square to the glass:** its picture is 22° × 17°. In the 8 October set-up (how the lab
  runs it now) the stream lands on the plate 8.1° below and 5.7° left of the picture's center, at the very bottom
  edge of the picture (which is ±8.4° tall). The training and 6 October set-ups land 15° and 20° above the axis, out of
  its picture. Square to the glass, the 16 mm lens is too narrow to be sure of seeing the landing point. A shorter M12
  lens fixes that without tilting anything: about 6 mm gives roughly 55° × 43°. So does a Camera Module 3 (66° × 41°),
  in [`front_box_cm3`](exports/stl/front_box_cm3.stl).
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

- **No overlaps.** 78 pairs were checked with exact solids: every printed and bought part of each unit against the
  measured port parts, and against the unit's other parts (`checks` in `parts.json`). The one overlap is meant: the
  TPU sleeve is 0.2 mm a side bigger than the ring's hole. The bought parts (Pi, cameras, screens, magnets) are still
  in the model for this check and for the renders; they are just left out of the front and door STEP files.
- **The print files:** each is valid, lies on the bed (lowest point at z = 0) and fits an A1 mini's 180 mm bed; in
  `front_bottom.step` the box and sleeve touch and don't overlap (`print_files` in `parts.json`).
- **The lid's swing:** the lid turned about its hinge in 15° steps up to 105° (as in the GIF), against every part of
  the top unit. The nearest the arm, rod or pod comes is 79 mm (`lid_swing_top_unit` in `parts.json`).
- **On the machine:** the units sit where the stills show. The model away from the measured parts is an estimate from
  training videos, so clearances to it (other than those measured) are not checks. That includes the lid's swing.

## Not done, or to check

- **Nothing is printed.** Print the front box's spigot alone first (the bottom 20 mm of `front_bottom.step`, sleeve
  and all), and try it in the ring's hole; likewise a ring of the door skirt on the nut.
- **Without the lip,** only the spigot keeps the front unit from sliding down the ring's face. If it slides or rocks
  on the machine, the next things to try are a tighter sleeve or a longer spigot (`F_SLEEVE`, `F_SPIGOT`).
- **The 41° reading** no longer changes a printed part, now that the camera is square to the glass. It moves where the
  plate sits in the front camera's picture, by up to 8°. It is `PORT_TILT` in `viz3d/model.py`.
- **The front camera's lens:** see "What the cameras see". The 16 mm lens only just catches the landing point.
- **The front HQ Camera's fit:** the bottom 30 mm of `front_bottom.step` (spigot, sleeve, plate and the camera's
  bosses) is a test print for both fits: try it in the ring's hole, and screw the camera onto it. If yours is the C/CS-mount HQ Camera, it doesn't fit this
  casing; see [The HQ Camera in the front casing](#the-hq-camera-in-the-front-casing).
- **The Neoteck base's size** is not on its listing; the dock assumes 50 × 60 mm (`T_BASE`). Measure the base before
  printing the dock. The arm's lengths are the listing's, read as joint to joint.
- **Unmeasured:** how far the door window's nut stands off the door (the skirt is 12 mm deep, so the nut must stand
  off more than that), and the lid window's height. The 2.8 in display's outline is assumed (62 × 86 × 8), and the
  Elecrow's depth (15).
- **Not modeled:** cables, screws, inserts and the pod's optional 25 mm cover glass; the Pi 5's connectors and the
  Neoteck's joints are simplified.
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
xvfb-run -a -s "-screen 0 1920x1080x24" python animate.py          # stills, sections and the three GIFs (about 3 min)
xvfb-run -a -s "-screen 0 1920x1080x24" python camera_views.py     # renders/camera_views.png
xvfb-run -a -s "-screen 0 1920x1080x24" python print_views.py      # renders/print_files.png
```
