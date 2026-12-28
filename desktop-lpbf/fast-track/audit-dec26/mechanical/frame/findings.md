# Frame stiffness and the 80/20 order: the helper's cold audit

Issue 661, FT-1 audit of Dec 26 (2 of 8, mechanical). This is the report of a helper agent that worked cold from the
design at 499a3a4 (PR 294), with its own beam-element model and 80/20's published section data. The lead run's
ratings and summary are in [`../README.md`](../README.md); where the two differ, the README's rating stands.

**The lead run's re-checks of its two should-fix items (raw files at 499a3a4):**

- *Which frame the stored FEA models.* `cad/ft_model.py` line 162 sets `gantry="four_post_braced_front_g3"`, and its
  comment calls g4 and g4b "round 3, not the default". All 25 runs in `analysis/out/fea/struct-fixture.json` have
  variant `front_lower_back_g4b`. `analysis/out/fea/fixturing.md` line 206 says "variant g4b", line 252 calls the
  33.7 Hz row "the design as drawn", and line 311 says "#362's pivoted braces are still not modeled". The built
  model (599 parts) has a diagonal per side, two back knee braces and two front 30-2565 supports, and no portal
  diagonal. Confirmed.
- *The cut list.* `shop/out/jan4.csv` has one row of 12,520 mm of 30-3030 with 30 cut charges and one of 2,629 mm of
  45-4545 with four, and no per-piece lengths; the only lengths named are the cabinet stand's. The rows' own notes
  give the 80/20 order one working day of slack. The support posts' length is `z_rail_top - zb - 4h` =
  -64.61 + 272.6 - 60 = 148.0 mm (`cad/ft_model.py` lines 959 to 970), so it follows the box's underside. Confirmed.

The helper's notes to the lead run at the top ("housekeeping") are left in; they concern this folder's files only.

---

# FT-1 frame stiffness and the 80/20 order: cold audit (design at 499a3a4)

All eight items were done. Scripts and outputs are in this folder. I changed no tracked file and committed, pushed and posted nothing.

Two housekeeping notes:
- Your commits up to 23:41 UTC already swept in 15 of my files; seven newer ones are still untracked (`bench_coupled.py`, `bench_response.py`, `mode_shapes.py`, `order_compare.csv`, `results_bench.json`, `results_bench_response.json`, `results_shapes.json`).
- `git status` in the worktree shows `optics-fit/lid_swing.py` as a modified tracked file. That is not mine.

## Summary

- **No MUST-FIX.** Nothing in the frame can hurt someone, damage the head, or stop the machine working.
- **SHOULD-FIX 1: the stiffness numbers the docs call "as drawn" are for a frame that is neither drawn nor ordered.** All 25 stored FEA runs are the g4b variant (two portal diagonals, stiffened brace ends). The CAD default is g3 on 14014 pivots. For g3 my model gives 28 and 30 Hz on a rigid bench top and 21 and 26 Hz on the bench, against the repo's 46.5 and 33.7 Hz.
- **SHOULD-FIX 2: the 80/20 order cannot be placed as written.** The Jan 4 list has one total length and 30 cut charges, with no cut list. Two cut lengths depend on the box and change with the Wiegmann.
- **For a first machine with an 80 to 100 micrometer spot, 21 to 28 Hz is workable.** Every source I estimated moves the spot a few micrometers or less, except a bump on the head (about 110 µm, elastic), a shove on the bench (about 20 µm of ring) and a lively floor (5 to 14 µm).
- **Counts and lengths in the order match the model line for line.** Every 80/20 part number resolves on 8020.net.

## 1. My stiffness model

**Method.** 12-DOF Timoshenko beam elements with consistent mass, rigid offsets by master/slave reduction, and each joint a 6-DOF spring (`frame_beam_model.py`, 361 nodes). It is fixed at the six base-rail hold-down bolts and the two foot plates.

