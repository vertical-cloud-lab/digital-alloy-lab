# MK-10a beam tube, center section: shop folder

MK-10a encloses the laser's beam between the box's window and the lens. It is a 6061 tube 108.7 mm long that sits on
the window flange's spigot at its foot and takes MK-10c's spigot in its top end. It is slit lengthwise into two halves
that slide off sideways, so the window can be reached without moving the head.

**Redrawn Dec 31 (PR 680), for the tube the Jan 4 list buys: `L043`, 4 x 0.250 in., used as bought. Decision 4's
holes added Jan 1.** Two things must happen before the last cut, and the first before any cut:

- Michael Keyes looks over this drawing and its setups.
- Row B4 (the lid's height) and a focus test fix the length (Blank B).

Decision 4 is made (Sterling, Dec 31): option 2, a slow-release knob on each half ([`../mk-10e/`](../mk-10e/README.md)).
Its holes, two blind M4 per half for the knob's bracket, are drawn (note 7) and in setup R.

![MK-10a drawing](MK-10a.png)

| File | What it is |
|---|---|
| [`MK-10a.pdf`](MK-10a.pdf) | The drawing: one letter page at 1:2. Blank B (the length) is marked in yellow; decision 4's holes are note 7. `MK-10a.png` is a picture of it |
| [`MK-10a.step`](MK-10a.step) | The two finished halves (550 g) with decision 4's holes, and the two baffle strips, at the length for the expected lid height (108.7). The drawing governs |
| [`mk10a.py`](mk10a.py) | Makes both, plus [`checks.json`](checks.json). That includes the halves sliding past each other with the strips on |
| [`cam10a.py`](cam10a.py) | Writes the four programs, the fixtures and the simulator's jobs |
| [`programs/`](programs/) | For the ST-25Y: `L1A.nc` (O21043), `L1B.nc` (O21044) and `L2.nc` (O21045). For the VF-4: `R.nc` (O31042). New numbers, so they can't be confused with PR 504's |
| [`sim/`](sim/) | Setup R on the VF-4 in 3D, the holes and the seams ([`sim/out/sim.md`](sim/out/sim.md)), and the lathe runs in 2D ([`lathe_check.py`](lathe_check.py), [`sim/out/lathe.md`](sim/out/lathe.md)). Stills are in `sim/out/stills/` |
| [`make_video.py`](make_video.py) | Joins both into [`sim/out/MK-10a_machining_simulated_Dec_31.mp4`](sim/out/MK-10a_machining_simulated_Dec_31.mp4) ([on YouTube, unlisted](https://www.youtube.com/watch?v=QjfT5267GoE)). It shows Dec 31's setup R, the seams only: not re-rendered for the holes |
| [`../mk-10c/asm_check.py`](../mk-10c/asm_check.py) | MK-10c's check in the machine's model already uses this tube. It covers the fits, the lid, light paths and the halves sliding off |

## What changed from the Dec 15 drawing

| | Dec 15 (`fab/`, PR 504) | Now | Why |
|---|---|---|---|
| Tube | Ø95.25 x 3.18 wall (3-3/4 x 0.125 in.) | **Ø101.6 x 6.35 wall, as bought (`L043`)**. The OD and the bore are not machined | P-02: the list buys 4 x 0.250 in. See [Turn the tube down, or fit the collar?](#turn-the-tube-down-or-fit-the-collar) |
| Length | 108.9 ±0.2, cut at once | **Blank B = 108.7 - (B4 - 225.7), ±0.2.** The top end is left 2.0 long until row B4 and a focus test, then faced in L2 | O-9, row B4. 108.7 is what MK-10c's model finds between the window flange's face and 1.0 under the collar's floor |
| Holding the halves on the second seam | Nothing (P-03) | **Tabs.** Each seam stops 4 short of the foot and 6 short of the top end (outside), so the tube stays one piece through the second seam and L2. The four tabs are sawn through by hand last | P-03 |
| Seams | 0.8 kerf, "tube in a fixture" (not drawn) | 0.8 kerf from a 2-1/2 x 1/32 in. slitting saw. The tube is held in the rotary's chuck at A0, and both seams are cut without an index. Simulated | P-19: prove it on the second length first |
| Holes | 8 x M3 for toggle clamps | **2 x M4 per half, blind** (note 7), for the knob's bracket MK-10e. Spotted, drilled and tapped in setup R, before the seams ([below](#decision-4-the-holes)) | Decision 4, option 2 (Sterling, Dec 31). The clamps (`L105`) are dropped |
| Light baffle | A strip bonded inside one half (Dec 22 plan) | **Two flat 0.5 x 12 strips, outside**, on the +x half, one over each seam. The +y strip stands 3.0 past the top end | Inside, a strip can't pass the window flange's spigot. Outside and flat, no light gets out and the halves still slide apart. A strip formed to the tube locks them |
| Counterbore | Ø92.0 +0.1/0 x 3.5 +0.2/0 | The same | |

## Turn the tube down, or fit the collar?

Sterling asked which is simpler and stays light-tight: turning the 4 in. tube down to the old 3-3/4 in. size, or
changing the collar to fit the 4 in. tube.

- **Turning it down** to Ø95.25 means a 3.18 mm wall turned over 109 mm. That needs full-wrap jaws or a mandrel
  (P-02's concern). The saving is 280 g (550 g to 270 g). Tapped holes in a 3.18 wall go through into the bore (a
  light path), and the slit halves would be floppier.
- **Fitting the collar** needs no change at all. Both tubes have the same 88.9 mm bore, so MK-10c's Ø87.0 spigot fits
  either. MK-10c's Dec 31 redraw was checked with this 4 in. tube in place. The one new thing is that the tube stands
  2.8 mm beyond the collar's edge at +y, which leaves the 1.0 mm end gap open to the room there. The +y strip standing
  3 mm past the top end closes it. At the foot, the window flange's Ø91 x 3 spigot still goes into the Ø92
  counterbore.

**Chosen: the tube as bought.** It means no turning and no change to MK-10c. It is light-tight: none of 2.16 M
straight lines gets out (MK-10c's `asm_check.py`, rerun Dec 31 with the flat strips). It is also stiffer to slit. The
extra 280 g sits on the window flange, not on the head.

## Blank B (the length)

Measure row B4 on the measuring sheet: the lid's inner face above the box floor, all four clamps tight (225.7
expected). Then run a focus test. Put B4 in `mk10a.py` (`BLANK_B4`) and run `mk10a.py` and `cam10a.py`. That rewrites
the drawing, the STEP and `L2.nc`. The script refuses a B4 outside 223.7 to 229.7:

- below 223.7 the tube, left 110.7 long after L1B, would already be too short;
- above 229.7 the last facing cut, which takes 2.0 + (B4 - 225.7) off the top end, would take the top tabs' outside
  part (6.0 as slit).

Until then the drawing and the STEP show 108.7.

## Stock (the Jan 4 list)

**`L043` stays as it is.** Decision 4 changes three lines and adds the knob's parts, all on the Jan 4 list's PR
(PR 693); the knob's stock parts are in [`../mk-10e/`](../mk-10e/README.md).

| Line | What | Used here | Status |
|---|---|---|---|
| `L043` | Speedy Metals p-4630, 6061-T6 round tube 4 in. OD x 0.250 in. wall, 10 in. | Two 112.9 blanks and two saw cuts, about 229 of 254 mm. The second blank proves the slitting (P-19) | BUY, no change |
| `L248` | Omron D4DS-K1 keys, 3 | One for the lid's switch (`L249`), and one on each half's knob set (on its key slide, MK-10f) | BUY, no change |
| `S5-SHELL-SW` | Two D4NS-4CF, the halves' switches | Kept: both on MK-10e's switch fin (MK-10g), on the lid behind the tube | BUY (decision 4; from Sager, decision 1) |
| `S5-GUARDLOCK` | Two guard-locking switches | Only if the laser safety officer does not accept the knob | ONLY IF |
| `L105` | Two draw latches (toggle clamps) | Not used: this drawing has no clamp holes | DROP (decision 4) |
| `L098` | Thorlabs 353NDPK epoxy, 10 x 4 g | One packet for the two strips. The list buys it for the piston rods' lead plugs | BUY, no change (check the rods leave one packet) |
| not on the list | Two strips of 0.5 mm (0.020 in.) aluminum sheet, 12 x 112 | Shop scrap. Failing that, the 0.020 in. leaf of `M10-SHIMS` (stainless) works as well: it is opaque and doesn't burn | Ask the shop |
| not on the list | The slitting saw (2-1/2 x 1/32 in. HSS, 7/8 in. hole) and its arbor | Setup R | Ask the shop first. If its saw is another size, put it in `mk10a.py` (`SAW_D`) and rerun `cam10a.py` |
| not on the list | Soft jaws for the ST-25Y's 10 in. chuck and the rotary's 6 in. chuck | L1A, L1B, L2 and R | Shop consumables |
| not on the list | An M4 x 0.7 spiral flute bottoming tap (T18), a 1/4 in. spot drill and a 3.3 mm drill | Setup R's four blind holes | Ask the shop first (MK-10c's setup C uses the spot drill and the drill) |

## Setups

The order is S0, L1A, L1B, R, then row B4 and a focus test, then L2 and H. Program numbers are in brackets. Every
program starts with its hold and zero in comments. Each toolpath is the tool's center (the mill) or the insert's
imaginary tip (the lathe). The lathe chamfers are offset by hand for the nose radius, so no G41/G42 is needed.

**S0, the saw.** Saw `L043` into two 112.9 mm blanks, square within 0.5. Deburr. Mark the second blank "proof": it
goes through L1A, L1B and R first, and its seams are checked before the real blank is slit (P-19).

**Measure the bore on arrival,** at both ends: 88.9 is expected. Anything from 87.8 to 90.2 works, because the saw goes
0.85 past an 88.9 bore and the collar's spigot is Ø87.0. Outside that range, stop and ask.

**L1A, the foot (ST-25Y) [O21043].**
- **Hold:** soft jaws on the 10 in. chuck, bored Ø101.6 (+0.05/0) x 20 deep, with a step at r 47 behind the bore.
  The blank's back (sawn) end sits on the step, and 93 mm sticks out. Use a light grip: the wall is 6.35 mm.
- **Zero:** Z0 on the finished foot face, 1.1 mm in from the sawn end (touch off the sawn face, then shift -1.1).
- **Cuts:**
  - T0101 (CNMG 432, R0.8): face in two passes and chamfer the OD 0.5.
  - T0303 (Ø20 boring bar, Ø25 minimum bore, CCMT R0.4): the counterbore Ø92.05 x 3.6 in four passes, then a 0.5
    chamfer at its mouth.
- **Before unclamping:** the counterbore is Ø92.0 to 92.1 and 3.5 to 3.7 deep, and runs true to the bore within 0.1.

**L1B, the top end to 110.7 (ST-25Y) [O21044].**
- **Hold:** the same jaws, the foot face on the step (the counterbore toward the chuck).
- **Zero:** Z0 is 110.7 from the step.
- **Cuts:** face the sawn top end in two passes; chamfer the OD and the bore 0.5.
- **Measure:** the length is 110.7 ±0.1, and the ends are parallel within 0.1.

**R, the knob holes and the seams (VF-4 and its HRT210) [O31042].**
- **Hold:** the rotary as a horizontal chuck, its brake on for every cut. A indexes only for the holes (M11, move,
  M10): A-60 brings the +x half's pair (at 60° from +x toward +y) to the top, A-120 the -x half's (at 120°), and the
  seams are cut at A0. The 6 in. 3-jaw chuck has soft jaws bored Ø101.6 x 15 deep with a step at r 47. Bore them in
  place, clamped on a ring, as for MK-10c's setup C. Set the chuck so one jaw points straight up at A0. The foot goes
  in, on the step.
- **Zero:**
  - X0 is the foot face (probe the step).
  - Y0 and Z0 are on the A axis: indicate the tube's OD at the top and at both sides. The HRT210's 152.4 center
    height is not measured (P-16).
  - A Z0 error moves both seams the same way, so they stay in one plane, but the halves come out unequal. Hold
    Z0 within 0.1.
  - The holes' depths are from the A axis too, so an OD off its 101.6 doesn't move them: the drill's point stops
    at R45.81, 1.36 off an 88.9 bore and 0.71 off a 90.2 one (the largest this page accepts).
- **Tools:** T5, T16 and T18, their length offsets on the tip; T20, the slitting saw, its length offset on the saw's
  bottom face. Measure the saw's diameter: if it isn't 63.5, put it in `mk10a.py` and rerun `cam10a.py`, because
  the plunge depth depends on it.
- **Cuts,** flood coolant:
  1. The holes, each tool at A-60 (+x half: X35 and X55), then at A-120 (-x half: X35 and X59), all at Y0:
     T5 spots 90° to Ø4.2 (Z48.7, S3000 F300); T16 drills Ø3.3, pecking 1.5, the point to Z45.81 (4.0 of full
     diameter, S4000 F400); T18 taps M4 x 0.7 rigid to Z46.9 (S600 F420), 2.5 of full thread. Then A0, brake on.
  2. S500: the +y seam from WCS -Y: plunge at F40 until the rim is 0.85 past the bore, slit along X from X24.13 to
     X84.57 at F150, back out.
  3. Over the top to WCS +Y, then the -y seam the same way.
  4. Each seam is 0.8 wide and stops 4 short of the foot and 6 short of the top end outside. Inside, at the bore, it
     stops 16.8 and 18.8 short.
- **Before unclamping:** an M4 screw runs 2.5 into each hole by hand, and no hole shows in the bore. Check both seams
  go through (a 0.5 shim slides along each), and that all four tabs are whole. On the proof piece, saw the tabs (H)
  and check that the halves meet within 0.2 at the seams.

**Row B4 and a focus test,** then Blank B into `mk10a.py`, then run `mk10a.py` and `cam10a.py` ([Blank B](#blank-b-the-length)).

**L2, the last facing cut (ST-25Y) [O21045].**
- **Hold:** the L1B jaws, the foot on the step. Put the jaws between the seams: one on the +x half's middle and two
  on the -x half. Grip lightly; the tabs hold the halves.
- **Zero:** Z0 is Blank B from the step.
- **Cuts:** face to Blank B; chamfer the OD and the bore 0.5.
- **Measure:** the length is Blank B ±0.2 from the foot, square to the bore within 0.1.

**H, by hand.**
1. Saw the four tabs through down the kerf with a 32 tpi hacksaw. At the expected B4 each is 4 mm long outside and
   16.8 at the bore. The top two are shorter if B4 came in high.
2. File the seam faces flat and deburr. Scribe +x and -x on each half's foot.
3. Strips (drawing note 5, detail E): cut two flat strips of 0.5 mm aluminum, 12 wide. The -y strip runs from 0.2
   above the foot to the top end; the +y strip runs 3.0 past the top end. Don't form them to the tube.
4. Stand the halves together on the window flange's spigot, or on a Ø88.8 plug. Lay a strip of paper (about 0.1 mm)
   along the -x half under each strip's -x side. Epoxy each strip's +x side to the +x half (`L098`) and tape it while
   it cures, then pull the paper out.
5. Check: with the -x half in place, the +x half slides off along x, and the other way round.

### Tools

| Machine | Tool | For | Speed, feed |
|---|---|---|---|
| ST-25Y | T0101 CNMG 432 (R0.8), 80°, 1 in. holder | Facing, OD chamfers | G96 S180 (G50 S1500); 0.15 mm/rev rough, 0.08 finish |
| ST-25Y | T0303 Ø20 boring bar (Ø25 minimum bore), CCMT 21.51 (R0.4) | Counterbore, bore chamfers | G96 S180; 0.15 / 0.08 mm/rev |
| VF-4 | T5 1/4 in. 90° spot drill | The holes' spots, to Ø4.2 | S3000, F300 |
| VF-4 | T16 3.3 mm jobber drill | The M4 tap drill, blind, 1.5 pecks | S4000, F400 |
| VF-4 | T18 M4 x 0.7 spiral flute bottoming tap (1.5 to 2 thread chamfer), tapping collet | The blind M4 threads | S600, F420 (rigid, F = S x 0.7) |
| VF-4 | T20 slitting saw 2-1/2 x 1/32 in. HSS, 7/8 in. hole, on a 1 in. arbor (Ø38.1 flange, Ø32 nut) | The seams | S500 (100 m/min); F40 plunge, F150 slit; flood |

## The simulation

**Setup R, in 3D** (`../sim/gsim.py`). The model has the VF-4, the HRT210 and its faceplate, the 6 in. chuck, the
three soft jaws, the spot drill, drill and tap in their holders, and the saw on its arbor and holder, run on `R.nc`
itself. The result is a **PASS** (Jan 1, with the holes):

- no collisions, no rapids into stock, travels inside; all 7 A indexes clear (the nearest thing during a turn is
  the tube itself, 28.8 mm under the tool);
- the holes and the kerfs are cut to the drawing: 0.79 cm³ removed, 98.4% of the expected volume; material left
  0.01 mm at most;
- "gouges" 86.75 mm³, none deeper than a voxel: they are the tap's threads. The sim models the tap as a Ø4.0
  cylinder and the target's holes at their Ø3.3 tap drill (threads aren't modeled), so each tapped hole reads
  0.33 to 0.46 mm "too big". Nothing else removes target material beyond the grid's noise.

| Least clearance | mm |
|---|---|
| The saw to the jaws, and to the chuck | 13.3, 15.1 |
| The arbor's flange (Ø38.1) to the tube | 5.75 |
| The saw's holder to the tube | 9.4 |
| The spot drill's holder to the jaw that stands straight up at A-120 (beside hole X35) | 5.75 |
| The arbor's nut under the saw (not in gsim, computed by `cam10a.py`) to the tube, the jaws and the chuck | 8.55, 10.9, 31.1 |

**L1A, L1B and L2, in 2D** (`lathe_check.py`). The model is the half-section through the axis, the plane where a
turning insert cuts: the tube, the soft jaws and the chuck spinning, and the insert with its nose radius. The holder
and boring bar are drawn at their largest radius. The result is a **PASS** for all three:

- no collisions, no rapids into stock, no gouges;
- material left: 0.07 mm at most, in L1A, the R0.4 nose's fillet in the counterbore's corner (clear of the window
  flange's spigot).

The closest the tools come:

| Least clearance | L1A | L1B | L2 |
|---|---|---|---|
| The boring bar to the tube | 2.24 | 2.84 | 2.84 |
| The turning holder to the tube | 4.10 | 4.10 | 4.10 |
| Any tool to the jaws | 88.4 | 89.1 | 87.1 |

The video joins the three lathe runs and the slitting run, in the order of work.

## Decision 4: the holes

**Decided Dec 31 (Sterling, PR 294): option 2, the slow-release knob** ([`decisions.md`](../../audit-dec26/fixes/decisions.md)
row 4). The laser may take 515 ms to stop; with toggle clamps a hand would reach the beam about 75 ms after a switch
opened, so `L105` is dropped. The knob sets are drawn and checked in [`../mk-10e/`](../mk-10e/README.md). In short,
for each half:

1. A key slide (MK-10f) carries the half's D4DS-K1 key. It has to be pulled out before the knob can turn more
   than 1.45 turns, and pulling it opens the half's D4NS-4CF (forced open by 10 mm of the slide's travel).
2. The knob (MK-10k, a stock 10-32 thumb screw) then takes 17.7 more turns to undo: 3.5 s at 5 rev/s, a fast person
   (6.9 x the 515 ms stop, 3.4 x a stop twice as slow).
3. Only then can the half slide off.

What MK-10a gets from it is two blind M4 holes per half, for the knob's bracket (MK-10e), note 7:

| | +x half | -x half |
|---|---|---|
| Angle, from +x toward +y | 60° | 120° |
| From the foot | 35 and 55 (20 apart) | 35 and 59 (24 apart: a bracket fits only its own half) |
| Hole | spot 90° to Ø4.2; Ø3.3 x 4.0 of full diameter; M4 x 0.7, 2.5 of full thread; ±0.1 | the same |
| Wall left under the drill's point | 1.36 at an 88.9 bore, 0.71 at 90.2 | the same |

The holes never go through, so no light gets out by them. Each bracket's two M4 x 16 button heads reach 2.3 mm into
the wall, short of the full thread's 2.5. They are cut in setup R, before the seams, while the tube is still one
piece and true in the chuck.

## Checked in the machine's model

MK-10c's `asm_check.py` puts this tube, as bought and with the flat strips, between the window flange and the
redrawn collar, in the FT-1 model with the Wiegmann box and lid. The rerun of Dec 31 found:

| Check | Result |
|---|---|
| Ends | The foot sits on the window flange's face (z 178.37), round its Ø91 x 3 spigot, in the Ø92.0 counterbore: 0.50 to 0.55 a side. The top end is 1.0 under the collar's floor, round its Ø87.0 spigot: 0.95 to 1.0 a side in the 88.9 bore. Blank B keeps the 1.0 |
| Lid | Swings free to 24.5° (21° needed). Its first contact, at 25°, is the hasp against MK-10c |
| Light | None of 2.16 M straight lines from the bore and the bed gets out at the top joint, the foot, the seams or the collar's top |
| Halves off | Each slides straight off along x: +x has 80 mm free, -x has 50 (the camera port ring is at 52), and 47.4 clears the spigots. Then each tips out |
| Halves past each other | With the flat strips, 0.10 mm to spare. With strips formed to R50.8 they lock at the first 0.25 mm (0.31 mm interference): `checks.json` |
| The lid's switches | 14.6 and 15.5 mm from their halves; they meet nothing |
| With decision 4's knob sets ([`../mk-10e/checks.json`](../mk-10e/checks.json)) | Nothing meets the machine's model. The halves still slide off with their brackets on (+x 70 mm free, -x 50; 47.4 needed), and the lid is still free to 24.5° |

## For the look-over (Michael Keyes)

1. Is the slitting hold sound: the rotary at A0, 15 mm of soft jaw on the foot end, 96 mm out, a 1/32 in. saw at
   F150? Does the shop have a 2-1/2 x 1/32 in. slitting saw and an arbor?
2. Is 20 mm of grip with 93 mm out enough for L1A's facing and counterbore on a 4 in. x 0.250 tube?
3. L2 faces a slit tube held only by its tabs. Is a light grip with the jaws between the seams enough, or would you
   rather plug the foot end?
4. Would you saw the tabs by hand, or on the bandsaw?
5. Are flat strips epoxied on one half (`L098`) acceptable, or would you rivet them? Rivets would go through the wall,
   which needs a blind fastener instead.
6. Decision 4's holes: four blind M4 in the 6.35 wall, spotted, drilled and tapped at A-60 and A-120 in setup R,
   before the seams, with a bottoming tap to 3.9 deep. Is that how you would do them, or would you rather drill them
   by hand with the brackets as a jig?

## Older files (not this piece)

These are the superseded Dec 15 piece. They keep their names where other records point at them, and each is marked:

- `fab/drawings/MK-10a.pdf` is now a copy of this drawing;
- `fab/gcode/MK-10a_A.ngc` and `_B.ngc` start with DO NOT RUN;
- `fab/out/setup-sheets.md` and `fab/README.md` carry a warning;
- `flat/out/step-machined/MK-10a-OUTDATED.step` was renamed;
- `fab/out/xometry/step/MK-10a-unslit.step` and `fab/out/xometry/step/current/MK-10a.step` have an `OUTDATED.md`
  beside them;
- `fab/parts.py`'s `mk10_tube` docstring is marked.

PR 504's `O31011` (the rotary) and `O21011`/`O21012` (the ST-25Y) are on another PR's branch, so they are not marked
here. They are superseded by the four programs above. MK-10b (the cube's short tube, FT-1V) is not redrawn.
