# Best-practices review of the FT-1 scan controller, rev A1 study (2026-12-25)

What experienced board designers check, collected from the web with a source for each item, and the round 2 board
([`../../round2/`](../../round2/)) and round 3 circuit ([`../../round3/circuit_a1.py`](../../round3/circuit_a1.py))
held against it. Asked for on PR 653. Written by Claude; nothing here was checked on hardware.

## Bottom line

1. **Nothing found here should stop an order of round 2.** The only order-stop on this branch is the layout review's:
   U50's order code has no stock, and the same part on another reel does ([`../layout/REPORT.md`](../layout/REPORT.md)).
2. **One line on the order form is worth changing: the finish, from lead-free HASL to ENIG** (gap 1 below).
3. **Round 3's new resistors on the permit inputs need another look before they are laid out** (gap 3).
4. Round 2 repairs what the files show (vias in pads, three hole sizes). It still carries every known rev A1 circuit
   fault, and none of the five rev A boards has been powered yet. Whether to reorder before that is a decision, not a
   defect (gap 4).

## What is in this folder

| File | What it is |
|---|---|
| [`CHECKLIST.md`](CHECKLIST.md) | **140 items** in 14 areas. Each has its source links, the kind of source, where sources disagree, and a result for round 2 and round 3 with the reason. Ends with a table of mistakes people report having made. Also as [`checklist.csv`](checklist.csv). |
| [`checklist/`](checklist/) | The items and results as YAML: the files to edit. [`scripts/build_checklist.py`](scripts/build_checklist.py) builds the two files above from them. |
| [`sources/`](sources/) | 490 source notes from 283 pages, one per line, in our own words, with the page's address. [`sources/BLOCKED.md`](sources/BLOCKED.md) lists the sites that refused the runner and what was read instead. |
| [`scripts/`](scripts/), [`out/`](out/) | The checks run on round 2 and their results. |
| [`fixes/silkscreen-text.kicad_dru`](fixes/silkscreen-text.kicad_dru) | Two KiCad rules that make the rule check report legend text under JLCPCB's minimum. |
| [`skill-patch/pcb-design-skill.patch`](skill-patch/pcb-design-skill.patch) | Suggested additions to the general `pcb-design` skill (PR 650). Not pushed there. |

