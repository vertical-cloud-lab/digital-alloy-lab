# Build guide: the copper corrosion setup with four stir modules

Ben asked on [#180](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180)
(2026-11-06) for a build guide to follow as soon as the parts in [`BOM.md`](BOM.md) arrive. It
covers the deck in [`README.md`](README.md). **Since 2026-12-01 that deck has four of
[byu-vcl PR #348](https://github.com/vertical-cloud-lab/byu-vcl/pull/348)'s under-deck stir
modules** in a column at x 75, with both tip racks side by side. Each module's fan, magnets and
Hall sensor hang under the deck, and its vial stands on the deck in a collar. Where it doesn't say
otherwise, follow [`../build-guide.md`](../build-guide.md) for the corrosion cell, and byu-vcl's
[under-deck README](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/under-deck/README.md)
and [`BUILD.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/BUILD.md)
for each stirrer. This guide gives the order, and what is different with four stirrers.

**Nothing here has been built or run.** Every deck position is a proposal in the CubOS deck frame
of Ben's 2026-10-02 calibration (mm; origin front-left, +y away from you), to be taught.

| Stage | What | Needs |
| --- | --- | --- |
| [1](#1-print) | Print the corrosion plates and the stirrer parts | A1 mini |
| [2](#2-build-the-cell-and-bench-test-it) | Electrode cap, lids, tray; six bench tests | the cell parts |
| [3](#3-build-stirrers-b-c-and-d) | Three more under-deck stirrers, each tested on stirrer A's pins | the stirrer parts |
| [4](#4-the-hub-at-the-uno) | Four sockets at the Uno | perfboard, JST-XH |
| [5](#5-the-four-stirrer-firmware) | Firmware that drives four, one at a time | **not written yet** |
| [6](#6-set-up-the-deck) | Everything on the deck, cables routed | |
| [7](#7-teach-and-check) | Teach positions, write the deck file, run the checks | the Pi |
| [8](#8-the-rules-every-protocol-follows) | The rules every protocol follows | |
| [9](#9-the-ezstat-pro) | Wire the tray to the EZstat-Pro | |
| [10](#10-first-runs) | Water first, then a real spot | |

## 1. Print

1. **Corrosion parts, in PETG since 2026-12-01:** the one H2D plate in [`../bom/h2d/`](../bom/h2d/README.md) (14.9 h,
   without the vial caps and tip rack the lab already has; check the fits after it prints), or
   plates 1–4 of [`../bom/a1-mini/`](../bom/a1-mini/README.md). Plate 1
   first: its cap-over-boss and fit-strip checks decide whether the others print as they are.
   Plate 3 has tip rack 2 (P11); if the file for Ben's tip rack 1 exists, print another of those
   instead, since it already fits.
2. **Stirrer parts:** the under-deck set in [`BOM.md` §3](BOM.md#3-print) for each module: the v2
   frame, the 2026-11-04 compact base, the collar and the magnet carrier. Use byu-vcl `BUILD.md`'s
   settings (4 walls, 30 % infill, the carrier at 100 %, 0.15 mm elephant-foot compensation).
   Print the collar keys down, with tree supports from the bed under its bars and ring only, and
   the frame fan face down, bosses up, with no supports (byu-vcl's under-deck README, "What it
   costs"). byu-vcl's `BUILD.md` asks for PETG; the 11-20 and 11-30 prints were PLA.
   Check that each collar's keys go into a deck slot, a vial slides into each collar, and a fan
   drops into each base.

**Which module goes where.** B and C are the two v2 modules printed on 2026-11-30, not yet built.
D needs a third v2 set. A is the module built on 2026-11-24, on the v1 frame. Its base is
probably a 10-28 or 10-30 print, with the cable notch in the −Y wall, so it goes at the front of
the column with that wall facing you, and its cable leaves toward the front edge. B, C and D's
2026-11-04 bases have the notch in the −X wall, facing left. If A keeps stalling from rest, give
it a v2 frame too: the wider bore is meant to stop the carrier rubbing.

## 2. Build the cell and bench-test it

Follow [`../build-guide.md`](../build-guide.md) §2 and §3 as they are: the electrode cap (P01, P02),
the v2 well lids (P03–P05), the tray (P06) and its 3-wire bus, then the six bench tests. Two changes:

- **Inserts and connectors come from the stirrer order:** the tray's M3 heat-set inserts (B13) are
  the stirrer BOM's item 11, and its JST-XH plug and socket (B18) are a pair from item 9.
- **The bench cell (P15–P17) gets built too:** [`../copper/protocol.md` §5](../copper/protocol.md#5-calibrate-first)
  calibrates the well against it before the first real spot.

## 3. Build stirrers B, C and D

Build each as byu-vcl's under-deck README builds v2
([Building v2](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/under-deck/README.md#building-v2)):
the board, MOSFET, cable and Hall sensor soldered with the base open; the carrier on the hub and
the fan on its posts; four 0.5 mm M3 washers on the fan's corners; the frame on, with the sensor
fed up through its hole and laid in its pocket, marked face down; two M3 × 16 fan screws, snug
only. Inserts go in the base's four posts and the frame's two bosses first, and the magnets go in
the carrier with opposite poles up, as byu-vcl `BUILD.md` does them. Its
[measure-first list](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/BUILD.md#measure-first)
applies to each fan and each batch of washers.

What is different here:

1. **Label each stirrer A, B, C or D** on its base, and each cable's Uno end with the same letter.
   The letter sets its pins at the Uno (stage 4) and its place on the deck (stage 6).
2. **Cable length:** measure each route from its place in the column to the Uno, clear of the
   gantry, before cutting. The column's left edge is at deck x 51.5, so B, C and D leave from the
   left; A leaves from the front.
3. **Test each new stirrer on stirrer A's pins, today, before any firmware change.** Clamp it in
   its place under the deck (stage 6), unplug A at the Uno, plug the new stirrer into A's socket
   (D10/D2), and run byu-vcl `BUILD.md`
   [stage 8](https://github.com/vertical-cloud-lab/byu-vcl/blob/467ced4/hardware/vial-stirrer-cubxl/BUILD.md#8-first-spins):
   no vial at 300 and 1200 rpm, then a vial with 10 mL of water and the bar, standing in the
   collar, three starts from rest at 300 rpm. The Uno already runs the stirrer image (flashed
   2026-11-03), so this works now, and it proves each stirrer before stage 5. Plug A back in after.
4. **No spacer.** The deck is the spacer now: the magnets sit 10.2 mm under the vial's bottom on a
   9 mm deck, 11.2 mm on a 10 mm one, against 7.0 mm on the old 4.6 mm spacer. That cuts the bar's
   pull to about 0.27 of the 11-04 stall, which is what should let it start from rest
   (byu-vcl's under-deck README, "What the deck does to the coupling").

## 4. The hub at the Uno

From byu-vcl#269's [four stirrers on one Uno](https://github.com/vertical-cloud-lab/byu-vcl/blob/bd46207/hardware/vial-stirrer-cubxl/README.md#four-stirrers-on-one-uno).
The Uno has one 5V pin, so the four cables meet at a small hub.

1. **Look first.** Check that nothing is soldered to D5, D6, D7, D8, D12 or A5 on the Uno or a shield.
   The firmware claims D5–D7 for NeoPixel dots and the line-break LED, which aren't wired. If they
   are, pick other pins and say so on byu-vcl#269.
2. **Build the hub** on one perfboard strip (item 10): four JST-XH sockets (item 9, the half with
   recessed contacts), a 5V rail and a GND rail joining every socket's pins 1 and 2, and one lead
   from each rail to the Uno's 5V and a GND pin.
3. **Signal leads,** each socket's pin 3 (gate) and pin 4 (Hall) to its own pins:

   | Stirrer | Deck place | Gate (pin 3) | Hall (pin 4) |
   | --- | --- | --- | --- |
   | A (stirrer 1, built) | front, y 22.5 | **D10** | **D2** |
   | B (stirrer 2) | y 67.5 | **D5** | **D8** |
   | C (stirrer 3) | y 112.5 | **D6** | **D12** |
   | D (stirrer 4) | back, y 157.5 | **D7** | **A5** |

   Use male pins on the leads (half a male–male jumper each) into the Uno's headers, or the proto
   shield's pads if it is fitted.
4. **Meter it unpowered:** 5V to GND is not a short, and each socket's pins 3 and 4 reach only their
   own Uno pins.
5. **Plug in only A until stage 5 is done.** Today's firmware drives D7 high at boot whenever the
   line-break beam is broken, and leaves it there, which would run stirrer D flat out. D13 stays
   free: the bootloader blinks it on every reset.

**Current:** one fan at a time stays under 0.1 A, and the four Hall sensors add up to 20 mA, well
inside the Uno's 500 mA USB fuse. Don't run two fans at once off the Uno.

**These eight pins are all the Uno has free.** Six stirrers would need twelve. For more than four,
use a pair of 74HC4051 multiplexers on D10, D2 and three select pins instead of this table
([`README.md`](README.md#would-the-uno-take-six-not-on-its-own-pins)).

## 5. The four-stirrer firmware

**Not written yet.** Until it is, the Uno drives stirrer A only, and B–D can be tested one at a time
on A's socket (stage 3). What it has to do, from byu-vcl#269's plan:

- Timer1 stays the 200 Hz clock (fast PWM, TOP 1249, clk/64). Its overflow and compare-B interrupts
  switch the running stirrer's gate pin in software and sample that stirrer's Hall pin 200 times a
  second, counting falling edges. The speed loop is unchanged.
- `30,<stirrer>,<rpm>[,<seconds>]` starts one stirrer and stops any other; `31` also says which one
  runs. Drop the two NeoPixel dots and the line-break LED; keep the ring on D3 and the sensor on D4.
- It fits: the one-stirrer image uses 20,340 of 32,256 bytes of flash.

**To get it:** ask `@claude` on byu-vcl#269 to write it, build it on the CubXL Pi, and run it in
`firmware/uno_sim` against the fan model before anything is flashed. Then flash it the way byu-vcl
`BUILD.md` [stage 7](https://github.com/vertical-cloud-lab/byu-vcl/blob/bd46207/hardware/vial-stirrer-cubxl/BUILD.md#7-flash-the-uno)
does: `HOLD` file, read the board back, verify it is the image you expect, write, check `31` and
`14` answer, run `pipette_test`, remove `HOLD`. Then plug in B, C and D and spin each at 300 rpm for
30 s with water in its vial.

**The other way,** if the shared Uno shouldn't change: a Seeed XIAO RP2040 in each stirrer, each
on its own USB to the Pi (byu-vcl `firmware/main.py`, untested). That costs about $40 for four
XIAOs plus their USB cables, but lets stirring run during a CubOS run, which the Uno can't do
([stage 8](#8-the-rules-every-protocol-follows)).

## 6. Set up the deck

Start from Ben's deck: take off the two vials at x 137, as [`../build-guide.md` §4](../build-guide.md#4-on-the-deck)
says. Tip rack 1 stays where it is. Then, from the back of the deck to the front:

| Item | Where (deck x, y) | Notes |
| --- | --- | --- |
| Coupon tray (P06) | x 170–275, y 220–275 (15 mm deeper since 2026-12-01, for a second pair of keys); S1–S4 at x 185 / 210 / 235 / 260, y 240 | S1–S3 the pieces, S4 the PTFE blank |
| Cup block (P08) | cups at (30, 245), (60, 245), (90, 245) | rinse 2 (ASW), rinse 1 (DI), park |
| **Stirrers A–D** (under the deck) | vials at **x 75; y 22.5, 67.5, 112.5, 157.5**: collars x 56.5–93.5 on the deck, frames and drives x 50.5–99.5 under it, each 44 mm deep | each in the four slots round its vial, at x 62.5 and 87.5. A at the front, cable forward; B–D with the −X wall to the left. A needs the front slot row, at y 0 |
| **Tip rack 1** (Ben's) | unmoved: A1 (291.332, 89), A2 (282.832, 89) | |
| **Tip rack 2** (P11) | **A1 (266.332, 89), A2 (257.832, 89)**: one slot column (25 mm) left of rack 1, 5 mm gap | was planned at x 99.5–108 |
| 9-position holder | x 318: **DI water at y 35, 1 M HNO₃ at y 68**; the rest empty | from y 101 back, drawing from it would put the capper on tip rack 2 |
| Tube rack (P10) | x 170–266, y 28–62 (8 mm back since 2026-11-09, for its deck keys) | open each lid fully, hanging over the edge |
| Tip waste (P09) | (387.5, 135), centred on its deck key since 2026-12-01 (was (385, 150)) | |

**Fitting a module** (byu-vcl's under-deck README, step 7): hold the drive under the deck with its
two bosses up in the near halves of two diagonal slots, set the collar on top with its four keys in
the same slots, and drive the two M3 × 12 clamp screws down through the collar's keys into the
bosses' inserts. Neighbours share slots: each uses the half nearest its own vial. Fit them from the
front: A, then B, C and D. Before fitting A, check that the deck has the front slot row at y 0, and
nothing under its front edge. Without it the column holds three.

**What goes in the stirred vials** (20 mL VOA vials with magnetic caps and a 15 × 6 mm bar in each):

| Stirrer | Copper nights | Aluminium nights |
| --- | --- | --- |
| A, y 22.5 | ASW (D1141, no heavy metals) | 0.6 M NaCl |
| B, y 67.5 | ASW + 0.1 mg/L S | 0.06 M NaCl |
| C, y 112.5 | ASW + 10 mg/L S | 0.006 M NaCl |
| D, y 157.5 | spare: FeSO₄ conditioning on non-sulfide nights only (never on the deck with sulfide) | spare |

**Fill each stirred vial to about 15 mL.** A night's eight wells take at most 1.2 mL from one
stock. At 15 mL the surface sits about 23 mm under the rim, and the bar's top about 49 mm under it.
So draw at about `height: -30`, not the −20 of the stir trial, which dispensed from above the
liquid. Teach the draw height on a filled vial, so the tip is well under the surface and well
above the bar.

**Route the stirrer cables under the deck,** taped to its underside, out to its left edge and on to
the hub at the Uno, clear of anything the gantry sweeps. A's goes forward from y 0.5. B, C and D's
go left from x 50.5.

**Key the corrosion parts in** (since 2026-11-09 they have deck keys, since 2026-11-30 the clip-in
keys of byu-vcl#354, and since 2026-12-01 four under the tray and four under the cup block:
[`../bom/deck-keys.md`](../bom/deck-keys.md)), and tape the tray and the cup block down
as well with thin tape, as [`../build-guide.md` §4](../build-guide.md#4-on-the-deck) says, until bench test 1
shows the keys hold them. The electrode cap's magnets pull up on those two.

## 7. Teach and check

1. **Teach:** jog the pipette, with a tip, over each stirred vial's centre and its rim. The model
   has (75, y) and rim z 38: 18 mm under the 9-vial holder's taught 56, since the vial now stands
   on the deck. The slot grid is a best estimate, good to about 2 mm. Teach tip rack 2's A1 and
   A2, and two PandaDeck slot centres for the rest of the deck. **Jog slowly the first time the
   capper goes down on a stirred vial:** the head comes 18 mm lower than it has on this deck, and
   the tipped pipette hangs over the vial + (55, 11), about 20 mm above the deck plate.
2. **Rerun the plan check with the taught numbers:** set `FOUR`, `VIAL_DROP` (or `STIR_RIM`) and
   `TIP_RACK_2` in [`deck_stir.py`](deck_stir.py) and run it. It must still say 0 problems for four
   modules.
3. **Write the CubOS deck file.** Start from the draft in [`../cubxl-setup.md` §6](../cubxl-setup.md#6-electronics-and-software)
   with the copper stocks, and add:

   ```yaml
   labware:
     stir_A: {type: vial, name: stir_A, height: 83, diameter: 28, location: {x: 75, y: 22.5, z: 38}, capacity_ul: 20000}
     # stir_B, stir_C, stir_D at y 67.5, 112.5, 157.5: taught x, y and rim z
     tip_rack_2: {type: tip_rack, model_name: panda_2x15_tip_rack, rows: 15, columns: 2, calibration: {a1: {x: 266.332, y: 89.0}, a2: {x: 257.832, y: 89.0}}, pickup_z: 59}
     water: {type: vial, name: water, height: 83, diameter: 28, location: {x: 318, y: 35, z: 56}, capacity_ul: 20000}
     acid:  {type: vial, name: acid,  height: 83, diameter: 28, location: {x: 318, y: 68, z: 56}, capacity_ul: 20000}
   ```

   The 2026-11-06 deck also had `stage_A` to `stage_D` positions. The under-deck module doesn't
   need them ([§8](#8-the-rules-every-protocol-follows)).

4. **Before the first run that visits a stirrer,** run on the Pi, as for every new deck: the
   checks-only pass of `cubxl_run.py` (`validate_setup`, the mock run, `passive_shadow`), then
   byu-vcl's [`tip_clearance.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/bd46207/cubos/tools/tip_clearance.py)
   and [`capped_vial_keepout.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/bd46207/cubos/tools/capped_vial_keepout.py)
   once per stirred vial (`--vial stir_A`, then B, C, D). On the old deck the keep-out check was
   the one that had to pass, because the raised vial's cap stood just under the tip at travel
   (Ben, 2026-11-05). It checks in plan only, so with the vials now 18 mm under the holder's it
   will still flag a tipped pipette passing over a capped stirred vial. Read its list of where the
   tip goes, and settle the clearance by the jog in [§8](#8-the-rules-every-protocol-follows).

## 8. The rules every protocol follows

1. **No staging move, once one jog confirms the gap (since 2026-12-01).** CubOS moves X first,
   then Y, so a move into the column ends with a Y leg along it, over the other stirred vials. On
   the old on-deck module a tipped pipette didn't clear their caps, so every draw needed a staging
   move first. Under the deck, each vial stands 18 mm lower than the 9-vial holder's, and in the
   model the tip end passes 34 mm over a stirred cap at travel height, against 16 mm over the
   holder's and 4.4 mm over the old module's ([`deck_stir.py`](deck_stir.py), check 5). Before the
   first protocol without it, jog a tipped pipette at travel height over a capped stirred vial and
   measure the gap. Until then, keep the old rule: before each draw from a stirred vial and each
   recap of one, move the pipette at travel height to the vial + (95, 11), which puts the capper in
   the vial's own row. For A–D that is (170, 33.5 / 78.5 / 123.5 / 168.5, 87). Once the gap is
   confirmed, a draw needs no move before it:

   ```yaml
   - aspirate: {position: stir_A, volume_ul: 18.75, height: -30.0}
   ```
2. **Stir between runs, not during one.** Opening the Uno's port resets it, and CubOS holds that
   port for the whole run, so a script can't stir while a run is going. CubOS's own stir step is
   on its way (byu-vcl#348's approach 1, a stirrer instrument on the same port), but isn't in the
   CubXL's build yet. For now, before a run, stir each stock in turn from the Pi with byu-vcl
   `BUILD.md`'s stage 8 script:
   `30,<stirrer>,300,60` once stage 5 is done (`30,300,60` for A today).
3. **Stir capped, and stop before the vial is opened.** Stirring an open sulfide stock speeds its
   loss to the air, and a turning bar under the tip is a crash risk. Nothing in a run stirs, so this
   holds by itself while rule 2 does.
4. **The corrosion rules still apply** ([`../build-guide.md` §5](../build-guide.md#5-software-and-the-first-electrical-checks)):
   cap moves with no tip on, the electrode cap on at most one station, the cell off before every
   cap move, no unattended nights yet.

**What stirring buys here, and what it doesn't.** A stock mixed before it goes on the deck doesn't
separate on its own, so stirring it again changes little. Stirring matters when something is
added to a vial on the deck: a spike, or making the 0.1 mg/L sulfide stock from the 10 mg/L one
(ten 20 µL transfers into 19.8 mL of ASW). The P20 can't mix 20 mL; byu-vcl#169's paint test showed
that. It also re-mixes a stock after a long wait, when opening it has let the top evaporate or
lose sulfide.

## 9. The EZstat-Pro

The tray's 3-wire bus ends in a JST-XH plug at its back edge (x 222.5). Run the shielded cable
(B17) from its mate to the EZstat, and connect its leads, which end in stackable banana plugs with
push-on clips (byu-vcl PR #291's [runbook](https://github.com/vertical-cloud-lab/byu-vcl/blob/9280485/potentiostat/ezstat-pro/README.md)):

| Bus wire | EZstat lead |
| --- | --- |
| WE (the four pogo pins under the pieces) | WORKING (black), with WORKING SENSE (black) stacked into its back |
| RE (the four reference pads) | REFERENCE (white), on its own now: no longer stacked with COUNTER as for the dummy loads |
| CE (the four counter pads) | COUNTER (red) |
| Cable shield | GROUND (green), at the EZstat end only |

Tin the cable's far ends or crimp small lugs on them for the clips. Connect with the cell off, in
the runbook's order (ground, reference, counter, working sense, working), and disconnect in
reverse. Then the runbook's [§7 checks C1–C6](https://github.com/vertical-cloud-lab/byu-vcl/blob/9280485/potentiostat/ezstat-pro/README.md#7-corrosion-checks-for-the-alloy-work)
take it from a 10 kΩ resistor to the first CubXL well against the bench cell. The dummy cell (B26)
goes at the tray's end of the bus with the steppers energised. **The EZstat has no EIS,** so the
copper sequence skips step 5 and runs OCP for 30 min. Whether it may be used in salt water is
still a question for Dr. Porter.

## 10. First runs

1. **Water only, no electrochemistry:** all four stirred vials with DI water, a dummy piece in S1.
   First the jog of [§8](#8-the-rules-every-protocol-follows): a tipped pipette, slowly, at travel
   height over a capped stirred vial. Then one protocol that, for each stirrer in turn, picks up a
   tip, decaps the vial, draws twice into S1, recaps, and drops the tip. Leave the stage moves out
   only if the jog showed the gap. Watch the tip past each capped neighbour, the tipped pipette
   while the capper decaps, and the deck camera's frames after.
2. **Stir each vial** for 60 s at 300 rpm, then at 600, from the Pi, with the vial capped as the
   run left it. Check by eye that each bar turns with its magnets, and that it starts from rest. On
   2026-11-24 the first under-deck module started hands-off only once in nine tries; byu-vcl's
   [record](https://github.com/vertical-cloud-lab/byu-vcl/blob/e8db091/cubos/results/stir_under_deck_20261124/README.md#checks-on-the-module-in-this-order)
   lists what to check on the drive. The 12 × 3 mm bar (BOM, optional) is pulled less hard than the
   15 × 6 mm one.
3. **Then the cell:** the leak check on each alloy's finish, a dummy cell on the bus, and the
   calibration of [`../copper/protocol.md` §5](../copper/protocol.md#5-calibrate-first) before the
   first real spot.

## What to report back

On [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264), the build PR, for the deck and the
corrosion cell (and in [`../build-log.md`](../build-log.md)), on byu-vcl#348 for the stirrers:

- the taught stirred-vial positions and rims, tip rack 2's A1 and A2, and the slot mapping;
- whether each stirrer started from rest three times in a row under the deck, and after a decap
  and recap;
- whether the deck has the front slot row (y 0) that stirrer A needs;
- the gap the jog measured between a tipped pipette at travel height and a stirred vial's cap;
- whether a vial lifted out of its collar when its cap came off;
- the cable lengths each stirrer needed;
- anything a tip or a carried cap came close to that the checks didn't predict.
