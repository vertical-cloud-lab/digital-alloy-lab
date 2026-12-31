# MK-10c lens collar: shop folder

MK-10c holds the f-theta lens's lower end over the beam tube. It is a Ø136 x 43 mm 6061 collar. Its lens bore takes
the LINOS lens's knurled ring, and the spigot under its floor goes into the top end of the beam tube (MK-10a).

**Redrawn Dec 31 (PR 680), for a level head (Sterling, Dec 30).** Two things must happen before anything is cut:
Michael Keyes looks over this drawing and its setups, and the lens's ring is measured (Blank A, row F1).

![MK-10c drawing](MK-10c.png)

| File | What it is |
|---|---|
| [`MK-10c.pdf`](MK-10c.pdf) | The drawing: one letter page at 4:5, with Blank A marked in yellow and the lens and the tube's end in phantom. `MK-10c.png` is a picture of it |
| [`MK-10c.step`](MK-10c.step) | The finished piece, 445 g (444.5). Each toleranced size is drawn at the middle of its band. Until Blank A is filled in, the bore is drawn for the datasheet's Ø119.8 ring (Ø121.35). The set-screw holes are drawn at the tap drill's size (Ø3.3). The drawing governs |
| [`mk10c.py`](mk10c.py) | Makes both, plus [`checks.json`](checks.json) |
| [`asm_check.py`](asm_check.py), [`asm.json`](asm.json) | The collar checked in the machine's model: fits, the lid's swing, light paths, key access, the half-shells sliding off, and where the switches go |
| [`switch_figure.py`](switch_figure.py) | Draws [`img/switches_on_the_lid.png`](img/switches_on_the_lid.png) from the same model: where the switches go |
| [`cam10c.py`](cam10c.py) | Writes the three programs, the fixtures and the simulator's job |
| [`programs/`](programs/) | `A.nc` (O11041) and `B.nc` (O11042) for the DM-1, and `C.nc` (O31041) for the VF-4 and its rotary. They have new program numbers so they can't be confused with PR 504's |
| [`sim/`](sim/) | The simulation of all three setups: [`sim/out/sim.md`](sim/out/sim.md) is the report, and `sim/out/stills/` and the video show it |

## What changed from the Dec 9 drawing

| | Dec 9 (`fab/`, PR 504) | Now | Why |
|---|---|---|---|
| Set screws | 2 x M4 on the +x side, 25 mm either side of the axis, z 30 | **3 x M4 at 120°: 30°, 150° and 270°, z 32** | O-10: two screws on one side push the lens over, while three center it. The angles are where a straight 2 mm key reaches every screw on the machine (below) |
| Switch holes A | 2 x M3 at 12 mm pitch on +x | **None** | The D4NS needs M4 at about 22 mm (F-05, M-23), and the switches don't belong on this collar ([The switches](#the-switches)) |
| Bore through the floor and the spigot | Ø80 | **Ø76 ±0.2** | At Ø80 its +y edge reached r 60.0 from the lens axis, beyond the lens ring (r 59.9). A straight line could then pass up between ring and bore. At Ø76 the beam still has 11 mm to spare (it needs r 26.9) |
| Lens bore | Ø121.2 +0.3/0 | **Blank A + 1.40, +0.30/0**. Rough it no larger than Ø120.0 until Blank A is in | The ring hasn't been measured (row F1) |
| Stock | 1-3/4 in. plate, 140 x 140 | **L034**: 1-3/4 x 5-1/2 in. 6061-T6511 bar, sawn 6.0 in. | The bar is what the Jan 4 list buys |
| Setups | B gripped inside the lens bore on jaws that weren't drawn (P-15), and a 0.5 mm band on the OD was cut by neither setup (P-20) | A in the vise on its edges. B in soft jaws bored to the OD. C on the rotary, gripping the OD. Every jaw is drawn and simulated. **The OD is cut 1.0 mm into the other setup's band** | P-15, P-20 to P-22 |

