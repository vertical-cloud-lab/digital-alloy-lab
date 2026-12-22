# Housings for the three viewport cameras

Printed housings for the rePowder's three camera units (#147), drawn in CadQuery from Gage Erickson's measurements of
21 December ([readings](../measure/2026-12-21-photos/README.md)). Each housing is built around its parts' published
drawings: Raspberry Pi 5, HQ Camera, Camera Module 3 Wide, Touch Display 2 (5 in), and the Elecrow 5 in HDMI display.

| Unit | Window | Holds on by | Cameras | Display |
|---|---|---|---|---|
| **Front** | the front port (DN100), through AMAZEMET's LED ring | a spigot in the ring's 65 mm hole and 4 M4 screws into the ring's face | HQ Camera M12 + 16 mm lens, tipped 6°; Camera Module 3 Wide | Elecrow 5 in HDMI |
| **Door** | the door window (DN40) above the stack ("back viewport") | a skirt over the window's nut and 4 magnets on its face | Camera Module 3 Wide | Touch Display 2, 5 in |
| **Top** | the lid window | a swing arm: magnetic base on the blue cabinet, 5/8 in post, 2020 extrusion | HQ Camera + 16 mm C lens, hot mirror, ND | Waveshare 2.8 in DSI |

| Front | Door | Top |
|---|---|---|
| ![](renders/front_unit_assembly.gif) | ![](renders/door_unit_assembly.gif) | ![](renders/top_unit_assembly.gif) |

![All three on the machine model](renders/overall.png)

| Front, cut through the HQ Camera | Door, cut through the window's axis |
|---|---|
| ![](renders/front_section.png) | ![](renders/door_section.png) |

## Files

| | |
|---|---|
| [`exports/front_unit.step`](exports/front_unit.step), [`door_unit.step`](exports/door_unit.step), [`top_unit.step`](exports/top_unit.step) | each unit: printed and bought parts, named and colored (imports into Onshape or any CAD) |
| [`exports/front_unit_with_port.step`](exports/front_unit_with_port.step), [`door_unit_with_port.step`](exports/door_unit_with_port.step) | the same with the measured LED ring, nuts and glass |
| [`exports/stl/`](exports/stl/) | one STL per printed part, in print orientation (GitHub shows them in 3D) |
| [`exports/parts.json`](exports/parts.json) | sizes, volumes, the measurements used and the overlap check |
| [`housings.py`](housings.py) | the model: every measured number in `MEAS` with its source; design choices as named constants |
| [`animate.py`](animate.py) | the GIFs, stills and sections, on the machine model in [`viz3d/`](viz3d/) |

## Printed parts

| Part | Size (mm) | Material | Print | ≈ g |
|---|---|---|---|---|
| [front_box](exports/stl/front_box.stl) | 138 × 138 × 53 | PETG, black | on its base plate, supports under the plate (the spigot stands 8 mm) | 147 |
| [front_bezel](exports/stl/front_bezel.stl) | 135 × 109 × 18 | PETG, black | face down | 80 |
| [door_box](exports/stl/door_box.stl) | 154 × 104 × 46 | PETG, black | on its back, supports under the skirt | 115 |
| [door_bezel](exports/stl/door_bezel.stl) | 154 × 102 × 19 | PETG, black | face down | 76 |
| [top_hub](exports/stl/top_hub.stl) | 49 × 71 × 32 | ASA | as shown | 68 |
| [top_detent_collar](exports/stl/top_detent_collar.stl) | 44 × 52 × 14 | ASA | as shown, dimples up | 25 |
| [top_camera_pod](exports/stl/top_camera_pod.stl), [lid](exports/stl/top_pod_lid.stl), [yoke](exports/stl/top_pod_yoke.stl) | 56 × 46 × 24, 46 × 46 × 6, 65 × 22 × 59 | ASA or PA6-CF | front face down; lid flat; yoke crossbar down | 44 |
| [top_display_box](exports/stl/top_display_box.stl), [bezel](exports/stl/top_display_bezel.stl) | 96 × 123 × 38, 96 × 98 × 11 | ASA | on its back; bezel face down | 115 |

About 530 cm³ in all, about 670 g. The largest part is the door box (154 × 104 mm), so everything fits an A1
mini's 180 mm bed as well as the H2D's.

## How each one goes together

**Front.** The base plate is a 12-sided plate inside the LED ring's 140 mm face, so the unit never reaches over the
ring's top, where the furnace foot touches it (D = 0), or onto the switch pod at 3 o'clock. A round spigot (64.2 mm)
drops into the ring's 65 mm hole and centers it. Four M4 thread-forming screws for plastic go through the plate's
flange, above and below the box, into the ring's face; drill Ø3.2 pilots through the plate's holes, using it as the
jig. Gage says the ring may be modified. Inside:

- the HQ Camera M12 (16 mm lens) and the Camera Module 3 Wide side by side, 16 mm left and 18 mm right of the port's
  axis. Their lenses go down through the plate into the ring's hole, about 35 mm above the glass;
- the Pi 5 with its Active Cooler on four M2.5 inserts, over the cameras, USB-C out through the bottom wall;
- the 5 in HDMI screen in the bezel. The bezel closes the box with four M3 screws into inserts in the top and bottom
  walls.