**Results.** Round 2 board: 86 pass, 26 fail, 26 can't tell from files, 2 don't apply. Round 3 circuit: 41 pass,
16 fail, 23 can't tell, 60 don't apply (it has no layout). Of the 26 round 2 fails, 14 are already in the board's own
documents, 4 were found independently by the layout or placement review on this branch, and 8 are from this review
only (the finish, the field inputs' off current, the clamp voltage against the transceiver's rating, no pull-up on
DAC_CS, a watchdog that cannot see a line toggling too fast, the rule check's own minimums, and two conveniences).

**Sources by kind:** 13 notes from standards, 201 from part makers' data sheets and application notes, 60 from
JLCPCB's own pages, 30 from companies' design guides (Altium, Sierra Circuits and others), 75 from teachers' and
reviewers' articles, talks and checklists (Phil's Lab, Robert Feranec, Rick Hartley, Hackaday and others), and 111
from forums (EEVblog, Electrical Engineering Stack Exchange, r/PrintedCircuitBoard, the Raspberry Pi and KiCad
forums). 63 items record a disagreement between sources; the ones that touch this board are listed
[below](#where-sources-disagree).

## Gaps, in order of what they could cost

"Verified" means read from the board file, the circuit script or a primary page in this session; the method is given.
"Suspected" means reasoned but not shown.

### 1. The finish: lead-free HASL with five 0.5 mm pitch parts in the permit chain

- **Where:** the order form ("LeadFree HASL" in the board README's ordering steps). U10 and U12 (the two watchdog
  one-shots), U51 (host heartbeat), U52 (dwell limit) and U53 are VSSOP-8 at 0.5 mm pitch, with 0.35 mm pads and
  0.15 mm between them.
- **What goes wrong:** hot-air-leveled solder leaves pads of uneven height, so paste prints less evenly and a bridge
  between neighboring pins is more likely. A bridge on these parts is the fault the board's solder-fault study is
  about: it can keep a watchdog from timing out (U10 6-8, U12 6-8, U51 5-8, U52 5-8 in the bring-up list).
- **How sure:**
  - *Verified:* pad size and gap, in the board file ([`scripts/check_fab.py`](scripts/check_fab.py)), in the paste
    Gerber (40 openings of 0.35 x 1.25 mm, [`out/gerber_round2.json`](out/gerber_round2.json)) and against KiCad's
    stock footprint (the gap is the standard one, not a slip).
  - *Verified:* JLCPCB's [finish guide](https://jlcpcb.com/blog/hasl-vs-enig-surface-finishes), read today, puts ICs
    at 0.5 mm pitch or finer on ENIG. An [accepted Stack Exchange answer](https://electronics.stackexchange.com/a/172477)
    says assemblers ask for ENIG below about 0.38 mm between pads.
  - *Not known:* how often it bridges. JLCPCB says in the same guide that no single pitch rules HASL out, and many
    boards with 0.5 mm parts are built on HASL without trouble. The solder-mask dam between the pads (0.15 mm) is
    above JLCPCB's 0.10 mm minimum, which helps.
- **Smallest fix:** choose ENIG when ordering. For the five rev A boards, already HASL: look at those five parts under
  magnification before power; bring-up steps 7 to 9 then show a bridge that defeats a timer. No other review on this
  branch weighed the finish.

### 2. Field inputs IN1 to IN3 switch on at a fraction of a milliamp

- **Where:** J4 pins 1 to 3, R41 to R43 (4.7 kΩ), D41 to D43 and U41 to U43. Nothing but a reverse diode is across the
  indicator LED and the optocoupler LED.
- **What goes wrong:** "on" means OK for the O2 and valve permits. With a 10 kΩ pull-up on the collector, about
  0.2 to 0.5 mA through the LEDs is enough to read "OK". A source that leaks when off (a transistor or solid-state
  output, a two-wire sensor, a contact with a lamp or an RC network across it) would hold a permit true.
- **How sure:** *Verified* in the board's nets. The 0.2 to 0.5 mA is my estimate from the EL357N's transfer ratio, not
  a measurement; the installed review reaches the same conclusion from the wiring side (still "OK" through 16 kΩ).
  Relay contacts, as planned, do not leak.
- **Smallest fix:** now, a line in the wiring notes: dry contacts only on IN1 to IN3. In the next circuit revision,
  one resistor per input across the LED pair. About 2.2 kΩ puts the threshold near 1.5 mA and leaves about 2 mA in
  the LEDs at 24 V (my estimate; it depends on the indicator LED's forward voltage).

### 3. Round 3: the new resistors R73 to R84 on the permit inputs

Round 3 puts 100 kΩ in series from IN1 to IN4 to the Pico (R73 to R76) and to the gates (R77 to R80), with 1 MΩ
pull-ups at the gate inputs (R81 to R84), so that one fault cannot defeat both channels. Three things follow. All
three err toward "not OK", and none is on the ordered board or round 2.

- **(a) Erratum RP2350-E9.** On an A2 chip, an input pad left with its buffer on sources about 120 µA once it is
  between the thresholds and holds itself near 2.2 V unless something pulls it low through 8.2 kΩ or less. Behind
  100 kΩ the four inputs would stick high. *Verified* in the RP2350 data sheet (appendix on errata, read here). A3 and
  A4 chips are fixed; which stepping JLCPCB's stock carries is not known (read the marking on the rev A boards).
- **(b) The pad's own pull-down, on any stepping.** After reset each pad has its pull-down on: 36 to 113 kΩ by the
  data sheet. Against 110 kΩ to 3.3 V, a high line reads 0.8 to 1.7 V at the pin until firmware switches the pull
  off. *Verified* numbers, own arithmetic. The gate review found the same pull-down from the other side (R51 open).
- **(c) At the gates.** 1 MΩ and 100 kΩ form a divider, so a healthy low sits 0.3 V up; at the data-sheet leakage
  limit (5 µA) a low reads 0.84 to 0.94 V against the 0.8 V limit, into gates without hysteresis (U50 and U60 are
  plain 74LVC1G02). *Own arithmetic;* the layout review's stock report does the same sum and gets 0.94 V. Typical
  leakage is far smaller, so this is a margin, not an expected failure.
- **Smallest fix, before layout:** write the two firmware conditions into the spec (pulls off on these four pins;
  on A2 the input buffer on only while reading, or require A4), put gates with Schmitt inputs at U50 and U60, and
  redo the worst-case sums for whatever values stay. The series value has to remain large against the 10 kΩ pull-up
  for the isolation between channels to work, which is what makes these sums tight; the gate review
  ([`../gate/README.md`](../gate/README.md)) has the fault model the values must satisfy.

### 4. Reordering before rev A has been powered

A decision rather than a defect. Round 2 changes only the vias, three terminal holes, two paste openings and the
title (verified by comparing the two boards part by part, [`scripts/compare_boards.py`](scripts/compare_boards.py)).
A round 2 reorder would still carry:

- U30's 22 µF ceramic output capacitor, outside the regulator's stable range (scope +3V3_H on rev A first);
- U22 dropping 7 to 8 V with no resistor ahead of it; R29 at about 0.21 W in an 0603 on a shorted output;
- U50, a plain gate, on slow optocoupler edges; IN4 good for 5 V only, beside three 24 V inputs;
- no path to chassis from the laser-side ground, and CHASSIS copper 0.30 mm from GND_H at MH2;
- MH1 and MH4 with no net; J2's footprint variant (9.90 mm for a 7.70 mm part, same holes);
- the fast fuse that a hot-plug stresses; no pin names at J3 and J4.

Anything the first power-up finds would then need a third order. The forum advice read here points both ways
(order early because boards are cheap; never re-spin before testing the first one).

### 5. J3 and J4 carry no pin names, and IN4 is not 24 V tolerant

- **Where:** silkscreen at J3 (GATE_OUT, GND_L, AOUT, GND_L) and J4 (four inputs and 0V_F). Only J1 is labeled.
- **What goes wrong:** a wiring slip. On J4, 24 V on IN4 puts about 48 mA through U44's LED and over 1 W in R44
  (the installed review's figures). On J3, swapping pins 1 and 3 puts the 12 V gate level on the laser's analog input.
- **How sure:** *Verified* on the board and in the picture of the silkscreen ([`out/gerbv/silk.png`](out/gerbv/silk.png)).
  Both points are on the Dec 23 review's list.
- **Smallest fix:** silkscreen only, no copper change: pin names at both connectors and "5 V max" at IN4, before any
  reorder. Use the legend size in gap 7.

### 6. Static discharge at the connectors

- **Where and what:** on five lines the clamp diode hangs on a branch instead of sitting in the path: CLK_N 4.0 mm,
  SYNC_N 5.1 mm, X_P 7.7 mm, AOUT 4.1 mm, GATE_OUT 11.0 mm (D11 is 1.5 mm from J3 pin 1 but connected the long way
  round). The RS-422 clamp (SM712) limits at 19 to 26 V, the transceivers are rated about ±15 V, and there are no
  series resistors between them. J9, the panel reset, goes to a 100 nF capacitor and a logic input with no clamp.
- **How sure:** the branches are *verified* three ways (path lengths in [`out/fab_round2.json`](out/fab_round2.json),
  a drawing of each net, and the placement review's independent reader). The clamp and rating figures come from the
  makers' sheets as summarized in the notes; whether a discharge ever reaches these pins inside the box is not known.
- **Smallest fix:** next layout: run each line through its diode's pad, add 10 to 20 Ω after the SM712s, a clamp at
  J9. Until then a damaged SP3485 is a hand rework, not a new board.

### 7. For the next layout: no cost today

- **Buck output capacitors** C4 and C5 are 173 and 178 mm of 0.4 mm track from the inductor (three reviews measure
  the same). The layout review simulates 32 mV of ripple at the inductor and 2 mV at TP2, against 4 mV with the
  capacitors at L1, and a stable loop. It costs ripple, not function.
- **Silkscreen text:** 227 of 248 texts are 0.8 mm tall with 0.12 mm strokes; JLCPCB's
  [minimum](https://jlcpcb.com/blog/character-design-specifications) is 1.0 mm and 0.15 mm. The board's rule check
  allows 0.6 and 0.10 mm, so it never complained. [`fixes/silkscreen-text.kicad_dru`](fixes/silkscreen-text.kicad_dru)
  adds the two rules; on a copy of round 2 it reports the short texts.
- **Bypass capacitors at an enable pin** instead of the supply pin: U23 pin 1 is 6.7 mm from its capacitor, U34 to
  U36 pin 8 are 6.3 mm away. Tens of millivolts at these speeds.
- **Seven vias** 0.10 to 0.13 mm from a pad of their own net (U41 to U44 pin 4, U10 pin 8, U51 pin 2, U12 pin 3).
  The layout review proposes re-running the via mover at 0.20 mm.
- **Tracks without ground beside them:** most routing is on the layer whose near reference is the cut-up bottom pour.
  The board's own signal study already found the worst case (WD_HB) and no limit is crossed.
- **No pull-up on DAC_CS**, so the DAC is selected while the Pico is in reset; with no clock it latches nothing.
- **The rule check's minimums** for silkscreen and ring width are below JLCPCB's; set them to the fabricator's.

By the letter of two more items the board fails, at no cost: no links to isolate a rail for bring-up, and half the
track length on inner layers where it cannot be cut.

### Left out as style

Teardrops, the IPC class on the order, right-angle corners, whether to cover thermal vias, local fiducials (JLCPCB
adds its own), and how a schematic is drawn. Sources argue each both ways and none costs this board anything.

## Can't tell from files: what would settle each

| Settled by | Items |
|---|---|
| The rev A boards on the bench | U30's output on a scope (PW6); the buck's load step (PW7); the four one-shot pulse widths, warm and cold (LG6); the Pico's chip marking, A2 or A4 (MC2); the 40 castellated joints after their second reflow (MC9); GND_H against the head's supply ground at first power-up (IS7); the XY2-100 frames on a logic analyzer (RS5); the laser's real input level, scaling and 0 V behavior (LA4, LA5) |
| The order day | Stock of every line, U50 first (S3, S13); which edges carry rails, with R66 0.99 mm from the right-hand edge (AS4); placement and production-file confirmation selected (AS9); order form against the files, finish included (PC4) |
| Firmware | The errata that apply to the stepping fitted (MC10); the reaction to the head's STATUS flags (RS6); tests of a crash and a stalled queue before a laser is connected (LA15) |
| The installation | The cable, pin for pin (S5, RS7); the shell's bond to the box (IS6); the power-up order of board and head (RS8); the enclosure fit (FB5) |
| A written choice | An immunity target per port (PR4); the IPC class (FB14); a fuse per DC-DC module or not (PW11); a discharge path for the timing capacitors (LG9: inside TI's limit if the Pico's 3.3 V rail has more than about 13 µF, which I could not confirm); when to reorder (PC7) |

## Checked and found fine

All on round 2, with KiCad 9.0.8 on Linux unless a row says otherwise.

| What | How | Result |
|---|---|---|
| Rule check | `kicad-cli pcb drc --schematic-parity --severity-all` | 0 errors, 0 unconnected, 0 schematic differences. 100 warnings: 85 silkscreen over copper, 12 silkscreen near the edge, 2 slivers, 1 dangling track end |
| The order zip is a plot of this board | [`scripts/replot_compare.py`](scripts/replot_compare.py) | 13 of 13 files identical |
| The files in a second viewer | [`scripts/gerbv_render.sh`](scripts/gerbv_render.sh) (gerbv 2.10), four pictures in [`out/gerbv/`](out/gerbv/), looked at here | All layers line up with the outline; the isolation channels are bare on all four copper layers; the bottom mask opens only at through-hole pads and mounting holes |
| The files as numbers, without KiCad | [`scripts/gerber_read.py`](scripts/gerber_read.py) | 14 files. Each of the 733 top and 102 bottom mask openings sits on a copper pad; all 453 holes sit inside a pad on both outer layers; all 608 paste openings are centered on a mask opening; all 102 component holes are open in the mask on both sides |
| Vias are covered | board file, and again from the Gerbers | 351 of 351 covered both sides; in the Gerbers no via-size hole is under a bottom mask opening and only U1's four thermal vias under a top one |
| Vias and pads | [`scripts/check_vias.py`](scripts/check_vias.py); the repo's `assembly_checks.py` | No hole within 0.10 mm of a pad; 0 of 351 vias in a pad |
| Round 2 against rev A | [`scripts/compare_boards.py`](scripts/compare_boards.py) | 226 footprints, none moved, same values and nets; only the intended changes |
| Zone fills are current | [`scripts/check_more.py`](scripts/check_more.py) | Refilling changes nothing (16 zone layers) |
| Isolation | [`scripts/check_layout.py`](scripts/check_layout.py) | No copper in 15 keep-outs; 3.5 mm between domains; the closest pads across a barrier are the DC-DC modules' own pins (0.95 mm). CHASSIS to GND_H is 0.30 mm at MH2 (known) |
| Pin-outs | Pad nets read from the board, against the makers' pin tables read here | The three isolators (Chipanalog figures; the two-channel part exists in two mirror-image versions and the board has the right one), the four one-shots (Nexperia and TI), U50, U53, U55 to U57 and the AND gates all match. The Dec 23 review read 23 more order codes with page numbers |
| DB-25 | Against SCANLAB's pin-out sheet for the hurrySCAN 20/25/30, read here | Minus on pins 1 to 6, plus on 14 to 19, the rest open, shell to CHASSIS; pins 5 and 18 (do not connect without the z option) carry only unfitted parts |
| Pico 2 | [`scripts/check_pico_tp.py`](scripts/check_pico_tp.py) with the data sheet's positions; pin functions by hand | Six test pads on the data sheet's positions, nothing under the seventh; 40 paste zones; SPI pins are real SPI pins; every input on round 2 can be pulled low through 10 kΩ or less (erratum E9) |
| Dwell timer's trigger | Nexperia's logic symbol | U52 has B and CLR on one net, which is not a row of the function table. The symbol shows A, B and CLR into one AND gate that fires the timer, so it is the documented "CLR rising" trigger. Bring-up step 8 shows it |
| Power-on clear | Nexperia's sheet | The fitted one-shots have Schmitt action on all three inputs, so the 1 ms clear RC is inside their rules. TI's version has it on A and B only: keep that in mind if the order code changes |
| Optocoupler drive | Arithmetic with the gate's output drop | 7 to 14 mA in the 6N137 LEDs, inside the 5 to 15 mA range |
| Round 3's clamp delay | Arithmetic | D12 is in parallel with R72, so the clamp gate rests at the optocoupler's low level (0.6 V at most) under Q1's 1.0 V threshold |
| Fabrication limits | [`scripts/check_fabasm.py`](scripts/check_fabasm.py) | Tracks 0.2 mm and up; vias 0.3/0.6 mm; smallest ring on a component hole 0.30 mm; holes 0.27 mm apart at the closest; copper 0.65 mm from the edge; one closed outline; copper cover 80 to 90 % on every layer |
| Assembly | same script; the repo's order check re-run | 190 placements land on JLCPCB's footprints; no courtyard overlaps; smallest paste opening has an area ratio of 1.14 at a 0.12 mm foil; mask dams 0.15 mm |
| Connectors | board file | J1 5.08 mm, J3 4 pins and J4 5 pins at 3.81 mm: J3's plug fits J4 (inputs only) but not the other way; holes J1 1.6 mm, J3 and J4 1.4 mm |
| Test access | board file | 24 test points: six rails (+24V, +5V, +3V3, +3V3_H, +12V_L, +5V_L) and three grounds; none on +5V_H or the field side. LEDs on power, gate, arm and permits |

## Checked a second way

| Finding or pass | First way | Second way | Agree? |
|---|---|---|---|
| Fine-pitch pads | board file | paste Gerber; KiCad's stock footprint | yes |
| JLCPCB's finish advice | research note | the page itself, read here; a Stack Exchange answer read through the lab's network | yes |
| Silkscreen size | board file | stroke widths in the Gerber (2,683 of 3,577 mm at 0.12 mm); KiCad's rule check with the two added rules; the layout review | yes |
| Via covering | board file | mask and drill files without KiCad | yes |
| Clamp diodes on branches | copper path lengths | a drawing of each net; the placement review's reader | yes; the installed review's "at the pin" is from the netlist |
| Buck capacitor distance | [`scripts/power_net.py`](scripts/power_net.py) | layout and placement reviews | yes (173 and 178 mm) |
| Bypass distances, vias near pads, isolation gap | own scripts | placement and layout reviews | yes |
| Leakage sum at round 3's gate inputs | own arithmetic | the layout review's stock report | yes (0.94 V at the limit) |
| Erratum E9 and the pad pull-down | research note | the RP2350 data sheet itself | yes |
| Pin-outs | from memory | makers' sheets for 9 part types (15 parts) | yes, and it corrected me: I had the two-channel isolator's two versions the wrong way round, and the board was right |
| Rule check and order checks | own `kicad-cli` run | the repo's `assembly_checks.py` run here | yes |

**Corrections to my earlier notes on the PR:** U30's output capacitor is 1.2 mm from its pin (I first gave 7.5 mm,
which is to the tab). The buck ripple is 32 mV at the inductor (I first quoted 46 mV from an unfinished run of the
layout review). The 6N137 LED current is 7 to 14 mA (I first left the gate's output drop out). A suspicion about
round 3's clamp gate did not survive the arithmetic above.

## Where sources disagree

The checklist records 63. The ones that bear on this board:

- **HASL at 0.5 mm pitch.** JLCPCB's guide draws the line at 0.5 mm and says in the same article that no pitch rules
  HASL out; a Stack Exchange answer draws it by gap, not pitch; hobby boards do it all the time.
- **Ceramic output capacitors on an 1117.** The AMS1117 sheet asks for tantalum and gives no ESR range; TI's LM1117
  gives 0.3 to 22 Ω; many boards run ceramics without trouble.
- **Fuse type at the inlet.** Fast or time-delay is argued by application; makers agree only on the I²t comparison.
- **Isolated ground to chassis.** A resistor and capacitor pair, a direct bond at every hole, or nothing: all three
  have defenders. SCANLAB says earth the head supply's ground; IPG's scanner manual says not to earth its return.
- **Cable shield at one end or both.** EMC teachers say both, all round; one head maker lists the shell as not connected.
- **Clamp diode alone, or with series resistors.** A Stack Exchange answer calls this very diode array unsafe for a
  transceiver with a narrower rating; another says it is enough for cabling inside a machine.
- **How close a bypass capacitor must be.** 2 mm (isolator makers), 15 mm (one company checklist), or "position
  hardly matters when the planes are close, and matters when they are 1 mm apart", which is this stack.
- **Layer stack.** Ground on both inner layers with power as tracks (Hartley, Hubing) against signal, ground, power,
  signal (still drawn in makers' notes).
- **Parts near through-hole pads.** JLCPCB's pages give 2.5 mm, 3 to 4 mm and 5 mm by process, and say small batches
  are soldered by hand.
- **When to order.** Early, because a prototype costs less than a day of a team's time; or never before the first
  board has been tested.

## Mistakes people report having made

52 of the source notes are first-hand accounts of a mistake someone paid for. Each is listed with the item it was
merged into ([table at the end of `CHECKLIST.md`](CHECKLIST.md#mistakes-people-report-having-made)); some map to two
items, which makes 58 pairings: on round 2, 41 pass, 9 fail and 8 can't be told from files. The ones that kill a
first board all pass here: a wrong pin-out or reversed footprint, reversed connector numbering, swapped pair
polarity, a rotated push button, vias draining pads, parts rotated in the placement file, a layer missing from the
Gerbers, an under-driven optocoupler LED, an output that fires while the controller is in reset. The nine fails are
the ones above: resistor wattage, buck capacitor placement, bypass position (two accounts), legend size and clipping
(three), the D-sub variant, and the rule check's limits.

## The skill patch

[`skill-patch/pcb-design-skill.patch`](skill-patch/pcb-design-skill.patch) applies to PR 650's branch
(`skill/pcb-design` at `6d2e137f`; `git apply --check` passes). It adds, for any board:

- to `SKILL.md`: read the errata and the stepping of every programmable part; size pull resistors against the pin's
  reset state and leakage; a threshold current on field inputs; "in the right net is not in the right place"
  (output capacitors, bypass capacitors and clamp diodes are checked by distance and path, not by net); the
  fabricator's legend minimum; order options (finish, via covering, confirmations) as part of the design; holding
  the board against an outside checklist; listing every known fault a re-spin still carries;
- a new `references/review-checklist.md` (40 lines, marked where sources dispute an item);
- a paragraph each in `references/jlcpcb.md` and `references/kicad.md`, and the rule file as a script.

## Notes for the other reviews

- The installed review's patch for a GND_L tie assumes "the usual 3.5 mm" between CHASSIS and GND_H copper; the board
  has 0.30 mm at MH2.
- The installed review calls D10 and D11 "at the pin". In copper D11 is 1.5 mm from J3 pin 1 but connected through
  11 mm of track.
- Erratum E9 is in the installed review's fact sheet but not in its report; it matters only to round 3 (gap 3).

## Running the checks again

```bash
B=../../round2/round2.kicad_pcb            # from this folder; KiCad 9 with its Python, shapely, PyYAML
python3 scripts/check_vias.py   $B out/vias_round2_summary.json
python3 scripts/check_layout.py $B out/layout_round2.json
python3 scripts/check_fab.py    $B out/fab_round2.json
python3 scripts/check_more.py   $B out/more_round2.json
python3 scripts/check_fabasm.py $B out/fabasm_round2.json
python3 scripts/check_rest.py   $B out/rest_round2.json
python3 scripts/check_pico_tp.py $B out/pico_tp_round2.json
unzip -o ../../round2/rev-a1-round2-gerbers.zip -d /tmp/gerb2
python3 -I scripts/gerber_read.py /tmp/gerb2 out/gerber_round2.json     # no KiCad needed
scripts/gerbv_render.sh /tmp/gerb2 out/gerbv                            # needs gerbv
python3 scripts/build_checklist.py                                      # rebuilds CHECKLIST.md and checklist.csv
```

Each script's header gives its exact arguments. To report short legend text, append
`fixes/silkscreen-text.kicad_dru` to a copy of the board's `.kicad_dru` and run the rule check.

## Limits of this review

- Files only: no board was powered, measured or looked at.
- Firmware, the enclosure and the cables are outside it; the installed and gate reviews cover parts of those.
- Many sites refused the runner or needed a login; [`sources/BLOCKED.md`](sources/BLOCKED.md) lists every address
  (about 150) and what stood in. Stack Exchange and Reddit were read through the lab's network. Reddit's wiki pages
  and two moderator posts carry a notice against copying, so they are linked and not summarized.
- Source notes are summaries by research passes; the pages behind the top findings were read again by me, the rest
  were not.