The rest is as before: OD 136 ±0.2; 40.0 ±0.1 from datum A (the floor's underside) to the top; a 6.0 floor; the Ø87
−0.10/0 x 3.0 spigot 20.00 from the lens axis, toward +y; ISO 2768-m; bare 6061, not anodized (issue 451).

## Blank A

| | Measuring sheet row | What is measured | With | What it sets |
|---|---|---|---|---|
| **Blank A** | F1 | The LINOS lens's knurled ring, over the tops of the knurl, at three places. Use the largest | calipers (0.02) or a 100 to 125 mm micrometer | The lens bore: A + 1.40, +0.30/0. A reading outside 119.3 to 120.3 is a mistake or a different lens: stop |

Put the reading in `mk10c.py` (`BLANK_A`) and run `mk10c.py`, then `cam10c.py`. The drawing, the STEP and `A.nc`'s
finish bore are rewritten from it. **Measure F1 before setup A**, so the bore is finished in the same clamping as the
OD. While Blank A is open, `A.nc` roughs the bore to Ø120.0 and stops at an M00 that says so.

## Stock

- **L034**: 6061-T6511 extruded flat bar, 1-3/4 x 5-1/2 in., sawn 6.0 in. (Speedy Metals, about $63 on the Jan 4
  list). That is one blank. The OD has 1.85 mm a side across the bar and 8.2 mm a side along it. Setup A faces 0.75 off
  the top and setup B 0.70 off the bottom.
- There is no second blank. A spare would be another 6 in. on the same line (about $63). The bore is a clearance
  fit, 0.70 a side, so this page doesn't ask for one.

## Setups

Every work zero is on a surface that exists, and can be probed, before its setup's first cut. Run times are from the
simulation: A 32 min, B 18 min, C 1 min.

**A. Open end up: DM-1, 6 in. vise ([`A.nc`](programs/A.nc), O11041).**
- Hold: put the bar's two 1-3/4 in. mill-finished edges in the jaws, with the sawn ends along them. Stand it on
  1-3/8 in. parallels, so 9.5 mm of bar is in the jaws and the jaw tops are 5.8 above datum A. Tighten well. The bar
  stands 35 mm out of the jaws, so take light radial cuts: the program steps 9 mm sideways and 3 mm down.
- Zero: X0 Y0 at the bar's center, probed on its four sides above the jaws. **Z0 on the raw top**, the lowest of
  five probes (the middle and near the corners). The top face is cut at Z−0.75.
- Cut: T15 faces the top in two passes. T6 roughs round the OD and the bar's corners down to Z−31.75 (9.0 above A),
  which is **3.2 mm above the jaw tops**. T6 roughs the lens bore by helix and rings to Ø120.0, down to the floor at
  Z−34.75. T6 finishes the OD to Ø136.0 in one pass (31 mm, inside its 31.8 mm flutes). Once Blank A is in, it then
  finishes the bore in two passes: the top half, then full depth, because 34 mm is deeper than its flutes. T13 breaks
  the top edges 0.35 x 45°.
- Before unclamping: measure the OD (136.0 ±0.2), the bore at its top, middle and floor, and the bore's depth (34.0
  from the top). Once the part is out, the bore can't be picked up as truly again.

**Soft jaws for B (make them before B).** Fit a pair of 6 x 1-1/2 x 1-3/4 in. aluminum soft jaws. Clamp them on a
spacer with the vise open 120 mm (faces at y ±60). Bore a Ø136.0 +0.05/0 pocket on their parting line, 15.0 deep from
their tops. It meets each jaw on a 56° arc, and its floor is the ledge the part's top face sits on. Probe the ledge
before the part goes in: it is Z0 for B.

**B. Floor up: DM-1, the soft jaws ([`B.nc`](programs/B.nc), O11042).**
- Hold: flip the part over end to end about its y axis, so the spigot stays toward the back (+Y). Put its top face down
  on the ledge, with the finished OD in the pocket (part z 25 to 40), and clamp.
