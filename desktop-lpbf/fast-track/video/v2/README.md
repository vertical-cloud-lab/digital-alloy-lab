# The fast-track progression video, version 2.1

For [issue #363](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/363), items 3-6. The merged model of
this branch (PR 294 with the eight PRs merged; see the PR) grows S1 -> S2 -> FT-0 -> FT-1 -> FT-1T3 -> FT-1V on the
bench as the boxes of the mock order schedule ([`../../orders/`](../../orders/)) arrive, shows the doser line as FT-1's
planned upgrade, and then steps to the full machine (PR 266). Calendar, stage bars, what has been bought so far and
the part going in are on screen in every frame. It supersedes version 2 (https://youtu.be/HzcOsAJ6Els, 2026-12-10)
and version 1 ([`../README.md`](../README.md), https://youtu.be/kdaj7jzdJyI).

**On YouTube: https://youtu.be/id9v5olBjk0** (public, subscribers not notified; uploaded 2026-12-11; its description says
it supersedes HzcOsAJ6Els, which is left as it was). For the playlist "Desktop LPBF printer: design and build
animation" it goes beside version 1 (kdaj7jzdJyI) and PR 266's robot-build videos (ZGwjNoBWEmw, 13vLrdFv0to,
54KqThbeVOg, X_4BOucR8GU, O9lfApf5Cu4; lZLwp2oRw0w is unlisted).

**The uploaded video shows the argon supply as it was drawn before #363's child 3:** a strut-channel cylinder rack,
Harris's right-hand 9103309 header, a class 1/4 in. ID hose and a class adapter in a coupling at the panel inlet. The
model now has the Justrite 35306 stand, the left-hand 9103310, McMaster's 7915A3 hose (FT-1) with the 50785K66 bushing
and 79215A713 adapter at the RMC-104, and the 7919A26 at FT-0's and FT-1V's panel inlet for the 78595A5's own hose; the
labels below use those names.

**Video:** [`out/fast-track-progression-v2-narrated.mp4`](out/fast-track-progression-v2-narrated.mp4): 10:08
(607.6 s, 18,228 frames at 30 fps), 1920 x 1080, H.264 with AAC narration, 20.3 MB. Chapter list:
[`out/chapters.txt`](out/chapters.txt); four frames of every chapter:
[`../../img/video-v2/contact-sheet.jpg`](../../img/video-v2/contact-sheet.jpg); one still per chapter:
[`../../img/video-v2/`](../../img/video-v2/); what went in: [`out/compose.json`](out/compose.json).

**What changed from version 2 (2026-12-11, #363's not-done list):**
- **Chapters 2-7 put parts in in the reverse of the order each finished stage comes apart** (below), with no
  planning budget; chapter 1 is planned forward as before, also with no budget. Fades: 271 groups
  (591 parts, about 70 L of the machine, against 341 L moved on checked paths, laid or lifted;
  [`fade_volume.py`](fade_volume.py)), against 771 groups in version 2 (285 with no path, 486 when the 180 s budget
  ran out). Each fade names what holds or blocks it, on the panel and in the table below. Not zero; what is left, and
  why, is under "Not done".
- **The frame audit: the pairs on the list are gone, but lines being laid still reach into their neighbors**
  (below). The X-VSR20A's body now has a travel slot (Zaber's
  STEP gives it as one solid block that the platform's skirt ran into, 1,884 mm³ at rest):
  `cad/vendor/motion-powder/mp_zaber.py` cuts the platform, at the bottom of its travel, out of the body (0 mm³ of
  overlap at every lift from 0 to 20 mm; this changes the model's hash). The vibration motor's cable flexes with the
  hopper (chapter 4): the model's own rolling-loop cable, built at 9 hopper positions by
  [`motor_cable.py`](motor_cable.py) and blended between them, instead of a rigid copy that went through the box wall.
  A part dropping onto another now waits for it to land. The audit shrinks the closed mesh of a pair and no longer
  takes winding numbers on an open one (`../collide.py`): the cut body's open mesh had read its platform as 28-44 mm
  inside it. It also refines every direction that frees a pair, not the first four found (screws 1 mm above their seat
  had read deeper than seated), and it counts a part drawn with other than the model's own vertices as moving: a line
  being laid has no translation, so version 2's audit filed it "at rest". Counted, those are 57 pairs in
  chapters 3, 4, 5 and 7, every one a line, or a fitting laid with it, in its first frames; they are in the uploaded
  video (under "Not done").
- **Chapter 5 draws the T3 build program**, `process/out/build_t3_three_bars_11mm.npz` (new: 366 layers, 666,456
  vectors; `process/optics_t3.py program`), every 4th hatch line and every contour; version 2 drew its own hatch.
- **Every chapter passes the camera check**: every opening shot is held at least 5 s (chapter 2's 2.7 s staging shot
  failed the median-run limit). Parts are carried at 3 m/s (was 1.5), so the time-lapse stays short with more parts
  moving; in chapter 1, groups longer than 400 mm (the T-slot frame) are carried at 1.5 m/s.
- **The panel** says version 2.1, wraps a fade's reason instead of running it off the edge, and fits a third
  scan-vector line.
- **Narration:** passages 0 ("version two point one"), 1 and 2 (how parts go in) and 5 (the T3 program) have new
  words; all ten were synthesized again with the same voice and settings.

**Model shown: the merged model as committed here.** `cad/ft_model.py` and its vendor libraries hash to
`24ce7785397e` (a blake2b hash of every `.py` under `cad/` except `ft_checks.py`, the assembly checks, which draw
nothing): version 2's model plus the X-VSR20A travel slot. The meshes are cached under that key, so every chapter
shows the same model. Chapter 6 adds the doser of `cad/ft_doser.py` (`ft_model.build("FT-1", bed="t3", doser=True)`),
and chapter 8 adds PR 266's `desktop-lpbf/cad/lpbf_model.py` (`build(include_context=True)`, 120 parts). The full
assembly checks on this model (`cad/ft_checks.py`: every state's clashes and beam, the sweeps, the door swing, the
tube's removal and the bed swaps) are in [`../../cad/out/checks.md`](../../cad/out/checks.md).

**The calendar and the money are the mock order schedule's** ([`../../orders/out/`](../../orders/out/)): every order
is placed on Mon 2026-12-14 (a purchase order goes out after BYU's processing), 43 boxes arrive from Dec 14 to Jan 22
(33 on PCards, 6 on eBay, 3 on purchase orders, the lab's own PC), and the stages start when their boxes are in and
their shop days are done. Each box shows its cost and the running total, rounded to the nearest $500, early and late.
The panel's footer says these are lead times, not real orders.

## Chapters

| Start | Chapter | Length | Fixed cameras (s) | Groups on checked paths (in, out) | of them by grid search | Cables laid (in, taken up) | Kept parts lifted and put back | Fade in | Fade out | Parts in the fades | Litres faded, moved | Version 2's fades |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0:00 | 0 Day 0: the orders go out | 39.3 s | room 12.0, staging 27.3 | 0, 0 | 0 | 0, 0 | 0 | 0 | 0 | 0 | - | 0 |
| 0:39 | 1 S1: optics bench | 50.8 s | staging 7.0, optics 34.3, target 9.5 | 37, 0 | 0 | 0, 0 | 0 | 7 | 0 | 7 | 1.6, 92.1 | 7 |
| 1:30 | 2 S2: box closed round the beam | 51.2 s | staging 5.0, box 37.2, box 9.0 | 21, 8 | 1 | 4, 0 | 1 | 23 | 0 | 51 | 3.9, 9.6 | 51 |
| 2:21 | 3 FT-0: single tracks | 88.6 s | staging 7.8, core 66.3, well 14.5 | 39, 11 | 2 | 17, 1 | 0 | 57 | 7 | 115 | 15.2, 74.4 | 151 |
| 3:49 | 4 FT-1: purge-box LPBF on the Ø40 | 60.9 s | staging 5.0, core 28.2, well 27.7 | 12, 4 | 1 | 10, 2 | 0 | 20 | 7 | 73 | 11.1, 74.9 | 53 |
| 4:50 | 5 FT-1T3: the three-bar plate | 46.5 s | staging 5.2, core 30.3, well (T3) 10.9 | 2, 2 | 2 | 8, 6 | 0 | 17 | 13 | 79 | 3.3, 0.1 | 81 |
| 5:37 | 6 FT-1's planned upgrade: the doser bridge | 20.5 s | well (T3) 20.5 | 0, 0 | 0 | 1, 0 | 0 | 5 | 1 | 18 | 0.2, 0.0 | 18 |
| 5:57 | 7 FT-1V: the same cassette in a 12 in. vacuum cube, pump-purge | 184.6 s | staging 5.7, cube 172.4, cube 6.5 | 65, 57 | 9 | 17, 25 | 0 | 54 | 60 | 248 | 34.4, 90.2 | 410 |
| 9:02 | 8 The step to the full machine (PR 266) | 40.9 s | full machine 7.5, drift 8.0, full machine, right 25.4 | 0, 0 | 0 | 0, 0 | 0 | 0 | 0 | 0 | - | 0 |
| 9:43 | 9 Milestones and spend | 24.3 s | room 24.3 | 0, 0 | 0 | 0, 0 | 0 | 0 | 0 | 0 | - | 0 |

Totals: 176 groups in and 82 out on checked paths (15 by grid search), 57 cables laid and 34 taken up, 1 kept part lifted and put back, 183 faded in and 88 faded out (591 parts, 70 L; 341 L of parts moved on checked paths, laid or lifted).

### What holds the parts that fade (all chapters)

| Held in (or, in chapter 1, blocked) by | Fades |
|---|---|
| Saginaw SCE-16EL1208SSLP 304 box | 23 |
| Wiring duct | 20 |
| Light port ring and window | 18 |
| Well block | 14 |
| Beam tube centre section | 12 |
| Layer camera lens | 11 |
| LINOS F-Theta-Ronar f = 254 mm | 8 |
| Layer camera | 8 |
| T-slot base and support rails | 7 |
| Exhaust HEPA housing and element | 6 |
| Control cabinet | 6 |
| Well block 136 x 91 x 40 | 6 |
| SCANLAB hurrySCAN 25 | 6 |
| Deck plate | 5 |
| Layer camera wedge | 5 |
| Water-cooled beam dump | 4 |
| Beam-tube lens collar | 4 |
| Gantry cross-beam | 4 |
| Dump banjos | 3 |
| Exhaust collector | 3 |
| Closed-loop box panel parts | 3 |
| Rod gland plate | 3 |
| Carriage bracket and arm | 3 |
| Camera post | 3 |
| Wiring duct | 2 |

## What is drawn, and what is an estimate

- **Parts go in along checked paths (v2.1: the order from taking the finished stage apart).** For chapters 2-7, with
  no time budget, the planner starts from the finished stage and takes its new parts out one group at a time, the
  latest in the story first among the groups free to go: nothing still in place rests on it (touching within 0.6 mm
  and higher), and a straight or two-leg path out (from above, the front, the sides and the back, at nine heights)
  is clear when checked every 25 mm and then every 2 mm against everything still there with python-fcl
  ([`story2.py`](story2.py)'s `_disasm`, on version 1's [`../plan.py`](../plan.py) and
  [`../collide.py`](../collide.py)). Reversed, that is the order and the paths to put them in, each past only what is
  already in. The leaving parts come out in the order the starting stage comes apart. Then:
  - a group that has no straight way out gets a grid search (12 mm lattice, up to 500 nodes: out from under an
    overhang, round a corner), shortened and re-checked every 2 mm;
  - a cable or hose with no path is laid along its own route from one end (its drawn length grows; it never leaves its
    place, so it passes through nothing), and taken up the same way;
  - a kept part under 25 L that blocks a new one (the control cabinet's door) is lifted out first and put back after,
    if it has a way out itself;
  - groups follow the vendor's bodies and the parts the model draws overlapping, not parts lines, so a lid goes on
    after its box is filled. The control cabinet's door is split from its fused mesh, and the split beam tube
    (drawn as one solid) is cut into its two half-shells. Joining each parts line's pieces as well (except lids,
    doors, covers and ducts; `FT_V2_PID=lids`) was tried on chapter 1: 8 fade groups instead of 33, but 89 parts
    and 88 L faded (the laser's chassis among them) instead of 55 parts and 17 L ([`fade_volume.py`](fade_volume.py)),
    so no chapter uses it;
  - a group that still can't move fades in (or out) in place, and the panel says what holds it ("held in by ...").
- **Chapter 1 is planned forward, as in version 2, with no budget** (`FT_V2_SEQ=0`: each group in story order along
  the first clear straight path in). S1 goes onto an empty bench, where building forward rarely gets stuck: 7 groups
  fade (7 parts, 1.6 L), against 33 groups (55 parts, 17 L) taken apart. Its fades say what blocks the way in.
  Planned forward, the T-slot frame goes in as one group with its bracket screws, so groups longer than 400 mm are
  carried at 1.5 m/s in chapter 1 (`BIG_CARRY`): at 3 m/s the frame filled the picture from one frame to the next, and
  the camera check read that as three cuts. In
  chapters 2-7, taking the stage apart fades fewer groups than version 2's forward planner did (see the table), though
  version 2's chapters 3 and 7 had a 180 s planning budget, and its groups joined each parts line's pieces.
- **Moves are timed so no part passes through one still moving.** A group waits for any group still moving through
  its swept box. Two parts dropping straight down go together only if their columns are apart; one dropping onto
  the other waits (v2.1: FT-1V's pump intake adapter, on its shorter drop, overtook the pump).
- **The end of every chapter is the model's next state.** `verify_end` compares the drawn scene with
  `ft_model.build(state, bed)`: every part within 0.6 mm of its place (the stages' own axes free), nothing drawn twice,
  nothing extra. Chapters 1-7: 0 problems (chapter 8 sets the full machine beside FT-1V and is not compared).
- **Boxes:** one per vendor order of [`../../orders/out/boxes.csv`](../../orders/out/boxes.csv), sized a little bigger
  than the largest part it carries (capped at 520 x 520 x 420 mm), stacked by stage in a staging area right of the
  bench. Each drops in on its arrival day with its cost and the running total on the panel; a stage's boxes are lifted
  off (checked paths) before its parts go in.
- **Speeds** (labeled in the panel): parts carried at 3 m/s and set down at 90 mm/s (an assembly time-lapse; the
  shop days come from the schedule, not from these motions); the FT-0 tracks slowed to about 9 s; FT-1's layer in real
  time (dose 0.15 s, spread, return, scan), then the time-lapse. The pulse-and-brake dose (#355's finding, now in
  `ftctl`): the vibrator runs 0.15 s at the stroke's start and the relay brakes it.
- **Scan vectors are the process programs'** ([`../../process/README.md`](../../process/README.md)), read with
  `ftctl/scanprog.py` and timed as the RTC would mark them, as in version 1: chapter 3 draws the 25 single tracks of
  `rung2_single_tracks.npz`; chapter 4 draws layer 1 of `build_first_coupons_15mm.npz` in real time, then its coupons
  grow 500 layers of 30 um. Chapter 5 draws the T3 build program,
  `build_t3_three_bars_11mm.npz` (process/optics_t3.py: three 11 mm tensile-bar blanks, 366 layers; every 4th
  hatch line and every contour drawn).
- **Chapter 6, the doser line, is a planned upgrade**, drawn see-through (opacity at most 0.6): `ft_doser.py`'s post,
  bridge and slide on the T3 deck, from #354's recommendation, with the hopper as the fallback. Its parts are not in
  the mock schedule's boxes.
- **Chapter 8, the full machine,** is PR 266's `lpbf_model.py` (120 parts) set on the floor beside FT-1V and brought
  in as one group. Parts whose jobs FT-1's purchases already do are painted orange (name matches: the laser source,
  fiber, collimator, scan head, f-theta lens, scan controller, O2 analyzer and sample line, safety relay, e-stop, key
  switch, emission lamp, door switch, stack light, layer camera, supervisor PC, chiller). Its schedule is
  `desktop-lpbf/robot-build/lead-times.md`'s: with a used laser chain about 10-11.5 weeks to an assembled machine, a new
  laser 12-15 weeks to arrive and 13-16 to assemble, 287 shop hours, outside honing 3-6 weeks, and two safety switches
  at 19-27 weeks unless swapped; the chapter dates it from FT-1V's finish. Its BOM is $70,500-154,000 (PR 266).
- **Charts** (chapter 0's Gantt chart, the panel's stage bars and chapter 9's summary): one series each, one hue
  (`#338ced`, checked against the panel color `#1f2a36` with the dataviz skill's palette validator), every bar labeled.

## Frame audit ([`audit2.py`](audit2.py), [`out/audit.json`](out/audit.json))

Every drawn frame of the v2.1 render, replayed and checked as in version 2. **No part passes into another while it is carried, lifted or set down, in any chapter. 57 pairs remain, in chapters 3, 4, 5 and 7, every one a line (or a fitting laid with it) in its first frames of being laid: 1-12 drawn frames each, up to 53 mm deep (under "Not done").** The version 2 pairs are
gone: the X-VSR20A's platform travels in the slot now cut in its body (chapters 4 and 5); the vibration motor's cable
flexes with the hopper instead of passing through the box wall (chapter 4); one device's sub-parts (the DN-T12-A
terminals and their screws, the HRP-600-24's case and label, the IDEC key switch and RESET button) and the E-stop's
screws (chapter 2) no longer pass into each other or the bench top on the way in. Two pairs found in the first v2.1
render are fixed: FT-1V's pump intake adapter overtook the still-moving pump on its shorter drop (chapter 7; a part
dropping onto another now waits for it), and the X-VSR20A's cut body, whose tessellation is open, read its platform as
28-44 mm inside it (chapter 4). For the second, `../collide.py` now shrinks the closed mesh of a pair and takes no
winding numbers on an open one: the platform shrunk 0.3 mm meets the slotted body at 0 mm at every depth of the build,
and at 1.9 mm 2 mm past the stroke's end. The routine also refined only the first four directions that freed a pair, so in the re-rendered chapter 1 the front posts' wood screws, 1 mm above their seat in the bench top, read 20.9 mm deep (along a diagonal) against 16.1 mm seated; it now refines every direction that frees a pair (14.4 mm there), which can only lower a reading, and every chapter was audited again with it. "At rest" pairs are the model's own overlaps (a screw drawn inside its
T-nut or tapped hole, a tube inside its fitting): both parts drawn at their places and, new in v2.1, with the model's own
vertices. Version 2 asked only for no translation, so a line being laid, which grows along its route without moving,
counted as at rest; it now counts as moving, which is where every pair in the table comes from. "Rigid" pairs move
together, as one group.

| Chapter | Drawn frames | Moving parts | Pairs deeper than allowed, moving | At rest (the model's own overlaps) | Rigid (move together) |
|---|---|---|---|---|---|
| 0 | 203 | 56 | 0 | 0 | 0 |
| 1 | 734 | 151 | 0 | 0 | 11 |
| 2 | 569 | 117 | 0 | 13 | 4 |
| 3 | 1241 | 273 | 14 | 15 | 14 |
| 4 | 799 | 148 | 7 | 11 | 16 |
| 5 | 611 | 121 | 6 | 7 | 4 |
| 6 | 61 | 19 | 0 | 2 | 0 |
| 7 | 2649 | 464 | 30 | 60 | 20 |
| 8 | 262 | 120 | 0 | 0 | 35 |
| 9 | 1 | 0 | 0 | 0 | 0 |

The deepest moving pairs of each chapter (all of them: [`out/audit.json`](out/audit.json)):

- ch3: Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): enclosure / Trace sample line, 1/4 in. PTFE tube, CB75 tap to G-04: 35.9 mm, 2 drawn frames (1784-1786)
- ch3: Argon feed line, 3/8 in. x 0.035 304, gas panel to the box's left wall / Gantry uprights: 32.8 mm, 1 drawn frame (1774-1774)
- ch3: Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 2 (Brennan N2406-08-12-SS) / Exhaust line 2 outside: 1/2 in. x 0.035 304, bulkhead 2 round the back to the tee: 17.7 mm, 6 drawn frames (2172-2182)
- ch3: Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 1 (Brennan N2406-08-12-SS) / Exhaust line 1 outside: 1/2 in. x 0.035 304, bulkhead 1 to the tee: 17.7 mm, 5 drawn frames (2200-2208)
- ch3: Argon feed bulkhead union, 3/8 in., left wall (Brennan N2700-LN-06-06-SS) / Argon feed line, 3/8 in. x 0.035 304, gas panel to the box's left wall: 13.6 mm, 2 drawn frames (1884-1886)
- ch3: 9 more, 12.8 mm and less
- ch4: Argon supply: size 300 cylinder 2, UHP argon, CGA 580 valve: cylinder / Argon supply: hose to the gas panel, 1/4 in. ID (now McMaster 7915A3): 53.1 mm, 11 drawn frames (832-852)
- ch4: Argon supply: hose to the gas panel, 1/4 in. ID (now McMaster 7915A3) / IPG YLR-400-SM-EOS, 6U 19 in. water-cooled chassis (listing photos, IPG cabinet table): 43.8 mm, 11 drawn frames (832-852)
- ch4: Argon supply: hose to the gas panel, 1/4 in. ID (now McMaster 7915A3) / Argon supply: size 300 cylinder 1, UHP argon, CGA 580 valve: cylinder: 20.9 mm, 5 drawn frames (824-856)
- ch4: Argon supply: pigtail 1 ends, CGA 580, check valve at the cylinder (Harris 9103361): a / Argon supply: size 300 cylinder 1, UHP argon, CGA 580 valve: valve: 13.6 mm, 1 drawn frame (964-964)
- ch4: Heater and thermocouple harness: 4 x 1.5 mm2 heater pairs + 2 type K pairs (shielded) in a sleeve / Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser's INTERLOCK, 4 x 0.5 mm2 + shield: 5.2 mm, 3 drawn frames (258-262)
- ch4: 2 more, 5.2 mm and less
- ch5: Exhaust line, left: 1/2 in. x 0.035 304, back to x -170 and to bulkhead 2 / Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS): 19.3 mm, 5 drawn frames (888-896)
- ch5: Exhaust line, left: SS-810-6-6 reducing union, 3/8 x 1/2 in. / Exhaust line, left: 1/2 in. x 0.035 304, back to x -170 and to bulkhead 2: 17.7 mm, 5 drawn frames (914-922)
- ch5: Exhaust line, left: SS-810-6-6 reducing union, 3/8 x 1/2 in. / Exhaust collector's left port stub, 3/8 in. x 0.035 304, bonded in MK-27c: 13.6 mm, 5 drawn frames (904-912)
- ch5: Exhaust line, right: SS-810-6-6 reducing union, 3/8 x 1/2 in. / Exhaust collector's right port stub, 3/8 in. x 0.035 304, bonded in MK-27c: 13.6 mm, 4 drawn frames (920-926)
- ch5: Argon feed reducer SS-400-R-6, 1/4 in. tube x 3/8 in. stub, in the feed bulkhead / Argon feed tube to the nozzle, 1/4 in. x 0.035 304 (MK-11a's socket): 10.1 mm, 6 drawn frames (226-240)
- ch5: 1 more, 3.8 mm and less
- ch7: Argon supply: size 300 cylinder 2, UHP argon, CGA 580 valve: cylinder / Argon supply: hose to the gas panel, 1/4 in. ID (now McMaster 7915A3): 53.1 mm, 11 drawn frames (538-558)
- ch7: Argon supply: hose to the gas panel, 1/4 in. ID (now McMaster 7915A3) / IPG YLR-400-SM-EOS, 6U 19 in. water-cooled chassis (listing photos, IPG cabinet table): 43.8 mm, 11 drawn frames (538-558)
- ch7: Trace sample line, 1/4 in. PTFE tube, CB75 tap to G-04 / Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): enclosure: 35.9 mm, 2 drawn frames (752-754)
- ch7: Trace sample line, 1/4 in. PTFE tube, CB75 tap to G-04 / Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): enclosure: 34.4 mm, 1 drawn frame (4778-4778)
- ch7: Argon feed line, 3/8 in. x 0.035 304, gas panel to the box's left wall / Gantry uprights: 32.8 mm, 1 drawn frame (720-720)
- ch7: 25 more, 20.9 mm and less

## Camera check ([PR 266's `video_qa.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-260-20261113-2332/desktop-lpbf/cad/robotbuild/video_qa.py), [`out/video_qa.json`](out/video_qa.json))

On the narrated MP4's pixels (320 x 180 grey, picture area only). Limits: at most 10 jumps a minute, at most 3 % jump frames, median steady run at least 4 s (where a chapter has more than one jump), at most 15 % of runs under 2 s (where it has six or more), 95th-percentile camera speed at most 1/7 frame width per second.

| Chapter | Seconds | Jumps | Jumps a minute | Jump frames | Median run (s) | Runs under 2 s | Frames with camera motion | p95 camera speed (fw/s) | Result |
|---|---|---|---|---|---|---|---|---|---|
| Day 0: the orders go out | 39 | 3 | 4.6 | 0.3 % | 5.7 | 25 % | 2 % | 0.009 | pass |
| S1: optics bench | 51 | 2 | 2.4 | 0.1 % | 9.5 | 0 % | 1 % | 0.007 | pass |
| S2: box closed round the beam | 51 | 2 | 2.3 | 0.1 % | 25.6 | 0 % | 0 % | 0.001 | pass |
| FT-0: single tracks | 89 | 3 | 2.0 | 0.1 % | 14.4 | 0 % | 0 % | 0.001 | pass |
| FT-1: purge-box LPBF on the Ø40 | 61 | 3 | 3.0 | 0.2 % | 27.6 | 0 % | 0 % | 0.009 | pass |
| FT-1T3: the three-bar plate | 46 | 3 | 3.9 | 0.2 % | 10.8 | 0 % | 0 % | 0.001 | pass |
| FT-1's planned upgrade: the doser bridge | 20 | 0 | 0.0 | 0.0 % | 20.5 | 0 % | 0 % | 0.000 | pass |
| FT-1V: the same cassette in a 12 in. vacuum cube, pump-purge | 185 | 2 | 0.6 | 0.0 % | 92.3 | 0 % | 0 % | 0.001 | pass |
| The step to the full machine (PR 266) | 41 | 1 | 1.5 | 0.1 % | 40.9 | 0 % | 17 % | 0.062 | pass |
| Milestones and spend | 24 | 1 | 2.5 | 0.1 % | 24.3 | 0 % | 0 % | 0.000 | pass |
| **Whole video** | 608 | 20 | 2.0 | 0.1 % | 24.3 | 5 % | 1 % | 0.003 | pass |

**Every chapter and the whole video pass.** Chapter 2 now opens on a 5.0 s staging shot (version 2: 2.7 s, which failed the median-run limit), every
opening shot is held at least 5 s, and the check takes each chapter's exact start from the composition's frame
counts (`--compose-json out/qa_chapters.json`, written by `compose2.py --concat`) rather than `chapters.txt`'s whole
seconds, so no chapter's window opens on a sliver of the one before. The full machine's 8 s drift (chapter 8) is the
only camera move.

## Narration ([`narration2.py`](narration2.py))

Ten passages, one a chapter, written from the same CSVs as the panel ([`out/narration.json`](out/narration.json)), spoken by Kokoro-82M (kokoro-onnx, voice `af_heart`, speed 0.96; Apache-2.0 weights; a stock voice, no clone), each leveled to -18 dB RMS and placed 1.2 s after its chapter's first frame; the track is normalized to -16 LUFS ([`out/narration_mix.json`](out/narration_mix.json)). Each chapter is held until its passage ends. Heard back with faster-whisper `base.en` (int8, CPU): the word match below is difflib's ratio between the words written and the words heard ([`out/narration_check.json`](out/narration_check.json)); the misses are numbers written out against digits ("one hundred twelve by fifty-one millimeter" heard as "112x51mm", "3.6 weeks" as "three, six"), names ("Zaber" heard as "zaper", "doser" as "dozer", "FT-1" as "FT1"), "brakes" heard as "breaks", and one real slip: chapter 5's "First bars on January 20" heard as "It bars".

| Passage | Seconds | faster-whisper word match |
|---|---|---|
| 0 | 37.3 | 0.896 |
| 1 | 22.2 | 0.93 |
| 2 | 23.9 | 0.934 |
| 3 | 19.6 | 0.86 |
| 4 | 30.4 | 0.833 |
| 5 | 19.2 | 0.681 |
| 6 | 18.5 | 0.887 |
| 7 | 23.2 | 0.878 |
| 8 | 38.9 | 0.871 |
| 9 | 22.3 | 0.775 |

## How it was made

```bash
cd desktop-lpbf/fast-track/video/v2
export FT_VIDEO=/tmp/ft-video2 DAL_VENDOR_CAD=0 PYTHONHASHSEED=0
python ../../orders/mock_orders.py                 # the schedule the video reads (orders/out/)
python ../../process/optics_t3.py program          # the T3 build program chapter 5 draws
python narration2.py tts                           # Kokoro passages; their lengths set each chapter's length
python motor_cable.py FT-1                         # chapter 4's motor cable at 9 hopper positions
FT_V2_REPLAN=1 python render2.py 2 3 4 5 6 7 --plan   # take each stage apart; plans cached per chapter (ch7: ~40 min)
FT_V2_EARLY_GL=1 LP_NUM_THREADS=2 xvfb-run -a python render2.py 0 2 3 4 5 6 7 8 9   # draw from the cached plans
FT_V2_SEQ=0 FT_V2_EARLY_GL=1 LP_NUM_THREADS=2 xvfb-run -a python render2.py 1     # chapter 1: planned forward as it draws
python fade_volume.py all                          # fade groups, parts and litres per chapter
PRESET=veryfast THREADS=2 python compose2.py --seg 0 1 2 3 4 5 6 7 8 9   # one MP4 per chapter
python compose2.py --concat                        # joined: the MP4, chapters.txt, compose.json, stills, contact sheet
python narration2.py mix                           # place each passage at its chapter's start; -16 LUFS
ffmpeg -i out/fast-track-progression-v2.mp4 -i out/narration.wav -c:v copy -c:a aac -b:a 128k -shortest out/fast-track-progression-v2-narrated.mp4
python narration2.py check                         # faster-whisper base.en back on the narration track
python video_qa.py out/fast-track-progression-v2-narrated.mp4 --compose-json out/qa_chapters.json --out out/video_qa.json
python audit2.py 0 1 2 3 4 5 6 7 8 9               # the frame audit (per chapter, into out/audit.json)
```

The engine is version 1's ([`../engine.py`](../engine.py), [`../scene.py`](../scene.py), [`../scan.py`](../scan.py),
[`../render.py`](../render.py)); `story2.py` writes the chapters on it and `render2.py`, `audit2.py` and
`compose2.py` are version 1's with the v2 story and panel. Meshes and plans are cached under `$FT_VIDEO/cache/` by the
model's hash (every `.py` under `cad/` except `ft_checks.py`, which draws nothing); `FT_V2_ANYCACHE=1` reuses the
newest cache when the code has moved on, `FT_V2_REPLAN=1` plans again, `FT_V2_SEQ=0` brings back version 2's forward
planner. The chapters were planned and rendered two at a time on the 4-vCPU runner, each in its own process and X
display (`xvfb-run -n N`), with `FT_V2_EARLY_GL=1` (the render window opened before planning).

## Not done, or uncertain

- **Lines being laid pass into their neighbors for a moment: 57 moving pairs in chapters 3, 4, 5 and 7
  (the frame audit, above).** `_lay` in `story2.py` grows a cable, hose or tube along its route by pulling its
  not-yet-laid vertices onto one point, the centroid of the last 4 % of its length. On a bend that point lies off the
  line, so for 1-12 drawn frames the cap's triangles reach into whatever the line runs past (up to 53 mm: the
  argon supply hose into cylinder 2 and the laser chassis). Fittings and nuts laid with a line are grown the same way,
  and their caps cross the tube already seated in them. The v2 audit filed all of these as "at rest", because nothing
  had moved; the audit now counts a part drawn with other than the model's own vertices as moving. The uploaded video
  has them. **A fix, not yet in the video:** [`patches/lay-fix.patch`](patches/lay-fix.patch). It gives each point
  of a line the arc length of the nearest point of its spine (the argon supply hose is 24 patches whose seams share no
  vertices, so distances over the mesh ran up one patch and back down another, putting the collapse point up to
  210 mm off the hose). It also subdivides the line to 4 mm edges, collapses onto the laid corners of the triangles
  the cut crosses, and puts fittings and small pieces in whole. Chapters 4 and 5, drawn with it into a scratch folder and audited, have 0 moving pairs (7 and 6 before, the 53 mm hose pairs among them). Chapter 5's first draw left 3, all fittings laid on their own and still grown, hence the rule that every piece under 100 mm goes in whole. Tested offline, each laid line against the other part of its pair as drawn: the 19 of chapter 7's 30 pairs that the test reached all clear. The hose on cylinder 2 and the laser chassis went from 53.1 and 43.8 mm to 0, the sample line on the O2 analyzer from 35.9 to 0, the argon feed line on the gantry upright from 32.8 to 0, the exhaust lines on their unions from 19.3-13.6 to 0, and the bellows' KF25 clamps from 10.5 to 0. Chapter 4's three hose pairs clear too. Chapter 3's pairs are the same lines as chapter 7's, and weren't run on their own. **To resume:** `git apply
  desktop-lpbf/fast-track/video/v2/patches/lay-fix.patch`, redraw chapters 3, 4, 5 and 7 (`render2.py 3 4 5 7`,
  `compose2.py --seg 3 4 5 7`, `--concat`, then the narration and QA steps above), and run `audit2.py 3 4 5 7`.
  Subdivided lines are bigger meshes (the hose goes from 6,360 vertices to 480,000), so watch chapter 7's memory
  (3.8 GB at its peak before).
- **Fades are not zero** (271 groups; version 2: 771). Nearly all are parts inside something the planner
  cannot open, because it only moves parts in straight lines: the box under its hinged lid, the control cabinet
  behind its door and wiring ducts, and the vacuum cube. In chapter 7 the optics column (scan head, lens, beam tube,
  light port, layer camera) also moves from the box to the cube with no clear straight path. With the beam tube's
  center section off, the box's lid swings 25° before it meets the lens collar (`ft_checks`' door swing), and the
  door opening is 342.9 x 241.3 mm against the 306 x 245 mm deck plate (`ft_checks`' fit table): the deck goes in
  tilted, which a planner of straight moves can't do. **To resume:** swing doors and lids open by rotation (a morph
  event that turns the door's vertices about its hinge axis, as `_lay` grows a cable), with the door held open in the
  planner's world (`JWorld.put` with the turned vertices) while the parts behind it come apart and go in, and closed
  after; the box lid's axis is the concealed hinges' L-pins (y 188.0, z 154.6, from `ft_checks.door_swing`). Let
  parts turn as well as move, so the deck can go in tilted. Then `FT_V2_REPLAN=1 python render2.py 2 3 4 5 6 7
  --plan`, compare the fades with [`fade_volume.py`](fade_volume.py), and run the renders and `compose2.py`.
- **`ft_checks.py`'s wrench check (section 9 of [`../../cad/out/checks.md`](../../cad/out/checks.md)) is not fixed.**
  The full run found, in FT-0 and FT-1 (every bed): the right-wall exhaust bulkhead union's inside nut (1/2 in.,
  under the box rim; #361 already listed it, with a crowfoot or a 10 mm longer union as the fixes), in FT-1 the
  back-wall union's too (the box and the gantry uprights), and the exhaust tee's two 3/4 in. nuts and its backup
  flats (boxed in by the XY2-100, +-15 V and interlock cables and the PC tower). In FT-1V: the pump elbow's KF25 wing
  nut, against the pump valve's clamp.
  Each fix moves a part, which changes the model's hash, and every chapter would have had to be planned and drawn
  again. **To resume:** make up the exhaust tee before those cables are routed (an assembly-order note in
  `gv_model.py`'s tee, or a check that lets cables be pushed aside), clock the FT-1V elbow's KF25 clamp so its wing
  nut faces away from the valve's, then `python cad/ft_checks.py` and the video steps above.
- **E2, the doser bridge as a later dated purchase, was not done.** Ordered after FT-1T3's milestone (Jan 20), its
  box would arrive inside chapter 7's dates (FT-1V, Jan 28 to Feb 4), so chapter 7 (30 minutes to draw) and chapters
  0, 6, 8 and 9 would have had to be drawn again after the main items. To resume: in `orders/mock_orders.py`, add
  parts.csv's M5 as a later purchase (ordered the first working day after FT-1T3's milestone, with a bench day for
  the line tube, in its own box, and no stage bar of its own); rerun `mock_orders.py`, `narration2.py tts 0 6 7 9`,
  and chapters 0 and 6-9 (`render2.py`, `compose2.py --seg`, then the steps above).
- **Not reproducible bit for bit:** the planning order depends on Python's string hashing (`PYTHONHASHSEED=0` was set
  for this run). Chapters 0, 2-6, 8 and 9 were drawn before the last change to `story2.py`'s timing (f063e37a: a part
  dropping onto another waits for it to land), and chapters 1 and 7 after it. Drawn again with the committed code,
  the earlier chapters would run a little longer: chapter 5 runs 48.3 s instead of 46.5 s. Their audits found no
  part dropping into another. The plans are cached per chapter under the model's hash (`$FT_VIDEO/cache/v2-seq-chN-<hash>.json`);
  chapter 7's plan takes about 40 minutes.
- **The schedule's boxes predate two late changes:** `orders/` was run before the dump glands (E8) and the KF25 elbow
  were added, so neither is in a box (each well under $500).
- **The Hugging Face copy:** this job has no Hugging Face token. The video is on YouTube and in this folder.
