# Deck keys for the corrosion parts

On [#180](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180) (2026-11-09) Ben asked for
key slots under every printed part that goes on the CubXL deck, with matching deck keys, using the
press fit that worked for the stir modules ([#236](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/236)).
Every deck part now has them. **Nothing has been printed yet.**

**2026-12-01: four keys under the tray and the cup block, and the tip waste cup centred on its key**, as
Ben asked on [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7298976198). The tray (P06) and
the cup block's base (P08) reach back 15–16 mm, to deck y 275, over the y 270 slot row, and each has a
second pair of pockets there. The tip waste cup (P09) moved on the deck to (387.5, 135), straight over its
key's slot; its key was 15.2 mm off the cup's centre. **13 keys in all now, 11 of them on the H2D
plate, which is now PETG.**

![The deck with the keyed parts, and the keys under them](cad/deck-keys-3d.png)

**2026-11-30: the keys are now byu-vcl's clip-in key**
([vertical-cloud-lab/byu-vcl#354](https://github.com/vertical-cloud-lab/byu-vcl/issues/354)), as Ben
asked on [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7294155975).
The pockets in the parts haven't changed. The first keys were the stir module's: a pill that sat in its
slot and was held there only by gravity.

![Where each part's keys drop in, and a section through one key](cad/deck-keys.png)

## The key

It is the key Ben tried on the CubXL with the new vial rack in byu-vcl#354, ported to CadQuery from
[byu-vcl's `build.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/00b9825/modules/electromagnetic-capper/v2/cad/build.py)
at the width he picked. With the 0.05 mm nub it is the same solid as byu-vcl's
`deck_clip_key_v2_1_tri_w10.4_c0.1.step`: the two differ by 0.000 mm³ either way.

- **A locating pill, 10.4 × 24.8 mm,** from the deck top down 6 mm, long axis along deck Y. Ben
  measured the deck's slots at about 10.5 mm wide, and this width, the "3-dot" key of his sweep,
  [fitted them best](https://github.com/vertical-cloud-lab/byu-vcl/issues/354#issuecomment-7050646561).
  The first keys were 9.8 mm wide and let the parts wobble.
- **Two latch arms below it, with barbs that clip under the deck.** Their 30° ramps hold any plate
  from 9.0 to 10.45 mm thick with no vertical play; the PandaDeck STEP says 10 mm. **To take a key
  out, push it up from below.** The key reaches 15 mm below the deck top, so 5 mm below a 10 mm plate.
- **On top, a 2.0 mm rounded-triangle nub** that presses into the part's 2.1 mm pocket. The pocket's
  corners are R1.1. The nub's are R1.15, so it is **0.05 mm bigger all round**, the stir modules'
  fit. It has a 0.3 mm lead-in round its top.
- **Dimples:** three at the arm-root end mark the 10.4 mm width, as on Ben's sweep keys. One at the
  other end marks the 0.05 mm press.

**0.05 mm, not 0.5 mm.** Ben's comments on #180 and #264 say 0.5 mm, but the fit test on 2026-10-22
printed keys at 0.05, 0.10 and 0.15 mm a side, and Ben picked
[0.05](https://github.com/vertical-cloud-lab/byu-vcl/blob/4d5446c/hardware/vial-stirrer-cubxl/print/2026-10-22-a1mini-keys/README.md).
#354 used the same fit. 0.5 mm a side would not press in.

**The H2D plate also has two line-to-line keys, in case a pocket prints tight.** On 2026-11-23 the
0.05 mm nub [didn't go into the lab's original 9-vial holder](https://github.com/vertical-cloud-lab/byu-vcl/issues/354#issuecomment-7117502966),
whose pockets are drawn the same as these. That holder's pockets probably printed small, or still
hold glue from Cubware's keys. Use a line-to-line key only where a 0.05 mm key won't go in by hand,
with a drop of CA in the pocket. These replace the 0.10 and 0.15 mm keys the plate carried before,
which would only have been tighter.

| Key | File | Nub A / B (mm) | Dimples (width end, press end) |
| --- | --- | --- | --- |
| 0.05 mm press, to use | [STEP](cad/deck_clip_key.step) · [STL](cad/deck_clip_key.stl) | 6.95 / 7.67 | 3, 1 |
| Line to line, spare | [STEP](cad/deck_clip_key_0.00.step) · [STL](cad/deck_clip_key_0.00.stl) | 6.85 / 7.57 | 3, none |
| The pocket | in each part | 6.85 / 7.57 | |

A is the span from a corner to the opposite flat, and B is the span across two corners. Print the
keys as the STLs are, latch end down and nub up, at 20 % infill with three walls, as Ben's tested
keys were printed. The H2D plate sets that for each key.

## Where they go

Each pocket is at a slot centre under the part, in the deck frame the part is drawn in, so a keyed
part lands where the deck plan puts it. Pairs are whole slot pitches apart. That makes **13 keys for
the 5 parts** (9 before 2026-12-01); the H2D plate has 11 of them, since the lab has a tip rack.

| Part | Pockets (deck x, y) | Keys | What changed to make room |
| --- | --- | --- | --- |
| Coupon tray (P06) | (187.5, 225), (262.5, 225), (187.5, 270), (262.5, 270) | 4 | **2 mm taller** (below). The front pockets are 5 mm from its front edge, so they are turned with a flat toward the edge. **Since 2026-12-01 it is 15 mm deeper, y 220–275,** for the back pair, which turn a flat toward the back edge. The bus channel still leaves at the back, now at y 275 |
| Cup block (P08) | (37.5, 225), (87.5, 225), (37.5, 270), (87.5, 270) | 4 | It sat between two slot rows, so its 3.2 mm base now reaches forward to y 216. **Since 2026-12-01 it also reaches back to y 275,** for the back pair |
| Tube rack (P10) | (187.5, 45), (237.5, 45) | 2 | The y 45 row ran under the back row's tube tips, so **the tube rows moved 8 mm back, to y 36 and 54** (rack y 28–62). Base 3 mm |
| Tip waste cup (P09) | (387.5, 135) | 1 | Flange 3.2 mm thick. One key: the cup is round. **Since 2026-12-01 the cup is centred on it,** at (387.5, 135) on the copper deck (it was at (385, 150)) and (337.5, 45) on the aluminium deck. The key's pocket is under the cup's 3.0 mm floor, with 0.9 mm over it |
| Tip rack 2 (P11) | (262.5, 90), (262.5, 180) | 2 | Now drawn on the slot column one left of Ben's rack 1: A1 (266.75, 89). Base 3.2 mm. Not on the H2D plate |

[`cad/deck_keys.py`](cad/deck_keys.py) checks every pocket in the exported parts:
- it is on a slot centre and empty;
- at least 1.5 mm of the part surrounds it and 0.8 mm covers it;
- the part sits flat on the deck all round it;
- **measured from the part's STL, it is A 6.85 / B 7.57 mm and 2.1 mm deep** (2026-11-30). The
  0.05 mm key presses 0.05 mm a side into every one;
- **with a key put into it in the model, the key overlaps the part only in the press band round the
  nub:** 2.0 mm³, from the deck top to 1.75 mm up. Above that is the nub's lead-in, and 0.1 mm of
  room over its top. A line-to-line key doesn't overlap the part at all.

All 13 pass ([`cad/deck_keys.json`](cad/deck_keys.json)), the new ones with the same numbers as the old.

**The sliced H2D plate gives the same fit** (2026-12-01, in PETG, `key_fit` in
[`h2d/plate.json`](h2d/plate.json); the PLA slice of 2026-11-30 gave the same numbers). Each nub and
pocket was measured layer by layer from its outer-wall toolpath, plus half the line width:

| On the plate | A (mm) | B (mm) |
| --- | --- | --- |
| Nubs of the 12 keys with the 0.05 mm press | 6.944 | 7.665 |
| Nubs of the 2 line-to-line keys | 6.844 | 7.566 |
| The 11 pockets | 6.843–6.850 | 7.564–7.569 |
| **Press a side, 0.05 mm keys** | **0.047–0.050** | **0.048–0.050** |

- The pills come out 10.40 mm wide.
- Each pocket is open at mid-depth (the nearest toolpath is 2.85 mm from its centre, the modelled
  wall) and roofed above.
- The tray, cup block and tip waste print with their pockets on the bed. There, the first layer
  of each pocket is 0.15 mm bigger a side, from the profile's elephant-foot compensation. That
  leaves a lead-in at the mouth, where the first layer's squish would otherwise narrow it.

### The tray is 2 mm taller

The P75-B1 spring pins (B07) are 16 mm long, not the 11 mm the CAD had drawn
([`../build-animation/parts-check.md`](../build-animation/parts-check.md)). With its tip 1 mm above
the pocket floor, a working-electrode pin's tail ended 1 mm below the tray's underside. On 11-09 the
fix was "give the tray 2 mm feet". Feet would have lifted the pockets off the keys, so instead **the
whole tray is 2 mm taller**, with a flat underside:

- The pocket floors are at deck z 16, so **the coupon face is at z 22**. The lid top is at 28 and the
  boss top at 32. With the cap seated, its flange is at 40 and its disc top at 44.
- Each WE pin's tail now ends 1 mm above the deck, inside its bus channel.
- The channel is 2 mm deeper under each pad pin, so a pad pin's tail sits 1.5 mm up its hole, as
  before.
- The CAD now draws the pins at 16 mm.

The deck checks were rerun with the new heights and the moved tube rack (below). The copper deck
still has no problems in 118 tool-down events, the aluminium deck in 99, and the stirrer deck in 124.
All 24 staged well fills pass.

## Fitting them

1. **Press a key into each pocket,** nub triangle to pocket triangle, until the key's top is flat
   against the part. The tray's pockets are turned 180° from the others, so its keys go in the
   other way round. That changes nothing in the slot: the pill is symmetric, and the latch works
   either way round.
2. **Lower the part so its keys go into their slots, and push down until the barbs clip under the
   deck.** byu-vcl estimates about 4 N per arm in a 10.5 mm slot, so about 15 N for a part with two
   keys, and about 30 N for the tray or the cup block, with four. Push near each pair in turn.
3. **To lift a part off, push its keys up from under the deck while lifting it.** Don't just pull the
   part up: the nub may let go before the latch does, and leave the key in the deck.
4. **Teach every position** once the parts are in: the stations, cups, tubes, tip racks and tip
   waste. The slot grid's place in Ben's coordinates is an estimate (below), so a part can land up to
   about 2 mm from its planned spot. After that, it goes back to the same place every time.

### Holding the tray and the cup block down

The first keys only located a part, and its weight held it on the deck. That is enough for every
part except the two that the electrode cap's magnets pull on:

| | Weight, loaded (N) | Tips up when the cap pulls above (N) | The cap pulls (N) |
| --- | --- | --- | --- |
| Coupon tray, with 3 Cu–Ni coupons, the PTFE blank, 4 lids and screws | 1.46 | 0.85 at S1 or S4, 1.18 at S2 or S3 | 1.03–1.72 |
| Cup block, rinse cups full | 1.04 | 0.63 at the park cup, 1.04 at rinse 1 | 1.03–1.72 |

The pull is the two hold-down magnets (1.62–2.31 N, estimated in
[`../copper/cad/cad_check.json`](../copper/cad/cad_check.json)) less the cap's two 30 gf spring pins.
The weights are estimates: the PETG parts from their CAD volumes (since 2026-12-01, with the deeper
tray and cup block), and the loads from the BOM.

**The clip-in keys hook under the deck, so they now hold these parts down too,** as long as each nub
stays in its pocket. Since 2026-12-01 the tray and the cup block have a pair of keys under each long
edge, so neither edge can lift without pulling two keys.
The keys are PETG now, and Ben's tested keys on #354 were PLA. PETG is less stiff, so the same press
and latch hold with less force than byu-vcl's estimates below. byu-vcl's notes on that
([#354](https://github.com/vertical-cloud-lab/byu-vcl/issues/354#issuecomment-7023681057)):
- **On a 10 mm deck the barbs' ramps bear on the plate's bottom edge.** That pulls each key down by
  about 5 N (2–9 N), all the time, and only the nub's 2 mm press holds the key in the part against
  it. On a 9 mm deck there is no such pull.
- **The day after fitting, check that each key's top is still tight against its part.** If one has
  crept, press it back with a small drop of gel CA in the pocket.

**Keep the thin double-sided tape under the tray and the cup block until bench test 1 shows the keys
hold on their own,** with the cap lifting off a lid and off a cup:
- **Thin tape only, 0.15 mm or less** (for example 3M 468MP). Thicker foam tape would lift the
  pockets off the nubs and raise the coupon face. 0.15 mm keeps the barbs within the plate
  thicknesses they hold.
- **Keep it clear of the pockets.**

Other options, if the keys and tape aren't enough: about 150 g of ballast in the tray, or 180 g in
the cup block.

## Where the slot grid is

**Updated 2026-11-10: rack 1's key pockets now set the grid, at X = 12.45 + 25n, Y = 43.13 + 45m**
([`tip-rack-1.md`](tip-rack-1.md)). That is 1.87 mm in front of the estimate below. The parts are still
drawn on the estimate. Each lands 1.87 mm forward of its drawn position, and nothing needs reprinting.
The rest of this section is the original estimate.

The PandaDeck's slots are on a 25 mm (X) × 45 mm (Y) grid ([Cubware `PandaDeck.step`](https://github.com/Ursa-Laboratories/Cubware/blob/352aa95/cubxl_plus/deck/polycarbonate_deck/PandaDeck.step)).
Nobody has measured where that grid sits in the CubOS frame of Ben's 2026-10-02 calibration. Three
keyed things he taught place it:

| Taught | What it says about the slots | Slot X, mod 25 | Slot Y, mod 45 |
| --- | --- | --- | --- |
| 10-02 deck: vial_1 of the 9-vial holder at (136.668, 45) | Cubware's `9VialHolder.step` has a key pocket right under its first vial | 11.67 | 0 |
| Tip rack 1, A1 (291.332, 89) and A2 (282.832, 89) | Cubware's `TipRack.stl` has two pockets 90 mm apart, 0.86 mm past its A1 row. Tip pick-up needs about 1 mm, so this is the most precise of the three | 12.45 | 43.1 |
| 11-05 stir-module trial: the stirred vial at (126, 45) | The compact stirrer's keys are 12.5 mm either side of its vial, on its row | 13.5 | 0 |

**The parts use X = 12.5 + 25n and Y = 45m.** That is within 1 mm of all three in X, and within 2 mm
in Y. A part keyed onto the real grid ends up where its pockets say. If the estimate is off, every new
part is off by the same amount, so teach the positions after the parts go in. To pin the grid down,
jog the pipette over two slot centres and set `GRID_X0` and `GRID_Y0` in
[`cad/deck_keys.py`](cad/deck_keys.py).

## Two things this turned up about Ben's own items

- **Ben's tip rack 1 is very likely Cubware's
  [`TipRack.stl`](https://github.com/Ursa-Laboratories/Cubware/tree/352aa95/cubxl_plus/labware/tip_rack_holder).**
  His deck file names it `panda_2x15_tip_rack`, Cubware's model name. The STL is 138 × 21 × 66 mm
  with 2 × 15 holes at 8.5 mm, and it already has two key pockets. The build guide asked whether the
  file for rack 1 exists: this is probably it. A second copy would be a keyed rack 2 that fits like
  rack 1, so print it instead of P11. Check rack 1's underside for two triangular pockets 90 mm apart.
  **2026-11-10:** Ben's rack 1 is the Onshape document "20uL tip rack": Cubware's rack with Ben's
  20 µL bores from byu-vcl#151. His current version, which adds a window in each side wall, is
  [`cad/tip_rack_1_20ul.step`](cad/tip_rack_1_20ul.step) ([`tip-rack-1.md`](tip-rack-1.md)).
- **If the 9-vial holder has its keys in, it can't sit at the plan's x 318.** The nearest slot
  columns are x 312.5 and 337.5.
  - At 312.5 it would overlap tip rack 1 by about 1.3 mm.
  - At 337.5, with vial 1 on the y 45 row, its vials are at y 45 + 33k. The stirrer deck's
    tool-shadow check still finds no problems there (124 events; a what-if, not committed).

  Teach the holder where it actually lands.

## Files

| File | What |
| --- | --- |
| [`cad/deck_keys.py`](cad/deck_keys.py) | The clip-in key, the pockets, the slot grid, the pocket checks, a key put into each pocket, and the hold-down estimate. Writes the key STEP/STLs and [`cad/deck_keys.json`](cad/deck_keys.json) |
| [`cad/plot_deck_keys.py`](cad/plot_deck_keys.py) | Draws [`cad/deck-keys.png`](cad/deck-keys.png) |
| [`cad/render_deck_keys.py`](cad/render_deck_keys.py) | Renders [`cad/deck-keys-3d.png`](cad/deck-keys-3d.png): the deck with the keyed parts, see-through, and a close-up (pyvista, under `xvfb-run`) |
| [`cad/cad_build_parts.py`](cad/cad_build_parts.py), [`../copper/cad/cad_cu_cell.py`](../copper/cad/cad_cu_cell.py) | Cut the pockets, from `deck_keys.POCKETS` |
| [`h2d/`](h2d/README.md) | The H2D plate, with the keys, re-sliced |

```bash
cd alloy-corrosion/copper/cad && python cad_cu_cell.py   # the tray (and the rest of the cell)
cd ../../bom/cad && python cad_build_parts.py            # cup block, tube rack, tip waste, tip rack
python deck_keys.py                                      # the keys, and the checks on every pocket
# optional: compare the 0.05 mm key with byu-vcl's (modules/electromagnetic-capper/v2/step/width_sweep/ at 00b9825)
python deck_keys.py --byu-vcl-step deck_clip_key_v2_1_tri_w10.4_c0.1.step
python plot_deck_keys.py                                 # deck-keys.png
xvfb-run -a python render_deck_keys.py                   # deck-keys-3d.png
cd ../h2d && python make_h2d_plate.py --bambu /tmp/bambu/squashfs-root
```
