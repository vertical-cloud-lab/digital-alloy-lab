# FT-1 scan controller: mechanical fit in its box, as installed (rev A1 review)

Scope: the routed rev A board (rev A1 round 2 keeps the same parts and positions) in the Hammond 1590D of
[`enclosure/`](../../../../enclosure/README.md), with its cables on. Nothing here has been built or measured on a part.
Nothing in `enclosure/` was changed.

## Answers in short

- **Can someone probe it and reset it with the lid on? No.** No opening reaches or shows anything on the board, and
  the box has no RESET button, so a closed box can never set the permit latch. The smallest fix is a push button on
  J9 through one hole in the rear wall: a BOX change, no board change (section D).
- **A. The board fits the real casting.** In Hammond's own solid model the tightest places are the notch's mouth
  and the two front corners, 0.90 mm each. The notch's 0.73 mm survives and grows; the corners' 1.06 mm shrinks.
- **The box model is wrong about the casting.** The real 1590D's walls are 2.25 mm thick at every height and lean
  2 degrees on both faces. The model has a straight outside and 3.4 mm of wall at the connectors. The body is
  52.0 mm tall, not 54.1, and the lid's lip hangs to z = 50.1, not 52.0. So the DB-25 spot face can't be cut
  (0.2 mm would be left), and the cut list has to be redone from the real wall.
- **B. None of the three pluggable terminals goes through its cutout** (wrong height), and the DB-25 plug stops
  3.4 mm short of full mate as designed. Both are BOX fixes.
- **C. The STATUS IN cable does not pass an M16 gland**, the hood can't slide back on EMC-glanded cables, and the
  clamp screws can't be reached with the hood on.
- **E. The board goes in flat**: lowered 4 to 5 mm back from its place, then slid forward (5.42 mm of room, 3.5 mm needed).
- **F. The USB cable has no strain relief**; the hood's cables hang on 4.4 threads of M3 in a 2.2 mm wall.

## Where the numbers come from

