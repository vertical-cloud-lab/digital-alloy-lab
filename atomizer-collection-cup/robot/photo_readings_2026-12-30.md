# Photos of Dec 30 (Audrey Christiansen): the hoses from the right, and the touchscreen's swing arm

Fourteen photos that came with Audrey's finished answers on PR 647 (posted 2026-12-31 UTC, late on Dec 30 in Provo):

- one photo of the hoses from the right side (`20261230_171751.jpg`, attached to her comment), for photo question 6;
- 13 photos of the touchscreen's arm, in
  [`8207.zip`](https://github.com/user-attachments/files/37033623/8207.zip), for photo question 9.

Her answers themselves are in [`readings.md`](readings.md#her-answers-dec-30) and
[`photo_readings_2026-12-29.md`](photo_readings_2026-12-29.md#questions-for-audrey). In short:

- the rails' 460 and 205 are to their inside faces, remeasured about 463 and 205;
- E3's copper line is compressed air going into the atomizer;
- E6 is the touchscreen, and it is installed. Its "not yet installed" note meant some camera screens that aren't.
  It swings and tilts, so its distance from Mark A varies.

This file says what each photo shows and the numbers on her tapes and calipers. The numbers are read off the photos,
so they're approximate, a few mm on the tapes. Positions follow `readings.md`: from Mark A (the floor under the cone's
axis), x to the operator's right, y back into the machine.

![labeled photos](out/img/photo_key_2026-12-30.jpg)

The figure is drawn by [`photo_key.py`](photo_key.py) (`python robot/photo_key.py <folder> 2026-12-30`) from six of
the photos. The photos themselves aren't committed, since they're in the thread. Letters go on from the Dec 29 set's
A-E, skipping I.

## What each photo shows

| Badge | In the photo | What it is | Used for |
|---|---|---|---|
| F1 | A hose straight down below the coupling | The coupling's hose. Seen from the side, it stays in line with the coupling | Audrey's "the closer hose is in plane with the axis" |
| F2 | A thick hose nearest the camera | A hose coming down from above and looping at the floor, a little in front of Mark A. It looks thick because it's closest | Inside the stay-out zone (x over 66) |
| F3 | A hose clamp on a barbed fitting, low on the blue cabinet | A second hose, running back from the loop to the cabinet's front | "The other is in the stay out zone" |
| F4 | Tapes on the floor: "Edge", "A", "Flange Edge" | Mark A between the flange-edge marks, seen from the side | Places the photo: the front is on the left |
| F5 | The blue rail at the bottom right | The right rail; its front end is in line with Mark A | Agrees with Dec 29: the rails end about 4 mm behind the axis |
| F6 | Green handles | The handles under the chamber | |
| G1 | A black screen, seen from behind | The touchscreen (E6) | Answer 9 |
| G2 | Two parallel bars | The arm's first link, from the wall plate to the elbow | J |
| G3 | One bar | The second link, from the elbow to the screen's head | K |
| G4 | A black plate on the blue cabinet | The arm's wall plate, beside the chamber's round right end | Where the arm swings from: its place from Mark A isn't measured yet |
| G5 | A red knob on a yellow plate | The red rotary switch, just below the wall plate | Question 2 below |
| G6 | The gray cylinder | The chamber's round right end | |
| H1 | The tape's lower end, taped down at the bottom of the cabinet by the base rail | The zero for H2 and H3 | Question 1 below: the floor, or the rail? |
| H2 | The red rotary switch | About 39-42 in on the tape, 0.99-1.07 m | Question 2 below |
| H3 | The wall plate's top | 52.3 in on the tape, 1.33 m (close up in 8215) | The arm's height |
| H4 | The gray cylinder | The chamber's round right end, from the right | |
| J1 | A tape along the first link's upper bar | About 200 mm (7.8 in) from the wall plate's pivot to the elbow's | The arm's reach |
| J2 | The tape's hook at the wall plate's pivot barrels | | |
| K1 | A tape along the second link | About 142 mm (5.6 in) from the screen head's pivot to the elbow's | The arm's reach |
| K2 | The tape's hook at the screen head's pivot | | |
| L1 | A tape down the screen's back from its top edge | About 222 mm (8.8 in) to the head's tilt pivot | Where the screen sits on the arm |
| L2 | The screen's bottom edge | About 300 mm below its top | The screen's height |

The eight photos not in the figure:

| Photo | What | Reading |
|---|---|---|
| 8207 | Calipers across the screen head's tilt joint | 18.84 mm |
| 8208 | Calipers across a pivot barrel at one end of a link | 15.73 mm |
| 8209 | Calipers across the wall plate's top pivot barrel | 19.85 mm |
| 8210 | The arm and the wall plate from the right, with the calipers as in 8209 and the red switch below | |
| 8213 | A tape down the wall plate from its top | Bars at about 43-72 and 105-130 mm down; the bottom screw about 156 mm; the plate about 170 mm tall |
| 8215 | Photo H's tape at the wall plate's top, close up | 52.3 in (132.8 cm) |
| 8220 | A tape across the screen's side | About 59 mm deep |
| 8221 | The screen's side from the other way, the tape hooked on its back | Not read: what it spans isn't clear |

## What they show

### The hoses (photo F)

- **It's taken from the right, looking left.** The front is on the left of the photo and the blue cabinet on the
  right, as the floor tapes show (F4).
- **The coupling's hose drops straight down below the coupling (F1),** as Audrey said: it hangs in the plane through
  the axis.
- **The other hoses all stay right of the zone's edge.**
  - A thick-looking hose (F2) comes down from above and loops on the floor, a little in front of Mark A. How far in
    front can't be read without a tape in the photo.
  - A second hose (F3) runs back to a barbed fitting with a hose clamp, low on the blue cabinet's front, 148 mm
    behind the axis.
- **It changes nothing.** Audrey's stay-out zone has no front or back limit: everything right of x 66, from the
  couplings down to the floor, is out of bounds. The 3-D scene draws the zone from the chamber's front to the
  cabinet's front, which covers what the photo shows except, perhaps, the front of F2's loop.
- **The right rail's front end lines up with Mark A (F5),** as the Dec 29 readings found: it ends about 4 mm behind
  the axis.

### The touchscreen (photos G-L and the rest)

- **Where it is.** The screen hangs on a two-link arm (a full-motion monitor mount). The arm's wall plate is bolted to
  the blue cabinet, beside the chamber's round right end (G4). The red rotary switch on its yellow plate is just
  below it (G5). Photo E of Dec 29 shows the screen there: on the cabinet's front, to the right of the chamber.
- **How high.** These are above the tape's lower end in photo H, which is either the floor or the base rail
  (question 1):
  - the wall plate: its top at 52.3 in (1.33 m), and about 170 mm tall (8213), so about 1.16-1.33 m;
  - the first link's two bars: about 1.21-1.27 m;
  - the red rotary switch: about 0.99-1.07 m.
- **How far it swings.** The first link is about 200 mm between pivots (J), and the second about 142 mm (K). So the
  screen's head can be anywhere within about 340 mm of the wall plate's pivots, at about the arm's height, and the
  screen tilts on the head. The pivots are about Ø20 (the wall plate's, 8209), Ø16 (8208) and 19 mm across (the
  head's tilt joint, 8207).
- **The screen.** It's about 300 mm tall and 59 mm deep (L, 8220). Its tilt pivot is about 222 mm below its top edge,
  so its middle is about 70 mm above the pivot. Its width wasn't taped; the 3-D scene draws it 400 mm wide, an
  estimate.
- **What it means for the arm.** There's no one distance from Mark A: before a run, the screen can be swung toward
  whatever presses it. The Dec 24 base study drew the screen fixed on the far side and found it out of reach. The new
  base study (waiting on F1) should treat it as a screen on a 340 mm arm. That needs where the wall plate is: how far
  right of Mark A and how far back. That's now part of F7.
- **In the 3-D scene.** Since 2026-12-31, `scene3d.py` draws byu-vcl's refined model, which already has the screen
  on a swing arm, placed from the training videos: x 327 to 697 and z 1319 to 1581
  ([`out/refined_compare.md`](out/refined_compare.md)). The links, the screen's size and the heights above are for
  the model's next update. If the screen's tilt pivot is at about the arm's height, its top is about 1.46 m up when
  photo H's tape starts on the floor, or 1.60 when it starts on the rail, close to the model's 1.58. That's a hint,
  not an answer: the model's heights here are from videos. The model's red switch on its yellow plate (x 192 to 272,
  z 1055 to 1145, also from videos) is most likely the one in G5 and H2.

### The chamber's round right end

Photos F, G, H and 8210 show the chamber's round right end, from the right and from above, beside the touchscreen's
wall plate and the couplings. Photo E of Dec 29 was the only view of it before. Where it ends is open: the drawings
now use byu-vcl's refined model's x 62, and a camera fit of photo E puts it near 184, somewhere from about 95 to 235
([`out/refined_compare.md`](out/refined_compare.md)). None of these photos has a tape on it, so they don't settle it
either. One tape from Mark A to the end's right edge would.

## Questions for Audrey

1. **Photo H (8214):** does the tape start on the floor, or on the base rail? The heights of the wall plate and the
   red switch are read from it. On the rail's top, they'd be 134 mm higher.
2. **The red switch:** the Dec 29 sheet's big red switch is about 1.2 m left, 0.97 m back and 0.51 m up. The red
   rotary switch in these photos is on the right of the chamber, under the touchscreen, about 1 m up. Are they two
   different switches?
3. **The touchscreen's wall plate (F7):** how far right of Mark A is it, and how far back, to the pivot barrels' axis?