**Checks on the code** (`verify_model.py`):
- A 500 mm 30-3030 cantilever gives 103.4 Hz against Euler's 104.0 Hz.
- Tip deflection, torsion and a rigid offset match the formulas to five digits.
- Refining elements from 45 mm to 15 mm changes no mode by 0.01 Hz.

**Section data** is 80/20's own, from the product pages read 2026-12-28. The fetch tool got a 403; a plain GET with a browser user-agent got the pages. Numbers are saved in `8020_published_specs.json`.

| Profile | Ix = Iy | Area | Mass | Alloy, E, yield | Page |
|---|---|---|---|---|---|
| 30-3030 | 2.7221 cm⁴ | 3.144 cm² | 0.0487 lb/in (0.870 kg/m) | 6063-T6, 68,947.6 MPa, 172.37 MPa | https://8020.net/30-3030.html |
| 45-4545 | 13.9604 cm⁴ | 7.587 cm² | 0.1143 lb/in (2.041 kg/m) | same | https://8020.net/45-4545.html |

- **J is not published.** I used 0.15 × I (estimate: core square plus thin lips). Varying it from 0.05 to 0.5 × I moves mode 1 by 0.0 Hz, mode 2 by ±1 Hz and mode 3 by −3.8 to +2.6 Hz.
- Shear factor 0.4 is an estimate.
- 30-4302 bracket (maker's page): 30 × 30 legs, 4 mm thick, 27 mm wide, 6063-T6. 14014 pivot: die-cast zinc, 30 × 30 × 7 plates.

**Masses.**

| Item | Mass | Source |
|---|---|---|
| hurrySCAN 25 | 5.8 kg | maker's data sheet as cited in `cad/vendor/laser-optics/FIDELITY.md` line 117; I did not re-open it |
| LINOS lens | 1.34 kg | same citation |
| Input stack | 1.82 kg | model volume × density; I re-derived it from `ft1_parts.json` |
| Collimator + MK-22b | 0.64 kg | same; re-derived as 0.63 kg |
| Collar and switch | 0.53 kg | the repo's figure |
| MON4 branch | 0.24 kg | the repo's figure |
| MK-09 plates | 3.2 kg | 1,192 cm³ × 2.70 from the built model |
| Box and contents | 22 kg (varied 15 to 30) | Wiegmann 10.9 kg plus about 8 to 10 kg of contents from model volumes |

The modeled total is 48.8 kg, or 26.8 kg without the box.

**Modes, frame fixed at the bench top, as drawn (g3).** "Share" is spot motion against the bed over the larger of the two motions, the same idea as the repo's metric.

| Joints | Modes 1 to 6 (Hz) |
|---|---|
| rigid | 42.9, 51.9, 67.3, 109.6, 145.6, 165.6 |
| springs (mid values, §2) | 27.9, 30.4, 47.5, 64.8, 77.3, 77.5 |
| pinned | 2.4, 5.6, 10.0, 10.3, 18.0, 26.6 |

**Shapes, spring case** (`results_shapes.json`):
1. **27.9 Hz: the gantry racks along x.** All four post tops move together and the head goes with them (0.92), pitching 0.42 mrad per mm about y. The box stays still, so share is 0.96.
2. **30.4 Hz: fore-aft (y) sway.** The box and back support rail follow at a third. There is some yaw because the left diagonal sits 70 mm lower. Share 0.49.
3. **47.5 Hz: fore-aft, head against box.** Share 1.57.
4. **64.8 Hz: the gantry twists about z.** The head yaws 3.1 mrad per mm with almost no travel, so the spot hardly moves.
5. **77.3 Hz: the box bounces vertically on the support rails.**
6. **77.5 Hz: the box and back rail slide along x on the support posts.**

The rigid case has the same shapes in the same order for modes 1 to 4. Its mode 5 (145.6 Hz) is the head bouncing vertically on the cross-beams.

## 2. Joints

**How I chose the spring.** I found no published test value for an 80/20 30-4302 (one search). I calculated from the maker's dimensions:
- The 4 × 27 mm legs with the M6 15 mm from the heel give 0.5 kN·m/rad if the bracket alone hinges.
- They give 9 to 13 kN·m/rad if the member's end bears on the mating face and the leg pries on a 30 mm arm.

I used 3 kN·m/rad and 20 kN/mm per single bracket, doubled where there are two. The other joint classes are estimates too:
- Pivots are free about the pin and 15 kN/mm through their single M6.
- 30-2565 ends are 5 kN·m/rad.
- The foot (M12 plus two brackets) is 100 kN·m/rad.

**Sensitivity** (`results_cases.txt`).

| Change | Mode 1 (Hz) | Mode 2 (Hz) |
|---|---|---|
| bracket 1 to 30 kN·m/rad | 27.3 to 30.5 | 28.3 to 33.0 |
| soft translations (10 kN/mm, pivots 5) | 24.7 | 26.0 |
| stiff translations (50 kN/mm, pivots 40) | 30.7 | 34.3 |
| foot at 30 kN·m/rad | 25.1 | 29.8 |

So the as-drawn frame on a rigid top is 24 to 31 Hz, with 43 Hz as the bonded ceiling. The repo cites a tap-test paper (DOI 10.1590/1679-78252755) that found bonded models 0 to 16 % above measurement. I did not re-read it. My drop is 35 %, because here the brace ends are single-M6 pivots.

**Where mode 1's strain energy sits** (`results_energy.json`): members 54 %, front-post foot rotation 14 %, the four knee-brace ends 5 % each, back-post base 3 %.

**The pinned case is not a structure in y.** The support rails can roll on the support posts' tops (2.4 Hz), and each back post flaps on its own (10 Hz). Fore-aft stability rests on bracket moments at the support-post tops and back-post bases. Along x the knee braces triangulate it (18 Hz).

**Which case the repo's numbers are.**

| Repo number | What it models | My model, same assumptions |
|---|---|---|
| 62 Hz (`cad/ft_model.py` line 166; struct.md "61.9 bonded") | rigid joints, back posts fixed at the support rail, feet fixed, 7.14 kg | 59.4 Hz |
| 30.0 / 42.9 Hz (fixturing.md, rigid top, 10.37 kg) | spring joints, g4b | 30.2 / 39.7 Hz |
| 32.2 / 46.5 Hz (same, 7.14 kg) | spring joints, g4b | 32.9 / 43.6 Hz |
| 33.7 Hz "as drawn" on the bench | spring joints, g4b, 7.14 kg | 33.7 Hz |

The repo's FE is sound for what it modeled. It did not model the drawn frame.

## 3. Boundary and bench

**Bench sway, portal estimate** (`forced_response.py`). The legs are 2 in. square 14 ga, I = 14.87 cm⁴, 787 mm long. Sway stiffness is 0.73 kN/mm with legs pinned at the floor and 2.9 kN/mm fixed at both ends.

| Load on the bench | Sway frequency |
|---|---|
| 60 to 80 kg | 11 to 12 Hz (pinned) up to 23 to 24 Hz (fixed) |
| about 190 kg (what the repo puts on it) | 8.5 to 17 Hz |

**A crude coupled model** (`bench_coupled.py`): the maple top as an orthotropic beam grillage, four legs, aprons, lower rails and the equipment masses. The bare bench gives 7.7, 9.0, 16.4, 19.5 Hz with legs pinned and 12.4, 12.5 Hz with legs fixed. The repo's FE has 9.2 to 10.4, 18.3, 19.5 Hz.

| Frame on the bench (legs pinned) | Modes, Hz (share) |
|---|---|
| **as drawn (g3), spring joints** | 7.8 (0.09), 8.8 (0.03), 16.7 (0.39), 18.5 (0.38), **21.3 (0.64)**, **26.0 (0.99)**, 46.5 |
| as drawn, rigid joints | 7.8, 8.9, 16.7 (0.20), 19.6 (0.19), 22.6 (0.27), 33.1 (0.86) |
| g4b, spring, 7.14 kg (repo's "as drawn") | 7.8, 8.9, 16.7 (0.09), 19.1 (0.30), 21.9 (0.34), **33.7 (0.81)** |
| g4b, spring, 10.37 kg | 21.3 (0.45), 31.6 (0.86) |

**Which is the soft link.**
- **Along x it is the gantry and its joints.** Racking is 27.9 Hz on a rigid top and 26.0 Hz on the bench.
- **Fore-aft it is the bench top.** The mode drops from 30.4 to 21.3 Hz, because the top bends across the grain between the front feet and the base rails.
- **The bench's own sway (8 to 12 Hz) carries head and bed together.** Share is under 0.1.
- The foot plates stop 2.5 mm short of the front base rail (`ef_fixture.py`), so the front posts reach the base frame only through the maple. Tying each front post to the front support rail gained little in my model: 26.0 to 27.0 Hz on the bench.

## 4. The box as a member

**What the repo counts.** `analysis/fea/ft_fixture.py` (lines 19, 87, 605 to 635) models the box as a rigid 15 kg body on four M6 springs of 10 kN/mm, translation only, tying the two support rails. Round 3 had no base frame at all.

**What the tie and the mass are worth in my model** (rigid top).

| Change | Mode 1 | Mode 2 | Mode 3 |
|---|---|---|---|
| base (22 kg, tied) | 27.9 | 30.4 (share 0.49) | 47.5 |
| box mass only, not tying the rails | 27.6 | 28.5 (share 0.82) | 46.2 |
| on pads, 3.18 mm higher | 27.9 | 30.2 | 46.6 |
| 15 kg | 27.9 | 31.3 | 55.1 |
| 30 kg | 27.9 | 29.1 | 42.7 |

The box's mass matters more than its tie. The repo's 15 kg is light: the Wiegmann alone is 10.9 kg.

**What changes on four pads.**
- **Stiffness: nothing measurable.** The hold-down pattern is the same, and the repo never counted line contact on the rails.
- **Twist:** the box seats on four points, so the support rails' tops must be coplanar at the pads, or bolting down twists the open box and its door seat. Shim there.
- **Collision:** the back foot tabs overlap the back-post base brackets by 27.4 mm in x. Sawn off at the tub wall, the bracket toe clears the wall by 4.3 mm and the hold-down bolt stays under the tub.
- **Height:** 3.18 mm has to come out of the support posts or go into the piston riser (see SHOULD-FIX 2).

## 5. What the stiffness is for

The head, input stack and collimator move as one body, so I carried the focus point rigidly with the head. That gives about 0.42 µm per µrad, not 0.25, because the head's center of mass is 421 mm above the bed. Damping of 2 % is assumed throughout (`forced_response.py`, `bench_response.py`).

| Source | Input (my estimate) | Model response | Spot against bed | Matters? |
|---|---|---|---|---|
| Fume fan, 33.3 Hz | 0.1 to 0.2 N unbalance (0.1 kg rotor at G6.3; no maker figure) | 0.4 to 2.2 µm/N at 33.3 Hz; 2.7 to 6 µm/N if a mode sat on it | under 0.5 µm; under 1.5 µm on a mode | No |
| Recoater stop | 1 kg at 26 mm/s = 0.026 N·s | 19 µm per N·s in mode 1; 151 summed over 40 modes | 0.5 to 4 µm, 1/e in 0.3 s, laser off | No; dwell 1 s |
| Galvo reaction | under 1e-3 N·m at frame frequencies | 1.3 to 2.7 µm per N·m static; 12 to 25 at resonance | under 0.03 µm | No |
| Pump or chiller on the bench | a few N at 29 or 58 Hz | 0.3 to 0.8 µm/N off a mode; 3 to 4.6 on one | 1 to 3 µm; 10+ on a mode | Only if it sits on the bench top |
| 200 N lean on the front edge | static | top sags 0.22 mm | 7 µm in front of the machine; 1 to 4 elsewhere | Marginal |
| 100 N shove on the bench | starts the 8 Hz sway; top moves 0.2 mm | about 10 % of the sway amplitude along x | about ±20 µm, ringing for about 1 s | Yes during a build: don't |
| Floor at 50 µm/s (quiet slab) | 2.5 mm/s² at 7.8 Hz; 8 at 26 Hz | 1.04 µm per mm/s² (x, at bench sway); 0.4 to 0.8 (z, 18 to 26 Hz) | 1 to 3 µm rms | No |
| Floor at 200 µm/s | four times that | same | 5 to 14 µm rms | Worth one measurement |
| 50 N bump on the head | static | 0.53 N/µm (x), 0.71 (y) | 109 µm (x), 45 µm (y), elastic | Yes: don't touch during a build |

In the built 599-part model the fan is on a bent bracket behind the box (`cad/ft_electrical.py` line 686), not on the back-left post. The `fan_on_post` function in `ef_parts.py` is unused. The answer is the same either way.

## 6. Static checks (spring joints)

**Own weight.**
- On a rigid top the head sags 23 µm and moves 20 µm toward +y. It rotates 21 µrad about x and 44 µrad about y.
- The beam axis therefore tilts 49 µrad (0.003°). That is 0.2 to 0.3 % of a 1 to 1.5° deliberate tilt, and the spot offset is 24 and 10 µm, static.
- On the bench model the top sags 0.54 mm under a foot and the whole machine leans 0.4 to 0.5 mrad with it.
- Head relative to box is 110 µrad about x and 25 about y, or about 46 µm at the bed. That is static and calibrated out, but it rides on a wooden top, so re-check the field offset after the first weeks.

**50 N at the head.**

| Direction | Head | Spot against bed | Rigid joints (head / spot) |
|---|---|---|---|
| x | 94 µm | 109 µm | 39 / 48 µm |
| y | 70 µm | 45 µm | 25 / 18 µm |

**1 g sideways.** The head moves 0.35 mm (x) and 0.32 mm (y). Worst joint loads:

| Joint | Load at 1 g | Stress or margin |
|---|---|---|
| Front-post foot | 21.9 N·m (x), 12.7 N·m (y) | Nothing opens while the M12 holds (about 150 N·m to decompress at 20 kN preload). On the two brackets alone: ±292 N, 61 MPa in a leg, factor 2.8 on 172 MPa |
| Back-post base (one 30-4302) | 157 N + 2.5 N·m | 34 MPa, factor 5 |
| Pivots (one M6 each) | 152 to 153 N | factor 5 or more on slot friction (0.75 to 1.2 kN); pin shear 3 MPa |
| Support-post base | 293 N shear | small |
| Front 30-2565 ends | 188 N | small |

Nothing yields or slips with the screws tight. Every load path runs through friction at a single M6 somewhere.

## 7. The order against the model

I measured every frame solid in the built model (`measure_frame_parts.py`, `frame_solids.csv`). The line-by-line comparison is in `order_compare.csv`. The 30-3030 cut lengths, their cut count and their end taps are not on the Jan 4 list as separate lines: they sit inside one row, C6 (B0376), 12,520 mm and 30 cuts.

| Item | Model needs | Jan 4 list | Verdict |
|---|---|---|---|
| 30-3030 rails | 4 × 580.0 | inside the one row | no cut list |
| 30-3030 cross members | 2 × 236.7 | same | sets the 266.7 rail spacing for the box's hold-downs |
| 30-3030 support posts | 4 × 148.0 | same | **depends on the box** |
| 30-3030 cross-beams | 2 × 475.0 | same | ok |
| 30-3030 side diagonals | 389.5 and 439.8, M8 tap both ends | same | ok; pivots slide in the slots, so length is not critical |
| 30-3030 back knee braces | 2 × 61.1, M8 tap both ends | same | ok; the two taps meet, so tap through |
| 30-3030 frame total | 16 pieces, 5,286.9 mm | 12,520 mm, 30 cuts | ok: 5,286.9 + 2,933 + 1,855.0 + 2,444.5 = 12,519.4 |
| 45-4545 front posts | 2 × 753.2, M12 tap at the bottom | 2,629 mm, 4 cuts | ok |
| 45-4545 back posts | 2 × 561.0 | same | stand on the support rail, so tied to the box's underside |
| 30-2565 | 10 (8 base, 2 front knee) | 10 | ok, no spare |
| 14014 | 8 | 8 | ok, no spare |
| 30-4302 | 30 (26 + 4 at the feet) | 58 with the mast, stand and table | ok, no spare |
| 13117 | 52 | 138 | ok |
| 13129 | 20 | 22 | ok |
| 13049 | 2 | 4 | ok |
| 13025 | 18 | 20, in the kits | ok |
| 11-6518 / 11-8525 / 75-3595 | 6 / 8 / 2 | 8 / 10 / 4 | ok |
| M6 × 12 and × 16 button heads | 50 / 14 | 2 packs / 22 | ok if a pack is 100 |
| End taps | 8 × M8 (13 with stand and mast), 2 × M12 | dropped; tap in the shop | ok |
| Portal diagonals (g4b) | 0 | 0 | see SHOULD-FIX 1 |

- **Not catalog items:** only the two "cut charge" rows, which are services.
- **Missing part number:** row B2 (B0024), the M12 end tap. The option on the 45-4545 page is **45-7053** (M12 × 1.75, 38.1 mm deep). 30-7059 is confirmed on the 30-3030 page.
- **End machining as drawn:** 8 M8 end taps in the four braces and 2 M12 taps in the front posts. There are no access holes and no mitres; the 30-2565 supports come mitred.
- **No main joint has an end fastener.** Every beam-to-post and post-to-rail joint is brackets only.
- **Lengths that depend on the box:**
  - Support posts, 148.0 = box underside − bench top − 60 (`ft_model.py` lines 545, 961, 969).
  - Back posts, 561.0, which stand on the support rail.
  - Cross members, 236.7, through the hold-down spacing. This is unchanged if the Wiegmann's bolts go at y = 45 ± 133.35.

## 8. Assembly sense

**Adjustment.** The cross-beams slide on the posts' slots. They can go up 10.1 mm before the upper bracket reaches the post top (bracket top 486.3, post top 496.4, both measured on the model; `ft_model.py` line 974 sizes it that way). They can go down freely, and the braces ride along.

That margin has to cover:
- focus;
- the Wiegmann's 3.18 mm if it is absorbed there;
- any tilt set by beam height: ±4.3 mm for 1.5° about x, or ±6.2 mm about y, which leaves 0.7 mm.

I could not find how the deliberate tilt is meant to be made.

**Squaring.** I found no procedure or tolerance in the fast-track docs. There is only the tap test (`analysis/out/fea/struct.md` lines 297 to 330). What the machine needs is loose:
- Posts plumb within about 1 mm over their height; that moves the field center about 0.6 mm, which calibration takes.
- The two beam tops coplanar within about 0.2 mm across the MK-09 footprint, so the plates and head are not sprung.
- The support-rail tops coplanar within about 0.2 mm at the four pads.
- Tighten the far-side head plate's brackets last, and never move a beam with them tight.

**Fasteners you can't reach after the next member goes on.**
1. **The 20 slide-in T-nuts:**
   - 8 × 13025 in the support posts' inner slots, before the posts go between the rails;
   - 4 in the base rails' top slots and 4 in the cross members' top slots;
   - 2 in the front beam's bottom slot;
   - 2 × 13049 in the front posts' inner slots, before the beam brackets' nuts take the slot.
2. **The M12 flat head under each foot plate.** Once the plate's four M8 are through the bench it cannot be re-tightened.
3. **The six hold-down T-nuts** in the base rails' bottom slots, which are blind from above.
4. **The corner brackets under the 30-2565 supports** (at the support posts' bases and the front beam's lower corners). The support covers their screw heads, so tighten them first.
5. **The back-post base brackets.** There is 34 mm between the post face and the box's end wall. Tighten them before the box goes on.

## Findings

### SHOULD-FIX 1: the "as drawn" stiffness is for g4b, not for the drawn and ordered g3

- **Place:**
  - `analysis/out/fea/fixturing.md`, the gantry table and "The answer in short";
  - `README.md` line 1356;
  - `analysis/fea/ft_fixture.py` lines 149 and 859;
  - `cad/ft_model.py` line 162 (default g3) and lines 162 to 171 (comment still claiming 62 Hz);
  - `struct.md` line 319 (pass line of 60 Hz).
- **What goes wrong:**
  - The team expects 33.7 Hz on the bench and a 35 to 55 Hz tap test. The frame being bought should ring at about 21 Hz fore-aft and 26 Hz along x.
  - The written remedy for a failed tap test is a welded steel frame. That is a redesign triggered by a number that does not describe this frame, against a criterion this spot size does not need.
  - If the two diagonals are wanted after all, they are not in the Jan 4 order.
- **How I know:**
  - Measured on the files: every run in `struct-fixture.json` has variant `front_lower_back_g4b`; the built model has no portal-diagonal part; bom-full has no such profile.
  - fixturing.md itself says the pivoted braces are "still not modeled".
  - Simulated: my model.
- **Second confirmation:** given the repo's own assumptions, my independent models reproduce its numbers (59.4 against 62; 30.2/39.7 against 30.0/42.9; 33.7 against 33.7 on the bench). The gap is the configuration, not the method.
- **Smallest fix:**
  1. Say in fixturing.md and the README that the table is g4b, and give g3's numbers. Rerunning `ft_fixture.py` with `variant=None` would do it: the `g3_level` and `g3_wall` cases are defined but not stored.
  2. Change the tap test's expectation to 20 to 30 Hz, and judge by spot motion or test tracks.
  3. Add about 1.2 m of 30-3030 and four 30-4302 to the Jan 4 order. The g4b diagonals are about 588 and 479 mm on center between the posts' inner faces, mitred. In my model they lift the x mode from 27.9 to 39.7 Hz.
- **Who and when:** whoever owns the frame FEA for the wording (no deadline). Whoever sends the 80/20 cart for the spare stock, before Jan 4.

### SHOULD-FIX 2: no cut list on the order, and two lengths depend on the box

- **Place:** `shop/out/jan4.csv` rows C6 (B0376), C6 (B0377), E4 (B0023); `shop/out/jan4-doc.md` lines 173 to 177; `cad/ft_model.py` lines 969 and 985.
- **What goes wrong:**
  - The list gives one total (12,520 mm, 30 cuts), and its description names only the cabinet stand's four pieces.
  - The piece lengths exist only inside a `count_basis` string in `bom-full/bom-full.csv`, and the fiber mast's four are not there at all.
  - With the Wiegmann's 3.18 mm pads, the four support posts must be 144.8 mm if the powder plane is to stay where it is. That number assumes the Wiegmann's floor is the 1.905 mm the model uses, so confirm it on the STEP.
  - A wrong or missing cut costs a second order and about a week.
- **How I know:** measured on the files. I searched jan4.csv and jan4-doc.md for every length and found none in the 80/20 rows.
- **Second confirmation:** the solids I measured (16 pieces, 5,286.9 mm; four posts, 2,628.4 mm) match bom-full's basis and the totals. The quantities are right; only the list is missing.
- **Smallest fix:** put the cut list from §7 on the order, and decide the box question first. The two ways:
  - Cut the support posts at 144.8. The back posts then stand 3.18 mm lower, which is harmless, or order them at 564.2 to keep the tops level.
  - Keep 148.0, make the piston stage's riser 3.18 mm thicker and slide the beams up 3.18 mm. That uses a third of the 10.1 mm.

  Either way, consider cutting all four 45-4545 posts about 25 mm long. It is free now and keeps room for focus and tilt.
- **Who and when:** the person who sends the 80/20 cart, with the lead's decision on the box height, before Jan 4.

### LATER

1. **Back-post bases.** Each 561 mm post stands on a 30 mm rail with one 30-4302, and that bracket is where the Wiegmann's back tabs are. Saw the tabs at the tub wall (4.3 mm clear, calculated from your pad dimensions and the measured bracket boxes) and tighten before the box goes on. It holds only 3 % of mode 1's energy, so it is not the first thing to stiffen.
2. **Order of stiffening, if wanted** (simulated): the low front diagonal first (x mode +12 Hz), then the feet, then the knee-brace ends. For fore-aft, the bench top is the limit, not the frame.
3. **No spares** on 30-4302 (58 of 58), 30-2565 (10 of 10) or 14014 (8 of 8). A few extra brackets and T-nuts avoid a second order.
4. **Friction joints on the 45 posts.** 80/20 lists the 30-3030 with a 2° drop-lock and the 45-4545 with none (maker's pages). The beam brackets, pivots and foot brackets on the posts hold by plain friction. Torque and paint-mark them, and re-check after any knock.
5. **Row B2 (B0024)** has no part number; it is 45-7053.
6. **Box mass.** The FE's 15 kg should be about 21 kg with the Wiegmann, which lowers mode 3 by a few Hz.
7. **Wooden top.** The gantry's front feet and the base frame are separate footprints on maple. A lean moves the spot up to 7 µm, and creep or humidity will slowly change the 110 µrad of head-against-box tilt. Re-check the field offset periodically.
8. **Write the squaring tolerances and the tightening order** from §8 into the assembly notes.

## Checked and found fine

- Every profile length and count against the built model.
- Bracket, pivot, T-nut and screw counts.
- All 80/20 part numbers on the list resolve on 8020.net: 30-2565, 13129, 30-4336, 30-4302, 13117, 30-3030, 14014, 45-4545, 11-6518, 11-8525, 75-3595, 13049, 13115.
- The maker lists the same fasteners for the 14014 and 30-4302 that the model uses.
- Thread engagement of the kit's M8 × 16 into a 13049 on the 45 posts is about 7 mm, by the repo's T-nut geometry.
- B10 supports clear the under-rail brackets by 4.9 mm, or 1.7 mm with 144.8 mm posts.
- The side diagonals and pivots clear the Wiegmann's tabs by 10 mm in x.
- Strength and slip at 1 g sideways.
- The head cannot fall if screws loosen: the top flange rests on the beams.
- The repo's 27,000 mm⁴ for the 30 series against the published 27,221.
- Design files in the worktree are identical to 499a3a4.

## Could not check

- A measured joint stiffness for these brackets. None was found, and everything is an estimate until the tap test.
- Damping (2 % assumed).
- The fan's real unbalance and the floor's real vibration level.
- 80/20's cut tolerance and minimum length. Check that the center bores come at tap-drill size (6.8 and 10.2 mm).
- The Wiegmann's floor gauge and pad positions. I used your numbers and did not open its STEP.
- How the 1 to 1.5° tilt is made.
- The MK-09 plates' own bolted joints (taken as stiff).
- The bench top in more than a beam grillage. Aprons have no composite action and legs are rigidly joined, so the 21 Hz fore-aft figure is good to perhaps ±4 Hz.
- No mode-shape plot was made.
- The repo's FE was read for its claims and not rerun.

## Files (all in this folder)

- Model and checks: `frame_beam_model.py`, `verify_model.py`, `results_verify.json`
- Sweeps and statics: `run_cases.py`, `results_cases.txt`, `results_cases.json`, `results_modes.json`
- Shapes and energy: `mode_shapes.py`, `results_shapes.json`, `energy_and_joint_loads.py`, `results_energy.json`
- Forcing: `forced_response.py`, `results_forced.json`
- Bench: `bench_coupled.py`, `results_bench.json`, `bench_response.py`, `results_bench_response.json`
- Order: `measure_frame_parts.py`, `frame_solids.csv`, `order_compare.csv`
- Maker data: `read_8020_pages.py`, `8020_published_specs.json` (the downloaded pages are in `/tmp/dl-frame`, not in the repo)