| Label | Source | Used for |
|---|---|---|
| **[STEP]** measured from the maker's model | Hammond's own solid model of the 1590D: `1590D.stp` (Autodesk Inventor 2014 export, 2014-07-28; body, lid, six screws) inside Hammond's STEP/IGES zip, read from the Internet Archive's copy, <https://web.archive.org/web/20261111080130id_/https://www.hammfg.com/files/parts/stp/1590D.zip?v=1697661992> (sha256 `355dff63...2a3aaf`). [`casting_from_step.py`](casting_from_step.py) → [`casting_from_step.json`](casting_from_step.json) | Check A's clearances, walls, heights, floor, lid, bosses |
| **[Hammond]** measured from the maker's drawing | Vector geometry of Hammond's dimensioned drawing, <https://www.hammfg.com/files/parts/pdf/1590D.pdf>, scaled by its own dimensions; one edge is good to about 0.06 mm. [`casting_from_drawing.py`](casting_from_drawing.py) → [`casting.json`](casting.json) | The wall lines used in sections B to D; a second reading of check A |
| **[board]** measured | The routed board's STEP (`kicad/out/scan-controller.step.zip`, 187 part solids), `design/board_spec.json`, `kicad/out/placement.json` | Outline, notch, every part's position and height |
| **[KiCad]** measured | KiCad packages3D models, <https://gitlab.com/kicad/libraries/kicad-packages3D> (CC-BY-SA 4.0): the three Phoenix headers, DSUB-25 socket and pins, Raspberry Pi Pico | Header bodies, D shells, Pico button and LED |
| **[KEFA]** data sheet | KEFA's KF2EDGR and KF2EDGK sheets as LCSC serves them (links in section B) | Plug and header bodies |
| **[review]** | `review/2026-12-23/pinouts-critical/REPORT.md` (CONNFLY's J2 sheet) | J2's flange and jack screws |
| **[model]** estimate | The earlier CadQuery model: `enclosure/scan_enclosure.py`, `enclosure/out/enclosure.json` | Cutout sizes and positions, hood, gland positions, labels, USB plug 11 x 8, backshell 55 x 17 |
| **[unverified]** | Catalog values from memory | Gland hex and thread, jack-post hex, backshell, button sizes, cable ODs |

**What could not be downloaded.** Hammond's own site answers HTTP 403 with a JavaScript check for the STEP, IGES
and product pages (only the drawing PDF comes through), so the solid model is the Internet Archive's copy of
Hammond's file, captured 2026-11-11. Phoenix Contact, LAPP and TE answered 403: no mating-plug, gland, jack-post or
backshell model was read. The private vendor cache has none of these parts. No vendor file is in this folder; the
downloads stay under `/tmp/vendor3d/`. The solid model turned up after sections B to D were computed, so those use
the drawing's wall (2.20 to 2.23 mm thick); the model says 2.25 mm, which moves their numbers by 0.05 mm or less.

## The real casting against the model's assumptions

![Cavity contours from Hammond's drawing](casting_contours.png)

| Quantity (box frame, mm) | Earlier model | Hammond's solid model [STEP] | Hammond's drawing, vectors [Hammond] |
|---|---|---|---|
| Body height (the rim) | 54.1 | **52.00** | 52.0 |
| Lid | plate 1.9, lip down to z = 52.0 | 4.0 thick at its edge, plate 2.5 (inside face at z = 53.5), **lip down to z = 50.1** | the same (the drawing's 5.90 and 51.00) |
| Long walls, outside face | straight, at 59.75 | leans 2 degrees: 59.75 at the rim, 58.58 at the DB-25's height, 58.06 at z = 3.5 | 59.75, 58.60, 58.09 |
| Long walls, inside face | 55.805 at z = 2.5 to 57.50 at z = 54.1 | 55.81 at z = 3.5, 56.11 at the board's top, 57.50 at the rim | 55.86, 56.16, 57.55 |
| Wall thickness, long and end walls | 3.95 at the floor, 3.4 at the DB-25, 2.25 at the rim | **2.25 at every height** | 2.23 to 2.20 |
| Cavity at the rim | 183.25 x 115.00 | 183.24 x 114.99 at z = 51.9 | 183.22 x 115.04 |
| Cavity where the walls meet the floor fillet | 178.86 x 111.61 at the floor | 179.86 x 111.61 at z = 3.5; the floor fillet is 1.0 mm | 179.85 x 111.61. The drawing's 178.86 "inside length" matches neither this nor the flat floor (177.79) |
| Between the middle bosses | 100.11 at every height (cylinders, r 4.945) | 100.11 at z = 3.5, 100.60 at the board's bottom, 103.49 at the rim: the drawing's 100.11 is the narrowest place, at the floor | bosses reach 4.89 to 4.92 from the screw axis at z = 3.48, 3.24 to 3.26 at the rim |
| Boss shape | round | drafted 2 degrees and blended into the walls: the middle bosses are 5.2 wide each side on the screw line at the floor, and the corner bosses' blends run 6.4 along both walls | the same |
| Outside corners | radius 6.0 (est.) | radius 6.00 at every height; the bottom outside edge is rounded about 1.5 | not measured |
| Lid screw holes | 12 deep | 13.7 deep; screws on (+-89, +-55) and (0, +-55) | 178 x 110 |
| Floor | 2.5, flat | 2.50 at every probe; **no ribs or pads**; raised lettering 0.25 mm high at the center (x -4.2 to 3.8, y -11.3 to 10.7) | lettering drawn; height not shown |
| Mass at 2.74 g/cm3 | body 443 g, lid 122 g | body 351 g, lid 165 g | |

The two readings of the real casting agree: at the board's bottom face the cavity traced from the drawing and the
solid model's section differ by 0.003 mm on average and 0.13 mm at worst (at the boss blends). Ejector-pin
marks are in neither (can't tell).

## A. Board in the real casting

![Board in Hammond's solid model at z = 10.5](board_in_casting_step.png)

Method: [`casting_from_step.py`](casting_from_step.py) sections Hammond's solid at the board's two faces and
measures from the board's outline to the section [STEP]. [`board_in_casting.py`](board_in_casting.py) does the same
against the contour traced from the drawing [Hammond] and adds every part's solid ([`board_in_casting.png`](board_in_casting.png)).
The board is where the model puts it (box_x = x - 83.0; box_y = -55.12 + (100.0 - y); bottom at z = 10.5). Run
against the model's own cylinder, the same code gives 0.735 mm at the notch (the model's 0.73).

| Check | Earlier model | Hammond's solid, board bottom (top) | From the drawing | Verdict | Note |
|---|---|---|---|---|---|
| Notch to the front-middle boss | 0.73 | **0.90** (0.97) | 0.83 | Pass: it survives | The nearest point is no longer the boss's crown (1.0 mm now) but the notch's mouth at x = +-6.0, where the boss blends into the wall |
| Front corners to the corner bosses | 1.06 | **0.90** (0.97) | 0.82 | Pass, tighter than the model | The corner boss's blend runs along the front wall past the board's corner at x = +-83.0 |
| Front edge to the front wall | 1.00 (plan) | 0.93 (0.99) | 0.94 | Pass | |
| Sides to the end walls | 6.77 | 7.18 | 7.14 | Pass | |
| Back edge to the back-middle boss | 5.18 | 5.42 | 5.44 | Pass | |
| Back corners to the corner bosses | | 7.07 | 7.07 | Pass | |
| Every part's solid (187 solids, bounding box at its lowest height) | "nothing touches but J2's flange" | | nearest: J1 0.86, J3 and J4 0.88 (their mating faces at the board edge, in front of their cutouts); next R35 at 3.8; J2 passes the wall through its cutout | Pass | [board] solids are KiCad's library models; KEFA's real J1 stands 0.9 mm further out (section B) |
| Tallest part to the lid | 27.4 under a lip at z = 52.0 | J2's top at z = 24.59: **25.5** under the lip (z = 50.1), 28.9 under the lid's inside face (z = 53.5) | | Pass | PS1 and PS2 have no solid in the board's STEP (10.16 mm est.: lower than J2) |
| Lowest point to the floor | | J2's pins at z = 6.69: 4.19 above the floor (the 0.25 mm lettering is at the center, not under them) | | Pass | |
| M4 pan heads on the floor (+-60, +-25) | | nothing under the board stands over them; 4.9 to the board; 53 from the lettering | | Pass | head 8 x 3.1 (ISO 7045, [unverified]) |
| The four standoffs on flat floor | | hex corners 3.82 mm or more from the floor fillet (MH2, MH3) | 3.55 | Pass | 5.5 mm hex against the section just above the floor |
| PE stud's washer on the wall's inside (x = -78, z = 40) | | a 10 mm washer has 1.24 mm of flat wall before the corner boss's blend, an 11.8 mm flange nut 0.34 | 0.29 and -0.61 (the traced contour is carried up 36 mm by the draft and is off by about 1 mm there) | Pass | |
| Hood screw 1 (x = 7.3, z = 41) | | the tapped hole is 1.40 mm from the front-middle boss's blend; a nut inside would overlap it by 0.55 | | Pass tapped; **fail with a nut** | |
| J3 cutout's edge to the front-middle boss's blend | | 0.99 | 0.97 | Pass | |

**Casting tolerance: can't tell.** Neither the drawing nor the solid model states one, and Hammond's pages could
not be read. What the clearance can absorb: the tightest place has 0.90 mm, which leaves 0.50 mm after a 0.4 mm
error in the casting and 0.40 mm after 0.5 mm. On top of that come the four standoff holes, which the README has
drilled by hand (0.3 mm is a fair hand-layout error, est.), and 0.1 mm of play in the board's 3.2 mm holes. A
worst-case stack of 0.4 + 0.3 + 0.1 mm leaves 0.1 mm. **Smallest fix (neither):** don't lay the standoff holes out
from the outside of a leaning wall. Put the bare board in the box on 8 mm spacers with 0.9 mm shims at the notch
and the two front corners, and spot the four holes through it. **Optional (BOARD, rev A1):** notch R7 and
1.5 mm x 45 degree chamfers on the two front corners, if the routing there allows (not checked).

## B. Connector openings

Numbers are in [`connectors.json`](connectors.json), from [`connector_checks.py`](connector_checks.py). Labels:

- **[KiCad]** measured here from KiCad's packages3D models (`Connector_Dsub`, `Connector_Phoenix_MC`,
  `Connector_Phoenix_MSTB`; `https://gitlab.com/kicad/libraries/kicad-packages3D`, CC-BY-SA 4.0).
- **[KEFA]** KEFA's dimensioned data sheets for the parts on the board and their own plugs, as LCSC serves them
  (fetched 2026-12-25): [KF2EDGR-3.81](https://datasheet.lcsc.com/datasheet/pdf/11686e49efb193cb1c7cfe22ba6039ad.pdf),
  [KF2EDGR-5.08](https://datasheet.lcsc.com/datasheet/pdf/50dc2d683fb501b638dea6cde12ab25d.pdf),
  [KF2EDGK-3.81](https://datasheet.lcsc.com/datasheet/pdf/6b2b4ec6dd35bff36972b4b411fdee32.pdf),
  [KF2EDGK-5.08](https://datasheet.lcsc.com/datasheet/pdf/976c61d45369c406685d0a029c29bc60.pdf). Where a number
  isn't dimensioned (how far the plug's nose sits from its two faces, the header's cavity), it is measured from the
  drawing's vector lines and scaled by the sheet's own dimensions, good to about 0.15 mm.
- **[Hammond]** the real wall, from the vector lines of section A-A in
  [Hammond's drawing](https://www.hammfg.com/files/parts/pdf/1590D.pdf), good to 0.06 mm.
- **[review]** `review/2026-12-23/pinouts-critical/REPORT.md`, which read CONNFLY's data sheet for J2.
- **[model]** the earlier CadQuery model (`enclosure/out/enclosure.json`). **[task]** stated in the request.
- **[unverified]** catalog values from memory. Phoenix Contact, LAPP and TE all refused the runner (HTTP 403), so
  no mating-plug, gland, jack-post or backshell model or data sheet from them was read. Check these before cutting.

**The wall is thinner than the model's.** At the DB-25 (z = 18.35) the real wall is 2.22 mm, against the model's
3.4 mm, and its outside face is 1.15 mm further in than y = -59.75 and leans 2 degrees [Hammond]. Everything below
uses the real wall.

### B1. DB-25 (J2)

| Check | Number | Verdict |
|---|---|---|
| The 62 x 18 x 2.0 spot face | Leaves 0.22 mm of wall, not 1.42 mm [Hammond] | **Fail.** It can't be cut. |
| D cutout (41.0 top x 11.0, 10-degree sides) against a male shell | 0.96 mm a side and 1.35 mm above and below for KiCad's male DB-25 (38.60 x 8.30) [KiCad]; 0.79 and 1.32 mm for the standard's largest shell, 38.96 x 8.36 [unverified] | Pass |
| Plug seats fully, board as routed, jack posts on the wall's outside as the README has it | The plug stops **3.44 mm short** with no spot face, and 2.22 mm short with a spot face that leaves 1.0 mm | **Fail** |
| Plug seats fully, board as routed, J2's own jack screws brought through the wall | 0.0 mm short. Their tops stand 0.16 mm proud of the wall's outside face | Pass, with a box change |
| Plug seats fully if J2's flange sat on the wall (the model's assumption) | 1.02 mm short with posts on the 2.22 mm wall; 0.0 mm with a 1.2 mm spot face (1.0 mm left) | Can't tell without the spot face; pass with it |
| Backshell against the 62 x 18 spot face | With no spot face the backshell never meets the wall: the plug's flange stops 1.36 mm outside it. With one: 3.5 mm a side and 0.5 mm above and below for a 55 x 17 hood [model's estimate, unverified] | Pass (moot) |
| Jackscrews reach the posts | The posts' tops are 1.2 mm from the plug's flange at full mate, so any jackscrew with 4 mm of thread engages [unverified] | Pass |

How the seating numbers come about:

- A D-sub pair is fully mated with its two flanges about 6.0 mm apart: the male shell is 5.9 mm deep and the female
  6.0 mm [KiCad]; CONNFLY gives 5.9 mm [review]. A jack post's hex (4.8 mm, [review]; unverified for TE 5205818-2)
  has to fit in that gap.
- On the routed board the real CONNFLY part's flange face is 1.16 mm inside the board edge [review], which is
  2.42 mm behind the wall's inside face at the connector's height. Rev A1 round 2 keeps that position.
- So flange to wall outside is 2.42 + 2.22 = 4.64 mm, and a 4.8 mm post on top of that puts the plug's flange at
  9.44 mm: 3.44 mm short of the 6.0 mm it needs. No spot face can recover more than the 2.22 mm of wall.
- The shell's tip stands only 1.26 mm out of the real wall, not the model's 4.41 mm.

**Smallest fix, board as routed (BOX):** no spot face and no separate posts. Open the two 3.2 mm holes to 6.5 mm so
J2's own 4.8 mm jack screws [review] pass through the wall; 0.74 mm of wall is left between each hole and the D
cutout. The plug then mates fully on J2's own screws. The flange no longer touches the wall, so the README's "the
DB-25's shell bonds through its jack posts" needs a 2.4 mm conductive spacer frame between flange and wall, or
another bond. **Or (BOARD):** move J2 2.4 mm toward the edge in rev A1 so the flange meets the wall, and cut a 1.2 mm
spot face. The wall leans 0.63 mm over the spot face's 18 mm, so set the depth at the middle.

For check E: J2's shell reaches 3.5 mm past the wall's inside face and its jack screws 2.4 mm, so the board can't
drop straight down onto its standoffs.

### B2. Pluggable terminals (J1, J3, J4)

**None of the three plugs goes through its cutout.** The cutouts are wide enough but are the wrong height.

| | Plug body, w x h x length [KEFA] | Plug body, z | Cutout, w and z [model] | Side clearance | Height | Verdict | Cutout it needs |
|---|---|---|---|---|---|---|---|
| J3 LASER, KF2EDGK-3.81-4P | 16.04 x 11.10 x 8.9 | 8.79 to 19.88 | 18.6; 10.77 to 21.77 | 1.28 mm | hangs **1.98 mm below** the lower edge | **Fail** | z 8.2 to 20.4 |
| J4 STATUS IN, KF2EDGK-3.81-5P | 19.85 x 11.10 x 8.9 | 8.79 to 19.88 | 22.4; 10.77 to 21.77 | 1.27 mm | hangs **1.98 mm below** the lower edge | **Fail** | z 8.2 to 20.4 |
| J1 24 V, KF2EDGK-5.08-2P | 10.16 x 15.10 x 8.7 | 12.26 to 27.36 | 14.2; 11.30 to 22.30 | 2.02 mm | stands **5.06 mm above** the upper edge | **Fail** | z 11.7 to 27.9 |

- The plug's body starts at the header's face, which is about 1 mm inside the wall's inside face, so 2.2 mm of the
  body's length lies within the wall and has to pass the cutout.
- The 3.81 mm plug's nose is 2.80 mm below its screw face and 4.11 mm above its underside, and the header's cavity
  starts 0.69 mm above the board. So the body hangs 3.3 mm below the board's top surface (1.7 mm below the board).
  The 5.08 mm plug's underside is level with the board's top and it stands 15.3 mm above it. The model had guessed
  "plug ~9" centered on the header.
- **Smallest fix (BOX):** lower the J3 and J4 cutouts' lower edge by 2.6 mm and raise J1's upper edge by 5.6 mm.
  The hood (z 4 to 36) still covers all three.
- KEFA's headers differ from the Phoenix models the footprints use: 16.04 x 7.00 against 16.63 x 7.55 (J3), 19.85
  against 20.44 wide (J4), and 10.16 x 8.40 x 12.20 against 12.16 x 8.60 x 12.0 (J1) [KEFA, KiCad]. KEFA's 5.08 mm
  header has its face 10.9 mm ahead of the pins against Phoenix's 10.0 mm, so J1's face overhangs the board edge
  by 0.9 mm and comes within 0.1 to 0.4 mm of the wall's inside face, inside the cutout's outline.
- Phoenix's MC 1,5/x-ST-3,81 and MSTB 2,5/2-ST-5,08 are the same class (11.1 mm and 15 mm high [unverified]); read
  their drawings before cutting if Phoenix plugs are bought.
- **Clamp screws** are on the face away from the board, and the wires leave the rear face toward the glands, 5.5 mm
  (J3, J4) and 6.4 mm (J1) outside the wall.

### B3. USB

- The 12 x 9 cutout leaves 0.70 mm a side and **0.25 mm above and below** a micro-B boot at the USB limit of
  10.6 x 8.5 mm [unverified]. The cutout sits 0.2 mm off the receptacle's center in z [model], so the worst side has
  0.05 mm. Pass on paper for a boot inside the limit; can't tell for the cable on the BOM, whose boot wasn't
  measured.
- The boot has to stay inside that outline for 9.6 mm (receptacle 10.88 mm in, plug seated 1.3 mm off its face)
  [model]. The end wall is drafted too, so the real figure is about 1.4 mm less (est.).
- **Fix (BOX):** cut 14 x 10.5 mm.

## C. Under the hood

![Section through STATUS IN](hood_section.png)

| Check | Number | Verdict |
|---|---|---|
| Room for the cores to fan out | 19.7 mm (J3, J4) and 18.6 mm (J1) between the plug's rear face and the gland's inner end. The outer terminals are 8.8, 10.2 and 4.1 mm off the gland's axis, which takes S-bends of 13, 12 and 22 mm radius, against about 8 mm for a 20 AWG core | Pass |
| STATUS IN cable through M16 | 11.4 to 12.4 mm [task] against 4.5 to 9 mm (EMC) and 4 to 10 mm (polyamide) [BOM] | **Fail**, by 2.4 to 3.4 mm |
| 24 V and LASER cables through M16 | 5-core 20 AWG about 7 to 8 mm; 2-pair shielded about 6 to 8 mm [unverified] | Pass if those hold |
| A bigger gland for STATUS IN in this hood | M20 (7 to 12.5 mm): its lock nut, 27.7 mm across corners, fits the 29 mm inside height, but it leaves 0.0 mm to J1's M16 at their 22 mm spacing. M25 (34.6 mm) doesn't fit the height [unverified] | **Fail** |
| Two M16 glands at J4 and J1, 22 mm apart | 2.0 mm between flats and the corners overlap by 1.1 mm (20 mm hex [unverified]; the model's own 22 mm gives 0) | **Fail**: neither can be wrenched with the other in place |
| Screwdriver on the clamp screws, hood on | The hood's top is 14.6 mm (J3, J4) and 7.1 mm (J1) above the screw heads and has no holes | **No** |
| Screwdriver, hood off, plug mated | J3, J4: the screw axis is 0.53 mm inside the wall's outside face, 1.9 mm under the cutout's upper edge; a driver would need 48 degrees. J1: 1.1 mm outside the wall, but 37 degrees with the cutout it needs | **No**: unplug to wire |
| Hood slides back along the cables | Unplugging takes 6.7 mm (J3, J4) and 9.5 mm (J1) of travel, and reaching the plugs about 40 mm (est.). An EMC gland clamps the braid at one place, so the hood can't slide on the LASER and STATUS IN cables [unverified against LAPP's sheet] | **Fail** as described |

- The gland's inner end is 25.0 mm from the real wall: 32 mm of hood, less its 1.5 mm wall and 5.5 mm of thread
  (7 mm thread [unverified]). That leaves no room for a service loop.
- **STATUS IN uses 5 terminals.** The smallest fix is a 5- or 7-core shielded cable of 9 mm or less (neither BOARD
  nor BOX), or splitting the 12-core cable at a terminal strip upstream. Keeping the 12-core means an M20 gland, J1's
  gland moved at least 5 mm, and a hood that much wider (BOX).
- **Service (BOX):** make the hood in two pieces, a gland bracket that stays on the wall and a cover that comes off.
  Then the plugs can be pulled, wired on the bench and pushed back with nothing sliding on a cable.
- **The hood meets a leaning wall.** The wall leans 1.10 mm over the hood's 32 mm height. With the tab flat on it
  the hood's front drops 1.1 mm and its rear edges open by up to 1.1 mm at the bottom, which is most of the 1.5 mm
  gasket. Bend the tab to 92 degrees or trim the edges. The tab's M3 threads are in 2.22 mm of casting (4.4
  threads), not 2.7 mm.

## D. Access with the lid on

**Answer: no. With the lid on, nobody can probe the board, press RESET or BOOTSEL, move a jumper or read an LED.**
None of the 52 things checked can be reached, and none can be seen in service. This is a **fail** for RESET, which
the machine needs in normal use, and a pass (lid off is acceptable) for the rest.

- **RESET is the one that stops the machine (fail, sure).** The gate-permit latch starts off at every power-up and
  clears whenever a permit drops (O₂, sample valve, host beat, dwell). It sets only when a person presses RESET: SW2
  on the board, or a panel button on J9. The RP2350 reads the latch and has no output into it (`design/spec.md` §3a).
  SW2's top is 36.5 mm under the lid's lip (routed board; switch height 1.5 mm est.). J9 is fitted, but nothing is
  wired to it: the enclosure has no hole for a button and its BOM has no button (read: `enclosure/README.md` §2
  openings, `enclosure/out/enclosure_bom.csv`). So the closed box can never enable the laser gate. Every power-up and
  every permit drop would mean six lid screws and a finger on a live board.
- **The only opening that looks at the board is the 12 x 9 mm USB cutout**, in the right end wall. In service the
  USB plug fills it: an 11 x 8 mm overmold leaves 0.5 mm a side (earlier model's cutout and plug size). The DB-25
  cutout is filled by J2, and the three terminal cutouts are filled by their plugs and covered by the hood.
- **Everything else sits 29.5 to 38.0 mm below the lid's lip** (z = 50.1, Hammond's drawing; the earlier model had 52.0): the 2.54 mm headers are the
  tallest of these parts and the test pads the lowest (routed board's STEP).

![Top view: what the closed box lets a person reach or see](access_top_view.png)

### What was checked, item by item

`access_lid_on.py` writes `access_lid_on.json`. Positions are the routed board's (`kicad/out/placement.json`).
Heights are the solids in the routed board's STEP (KiCad library models), except SW2, which has no solid (1.5 mm,
est.), and the test points, which are pads. The Pico's BOOTSEL button and LED come from KiCad's Raspberry Pi Pico
model inside that STEP (library: https://gitlab.com/kicad/libraries/kicad-packages3D, `Module.3dshapes/RaspberryPi_Pico.step`);
it is a Pico standing in for the Pico 2, which has the same outline and USB position (the button and LED were not
checked against a Pico 2 model). Box frame: box_x = x - 83.0, box_y = -55.12 + (100.0 - y), board top at z = 12.1.

How sight and reach were tested: the board's parts are rasterized into a 0.2 mm height map from the STEP's solids.
A point has a sight line if a straight ray from it to some point of the cutout's outer rectangle also passes the
inner rectangle (the wall runs from x = 90.33 to 92.55 at the cutout, measured from Hammond's drawing) and stays above every part on
the way. With the cable in, the plug's overmold is added as a block. Reach needs a tool to come down on the part at
30° or more from the board, because buttons are pressed and pads are probed from above. No ray is steeper than 17°.
A * marks what `bring-up/CHECKLIST.md` names.

| Item | Ref | KiCad x, y | Top: box z (above the board) | Below the lid's lip | Reach, lid on | Seen, lid on, USB cable in | Through the USB cutout with the cable out (ray test; degrees above the board) |
|---|---|---|---|---|---|---|---|
| RESET button (permit latch) * | SW2 | 60.0, 35.0 | 13.6 (1.5) | 36.5 | no | no | sight line from 31 % of the cutout, 0 to 2° |
| Pico 2 BOOTSEL button * | A1: BOOTSEL | 152.7, 12.0 | 15.6 (3.5) | 34.5 | no | no | sight line from 35 % of the cutout, -2 to 7° |
| Pico 2's own LED | A1: LED | 159.9, 9.8 | 13.7 (1.6) | 36.4 | no | no (0.5 mm slits beside the plug) | sight line from 31 % of the cutout, -6 to 17° |
| Panel RESET header | J9 | 53.8, 34.4 | 20.6 (8.5) | 29.5 | no | no (0.5 mm slits beside the plug) | sight line from 27 % of the cutout, -4 to -1° |
| SERVICE shunt | JP1 | 160.8, 30.8 | 20.6 (8.5) | 29.5 | no | no | sight line from 83 % of the cutout, -30 to -6° |
| T_MAX shunt * | JP2 | 88.9, 27.2 | 20.6 (8.5) | 29.5 | no | no (0.5 mm slits beside the plug) | sight line from 47 % of the cutout, -5 to -1° |
| AUX header (not fitted) | J7 | 83.4, 22.8 | 12.1 (0.0) | 38.0 | no | no (0.5 mm slits beside the plug) | sight line from 31 % of the cutout, 2 to 4° |
| W5500 header (not fitted) | J6 | 15.3, 20.1 | 12.1 (0.0) | 38.0 | no | no | none: blocked by D4 and the board's edge |
| LED PWR (+5V) | D4 | 21.8, 19.8 | 13.2 (1.1) | 36.9 | no | no (0.5 mm slits beside the plug) | sight line from 37 % of the cutout, 0 to 2° |
| LED GATE (GATE_FINAL * | D5 | 100.7, 41.0 | 13.2 (1.1) | 36.9 | no | no | sight line from 34 % of the cutout, 0 to 4° |
| LED ARMED (ARM) * | D6 | 86.1, 11.2 | 13.2 (1.1) | 36.9 | no | no (0.5 mm slits beside the plug) | sight line from 31 % of the cutout, 0 to 3° |
| LED HEAD (+3V3_H) | D7 | 68.8, 57.2 | 13.2 (1.1) | 36.9 | no | no | none: blocked by U21 |
| LED LASER (+5V_L) | D8 | 103.0, 57.4 | 13.2 (1.1) | 36.9 | no | no | none: blocked by PS2 |
| LED GATE OUT (laser side) * | D9 | 91.5, 79.0 | 13.2 (1.1) | 36.9 | no | no | none: blocked by U26 |
| LED IN1 (O2 OK input) | D41 | 119.0, 55.9 | 13.2 (1.1) | 36.9 | no | no | none: blocked by C1 and U42 |
| LED IN2 (sample valve input) | D42 | 128.0, 55.9 | 13.2 (1.1) | 36.9 | no | no | none: blocked by C1 and U43 |
| LED IN3 (SAFETY_OK input) | D43 | 128.0, 58.1 | 13.2 (1.1) | 36.9 | no | no | none: blocked by D52 and C1 |
| LED O2 + VALVE OK (permit P1) * | D60 | 70.2, 32.5 | 13.2 (1.1) | 36.9 | no | no (0.5 mm slits beside the plug) | sight line from 26 % of the cutout, 0 to 3° |
| LED HOST OK (permit P2) * | D61 | 71.9, 43.3 | 13.2 (1.1) | 36.9 | no | no | sight line from 27 % of the cutout, 2 to 3° |
| LED PERMIT (latch) * | D62 | 100.1, 33.7 | 13.2 (1.1) | 36.9 | no | no | sight line from 35 % of the cutout, 0 to 4° |
| Test point 24V | TP1 | 146.1, 29.1 | 12.1 (0.0) | 38.0 | no | no | sight line from 23 % of the cutout, 5 to 12° |
| Test point 5V | TP2 | 23.6, 27.3 | 12.1 (0.0) | 38.0 | no | no | none: blocked by C5 |
| Test point GND * | TP3 | 157.3, 43.1 | 12.1 (0.0) | 38.0 | no | no | none: blocked by L1 and the board's edge |
| Test point CLK | TP10 | 35.9, 41.9 | 12.1 (0.0) | 38.0 | no | no | sight line from 1 % of the cutout, 2 to 3° |
| Test point SYNC * | TP11 | 64.6, 9.8 | 12.1 (0.0) | 38.0 | no | no (0.5 mm slits beside the plug) | sight line from 6 % of the cutout, 1 to 3° |
| Test point X | TP12 | 32.6, 41.9 | 12.1 (0.0) | 38.0 | no | no | none: blocked by SW2 and the board's edge |
| Test point Y | TP13 | 29.3, 41.9 | 12.1 (0.0) | 38.0 | no | no | none: blocked by SW2 and J9 |
| Test point HB * | TP14 | 64.6, 19.8 | 12.1 (0.0) | 38.0 | no | no | sight line from 7 % of the cutout, 1 to 3° |
| Test point ARM * | TP15 | 87.1, 21.8 | 12.1 (0.0) | 38.0 | no | no (0.5 mm slits beside the plug) | sight line from 30 % of the cutout, 2 to 4° |
| Test point GREQ * | TP16 | 92.1, 17.3 | 12.1 (0.0) | 38.0 | no | no | sight line from 27 % of the cutout, 3 to 4° |
| Test point GDRV | TP17 | 90.4, 21.7 | 12.1 (0.0) | 38.0 | no | no (0.5 mm slits beside the plug) | sight line from 28 % of the cutout, 3 to 4° |
| Test point 3V3 * | TP18 | 89.6, 12.3 | 12.1 (0.0) | 38.0 | no | no | sight line from 27 % of the cutout, 3 to 4° |
| Test point GOUT * | TP19 | 103.9, 38.5 | 12.1 (0.0) | 38.0 | no | no | sight line from 36 % of the cutout, 1 to 5° |
| Test point PRMT * | TP20 | 103.6, 35.5 | 12.1 (0.0) | 38.0 | no | no | sight line from 34 % of the cutout, 2 to 5° |
| Test point DWL | TP21 | 100.1, 31.2 | 12.1 (0.0) | 38.0 | no | no | sight line from 31 % of the cutout, 1 to 5° |
| Test point HOST | TP22 | 65.9, 39.5 | 12.1 (0.0) | 38.0 | no | no | none: blocked by U55 |
| Test point 3V3H | TP30 | 33.2, 77.7 | 12.1 (0.0) | 38.0 | no | no | none: blocked by U36 and the board's edge |
| Test point GNDH | TP31 | 56.4, 83.4 | 12.1 (0.0) | 38.0 | no | no | none: blocked by C41 and the board's edge |
| Test point 12VL | TP40 | 82.9, 73.5 | 12.1 (0.0) | 38.0 | no | no | none: blocked by C36 and the board's edge |
| Test point 5VL | TP41 | 78.9, 61.5 | 12.1 (0.0) | 38.0 | no | no | none: blocked by C38 and U23 |
| Test point DAC | TP42 | 89.9, 67.8 | 12.1 (0.0) | 38.0 | no | no | none: blocked by U24 and the board's edge |
| Test point AOUT | TP43 | 97.2, 87.8 | 12.1 (0.0) | 38.0 | no | no | none: blocked by D10 and the board's edge |
| Test point GATE * | TP44 | 89.8, 87.8 | 12.1 (0.0) | 38.0 | no | no | none: blocked by D11 |
| Test point GNDL * | TP45 | 109.8, 92.0 | 12.1 (0.0) | 38.0 | no | no | sight line from 0 % of the cutout, 4 to 4° |
| Part pins probed in checklist part B * | U56, R67, R51, R52, R53, C60, C61, U27 | x 70 to 153, y 28 to 78 | 12.5 to 13.7 (0.5 to 1.6) | 36.4 to 37.6 | no | no | 6 of 8 have a sight line, at 14° or less |

With the USB cable unplugged, 31 of the 52 have a geometric sight line through the cutout, all between 30° below
and 17° above the board plane. That shows the Pico's LED and, edge-on, a few LEDs behind it. It reads nothing
reliably and reaches nothing. With the cable in, only the 0.5 mm slits beside the plug remain.

### The smallest change for each need

**(a) RESET: a panel push button wired to J9. A BOX change only; the board already has J9.**

| Where (box frame) | Button (typical sizes, est.) | Hole | Wall or lid there | To the nearest boss | Nut to the lid's lip | Body above the tallest part under it | Verdict |
|---|---|---|---|---|---|---|---|
| **Rear long wall, x = -29.2, z = 38.0** (outside face at y = +59.27), in line with J9 | 12 mm metal momentary, 20 mm behind the panel | 12.2 mm | 2.21 mm (drawing) | 14.4 mm | 4.0 mm | 19.9 mm (bare board under it) | **fits; proposed** |
| the same place | 7 mm miniature momentary, 17 mm behind | 7.2 mm | 2.21 mm | 16.8 mm | 6.4 mm | 21.1 mm | fits |
| Right end wall, y = 0, z = 38.0 (outside face at x = +93.38) | 12 mm, 20 mm behind | 12.2 mm | 2.22 mm (drawing) | 40.2 mm | 4.0 mm | 15.4 mm (over L1, top at z = 16.6) | fits; 19.4 mm from the "USB" label |
| Lid, x = -29.2, y = +36.0 | 12 mm, 20 mm behind | 12.2 mm | 2.5 mm plate (drawing) | 21.1 mm | 9.5 mm from the lip | 21.4 mm | fits, 4.4 mm from the title; but the lead then ties the lid to the board |

- The rear long wall is the plain one. At P3 the connector wall faces the back (`enclosure/README.md` §3), so this
  wall faces the front. That was read from the README, not checked in FT-1's model. The earlier clash check found
  nothing nearer than 49.4 mm to the box and its plugs at P3, apart from the bench it sits on.
- Wiring: a normally-open momentary button, about 100 mm of twisted pair, a 2-pin 2.54 mm socket housing on J9.
  J9 is in parallel with SW2 and shares its debounce (R63, C64, U53), so nothing changes on the board.
- Clearances are computed from the casting as measured from Hammond's drawing (bosses as cones, 4.94 mm radius at
  the floor to 3.22 mm at the rim, plus 3 mm allowed for their fillets) and from the routed board's height map.
  The button sizes are typical catalog values (est.); check the chosen part's nut and depth.
- Cost in shielding, by the fields model's own rule (`sim/fields/shielding.py`: 20 log10(λ/2L) per opening, added in
  amplitude): 51.7 → 51.2 dB at 2 MHz and 17.7 → 17.2 dB at 100 MHz for an open 12.2 mm hole (model). A metal
  button closes most of it.

**(b) LEDs: show them on the host first; light pipes only if a light on the box is wanted.**

- No hardware: the Pico already reads PERMIT (GP0), HOST_OK (GP20), ARM (GP14), IN1 to IN4 (GP22, 26, 27, 28) and
  LASER_PG (GP12) (`design/spec.md` §2), and the firmware contract has PONG and STATUS and reports permit drops
  (FW-8, FW-12). That covers D6, D41 to D43, D60 to D62 and D8. Rev A has no read-back for GATE (D5), GATE OUT (D9),
  PWR (D4) or HEAD (D7); rev A1 already plans GATE_FINAL on GP6.
- Light pipes: the LEDs' tops are at z = 13.2 (KiCad model; a real 0603 LED is nearer 12.8), 36.9 mm under the lip.
  A 3 mm rod in a 3.2 mm lid hole must be 41.8 mm long to end 1 mm above the LED, which is longer than most
  rigid catalog light pipes (est.), so it means cut acrylic rod or fiber. Straight above the 12 LEDs, 11 holes miss
  the lid's lip, the bosses and the present labels; D5's lands 1.5 mm inside the second label line, and D61 and D62
  are 0.8 and 1.6 mm from it, so the labels would move. The green LEDs on 3.3 V run under 1 mA and are dim already
  (`design/spec.md` §7). Cost by the model's rule: 3 holes 51.7 → 51.3 dB at 2 MHz, 12 holes → 50.1 dB.
- A 60 x 40 mm window with no mesh: 51.7 → 49.4 dB at 2 MHz, 17.7 → 15.4 dB at 100 MHz (model's rule). The LEDs
  spread over 106 x 68 mm of board, so one window that size does not show them all.

**(c) Test points: a lid with probe holes is not worth it. Probe with the lid off.**

- The pads are 43.9 mm below the lid's top, so each hole must pass a probe's shaft: about 11 mm (est.).
- Of the 10 test points the checklist names, only TP3, TP11 and TP18 get a clean hole. TP14, TP15, TP16, TP19, TP20
  and TP44 land in the present labels, TP45's hole is 1.0 mm from the lid's lip, and TP44's is 2.7 mm from the
  front-middle boss. TP19 and TP20 are 2.9 mm apart and TP15, TP16 and TP18 within 5.6 to 9.8 mm, so holes merge.
- Cost by the model's rule: 51.7 → 47.8 dB at 2 MHz and 17.7 → 13.8 dB at 100 MHz for ten 11 mm holes (model).
  The probe tip also cannot be seen landing on a 1.5 mm pad 44 mm down a hole.
- The checklist is a bench list for the five boards before any laser is connected. It is done on the bare board or
  with the lid off, so no change is needed. Parts B and C also probe eight part pins that have no test point.

**(d) Running with the lid off: not modeled; bounded by the no-box case.**

- `sim/fields/README.md` has the closed box and no box at all. An open-top box lies between them (can't tell where).
- No box ("Induced noise at P3"): the worst margins are 11 dB (0-10 V stage input, 28 mV), 35 dB (heartbeat),
  38 dB (logic-side gate), 40 dB (laser-side gate) and 44 dB (watchdog RC), and the rest are 62 dB or more.
  In the 1590D: 32 dB or more (0-10 V stage input, 2.5 mV) and 55 dB or more for every other net (model).
- So the lid is worth at most about 21 dB on each net's electric-field margin (11.1 against 31.9 dB on the tightest
  net, table "At P3: worst induced noise"), and every net still clears its threshold with no box. Magnetic pickup
  is 88 dB or more under with no box, so the lid does not matter there (simulated).
- The 53 dB at 2 MHz in `enclosure/README.md` ("Shielding") is for the lid on its six screws; it does not apply
  with the lid off. The cable shields' ground at the glands and the DB-25 does not depend on the lid.
- Not in the fields model: FT-1 handles metal powder, and an open box lets it onto the board.

### BOOTSEL, and what the USB link can replace

- **BOOTSEL (can't tell whether service ever needs it).** The button is 13.3 mm in from the Pico's USB end, 34.5 mm
  under the lid's lip. With the cable out, the steepest clear line to it through the cutout is 7° above the board,
  so a straight tool can't press it; with the cable in, the plug fills the cutout. The repo's docs name BOOTSEL only
  in the bench checklist and don't say how firmware is loaded in service (issue 549 owns the firmware). Published
  Pico behavior, not from this repo: a blank Pico enters BOOTSEL mode by itself, and firmware built with the SDK's
  USB stdio accepts `picotool reboot -f -u`. If the firmware keeps that, BOOTSEL is needed only to recover a board
  that no longer enumerates, and that means the lid off.
- **The USB link can replace most of the LEDs, none of the analog probing, and not RESET.** Status comes from the
  read-backs above. Levels and timing on TP44, TP19 and the rails need a probe. RESET is hardware by design.
- **JP1 SERVICE and JP2 T_MAX need the lid off, and that is intended:** FW-8 lets firmware rewrite its limits only
  with the SERVICE shunt fitted.
- **J7 AUX is not fitted (DNP).** When the recorder is added, its lead needs an opening the box doesn't have.

## E. Assembly order and service

Numbers from [`casting_from_step.json`](casting_from_step.json), [`board_in_casting.json`](board_in_casting.json) and
section B.

| Check | Number | Verdict | How |
|---|---|---|---|
| Board drops straight onto its standoffs | J2's shell reaches 3.5 mm past the wall's inside face and its jack screws 2.4 mm ([review], [KiCad], section B) | **No** | It has to come down behind its place and slide forward |
| Room to slide back, board flat | 5.42 mm at the board's height (the back-middle boss stops it), 5.75 at z = 20, 6.10 at z = 30 | **Pass**: 3.5 mm needed, 1.9 mm to spare; no tilt | [STEP] + [board] |
| Does anything under the board hit a standoff while it slides | No part below the board passes over a standoff's hex along 6.5 mm of travel; the lowest pins are J2's, 4.2 mm above the floor | Pass | [board] solids |
| Same, if rev A1 moves J2 2.4 mm out so its flange meets the wall (the BOARD option in B1) | the shell then reaches 5.9 mm past the inside face, against 5.42 mm of room | **Fail flat.** The board would go in tilted, front edge down (about 10 degrees gains 1.5 mm; the cavity is 0.7 mm longer at z = 30) | A reason to prefer the BOX fix in B1 |
| Notch meets the boss as the board slides forward | +-0.90 mm sideways | Pass, by feel | |
| Standoff screws, from above with the lid off | pan head (5.6 mm) to the nearest part: MH1 18.7 mm (D4), MH2 1.8 mm (C32), MH3 1.6 mm (J1), MH4 4.9 mm (A1) | Pass | [board] |
| Standoff screws under the floor | M3 flat heads, reached only from below the box | **Not reachable once the box is on the bench**; a standoff can then turn with its top screw | Thread-locker on the four bottom screws at assembly |
| Box off the bench | the four M4 heads are under the board | The board comes out first | README's own order (M4 fitted before the board) |
| Lid screws at P3 with the cables on | all six are driven from straight above; the hood's top is at z = 36, its tab at 46, the glands, backshell and USB plug lower still, all outside the screw axes | Pass [model] | Headroom over the box at P3 was not rechecked; the earlier clash check has nothing within 49 mm and a PC tower stood there |

Order that works: machine the box, fit the standoffs (thread-locker), screw the box to the bench, lower the board
4 to 5 mm back and slide it forward into the D cutout, fit the four top screws, then J2's screw locks from outside,
then the plugs and the hood, then the lid. To take the board out, everything on the connector wall comes off first:
the three plugs, the USB plug, the DB-25 and its screw locks.

## F. Strain relief

| Cable | Held by | What is missing | Smallest fix |
|---|---|---|---|
| XY2-100 (DB-25) | Two 4-40 jackscrews; the backshell clamps the cable | As routed, J2's flange is 2.4 mm behind the wall, so plug loads go into J2's solder joints and board locks | The 2.4 mm spacer frame from B1, clamped by the jack screws (BOX) |
| USB micro-B | The receptacle's latch springs only | Any strain relief. A pull or a knock goes into the Pico's receptacle | A tie mount on the end wall or the bench within 100 mm of the plug (neither) |
| STATUS IN | Nothing as specified: the cable doesn't enter the M16 gland | | The cable or gland change in C |
| LASER | The EMC gland, on jacket and braid | Nothing, if the cable is 4.5 to 9 mm | None |
| 24 V | The polyamide gland | Nothing, if the cable is 4 to 10 mm | None |
| All three hood cables | The hood's three M3 screws, tapped in the casting | 4.4 threads in 2.22 mm of die-cast wall carry every pull on the hood's cables | M3 screws through clearance holes with nuts and tooth washers inside (BOX) |
| PE bond | Ring lug on the M5 stud | Nothing | None |

## Findings

Ordered by how much each one stops the installation. "How sure" says what the number rests on.

| Where | What goes wrong | How sure | Smallest fix | BOARD / BOX / neither |
|---|---|---|---|---|
| RESET (SW2, J9) | Nobody can press RESET with the lid on. The permit latch starts off at every power-up and after every permit drop, so the closed box can never enable the gate. The enclosure has no button hole and its BOM no button. | Sure: spec §3a, the enclosure's openings and BOM, and SW2's place on the routed board (36.5 mm under the lid's lip) | A momentary push button on J9 through a 12.2 mm (or 7.2 mm) hole in the rear long wall at box x = -29.2, z = 38; 100 mm of twisted pair | BOX |
| J3 and J4 cutouts | The 3.81 mm plug's body hangs 3.3 mm below the board's top; the cutout's lower edge is 2.0 mm too high, so the plugs can't be pushed home | High for KEFA plugs (their data sheet, to 0.2 mm); Phoenix plugs unverified | Cut z 8.2 to 20.4 | BOX |
| J1 cutout | The 5.08 mm plug's body is 15.1 mm high and stands 5.1 mm above the cutout's upper edge | High (KEFA data sheet) | Cut z 11.7 to 27.9 | BOX |
| DB-25 spot face | The wall is 2.22 mm, not 3.4 mm: a 2.0 mm spot face leaves 0.22 mm | High (Hammond's drawing, to 0.06 mm) | Drop the spot face | BOX |
| DB-25 mating | With the real J2 (flange 2.4 mm behind the wall) and jack posts on the wall, the plug stops 3.4 mm short of full mate | Medium to high: the flange position is the earlier review's data-sheet read, and the 4.8 mm hex is unverified | Open the two holes to 6.5 mm for J2's own jack screws and add a 2.4 mm spacer frame; or move J2 2.4 mm out in rev A1 and cut a 1.2 mm spot face | BOX (or BOARD) |
| STATUS IN gland | An 11.4 to 12.4 mm cable doesn't pass an M16 gland (9 mm EMC, 10 mm polyamide) | High for the gland; the cable's OD is the request's | A 5- or 7-core shielded cable of 9 mm or less; else M20 and a wider hood | neither (or BOX) |
| The box model (`enclosure/scan_enclosure.py`) | Its casting is not the real one: walls 3.4 to 3.95 mm with a straight outside (real: 2.25 mm, 2 degrees on both faces), body 54.1 tall (real 52.0), lid lip at z = 52.0 (real 50.1), bosses as r 4.945 cylinders (real: drafted, blended into the walls). Every cut depth and the outside face's position follow from this | High: Hammond's own solid model, and the drawing's vectors agree with it to 0.13 mm | Rebuild `box_body()` and `lid()` on Hammond's solid, redo the cut list, and measure the box that arrives | BOX (model and cut list) |
| J4 and J1 glands | 22 mm apart: two M16 hexes have 2 mm between flats and overlapping corners | Medium (hex size unverified) | Move J1's gland 5 mm and widen the hood | BOX |
| Hood, service | It can't slide back on the EMC-glanded cables, and the clamp screws can't be reached with the hood on or the plugs mated | High for the geometry; medium for the gland's grip | Two-piece hood; wire the plugs unplugged | BOX |
| Hood on the wall | The wall leans 1.1 mm over the hood's height; the tab's threads are 4.4 turns in 2.2 mm | High | Bend to 92 degrees; through screws with nuts | BOX |
| Notch mouth and the two front corners | 0.90 and 0.90 mm (model: 0.73 and 1.06). It fits, but a 0.4 mm casting error plus hand-drilled standoff holes leaves 0.1 mm | High for the nominal (Hammond's solid); the tolerance is not stated (can't tell) | Spot the standoff holes through the bare board shimmed in the box. Optional: notch R7 and chamfered front corners in rev A1 | neither (or BOARD) |
| Hood screw 1 (x = 7.3, z = 41) | It is 1.40 mm from the front-middle boss's blend, so the nut that section F asks for can't sit flat there (short by 0.55 mm) | High (Hammond's solid) | Keep this one tapped, or move it to x = 8.5 or more | BOX |
| Board insertion | It can't drop straight in: J2's shell is 3.5 mm past the wall's inside. Sliding works (5.42 mm of room). If J2 moves out 2.4 mm in rev A1 it no longer goes in flat | High for the room; medium for the shell | An assembly note; prefer the BOX fix for the DB-25 | neither |
| USB cutout | 0.25 mm above and below a boot at the USB limit, 0.05 mm on the worst side | Medium (the BOM cable's boot wasn't measured) | Cut 14 x 10.5 mm | BOX |
| USB cable | No strain relief | High | A tie mount within 100 mm | neither |
| J1 header | KEFA's 5.08 mm header stands 0.9 mm past the board edge, 0.1 to 0.4 mm from the wall's inside face | Medium (drawing vectors, to 0.15 mm) | None if the cutout is there; check on board 1 | neither |
| Status LEDs (D4 to D9, D41 to D43, D60 to D62, the Pico's) | None can be seen with the lid on. GATE (D5), GATE OUT (D9), PWR (D4) and HEAD (D7) have no read-back on rev A. | Sure for the geometry; can't tell what the host will display | Show PERMIT, HOST_OK, ARM, IN1 to IN4 and LASER_PG on the host. If a light on the box is wanted: 3.2 mm lid holes with 42 mm rods over D62, D5 and D4, and move the labels | neither (firmware and host); BOX for light pipes |
| BOOTSEL (Pico 2) | Can't be held with the lid on: 13.3 mm in from the Pico's USB end, at most 7° through the cutout, and the plug fills the cutout | Sure for the geometry (Pico model standing in for the Pico 2); can't tell whether service needs it | Keep the SDK's reboot-to-BOOTSEL over USB in the firmware; otherwise six lid screws | neither |
| Test points and probed pins | Probing needs the lid off: pads 38.0 mm under the lid's lip, no opening above them | Sure | None: the checklist is a bench list. A lid with probe holes costs about 4 dB by the model's rule and is blind | neither |
| J7 AUX | Not fitted; when it is, its lead has no way out of the box | Sure (design.py marks it DNP; the openings list has none for it) | A bulkhead connector or a fourth gland when the recorder is added | BOX (later) |
| Lid-off running | Not modeled. Bounded by the no-box case: the tightest net falls from 32 dB to as little as 11 dB of margin; powder can reach the board | Model (bounds only) | Fit the RESET button so routine use never needs the lid off | neither |
| Standoffs' bottom screws; M4 floor screws | Not reachable with the box on the bench; a standoff can spin; the box can't leave the bench with the board in | High | Thread-locker on the bottom screws; accept board-out to unbolt | neither |
| Casting tolerance | Not stated on the drawing or in the model; Hammond's site not readable | Can't tell | Measure across the middle bosses and at the front-corner blends at z = 10 before drilling | neither |


No finding needs a board change. Two offer one as an alternative (J2 2.4 mm nearer the edge; a larger notch and
chamfered corners), and the first of those makes assembly harder (section E).

## Checked and found fine

Board in the casting (A) and assembly (E):

- The substrate is inside the real cavity at both faces; the front edge is 0.93 to 0.99 mm from the wall (plan: 1.0).
- The notch's clearance survives: 0.90 mm in Hammond's solid against the model's 0.73.
- Sides 7.18 mm, back-middle boss 5.42 mm, back corners 7.07 mm.
- All 187 part solids: nothing but the edge connectors within 3.8 mm of the casting.
- 25.5 mm under the lid's lip and 4.19 mm over the floor; 4.9 mm over the M4 heads, with nothing above them.
- The floor is flat and 2.50 mm thick, with no ribs or pads; its only feature is lettering 0.25 mm high at the
  center, 53 mm from the nearest screw. The four standoffs stand 3.82 mm or more from the floor fillet.
- The PE stud's 10 mm washer has 1.24 mm of flat wall beside the corner boss (0.34 mm for a flange nut).
- The board slides in flat with 1.9 mm to spare, and nothing under it crosses a standoff on the way.
- The top standoff screws and all six lid screws can be reached; the jack-post holes are 12 mm or more from any
  boss blend, and hood screws 2 and 3 have flat wall for a nut.
- The method reproduces the model's 0.73 mm when given the model's cylinder, and the drawing's traced cavity
  matches the solid's section to 0.13 mm.

Connectors, hood and strain relief (B, C, F):

- The D cutout passes a male DB-25 shell: 0.96 mm a side and 1.35 mm above and below [KiCad]; 0.79 and 1.32 mm for
  the standard's largest shell [unverified].
- The three terminal cutouts' widths: 1.28, 1.27 and 2.02 mm a side for KEFA's plugs [KEFA].
- Room for the cores between plug and gland: 18.6 to 19.7 mm, S-bends of 12 mm radius or more.
- An M16 lock nut (21.9 mm across corners) inside the hood's 29 mm height, J1's gland 2.2 mm from the hood's side,
  and the 29.5 mm between J3 and J4.
- The 24 V and LASER cables in an M16 gland's range, if their ODs are as assumed [unverified].
- The plug's jackscrews reaching the posts, and the backshell, which stays outside the wall once the spot face goes.

Access (D):

- A panel RESET button fits without touching anything: three positions and two button sizes were checked against
  the bosses, the lid's lip, the labels, the hood, the ground stud and the parts below (table above).
- No board change is needed for a panel RESET: J9 is fitted (LCSC C492401) and wired in parallel with SW2.
- The service items' tops are 29.5 mm or more below the lid's lip; none comes near the lid.
- BOOTSEL can't be pressed by accident through the USB cutout, and no button or pad can be touched through it.
- JP1 SERVICE behind six screws matches the intent of FW-8.
- The bring-up checklist needs no lid-on access: it is done before the board is installed.
- A button hole costs 0.5 dB or less by the fields model's own rule.

## What is still the earlier model's estimate

- Every cutout's size and position, the hood, the gland positions and the labels: `enclosure/scan_enclosure.py`.
- The board's place in the box (1.0 mm from the front wall, on 8 mm standoffs).
- The USB plug's 11 x 8 overmold and the DB-25 backshell's 55 x 17: nobody has measured the BOM's cable or a hood.
- Gland hex sizes and thread lengths, the jack post's 4.8 mm hex, panel-button sizes, and the cable diameters for
  J1, J3 and J4 are unverified catalog values or the request's figures.
- PS1, PS2 and SW2 have no solid in the board's STEP; their heights are estimates (10.16, 10.16 and 1.5 mm).
- Section D's own note: positions and heights are read from the routed board (`placement.json`, the STEP); the Pico's button and LED from KiCad's Pico model; the walls, bosses and lid plate from Hammond's dimensioned drawing (https://www.hammfg.com/files/parts/pdf/1590D.pdf, its vector geometry, as in check A; the end walls were measured here from its side section; Hammond's STEP could not be downloaded); the lid's lip at z = 50.1 and its 2.5 mm plate from the same drawing; the cutouts, the labels and the 11 x 8 plug from the earlier model (`enclosure/scan_enclosure.py`, `enclosure/out/enclosure.json`); the button sizes and probe diameter are estimates.

## Files

| File | What |
|---|---|
| [`casting_from_step.py`](casting_from_step.py), [`casting_from_step.json`](casting_from_step.json), [`board_in_casting_step.png`](board_in_casting_step.png) | Check A on Hammond's solid model: sections, clearances, walls, floor, lid |
| [`casting_from_drawing.py`](casting_from_drawing.py), [`casting.json`](casting.json), [`casting_contours.png`](casting_contours.png) | The 1590D traced from Hammond's drawing: contours at the rim, the floor fillet and the floor; wall lines; heights |
| [`board_in_casting.py`](board_in_casting.py), [`board_in_casting.json`](board_in_casting.json), [`board_in_casting.png`](board_in_casting.png) | Check A on the traced contours, every part's solid, standoffs, floor screws, slide room |
| [`connector_checks.py`](connector_checks.py), [`connectors.json`](connectors.json), [`hood_section.png`](hood_section.png) | Checks B, C and F |
| [`access_lid_on.py`](access_lid_on.py), [`access_lid_on.json`](access_lid_on.json), [`access_top_view.png`](access_top_view.png) | Check D |

To rerun (CadQuery 2.8 venv with numpy, shapely, pymupdf and matplotlib): `casting_from_drawing.py` first (it
downloads the drawing to `/tmp/vendor3d/hammond/`), then the others in any order. `casting_from_step.py` needs
`1590D.stp` from the archive link above, unzipped under `/tmp/vendor3d/hammond/`. Scratch goes to `/tmp`.
