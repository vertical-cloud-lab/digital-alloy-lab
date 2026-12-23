# Front port, door window and LED ring: photos of 21 December 2026

Gage Erickson's 13 measurement photos, posted on issue #147
([zip of PDFs](https://github.com/user-attachments/files/36682523/rePowder_Viewport_Photos_PDF.zip)), read off on
21 December. The copies in [`photos/`](photos/) are downscaled to 1400 px, with their metadata stripped. The two
`frame_*.jpg` files are training-video stills from PR #189's `measure/frames/`, used only to point at things.

![What the photos settle](fig_readings.png)

## Readings

"October model" is the Onshape model and measuring guide in PR #189 (`atomizer-viewport-cameras/`), whose machine
numbers were estimated from training-video frames. The codes are that guide's.

| Photo | What | Reading | October model | Code |
|---|---|---|---|---|
| IMG_0809 | LED ring, across (tape) | 170 mm | 162 | F1 |
| IMG_0810 | LED ring, one of its 12 sides | 45 mm, so 168 flat to flat and 174 corner to corner | | F1 |
| IMG_0811 | Switch pod ("light switch housing"), footprint | 85 × 30 mm | 90 × 45 × 55 | F2 |
| IMG_0812 | Hole through the ring | 65 mm | 75 | F8 |
| IMG_0821 | Pod position, seen from the front | 3 o'clock, cable gland at its bottom | 6 o'clock | F3 |
| IMG_0813 | Front port nut, across | 148.10 mm | 95 | F12 |
| IMG_0814 | Front port clear glass | 99 mm | 63 | F10 |
| IMG_0815 | Front port nut, a second diameter (its front face?) | 138 mm | | |
| IMG_0818 | Door window nut, across | 78 mm | 65 | L1 |
| IMG_0816 | Door window clear opening, inside the white PTFE ring | 36.93 mm | 45 | L4 |
| IMG_0819 | Door window nut, width of one wrench slot | 9.39 mm | | |
| IMG_0817 | Door window nut, another reading | display unreadable in the glare | | |
| IMG_0820 | Door window, face on: slotted nut, PTFE ring, the stack's flange right below it | photo | "threaded?" | L3 |

The 170, 45, 85 × 30 and 65 mm are the values Gage typed in the issue, since the tape is hard to read in those
photos. The rest are read off the caliper displays.

**Both windows are DIN 11851 ("dairy thread") sight glasses** with a slotted round nut. A 148 mm nut is size DN100
(thread Rd 130 × 1/4) and a 78 mm nut is DN40 (Rd 65 × 1/6)
([Alfa Laval DN100 nut](https://shop.alfalaval.com/en-ar/hygienic-fittings-din-en-10357-a--3266190/nut-f-dn100-hsf0-14301--1279581-),
[Alfa Laval DN40 nut](https://shop.alfalaval.com/en-us/hygienic-fittings-din-en-10357-a--3266190/nut-f-dn40-hsf0-14301--1279565-),
[AWH catalog](https://www.awh.eu/files/AWH/Downloads/Kataloge/DIN%2011864%20DIN%2011853/AWH_Katalog_Verbindungen-DIN11864-11853_DE.pdf)).
So the front port's glass is much larger than the October model had it (99 mm, not 63), and the LED ring's 65 mm
hole, not the glass, is what limits the front cameras' view.

## Second set (IMG_0826 to IMG_0829) and Gage's answers

Posted with the second zip ([PDFs](https://github.com/user-attachments/files/36685298/rePowder_Viewport_Photos_PDF_2.zip)),
read off on 22 December (UTC). The copies in [`photos/`](photos/) are the PDF pages at 1400 px, which carry no
metadata. Codes are from the figure below and the old guide.

| Photo | What | Reading | October model | Code |
|---|---|---|---|---|
| IMG_0826 | LED ring depth, front face to back edge (A) | 49 mm (typed; the caliper shows 48.x) | | F11 |
| IMG_0827 | Switch pod depth | 45.9 mm (caliper), read as the pod since A is the ring | 55 | F2 |
| IMG_0828 | LED ring's front face across; it dishes in toward the hole | 140.04 mm | | F1 |
| IMG_0829 | Door window nut's top up to the furnace above | 34.57 mm | | L7 |
| | Door window nut's bottom down to the stack's flange | about 8 mm | | L7 |
| | Glass up to the LED ring's front edge (Gage's C; the old guide's B) | 35 mm | | F9 |
| | Room above the ring (D) | none: the furnace foot touches the ring's back edge | ≈20 | F6 |
| | Front port slope (E) | 41° | 20° | F14 |
| | Lid window opening (J × K) | 68 × 58 mm | 60 × 64 | T1, T2 |
| | Lid window slope | 45° | 50° | T7 |
| | Top of the blue cabinet off the floor (H) | 63⅛ in = 1603.4 mm | 1600 | M4 |
| | Magnets (M, H) | the door unit's can go on the nut or the door; the arm's base on the cabinet's top | | |

- **The front port's 41°** is read as its axis rising 41° from level (its face leaning back 41° from upright). If it
  was read with the level lying flat on the ring's face, the axis rises 49° instead. Since 22 December the front
  unit's Camera Module 3 Wide is square to the glass and its HQ Camera tilts, so this changes no printed part, only
  where the plate sits in the pictures and the tilt the HQ needs (about 6° higher at 49°).
  It is `PORT_TILT` in [`../../housings/viz3d/model.py`](../../housings/viz3d/model.py).
- **IMG_0827's 45.9 mm** is read as the switch pod's depth. If it is the ring's depth at a facet, the pod's depth is
  still unmeasured; no housing touches the pod.

The housings drawn from these are in [`../../housings/`](../../housings/README.md).

## Asked for on 21 December, before the housings were drawn

![Still needed](fig_still_needed.png)

| | What | Code | Why |
|---|---|---|---|
| **A** | LED ring depth, front face to back edge | F11 | how far a sleeve can slide over the ring |
| **C** | Switch pod depth, and how far its front face sits behind the ring's | F2, F3 | the notch in the sleeve |
| **D** | Room above the ring, up to the furnace foot | F6 | how tall the front housing can be |
| **M** | Does a magnet stick to the door beside its window? | | the door unit is to hold on with magnets; most stainless steel won't hold one |
| **H** | Where the arm's magnetic base goes, whether a magnet holds there, its height off the floor | M3, M4 | the arm's length and height |
| B | Ruler through the ring's hole until it touches the glass | F9 | where the lenses sit |
| E | Port tilt: phone level flat on the ring's front face | F14 | the display's angle, the HQ's aim |
| F | How far the door window's nut sticks out of the door | L2 | the door unit's standoff |
| G | Nut down to the stack's flange; with the door open, the gap to the blue cabinet | L7, L8 | the door unit's size |
| J, K | Lid window: opening width × height, slope, center height off the floor | T1, T2, T7, T8 | the top camera's aim |

Bold rows are needed first. The rest stay adjustable estimates if they don't come. A photo with the tape or the
phone's level app in frame is as good as a number.

Two questions that aren't measurements:

1. Is the "back viewport" the small window on the left door, above the ultrasonic stack (IMG_0816 to IMG_0820)?
2. One camera or two at the front port? Sterling asked "Just one needed, no?" on PR #189 (4 November); the October
   design has two (HQ + Camera Module 3 Wide).

## Redrawing the figures

```bash
pip install matplotlib numpy pillow
python make_figures.py
```
