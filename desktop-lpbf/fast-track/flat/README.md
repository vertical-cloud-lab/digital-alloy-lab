# FT-1 with flat parts: cut and bent instead of milled, quoted, and on a 3-week calendar

For [issue #260](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260), PR 294, 2026-12-11. The goal:
**FT-1 making parts within 3 weeks.** Sterling asked for two linked tasks:

1. Redesign every made part of FT-1 (MK-01 to MK-30, from [`../cad/ft_model.py`](../cad/ft_model.py)) that can become a
   flat part. That means laser-cut or bent sheet and plate, tapped, countersunk, with press-in or captive hardware, and
   stacked plates instead of pockets. Every part that has to stay machined gets a reason and its simplest version.
2. Quote every part, flat or machined, at every lead option the sites show. Then build a 3-week schedule on the fastest
   options.

This folder is task 1 and the schedule. The quotes are in [`../quotes/`](../quotes/). Nothing has been ordered. The
prices are what the vendors' instant quotes showed on 2026-12-11 between 02:48 and 04:01 UTC (the evening of Dec 10 in
Utah), and they are not held.

## Short answer

- **25 of the 62 made pieces become flat parts.** That counts FT-1's pieces and the T3 bed's. They are laser-cut, bent,
  tapped and countersunk at OSH Cut, except two M2-tapped cord clamps from SendCutSend. Where a milled feature was a
  thread, it becomes a captive square nut or a bought part. Of the rest:
  - 7 keep some shop work: a laser-cut blank with only its seat milled, or a bought angle drilled;
  - 7 were already sheet;
  - 3 are bought;
  - **20 stay machined**: the bores and sliding fits, the turned parts, the gland, the optical seats, and the T3 bed's
    CFD-validated gas parts. 13 of these 20 get a simpler version with fewer setups.
- **Shop hours to FT-1's first coupons** (40 pieces, on PR 266's allowances as `fab/hours.py` applies them): **165 → 76
  h expected (81 → 61 low, 248 → 111 high)**. With the T3 bed: 255 → 134 h expected.
- **Calendar.** The orders go out on Monday, Dec 14. With two people at the expected hours:
  - FT-1's pieces are ready on working day 4.9 instead of 10.6;
  - first coupons come **Wed Jan 6 instead of Tue Jan 12**, at the early end of every range.

  With one person, Mon Jan 11 instead of Wed Jan 27. At the late end, with every order and approval at the long end of
  its range, nothing moves: Wed Feb 3.
- **3 weeks: not without working the holidays, and the parts are no longer the reason.** The critical path runs from the
  LSO registration and SOP through S1, S2 and FT-0 to FT-1's powder layers: 14 working days at its shortest. Three
  calendar weeks from Dec 14 hold 11 BYU working days, because Dec 24-25 and Dec 31-Jan 1 are holidays. Working those
  four days puts first coupons on Thursday, Dec 31.
- **Quotes**, with no account and no order:
  - OSH Cut's whole FT-1 flat set costs $2,286 at Priority Rush (ships in 2 business days), $2,128 at Expedited (ships
    in 3 business days), $1,576 at Standard (ships in 4 business days).
  - SendCutSend priced the flat parts, but its expedited options sit behind its checkout form.
  - **Xometry asked for an e-mail address before showing any price, so the machined parts have no Xometry quote. Which
    account should I use?** SendCutSend's instant CNC priced 26 machined pieces as shapes, without their fits.
- **Checks:** With every flat part swapped in, all states have 0 clashes and 0 beam hits. The recoater and piston
  sweeps, the door's swing, tube removal and the bed swaps come out as they do for the machined parts. The first run
  caught one problem. At both ends of the recoater's travel, the bent carriage bracket came within 0.02 mm of the bent
  stage shield (MK-12). At OSH Cut's own bend radius it would have cut into it. The shield's slot is now square-ended
  and 5 mm wider.
- **For PR 266:** about 20 of its 57 machined parts could go the same way, saving roughly 45-85 of its 287-302 shop
  hours.

## Part by part