- Zero: **Z0 on the ledge** (probed empty, above), so datum A is cut at Z40.0, which gives 40.0 to the top face. X0 Y0
  on the pocket's center (probed empty), or on the part's OD between the jaws and Z31.
- Cut: T15 faces the raw bottom to the spigot's face (Z43.0). T6 roughs round the OD and the corners down to Z30 (part
  z 10.0). That overlaps A's OD by 1.0 mm, so no band is left, and it stays 15 mm above the jaw tops. T6 roughs round
  the spigot down to datum A (Z40.0), then the Ø76 bore through the spigot and the floor, from the middle outward to
  Z32. That goes 2 mm past the floor into the open lens bore, so the bull nose's corner leaves no lip and no slug drops
  (P-21). T6 finishes the OD band, the spigot (Ø86.95) and the Ø76 bore. T13 breaks the spigot's edge, the Ø76 bore's
  mouth and the OD's edge at A.
- Before unclamping: 40.0 ±0.1 (A to the top face, over the ledge), 6.0 ±0.1 (the floor, through the Ø76 bore), the
  spigot Ø87 −0.10/0 and its 3.0 height, and A flat within 0.05.

**C. The three set screws: VF-4, rotary ([`C.nc`](programs/C.nc), O31041).**
- Hold: a 6 in. three-jaw chuck on the rotary, with soft jaws bored Ø136 x 14 deep and a 3 mm step under datum A.
  The spigot faces the chuck. Put the jaws at 90°, 210° and 330° of the part, between the holes: lightly mark the 0°
  direction (+x) on the top face's edge in setup A, or index from the spigot, which is at 90°.
- Zero: X0 on the jaws' step (datum A), probed before the part goes in. Y0 and Z0 on the rotary's axis. The holes are
  at X32.0.
- Cut: index A60, A180 and A300, which bring C1 (30°), C3 (270°) and C2 (150°) to the top. At each one, T5 spot drills
  to Ø4.4, T16 drills Ø3.3 through the 7.4 mm wall (G83, 2 mm pecks), and T17 taps M4 x 0.7 through (G84).
- Before unclamping: run an M4 screw or plug gauge into each hole. Deburr inside the bore by hand: nothing may stand
  proud where the lens's ring goes in.
- If the rotary or a chuck isn't free: drill them on the DM-1 with the collar in a V-block, turned by hand to marks
  made in setup A. It's slower, and the angles only need ±1°.

### Tools

| Setup | Tool | Ø | Flute / reach | On the machine? |
|---|---|---|---|---|
| A, B | T19 work probe | | | DM-1, standing |
| A, B | T15 2 in. face mill | 50.8 | | DM-1, standing |
| A, B | T6 1/2 in. bull nose, R1.52, 3 flutes | 12.7 | 31.8 / 38.1 | DM-1, standing. The bore's floor corner takes its R1.52 (note 2 allows R1.6) |
| A, B | T13 1/4 in. 90° chamfer mill | 6.35 | | DM-1, standing |
| C | T5 1/4 in. 90° spot drill | 6.35 | | **Load on the VF-4** |
| C | T16 3.3 mm jobber drill (M4 tap drill) | 3.3 | 36 | **Load on the VF-4** |
| C | T17 M4 x 0.7 spiral-point tap, tapping collet | 4.0 | 13 | **Load on the VF-4** |

Speeds and feeds are in each program: T6 at 7,600 rpm and 1,500 mm/min on 3 mm levels. Each program's comments give
the hold, the zero and the checks.

## The simulation

[`sim/out/sim.md`](sim/out/sim.md) runs all three programs ([`../sim/gsim.py`](../sim/gsim.py)) on a 0.5 mm voxel
model of the L034 blank. It uses the DM-1's travels and table and the drawn vise, parallels and soft jaws for A and B,
and the VF-4 with the rotary, chuck and soft jaws for C. Every tool is modeled with its holder and the spindle nose.

