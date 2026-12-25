# Environment: powder, argon, humidity, vibration, cleaning

Part of the [installed review](README.md). Labels: **verified** (read in a file or a maker's document),
**model**, **estimate**, **suspected**. Where the room's facts come from is in
[`setup/current_setup.md`](setup/current_setup.md), section 6; source documents are in
[`sources/FACTS.md`](sources/FACTS.md), sections 12, 21 and 22.

## Short answer

- **Powder is the one that needs a change, and it is a change to the box.** The machined box is no
  longer the IP54 box Hammond sells: it has an open USB cutout, a gap around the DB-25 and a hood
  that doesn't sit flat on the leaning wall. The room handles aluminum powder, which conducts.
  Close the four openings; nothing on the board changes.
- **Argon costs cooling, and only if it fills the space around the box:** 5 to 6 K of the
  air-temperature limit (simulated). No voltage on the board can start a discharge in argon.
- **Humidity and vibration are fine** at anything the room's documents describe. The board's first
  bending mode is about 90 Hz (estimate), clear of the 57.5 Hz motors.
- **Cleaning:** lid on, damp wipe outside, no compressed air. Lid off only with the machine's powder
  put away.

## 1. Metal powder and dust

**What is true of the setup (verified in the documents).**

- The room is the lab's powder room. FT-1 runs AlSi10Mg first, then 6061 and 7075.
- At P3 the box is 317 mm from the process box and 132 mm from the chamber's exhaust HEPA housing
  (computed from the CAD). Where FT-1 is depowdered is not written down.
- Hammond: the 1590D is "designed to meet IP54" as sold, from the lap joint between lid and body, with
  no gasket; a gasket kit makes it IP65.
- The general design keeps electronics out of powder zones and does not rate them for powder.

**What the box's openings are, after machining** (from the box model and the [fit report](fit/FIT.md)).

| Opening | Size | With cables on | Smallest fix (all are box changes) |
|---|---|---|---|
| USB cutout, right end wall | 12 × 9 mm | Slits of about 0.5 mm beside the plug | A grommet or a closed-cell foam collar on the cable, pressed against the wall. Or a panel-mount USB feed-through |
| DB-25 cutout, front wall | 41 × 11 mm | About 1 mm all round J2's shell, because its flange stands 2.4 mm behind the wall | The conductive spacer frame the fit report asks for closes it |
| Three terminal cutouts, under the hood | 14 to 22 mm wide | Covered by the hood, but the wall leans 1.1 mm over the hood's height, which opens its lower edge by most of the gasket's 1.5 mm | Bend the hood's tab to 92 degrees, as the fit report says |
| Lid joint | Lap joint, six screws | Dust-protected as sold | Hammond's gasket kit if dust is found inside. With it, torque the lid screws to 25 to 30 cN·m (Hammond) |
| Floor: four standoff screws, four M4 mounting screws; wall: PE stud, hood screws | | Filled by their screws | none |
| A RESET button hole, if added (fit report, D) | 12.2 mm | Filled by the button | A sealed (IP65 or better) button |

**What goes wrong, and how sure.**

- **Conductive dust across an isolation gap (suspected, low).** The smallest gap between two isolated
  grounds is 0.95 mm, at PS2's pins (Dec 17 SI study). Powder for this process is typically sieved to 15 to 63 µm (general figure). A film of
  it across a gap does not hurt anyone (every circuit here is extra-low voltage), but it joins grounds
  that are meant to be apart and can short fine-pitch pins (the 0.5 mm pitch logic parts).
- The box has no fan and no vents, so dust enters only by settling and by the box breathing as it
  warms and cools: about 45 mL of room air a cycle (estimate: 0.9 L of air, 15 K). That is slow.
- **How sure:** the openings are measured; how much powder is in the room's air at P3 is unknown.
  The documents can't settle it, so the first inspection does: after the first month, lid off, wipe
  the floor of the box with a white swab. Gray on the swab means fit the lid gasket and re-check the
  four openings.
- **Coating the board is not needed up front.** If dust does get in, a brushed acrylic coat over the
  three isolation gaps is the next step. IEC 60664-3 lets a coated board count as the cleanest
  pollution class (TI's seminar on creepage, in FACTS.md). Keep it off connectors, test points,
  switches, jumpers and the Pico's USB socket.
- **Combustible dust is outside this review.** Aluminum powder falls under Group E in the US
  electrical code. Whether the area around the bench is classified, and what that asks of an
  ordinary metal box with 24 V inside, is a question for the lab's safety review, not something this
  review can sign off. The text of NFPA 484 was not readable from here.

## 2. Argon

- **Where it could come from (verified in the documents):** the chamber's exhaust runs through the
  HEPA housing 132 mm from the box and on to the building exhaust; the process box's relief valve on
  the door top discharges sideways into the room and its seat may weep. A room O₂ monitor closes the
  argon supply. The room has 15 to 18.5 air changes an hour.
- **Cooling (simulated, [heat report](thermal/THERMAL.md)).** Argon conducts heat 0.61 times as well
  as air. If the air inside and around the box were all argon, the air-temperature limit would drop by
  4.6 to 6.2 K. In a ventilated room that is a bound, not an expectation.
- **Breakdown (verified, with one estimate).** The lowest voltage that can start a discharge in argon
  is 137 V, against 327 V in air (Paschen minimum). No steady voltage on the board comes near:
  24 V in, 30 V at most on a rail, clamps at 58 to 94 V. A fast transient or a static discharge across
  an isolation gap is different: a gap in argon holds roughly a quarter to a third of what it holds
  in air (general figure, not checked against a source). That makes the `GND_L` tie in the
  [noise report](noise/NOISE.md) a little more worth having, and changes nothing else.
- Argon does nothing chemically to the parts.

## 3. Humidity and water

- **The room (verified in the documents):** a dehumidifier holds the room well under 70 % RH. The
  control program refuses to arm when the dew point is within 2 K of the cooling loop's supply.
- **The box runs warmer than the room** (its wall is 7.5 K above the air at typical load,
  simulated), so nothing condenses on it or in it while it is on.
- **Water lines (suspected, low).** The head's cooling hoses pass about 0.4 m from the box and their
  routes are not settled. Don't run a hose or a fitting above the box: with its cutouts it no longer
  sheds drips the way an unmachined box does.
- **Altitude:** 1,387 m. The heat model already uses 85.5 kPa. Clearance tables apply unchanged up to
  2,000 m (IEC 60664-1's base altitude; from memory, not re-read).

## 4. Vibration

Sources in the documents: chiller and pump motors at 57.5 Hz on the floor, fans near 33 Hz, a 120 mm
fan on the process box, the hopper's vibration motor (frequency not stated), the recoater and the
piston's stepper. The gantry's own first mode is 33.7 Hz. No level in g is given anywhere.

**The board on its standoffs (estimate, [`environment/board_modes.py`](environment/board_modes.py)).**
A plate model with the four standoffs as pinned points and the heavy parts as point masses. The
method reproduces the textbook value for a corner-supported square plate (7.111 against 7.11).

| Setup | First mode, nominal (range) | Deflection under a 3 N press on BOOTSEL |
|---|---|---|
| Four standoffs, as designed | 91 Hz (79 to 101) | 0.41 mm |
| J2 also held to the box wall by its jack screws | 153 Hz (131 to 170) | 0.36 mm |
| One support post under the Pico's end, near (160, 30) | 100 Hz (86 to 111) | 0.05 mm |
| Posts under the Pico's end and the center | 186 Hz (161 to 204) | 0.05 mm |

- **Why the corner matters.** The four mounting holes are at (5, 5), (5, 93), (161, 93) and (106, 5).
  The Pico and its USB socket sit in the corner the fourth hole could not reach, 54 mm outside the
  line between the two nearest standoffs. The second mode, near 158 Hz, is that corner.
- **Verdict: fine.** 91 Hz is 1.6 times the motor line and well above the fans; even the soft end of
  the range (79 Hz) clears 57.5 Hz by 37 %. At resonance with 0.05 g on the box and a sharp resonance
  (Q of 30), the board moves 45 µm against its standoffs, about a tenth of what the usual rule of
  thumb for solder-joint fatigue allows (Steinberg's, from memory, not re-read).
- **What is not known:** the hopper motor's frequency and the level on the bench top. Both are one
  line on the [bench list](BENCH.md) (item 14).
- **Free improvements:** the spacer frame that the fit report asks for holds J2 to the wall and lifts
  the first mode to about 150 Hz. A stick-on support post under the Pico's end, wherever the bottom
  side is clear (JP1's pins are near), takes a press on BOOTSEL from 0.4 mm to 0.05 mm.
- **Connectors.** The DB-25 has jack screws. The three terminal plugs hold by friction, and the
  glands take the cables' pull. The micro-USB plug holds by its latch springs only and has no
  strain relief: tie the cable down within 100 mm.
- **The two tall parts** (PS1 and PS2, 10 mm, four through-hole pins each) and C1 (10 × 10 mm,
  surface-mount) need no staking at these levels (estimate).

## 5. Cleaning

- **Outside, lid on:** damp wipe, "damp, not flooded", as the machine's own rule has it. Isopropyl
  alcohol is fine on bare cast aluminum and on the glands.
- **No compressed air**, on the box or near it (the room's rule). Air drives powder through the
  slits that settling can't reach.
- **Vacuum:** only the room's unit listed for metal dust (its listing for Group E is still an open
  question in the lab's documents).
- **Lid off:** machine's powder put away first, wrist strap on (the board's static protection is at
  its connectors, not at its test points). Dry lint-free swab or the listed vacuum's brush; alcohol
  on the board only with power off, and keep it out of SW2, the jumpers and the USB socket.
- **If the box is painted white for the sun case** ([heat report](thermal/THERMAL.md)): paint the
  lid's top and the walls only. Mask the lid's lap joint, the six screw seats, the PE stud's pad
  and the hood's seat, or the box stops being one shield.

## 6. Checked and found fine

- Every steady voltage on the board against argon's breakdown minimum.
- Condensation while powered.
- The board's first mode against every source frequency the documents name.
- A press on the Pico's button with no support under it (0.4 mm, model).
- The sealed-box assumption in the heat model: sealing the openings costs nothing, because the
  model never counted air exchange.

## 7. Could not check

- Powder concentration in the room's air at P3, and where depowdering is done.
- Vibration levels on the bench, and the hopper motor's frequency.
- The area's classification for combustible dust.
- Argon's breakdown strength against a source (the Paschen minimum is sourced; the "quarter to a
  third" is not).