62 pieces, all of FT-1's and the T3 bed's made pieces in [`../fab/parts.py`](../fab/parts.py). FT-1V's 14 pieces were
not part of this study. "Shop h" is the in-house time on PR 266's allowances as [`../fab/hours.py`](../fab/hours.py)
applies them (see [Hours](#hours-and-calendar-days-saved)). A flat part's hours are its flat pattern and drawing for the
vendor, receiving and deburring, and whatever hand work is left. The full records (every layer's holes, taps,
countersinks, bends, DFM notes and model changes) are in [`out/flat_a.md`](out/flat_a.md) (frame, optics, window and
stage pieces) and [`out/flat_b.md`](out/flat_b.md) (beds, hoppers, gas parts and cups), and in their JSON files.

<!-- parts table: tables_flat.py -->
| Piece | State | Becomes | Why, or the simplest version | Shop h, machined -> now (exp.) |
|---|---|---|---|---|
| MK-01 Box deck plate 306 x 245 | S1 | **flat** (OSH Cut): 6061-T6 3/8 in. (tapped 4 x M5; 8 countersunk); laser cut, tapped, countersunk | through features, taps and the overflow cut-out all laser-cut; only the 4 panel-stud counterbores stay (hand, drill press) | 5.19 -> 1.33 |
| MK-09a Scan-head flange plate | S1 | **flat** (OSH Cut): 6061-T6 1/2 in. (tapped 4 x M5; 10 countersunk; with 4 x DIN 557 M5 square nut (top-flange T-nut slots)); laser cut, tapped, countersunk | a plate with through holes: countersinks for the head screws and gussets, T-nut slots for the top flange | 7.00 -> 0.78 |
| MK-09c Angle brackets | S1 | **machined, simplified** | OSH Cut's check rejected the bent 3/16 in. L (insufficient flange support: its 4.0 mm tooling radius and the holes inside the minimum flange), and the plate leg cannot grow (the front gusset): bought angle, sawn and drilled, needs no mill | 3.66 -> 1.40 |
| MK-09d Head-plate top flange on both cross-beams | S1 | **flat** (OSH Cut): 6061-T6 1/2 in. (14 countersunk); laser cut, countersunk | a plate with through holes; c'bores become countersinks for flat heads | 5.33 -> 0.75 |
| MK-09e Head-plate gussets | S1 | **flat** (OSH Cut): 3 x 6061-T6 3/8 in. (with 4 x DIN 557 M5 square nut (T-nut slots)); laser cut | a triangle with 4 edge taps: the taps become T-nut slots with captive square nuts | 5.13 -> 0.90 |
| MK-09f Head far-side support plate | S1 | **flat** (OSH Cut): 6061-T6 3/8 in. (tapped 4 x M5; 4 countersunk); laser cut, tapped, countersunk | a plate with through holes | 4.79 -> 0.75 |
| MK-18a Guide-laser target stand | S1 | **flat** (OSH Cut): 6061-T6 1/4 in. (tapped 4 x M3; 4 countersunk; with 4 x M5 x 45 hex standoff, aluminum, 8 mm AF, male-female (bought; male end into the deck's gland taps), 4 x M5 x 10 ISO 10642 flat head (plate to standoff)); laser cut, tapped, countersunk | a block milled from 2-1/2 in. bar only to hold a target at the powder plane: a 1/4 in. plate on four bought M5 x 45 hex standoffs does it (OSH Cut's check rejected the bent C-channel: press-brake collision, taps in the bends' keep-out) | 3.69 -> 0.92 |
| MK-18b Target plate 80 x 80 x 1/8 in. | S1 | already sheet (OSH Cut): 2 x 6061-T6 1/8 in. (4 countersunk) | already a laser-cut plate; OSH Cut now countersinks its 4 holes | 0.85 -> 0.85 |
| MK-22a Coaxial branch plate: SM1 bore and 30 mm cage on the mirror block's back face | S1 | **flat** (OSH Cut): 6061-T6 3/16 in. (8 countersunk; with 1 x Thorlabs CP33/M class SM1-threaded 30 mm cage plate (bought), 4 x Thorlabs ER-series Ø6 cage rods, 4-40 tapped end (bought), 4 x 4-40 x 1/4 in. flat-head screw); laser cut, countersunk | the SM1 thread goes to a bought SM1-threaded cage plate; what is left is a plate with holes | 3.69 -> 0.75 |
| MK-22b Collimator clamp block | S1 | **stays machined** | the Ø40.10 clamp bore runs along the block's 25 mm thickness, and the 2 x M6 bolts to the beam run 67 mm through its height in the same plane: a plate stack cannot carry both (a stack across the bore puts the bolts in-plane, a stack along it staircases the bore). *Simplest version:* bore and outline only: saw 72 mm off the 1 x 3-1/2 in. bar and keep its 25.4 thickness (no flip to face 25.0: the block is 0.4 mm longer along the collimator, still under the beam); one mill setup cuts the outline and the Ø40.10 bore; the 2 x M6 (Ø6.6 x 67 through, Ø11 x 6.6 c'bore) and the M5 clamp-screw hole go to the drill press; the slit to the bandsaw as before. Mill 4 -> 1 | 6.61 -> 2.79 |
| MK-02a Window ring Ø120 | S2 | **machined, simplified** on a cut blank (OSH Cut): 6061-T6 3/8 in. | the window's seat (Ø100.5 +0.10/0, floor flat 0.02) is milled; the outline, aperture and holes come laser-cut on a 3/8 in. blank, so one setup remains | 4.62 -> 3.12 |
| MK-02b Window retaining flange Ø120 | S2 | **flat** (OSH Cut): 5052-H32 0.032 in. + 6061-T6 3/16 in. (8 countersunk) + 6061-T6 1/8 in. | a stack: a 0.032 in. spacer is the window recess, a 3/16 in. plate carries the bore and the countersinks, a 1/8 in. ring bonded on is the tube's spigot | 3.89 -> 1.30 |
| MK-02c Inner clamp ring Ø120 | S2 | **flat** (OSH Cut): 6061-T6 1/4 in. (tapped 8 x M3, 4 x M4); laser cut, tapped | a ring with taps | 2.48 -> 0.75 |
| MK-02d Cover-slide holder base Ø120 | S2 | **flat** (OSH Cut): 6061-T6 3/16 in. + 6061-T6 0.063 in.; laser cut | the slide pocket becomes a through-cut in a 0.063 in. spacer on a 3/16 in. base | 2.45 -> 0.90 |
| MK-02e Cover-slide holder cover Ø120 | S2 | **flat** (OSH Cut): 6061-T6 3/8 in.; laser cut | a ring with clearance holes | 2.38 -> 0.75 |
| MK-10a Beam tube center section | S2 | **stays machined** | OSH Cut's tube laser has no 3-3/4 in. tube: its 3.5 x 0.125 in. (ID 82.6) would clip the beam (needs Ø88), and its 4 x 0.125 in. (OD 101.6) would need both spigots re-cut and 3.2 mm more radius in the box; the bought 3-3/4 in. tube is sawn, faced, bored and slit as before. *Simplest version:* the 8 x M3 toggle-clamp taps go to the drill press (tube in a V-block, positions from a wrap-around paper template, before slitting); sawing, facing both ends and the lower end's counterbore stay on the lathe (two chuckings: both ends butt on the flange and the collar). Mill 2 -> 0, lathe 2 -> 2 | 6.59 -> 2.90 |
| MK-10c Lens collar with the tube's upper spigot Ø87 | S2 | **stays machined** | the lens seat (Ø121.2 x 34 deep on a 6 mm floor) and the tube spigot under it are one 1-3/4 in. piece. *Simplest version:* the on-its-side setup goes: the 2 x M3 interlock-switch taps and the 2 x M4 set-screw taps are radial holes, drilled and tapped on the drill press with the collar in a V-block. Mill 3 -> 2. A laser-cut stack (1/4 in. floor with the Ø80 bore, 3/4 + 1/2 in. rings cut Ø121.4, the Ø87 spigot as a bonded 1/8 in. ring like MK-02b) would take it to 0, not drawn here | 5.37 -> 4.10 |
| MK-03 Well block | FT-0 | **stays machined** | the 40.00 H7 bore (boring head, Ra 0.8, cylindricity 0.01) and the 0.02-flat powder-plane top on a 40 mm block: no sheet is 40 thick (OSH Cut's 6061 stops at 0.75 in.) and a laser edge holds +-0.13, not H7. *Simplest version:* drill the four Ø6.1 x 21 heater holes and the TC hole in the -X face on the drill press (vise, fence, depth stop) instead of a third mill setup: 3 -> 2 mill setups | 5.44 -> 4.37 |
| MK-03s Macor standoffs | FT-0 | **stays machined** | Macor (machinable ceramic) standoffs: no laser or waterjet vendor cuts it to 12.70 +-0.02 lengths; lathe or diamond saw. *Simplest version:* diamond-saw 4 lengths off the 5/16 in. rod, drill 3.4, lap the ends together in a holder to 12.70 (no change in setups: lathe work only) | 2.18 -> 2.18 |
| MK-04 Heater plate | FT-0 | **stays machined** | turned 39.80 0/-0.025 sliding fit in the H7 bore, rope groove, rod socket 12.95 H, heater holes: lathe work. *Simplest version:* the radial M3 set-screw hole on the drill press in a V-block (tap by hand): 3 -> 2 mill setups | 7.04 -> 5.84 |
| MK-05 Substrate discs | FT-0 | **machined, simplified** on a cut blank (OSH Cut): 10 x 6061-T6 1/4 in. | laser-cut blank from 1/4 in. 6061 (6.35 +-0.25) replaces turning, parting and the csk setup. The outline is left as cut: drawn Ø39.60 so the worst laser edge (+0.13) still clears the 40.000 bore by 0.135 a side (0.135-0.265 a side as cut, against 0.10 machined); the heater plate under it (MK-04, machined) keeps the 0.10 guide fit and the rope seal, so the substrate only has to stay inside it. The top (powder reference, flatness 0.02) still needs one facing pass: rolled plate is not 0.02 flat | 5.09 -> 2.52 |
| MK-06a Piston rod | FT-0 | **stays machined** | seamless 304 tube rod: its OD is the rod seal's sealing surface (polished, no weld seam); OSH Cut's tube laser stocks welded tube only. *Simplest version:* cut the 3 lead notches 3 wide with a slitting disc and a file, from marked lines and drill the 2.5 set-screw dimple on the drill press in a V-block: all mill setups go | 6.15 -> 2.72 |
| MK-07 Rod gland plate | FT-0 | **stays machined** | two AS568-112 rod-seal grooves (Parker gland, Ra 0.8) in a 12.95 throat and a face O-ring groove (Ra 0.4 face): lathe and mill. *Simplest version:* already the minimum: the top face (face seal, Ra 0.4) with its groove and the bottom face with the 4 c'bores are two mill setups, and the throat with its two internal grooves one 4-jaw chucking. A laser-cut 1/2 in. blank (outline, 4 x Ø5.5, a Ø10 pilot) would shorten them, not remove one | 6.07 -> 6.07 |
| MK-11a Slot nozzle 45 x 4 | FT-0 | **flat** (OSH Cut): 5052-H32 0.080 in. + 2 x 5052-H32 0.160 in. + 5052-H32 1/8 in. + 5052-H32 0.100 in.; laser-cut | four laser-cut 5052 layers screwed down by the same two M3 into MK-03: layer 2 (0.16 in., 4.06 +-0.25) is the slot, so the slot is 4.06 tall at z 2.03-6.10 (machined 4.00 +-0.05 at z 2-6), 45 wide and 4 deep (machined 2: layers 1 and 3 keep a 4 mm front wall, since a 2 x 45 strip is under OSH Cut's fragile-feature width); the plenum is the same 45 x 10 R1.6, open to the block top, 9.27 tall (machined 8). The round 1/4 in. feed socket becomes a 6.4-wide slot through layers 2-3 (7.24 tall), the tube resting on layer 1 (axis z 5.21, machined 6) and stopping on a 4.5 throat 11 mm in, bonded with high-temperature epoxy that fills 0.5-1.3 mm above it. Total 11.81 tall (machined 12): M3 low-head screws (DIN 7984) in Ø6.5 counterbores cut through the cap | 6.40 -> 1.83 |
| MK-11b Exhaust collector | FT-0 | **flat** (OSH Cut): 5052-H32 0.080 in. + 2 x 5052-H32 1/4 in. + 5052-H32 1/8 in. + 5052-H32 0.090 in.; laser-cut | four laser-cut 5052 layers on the same two M3: layer 2 (1/4 in., 6.35 +-0.25) is the inlet window, so it is 50 x 6.35 at z 2.03-8.38 (machined 50 x 6.00 at z 2-8), 4 deep (machined 2, as the nozzle's); plenum 50 x 7 R1.6 as machined, 11.56 tall (machined 10). The 3/8 in. exhaust tube's round socket becomes a 9.6-wide slot through layers 1-3 (11.56 tall): the tube rests on the block top (axis z 4.76, machined 7) and stops on a 7.6 throat 8.5 mm in, bonded with epoxy. Total 13.84 tall (machined 14); M3 low-head screws in Ø6.5 counterbores in the cap | 6.40 -> 1.75 |
| MK-16 Overflow cup | FT-0 | **flat** (OSH Cut): 5052-H32 0.063 in. + 4 x 5052-H32 3/16 in.; laser-cut | a 0.063 in. bottom and 4 bonded 0.188 in. frames replace the 20.7 mm deep milled pocket: the frames' corners are continuous (no bent-tray corner seams for powder to leak through); walls 1.6 (OSH Cut's minimum for 0.188 in.; machined 1.5), so the cup is 7.3 x 46.3 inside, 19.1 deep (machined 7.5 x 46.5 x 20.7). A bent tray 10.5 wide with 21 mm walls is too narrow for a press brake | 3.47 -> 1.47 |
| MK-17 FT-0 rod collar | FT-0 | bought | catalogue clamp collar (Ruland MCL-8-A class, 1/2 in. bore), as parts.py | 0.10 -> 0.10 |
| MK-17b FT-0 lead terminal bracket under the gland | FT-0 | already sheet (OSH Cut): 5052-H32 0.080 in. (2 bends) | already bent sheet; re-drawn as one bent solid of uniform thickness for OSH Cut | 0.75 -> 0.75 |
| MK-19 Port ring: camera port | FT-0 | **machined, simplified** on a cut blank (OSH Cut): 3 x 6061-T6 3/8 in. | the AS568-026 face groove (floor Ra 0.8) and the window seat (flat 0.02) stay milled; the outline, aperture and holes come laser-cut | 4.67 -> 4.67 |
| MK-20a Camera post foot | FT-0 | **flat** (OSH Cut): 6061-T6 3/16 in. (tapped 1 x M6); laser cut, tapped | a disc with one tapped hole | 1.57 -> 0.75 |
| MK-20c Scheimpflug wedges | FT-0 | **stays machined** | C-mount threads (1-32 UN, inside and outside) and the wedge faces at 1.67 / 3.39 / 2.34 deg: turned. *Simplest version:* already the minimum: the two C-mount threads face opposite ways (two chuckings) and the angles need the sine vise; one batch of three shares the lathe set-ups. A bought C-mount tilt adapter would replace them (not sourced here) | 3.41 -> 3.41 |
| MK-08a Hopper wall A | FT-1 | already sheet (SendCutSend): 304 0.031 in. (3 bends) | bent 0.79 mm 304 shell (parts.py's flat pattern): re-exported with bend lines on layer BEND and the bent STEP | 1.08 -> 1.08 |
| MK-08b Hopper wall B | FT-1 | already sheet (SendCutSend): 304 0.031 in. (3 bends) | bent 0.79 mm 304 shell (parts.py's flat pattern): re-exported with bend lines on layer BEND and the bent STEP | 1.08 -> 1.08 |
| MK-08c Cord clamp | FT-1 | **flat** (SendCutSend): 5052-H32 0.032 in. + 6061-T6 0.090 in. (tapped 2 x M2) + 5052-H32 0.032 in.; laser-cut | three plates stacked out from wall A replace the milled bar: the middle plate's lower edge is the cord groove's roof (z 3.1) and the two 0.81 mm side plates hang 1.12 lower, so the Ø3.2 cord sits on both edges and the roof with its center at z 1.5, x 1.96 (machined 1.5 and 2.0); groove 2.29 wide (machined 3.2). The M2 move to z 9.0 to meet MK-08a's holes (3.0 above the lip's bend line in its flat pattern: the machined clamp's z 6 is on that bend), so the clamp runs up to z 12 (ft_model's top; the machined 10.5) | 4.90 -> 1.38 |
| MK-08d Hopper arm | FT-1 | **flat** (OSH Cut): 6061-T6 1/4 in. (1 countersunk); laser-cut | laser-cut 1/4 in. 6061 plate (6.35 thick, machined 8): it sits on the bracket's notch floor (z 27) as before, and the hopper still hangs from MK-08a's screw holes, so the blade height does not change; the arm is half as stiff in bending (t^3) but a 69 mm cantilever of it deflects ~0.005 mm under a 1 N hopper. The bracket screw becomes an M3 flat head in an OSH Cut countersink, moved to y 87.175 to meet the bent bracket's tap (the upright is 6.35 thick, so its centre is 0.825 mm forward) | 4.88 -> 1.08 |
| MK-08e Carriage bracket | FT-1 | **flat** (OSH Cut): 304 #1 1/4 in. (1 bend; 4 countersunk); laser-cut, bent 90 deg (press brake) | L bent from 1/4 in. 304 #1 (OSH Cut bends 304 to 0.5 in.): upright EI 1.4x the machined 6061 8 mm upright's (E 193 vs 69 GPa), sideways 2.2x; the foot 6.35 thick (machined 6) leaves 1.65 mm under the stage shield (was 2.0). Inside bend radius = t (6.35), like the machined R6.5 fillet. The foot's four M3 move to the carriage rows at +5/+15 (MK-28e's; the -5 row would sit in the bend), flat heads in OSH Cut countersinks, and the foot runs 1.5 mm longer (to +19.5) so the +15 countersinks keep 1 mm of edge. The upright's height (z 27 notch floor) comes from the flat length and the bend (+-0.25): shim under the arm to set the blade | 5.05 -> 1.08 |
| MK-12 Stage shield | FT-1 | already sheet (OSH Cut): 304 #2B 0.036 in. (2 bends) | already bent sheet; re-drawn as one bent solid for OSH Cut, with the carriage slot run on through the top/skirt bend (it ended 0.2 mm from it), square-ended and 17 mm wide so the bent carriage brackets clear it | 0.75 -> 0.75 |
| MK-15a Piston-stage bracket plate | FT-1 | **flat** (OSH Cut): 6061-T6 3/8 in. (4 countersunk); laser cut, countersunk | a plate with through holes | 4.79 -> 0.75 |
| MK-15b Piston-stage riser | FT-1 | **flat** (OSH Cut): 6061-T6 0.050 in. + 6061-T6 3/8 in. (tapped 4 x M5, 4 x M6) + 6061-T6 3/8 in. | a block with 8 taps: two 3/8 in. plates (the lower one tapped) on a 0.050 in. shim | 3.65 -> 1.05 |
| MK-15c Rod-end block: rod clamp | FT-1 | **machined, simplified** | the AE face (flat 0.02, Ra 1.6) and the rod's path to the sensor must be one solid (each bolted joint in a stack attenuates acoustic emission), and the rod bore is held square to the base within 0.02. Simplified: the lead pocket opens to the bottom too (cut in the bottom-up setup, not its own), and the M4 clamp-screw hole goes to the drill press | 6.73 -> 4.11 |
| MK-06c Piston rod | FT-1T3 | **stays machined** | seamless 304 tube rod: its OD is the rod seal's sealing surface (polished, no weld seam); OSH Cut's tube laser stocks welded tube only. *Simplest version:* cut the 5 lead notches 3 wide with a slitting disc and a file, from marked lines and drill the 2.5 set-screw dimple on the drill press in a V-block: all mill setups go | 6.31 -> 3.12 |
| MK-06d Piston rod | FT-1T3 | **stays machined** | seamless 304 tube rod: its OD is the rod seal's sealing surface (polished, no weld seam); OSH Cut's tube laser stocks welded tube only. *Simplest version:* cut the no notches (Ø25 rod) and drill the 2.5 set-screw dimple on the drill press in a V-block: all mill setups go | 4.70 -> 2.25 |
| MK-24 T3 well block 136 x 91 x 40 | FT-1T3 | **stays machined** | the 112.2 x 51.2 R5 bore 40 deep (+0.03/0, square within 0.02) is wire EDM; OSH Cut's 6061 stops at 0.75 in. and a laser edge holds +-0.13, so no laser-cut stack reaches it. A blank with the bore roughed through (waterjet, 1-3/4 in.) would not save the EDM's rough pass: wire time goes with the cut length times the height (the slug drops out whole), not with the metal removed, so a pre-roughed bore still takes the same first pass, just at a skim's engagement. *Simplest version:* drill the four end-face heater holes and the TC hole on the drill press (vise, fence, depth stop): 4 -> 2 mill setups | 7.27 -> 5.00 |
| MK-24s Macor standoffs for the T3 block | FT-1T3 | **stays machined** | Macor standoffs, as MK-03s. *Simplest version:* as MK-03s | 2.18 -> 2.18 |
| MK-25 T3 heater plate 112 x 51 x 24 | FT-1T3 | **stays machined** | the 112.00 x 51.00 0/-0.03 outline slides in the bore with 0.1 a side and carries the rope groove; 24 mm is past OSH Cut's 0.75 in. 6061, and a laminated plate would put joints across the heat path. *Simplest version:* tap the front-face M3 set-screw hole on the drill press: 3 -> 2 mill setups | 5.59 -> 4.32 |
| MK-26 T3 substrates 112 x 51 x 6 | FT-1T3 | **machined, simplified** on a cut blank (OSH Cut): 4 x 6061-T6 1/4 in. + 6061-T6 1/8 in. | laser-cut 1/4 in. 6061 blanks replace the 2-1/4 in. bar, the sawing and the outline contour. The outline is left as cut, drawn 0.3 under a side (111.4 x 50.4 R4.6): with the laser's +-0.13 and the dowels' play it stays inside the heater plate (MK-25, machined), which keeps the 0.1 guide fit. The six holes stay blind from below (they sit under the bars: the blanks span x +-52, y +-22.5, the screws are at (+-50, +-19), the dowels at (+-50, 0)), so they are drilled by hand through a laser-cut template; the top (powder face) is faced to 6.00 in one setup, screwed down from below | 3.86 -> 3.36 |
| MK-27a T3 slot nozzle body 135 x 28 | FT-1T3 | **stays machined** | the CFD-validated internals (analysis/out/cfd/ft1t3.md): 30 Ø1.5 distributor holes at 4 mm pitch across a 2.5 web at the slot's mid-height, the 120 x 4 slot and the screen pack 4 mm after the web. A laminate cannot cut horizontal round holes, and replacing them changes the flow: rectangular notches the full height of a layer would cut the web into loose teeth (or, at the same open area, be 0.44 mm wide, under OSH Cut's minimum slot), and vertical holes through a separator plate turn the jets 90 deg so that the jets hit the screen pack from above. FT-1T3 goes in after the first coupons, so it keeps the geometry the CFD and its mesh study checked. *Simplest version:* the feed socket and bore (Ø9.6 x 6, Ø6.6 to the plenum) on the drill press in a vise from the boss face: 4 -> 3 mill setups | 7.04 -> 5.77 |
| MK-27b Base plate for the T3 nozzle | FT-1T3 | **stays machined** | 2.0 mm PEEK, the thermal FE's insulator under the 6061 bodies: OSH Cut cuts metal only; SendCutSend routes plastics and G-10/FR-4, but FR-4's Tg (~130-140 C) is under the 200 C block, and neither lists PEEK. The screen pack's 0.5 mm floor groove is a blind feature, so the mill stays anyway. *Simplest version:* unchanged: one setup on a taped sacrificial plate | 2.49 -> 2.49 |
| MK-27c T3 exhaust collector body 135 x 20 | FT-1T3 | **stays machined** | the CFD-validated internals (analysis/out/cfd/ft1t3.md): 25 Ø3 baffle holes at 5 mm pitch through a 1.5 web between the 125 x 6 opening and the rear manifold, and the end ports. A laminate cannot cut horizontal round holes, and replacing them changes the flow: rectangular notches the full height of a layer would cut the web into loose teeth (or, at the same open area, be 1.2 mm wide, under OSH Cut's minimum slot), and vertical holes through a separator plate turn the jets 90 deg so that the baffle's pressure drop and the 43/43 port split no longer apply. FT-1T3 goes in after the first coupons, so it keeps the geometry the CFD and its mesh study checked. *Simplest version:* the two Ø9.6 end ports on the drill press in a vise: 5 -> 3 mill setups | 8.09 -> 5.66 |
| MK-27d Base plate for the T3 collector | FT-1T3 | **stays machined** | 2.0 mm PEEK, the thermal FE's insulator under the 6061 bodies: OSH Cut cuts metal only; SendCutSend routes plastics and G-10/FR-4, but FR-4's Tg (~130-140 C) is under the 200 C block, and neither lists PEEK. A waterjet shop could cut it, but it is one setup on a sacrificial plate here. *Simplest version:* unchanged: one setup on a taped sacrificial plate | 2.35 -> 2.35 |
| MK-27e T3 slot screen pack: 3 x 100 mesh 304 screens with 2 x 12 mesh spacers | FT-1T3 | bought | screen pack: cut by hand from bought 304 wire cloth (100 and 12 mesh) | 0.83 -> 0.83 |
| MK-27f Deflector pin | FT-1T3 | bought | stock Ø4 x 12 m6 dowel pin | 0.10 -> 0.10 |
| MK-28a T3 hopper wall A | FT-1T3 | already sheet (SendCutSend): 304 0.031 in. (3 bends) | bent 0.79 mm 304 shell (parts.py's flat pattern): re-exported with bend lines on layer BEND and the bent STEP | 1.33 -> 1.33 |
| MK-28b T3 hopper wall B | FT-1T3 | already sheet (SendCutSend): 304 0.031 in. (3 bends) | bent 0.79 mm 304 shell (parts.py's flat pattern): re-exported with bend lines on layer BEND and the bent STEP | 0.83 -> 0.83 |
| MK-28c T3 cord clamp | FT-1T3 | **flat** (SendCutSend): 5052-H32 0.032 in. + 6061-T6 0.090 in. (tapped 2 x M2) + 5052-H32 0.032 in.; laser-cut | as MK-08c: three plates (0.81 / 2.29 tapped M2 / 0.81) stacked out from wall A, the middle one's edge the cord groove's roof; the M2 stay at z 36 (MK-28a's holes) | 4.91 -> 1.38 |
| MK-28d T3 hopper arm | FT-1T3 | **flat** (OSH Cut): 6061-T6 1/4 in. (1 countersunk); laser-cut | as MK-08d: laser-cut 1/4 in. 6061, M3 flat head to the bent bracket's tap at y 87.175 | 4.88 -> 1.08 |
| MK-28e T3 carriage bracket | FT-1T3 | **flat** (OSH Cut): 304 #1 1/4 in. (1 bend; 4 countersunk); laser-cut, bent 90 deg (press brake) | as MK-08e, bent 1/4 in. 304 #1, upright 126.7 tall: EI 1.4x the machined upright's; foot screws on the +5/+15 rows as machined, foot 1.5 longer | 5.15 -> 1.08 |
| MK-29a Ø25 sleeve in the Ø40 well | FT-1T3 | **stays machined** | Ø25.000 H7 bore and Ø39.80 0/-0.025 in the Ø40 bore: turned. *Simplest version:* unchanged (one mill setup for the flat and the screw holes) | 4.41 -> 4.41 |
| MK-29b Ø25 substrate discs | FT-1T3 | **machined, simplified** on a cut blank (OSH Cut): 10 x 6061-T6 1/4 in. | as MK-05 (the suggested 'stays machined' changed: these are the same kind of disc): laser-cut 1/4 in. 6061 drawn Ø24.60, so the worst laser edge still clears the Ø25.000 sleeve bore by 0.135 a side; the heater plate (MK-29c) keeps the guide fit. Top faced to 6.00 on the lathe, csk by hand | 4.94 -> 2.36 |
| MK-29c Ø25 heater plate | FT-1T3 | **stays machined** | turned Ø24.80 0/-0.021 sliding fit in the H7 sleeve, rope groove, socket. *Simplest version:* the radial M3 set-screw hole on the drill press in a V-block: 3 -> 2 mill setups | 6.94 -> 5.75 |
| MK-29d Hopper outlet inserts | FT-1T3 | **flat** (OSH Cut): 2 x 6061-T6 1/4 in.; laser-cut | two filler blocks: one 1/4 in. 6061 layer (6.35 tall, machined 7.0); they only block the hopper's ends | 2.32 -> 0.97 |
| MK-30 T3 overflow cup | FT-1T3 | **flat** (OSH Cut): 5052-H32 0.063 in. + 4 x 5052-H32 3/16 in.; laser-cut | as MK-16: a 0.063 in. bottom and 4 bonded 0.188 in. frames, walls 1.6 (inside 7.2 x 57.8, machined 7.4 x 58) | 3.48 -> 1.47 |
<!-- /parts table -->

## How the flat parts were chosen

**OSH Cut first, then SendCutSend.** OSH Cut's rules were read from its public pages and its materials API on
2026-12-11. SendCutSend's were read from its guidelines pages the same day.

| Rule | OSH Cut | SendCutSend |
|---|---|---|
| 6061-T6 | 0.032-0.75 in.; tapped and countersunk from 0.063 in.; **not bent** | laser to 0.75 in. (taps 0.063-0.75 in.) |
| Bending | 5052-H32 to 0.375 in., 304 to 0.5 in., A36 to 0.75 in.; ±1.0° | 5052, 304, steel 0.030-0.25 in.; ±1° (±2° past 24 in.); at most 130° |
| Holes | recommended at least 0.5 × thickness (catalog `min_rec_hole_size`); walls at least thickness / 3 | laser holes at least 50 % of the thickness |
| Taps | M3 × 0.5 to M36, 6-32 to 1-1/2-6 | M2 to M10, 4-40 to 1/2-20; draw the tap drill (M3 2.60, M4 3.41, M5 4.32, M6 5.16 mm) |
| Countersinks | 90° metric, 82° inch, set per hole in the app | 90° M2-M8, 82° 4-40 to 5/16; 0.125 in. and thicker, at most 60 % of the thickness deep |
| Press-in hardware | 400+ PEM nuts, studs and standoffs (`/api/hardware/all`) | PEM catalog |
| Thickness tolerance | ±0.017 in. at 3/8 in., ±0.02 in. at 1/2 in. (6061) | MIC-6 cast plate 0.25-0.5 in. |
| Not offered | PEEK; counterbores | PEEK; counterbores |

Sources: OSH Cut's [tapping](https://www.oshcut.com/services/metal-tapping),
[countersinking](https://www.oshcut.com/services/countersinking),
[bending](https://www.oshcut.com/services/sheet-bending) and
[hardware](https://www.oshcut.com/services/hardware-insertion) pages, its [materials
API](https://app.oshcut.com/api/v2/materials); SendCutSend's [sheet
cutting](https://sendcutsend.com/guidelines/sheet-cutting/), [tapping](https://sendcutsend.com/services/tapping/),
[countersinking](https://sendcutsend.com/services/countersinking/) and
[bending](https://sendcutsend.com/services/cnc-bending/) guidelines.

**What stays machined, and why.** A laser edge holds about ±0.005 in. (0.13 mm), thick plate cuts with a slight taper,
and rolled plate is not 0.02 mm flat. So 20 pieces stay machined:

- **Bores and sliding fits:** the Ø40 well block's H7 bore and its 0.02-flat top (MK-03), the heater plate that slides
  in it (MK-04), the T3 well block's 112 × 51 bore by wire EDM (MK-24) and the heater plate that slides in it (MK-25),
  the Ø25 sleeve and its heater plate (MK-29a, MK-29c).
- **Turned parts:** the piston rods, whose outside is the rod seal's sealing surface (MK-06a, c, d), the Macor standoffs
  (MK-03s, MK-24s), and the C-mount wedges (MK-20c).
- **A gland:** the rod gland plate's two seal grooves and its face O-ring (MK-07).
- **Optical seats:** the lens collar (MK-10c), the collimator clamp (MK-22b), and the beam tube, bored from bought 3-3/4
  in. tube, which OSH Cut's tube laser doesn't stock (MK-10a).
- **The T3 bed's gas parts:** the nozzle and collector, whose internals the CFD validated (MK-27a, MK-27c), and their
  PEEK base plates (MK-27b, MK-27d), since neither vendor cuts PEEK.

Seven more pieces keep some shop work. The window ring and the port rings keep their seat and gland milled on a
laser-cut blank (MK-02a, MK-19). The substrates keep a facing pass on the powder face of a laser-cut blank (MK-05,
MK-29b, MK-26). The rod-end block drops from four setups to two (MK-15c). The angle brackets are sawn from bought angle
and drilled (MK-09c), because OSH Cut's check found too little flange next to the bend of a bent 3/16 in. L. 13 of the
20 pieces that stay machined also get a simpler version: holes moved to the drill press, or a mill setup dropped. The
other 7 are already at their fewest setups. The table gives each one.

**Where this meets the printed-parts study.** [`../printed/`](../printed/README.md), from another run on this PR the
same day, prints four pieces on the lab's H2D: MK-18a, MK-20a, MK-20c and MK-17b. Here MK-18a and MK-20a are cut flat
and MK-17b stays bent sheet, so either route works for those three, and printing needs no vendor and no shipping. MK-20c
stays machined here for its C-mount threads. Printing it would take its 3.4 h off the lathe as well. Both studies keep
everything inside the box in metal.

## CAD, flat patterns and the checks

[`flat_a.py`](flat_a.py) builds the frame, optics, window and stage pieces: MK-01, MK-02, MK-07, MK-09, MK-10, MK-12,
MK-15, MK-17b, MK-18, MK-19, MK-20 and MK-22. [`flat_b.py`](flat_b.py) builds the beds, hoppers, gas parts and cups:
MK-03 to MK-06, MK-08, MK-11, MK-16, MK-17 and MK-24 to MK-30. Both draw each flat part in CadQuery, in its machined
piece's own part frame from `fab/parts.py`, and write:

- [`out/dxf/`](out/dxf/) `<part>.dxf`: the flat pattern at 1:1 in mm. Cut geometry is on layer 0, with tapped holes at
  the vendor's tap drill and countersunk holes at their clearance size. Bend lines are on layer `BEND`. The countersinks
  are called out in the JSON, because both vendors set them hole by hole in their apps.
- [`out/step/`](out/step/) `<part>.step`: the part as made, bent where it bends.
- [`out/step-machined/`](out/step-machined/) `<pid>.step`: the pieces that stay machined or are simplified, for a CNC
  quote.

**Containment.** Each flat part was compared with its machined piece. 28 of the 39 pieces with cut parts take up no
space the machined piece didn't, so every check of the assembly carries over to them. The other 11 stick out a little:
the flange plate and top flange in 1/2 in. plate where 12 mm was drawn, so 0.7 mm thicker (MK-09a, MK-09d), the gussets
in 3/8 in. for 8 mm (MK-09e), the window-stack rings on stock thicknesses (MK-02c, MK-02d), the stage riser on its shim
(MK-15b), the inside bend corners of the bent shield and bracket (MK-12, MK-17b), the cord clamp's stack, which reaches
2 mm higher (MK-08c), and the bent carriage brackets' thicker, longer foot (MK-08e, MK-28e). Those are placed in the
assembly by each module's `world_parts()` and checked there.

**The full check run.** `ft_flat.py checks` wraps `ft_model.build`, so every assembly `ft_checks.py` builds carries the
flat parts in place of the machined ones: each state, both beds, the recoater's and the piston's sweeps, and the door's
swing. Then it runs `ft_checks.py`'s whole program into [`out/checks/`](out/checks/). Every state (S1, S2, FT-0, and
FT-1 with both pistons and all three beds) has 0 clashes and 0 beam hits. Each has one designed contact fewer than the
machined build. The top flange was welded to the flange plate, and the flat ones are screwed through T-nut slots, so
`ft_checks.py` no longer finds them overlapping. These come out as they do for the machined parts: the recoater sweeps
(exact booleans at 13 positions, and a mesh sweep in 2.5 mm steps), the piston sweep, tube removal, the door's 25°
swing, the bed swaps, stage travel, the fit and camera checks. The gas volume moves by 0.01 L. FT-1V has its own head,
stage and shield, which this study doesn't cover, so it is built as drawn.

**What the first run caught.** At both ends of the recoater's travel, the bent carriage bracket (MK-08e, MK-28e) came
within 0.02 mm of the bent stage shield (MK-12). The machined parts are 2.0 mm apart there. `parts.py` draws the
shield's slot with round ends, and the bracket's bend reaches toward their corners. OSH Cut's design check also says it
bends 1/4 in. 304 at an inside radius of 11.2 mm, where 6.35 is drawn. At that radius the bracket would cut 39 mm³ into
the old slot's edge. The shield's slot is now square-ended, as `ft_model.py` draws it, and 17 mm wide instead of 12. Its
edge is 5 mm further from the bracket. The bracket now clears the shield by 1.65 mm as drawn, under the shield at the
bracket's foot, which is 0.35 mm thicker than the machined one. At OSH Cut's radius it clears by 1.3 mm. Both are exact
distances (`BRepExtrema`) at the ends and middle of the travel. The second full run, with the new slot, matches the
first everywhere else: 0 clashes and 0 beam hits in every state. Over the recoater's travel the bracket now comes no
closer to the shield than 1.65 mm with all three beds, in both the exact sweep and the mesh sweep. The only other gaps
that moved: the flat cord clamp passes 2.62 mm over the Ø40 and Ø25 wells (3.0 as drawn), and the carriage sits 3.09 mm
under the shield (3.0).

**What the flat parts change in the model.** `ft_model.py` is not edited: it still draws the machined parts, and the
flat ones go in through `ft_flat.py`. These are the dimensions that move, from the records' `model_change`:

- **MK-01:** deck_t 10.0 -> 9.525 +-0.43 (P['deck_t']): everything on the deck (X-LSM150B, recoater, both well blocks,
  plate) sits 0.48 mm lower, so the powder plane is 0.48 mm under the scan head's focal plane (set at commissioning; or
  keep ft_model's 10.0 with a 0.020 in. 304 shim sheet under the deck, cut with its holes: +0.03)
- **MK-09a:** the plate is 12.7 thick (outer face 0.7 mm further -x); its brackets and gussets move with it (see
  world_parts); ft_model draws 12.0
- **MK-09c:** the plates' bracket taps move to 16 mm from each end, 2 per end 7 mm either side of the beam's center line
  (parts.py 10 and 25 on it); the flange-side pair sits 0.7 mm further -x on the 12.7 plate
- **MK-09d:** 12.7 thick, top 0.7 mm higher; holes B and C follow the 12.7 flange plate
- **MK-09e:** 3/8 in. gussets (ft_model 8 mm) 0.7 mm further -x
- **MK-09f:** 9.53 thick (ft_model 10.0)
- **MK-02b:** the flange stack is 5.58 to its top face (was 6.0) and 8.75 to the spigot's (was 9.0): the beam tube sits
  0.42 mm lower
- **MK-02c:** 6.35 thick (ft_model 6.0), 0.35 mm lower at its underside
- **MK-02d:** holder stack 15.89 tall (ft_model 16.6), hung from the 6.35 clamp ring: the slide 0.6 mm higher
- **MK-02e:** see MK-02d
- **MK-05:** MK-05 Ø39.60 (was 39.80): no assembly change; the stack height stays 6.00 after facing
- **MK-11b:** exhaust tube axis 2.2 mm lower (z 4.76): the hose route from the collector moves with it; screws M3 x 16
  DIN 7984 low head (were ISO 4762)
- **MK-16:** cup top at z 20.70 (machined 21.7): 1 mm lower under the block; outer corners follow the deck cut-out's R4
  (the machined R1 corners stand 0.3 mm outside it)
- **MK-08c:** clamp z 2.62-12.0 (machined 1.5-10.5; ft_model 3-12), 3.91 thick (machined 4.0); M2 at z 9 (machined 6,
  which missed MK-08a's holes)
- **MK-08d:** arm 6.35 thick (z 27-33.35, was 27-35); bracket screw hole at y 87.17 (was 88.00), M3 x 10 flat head
- **MK-08e:** bracket foot z -31.7 to -25.35 (was -25.7), to y +19.5 (was +18); upright 6.35 thick (y -22 to -15.65 from
  the carriage centre, was -22 to -14); outer corner R12.7; foot screws at carriage rows +5/+15 (was -5/+15)
- **MK-12:** the carriage slot is square-ended (ft_model's) and 17 mm wide, its +y edge at yr - 7 (parts.py and
  ft_model: 12 wide, to yr - 12), so the bent carriage brackets (MK-08e, MK-28e) clear it by 1.65 mm, 1.3 at OSH Cut's
  R11.2 bend; the 1 mm lip between the slot and the skirt goes (the slot opens 2.8 mm down the skirt); 0.914 thick
  (parts.py 0.91); the bends' inside fillets are the containment excess
- **MK-15a:** bracket plate 9.53 (ft_model 10.0), riser stack 20.32 on it: the stage 0.16 mm lower
- **MK-15b:** see MK-15a
- **MK-15c:** lead pocket open to the bottom (z 0-16, was 4-16): the X-VSR20A platform closes it
- **MK-26:** MK-26 111.4 x 50.4 (was 112.0 x 51.0): the substrate rides 0.3 inside the heater plate's edge
- **MK-28d:** arm 6.35 thick (was 8); bracket screw hole at y 87.17 (was 88.00)
- **MK-28e:** bracket foot z -31.7 to -25.35 (was -25.7), to y +19.5 (was +18); upright 6.35 thick; outer corner R12.7
- **MK-29b:** MK-29b Ø24.60 (was 24.80)
- **MK-29d:** inserts 6.35 tall (z 7-13.35), were 7.0
- **MK-30:** cup top at z 20.70 (machined 21.7); outer corners follow the deck cut-out (the machined R1 corners stand
  0.6 mm outside it)

## Hours and calendar days saved

**Hours.** [`hours_flat.py`](hours_flat.py) starts from each piece's hours in
[`../fab/out/hours.json`](../fab/out/hours.json). Those are PR 266's allowances as `fab/hours.py` applies them: CAM,
setups, machine time and deburring, each as low, expected and high. It then recounts the redesigned pieces:

- **A flat piece** takes 0.5 h for its flat pattern and drawing (`fab/hours.py`'s allowance for a sheet part), plus 0.1
  h for each further layer. Receiving, deburring and inspection take 0.25 h, plus 0.05 h for each further piece. Then
  comes the hand work its record lists, such as a counterbore on the drill press, stacking and bonding layers, or
  dropping in square nuts.
- **A simplified piece**, or one that stays machined in a simpler version, takes `fab/hours.py`'s formula on the setups
  left, plus its hand work. Its machine time is scaled by the share of setups left. That part is an estimate, because no
  program was re-posted.

| State | Pieces (flat) | Machined, low / expected / high h | With the flat parts, low / expected / high h | Saved, low / expected / high h |
|---|---|---|---|---|
| S1 | 10 (7) | 19.4 / 45.9 / 63.0 | **10.4 / 11.2 / 13.0** | 9.0 / 34.7 / 50.0 |
| S2 | 7 (4) | 14.9 / 27.8 / 43.3 | **11.1 / 13.8 / 20.7** | 3.8 / 14.0 / 22.6 |
| FT-0 | 14 (4) | 31.6 / 58.7 / 95.5 | **28.6 / 38.4 / 62.2** | 3.0 / 20.3 / 33.3 |
| FT-1 | 9 (5) | 15.4 / 32.9 / 46.5 | **10.4 / 12.4 / 15.0** | 5.0 / 20.5 / 31.5 |
| FT-1T3 | 22 (5) | 44.2 / 90.0 / 139.4 | **39.8 / 58.1 / 89.6** | 4.4 / 31.9 / 49.8 |
| **FT-1, cumulative (first coupons)** | 40 (20) | 81.3 / 165.4 / 248.2 | **60.6 / 75.8 / 110.9** | **20.7 / 89.6 / 137.3** |
| FT-1 + the T3 bed | 62 (25) | 125.5 / 255.4 / 387.6 | **100.4 / 133.9 / 200.4** | **25.1 / 121.5 / 187.2** |

The flat parts halve FT-1's in-house hours to its first coupons: 165 → 76 h expected (81 → 61 low, 248 → 111 high). The
biggest share of what is left, 34 of the 76 h, is the 9 pieces up to FT-1 that stay machined: the well block and its
Macor standoffs, the heater plate, the rod, the gland, the beam tube, the lens collar, the C-mount wedges and the
collimator clamp.

**Calendar days.** [`plan_flat.py`](plan_flat.py) runs `fab/plan.py`'s shop model unchanged. One to three people both
program and cut, 8 h a working day, and each piece waits for its stock. Each state's finish day then goes into the
progression network ([`../cad/ft_progression.py`](../cad/ft_progression.py), scenario A), which gives the milestones.
The flat pieces' CAM is done on day 0, and the vendor's parts arrive on working day 3. OSH Cut's Priority Rush, priced
for the whole FT-1 set in one cart, ships 2 business days after the order, and a day in transit is added. Dates count
from the orders going out on Monday, Dec 14. They skip weekends and the holidays BYU lists: Dec 24-25, Dec 31, Jan 1,
and Martin Luther King Jr. Day on Jan 18, which is assumed.

| Hours | People | FT-1's pieces done, working day: machined -> **flat** | FT-0 first tracks, weeks (early / late end): machined -> **flat** | FT-1 first coupons, weeks (early / late end): machined -> **flat** |
|---|---:|---|---|---|
| low | 1 | 10.2 -> **7.6** | 2.2 / 4.6 -> **1.9 / 4.6** | 3.5 / 6.6 -> **3.0 / 6.6** |
| low | 2 | 5.2 -> **4.3** | 1.8 / 4.6 -> **1.8 / 4.6** | 2.8 / 6.6 -> **2.8 / 6.6** |
| low | 3 | 5.1 -> **4.0** | 1.8 / 4.6 -> **1.8 / 4.6** | 2.8 / 6.6 -> **2.8 / 6.6** |
| expected | 1 | 20.7 -> **9.5** | 3.9 / 4.6 -> **2.2 / 4.6** | 5.5 / 6.9 -> **3.4 / 6.6** |
| expected | 2 | 10.6 -> **4.9** | 2.3 / 4.6 -> **1.8 / 4.6** | 3.5 / 6.6 -> **2.8 / 6.6** |
| expected | 3 | 7.1 -> **3.9** | 1.8 / 4.6 -> **1.8 / 4.6** | 2.9 / 6.6 -> **2.8 / 6.6** |
| high | 1 | 31.0 -> **13.8** | 5.6 / 6.2 -> **3.0 / 4.6** | 7.6 / 9.0 -> **4.2 / 6.6** |
| high | 2 | 15.9 -> **7.2** | 3.2 / 4.6 -> **1.8 / 4.6** | 4.6 / 6.6 -> **3.0 / 6.6** |
| high | 3 | 10.8 -> **5.0** | 2.3 / 4.6 -> **1.8 / 4.6** | 3.5 / 6.6 -> **2.8 / 6.6** |

| Hours | People | FT-1 first coupons, machined (early / late end) | with the flat parts | Calendar days saved (early / late end) |
|---|---:|---|---|---|
| low | 1 | Tue Jan 12 / Wed Feb 3 | **Fri Jan 8 / Wed Feb 3** | 4 / 0 |
| low | 2 | Thu Jan 7 / Wed Feb 3 | **Wed Jan 6 / Wed Feb 3** | 1 / 0 |
| low | 3 | Thu Jan 7 / Wed Feb 3 | **Wed Jan 6 / Wed Feb 3** | 1 / 0 |
| expected | 1 | Wed Jan 27 / Fri Feb 5 | **Mon Jan 11 / Wed Feb 3** | 16 / 2 |
| expected | 2 | Tue Jan 12 / Wed Feb 3 | **Wed Jan 6 / Wed Feb 3** | 6 / 0 |
| expected | 3 | Thu Jan 7 / Wed Feb 3 | **Wed Jan 6 / Wed Feb 3** | 1 / 0 |
| high | 1 | Wed Feb 10 / Fri Feb 19 | **Fri Jan 15 / Wed Feb 3** | 26 / 16 |
| high | 2 | Wed Jan 20 / Wed Feb 3 | **Fri Jan 8 / Wed Feb 3** | 12 / 0 |
| high | 3 | Tue Jan 12 / Wed Feb 3 | **Wed Jan 6 / Wed Feb 3** | 6 / 0 |

With two people, FT-1's made pieces are ready on working day 4.9 instead of 10.6. At the early end of every range, first
coupons move from Tue Jan 12 (working day 17.5) to **Wed Jan 6 (working day 14.0)**. With one person they move from Wed
Jan 27 (day 27.7) to Mon Jan 11 (day 16.9). At the late end, with every order, approval and assembly step at the long
end of its range, nothing moves: the approvals set that date, not the shop. A slower OSH Cut option puts the shop back
on the critical path. With two people at the expected hours, Expedited puts the parts in hand on day 4 and the coupons
on day 14.6; Standard puts the parts in hand on day 5 and the coupons on day 15.4; Standby, which OSH Cut offered only
for some parts alone and not for the set, puts the parts in hand on day 14 and the coupons on day 24.4.

## Quotes

Read on 2026-12-11 between 02:48 and 04:01 UTC, which is the evening of Dec 10 in Utah. No account was made and nothing
was ordered. Every row is in [`../quotes/quotes.csv`](../quotes/quotes.csv): part, site, process, material, quantity,
price, lead time, option and the time it was read. [`../quotes/README.md`](../quotes/README.md) says how each site was
read, and holds the screenshots and OSH Cut's API replies.

**The flat parts as one order.** Each part is at its quantity, spares included. The ship dates are the vendor's own,
counted from the evening the quotes were read, so add the days to the actual order day.

| Set | Site | Option | Price | Lead time as shown |
|---|---|---|---:|---|
| FT-1 flat set (S1..FT-1) | OSH Cut | Priority Rush | $2,285.82 | Ships in 2 business days (Dec 14) |
| FT-1 flat set (S1..FT-1) | OSH Cut | Expedited | $2,128.08 | Ships in 3 business days (Dec 15) |
| FT-1 flat set (S1..FT-1) | OSH Cut | Standard | $1,576.44 | Ships in 4 business days (Dec 16) |
| FT-1T3 flat set | OSH Cut | Priority Rush | $509.99 | Ships in 2 business days (Dec 14) |
| FT-1T3 flat set | OSH Cut | Expedited | $464.98 | Ships in 3 business days (Dec 15) |
| FT-1T3 flat set | OSH Cut | Standard | $300.02 | Ships in 4 business days (Dec 16) |

**One part at a time.** OSH Cut also priced each part alone at every option. A part ordered alone carries OSH Cut's
order-level charge: Priority Rush costs $210 more than Standard, and Expedited $165 more, whether the part is a $5 shim
or a $200 plate. An order pays that once, which is why the set price is the one to compare.

**The machined parts.** Xometry asked for an e-mail address after the upload, before showing any price, so it was
stopped there. SendCutSend's instant CNC quote needs no login and machines 6061-T6 only. It priced the pieces below from
their STEP files, at one option with an "arrives as soon as" date, counted from the evening of Dec 10. **No tolerances,
fits or threads were given**, so these are prices for the shapes. The pieces that stay machined do so for their fits,
which need a drawing and a quote request, at Xometry or elsewhere. The pieces marked flat were priced as machined parts
before they were redrawn, to compare.

| Piece | Now | Qty 1 | At the quantity needed | Arrives as soon as |
|---|---|---:|---|---|
| MK-01 | flat | $827.10 |  | Tue, Dec 22 |
| MK-02a | machined, simplified | $400.51 |  | Tue, Dec 15 |
| MK-03 | stays machined | $410.52 |  | Tue, Dec 15 |
| MK-04 | stays machined | $219.80 |  | Tue, Dec 15 |
| MK-05 | machined, simplified | $684.64 | $1,603.30 for 10, $1,758.68 with a spare | Mon, Dec 21 |
| MK-07 | stays machined | $155.49 |  | Tue, Dec 15 |
| MK-09a | flat | $352.48 |  | Thu, Dec 17 |
| MK-09c | machined, simplified | $313.04 | $609.04 for 4, $660.85 with a spare | Tue, Dec 15 |
| MK-09d | flat | $221.44 |  | Thu, Dec 17 |
| MK-09e | flat | $278.56 | $457.08 for 3, $540.04 with a spare | Tue, Dec 15 |
| MK-09f | flat | $153.73 |  | Thu, Dec 17 |
| MK-10c | stays machined | $715.28 |  | Thu, Dec 17 |
| MK-15c | machined, simplified | $381.62 |  | Tue, Dec 15 |
| MK-18a | flat | $225.79 |  | Tue, Dec 15 |
| MK-19 | machined, simplified | $168.51 | $276.75 for 3, $328.68 with a spare | Tue, Dec 15 |
| MK-20c | stays machined | $101.67 | $166.50 for 3, $199.00 with a spare | Tue, Dec 15 |
| MK-22a | flat | $166.92 |  | Tue, Dec 15 |
| MK-22b | stays machined | $384.63 |  | Tue, Dec 15 |
| MK-24 | stays machined | $443.78 |  | Tue, Dec 15 |
| MK-25 | stays machined | $270.49 |  | Tue, Dec 15 |
| MK-26 | machined, simplified | $230.58 | $445.68 for 4, $484.80 with a spare | Tue, Dec 15 |
| MK-27a | stays machined | $406.59 |  | Tue, Dec 15 |
| MK-27c | stays machined | $371.59 |  | Wed, Dec 16 |
| MK-29a | stays machined | $396.59 |  | Tue, Dec 15 |
| MK-29b | machined, simplified | $639.04 | $1,499.00 for 10, $1,644.39 with a spare | Mon, Dec 21 |
| MK-29c | stays machined | $139.71 |  | Tue, Dec 15 |

Not priced there: the pieces in Macor (MK-03s, MK-24s), 304 tube (MK-06a, MK-06c, MK-06d), PEEK (MK-27b, MK-27d),
because SendCutSend's CNC machines 6061-T6 only; MK-10a, whose STEP file it read as an assembly. They need Xometry,
which stopped at its e-mail gate, or another shop.

## The 3-week schedule

![FT-1 with flat parts: the tasks to first coupons on working days and dates, critical path outlined](img/schedule-3wk.png)

[`schedule_flat.py`](schedule_flat.py) draws every task in the progression network that leads to FT-1's first
coupons. The shop's finish days come from `plan_flat.py` (expected hours, two people), and the flat parts arrive on
working day 3. Each bar is a task's early end. The thin line runs on to its late end, where every order, approval
and assembly step sits at the long end of its range. Outlined bars are the critical path at the early end. Grey bands
mark the holidays, and the dashed line is 3 calendar weeks after the orders go out.

**What ships when.** The orders go out on Monday, Dec 14. Dates are when each item is done or in hand, at the early end,
with the late end in brackets.

| Date | What |
|---|---|
| Mon Dec 14 | Orders out: the flat parts at OSH Cut (Priority Rush, $2,286 for the set, ships 2 business days after the order), the 0.030 in. 304 hopper walls and the M2-tapped cord-clamp plates at SendCutSend, and McMaster stock for the machined pieces. Also argon, safety parts, the window and cover slides, the stages, the RTC4 card and PC, the used optics chain and the O2 analyzers. The LSO registration, the EHS review and the 208/240 V circuit are requested. |
| Tue Dec 15 (Fri Dec 18) | Argon cylinder and regulator, eyewear and safety parts, window, cover slides, beam dump |
| Wed Dec 16 (Dec 22-29) | RTC4 card and PC (Dec 22), the enclosure (Dec 23), the stages (Dec 29), the used optics chain (Dec 23). OSH Cut ships the flat parts. |
| Thu Dec 17 | The flat parts are in hand. The O2 analyzers arrive (Dec 29). |
| Fri Dec 18 (Thu Jan 7) | The LSO registration and SOP and the EHS review are done, at the network's shortest (5 working days). FT-0's and FT-1's machined pieces are done in the shop (two people, expected hours). |
| Tue Dec 22 (Wed Jan 13) | S1: guide-laser and scanner checks |
| Wed Dec 23 (Fri Jan 15) | S2: full power into the dump |
| Mon Dec 28 (Wed Jan 20) | FT-0: first tracks |
| Mon Jan 4 (Wed Jan 27) | FT-1: powder layers (dose, spread, pads) |
| **Wed Jan 6** (Wed Feb 3) | **FT-1: first coupons** |

**The critical path** at the early end is the LSO registration and SOP (5 working days) → S1 guide-laser and scanner
checks (2) → S2 full power into the dump (1) → FT-0 first tracks (1) → FT-1 powder layers (3) → first coupons (2). That
is 14 working days. At the late end it is the same chain at its long end: 33 working days, Feb 3. **The parts are no
longer on it, but only just.** With two people, FT-0's pieces are done on day 4.2 and FT-1's on day 4.9. FT-0's could
finish 0.8 days later, and FT-1's 2.1 days later, before the coupons moved. In the machined version FT-1's pieces were
done on day 10.6, which put the shop on the critical path. With one person, the shop is still critical: FT-0's pieces
are done on day 7.9, and first coupons come on day 16.9 (Mon Jan 11).

**The execution plan** ([`../execution-plan.md`](../execution-plan.md) §4), written the same day by another run, adds
steps this network doesn't model. The used laser gets an emission check inside its 30-day return window. Before powder,
the fire code wants an additive-manufacturing permit, a dust hazard analysis, and possibly a UL 2011 field evaluation.
With those steps, it puts first coupons in week 5, the week of Jan 18. Both analyses agree that the made parts are off
the critical path once they are cut flat or sent out.

**What's still missing to make first coupons by week 3:**

1. **Working days.** Three calendar weeks from Dec 14 hold 11 BYU working days (Dec 24-25 and Dec 31-Jan 1 are
   holidays), and the shortest path is 14. To have coupons by Fri Jan 1, either work the four holiday days (coupons Thu
   Dec 31), or take 3 working days off the path. The only link that can start early is the first one: the LSO
   registration and the EHS review can be requested today, Dec 11, which saves 1 day.
2. **The approvals.** The LSO registration and SOP, and the EHS review for Al powder, head the critical path. At their
   long end (15 working days) they alone push coupons to Feb 3. Neither has been requested; the requests are written in
   [`../day0/`](../day0/README.md). The fire code's additive-manufacturing permit, with its dust hazard analysis and a
   possible UL 2011 field evaluation, is the largest unknown in the execution plan.
3. **The 208/240 V circuit for the laser** (3-15 working days, a Physical Facilities work order). It gates S1 with the
   LSO, and at its long end it is as late as the approvals.
4. **The laser and the other long-lead buys.** The eBay listing for the laser ended on Dec 6. The same unit is on the
   seller's own store, and a person has to phone to confirm it, according to the execution plan, which found no other
   used 300-500 W single-mode laser in stock in the US. A new IPG is 10-12 weeks. The scan head, RTC4 card, O2 analyzers
   and the two Zaber stages are not ordered either. Zaber is closed Dec 25, Dec 28 and Jan 1. The network's lead times
   for these were read on Nov 27-Dec 9.
5. **The orders for the parts.** OSH Cut's quotes needed no account, but an order does. The FT-1 set comes to $2,286 at
   Priority Rush, under BYU's $3,500 limit for one PCard purchase. The machined pieces need the shop: about 50 h for two
   people in the first week. Xometry, which could take some of them, stopped at its e-mail gate.
6. **OSH Cut's design check on the final files.** Every flat part passes except the two hopper walls b (MK-08b, MK-28b).
   Their 5 mm rivet flanges are too short for OSH Cut's 0.036 in. sheet and its 1.8 mm bend radius. All four hopper
   walls go to SendCutSend in 0.030 in., as drawn, and OSH Cut's set totals leave the walls b out. OSH Cut has no 0.031
   in. 304, so its totals still include the walls a (MK-08a, MK-28a) in 0.036. Taking them out saves a few dollars. The
   walls also have a fit problem to fix first (see Not done). OSH Cut doesn't tap M2, so the cord clamps' M2 plates
   (MK-08c-2, MK-28c-2) are in its totals untapped, and go to SendCutSend. Its other warnings are advisory: small holes,
   narrow features, bend radii set to its tooling, and missing bend relief on the hopper walls. MK-12's slot was widened
   after it was quoted, which adds about 2 cm of cut to a 217 mm part. [`../quotes/README.md`](../quotes/README.md) has
   every finding.

## What carries over to the full machine (PR 266)

PR 266's machine has 57 machined parts, 287-302 shop hours on its own allowances (`analysis/out/machining/hours.csv`).
FT-1's moves apply to its plates and brackets, not to its chamber:

- **Go flat by the same moves.** Their hours on PR 266's allowances: 57.8 h together, about 3.5-5 h each; flat, about
  0.75 h each.
  - Laser-cut plates, tapped and countersunk on OSH Cut, as FT-1's deck, gantry plates and stage plates: the Z mounting
    flange, the zero-point module plates (10 mm), the galvo riser plate (5 mm, its Ø56 bore cut), the overflow-jar
    sensor bracket (6 mm), the recoater motor bracket, the Z sensor bracket, the AprilTag plates.
  - The field-stop aperture: the Ø41 passive beam limit is a profile, which is what a laser cuts best.
  - Bent 5052, as FT-1's angle brackets and carriage brackets: the door drive bracket (4 mm, "flanged") and the
    draw-latch brackets (a 6 mm plate on a foot).
  - Thin fins: the blade-cartridge grip fin (4 mm) and the overflow jar's grip fin.
  - Split clamps cut flat with their slit, as FT-1's cord clamps: the recoater sensor clamps.
- **A laser-cut blank, then one setup**, as FT-1's window ring and port rings:
  - the MIC-6 base plates (15 mm, 7.5-8.8 h each): SendCutSend cuts MIC-6 to 0.5 in. only, so they would be 12.7 mm, or
    stay;
  - the optics bridge (25 mm, 8.2 h): OSH Cut's 7075 goes to 1.0 in.;
  - the recoater arm, the module handle and the zero-point arms.
- **Stays machined, for the reasons FT-1's do:**
  - glands and sealing faces: the chamber body, floor plate, lid, door, window flange and retaining ring, cover-slide
    drawer, metering base, reservoir lid, camera viewport, overflow funnel block, bearing housing, spacer ring;
  - fits: the build module, gland plate, heater block, build plate, piston head;
  - turned parts: the rod, rod end, Macor rings, beam tubes;
  - a thread: the f-theta adapter's M85 x 1.
- **The laminated nozzle and collector** (FT-1's MK-11a/b) could replace the gas slot and plenum that PR 266 machines
  into its chamber wall (setup C's inlet slot, 120 x 8). They would need their own CFD, as FT-1's do.

Together, about 20 of PR 266's 57 parts could go flat or to a cut blank. On PR 266's allowances that saves roughly 45-85
h of its 287-302 h, the 45 from the firm flat parts alone. This is an estimate: none of PR 266's parts was redrawn here.

## Files and re-running

| File | What it is |
|---|---|
| [`flat_a.py`](flat_a.py), [`flat_b.py`](flat_b.py) | the flat parts: build, DXF, STEP, containment, `world_parts()` for the assembly, and each module's own checks |
| [`ft_flat.py`](ft_flat.py) | the runner: `export` (both modules), `checks` (`ft_checks.py`'s full run with the flat parts swapped in), `hours`, `plan` |
| [`hours_flat.py`](hours_flat.py) | shop hours per piece and per state, machined and flat, on `fab/hours.py`'s allowances |
| [`plan_flat.py`](plan_flat.py) | `fab/plan.py`'s calendar with the flat hours and the quoted vendor day, at both ends of the network's ranges |
| [`schedule_flat.py`](schedule_flat.py) | the 3-week Gantt chart and the dates |
| [`tables_flat.py`](tables_flat.py) | this README's part-by-part table |
| [`out/flat_a.md`](out/flat_a.md), [`out/flat_b.md`](out/flat_b.md), `out/flat_*.json` | every piece's record: layers, holes, taps, countersinks, bends, hardware, hand work, DFM notes, containment, model change |
| [`out/dxf/`](out/dxf/), [`out/step/`](out/step/), [`out/step-machined/`](out/step-machined/) | flat patterns, as-made STEP files, and the machined pieces' STEP files |
| [`out/checks/`](out/checks/) | `ft_checks.py`'s outputs with the flat parts in, and the swap log |
| [`out/hours_flat.md`](out/hours_flat.md), `.csv`, `.json` | hours by state and by piece |
| [`out/plan_flat.md`](out/plan_flat.md), [`out/schedule_flat.md`](out/schedule_flat.md), `.json` | the calendar tables |
| [`img/schedule-3wk.png`](img/schedule-3wk.png) | the Gantt chart |
| [`../quotes/`](../quotes/README.md) | the quotes: `quotes.csv`, screenshots, OSH Cut's API replies and DFM findings |

Python 3.12 with CadQuery 2.x, shapely, rtree, python-fcl and networkx (the same environment as `../cad/` and
`../fab/`). Run from the repository root:

```
python desktop-lpbf/fast-track/flat/ft_flat.py export    # flat_a.py and flat_b.py: DXF, STEP, JSON, MD
python desktop-lpbf/fast-track/flat/ft_flat.py checks    # ft_checks.py with the flat parts (about 15 min)
python desktop-lpbf/fast-track/flat/hours_flat.py
python desktop-lpbf/fast-track/flat/plan_flat.py         # reads ../quotes/quotes.csv for the vendor day
python desktop-lpbf/fast-track/flat/schedule_flat.py     # [low|exp|high] [people]; default exp 2
python desktop-lpbf/fast-track/flat/tables_flat.py
```

## Not done, and what is uncertain

- **No order, no account.** Xometry asked for an e-mail address after the upload, before any price, and SendCutSend's
  expedited options sit behind its checkout contact form. Both were stopped there, as asked. **Which account should be
  used for Xometry, and for SendCutSend's checkout?**
- **Nobody at a vendor has seen a drawing.** The design checks are OSH Cut's automated ones, run through its public API,
  plus SendCutSend's configurator warnings.
- **The hopper walls b still fail OSH Cut's flange check.** #349 shortened wall b's panel by 2t, so its end flanges
  now nest inside wall a's end walls, and #413 (2026-12-12) re-made the four hopper walls' bent STEPs: `fold_wall()`
  had folded each wall from the hopper's full width rather than its own panel, so the STEPs didn't match the DXFs. It
  also re-cut MK-08 to a 1.5 mm slit with its lips 1.0 mm up, with lip flats that fold to it (`parts.py` `lip_fold()`;
  [`../cad/README.md`](../cad/README.md#the-ø40-hoppers-slit-and-shutter-413-2026-12-12)). Making the walls b
  OSH-ready would mean longer flanges and moved rivet holes; they go to SendCutSend in 0.030 in. 304 as they are
  (item 6 above).
- **The laminated parts need a trial piece:** the bonded cup frames (MK-16, MK-30), the nozzle and collector stacks
  (MK-11a/b), and the cord clamps. Their gaps come from sheet thicknesses, with the vendors' ±0.25 mm tolerance.
- **No CFD covers the flat Ø40 gas parts** (MK-11a/b). The slot is 4.06 ±0.25 mm tall where the machined one was 4.00
  ±0.05. The Ø40 nozzle had no CFD in its machined form either. The T3 bed's nozzle and collector (MK-27a/c) stay
  machined because their CFD was run on the machined internals.
- **The bend radii are assumed.** OSH Cut sets its own, and the as-bent parts differ from the STEP files by as much. On
  the 1/4 in. 304 carriage brackets (MK-08e, MK-28e) it is 11.2 mm where 6.35 is drawn. The shield's slot now allows for
  that, but OSH Cut works out the flat length from the STEP, so check the bend line on its drawing before ordering. On
  3/16 in. 5052 it is 4.01 mm where 4.78 was drawn.
- **The simplified pieces' hours are scaled,** from the share of setups left. No program was re-posted, and there are no
  new setup sheets or drawings.
- **`ft_model.py` is unchanged.** The flat parts enter the checks through `ft_flat.py`'s swaps. The dimension changes
  listed above are not in the model.
- **Holidays:** BYU's come from a third-party calendar (acadcalendar.com), and Martin Luther King Jr. Day is assumed.
  OSH Cut's holiday schedule was not read.
- **The other orders' lead times** (stages, optics chain, O2 analyzers, RTC4) are the network's, from reads on Nov
  27-Dec 9. They were not re-read today.
- **FT-1V's 14 pieces** were not studied.
- **The carry-over to PR 266 is an estimate.** None of PR 266's parts was redrawn.
