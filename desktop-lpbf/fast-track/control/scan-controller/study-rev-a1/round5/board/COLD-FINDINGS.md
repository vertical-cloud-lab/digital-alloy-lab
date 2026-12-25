# Round 5, board review: the cold list (part 1)

Written 16:05 UTC, Dec 25 2026, **before** opening `ROUNDS.md`, `review/`, `round4/adversarial/` or `round4/checks/`.
It is my own list from the round 4 files and the makers' data sheets. Part 2 (the second helper's parts: diodes, LEDs,
transistors, regulators, the analog and RS-422 parts, logic, and the passives' ratings) follows in its own commit,
also before those folders are opened. The comparison with the earlier rounds comes after that, in `README.md`.

**So far: nothing that stops the order, and nothing that makes the board come back unusable.** One finding costs
work at the enclosure (C-1). The rest are notes.

The classes here are provisional, in plain words, because I have not read `ROUNDS.md`'s definitions yet:
**stop** (the board would come back unusable, or the assembler would stop), **costs work** (the board works, but
someone pays for it later), **note** (cosmetic, a document, or a next-revision item).

How each number is known: **measured** (on the order files or the board file, by a script in `checks/`),
**data sheet** (the maker's drawing, with the page), **calculated**, **JLCPCB library** (JLCPCB's own footprint for
the part number, source: JLCEDA/EasyEDA Official Library, https://easyeda.com, https://lceda.cn/), **suspected**.

## The files reviewed

The Gerber zip changed once while I worked (a push at 15:31 UTC removed the paste from the seven unfitted parts'
pads; I compared old and new with my own Gerber reader: copper, mask, outline, drill and silkscreen are identical).
Everything below is on these files:

| File | sha256 |
|---|---|
| `round4/order/scan-controller-gerbers.zip` | `8edd1ae9d3c51b8dddd41074b5ca49a4e4ee9933a5cbc050eb4fce42ac772c02` |
| `round4/order/jlc/scan-controller-bom.csv` | `640b53920b6db98a2b4694da518009ff8d2085096a88a17dd1e7eab3e22b435a` |
| `round4/order/jlc/scan-controller-cpl.csv` | `bd2d94d8c24133cb5249a9cd236cf91fe86bbd90556a073c6b43a600550d3989` |
| `round4/scan-controller.kicad_pcb` | `bd74dd59f3a95f7ac8bc34a3aa88fbdd9e2cf03c41b98d27895b140aa835e4dd` |
| `round4/order/ORDER-FORM.md` (as of 15:44 UTC) | `3315e5841b20414f…` |

## Findings

### C-1. J2 (the DB-25) sits 1.16 mm inside the board edge, so a panel cannot rest on its flange (costs work)

- **Place:** J2, footprint `DSUB-25_Socket_Horizontal_P2.77x2.84mm_EdgePinOffset9.90mm_Housed_MountingHolesOffset11.32mm`,
  front pin row at y 90.74, board edge at y 100.
- **What goes wrong:** JLCPCB will fit Connfly's DS1037-25FNAKT74-0CC (C77838). Its flange face is 8.10 mm in front
  of the front pin row (data sheet, the [Female] side view), which puts it at y 98.84: 1.16 mm **inside** the board
  edge. The footprint was drawn for a connector whose flange is 1.04 mm outside the edge. On the bench nothing is
  wrong: the pads, holes, numbering and gender are right, the shell stands 4.7 mm past the edge, and a cable plugs in.
  In a box, the board edge (and J1's body, which stands 0.90 mm past the edge) reaches the wall before the flange
  does, so the flange cannot be clamped to the wall by its jack posts as a D-sub normally is. The gap is about
  2.1 mm (calculated: 1.16 mm + 0.90 mm).
- **How I know:** data sheet (Connfly's drawing, single sheet rev. H, read by me and separately by the helper);
  JLCPCB library (its body outline for C77838 has the flange 8.08 mm from the front row, and my placement of it at
  the placement-file row reaches y 104.62 at the shell's face); and KiCad's own `...EdgePinOffset7.70mm...` variant
  of the same footprint has the same pads with the flange at 8.10 mm.
- **Smallest fix on the board:** use the 7.70 mm variant and move J2 toward the edge (1.56 mm puts the flange
  0.4 mm proud, the footprint's intent; 2.2 mm puts it level with J1's front). That moves 12 signal pads and their
  last few millimeters of track, on the HEAD island only.
- **Smallest fix without touching the board:** cut the wall for the real numbers: an opening that lets the plug's
  shell through, or a 2.1 mm spacer frame between the flange and the wall with longer jack screws. With a spacer and
  a wall of about 2.5 mm (assumed), only about 1.3 mm of the 5.9 mm shell would stand outside (calculated), so the opening has
  to pass the plug's shell either way.

### C-2. The connector fronts are in four different planes (note, for whoever cuts the box)

Measured from the pads and the makers' drawings (data sheet): J1's body front is 0.90 mm **past** the lower edge
(Kefa KF2EDGR-5.08: 12.20 mm deep, pins 1.30 mm from the back); J3 and J4 are 0.10 mm inside it (KF2EDGR-3.81:
9.20 mm deep); J2's flange is 1.16 mm inside it; the Pico's USB socket is level with the right edge (Raspberry Pi's
"1.3 typ" overhang, with the module's end 1.30 mm from the edge). No fix on the board; the box drawing should use
these numbers.

### C-3. J2 carries no ground contact; the head's 0 V reaches GND_H only through signal pins (note, handed to review 2)

- **Place:** J2 pads 7-13 and 20-25 have no net (`design.py`, lines 271-277). GND_H goes to CHASSIS through
  R23 (1 MΩ) and C32 (4.7 nF) only.
- **What it means:** the isolated HEAD island has no wire to the scan head's 0 V. Its DC level is then set through
  the STATUS pair's bias and termination (R21, R22 at 680 Ω against the head's driver) and the head's receiver
  inputs: about -0.3 V with about 280 Ω behind it (calculated, with 12 kΩ assumed per receiver input). That is inside
  any RS-422 receiver's range, so this is **not** a reason the board would not work. It is the other review's ground
  (the circuit and the machine): whether the head offers 0 V on pins 11, 23 and 24 and whether the board should take
  it. I have not read SCANLAB's pin table for it.

### C-4. `ORDER-FORM.md`: five things it does not say (note; a document change, no file changes)

Checked against the files: 4 layers, 166 x 100 mm, 1.6 mm, tented vias, 0.3 mm smallest hole, 0.2 mm smallest track
and the 85 BOM rows are right. The remark's claim "No other via is in a pad" is right (measured on the Gerbers: 350
of 354 vias are covered by mask on both sides and no via hole is closer than 0.2 mm to a mask opening; the 4 open
ones are in U1's pad). Missing:

1. **Quantity:** how many boards, and how many of them assembled.
2. **"Confirm Parts Placement":** the Dec 23 re-order had it on (issue 551), which gives up to 72 hours after
   payment to hold the build. The form should say to switch it on again.
3. **"Confirm Production file":** same reason, for the bare board.
4. **JLCPCB's order number on the silkscreen ("Mark on PCB"):** by default JLCPCB prints it where it finds room.
   On this board the free silkscreen area is between labels. "Specify position" needs a `JLCJLCJLCJLC` text on the
   silkscreen, which the board does not have, so the choice is "Remove mark" or accepting JLCPCB's place.
5. **The fields left at their defaults** are not listed (base material FR-4, color, silkscreen color, 1 design,
   single pieces, gold thickness, min via "0.3 mm / 0.45 mm", no impedance control, no castellated holes, no
   edge plating). One line saying "everything else stays at its default" would close it.

### C-5. Silkscreen: 29 texts are under JLCPCB's 1.0 mm, and the bottom side is blank (note)

Measured on the board file: 20 part references are 0.8 mm high, J4's pin numbers 1-5 are 0.8 mm, and **J3's pin
numbers 1-4 are 0.7 mm** (all 0.15 mm stroke). JLCPCB's capability page (read 15:58 UTC) says text under 1.0 mm
"will be unidentifiable". The pin **names** beside J3 and J4 are 1.0 mm, so the wiring does not depend on the small
digits. The bottom silkscreen has no drawing at all: nothing marks pin 1 or the pin names where a person solders or
probes J1-J4, PS1, PS2 and the headers from below.

### C-6. PS1 is not Mornsun's part and is rated 1000 VDC, not 1500 (note; a document change)

JLCPCB's C512048 is RLT's B0505S-1WR3 (data sheet p. 1-2: 1000 VDC for 1 minute). `design.py` line 230 says
"1.5 kVDC". PS2 (C7465188, EVISUN) is 1500 VDC. Pins, pitch, holes and the side the body lies on are right for both
makers (below).

### C-7. Parts stand close to the ends of PS1 and PS2 (note, a look at assembly)

Measured against the makers' body (data sheet: 11.6 / 11.68 x 6.0 mm, first pin 2.03 +/- 0.50 mm from the end): C33's
pad is 0.71 mm from PS2's body end, 0.21 mm at the tolerance's end; D7's and R68's pads are about 0.6 mm from PS1's
corners. Nothing overlaps at any tolerance, and with JLCPCB's library bodies at the placement rows no two bodies on
the board touch or come within 0.3 mm (measured, `checks/jlc_bodies.py`).

### C-8. Layout notes that do not need a change (note)

- **Buck input capacitor:** C3's +24V pad is 3.8 mm from U1's VIN pin and its ground pad 5.5 mm from pin 1
  (measured), joined through vias. TI asks for it at the pins. At 24 V in and under 0.5 A this costs ringing margin
  the 100 V part has; I did not simulate it.
- **Decoupling farther than 5 mm from its pin** (measured, `checks/decoupling.py`): U34, U35, U36 VCC to C27, C28,
  C29 at 7.8 mm; U23 VDD1 to C37 at 8.2 mm; U20 VCC to C36 at 7.0 mm; U30's input to C19 at 14.6 mm. About 25 mV of
  supply bounce at the RS-422 drivers (calculated, 8 nH and 30 mA in 10 ns).
- **WD_HB runs 69 mm on B.Cu, 37 mm of it with no copper on In2 beside it** (measured, `checks/return_paths.py`).
  Every other fast net (the XY2-100 signals on both sides of the barrier, the DAC's SPI, the gate nets, the buck's
  switch node) runs over an unbroken ground plane of its own island on In1; the only places with no copper under
  them are pad and via clearances a millimeter or two long.
- **L1 saturates at 1.65 A** (data sheet) and U1's peak limit is 1.25 to 1.75 A (data sheet): only in an overload.
- **KiCad's own warnings:** two copper slivers and one 0.10 mm dangling +3V3 stub on In2.Cu.
- **C1 (10 mm tall) stands 0.65 mm (courtyards) from R5 and 0.96 mm from U1:** reworking U1 means hot air beside an
  electrolytic can.

## What I checked and found right

### Order files on their own (item 2)

`checks/rebuild_from_order_files.py`, `checks/gerber.py`: only the zip, the BOM, the placement file and JLCPCB's
library footprint for each of the 78 part numbers (pads about the footprint's origin, placed at the row's position,
turned counterclockwise). The KiCad board is not read.

- 190 BOM designators = 190 placement rows = 190 fitted schematic parts; no part number or value differs. The 37
  schematic parts without a row are the test points, the mounting holes and the nine not-fitted parts.
- **634 of 634 JLCPCB pads land on copper.** The smallest pad coverage is 0.70 (pad 1 of C10, C19, C34, C46).
- **Netlist rebuilt from the copper and the drill file** (copper islands on four layers joined through 456 plated
  holes, 177 groups): against a fresh schematic netlist (164 nets, 227 parts) there is **no open and no short**.
  The only differences by pin number are parts JLCPCB numbers differently, and each is right by pin name:
  D5, D9 (C2286) and D6 (C2287) are numbered anode-first in JLCPCB's library, and their cathodes land on the
  ground-side pads; SW2 (C318884) is numbered 1-4 with 1-2 and 3-4 joined, and its two pairs land on `BTN_RC` and
  `GND`.
- **Polarity by JLCPCB's own marks:** for C1, JLCPCB's footprint has its "+" and its chamfered corners at pad 1, and
  the placement row puts pad 1 on +24V. D1, D2, D3, D10, D11: JLCPCB's pin 1 is the cathode and lands on the
  cathode's copper.
- **Board file against the schematic** (`checks/extract_board.py`): 227 footprints, 0 pads on a wrong net. KiCad DRC
  with parity on a copy: 0 errors, 0 unconnected, 0 parity, 22 warnings (2 slivers, 1 stub, 19 silkscreen).
  Apart from the paste and hole edits (A1, J1, J3, J4 and the seven unfitted parts), every footprint equals KiCad
  9.0.9's library copy.

### Footprints against the makers' drawings (item 1, first half)

The helper's record is in `footprints/A/` (`REPORT.md`, `parts.json`). I read these myself from the data sheets,
independently of it:

| Part | What I compared | Result |
|---|---|---|
| U32 CA-IS3722HS | Chipanalog's SOIC-8 pin table (p. 5) | pin 2 out and 3 in on side A, 6 out and 7 in on side B: as wired. Narrow SOIC-8, default high |
| U31 CA-IS3740HW, U23 CA-IS3741LW | Chipanalog's 16-pin table (p. 4) | 3740: 3-6 in, 11-14 out, 7 not connected, 10 enable. 3741: 3-5 in, 6 out, 11 in, 12-14 out, 7 and 10 enables: as wired |
| PS1 (RLT), PS2 (EVISUN) | both makers' pin tables and EVISUN's four views | 1 -Vin, 2 +Vin, 3 0V, 4 +Vo; pins 0.9 mm from the printed face, body 5.1 mm to the other side: the footprint's side. 1.0 mm holes for 0.5 x 0.3 mm pins |
| J2 | Connfly's drawing | pads, 1.0 and 3.2 mm holes, row spacing and numbering right for a female; position: C-1 |
| J1, J3, J4 | Kefa's two drawings | 1.6 mm holes for 1.0 mm square pins, 1.4 mm for 0.8 mm; pitch 5.08 and 3.81; openings face the edge |
| U1 LM5164DDAR, U27, U22, U30, U24, U25, U26, Q1, Q2, U20, U21 | each pad's net against the pin functions as I know them, not yet against the PDF | nothing out of place; the helpers read the drawings (U1, U20, U21 are in helper A's record, the rest in part 2) |
| D1, D2, D3, D10, D11, C1, the LEDs | pad 1 against the net | cathodes and "+" on the right nets |

The helper also cleared the Pico 2 (all 40 pads, pad 1 at the USB end, Raspberry Pi's Fig. 2-5), L1, C1, U20/U21,
U41-U44, SW2, the pin headers and F1.

### Power and layout (item 3)

- **Isolation** (`checks/barriers.py`, on the Gerbers): 3.5 mm or more between every two islands on every layer and
  between neighboring layers, except 0.94 mm at PS1's and PS2's own pins. No copper of one island lies over
  another's. (CHASSIS against HEAD at J2's shell: not separated by my script yet.)
- **Fabrication limits, against JLCPCB's capability page as read at 15:58 UTC** (`checks/hole_copper.py`,
  `checks/assembly_geom.py`):

  | Measured on the Gerbers | Smallest | JLCPCB's limit |
  |---|---|---|
  | Copper to copper, different nets | 0.150 mm | 0.09 mm (0.15 mm between SMD pads) |
  | Via hole wall to another net's copper | 0.301 mm | 0.2 mm |
  | Other plated hole wall to another net's copper | 0.452 mm | 0.28 mm (0.35 mm recommended) |
  | Hole wall to hole wall, vias | 0.265 mm | 0.2 mm |
  | Copper to the outline | 0.6 mm | 0.2 mm |
  | Solder mask web between openings | 0.15 mm (36 webs under 0.2 mm) | 0.1 mm |
  | Via pad over hole | 0.6 / 0.3 mm | hole + 0.1 mm (0.15 mm preferred) |
  | Annular ring at plated holes | 0.15 mm (the small holes around the mounting pads), 0.30 mm elsewhere | 0.15 mm (0.20 mm recommended) |
  | Pad hole wall to pad hole wall | 0.55 mm | 0.45 mm |

- **Current:** +24V on 0.8 mm tracks; +5V on 0.4 mm, 91 mm of it on the 0.5 oz inner layer: about 0.22 Ω, so about
  45 mV and a few kelvin at the 0.2 A each isolated supply draws (calculated).
- **Thermal relief:** every through-hole pad on a plane net has spokes on all four layers (measured: 14 to 26 % of
  the ring just outside the pad is copper), including J1's ground pin, PS1's and PS2's pins and J3/J4's 0 V pins.
- **Copper per layer:** 13,490 / 14,830 / 13,200 / 14,090 mm² of 16,600 mm² (measured): balanced.

### Assembly (item 4)

- **Paste:** all 582 pads of fitted surface-mount parts have paste, except the Pico's TP2 and TP3 (deliberate: they
  are 0.5 mm apart). No paste on any through-hole pad or on any unfitted part. Four openings have no JLCPCB pad
  under them: the Pico's USB-shell pads, as Raspberry Pi intends.
- **Mask:** no opening exposes copper of two nets.
- **Vias:** 350 of 354 covered on both sides, none within 0.2 mm of an opening.
- **Bodies:** JLCPCB's library bodies at the placement rows: none over another, none over another part's pad, none
  within 0.3 mm (`checks/jlc_bodies.py`). No courtyard overlaps in the board file (`checks/heights_spacing.py`).
- **Tall beside small:** the connectors and headers have 0603 parts 0.7 mm away (courtyards), all on the side away
  from the plug. C79 (not fitted) is 0.1 mm (courtyards) from J3's body: fitting it later is a fine-tip job.
- **Plugs:** J1, J3 and J4 open onto the lower edge with their screws on top; the DB-25's shell stands 4.7 mm past
  the edge; the USB socket is level with the right edge.

### A person's look (item 5)

I rendered both sides (KiCad's 3D render) and drew both from the order Gerbers (`checks/draw_board.py`), then looked
at the top side region by region at reading size. Someone can wire it from the labels: J1 "1 +24V / 2 GND", J3
"1 GATE / 2 GND / 3 AOUT / 4 GND", J4 "IN1 IN2 IN3 IN4 0V" with "5 V max" at IN4, J9 "RESET 1 / GND 2", "T_MAX
430 ms" at JP2, "SERVICE" at JP1. Every test point has its signal name. The four islands and the barrier are
named. The ICs I looked at each have a pin-1 triangle. What a person would miss: any label on the bottom (C-5), pin labels at J2 (pin 1
is only the square pad), and the "J6" text stands closer to D4's pads than to J6.

## Not checked yet, or not checkable from here

- The second helper's parts (part 2 of this list).
- CHASSIS against HEAD clearance at J2's shell.
- JLCPCB's own DFM and its placement preview: only JLCPCB can run them, and I did not sign in.
- Heights are from KiCad's 3D models, not the data sheets, except where a data sheet is named.
- Nothing is built or measured on hardware.
