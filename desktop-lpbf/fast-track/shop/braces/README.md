# Decision 18: the frame's portal braces

Sterling chose decision 18 on Dec 31: add the two portal diagonals (`M14-DIAGONALS`) to the Jan 4 80/20 order. They
had no lengths or joints. This folder places them in the model, picks the joint from real 80/20 parts, checks what
they come near, reruns audit 2's beam model (M-14) on a rigid top and on the bench, and puts the parts on the list.
Everything here was run on Jan 1, 2027.

![The braces in three views](out/braces.png)

## What is on the list

**First drawn (`g5m`, replaced Jan 2 by `g5c` below): decision 18 as decided, with one change in placement.** Both diagonals are plain 30-3030, cut
square at both ends, on an 80/20 14014 pivot at each end. The front one runs up to the left post, the mirror image of
g4b's. Drawn as g4b had it, it meets the lid switch on the box's front wall (panel A).

| Piece | Cut length | Ends | Joint at each end |
|---|---:|---|---|
| Front portal diagonal | **487.6 mm** | square, tapped M8 x 1.25 in 117 EB | 14014 on the post's inner face (13129 T-nut, M6 x 18); M8 x 25 into the end tap |
| Back portal diagonal | **388.9 mm** | square, tapped M8 x 1.25 in 117 EB | the same |

The front one's center line crosses the posts' axes at z = 140 mm on the left and -240 mm on the right (FT-1's frame,
z above the powder plane); the back one's at 185 and 255. The pins sit 22.5 mm in from the posts' faces. The center lines
run 588.3 and 479.3 mm between the faces, at 36.2° and 7.7°.

