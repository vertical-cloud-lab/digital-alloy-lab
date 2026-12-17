# The every-step video's chapter 3 findings, answered from the BOM

PR 477's every-step video (`../video/every-step/GAPS.md`, chapter 3, Assembly) found two kinds of gap that this BOM has to answer. It found 183 holes in our own parts with no screw in them, and joints whose torque is still "snug". This file takes them in turn. `gaps.py` writes it from `holes-resolved.csv` and `gaps-ch3.csv`, and checks the first against the model.

## 1. The 183 empty holes in our made parts

`holes.py` reads the assembled FT-1 model and found 183 holes in made parts with nothing in them. `holes-resolved.csv` takes each group (a part and a hole diameter) back to the piece's hole table in `fab/parts.py` and says what goes in it. `gaps.py` checks that the table covers every one of the 183 holes, and that every screw it names is ordered on a line.

| what the hole needs | holes |
|---|---|
| a screw the BOM already counts from the hole table; the model doesn't draw it | 94 |
| a screw drawn in the same model part (holes.py doesn't match a part against its own holes) | 4 |
| a screw, now longer (the rod-end block's M6 x 35 is now x 40) | 8 |
| a screw added in this pass (MK-22a's lower 2 counterbores) | 4 |
| no screw: a heater, thermocouple, tube, post or set screw point goes in it | 11 |
| no screw: MK-27's gas distributor and baffle holes | 56 |
| no screw on FT-1: FT-0's lead terminal bracket taps | 2 |
| flagged: the design doesn't say yet (MK-22a's cage-rod holes) | 4 |
| **total** | **183** |

So 110 of the 183 holes take a screw. The BOM already counted the screws for 106 of them, from the hole tables, even where the model draws none. This pass makes 4 of those screws longer (M6 x 35 to x 40) and adds 2 M4 screws, each with a standoff, for the other holes. Of the rest, 56 are gas holes and 11 hold another part. 2 are FT-0's taps, which FT-1 leaves empty, and 4 wait on a design decision.

Flags raised while resolving them:

- **MK-22a's cage-rod holes (4 x Ø6.1):** nothing joins the CCM1-P01 cube to the plate (#407). Decide on short ER rods with M3 set screws from the plate's edge, or bonding; nothing is ordered for it yet.
- **MK-22a's counterbores:** the BOM now orders 4 screws and 4 standoffs for the plate's 4 holes. The mirror block's pattern was drawn from listing photos, so measure the block before the plate is made.
- **MK-15c's screws:** the hole table calls M6 x 35, which engages 1.6 mm of the stage platform's thread. The BOM now orders M6 x 40 (Bolt Depot 22525, 316). Change the callout, and check the platform's thread depth.
- **MK-04's set screw (hole D):** an M3 x 8 in a 9 mm thread stops about 4.5 mm short of the rod. MK-25's "thread to the socket, M3 x 12" is the pattern to copy. Nothing is reordered until the drawing changes.
- **MK-31, the dump stand,** has no `fab/parts.py` entry or drawing, so its countersink and its M6 x 30's reach are unchecked.
- **B5's plate** is missing the 2 M6 taps under its brackets' legs (the screws are counted).

| id | part | Ø mm | holes | hole table | what goes in | resolution | BOM line | note |
|---|---|---|---|---|---|---|---|---|
| B5 | Fiber mast: two more 80/20 30-4302 brackets on the plate, its M8 x 25 flat head (B5) | 6.81 | 4 | (bought 30-4302s) | the two brackets' M6 holes: 2 legs on B5's plate, 2 on the mast | drawn in the same part | Bolt Depot 6644 M6 x 12 button head (4, frame.csv) + 80/20 13117 T-nuts for the mast legs | the 4 screws are drawn inside this same model part, which holes.py doesn't match against its own holes; the plate's 2 M6 taps are missing from B5's drawing (frame-holes B5 C) |
| MK-03 | Well block, Ø40.00 bore (MK-03) | 2.5 | 11 | MK-03 C (4), D (2), E (2), F (3) | M3 taps | counted, not drawn | C: Bolt Depot 22476 M3 x 35 SHCS 316 (4, up through the Macor standoffs); D: Bolt Depot 24894 M3 x 14 SHCS 316 (2, slot nozzle MK-11a); E: Bolt Depot 6382 M3 x 16 SHCS (2, exhaust collector MK-11b); F: McMaster 92290A113 M3 x 8 SHCS 316 (3, the Ø25 sleeve MK-29a, Ø25 bed only) |  |
| MK-04 | Heater plate Ø39.8 x 24 (MK-04) | 1.6 | 3 | MK-04 C | M2 taps for the substrate | counted, not drawn | Bolt Depot 24863 M2 x 8 flat head 316 (3) | the substrate disc's table (MK-05 A) says M2 x 4, which can't reach through the 6 mm disc; the BOM orders x 8 |
| MK-04 | Heater plate Ø39.8 x 24 (MK-04) | 2.5 | 1 | MK-04 D | M3 tap for the dog-point set screw onto the piston rod | counted, not drawn | Bolt Depot 25701 M3 x 10 set screw, dog point (1), once hole D is tapped to the socket | FLAG (reach): the 9 mm thread stops about 4.5 mm short of the rod, so no screw reaches it; tap it through to the socket, as MK-25 E is, then an M3 x 10 dog point sits 4.5-5.5 mm below the OD with its dog in the dimple (issue 485, fasteners/schedule.csv DOG40) |
| MK-05 | Substrate disc Ø39.8 x 6 (MK-05) | 2.4 | 3 | MK-05 A | M2 countersunk through holes | counted, not drawn | Bolt Depot 24863 M2 x 8 flat head 316 (the same 3 screws as MK-04 C) |  |
| MK-06 | Piston rod (MK-06) | 2.5 | 1 | MK-06a-d A | the dimple the heater plate's set screw point enters | no screw: another part fills it | (MK-04 D's set screw) |  |
| MK-07 | Rod gland plate, 2 O-rings (MK-07) | 2.5 | 2 | MK-07 B | M3 taps for FT-0's lead terminal bracket MK-17b | unused on FT-1 | Bolt Depot 22468 M3 x 6 SHCS 316 (2, FT-0 only) | FT-1 has no MK-17b, so these two taps stay empty on FT-1 |
| MK-11 | Slot nozzle 45 x 4 mm (MK-11) | 6.4 | 1 | MK-11a A | socket for the 1/4 in. 316 feed tube, bonded or pressed in | no screw: another part fills it | (the feed tube and the epoxy line, gas-water.csv) | the model doesn't draw the tube's end in the socket |
| MK-12 | Stage shield (MK-12) | 3.4 | 3 | MK-12 sheet holes | M3 clearance holes in the shield's foot | counted, not drawn | McMaster 92290A113 M3 x 8 SHCS 316 (3, into MK-01 E) |  |
| MK-15 | Piston-stage bracket plate and riser (MK-15) | 4.2 | 4 | MK-15b A | M5 taps in the riser | counted, not drawn | McMaster 92290A228 M5 x 12 SHCS 316 (4, up from the bracket plate) |  |
| MK-15 | Piston-stage bracket plate and riser (MK-15) | 5.5 | 4 | MK-15a B | M5 through holes in the bracket plate | counted, not drawn | McMaster 92290A228 M5 x 12 SHCS 316 (the same 4) |  |
| MK-15 | Piston-stage bracket plate and riser (MK-15) | 9.5 | 4 | MK-15a B | their counterbores | counted, not drawn | McMaster 92290A228 M5 x 12 SHCS 316 (the same 4) |  |
| MK-15 | Piston-stage bracket plate and riser (MK-15) | 5.0 | 4 | MK-15b B | M6 taps for the X-VSR20A's base | counted, not drawn | Bolt Depot 22523 M6 x 30 SHCS 316 (4) | length from the stage's 20 mm base plus 10 into the 12 mm thread |
| MK-15 | Rod-end block: clamp, lead pocket, AE face (MK-15) | 6.6 | 4 | MK-15c A | M6 through holes to the X-VSR20A platform | screw changed in this pass | M6 x 40 SHCS 316 (4), in place of the table's M6 x 35 | the 40 mm block less the c'bore leaves 33.4 under the head, so an M6 x 35 engages only 1.6 mm of thread; x 40 engages 6.6. Check the platform's thread depth on Zaber's drawing, and change MK-15c's callout |
| MK-15 | Rod-end block: clamp, lead pocket, AE face (MK-15) | 11.0 | 4 | MK-15c A | their counterbores | screw changed in this pass | M6 x 40 SHCS 316 (the same 4) |  |
| MK-15 | Rod-end block: clamp, lead pocket, AE face (MK-15) | 2.5 | 1 | MK-15c C | M3 tap for the AE hold-down's tab screw | counted, not drawn | Bolt Depot 22468 M3 x 6 SHCS 316 (1, MK-15d) |  |
| MK-19 | Camera port ring: MK-19b block bored 33.9 deg off vertical (MK-19) | 3.4 | 4 | MK-19b (manual) | M3 through holes to the door | counted, not drawn | McMaster 92290A115 M3 x 10 SHCS 316 (4) + Bolt Depot 4792 M3 nylon-insert lock nut (4) | the door's matching holes are drilled by hand |
| MK-19 | Camera port ring: MK-19b block bored 33.9 deg off vertical (MK-19) | 6.0 | 4 | MK-19b (manual) | their counterbores | counted, not drawn | (the same 4 screws) |  |
| MK-20 | Camera post, foot and swivel clamp: MK-20a, TR30/M, SWC/M, TR30/M arm, AP25E6M (MK-20) | 12.76 | 2 | (Thorlabs SWC/M) | the swivel clamp's two Ø12.7 post bores | no screw: another part fills it | (the post and the arm, drawn in the same part) | holes.py doesn't match a part against its own holes |
| MK-20 | Camera post, foot and swivel clamp: MK-20a, TR30/M, SWC/M, TR30/M arm, AP25E6M (MK-20) | 6.1 | 2 | MK-20a (lathe) and the post's M6 tap | the foot's M6 tap and the post's bottom M6 tap | counted, not drawn | M6 x 10 cup-point set screw, 18-8 (1, monitoring-safety.csv, fixed) | nothing in the model joins the two taps; the BOM adds the set screw |
| MK-20 | Camera post, foot and swivel clamp: MK-20a, TR30/M, SWC/M, TR30/M arm, AP25E6M (MK-20) | 6.1 | 1 | (Thorlabs TR30/M arm) | the arm's bottom M6 tap | no screw: another part fills it | (the AP25E6M adapter's M6 end, drawn in the same part) |  |
| MK-20 | Camera post, foot and swivel clamp: MK-20a, TR50/M, SWC/M, TR30/M arm, AP25E6M (MK-20) | 12.76 | 2 | (Thorlabs SWC/M) | the swivel clamp's two Ø12.7 post bores | no screw: another part fills it | (the post and the arm, drawn in the same part) | holes.py doesn't match a part against its own holes |
| MK-20 | Camera post, foot and swivel clamp: MK-20a, TR50/M, SWC/M, TR30/M arm, AP25E6M (MK-20) | 6.1 | 2 | MK-20a (lathe) and the post's M6 tap | the foot's M6 tap and the post's bottom M6 tap | counted, not drawn | M6 x 10 cup-point set screw, 18-8 (1, monitoring-safety.csv, fixed) | nothing in the model joins the two taps; the BOM adds the set screw |
| MK-20 | Camera post, foot and swivel clamp: MK-20a, TR50/M, SWC/M, TR30/M arm, AP25E6M (MK-20) | 6.1 | 1 | (Thorlabs TR30/M arm) | the arm's bottom M6 tap | no screw: another part fills it | (the AP25E6M adapter's M6 end, drawn in the same part) |  |
| MK-21 | Light port ring and window (MK-21, MON2) | 3.4 | 4 | MK-21a (manual) | M3 through holes to the box wall | counted, not drawn | McMaster 92290A115 M3 x 10 SHCS 316 (4) + Bolt Depot 4792 M3 nylon-insert lock nut (4) | the box walls (0.075 in. 304) are too thin to tap, hence the nuts |
| MK-21 | Light port ring and window (MK-21, MON2) | 6.0 | 4 | MK-21a (manual) | their counterbores | counted, not drawn | (the same 4 screws) |  |
| MK-21 | Light port ring and window (MK-21, MON3) | 3.4 | 4 | MK-21a (manual) | M3 through holes to the box wall | counted, not drawn | McMaster 92290A115 M3 x 10 SHCS 316 (4) + Bolt Depot 4792 M3 nylon-insert lock nut (4) | the box walls (0.075 in. 304) are too thin to tap, hence the nuts |
| MK-21 | Light port ring and window (MK-21, MON3) | 6.0 | 4 | MK-21a (manual) | their counterbores | counted, not drawn | (the same 4 screws) |  |
| MK-22 | Photodiode branch plate, 17 mm off the mirror block (MK-22a, MON4) | 4.5 | 2 | MK-22a B (upper 2) | M4 through holes on the 2 standoffs | counted, not drawn | McMaster 92290A144 M4 x 10 SHCS 316 (2) into 2 round M4 male-female standoffs, 17 mm (monitoring-safety.csv) | the standoffs are drawn, the screws aren't |
| MK-22 | Photodiode branch plate, 17 mm off the mirror block (MK-22a, MON4) | 8.0 | 2 | MK-22a B (upper 2) | their counterbores | counted, not drawn | (the same 2 screws) |  |
| MK-22 | Photodiode branch plate, 17 mm off the mirror block (MK-22a, MON4) | 4.5 | 2 | MK-22a B (lower 2) | M4 through holes with nothing behind them | screw added in this pass | 2 more M4 x 10 SHCS 316 and 2 more standoffs (estimate) | the plate is drilled for 4, so the BOM now orders 4 of each. FLAG: the mirror block's pattern was drawn from listing photos; measure its back face before the plate is made |
| MK-22 | Photodiode branch plate, 17 mm off the mirror block (MK-22a, MON4) | 8.0 | 2 | MK-22a B (lower 2) | their counterbores | screw added in this pass | (the same 2 added screws) |  |
| MK-22 | Photodiode branch plate, 17 mm off the mirror block (MK-22a, MON4) | 6.1 | 4 | MK-22a A | 30 mm cage-rod holes (Ø6 rods) | flag: design open | (none ordered) | since #407 the CCM1-P01 cube sits flush on the plate with nothing drawn joining them: short ER rods through these holes into the cube, held by M3 set screws from the plate's edge (not tabled), or bonded. Decide, then order the rods and set screws |
| MK-22b | Collimator adapter on the input plate's port (MK-22b) | 4.5 | 5 | MK-22b A (4), C (1) | M4 clearance: 4 to the input plate, 1 the clamp screw's clearance half | counted, not drawn | Bolt Depot 6394 M4 x 12 SHCS (5) |  |
| MK-22b | Collimator adapter on the input plate's port (MK-22b) | 3.3 | 1 | MK-22b B | M4 tap: the clamp screw's threaded half | counted, not drawn | Bolt Depot 6394 M4 x 12 SHCS (the 5th) |  |
| MK-24 | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 1.6 | 4 | MK-24 E (2), F (2) | M2 taps for the T3 nozzle and collector | counted, not drawn | Bolt Depot 6367 M2 x 16 SHCS (4, through MK-27b and MK-27d) |  |
| MK-24 | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 2.5 | 4 | MK-24 D | M3 taps for the Macor standoffs | counted, not drawn | Bolt Depot 22476 M3 x 35 SHCS 316 (4, up through the standoffs) |  |
| MK-24 | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 2.0 | 1 | MK-24 C | block thermocouple hole, 1/16 in. sheath | no screw: another part fills it | (a type K probe, MON6) | the model doesn't draw the probe in the hole |
| MK-25 | Heater plate 112 x 51 x 24 (MK-25) | 2.5 | 1 | MK-25 E | M3 tap for the dog-point set screw onto the rod | counted, not drawn | Bolt Depot 25701 M3 x 10 set screw, dog point (1) | x 10, not x 12: hole E has 10.5 mm of wall to the socket, so an x 12 would stand proud of the side face and jam the plate in its 112.20 x 51.20 bore (issue 485, fasteners/schedule.csv T3-DOG) |
| MK-25 | Heater plate 112 x 51 x 24 (MK-25) | 2.0 | 1 | MK-25 B | plate thermocouple hole | no screw: another part fills it | (a type K probe, MON6) |  |
| MK-27 | Exhaust collector 125 x 6 mm: baffle, rear manifold, two end ports (MK-27) | 3.0 | 25 | MK-27c A | 25 baffle holes, Ø3 at 5 mm pitch | no screw: gas holes | - |  |
| MK-27 | Slot nozzle 120 x 4 mm: plenum, 30-hole distributor (MK-27) | 1.5 | 30 | MK-27a A | 30 distributor holes, Ø1.5 at 4 mm pitch | no screw: gas holes | - |  |
| MK-27 | Slot nozzle 120 x 4 mm: plenum, 30-hole distributor (MK-27) | 6.6 | 1 | MK-27a C | feed bore to the plenum | no screw: gas holes | - |  |
| MK-29 | Heater plate Ø24.8 x 24 (MK-29) | 1.6 | 2 | MK-29c C | M2 taps for the substrate | counted, not drawn | Bolt Depot 24863 M2 x 8 flat head 316 (2) |  |
| MK-29 | Heater plate Ø24.8 x 24 (MK-29) | 2.5 | 1 | MK-29c D | M3 tap for the dog-point set screw | counted, not drawn | Bolt Depot 25699 M3 x 5 set screw, dog point (1) | x 5: hole D has 5.9 mm of wall to the socket; its top sits about 2-3 mm below the Ø24.8, and an x 8 would stand proud (issue 485, fasteners/schedule.csv DOG25) |
| MK-29 | Heater plate Ø24.8 x 24 (MK-29) | 1.7 | 1 | MK-29c B | thermocouple hole | no screw: another part fills it | (a type K probe, MON6) |  |
| MK-29 | Substrate disc Ø24.8 x 6 (MK-29) | 2.4 | 2 | MK-29b A | M2 countersunk through holes | counted, not drawn | Bolt Depot 24863 M2 x 8 flat head 316 (the same 2 as MK-29c C) |  |
| MK-29 | Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 (MK-29) | 3.4 | 3 | MK-29a A | M3 clearance through the flange | counted, not drawn | McMaster 92290A113 M3 x 8 SHCS 316 (3, up into MK-03 F) |  |
| MK-31 | Dump stand (MK-31) | 6.6 | 1 | (no fab/parts.py entry) | M6 clearance up into the beam dump's M6 tap | counted, not drawn | Bolt Depot 6690 M6 x 30 flat head (1) | FLAG: MK-31 has no fab/parts.py entry or drawing, so its countersink and the screw's reach (2 mm into the dump's 6.5 mm thread) are unchecked |

## 2. Chapter 3's gap banners, one by one

| BOM status | banners |
|---|---|
| matches the BOM | 31 |
| not a BOM item | 10 |
| flagged | 7 |
| changed in this pass | 2 |
| resolved in this pass | 1 |

| time | beat | step | gap | BOM status | what the BOM does |
|---|---|---|---|---|---|
| 0:54:42 | 3.0004 | The tools S1 to FT-1 calls for | Not set yet: a torque for any FT-1 joint (all are 'snug', an estimate) | flagged | Torque: none of FT-1's joints has a torque. gaps.md lists the snug joints by screw size and where they go, with the ones where torque matters most (seals, M2 and M3 threads in aluminum, set screws, the maple through-bolts). |
| 0:54:56 | 3.0005 | Torque: none given, so every screw is snug | Gap: torque specs for the frame, box, cassette and stages are not written down | flagged | As 3.0004: gaps.md's snug-joint table. |
| 0:55:34 | 3.0007 | The hand-operations check never ran on FT-1 | Not run on FT-1: the hand-operations and interference check (analysis/ops) | not a BOM item | The hand-operations and interference check (analysis/ops) has not been run on FT-1. |
| 0:58:17 | 3.0018 | First front post on its foot | Superseded since v4: #409 replaced these L feet with 5/8 in. foot plates (B2), shown later | matches the BOM | The BOM follows #409: B2's foot plates (2 plates, 8 x M8 x 80 through-bolts, M12 x 35 flat heads), no L feet. |
| 0:58:49 | 3.0020 | Second front post | Superseded since v4: #409's foot plates (B2) replace these L feet | matches the BOM | As 3.0018. |
| 1:02:15 | 3.0033 | The front cross-beam | Naming open (Edison fix 2): 13049 is an end-loading M8 nut; 30-2565 ships with 13025 slide-in nuts | matches the BOM | Ordered: 2 x 80/20 13049, the 45-series M8 slide-in T-nuts for the front knee braces' ends on the 45 posts. Each 30-2565 kit brings its own 2 x M8 x 16 SHCS, 2 washers and 2 x 13025 (80/20's page, read 2026-12-17). 13049 loads from a profile's end, so slide both into the posts before their ends are closed. |
| 1:02:23 | 3.0034 | Brace 1, built on the assembly table | v4 drives 16 M8 pivot screws; parts.csv E4 has 8 × M8 × 25 plus 8 × M6 SHCS into T-nuts | matches the BOM | The BOM follows the model and parts.csv E4: 8 x M8 x 25 SHCS (80/20 11-8525) into 8 end taps (30-7059), plus 6 x M6 x 18 (11-6518) and 2 x 75-3595 into T-nuts, so 8 M8 and 8 M6. v4's 16 M8 pivot screws is the video's error. |
| 1:04:38 | 3.0041 | Not in v4: eight base-frame knee braces (B10) | Not in v4's render: #409's B10 braces (parts.csv B10; PR 473 counts their screws) | matches the BOM | B10's 8 x 30-2565 kits bring all 16 M8 x 16 SHCS, washers and 13025 T-nuts; nothing else to order. |
| 1:05:09 | 3.0043 | Feet screwed to the bench (v4) | Superseded: #409 replaced the wood screws with through-bolts (B2) and hold-downs (B3) | matches the BOM | The BOM follows #409: through-bolts (B2) and hold-downs (B3), no wood screws. |
| 1:05:18 | 3.0044 | Front-post foot plates (B2), since #409 | Not in v4's render: #409's foot plates (parts.csv B2) | matches the BOM | Counted: B2's 2 plates, 8 x M8 x 80 hex bolts with fender washers and nylon-insert nuts, 2 x M12 x 35 flat heads, the brackets' M6 screws. |
| 1:05:34 | 3.0045 | Base-frame hold-downs (B3), since #409 | Size open: M6 × 60 bottoms in the 30-3030's core; PR 473's hole check says × 55 | matches the BOM | Ordered as M6 x 55 SHCS (Bolt Depot 6426), not x 60, which would bottom in the 30-3030's core. |
| 1:06:03 | 3.0047 | Laser chocks (B4), since #409 | Not in v4's render: #409's chocks (parts.csv B4, B8) | matches the BOM | Counted: B4's 8 x 1/4-20 x 3/4 and 4 x #10-24 x 5/8 button heads, into E-Z Lok inserts (B8). |
| 1:06:27 | 3.0049 | The cabinet stand, first pieces | Not in v4: the stand's screws. PR 473 counts 4 × M8 × 25 flat heads and 30 × M6 (B9) | matches the BOM | Counted: 4 x M8 x 25 flat heads (Bolt Depot 6700, into 4 end taps), 30 x M6 x 12 button heads (Bolt Depot 6644), 15 x 13117 T-nuts. |
| 1:06:45 | 3.0050 | The cabinet stand, last pieces | Not in v4: the stand's screws and T-nuts (C6b, B9) | matches the BOM | As 3.0049. |
| 1:06:58 | 3.0051 | Cabinet stand base plates (B9), since #409 | Not in v4's render; PR 473: 15 of the 30 M6 go into taps the plates' drawings lack | flagged | 15 of the 30 M6 x 12 go into M6 taps that B9's plate drawing lacks: add 4 + 4 + 4 + 3 taps to it. |
| 1:07:20 | 3.0053 | The cabinet onto its stand | Not in v4: the cabinet-to-stand bolts (C6b's cross-bar, #408). Glands and back panel: chapter 4 | matches the BOM | Counted: the cabinet's 2 x M6 x 12 SHCS (Bolt Depot 6417) with 2 fender washers into the cross-bar, and the table's own 16 T-nuts and M6 x 12 button heads (frame.csv, fixed lines). |
| 1:07:46 | 3.0054 | The fiber mast and its first brackets | Mast base plate (B5) and wall tie: chapter 5 | matches the BOM | Counted: B5's plate, 4 x M8 x 80 through-bolts, the M8 x 25 flat head into the mast, the wall tie's Unistrut channel, 2 x 1/2-13 bolts into P1010 spring nuts and 2 x 3/8 in. Titen HD anchors. |
| 1:08:04 | 3.0055 | The spare-fiber reel | Not drawn: the disc's 4 M6 holes to the mast (PR 473's hole check) | flagged | The 4 M6 screws are counted (in L12's M6 button heads); the disc's 4 holes are missing from its DXF: add them. |
| 1:08:32 | 3.0057 | The head's far-side support | Not in the model: the screws for MK-09's support plate and brackets | matches the BOM | Counted from MK-09f's hole table: 4 x M5 x 12 SHCS (Bolt Depot 6408) into the head; its two brackets (MK-09c) as in 3.0063. |
| 1:08:47 | 3.0058 | Photodiode branch: standoffs and plate | Open (PR 473): the plate's 4 M4 counterbores get 2 screws; the block's holes are estimated | changed in this pass | The plate's 4 counterbores now get 4 x M4 x 10 SHCS and 4 standoffs (2 drawn, 2 added as an estimate). Flag: measure the mirror block's back face before MK-22a is made. |
| 1:08:57 | 3.0059 | Photodiode branch: fold and cage | Not in the model: what joins the cube to the plate. The cage floats (check.md) | flagged | Design open: nothing joins the CCM1-P01 cube to MK-22a. Short ER rods through MK-22a's 4 Ø6.1 holes with M3 set screws from its edge, or bonding; nothing is ordered yet. |
| 1:09:06 | 3.0060 | Photodiode optics and detector | Floats in the model (check.md): the optics touch nothing within 1 mm | not a BOM item | The optics are ordered; their position in the model is a model fix. |
| 1:09:15 | 3.0061 | Collimator adapter and collimator | Not in the model: the adapter's screws (PR 473: its 6 holes are empty) | matches the BOM | Counted from MK-22b's hole table: 5 x M4 x 12 SHCS (Bolt Depot 6394), 4 into the input plate and the clamp screw. |
| 1:09:22 | 3.0062 | Head-plate top flange | Not in the model: the flange's screws to the cross-beams | matches the BOM | Counted from MK-09d's hole table: 4 x M6 x 20 SHCS (Bolt Depot 6419) into 4 drop-in T-nuts (13117), and 10 x M5 x 16 (Bolt Depot 6409) down into the plate and gussets. |
| 1:09:28 | 3.0063 | Head plate on the table: plate and brackets | Not in the model: screws for the brackets | matches the BOM | Counted from MK-09a's and MK-09c's hole tables: 8 x M5 x 10 SHCS (Bolt Depot 6407, 2 a bracket), 8 x M6 x 12 SHCS (Bolt Depot 6417: 4 into the head, 1 a bracket into T-nuts) and their 4 T-nuts. |
| 1:09:47 | 3.0064 | Head plate on the table: gussets | Not in the model: screws for the gussets | matches the BOM | Counted from MK-09a's hole table: 4 x M5 x 20 flat heads (Bolt Depot 6676) through the flange plate into the gussets; the top flange's 6 x M5 x 16 into the gussets are in 3.0062. |
| 1:10:01 | 3.0066 | The hurrySCAN, its turret and lens cell | Open (Edison fix 5): turret, mirror block and lens cell drawn from listing photos | not a BOM item | The hurrySCAN is bought used as one unit (L3). |
| 1:13:48 | 3.0087 | The cover-slide holder | Floats in the model (check.md): the holder touches nothing within 1 mm | not a BOM item | A model fix: the holder is ordered (MK-02d and MK-02e) with its screws. |
| 1:13:53 | 3.0088 | Box mounting screws, first rail | Order error in v4: these screws come before the box (S2-033); PR 473 counts 4 screws, v4 drives 8 | matches the BOM | The model draws 4 screws, through the box back's 4 holes into the support rails' T-nuts: the BOM orders 4 x M6 x 12 button heads, 4 bonded sealing washers and 4 T-nuts. v4's 8 is the video's error. |
| 1:14:04 | 3.0089 | A frame screw off for the key, then the second rail | v4 check: a take-off and refit (S2-010, S2-012) so a straight key reaches | not a BOM item | Assembly order. |
| 1:15:04 | 3.0097 | The window stack: flange and 8 screws | Label error in v4: the 8 M3 flat heads are typed 'washer', tool 'hand'; PR 473 orders × 20 | matches the BOM | Ordered: 8 x M3 x 20 flat heads (Bolt Depot 7217). The model names M3 x 12, but the stack (flange 6 + ring 7.5 + door 1.9 + gasket 0.8) needs x 20 to engage MK-02c's taps by 3.8 mm. |
| 1:15:39 | 3.0102 | Hinge screws | Size unknown: the hinge screws are 'M?' in the procedure (4 × socket head, 3 mm key) | matches the BOM | The box comes with its concealed hinges and their screws (Saginaw SCE-16EL1208SSLP, E1); nothing to order. The size is still missing from the procedure. |
| 1:15:51 | 3.0104 | The two quarter-turn latches | Label error in v4: the latch bezels are typed 'nut' with a 'wrench' | not a BOM item | A label error in the procedure: the latches come with the box, plus a second latch (Saginaw SCE-DLSBB). |
| 1:16:50 | 3.0111 | The dump's water lines and banjo bolts | Access item (v4 check): the banjo bolts' axis runs through the box wall and the stand (Edison fix 13) | flagged | Ordered: 2 x M8 banjo bolts (Stafford M8x1.25-SBBP), banjos, copper washers and spacers. Their axis runs through the box wall and the stand, so they must go in before the dump is placed: a layout fix, not a part. |
| 1:20:39 | 3.0129 | The well block and its thermocouple | Not in the model: the block's screws (PR 473: 11 of its Ø2.5 holes are empty) | matches the BOM | All 11 of the block's Ø2.5 holes are M3 taps whose screws are counted from the hole tables: 4 x M3 x 35 (standoffs), 2 x M3 x 14 (nozzle), 2 x M3 x 16 (collector), 3 x M3 x 8 (Ø25 sleeve). See holes-resolved.csv. |
| 1:20:53 | 3.0131 | The substrate disc | Not in the model: the substrate's screws and dowels on the Ø40 (PR 473: holes empty) | matches the BOM | Counted: 3 x M2 x 8 flat heads (Bolt Depot 24863), not the table's M2 x 4, which can't reach through the 6 mm disc. The Ø40 bed has no dowels; the T3 bed's 2 x Ø4 x 8 dowels are counted. |
| 1:21:33 | 3.0137 | Lead terminal bracket and block | Floats in the model (check.md): the bracket touches nothing within 1 mm | not a BOM item | A model fix: the bracket (MK-17b) and its 2 screws are ordered for FT-0; FT-1 doesn't use it. |
| 1:22:28 | 3.0144 | The slot nozzle, its feed tube and reducer | Not in the model: the nozzle's screws (PR 473: a Ø6.4 hole is empty) | matches the BOM | Counted: 2 x M3 x 14 SHCS (Bolt Depot 24894). The empty Ø6.4 hole is the feed tube's socket, not a screw hole. |
| 1:22:44 | 3.0146 | Two light port rings | Not in the model: each port ring's screws (PR 473: 4 × Ø3.4 and 4 × Ø6.0 holes empty) | matches the BOM | Counted: 4 x M3 x 10 SHCS and 4 nylon-insert nuts a ring (8 of each), through the box walls. |
| 1:22:52 | 3.0147 | The side light: LED, window, coupler, filter | Floats in the model (check.md): the LED touches nothing within 1 mm | not a BOM item | A model fix: the LED and its optics are ordered. |
| 1:23:04 | 3.0148 | The front light: window, filter, LED, coupler | Floats in the model (check.md): the LED touches nothing within 1 mm | not a BOM item | As 3.0147. |
| 1:23:21 | 3.0150 | The camera port: ring, window, filter | Not in the model: the camera port ring's screws (PR 473: its 8 holes are empty) | matches the BOM | Counted: 4 x M3 x 10 SHCS and 4 nylon-insert nuts through the door. |
| 1:26:56 | 3.0166 | Piston module on the table: bracket plate | Order question: a table build whose 4 screws go 'to the base rails' | matches the BOM | Counted: 4 x M6 x 16 SHCS (McMaster 92290A321) into 4 drop-in T-nuts (5278N47) in the base rails. |
| 1:27:11 | 3.0167 | The vertical stage, its platform and knob | Not in the model: the stage's screws to the riser (PR 473: MK-15's holes empty) | matches the BOM | Counted: 4 x M6 x 30 SHCS (Bolt Depot 22523) through the X-VSR20A's base into MK-15b. |
| 1:27:16 | 3.0168 | The rod-end block and its clamp screw | Not in the model: the block's 4 screws to the platform; PR 473: M6 × 35 too short, × 40 | changed in this pass | Now 4 x M6 x 40 SHCS, 316, in place of M6 x 35, which engages only 1.6 mm of thread. Change MK-15c's callout, and check the platform's thread depth on Zaber's drawing. |
| 1:27:42 | 3.0172 | The recoater stage on the deck | Not in the model: the stage's screws to the deck plate | matches the BOM | Counted: 8 x M3 x 8 SHCS (McMaster 92290A113) down through 8 of the X-LSM150B's base slots into MK-01 D. |
| 1:27:54 | 3.0174 | The hopper: two walls, four rivets | Label error in v4: the 4 rivets are typed 'nut' with a 'wrench' | matches the BOM | Counted: the hoppers' 3/32 in. 304 blind rivets (4 a hopper, 8 for FT-1's two). |
| 1:28:54 | 3.0181 | The stage shield | Not in the model: the shield's 3 screws (PR 473: its Ø3.4 holes are empty) | matches the BOM | Counted: 3 x M3 x 8 SHCS (McMaster 92290A113) into MK-01 E. |
| 1:29:11 | 3.0183 | The box fan, on the table | Not in the model: the fan's and bracket's screws | flagged | The fan's 4 x M4 x 35 SHCS and nylon-insert nuts (through guard, fan and bracket) are counted. The bracket's two feet have no holes, and the box wall they sit on is the argon boundary: decide between sealed screws (bonded washers), rivet nuts or adhesive before ordering. |
| 1:29:42 | 3.0186 | FT-1: what the model check found | Not run on FT-1: the hand-operations and interference check | not a BOM item | As 3.0007. |
| 1:30:49 | 3.0191 | Holes with no fastener (PR 473's hole check) | Not designed yet: the screws for 183 holes in our own parts | resolved in this pass | All 183 resolved hole by hole in holes-resolved.csv and gaps.md. |

## 3. Joints still marked "snug"

No joint in FT-1 has a torque: the v4 procedure calls every one "snug", which is an estimate. FT-1 orders 505 screws and bolts on 61 rows. Setting their torques is a design decision, not a part, so the BOM doesn't set them. It lists them here, by thread, so the torque table can be written against them.

| thread | screws and bolts (FT-1) | BOM rows | sub-assemblies |
|---|---|---|---|
| M2 | 15 | 4 | Bed and piston drive, Gas nozzle and exhaust, Recoater |
| M3 | 84 | 13 | Bed and piston drive, Box enclosure, Gas nozzle and exhaust, Laser and beam path, Monitoring, Recoater, Safety chain |
| M4 | 69 | 11 | Bed and piston drive, Box enclosure, Control cabinet and wiring, Gas panel and argon supply, Laser and beam path, Monitoring, Safety chain |
| M5 | 53 | 8 | Bed and piston drive, Gas panel and argon supply, Laser and beam path, Scan-head frame |
| M6 | 211 | 13 | Beam dump and cooling water, Bed and piston drive, Bench and base frame, Control cabinet and wiring, Monitoring, Safety chain, Scan-head frame |
| M8 | 37 | 3 | Bench and base frame, Scan-head frame |
| M12 | 2 | 1 | Bench and base frame |
| #10 wood screw | 4 | 1 | Gas panel and argon supply |
| #10-24 | 4 | 1 | Bench and base frame |
| 1/2-13 | 2 | 1 | Laser and beam path |
| 1/4-20 | 8 | 1 | Bench and base frame |
| 3/8-16 | 4 | 1 | Bench and base frame |
| other | 12 | 3 | Gas panel and argon supply, Monitoring |

Where a torque matters most, in order:

1. **Seals.** The window stacks' flat heads (8 x M3 x 20 in the box) compress the FKM gaskets. The rod gland's M5 screws sit on bonded seals, and so do the box's 4 mounting screws (M6 x 12 on bonded sealing washers). Too little torque leaks argon. Too much cracks the fused-silica window or extrudes the gasket.
2. **M2 and M3 threads in 6061.** These are the substrate screws (M2 x 8 flat heads into 3 mm threads), the T3 nozzle and collector (M2 x 16), the well blocks' M3 taps (6 mm deep) and the port rings' M3. These strip first, and the beds are taken apart often.
3. **Set screws onto the piston rods** (M3 dog points into the rods' dimples), which hold the heater plates under the recoater's load.
4. **The 80/20 joints** (M6 into drop-in T-nuts, M8 into end taps). They are the most numerous, so one value a size covers most of the frame.
5. **The through-bolts in the maple top** (M8 x 80 on fender washers): enough to hold the frame without crushing the wood. Check them again after the first weeks.

