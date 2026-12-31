# The Wiegmann box on FT-1's frame: trimming the back feet and bolting it down (decision 8, option a)

**Answer (Dec 31, 2026): yes, option (a) works with the frame as drawn.** It holds under three conditions:

- Bolt the box down **before the scan head goes on**.
- **Shim any foot** that a 0.1 mm feeler goes under.
- Keep the two front feet whole, and hold them by screws through their tabs, outside the box.

Nothing in the frame changes, so **`L079` and `L082` can be ordered as they stand in the list on Mon Jan 4** (the frame as drawn, with audit 2's 25 mm longer gantry posts). `L082` still needs its own note: audit 1's M12 end tap on the back-right post.

**On a bench** (Sterling's follow-up): the screws and feet pass on every bench modeled, from the maple bench #409 drew to a thin laminate top, so the bench is chosen for the rest of the printer (measuring-sheet row W1). Don't lean your weight on the lid (section 5).

**The main risk is the real box.** Everything here uses the maker's STEP file and drawing. Before anyone cuts, measure what row B5 asks: the length, how the feet are welded, foot and floor thickness, and whether the box rocks (section 7).

- **Video (simulation, unlisted):** [youtu.be/tAtqrc3Xvzo](https://youtu.be/tAtqrc3Xvzo) (61 s). Scripts: [`feet_video.py`](feet_video.py). Stills: [`out/stills/`](out/stills/).
- **Work instruction (one page):** [`work-instruction.md`](work-instruction.md), printed as [`work-instruction.pdf`](work-instruction.pdf).

## How it was checked

| What | From |
|---|---|
| The box | The maker's STEP file for the Hubbell Wiegmann SSN4161208 (AutomationDirect's public download, `feet_geom.STEP_URL`, sha256 checked, not committed): 37 solids, 14 ga 304 walls (1.88 mm). The feet match the maker's drawing (`feet_geom.DRAWING_URL`): holes on 9.50 × 17.25 in., 1.25 in. from the side walls, 0.63 in. past the end walls. |
| The frame | FT-1 as drawn on this branch (`cad/ft_model.py`, 600 parts, cached by [`build_ft1.py`](build_ft1.py)). The back is the hinge side. |
| The tools | The sizes in `feet_geom.TOOLS`: a 12 in. hacksaw, an oscillating multitool, a 4-1/2 in. grinder, a band saw, a 1/2 in. end mill, a 6.6 mm drill in a 1/2 in. chuck, and 4 mm ball-end keys and drives. |
| Clashes and gaps | Exact OCC booleans and distances ([`feet_sim.py`](feet_sim.py), [`out/feet_sim.json`](out/feet_sim.json)). The tools are swept along their paths with fcl. |
| Tolerances | A Monte Carlo of 20,000 boxes (`feet_sim.py` F) |
| Loads, flatness, sealing | Brick-shell FE of the tub with exact compression-only contact on the rails, checked against CalculiX ([`feet_fea.py`](feet_fea.py), [`out/fea.md`](out/fea.md), [`out/fea.json`](out/fea.json)) |
| The lid's swing and key reach on FT-1 | [`feet_reach_lid.py`](feet_reach_lid.py), [`out/reach_lid.json`](out/reach_lid.json) |

## 1. The box as it comes

All four feet are the same part: 3.2 × 50.8 × 63.5 mm, half under the floor and half out past an end wall. Each has a closed Ø11.1 hole at its +Y end and an open slot at its −Y end, both 15.9 mm from the end wall.

- **Back feet:** they run into the 30-4302 corner brackets on the back posts. The overlap is 1,955 and 1,719 mm³, plus 90 mm³ into a bracket screw. They come within 2.4 mm of the bracket T-nuts and 2.6 mm of the posts. This reproduces audit 2's M-01.
- **Front feet:** they only sit on the front rail.

## 2. Trimming the two back tabs

The cut runs along the end wall's outer face, through the tab, at the foot's full 51 mm width. The box goes upside down, with the back up.

| Tool | Holding | Cutting edge to the box | Body to the box | Stub | Verdict |
|---|---|---|---|---|---|
| 1/2 in. end mill (the DM-1's T6 size), on the VF-4 in the box's own back-face setup (cut order row 7) | upside down on 1 in. parallels, lid shut | 0.85 mm (side 0.1 mm off the wall plane) | holder 24 mm | 0.1 mm | **Best.** The off-cut drops free. |
| 12 in. hacksaw, 24 TPI, then a file | upside down on a padded bench | 0.53 mm (blade 0.3 mm off) | frame and handle 8 mm | 0.3 mm, filed | **The hand backup.** Strokes of up to 63 mm each way keep the blade off the front tab. |
| Oscillating multitool, flush-cut blade | either | 0.65 mm | head 36 mm | 0.2 mm | Works, but slow in 304. |
| 4-1/2 in. grinder, 1 mm wheel | upside down | 1.0 mm | 19 mm | 1 mm | **No.** A 1.06° roll puts the wheel on the end wall. |
| 117 EB's band saw (14 in.) | — | — | needs 233 mm (upright) or 241 mm (upside down) under the guide; it has about 152 | — | **No.** |

**Heat and distortion:** the end mill and hacksaw are cold cuts, and a grinder is the only tool that would blue the corner.

**The weld:** if the foot is plug-welded through its inner hole, the cut doesn't touch the weld. A bead along the foot-to-end-wall corner would sit in the cut line. Up to 3 mm can stay, because the bracket gap allows it.

**Burrs:** deburr the stub and file it flush.

**After trimming:** each back foot clears its bracket by **4.2 mm** with a 0.1 mm stub (3.3 mm with a 1 mm stub). The posts are farther away.

The whole box on its trimmed feet, checked against every frame part, touches nothing but the rails it sits on. The 3.2 mm lift from the feet adds no new clash.

## 3. Drilling the four Ø6.6 holes

**From outside, box upside down.** From inside, the roof flange and its lip overhang the hole line by 13 to 16 mm (feet_sim D, and the video's section). A drill coming straight down from inside hits the flange.

**Clearance:** from outside, the drill press's or the VF-4's chuck clears the box by 63 mm.

**Where the holes go:**
- **Back two:** 19.05 mm in from the hinge wall and 19.05 mm in from each end wall, through pad and floor. That's 5.1 mm of steel, over the back rail's slot.
- **Front two:** 19.05 mm in from the front wall and 15.9 mm out past each end wall, through the tab and outside the box. Each is on the line of the tab's own hole, 12.7 mm nearer the front, over the front rail's slot.

**Metal left between holes:** each back hole leaves 4.2 mm to the foot's closed hole and 3.8 mm to its slot. Each front hole leaves 3.8 mm to the tab's own hole.

**The foot's second (inner) opening:** if it is a plug weld, its crown under the pad sits on the rail's edge, so grind it flush. The new hole is 4 mm from it, which is fine to drill.

**Exit burrs:** the back holes' exit burrs end up inside the box, on the face where the seals sit. Deburr them flush (work instruction step 6).

## 4. Bolting it down

| Screw | Stack | Thread in the 13117 T-nut | Tip to the slot's core | Clashes |
|---|---|---|---|---|
| Back two (inside) | M6 × 16 button head, DIN 125 washer, bonded M6 seal, floor 1.88, pad 3.18 | 5.5 mm | 1.3 mm clear | none (the seal and washer only touch their seats) |
| Front two (outside) | M6 × 12 button head, DIN 125 washer, tab 3.18 | 4.8 mm | 2.0 mm clear | none |

- **T-nuts:** 80/20 13117 drop-in T-nuts in the support rails' top slots. On the back rail they sit about 184 mm each side of the box's center, 22 mm from the bracket T-nuts. On the front rail they sit about 219 mm each side.
- **The screw can sit off the slot's center line** by up to 1.37 mm, and in no Monte Carlo box does it sit farther off.
- **Clearances:** apart from its own seats and the slot, nothing in the stack comes within 1 mm of the corner brackets, posts, clamps, hasp, collar studs or ports.
- **The deck:** MK-01 on the collar seats leaves the back screws reachable (it ends 5.6 mm short of the heads). Still, bolt the box down empty.
- **The front screws:** reached straight down from outside, with or without the scan head.
- **The back screws:** the roof flange hides the heads from straight above. A straight key can't reach them; a 4 mm ball-end key at 9° or more toward the box's middle does.
- **The lid limits when that key fits** (`feet_reach_lid.py`). On FT-1 the lid stops:
  - **at 76°** on the gantry's back braces, before the scan head is mounted;
  - **at about 42°** on the head itself with the lens off;
  - **at about 30°** on the f-theta lens with everything on (the bare lid; `cad/README.md` gives 24 to 26° once the window stack and camera port are on it).

What reaches the back screws at each lid stop:

| Lid open | 4 mm ball-end L-key | Ball-end screwdriver | 1/4 in. drive, ball-end bit |
|---|---|---|---|
| 76°, before the scan head goes on | 230 mm arm: 9° or more | 230 mm blade: 9° or more | 230 mm: 11° or more |
| about 42°, lens off | 160 mm arm: 11°; 230 mm: 13° | 230 mm blade: 21° | 21° or more |
| about 30°, everything on | **160 mm arm: 11° or more, turned by its short arm inside the box** | 230 mm blade: 27° (too steep) | 24° or more (too steep) |

A ball-end key holds to about 25° off axis. That gives two cases:

- **Before the scan head goes on:** easy, which is why the box should be bolted down then. The break plan mounts the scan head (S1 optics) before the box (S2), so that order has to swap.
- **With the head on:** an extra-long ball-end L-key, turned inside the box under the lid, still reaches. That's enough for taking the box off later.

The Saginaw plan's four inside screws had the same limit. Option (a) puts only two screws inside.

**Torque:** about **4 N·m** on all four screws. That gives about 3.3 kN of clamp at a nut factor of 0.2, inside the FE's 3 to 5 kN. We found no 80/20 rating for the 13117.

## 5. After it's bolted ([`out/fea.md`](out/fea.md))

The FE puts all four screws through the pads (audit 2's layout). Here the front two go through the tabs, which bend the floor less, so the FE's front numbers are an upper bound.

**Weight:** box and lid 10.9 kg, plus 10 kg of contents.
- The floor is out of flat by 76 µm.
- The deck's four collar seats drop 24 µm, all together.
- Tightening all four screws to 4 kN changes neither number. The tub's peak stress is 51 MPa, next to the washers.

**A person leaning on it**, at 3 or 5 kN of preload:

| Load | Screw tension change | Shear per screw | Pad lifts off |
|---|---|---|---|
| 500 N down on the lid's front edge | 5 N or less | 4 N | none |
| 300 N sideways at the rim | 5 N or less | 78 N | none |
| 200 N pushing the open lid back | 5 N or less | 57 N | none |

At 3.3 kN of clamp, friction holds about 660 N per screw, so the shear stays far below what friction carries.

One finding is about the box rather than the feet. Pushing the open lid backward puts 205 MPa into the flange under the hinge (a hand check gives 280 MPa), if the hinge's stop takes the moment. That's over the 140 MPa working limit, so don't lean on the open lid.

**On a bench** (Sterling's follow-up of Dec 30: bench 1 beside the robot arm enclosure with its wheels off, or bench 2 across from the atomizer in CB 154; neither measured yet). [`feet_bench.py`](feet_bench.py) → [`out/bench.md`](out/bench.md). A bench changes the check in two ways:

- **Its height** sets where hands land. The lid's top face is 441 mm above the bench top: 1.15 m off the floor on a 28 in. bench, 1.35 m on a 36 in. one, at or above elbow height. So people lean on their forearms (about 500 N) or push. The check takes 500 and 1,000 N down on the lid's front edge and 300 N on the rim at every height.
- **Its top bends under a lean,** and the frame's base rails, bolted to it, follow. The four support posts stop being coplanar, and the box is twisted with the frame.

| Bench (CalculiX: top as shells, legs and aprons as beams) | Front edge down under a 500 N lean, worst (mid-length; `bench.md` gives it in front of the posts) | Frame twist at the posts, worst | Sway, 250 N push |
|---|---|---|---|
| As modeled for #409: 1-3/4 in. maple on 14 ga legs and aprons, 36 in., anchored | 0.31 mm | 0.02 mm (0.07 mm leaning on the lid's corner) | 0.17 mm |
| The same at 30 in. (wheels off), standing on its feet | 0.30 mm | 0.02 mm (0.07) | 0.29 mm |
| 1-1/4 in. maple, 34 in. | 0.42 mm | 0.03 mm (0.13) | 0.44 mm |
| 1-1/8 in. laminate on board, no aprons, 30 in. | 7.4 mm | 0.65 mm (0.37) | 1.2 mm |

| In the box (FE, rails as beams, screws at 3 kN) | Screw tension change | A pad lifts | Seats out of plane | Stress away from the feet |
|---|---|---|---|---|
| Frame twisted 0.5 mm, lid closed | 75 N | no | 12 µm | 32 MPa |
| Frame twisted 1.0 mm, lid closed | 540 N | no | 20 µm | 59 MPa |
| 500 N on the lid's front edge, frame twisted 0.5 mm | 65 N | no | 16 µm | 115 MPa at the clamps |
| 1,000 N on the lid's front edge, frame twisted 0.5 mm | 170 N | no | 19 µm | 216 MPa at the clamps |

- **The screws and feet pass on every bench modeled,** even the thin laminate top: its worst twist, 0.65 mm, is under the 1 mm the box takes with no pad lifting. The seals stay seated: the wedge under their washers is 30 µm or less in every case, against 200 µm of squeeze.
- **The bench barely matters to the box:** a twist of 0.5 mm adds 13 MPa and 62 N of screw tension to a 500 N lean. So the bench is chosen for the rest of the printer (row W1): the frame's modes (#409 found the bench sets their ceiling, 33.7 Hz on the modeled one) and the opening for the piston drive.
- **Don't lean your weight on the lid.** 1,000 N on its front edge takes the lid and the clamps past the 140 MPa working limit in the model (174 to 216 MPa where the lid is tied at the clamps, which the model overstates). The feet and screws are fine. The lid also carries the window stack. A label on the lid is enough.

**The scan head frame** stands on the same support rails, just inside the support posts. Pushing it reaches the box only by bending the rails, about 0.03 mm for 500 N (a hand estimate). That is well inside what a foot takes (next point).

**A foot that sits high** before tightening is the one real load case, so **shim**. Pulling a high foot down puts almost all of the misfit into the box:

| Foot high by | Tub stress, away from the feet (lid open, 4 kN) | Deck seats out of plane | Does 4 kN close it? |
|---|---|---|---|
| 0.1 mm | 17 MPa | 20 µm | yes |
| 0.25 mm | 42 MPa | 50 µm | touches, not flat (flat takes 4.4 kN) |
| 0.5 mm | 83 MPa | 100 µm | touches, not flat (flat takes about 12 kN) |
| 1.0 mm | 165 MPa, over the 140 limit | 195 µm | touches, not flat |

- **With the lid closed** the box is about three times stiffer, and the stresses are higher.
- **Real rails** bend and take up much of a misfit: modeled as beams on their posts, the seats stay within 15 to 30 µm.
- **The limit:** keep each foot within 0.1 mm of the rails before the screws go in.
- **While a foot is still off the rail,** the screw's whole force bends the slot's lips through the T-nut. That is the other reason to shim.

**Sealing for the oxygen target:**
- **The two back holes** are the only new openings in the box. Each is closed by its bonded seal on the floor's inside face.
- **The face under each washer stays flat:** the wedge across a 14 mm washer is 2 µm or less up to a 0.25 mm misfit, against about 0.2 mm of squeeze in the seal's rubber (FE case 4). With the seals in, the holes don't count against the oxygen target.
- **A seal left out** leaks between the washer and the floor. The worst case, an open gap round the screw, passes about 5 L/min of argon at +5 mbar, a fifth of the 27 L/min purge. Step 10's soap check catches it.
- **The front holes** are outside the box.

## 6. Tolerances (20,000 boxes, `feet_sim.py` F)

The cases cover the maker's ±1.6 mm and feet off by up to 3 mm, the box's length, its place along the rails, and each bracket's place as assembled.

| Case | Bracket gap, 0.1st / 1st percentile / median | Under 0.5 mm | Metal from the new hole to the foot's own hole, 1st percentile | Under 1.5 mm |
|---|---|---|---|---|
| As drawn (±1.6), hacksaw and file, drill press | 1.41 / 1.65 / 3.2 mm | 0 | 2.25 mm | 0 |
| Feet off by up to 3 mm, hacksaw | 1.38 / 1.68 / 3.19 mm | 0 | 0.87 mm | 30% |
| Feet off by up to 3 mm, grinder stub left on, hand drill | 0.47 / 0.78 / 2.42 mm | 0.12% | 0.87 mm | 29% |
| Feet off by up to 3 mm, end mill and machine drilling | 1.61 / 1.85 / 3.35 mm | 0 | 0.87 mm | 30% |

- **No hole breaks into a foot's opening** in any of the 20,000 boxes.
- **The pad always bears at least 5.6 mm** outboard of the slot.
- **No screw misses its slot.**
- **A thin ligament** (under 1.5 mm, in 30% of boxes with feet 3 mm off) is cosmetic. The seal sits on the floor's inside face, which has no opening, and the washer bridges the pad. If row B5 finds a foot well off the drawing, there are better hole places along the rail: back +Y at Y = 193.5, back −Y at −180.4 to −193.5, front at ±209.7 (`F_best_hole_place`).

## 7. The few measurements that could change the answer (row B5)

| Measure | Expected | Changes the answer if |
|---|---|---|
| Length over the end walls | 406.4 mm | over 410 mm: the trimmed back feet come within 2 mm of the brackets |
| How the feet are fixed (plug weld in the inner hole, spot welds, a corner bead) | plug or spot welds | a bead along the foot-to-end-wall corner thicker than 3 mm; weld crowns under a pad (grind flush) |
| Foot thickness, floor thickness at the hole places | 3.2 mm, 1.9 mm | floor under 1.6 mm: with a 1 mm seal the M6 × 16 comes within 0.5 mm of the slot's core (use M6 × 14) |
| Rocking on a flat table, feeler under each foot | under 0.1 mm | over 0.1 mm: shim that foot at assembly (section 5) |
| Each foot's hole positions against the drawing | ±1.6 mm | over 3 mm: move that hole along the rail (section 6) |

## 8. If it hadn't worked: the alternatives

| Option | What changes | Cost | Time | Verdict |
|---|---|---|---|---|
| **(a), as here** | 2 back tabs off, 4 holes, 2 bonded seals; front screws through the tabs | under $20 of parts | about 1 h in the box's VF-4 setup, or 2 h by hand | **Works** |
| Trim all four feet | the front tabs come off too; all four screws inside, through the floor | the same | +30 min | Works, but worse: two more holes in the box, and this check found the front −Y screw's key path meets the argon feed's bulkhead union |
| Move the brackets | the back tabs overlap the brackets' legs by 27 mm along the rail. Clearing them moves each back post out 28 mm or more, past the rails' 580 mm ends, so the rails and cross-beams get longer | new lengths, new cut list | days of redesign, and the Jan 4 lengths change | No |
| (b): keep the feet, change eight lengths (support posts −3.2, back posts +3.2, side diagonals +2.3) | the box stays whole, held through its tabs outside | no price change | none for the 80/20 | **Doesn't work alone:** the back tabs still hit the corner brackets (audit 2), so it also needs the bracket change above |

## 9. What changes elsewhere

Recorded on Dec 31, once the Fable run was done ([`jan4-final/ops.csv`](../jan4-final/ops.csv), ops 406 to 451, with Sterling's other Dec 30 choices):

- **`L079`, `L082`:** BUY at the lengths in the list: the 30-3030 pieces as drawn, and the gantry posts each 25 mm longer than drawn, as audit 2 M-15 asked (the extra length is room for focus; the box is far below the posts' tops, and the lid's swing depends on where the lens sits, which focus sets, not the posts' length). `L082` still needs the back-right post's M12 end tap on the sheet (audit 1 C-42), tapped in 117 EB.
- **`L160`:** PICK, two M6 bonded seals (Dowty type, 18 mm outside at most). The listed part is a 1/4 in. washer.
- **Screws:** `L131` 26 to 24 (two M6 × 16, inside). The two front M6 × 12 come from `L215`'s packs of 100: an M6 × 16 there would bottom in the slot. `L101` already has the four washers.
- **Not changed:** the CAD's `ef_parts.box_mounting` still draws the older layout (four M6 × 12 inside, on 14.50 in.). Redraw it to this one when the frame CAD is next touched.
- **Break plan:** the box goes onto the frame and gets bolted down before the scan head and its plate are mounted.
- **Row B5 of the measuring sheet** gets the measurements in section 7.

## Files

| File | What |
|---|---|
| [`feet_geom.py`](feet_geom.py) | Shared geometry: the box, coordinates, the frame as drawn, the tools |
| [`feet_sim.py`](feet_sim.py) → [`out/feet_sim.json`](out/feet_sim.json) | Checks A to F: as received, trimmed, hardware, reach (lid at 100°, no frame), tools swept, tolerances. About 2 min. |
| [`feet_reach_lid.py`](feet_reach_lid.py) → [`out/reach_lid.json`](out/reach_lid.json) | The lid's limits on FT-1 and what reaches the back screws at each. About 10 min. |
| [`feet_fea.py`](feet_fea.py) → [`out/fea.md`](out/fea.md), [`out/fea.json`](out/fea.json), [`out/fea-pad-gap.png`](out/fea-pad-gap.png) | FE: weight, a high foot, leaning, seal seating. About 9 min, scratch in `/tmp/box-feet-fea`. |
| [`feet_bench.py`](feet_bench.py) → [`out/bench.md`](out/bench.md), [`out/bench.json`](out/bench.json) | The leaning check on a bench: the bench in CalculiX (four variants), and the box with the frame twisted and leaned on. About 9 min. |
| [`feet_video.py`](feet_video.py) → [`out/stills/`](out/stills/) | The video and its stills (`xvfb-run`); the video itself is on YouTube |
| [`work-instruction.md`](work-instruction.md), [`make_instruction.py`](make_instruction.py) → [`work-instruction.pdf`](work-instruction.pdf) | The one-page work instruction |
| [`build_ft1.py`](build_ft1.py) | Builds FT-1 into the BREP cache the others read |

Run them with `python3 -P -E <script>` from any directory. They fetch the STEP file into `/tmp/wieg-step/` if it's missing.