**On the list since Jan 2 (Sterling's choice), `g5c`: the front diagonal only, and a 30-2570 knee at the back right.** It is stiffer,
it costs $116 less, and it leaves the lid free. The back diagonal is the problem: at 7.7° it adds only 0.5 Hz, and it
sits 13 mm over the lid's back edge, so the lid meets it at 23° (panel C). The lid needs 21°, and today MK-10c's hasp
stops it at 24.5°. So the back diagonal takes most of the lid's spare swing and gives almost nothing back.
[`ops-g5c.csv`](ops-g5c.csv) holds the rows that swapped the list to g5c (`jan4-final/ops.csv`, ops 501 on), and
`shop/frame_cut_list.py` has `PORTAL_DIAGONALS_MM = (487.6,)` and `BACK_KNEES_PIVOTED = 1`.

## The joint

| Joint | Fits an angled end? | Each (80/20, Jan 1) | Machining | Stock | Verdict |
|---|---|---:|---|---|---|
| **14014 pivot, both ends** | yes, at any angle: the brace is cut square and the pin takes the angle | $31.24 | an M8 end tap in each end, in 117 EB like the side diagonals; nothing by 80/20 | in stock | **chosen** |
| 14016 pivot | yes. Its slot tabs come off, so it can also sit on a T-slot face without an end tap | $41.66 | none if face-mounted, but then the brace sits off the posts' plane | in stock | only if 117 EB can't tap: +$42 for four |
| 30-4302 brackets on an angled cut (audit 2's stand-in, `br2`) | no. It is a 90° bracket, so on a 36° or 8° end it needs a mitered cut and an angled plate | $5.25 | 80/20's angle cuts, or plates made here | in stock, but machining moves the whole order from 2 to 5 processing days to 7 to 10 | no: no bought part does it |
| 45° supports 30-2565, 30-2570, 30-2575 | only at 45°, so as knees, not as these diagonals | $27.23, $30.14, $32.85 | none: pre-machined, screws, washers and T-nuts included | in stock | the 30-2570 knee in g5c |

A diagonal carries load along its length, so a pin joint loses little. In the beam model the 14014 g4b comes to 37.3 Hz
against 39.8 Hz for audit 2's stiffer stand-in. No machining is added to the 80/20 order, which keeps it at 80/20's
2 to 5 processing days for cut-to-length (7 to 10 once an order has machining, by 80/20's shipping page as the list
quotes it). The end taps are cut in 117 EB (80/20's end-tap lines were dropped), and the cuts are the same square cuts
as every other piece.

## The gain (audit 2's beam model, M-14)

[`frame_beam_model.py`](frame_beam_model.py) is audit 2's model, copied from
`claude/audit-ft1-dec26-mechanical` at 3eba851b. The only change is that `build()` takes the braces and knee types; it
still gives audit 2's g3 and g4b numbers. [`braces_model.py`](braces_model.py) runs each layout with three sets of joint
stiffness (soft, middle, stiff) on a rigid top and coupled to the bench (`bench_coupled.py`). Middle joints, with
soft to stiff in brackets:

| Layout | Side-to-side mode, rigid top | On the bench | Spot motion, 50 N sideways | Cost on the list |
|---|---:|---:|---:|---:|
| g3, as drawn today | 27.9 Hz (24.5 to 30.8) | 26.0 Hz (20.8 to 27.9) | 109 µm (137 to 92) | |
| g5, decision 18 as g4b had it (on 14014s) | 37.3 (30.6 to 42.8) | 30.7 (27.4 to 32.7) | 59 (86 to 46) | meets the lid switch |
| **g5m, on the list** | **36.8 (30.4 to 41.7)** | **30.2 (27.1 to 32.1)** | **65 (90 to 53)** | **+$156** |
| the front diagonal alone (mirrored) | 36.3 (30.1 to 41.1) | 30.1 (26.9 to 32.0) | 68 (94 to 56) | +$79 |
| **g5c, what I would order** | **40.5 (33.7 to 46.3)** | **31.8 (29.0 to 33.5)** | **50 (68 to 40)** | **+$40** |
| g5c with a 30-2570 at the back left too | 43.0 (35.8 to 49.5) | 32.6 (30.1 to 34.2) | 44 (59 to 35) | the knee touches MK-09 |
| the back diagonal alone | 28.3 | 26.2 | 103 | |
| audit 2's g4b, brackets stand-in | 39.8 (34.7 to 44.5) | 31.6 (29.4 to 33.1) | 51 (64 to 42) | no real part |

- Fore and aft, the bench-coupled mode stays at 21.3 to 21.4 Hz in every layout. The bench top's bending sets it, not
  the portals. (With the front diagonal mirrored, that mode's spot-against-bed share falls to 0.35, under the 0.4 the
  script's picker needs, so `braces_model.json`'s `y` for those layouts shows the next mode, 46.5 Hz. The 21.4 Hz mode
  is still in their `modes` lists.) The bench's own rocking modes (16.7 Hz sideways, 18.5 Hz fore and aft) are there whatever the frame does.
- The front diagonal does nearly all the work. Mirroring it costs 0.5 Hz, because the head's load path is not symmetric
  (MK-09's flange plate is at x = -81.5).
- Soft to stiff joints move every layout by 9 to 13 Hz on a rigid top and 3 to 5 Hz on the bench, but the order of
  the layouts stays the same: g5c beats g5m with every set of joints.
- Other layouts run (`out/braces_model.json`): 30-2565 knees at the back are softer than today's 120 mm pivoted knees
  (27.2 Hz). A front diagonal that stops lower on the right post (at 40 mm instead of 140, which also clears the switch)
  gives 33.3 Hz, less than mirroring it. 30-2570 knees at all four corners with no diagonal give 41.1 Hz, but were not
  checked in CAD: the front knees are short to clear the collimator, and a long front left one would meet MK-09's plate
  as at the back.

## What the braces come near

[`braces_cad.py`](braces_cad.py) builds FT-1 with each layout (cad/ft_model.py's gantries g5, g5m, g5b, g5c). It screens
every new part against every other part with meshes (python-fcl), then checks the close pairs with exact B-rep
intersections. It also sweeps the Wiegmann's lid from 0 to 100° using the maker's STEP, placed by `shop/box-feet`. The
model still draws the Saginaw box; the Wiegmann check is separate. Results are in `out/braces_cad.json`.

| | g5 as g4b had it | **g5m, on the list** | **g5c, recommended** |
|---|---|---|---|
| Clashes | front diagonal and the lid switch, 1,074 mm³ | none | none |
| Lid swing (Wiegmann) | meets the back diagonal at 23° (21° needed, 24.5° today) | the same, 23° | free to 67°; MK-10c's hasp still stops it at 24.5° |
| Box (Wiegmann tub, hinge) | 19.1 mm, 21.0 mm | 19.1 mm, 21.0 mm | 28.4 mm; hinge 77.9 mm |
| Scan head (MK-09) | over 80 mm | over 80 mm | knee 38.3 mm from the far plate, 40.4 from the flange plate |
| Head cables | XY2-100 41.9 mm, ±15 V 49.8 mm (back right pivot) | the same | the same (from the knee) |
| Fiber, collimator, cabinet | over 80 mm | over 80 mm | over 80 mm |
| Other close parts | foot-plate brackets 4.6 mm from the front left pivot | foot-plate brackets 4.6 mm from the front right pivot; heater and thermocouple harness 21.5 mm | the same as g5m |
| Hands over the front wall | the front diagonal's top stays under the rim: 46 mm at the right wall, 173 at the plate | 46 mm under at the left wall, 214 at the plate; the nearest of the box's screw clamps is 61 mm from it | the same as g5m |

- **The lid switch.** The model draws the switch at x 116.5 to 147.5 mm on the box's front wall. Its place on the
  Wiegmann is still open (audit 2 M-04, `M04-RIVETNUTS`). With the front diagonal as it now runs, the switch can go
  anywhere with its left edge at x -117 or more, which is the right 290 mm of the front wall. The diagonal passes more
  than 170 mm under the switch where it is drawn.
- **The back left knee stays pivoted in g5c.** A 30-2570 there would reach 205 mm along the back beam. Its top end would
  sit flush against MK-09's flange plate and angle brackets at x -81.5: no overlap, but no clearance either.
- **Assembly.** The 30-2570's T-nuts slide in from a profile's end: fit them before the back beam goes on. Its post end
  takes a 13049 (45 series), not the 13025 it comes with.

## On the 80/20 order (live prices, Jan 1 06:13Z, all in stock)

`g5m` added these to the Jan 4 list on Jan 1 (`jan4-final/ops.csv` ops 479 to 485); `g5c` replaced them on Jan 2 (below the table). `M14-DIAGONALS` is dropped into them.

| Line | Part | Was | Now | Each | Adds |
|---|---|---:|---:|---:|---:|
| `L079` | 30-3030, cut to length | 12,520 mm | 13,396 mm (32 pieces) | $0.0180/mm | $15.77 |
| `L080` | cut charge | 30 | 32 | $3.00 | $6.00 |
| `L081` | 14014 pivot | 8 | 12 | $31.24 | $124.96 |
| `L084` | 11-6518, M6 x 18 SHCS | 8 | 12 | $0.61 | $2.44 |
| `L085` | 11-8525, M8 x 25 SHCS | 10 | 14 | $0.61 | $2.44 |
| `L075` | 13129, 45 series M6 drop-in T-nut | 22 | 26 | $1.19 | $4.76 |
| | | | | **total** | **$156.37** |

117 EB taps four more M8 ends (17 M8 and 2 M12 in all, about 76 minutes). The cut list is
[`../out/frame-cut-list.md`](../out/frame-cut-list.md), and its totals match `L079` and `L080`.

`g5c` instead changes `L079` to 12,946 mm (30 pieces), `L075` to 23, `L078` to 137 and `L087` to 5, and adds one
30-2570 at $30.14. `L080`, `L081`, `L084` and `L085` stay as they were before decision 18: $40.43 in all, $115.94 less
than g5m.

Prices were read from 8020.net's product pages with a plain GET (`read_8020.py`, into `../jan4-final/reads/jan1-8020.csv`
and `out/8020-parts.csv`). 30-3030 fell from $0.01810 to $0.0180 per mm, and nothing else moved.

## Files

- `braces_cad.py`: the CAD check, about 5 minutes a layout. `python braces_cad.py [gantry ...]` merges into
  `out/braces_cad.json`.
- `braces_model.py`: the beam model runs (`out/braces_model.json`), about 6 minutes.
- `frame_beam_model.py`, `bench_coupled.py`: audit 2's model (copied; see the header).
- `braces_figure.py`: the figure (`out/braces.png`).
- `read_8020.py`: the 80/20 reads.
- `ops-g5c.csv`: the swap to g5c.
- The layouts live in `cad/ft_model.py` (`P["portal_diag"]`, `P["knee_back_support"]`; gantries
  `four_post_braced_front_g5`, `_g5m`, `_g5b`, `_g5c`). The default gantry stays g3, because `fab/parts.py` and the FEA
  pin it.
