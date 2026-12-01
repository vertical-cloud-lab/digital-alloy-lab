# Stir modules on the corrosion deck: under the deck since 2026-12-01

Ben asked on [#180](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180)
(2026-11-06) about adding the stir module from
[byu-vcl#269](https://github.com/vertical-cloud-lab/byu-vcl/pull/269), so the solutions used in
the corrosion tests stay evenly mixed. That first deck had four compact modules standing on the
deck in a line along y, where the left tip rack (P11) was planned, with the two tip racks side by
side.

On [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7299526156)
(2026-12-01) Ben asked to remake the deck for the new module of
[byu-vcl PR #348](https://github.com/vertical-cloud-lab/byu-vcl/pull/348#issuecomment-7147372403),
and whether six modules on the Uno would help, and fit. The new module hangs its fan, magnets and
Hall sensor **under the deck**, and the deck is the spacer. The vial stands on the deck in a
floorless collar, which two M3 screws clamp to the frame underneath through the deck's slots. This
page and [`deck_stir.py`](deck_stir.py) are for that module now.

**Nothing here has been built or run on this deck.** Every position is a proposal in the CubOS
deck frame of Ben's 2026-10-02 calibration, to be taught. The EZstat-Pro is already set up, and
there are enough tips for a few tests, so neither is in the BOM.

| File | What |
| --- | --- |
| [`BOM.md`](BOM.md) | **What to order**, by vendor, plus what's on hand and what to print |
| [`BUILD.md`](BUILD.md) | **The build guide**, from the parts arriving to the first run |
| [`deck_stir.py`](deck_stir.py) → [`deck-stir.png`](deck-stir.png), [`deck-stir-check.json`](deck-stir-check.json) | The deck with four under-deck modules, a six-module variant, five checks of each, and a search of every place a module could go |
| [`order_list.py`](order_list.py) → [`order-list.csv`](order-list.csv), [`order-totals.json`](order-totals.json) | The order list, read from [`../bom/bom.csv`](../bom/bom.csv) plus the stirrer rows |

![The deck with four under-deck stir modules at x 75 (left) and six (right): collars on the deck, frames under it, the deck's slots, and where the head comes lowest for each stirred vial](deck-stir.png)

## The deck

| Item | Where (deck x, y) |
| --- | --- |
| **Stirrers A–D** (byu-vcl#348's under-deck module) | vials at **x 75; y 22.5, 67.5, 112.5, 157.5**. Collars x 56.5–93.5, 44 mm deep; frames and drives under the deck, x 50.5–99.5 |
| Tip rack 1 (Ben's) | unmoved: A1 (291.332, 89) |
| Tip rack 2 (P11) | unmoved: A1 (266.332, 89), A2 (257.832, 89), one slot column left of rack 1 |
| 9-position holder | x 318, with only DI water (y 35) and 1 M HNO₃ (y 68) |
| Tray, cups, tube rack, tip waste | as in [`../build-guide.md` §4](../build-guide.md#4-on-the-deck) |

The stirred vials hold the three copper stocks and a spare: ASW, ASW + 0.1 mg/L S, ASW + 10 mg/L S,
and FeSO₄ on non-sulfide nights. On aluminium nights they hold the three NaCl stocks.

### What the new module changes

- **The vials sit between slot rows now.** The module's vial stands midway between two slot
  columns *and* two slot rows, on solid deck. On this deck's slot grid
  ([`../bom/cad/deck_keys.py`](../bom/cad/deck_keys.py)) that is x = 25 n, y = 22.5 + 45 m. So
  the column moves 22.5 mm forward and 1 mm left: from x 76, y 45–180 to x 75, y 22.5–157.5.
- **Four still fit in the column, and no more.** A fifth at y 202.5 would sit on the cup block's
  base, and share the slot at (87.5, 225) with one of its keys.
- **Neighbours share slots.** Each module uses the half of each of its four slots nearest its
  vial: keys from the collar above, bosses from the frame below. So A and B share the slots at
  y 45, B and C those at y 90, and C and D those at y 135. No corrosion part has a key in any of
  them. The collars are 1.0 mm apart, and so are the frames.
- **Stirrer A uses the front slot row, at y 0.** Check that the deck has slots there, and nothing
  under its front edge, before fitting A. If it doesn't, the column holds three.
- **The stirred vials are 18 mm lower than the holder's.** byu-vcl's height table puts the vial's
  bottom on the deck instead of 18 mm up in the 9-vial holder. In the model that is a rim at
  z 38 and a cap top at 53, against 71 for the holder's caps, and 82.6 on the old module.
- **So the staging move isn't needed for clearance any more.** At travel height, the tipped
  pipette's end (z 87 in the model) passes 34 mm above a stirred vial's cap. It passes 16 mm above
  the holder's caps, and was 4.4 mm above the old module's, which wasn't enough on 2026-11-05
  (Ben, byu-vcl#269). That gap is what made the old deck stage before every draw. Before dropping
  the rule for good, jog a tipped pipette over a capped stirred vial at travel height once, and
  measure the gap ([`BUILD.md` §8](BUILD.md#8-the-rules-every-protocol-follows)).
- **Cables run under the deck,** out of the gantry's way. The v2 modules' cables leave from the
  base's −X wall. A is the module built on 2026-11-24. Its base is probably one of the 10-28 or
  10-30 prints, with the notch in the −Y wall (byu-vcl asked on 11-24). At the front of the
  column, that wall faces the deck's front edge, so its cable leaves forward.
- **Unchanged:** both tip racks, the holder and every corrosion part. byu-vcl's head check said
  the column has to run along y, and it does.

## What the checks say

[`deck_stir.py`](deck_stir.py) runs five checks, all in plan, on four modules and on six:

| Check | Four | Six |
| --- | --- | --- |
| 1. The rigid-head rule ([`../plot_deck_layout.py`](../plot_deck_layout.py) through [`../copper/deck_cu.py`](../copper/deck_cu.py)): for each tool-down event, what the other tool lands on | **124 events, 0 problems** | **130 events, 0 problems** |
| 2. Each module's four slots, against the deck keys of the corrosion parts and tip rack 1, and against each other | 0 problems | 0 problems |
| 3. Each collar against everything on the deck, and each frame against the keys' latches under the deck | 0 problems; nearest are the neighbours, 1.0 mm | 0 problems |
| 4. Where the head comes lowest: the tipped pipette over vial + (55, 11) while the capper decaps, and the capper over vial − (55, 11) while the pipette draws deep. Nothing may stand within the tool's radius plus 2 mm, at any height | 0 problems; nearest 28.4 mm | 0 problems; nearest 16.1 mm (E and F's pipette spot, from tip rack 2) |
| 5. The tip's clearance above a capped stirred vial at travel height | 34 mm (16 mm over the holder's caps) | the same |

- **Check 4 is in plan on purpose.** The head goes lower here than anywhere else on this deck. The
  model's vial heights are taught CubOS values, and the printed parts' heights are from the deck
  top, and byu-vcl's height table puts those two datums about 19 mm apart. So the check doesn't
  rely on heights at all.
- **The tightest passes in check 1** are the same as on the old deck: the bare pipette 16 mm over
  the park cup, and the capper 22 mm over the tube rack. With six, the capper also passes 25.9 mm
  over collars E and F while the pipette picks from tip rack 2.
- **byu-vcl's `capped_vial_keepout.py`** is a plan-only check, written for the raised on-deck vial.
  It will still flag a tip passing over a capped stirred vial, even though that now clears by
  height. Read its list of where the tip goes, and check the clearance once on the deck.
- Before a run, the checks that count are the ones on the Pi, on the real deck and protocol files
  ([`BUILD.md` §7](BUILD.md#7-teach-and-check)).

## Six modules

Ben's question (2026-12-01): could six stir modules be hooked up to the Arduino, would it help at
all, and would it all fit on the deck?

### Would it help? Not for the corrosion runs

- **A night needs at most four stirred stocks.** Copper mixes all five sulfide levels in the well
  from three stocks: ASW, 0.1 and 10 mg/L S ([`../copper/protocol.md` §3](../copper/protocol.md#3-electrolyte)).
  FeSO₄ is the fourth, on non-sulfide nights only. Aluminium uses three NaCl stocks. Four modules
  hold all of that, with a spare on sulfide nights.
- **DI water and the acid don't need stirring.** They stay in the holder.
- **More modules don't make a night faster.** The Uno stirs one module at a time, between runs,
  for about a minute each. A night is eight wells of about 67 min each on one potentiostat, about
  9 h.
- **Six would help only if a night needed five or six stocks at once.** For example, both alloys'
  electrolytes on one deck, a stock made fresh halfway through the night, or another project's
  vials on the same deck. Nothing in the test matrix does that now.

### Would it fit? Yes, exactly six

- **Six fit with every corrosion part where it is now** (right panel above): A–D at x 75, and
  **E and F at x 175, y 112.5 and 157.5**, in the empty middle of the deck. All five checks pass.
- **Six is also the most that fit.** `deck_stir.py` tried all 72 grid places that both tools can
  reach (x 75–350, y 22.5–247.5), alone and in pairs, with the same checks.
  - 16 places pass alone. All are between x 75 and 175, and y 22.5 and 157.5.
  - The largest sets that pass together have six modules, and there are eight of them. All keep
    E and F at x 175. The one above keeps A–D where they are.
  - Everywhere else, a module sits on a corrosion part or one of its keys, or the head lands on
    one when the module is used. For example, past x 175 the capper lands on it during tip
    pickups.
- **Why not 75 mm apart, at x 150?** byu-vcl's check put the capper's axis 23 mm from the
  neighbour's vial there, and left the capper's size open. With the capper 10 mm in radius, as in
  [`../plot_deck_layout.py`](../plot_deck_layout.py), it comes down on the first column's capped
  vial in the same row whenever the pipette draws deep from the second column. At x 175 the capper
  stays 16.5 mm clear of the first column's collars.
- **Under the deck,** E and F's frames are 51 mm from A–D's, and their cables leave toward x 150.
  Route them forward or back along the gap between the columns.

### Would the Uno take six? Not on its own pins

- **The four-stirrer plan already takes every free pin.** byu-vcl#269's plan (its README,
  "Four stirrers on one Uno") uses eight. The gates are on D10, D5, D6 and D7, and the Hall
  sensors on D2, D8, D12 and A5. D5–D7 drive lights that aren't wired. What's left is D3, which
  the NeoPixel ring uses, and D13, which the bootloader blinks at every reset. Six modules would
  take twelve.
- **A multiplexer gets six onto five pins.** Put two 74HC4051 chips at the Uno, each with eight
  channels, sharing three select lines.
  - One chip routes D10's PWM to the chosen module's gate. The other routes that module's Hall
    line back to D2. The select lines can be D5–D7.
  - That keeps today's one-stirrer firmware: hardware PWM on D10 and the interrupt on D2. The
    change is the select lines and a module number in `30` and `31`. It is smaller than the
    four-pin software PWM of byu-vcl's plan.
  - Each gate keeps its 10 kΩ pull-down on the module, so a fan that isn't chosen stays off. A
    Hall sensor that isn't chosen is cut off, so its latch can't hide the running one's pulses.
  - It takes up to eight modules, still one at a time. byu-vcl's README already names a 74HC4052
    for four, "if pins run short later".
  - **Parts:** two 74HC4051s (16-pin DIP, about $1 each), two 100 nF capacitors, a perfboard strip
    and sockets. Six modules and the tray's disconnect take 8 of the 10 JST-XH pairs from ME order
    13518. Nothing has been drawn, wired or written for this.
- **Current is fine one at a time:** one fan under 0.1 A and six Hall sensors at 5 mA at most,
  about 0.13 A. Two fans at once need the electromagnet's 5 V supply, as for four.
- **Or a second board,** a Nano or a second Uno on its own USB to the Pi. It has six hardware PWM
  pins and free pin-change interrupts, so it could run all six at once, from a 5 V supply. It
  could also stir during a CubOS run, which the shared Uno can't, since CubOS holds its port.
  But CubOS would need a second port and instrument for it: byu-vcl#348's approach 1 puts the
  stirrer on the capper's port.

**In short:** four modules cover the corrosion work. Six fit, with E and F at x 175. They would
need a 74HC4051 pair at the Uno, or a second board, and two more modules: about $15 of fans, the
prints and the cable. Build them only if another use needs the vials.

## Still open

- **The deck's front slot row, at y 0,** for stirrer A. See above.
- **The Uno drives one stirrer today.** The four-stirrer firmware (or the multiplexer) isn't
  written. Until it is, B–D can each be tested on A's socket ([`BUILD.md` §5](BUILD.md#5-the-four-stirrer-firmware)).
- **Starting from rest.** On 2026-11-24 the first under-deck module held 600 rpm once turning, but
  started from rest hands-off only once in nine tries
  ([byu-vcl's record](https://github.com/vertical-cloud-lab/byu-vcl/blob/e8db091/cubos/results/stir_under_deck_20261124/README.md)).
  The v2 frame's wider bore is meant to stop the magnet carrier rubbing. Its two modules, printed
  on 2026-11-30, aren't built yet.
- **Stirring during a run** needs a CubOS `set_stirrer` step (byu-vcl#348's approach 1), or a
  board of its own. Until then, stir between runs.
- **What stirring buys.** A stock mixed before it goes on the deck doesn't separate on its own.
  Stirring matters for anything added to a vial on the deck, such as making the 0.1 mg/L sulfide
  stock from the 10 mg/L one, and for re-mixing after a long wait
  ([`BUILD.md` §8](BUILD.md#8-the-rules-every-protocol-follows)).