- **Pass: no collisions, no rapids into stock, no A index with a tool in the way, and every axis inside its travel.**
- Closest approaches:
  - in A, the cutter is 3.2 mm over the vise jaws (as planned) and 12.7 mm from the parallels;
  - in B, the cutter is 15.0 mm from the soft jaws;
  - in C, the holder is 29 mm from the chuck, and the stock clears the drill by 11.6 mm while the part indexes;
  - the holders are at least 5.5 mm from the stock.
- The finished part matches the model, apart from what the model leaves out on purpose:
  - the 0.35 mm chamfers;
  - the tap's thread (Ø4.0, where the model has the drill's Ø3.3);
  - the bore's last 0.6 to 0.7 mm a side, which waits for Blank A.
- The finish passes touch the model's surface by up to half a voxel (0.25 mm), which is the grid's resolution.
- What the simulation takes on trust, so measure these:
  - the table heights, from Haas's figures;
  - the vise's height (5.5 in. to the jaw tops);
  - the rotary's center height (152.4 mm, P-16).

## The switches

**The old drawing's holes A were for the beam tube's interlock switch** (`S5-SHELL-SW` on the Jan 4 list: two
D4NS-4CF, one for each half-shell, on HOLD for decision 4). The lid's own switch (`L249`) is on the box's wall and has
nothing to do with this collar. They are left off MK-10c:

- Omron's drawing (in `cad/vendor/laser-optics/lo_parts.py`, `D4NS`) has the D4NS mounting on M4 through holes 22 mm
  apart, front to back through a 30 x 31 mm body. The collar's 7.4 mm wall has no flat that wide. ISO 14119 also asks
  for a switch on a fixed mount, and the collar is held only by nylon-tip set screws.
- How each half-shell carries its key depends on decision 4, which is still open.

**Where they go instead: on the lid, behind the tube.**

![The two switches on the lid behind the tube: from behind, from above, and from +x with the lid at 21 deg](img/switches_on_the_lid.png)

Both switches lie on the lid's top, 2.5 mm behind the window
flange (y 56 to 152, x ±6 to ±37, z 165 to 196). Each lies on its side, with its long axis along y, its head toward
the tube, and the key slot in the head's face looking out (+x for the +x half-shell's switch). They can stand back to
back on one 12 mm plate or angle along the lid's center line. Their own M4 through holes go into the plate, and the
plate is bolted through the lid's 1.9 mm steel with nuts inside. Each half-shell carries its D4DS-K1 key on a bracket
reaching back about 29 mm (in plan) from its outside, and pushes the key in along x as it slides home. Checked in
`asm_check.py`:
- Lid shut, neither switch touches anything, and each is 15 mm from its half-shell.
- Riding on the lid, they leave its swing as it is: free to 24.5° (21° needed), and the first thing to touch is the
  Wiegmann's hasp, against the collar.
- The half-shells still slide off: +x free for 80 mm, −x for 50 mm before the camera port ring (47.4 needed), then
  tip out.

**Rejected: beside the collar, hung from the head** (where the old holes put the switch). The −x switch meets the
layer camera's lens when the lid has swung 20.5°, and moving it 0 to 60 mm along y didn't help (19.5 to 20.5°).

This placement is a proposal for decision 4 and S5-SHELL-SW, not a drawn part. The bracket and the keys' brackets go
with MK-10a's redraw once decision 4 is made. Audit 5's F1 (stop time up to 515 ms, about 75 ms to reach in) favors
decision 4's option 2, a slow-release knob on each half-shell, over the toggle clamps.

## Checked in the machine's model

`asm_check.py` loads the FT-1 model (`cad/ft_model.py`, cached by `shop/box-feet/feet_geom.ft1_parts()`). It puts in
the Wiegmann box and lid from AutomationDirect's STEP, this collar, and MK-10a as bought (4 x 0.250 in., 108.7 mm
long, 1.0 mm under the collar's floor).