**Door.** A skirt (78.8 mm bore) slips 12 mm over the window's DN40 nut and centers the unit. Four 8 × 3 mm N52
magnets in the back wall sit on the nut's face, outside the PTFE ring. A shallow recess clears the PTFE ring. The
Camera Module 3 Wide sits on the window's axis, its lens 1 mm into the nut's opening. The Pi 5 screws onto the Touch
Display 2's back, as Raspberry Pi intends, and the bezel closes the box. The box is offset 12 mm toward the door's front
edge and 7 mm up, so that, seen along the axis, it clears the hinge plate (27 mm from the nut), the furnace (34.6 mm
above it) and the stack's flange (8 mm below it). Take it off before opening the door.

**Top.** Not an ordered part. Nothing for the arm has been ordered or delivered, as far as the threads show. It is
built from:

- **bought, about $90 in October's [list](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/c4827e9/atomizer-viewport-cameras/shopping/shopping_2026-10-07.md):**
  a switchable magnetic base, a 5/8 in aluminum bar for the post, a 500 mm 2020 extrusion (no cutting now), M5 T-nuts
  and screws, and 5/8 in shaft collars. That list also has an off-the-shelf alternative, a SmallRig magic arm.
- **printed:** the detent collar, the hub, the camera pod, its lid and yoke, and the display box and bezel.

To put it together:

1. Stand the magnetic base on the cabinet's top at its front-left corner, where Gage pointed (1603 mm off the floor).
2. Screw the post into the base (tap the bar M8).
3. Clamp the detent collar to the post (M4). Its two dimples, 90° apart, are "working" and "parked".
4. Fit the hub, which turns on the post, and its M6 ball plunger, then a shaft collar on top.
5. Slide the extrusion into the hub and lock it with an M5 into a T-nut.

The camera pod hangs under the extrusion 372 mm out, on a yoke that pans (one M5 into the bottom slot) and tilts (an
M5 through the pod). The pod holds the HQ Camera's lens front 200 mm from the window, on the line through the window
to the melt: 68° below level, 23° off the window's normal. The display box hangs at the tip, facing the operator and
tipped down 25°. Swing the arm 90° back over the cabinet to keep it out of the way while loading the crucible. The
lid clears the unit in either position: it swings sideways about a front-to-back hinge, and in the model the unit's
nearest part (the lens) is 15 mm in front of the lid's front face.

## What the cameras see

- **Front HQ:** the 41° port now points at the plate. In the 8 October set-up (the stack slid back 75 mm), the stream
  lands on the plate 8.6° below the port's axis, just outside the HQ's picture, which is ±8.4° tall. So the HQ sits
  on a 6° wedge (its four bosses are cut to the tipped board). The landing point is then 2.6° below the picture's
  center, 227 mm away, where the picture covers 89 × 67 mm. The training and 6 October set-ups land higher, out of
  the HQ's view; the Wide camera covers those. Checked with the machine model's `landing()`.
- **Front Wide:** its lens is 1.4 mm below the ring's face. If the ring's bore stays 65 mm wide all the way down to the
  glass, the bore's wall fills the outer edge of its picture on the 3 o'clock side. A photo looking straight into the
  hole, or the bore's width halfway down, would settle whether to drop the camera deeper on a snout.
- **Top HQ:** with the 16 mm lens it covers about 175 × 130 mm at the melt (450 mm away). The window, 200 mm in
  front, is about as big as the picture, so its frame may darken the corners.

## Measurements used

From `MEAS` in [`housings.py`](housings.py). "Est." values are not measured yet.

| | Value | Source |
|---|---|---|
| LED ring | 168 across flats, 49 deep, 140 face, 65 hole | IMG_0809/0810, A, IMG_0828, IMG_0812 |
| Ring face to the glass | 35 | Gage's "C" |
| Switch pod | 85 × 30 footprint, 46 deep, at 3 o'clock | IMG_0811, IMG_0827, IMG_0821 |
| Front port's nut, glass | 148.1, 99 | IMG_0813, IMG_0814 |
| Front port's slope | 41°, read as the axis rising from level | comment |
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
  measured port parts, and against the unit's other parts (`checks` in `parts.json`).
- **On the machine:** the units sit where the stills show. The model away from the measured parts is an estimate from
  training videos, so clearances to it (other than those measured) are not checks.

## Not done, or to check

- **Nothing is printed.** Print the front box's base plate and spigot alone first (about 4 mm tall) and try it in the
  ring's hole; likewise a ring of the door skirt on the nut.
- **The 41° reading.** If the phone lay flat on the ring's face, the axis rises 49°, and the HQ's wedge changes. It is
  `PORT_TILT` in `viz3d/model.py` and `F_HQ_TILT` in `housings.py`.
- **One camera or two at the front port** is still open (Sterling, 4 November). Without the Wide camera, its bosses can
  stay empty or come out of the box.
- **Unmeasured:** how far the door window's nut stands off the door (the skirt is 12 mm deep, so the nut must stand
  off more than that), and the lid window's height. The 2.8 in display's outline is assumed (62 × 86 × 8), and the
  Elecrow's depth (15).
- **Not modeled:** cables, screws, inserts, the ball plunger and the T-nuts; the Pi 5's connectors are simplified.
- **The magnets' hold** depends on the nut: stainless steel often holds a magnet only weakly. Gage says the magnets
  can go on the nut or on the door the window looks through. They are on the nut here; if it holds weakly, the back
  wall can carry them out to the door instead.
- **Onshape:** this repo has no Onshape API key, so the October Onshape document (byu-vcl #198) is unchanged. The STEP
  files import into it.

## Rebuilding

```bash
pip install cadquery pyvista                  # plus xvfb and gifsicle for the renders
python housings.py                            # STEP, STL, parts.json (about 10 s)
xvfb-run -a -s "-screen 0 1920x1080x24" python animate.py          # stills, sections and the three GIFs (about 3 min)
```
