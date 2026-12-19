# Prove-out plan: the Haas programs on the DM-1, the VF-4 and the ST-25Y (issue 486)

Every program in this folder is **proven only in simulation**. The mill programs in [`haas/`](haas/) are the
posted programs in [`../../fab/gcode/`](../../fab/gcode/), rewritten by [`haas_post.py`](haas_post.py) with the same
cutting moves ([`out/haas-post.md`](out/haas-post.md): 139 of 139 pass). The voxel checks are `fab/sim.py`'s for
those, and this folder's own for the rest: [`lathe_sim.py`](lathe_sim.py) (ST-25Y), [`mill4.py`](mill4.py) (rotary,
fixtures, the box). This plan is how the shop turns "simulated" into "proven": first at the control with no part,
then in the air, then on cheap stock, then on the real piece. The order puts the cheapest test of each new
convention first. Nothing here has been run; the times are estimates.

## What the post changed, and what to look for at the control

| Convention | Where | What could go wrong | Check |
|---|---|---|---|
| Units: `G21` only *checks* the units on a Haas | every program's safe-start line | an inch control alarms on the G21 line (it doesn't cut at 25.4x) | Setting 9 = MM before loading anything |
| `T.. M06`, tool number = pocket (VF-4 carousel); T1-T10 are `fab/tools.py`'s, drills and extras take 11 and up | the header's tool list | a tool loaded in the wrong pocket cuts with the wrong length or diameter | load the tools from the header's list; check each pocket against the header before the first run |
| `G43 H..` on the same number as the tool | after each tool change | a wrong H crashes the tool by its length difference | Graphics shows the H; the dry run's first Z move shows it |
| first XY with the spindle start, then Z down | after each tool change | none expected; the old posts went down in Z wherever the change left them | watch the first move of each tool in single block |
| XY rapids below the stock's top made `G01 F5000` | 445 moves in the posted programs | a feed move where a rapid was meant: slower, not unsafe | Graphics; run time |
| canned cycles `G81`/`G83` (Q peck), `G84` rigid tap with F = S x pitch (`G94`) | drills and taps | a tap at the wrong feed strips the thread | check the first tap's F against S x pitch; test on scrap |
| the A axis: `M11` brake off, `G00 A..`, `M10` brake on; no cutting move turns A | [`rotary/`](rotary/) (O31011-O31041) | the rotary turning the other way | every rotary pattern here is the same under A -> -A, so the piece is the same; still check the first index's direction against the header |
| arcs `G02/G03` in G17 with incremental `I J`, helical with `Z` | the interpolated holes (box, collars, FX-1) | Setting for absolute I/J would put every arc's center wrong | Graphics draws the circles where the header's hole list says |
| no cutter compensation (`G40` everywhere): tool-center paths | every program | a worn or under-size end mill makes small holes and big outlines | measure each end mill; if a bore is small, re-post with the measured diameter (the scripts' tool tables) |
| `G53 G49 Z0.` then `G53 Y0.` at the end | every program | none expected | the table comes to the front |

## Steps for each program

1. **Read the header.** Piece, holding, G54 and the tool list are in the program's comments. The setup sheets are
   [`../../fab/out/setup-sheets.md`](../../fab/out/setup-sheets.md) (posted programs), and this folder's
   [`README.md`](README.md) lists the rest.
2. **Graphics mode, no part** (Haas: MEM, then GRAPHICS, CYCLE START). Look for alarms (travel limits, unknown
   codes) and compare the drawn path with the piece's drawing. About 2 min a program (estimate).
3. **Dry run in the air.** Set the G54 Z (or the tool lengths) 50 mm high, rapid override 25 %, feed override
   low, single block for each tool's first moves, and watch DIST TO GO before each Z move. Every first program on a
   machine, every rotary program, and every program with a new fixture gets this.
4. **First piece on cheap stock** where the piece's own stock is costly or long to replace: the box (one Saginaw
   box), the port blocks (black anodized), the window stack. Cut the box's door program
   ([`box/O51001_BOX-DOOR.nc`](box/O51001_BOX-DOOR.nc)) first in a 3/4 in. MDF sheet the size of the door
   (393.7 x 295.3), lay the MDF on the real door and check every hole and the two latch cutouts against the window
   stack, the camera port block and the latches. Aluminum pieces cut from aluminum go straight to step 5.
5. **First article on the real stock,** at 50-75 % feed for the first tool of each kind, and measure the features
   the drawing's tolerance list names before the second piece or the second setup. Adjust wear offsets, not the
   program; change the program only through the script that writes it, so the simulation stays the record.
6. **Record it.** In this folder's `out/prove-out.csv` (to be started at the first run): program, machine, date,
   who, which steps, what was changed, and the measured features. A program counts as proven once it has made one
   good piece.

## Order on each machine (the cheapest test of each convention first)

**DM-1 and VF-4, 3-axis:** one bracket first ([`haas/O10931_MK-09c_A.nc`](haas/O10931_MK-09c_A.nc): small, one
vise, few tools) to prove the safe start, the tool numbers and G43; then the four-bracket setup
([`O10936`](haas/O10936_MK-09c_A4.nc), [`O10937`](haas/O10937_MK-09c_B4.nc), [`brackets4.py`](brackets4.py)), with
each of G54-G57 touched off and checked in Graphics; then [`O10506`](haas/O10506_MK-05_A10.nc) on
[FX-1](fixtures/) (ten discs: it proves the fixture plate and the M2 drill and countersink); then the window stack
MK-02a/b/c (seal faces: measure flatness); then the rest by state, as [`../break-plan.md`](../break-plan.md) orders
them.

**VF-4 with its rotary:** the lens collars ([`rotary/O31031`](rotary/O31031_MK-10c_C4.nc), O31041) first: they
index and drill only. Then the tubes on FX-2 ([`rotary/O31011`](rotary/O31011_MK-10a_R.nc), O31021), whose
slitting saw is the riskiest tool here: dry run the saw's passes with the arbor's collar in view, and slit a scrap
tube first. Then the box ([`box/`](box/)), after its MDF template (step 4).

**ST-25Y:** Graphics, then a dry run with a +50 mm Z work shift for each program; then the rods MK-06 (simple OD
work and the Y-axis lead notch), the window ring MK-02a (the seat's flatness and the window's fit), and the heater
plate MK-04 (its 3 x M2 and the Y-axis lead grooves: check the Y moves in single block). The port blocks MK-19b and
MK-21a are `later` pieces in [`../../budget-35k/`](../../budget-35k/).

## What isn't covered

- **No program has run.** Every result here is from the simulations and the makers' published figures, and the
  speeds and feeds are estimates.
- **The shop's own machines weren't read:** the VF-4's rotary model and its direction, the DM-1's changer, the
  ST-25Y's turret and live-tool limits. Check them at the first run.
- **The box's 304 speeds** ([`box_holes.py`](box_holes.py)) are estimates for cobalt drills and a coated carbide end
  mill; neither is in the shop's library yet.