| Check | Result |
|---|---|
| Lens ring to the bore | 0.75 mm a side at the datasheet's ring; the set screws center it. The lens's bottom is 4.0 above the floor, which is how far the head can come down to focus (O-9) |
| Collar to the head / MK-09's flange plate | 18.6 / 28.2 mm |
| Spigot in the tube's 88.9 bore | 0.98 mm a side |
| The lid's swing | Free to 24.5°, 21° needed. At 21° the hasp is 17.6 mm from the collar and 27.8 mm from the lens |
| Light | 2.16 M straight lines from the beam's space (the tube's bore, the bed) to the joints' outer openings (the top and bottom joints, the seams, the collar's top). **None gets out**: every one meets an opaque part. That holds with a flat 0.5 mm strip over each seam on the +x half (flat, not formed to the tube, so the -x half slides out under it: [MK-10a](../mk-10a/README.md)), running the tube's full length and standing 3 mm past its top end at +y, where the 4 in. tube stands 2.8 mm beyond the collar's edge. **MK-10a's redraw must keep that strip** |
| Key access (set screws) | A straight 2 mm hex key with a Ø25 handle reaches all three: 19.2, 25.9 and 25.9 mm clear. Tipped 20° up, C2 and C3 are still clear. The first 120° pattern tried, 90°, 210° and 330°, left C3's key behind the front knee brace |
| The half-shells off | As above: +x 80 mm free, −x 50 mm (47.4 needed), then tip the top out. It rises 0.8 mm into the 1.0 mm gap |

**A fault in the machine's model, found here and not fixed in it:** `cad/ft_model.py` draws the LINOS lens 4.6 mm
too high. Commit 96b6842c moved `head_bot` to `lens_top` + 4.6 but left the lens at the head's bottom, so the lens
overlaps the objective plate. `ft_checks`' excuse for the "lens nose screwed into the head" contact hides it.
`levels()` has the right numbers (lens bottom 298.09), and audit 2's 4 mm focus travel uses them. `asm_check.py`
lowers the lens by 4.6 for its checks.

## For the look-over (Michael Keyes)

1. **Setup A's grip**: is 9.5 mm of a 44 mm bar in the jaws enough, with the OD roughed in 3 mm levels? The cutter
   passes 3.2 mm over the jaw tops. Taller parallels would give more grip but less room over the jaws.
2. **Setup B**: is the shop happy holding a Ø136 by its OD in vise soft jaws bored on their parting line (two 56°
   arcs, 15 deep)? Or would it rather use a chuck on the DM-1's table?
3. **Setup C**: does the VF-4's rotary have a 6 in. three-jaw chuck that takes soft jaws? Is there room in its
   carousel for T5, T16 and T17? Or would you do the holes in a V-block on the DM-1?
4. **The bore**: is it OK to finish it in two passes (half depth, then full) with T6, whose 31.8 mm flutes are shorter
   than the 34 mm bore?
5. Anything on the drawing that the shop reads differently.

## Older files (not this piece)

These are out of date. **Don't cut from them:**
- `flat/out/step-machined/MK-10c-OUTDATED.step` (renamed from `MK-10c.step`);
- the fab pack's programs `fab/gcode/MK-10c_A/B/C.ngc` and its setup sheet (they carry a DO NOT RUN header);
- PR 504's `haas/O11031_MK-10c_A.nc`, `O11032_MK-10c_B.nc` and `O11033_MK-10c_C.nc`, and `rotary/O31031_MK-10c_C4.nc`.

PR 504 is another PR's branch, so this PR can't mark them. `fab/drawings/MK-10c.pdf` is now a copy of this drawing.

`fab/parts.py`'s `mk10_collar("box")` still builds the Dec 9 piece, so the fab pack's records keep matching what made
them. Its docstring says so. MK-10d, the cube's collar (FT-1V, later), still has the old switch holes and two set
screws. Redraw it the same way when it comes up.
