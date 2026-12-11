# Execution plan: the fastest way to a first version that prints (PR 266)

Sterling asked on PR 266 (2026-12-11) for the fastest way to get a first version of this machine printing, whoever builds
it and wherever it is housed. The build is in Utah, and calendar time is the constraint, not money. This note answers his
five points: the first version, the long-lead items, machining, the schedule, and the site and its approvals.

How this was made:
- **Public sources only.** Every lead time is a vendor's or shop's own published words, read on 2026-12-11 and cited,
  or "quote needed" where nothing is published.
- **Nobody was contacted:** no vendor, shop or office. No quote was asked for, and no account was used.
- **Lasers, optics and control electronics:** none made in the PRC ([`decisions.md`](decisions.md) item 3 and D8).
- **Names:** no people are named. Companies appear only as vendors and shops.
- **What this plan covers:** this machine (PR 266) only. FT-1 ([PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294)), the
  fast-track machine that [`decisions.md`](decisions.md) item 1 builds first, has its own plan.

*Sections 2, 4 and 5 and the short answer are being filled in; this commit has section 1 (the first version) and section 3's
work packages.*

## 1. The first version (v1)

### 1.1 What v1 is

**v1 is today's default model with B3 as its only build module, worked by hand.** That is the smallest configuration that
prints all three things asked for:

- **Single tracks and cubes** go on B3's 112 × 51 mm plate. A cube build needs at least 187 g of powder, B3's smallest load
  ([`tensile-bars.md`](tensile-bars.md) §10.6).
- **Three sub-size E8 flat bars a build:** 152 g dosed, about 2.9 h ([`tensile-bars.md`](tensile-bars.md) §10.3). B3's
  gas, scan field and recoater were checked with the model as it stands, and B3 is drawn (15 sheets).

**Why B3, of the two bar modules you listed as deferrable.** v1 can't defer both B3 and the M50C. No round module makes a
sub-size bar: the L75's Ø75.8 plate is shorter than the 104 mm blank, and the round modules' 40 mm stroke is shorter than an
upright bar's 107 mm ([`tensile-bars.md`](tensile-bars.md), short answer). B3 is the faster of the two:

- **Its bore is cut by wire EDM** in a 316L block. That skips the M50's honing loop: turning, welding, boring, honing outside
  and shipping both ways. That loop is 3–6 weeks that no shop has quoted, and it sets the date in most of
  [`manufacturing-route.md`](robot-build/manufacturing-route.md)'s routes.
- **It needs no R2.** The M50C needs a side reservoir, which isn't designed, or about five refills a build
  ([`tensile-bars.md`](tensile-bars.md) §10.4).
- **The M50C's 110 mm bore would be honed too.**

**What v1 keeps from the default model:**

| Area | Kept | Notes |
|---|---|---|
| Chamber | frame, floor (119 × 100 port), lid (Ø88 bore), door with its balance, cover-slide drawer, window (Edmund 29-631) and Ø100 slides, gas knife, liners | as drawn, with the lid's drawer slot fixed (§1.3) |
| Gas | pump-down and backfill, recirculation at 200 + 40 L/min, filter, O₂ analyzer, dew-point sensor, relief, sonic orifice | G1–G9. The blower (G4) is still open (§2) |
| Laser chain | laser, collimator, shutter and dump, galvo, f = 160 f-theta, scan card | L1–L7, C1 |
| Motion and powder | recoater (blade or brush), Z (KR2602A-0160), metering base, the L reservoir with B3's 70 mm outlet insert, overflow bin with its cams | M1–M5, R1 (L only) |
| Build module | B3, four plates, its heater stack, the two zero-point clamps with release air | B1 (B3 only), H1 (B3's stack), B3 (2 pins), B4 |
| Controls and safety | ClearCore, PLC, safety controller, guard lock and guard-position switch, E-stops, key, emission lights, guard and sliding door, UPS, PB1 | C1–C6, S1–S9, E1–E5, D2 |
| Monitoring | step 0 (ports cut; the left-wall port and the lid's LP port blanked; the guard's vents and bulkhead) and step 3 (layer camera and its lights); T1 power head, T3 calibration tools | T2's photodiode is optional: it doesn't gate a print |
| Powder | bought AlSi10Mg, 20–63 µm (item 18's cut), loaded into the L reservoir by hand in the glovebox | P1, P2 |

**v1 by hand.** A person changes B3's plate with the plate lifter, swaps cover slides, empties the bin and fills the
reservoir in the glovebox. With the release air on, a person also swaps B3 itself, following [`modules.md`](modules.md)
§2.1's procedure for a swap without the robot. The robot route (D8) and the powder station (item 17) come later. v1 doesn't
need item 17's robot station: its first powder is bought, not taken from the atomizer.

**Four places where v1 departs from a decision, so they need Sterling's agreement:**

| Decision | What v1 does |
|---|---|
| Item 17: a robot moves the powder | uses the hand fallback, with bought powder |
| Item 16: buy monitoring steps 0–6 | buys steps 0 and 3 now and steps 1, 2 and 4–6 after the first prints; the ports are cut either way |
| Item 4: B3 and the M50C both now | B3 now, the M50C in the second pass |
| Item 2: a new IPG laser for this machine | the same, unless a second used single-mode laser is bought for v1 (§2) |

### 1.2 What's deferred, and what it saves

The parts and hours come from [`v1_parts.csv`](analysis/out/execution/v1_parts.csv), made by
[`v1_packages.py`](analysis/execution/v1_packages.py) from `hours.py`'s table. The dollars are the BOM lines' own ranges.
Where only part of a line is deferred, the split is my estimate.

| Deferred to the second pass | Made parts and machining | BOM, saved (est.) | Unfinished design work it takes off v1's path |
|---|---|---|---|
| **Every module but B3, and the port insert:** S25, M50, L75, M50C (the M50 first, in v1.1) | the M50's 15 parts, 78.7 h; S25, L75 and the M50C have 29 more sheets, never in the hours (the L reservoir's lid and pull tab, drawn with L75, stay in v1) | about $7,800–13,700: B1 less B3 ($3,300–7,300), H1's three other stacks ($3,750–4,270), the S and M reservoirs (~$300–900), 8 of the 10 SPC-HT pins ($480–1,200 at the line's $60–150 a pin) | the M50's honing, which no shop has quoted; the 110 mm honed bore; changing between round modules and B3, which still needs a person for the port insert |
| **R2, the M50C's side reservoir with an auger** | not designed | $1,000–2,500 | all of it: R2 isn't designed |
| **Robot handling:** A3's door drive, the robot-only parts, the robot tooling, D1's dock | 6 parts, 21.6 h (AprilTag plates, the guard-door handle, the door drive bracket, two grip fins, the bin's sensor bracket); robot tooling not in the hours | A3 $1,140–1,290; D1 $540–5,630, less the argon and exhaust lines that v1 still needs | commissioning the 29 robot jobs, the B3 plate fingers, the dock (PR 318's choice) and the powder station (P3: no part numbers, no quotes) |
| **Monitoring steps 1, 2 and 4–6 (T4), steps 7–8 (T5), closed-loop control and its FPGA box (T6)** | none: the ports are cut in v1 | about $6,400–9,000 of T4's $9,620–13,650 (steps 0 and 3 stay, $3,200–4,600); T5 and T6 are at qty 0 | the export-control question for closed loop (item 14; drafted, not sent), the AE sensor's quote, the FPGA box's design |
| **A1's fiber-optic sensor, NFC tags and load cell** | none | about $500–1,000 of A1's $1,570–2,060 (est.) | takes the Omron E3NX-FA41, with its 33-week lead, off the order |
| **Total** | **21 parts, 100.3 h off the default model's 370.5 h** | **about $17,000–33,000** off the BOM's $123,500–196,200 | |

**Machining hours barely move: v1 is 70 parts and about 350 h, against 76 parts and 370.5 h.** B3 and the L reservoir add 15
parts and about 79 h, estimated from the M50's matching parts, since `hours.py` reads only the default model. B3 replaces
the M50 almost part for part. What v1 saves is weeks, not hours:
- the honing loop on the M50;
- R2, the robot tooling and the powder station, none of which is designed or chosen;
- the 33-week fiber amplifier.

Hours matter less here anyway: with four shops working in parallel (§3), the calendar is set by the largest package and
its queue, not by the total.

### 1.3 What has to close before the design freeze

These are v1's own open items. The first three are purchases with no catalog part chosen yet. §2 gives the status of each.

1. **G4, the gas-tight recirculation blower.** No catalog part was found on 2026-11-25. If one can't be had within the
   machining window, v1 can run **once-through**: argon in and straight out to an exhaust, at 240 L/min. That is about 42 m³
   a build, from liquid argon (check that the dewar's vaporizer can deliver 240 L/min continuously). §2 and §5 cover what
   that costs the site.
2. **L4, the shutter for 500 W CW or more.** No catalog shutter has a published price or lead time.
3. **S2's guard-position switch.** The IDEC HS6B-12B05 has a 27-week lead time, so a stocked switch has to replace it.
4. **The lid's cover-slide drawer slot is drawn enclosed, so it can't be cut as drawn** (`hours.csv`'s note on the lid):
   open it from below, or plan a sinker EDM. It's the one machined part with a known blocker.
5. **Two parts have no drawing sheet:** the L reservoir's body and B3's outlet insert. Both are in the model
   ([`cad/lpbf_low.py`](cad/lpbf_low.py), the outlet insert at line 1426), but [`drawings/index.csv`](drawings/index.csv)
   has neither.
6. **The SPC-HT mini 20 clamping pin's dimensions.** The model draws it Ø20 × 14 because SCHUNK's page as read had no
   drawing (BOM line B3's TODO). B3's two arms carry these pins.
7. **A machinist's review of the drawings.** No machinist or engineer has checked any of the 182 sheets
   ([`drawings/README.md`](drawings/README.md)). §3.3 lists the parts to review first.
8. **The DC supplies (C4, H2).** Mean Well is made in China, and D8 left open whether its rule covers power supplies. Decide
   before ordering; §2 has stocked alternatives.
9. **The laser for v1** (item 2): wait 12–15 weeks for the new IPG, or also buy a second used single-mode unit (§2).

## 3. Machining

### 3.1 Five work packages for parallel shops

v1's 70 machined parts split by machine type, material and tolerance. Sheet parts and weldments are a sixth package, E.
The hours are `hours.py`'s (CAM, setups, cutting, deburring and inspection) for the default model's parts, and my estimates
for B3's and the L reservoir's. An outside shop does its own CAM, so these hours are a measure of size, not of what a shop
will quote. The part-by-part list is in [`v1_parts.csv`](analysis/out/execution/v1_parts.csv).

| Package | What | Parts | Hours | Largest | Kind of shop |
|---|---|---:|---:|---|---|
| **A. Chamber shell and seal parts** | frame, floor plate, lid, door, cover-slide drawer, window flange and ring, camera viewport adapter and ring, LP cap, LW and BW clamp rings, recoater spacer ring and bearing housing, metering base | 15 | 94.1 | frame 16.6 h, floor 9.2 h | 4th axis or 5-axis (the viewport boss is on a compound angle); a 5-1/2 in. 6061-T651 blank; Ra 0.8 µm seal lands, half-dovetail grooves, 123 + 82 holes in the frame and floor |
| **B. B3 module and the zero-point parts** | B3's body (the 316L block), gland plate, rod end with seven weld-in feedthroughs, hollow rod, piston head, four plates, heater block, Macor rings, striker disc, two arms, handle, field-stop insert; the zero-point plates, posts and valve bracket | 15 | 79.3 + 5–8 h of wire EDM | the body, 9 h milling + EDM | wire EDM (112.52 × 51.4 mm bore, R5 corners), TIG welding of 316L, passivation; general CNC for the 6061 parts |
| **C1. Large plates** | two MIC-6 base plates (730 × 480 and 590 × 550), the optics bridge (605 × 370 × 25), its four welded posts (60 × 60 × 511), the chamber legs | 5 | 35.9 | process base plate 8.8 h | at least 30 in. of X travel, or profile-cut (waterjet or laser) and then drilled and tapped |
| **C2. Small 6061 brackets and blocks** | Z flange, bracket, lift arm and sensor bracket; recoater carriage, arm, holder, motor bracket and standoff, sensor clamps; galvo riser, f-theta adapter ring (M85 × 1 internal thread), beam tubes; layer light heat sink, clamp and bracket; door handle, draw-latch brackets, PB1 stand; the L reservoir's lid, pull tab and outlet insert | 22 | 86.5 | layer light heat sink 8.4 h | 3-axis, general tolerance; an instant-quote CNC service |
| **D. Mechanisms** | the overflow bin's cam shafts, lobes, cranks, grips, brackets and front support; the door balance's shaft, cranks, housing and spring seat | 13 | 53.7 | balance shaft 5.9 h | lathe work in 17-4 PH H1025, 303 and acetal, with small milled 6061 parts, at one shop so that the fits match |
| **E. Sheet and weldments** (bought finished; not in the hours) | the overflow bin (316L, welded, Nitronic 60 rails), the three plenums, dose chute, gas knife, liners, the L reservoir's body and shutter, B3's radiation shields, the guard's panels and sliding door, the operator panel box, the guard's light traps and exhaust plenum, the bulkhead plate | about 25 | – | – | laser cutting and bending, then TIG welding of 316L sheet; black anodize for the light traps |

**What sets the machining time.** Package A carries the two largest parts, every seal face and the only 4th- or 5-axis
work, so it is the critical package. Package B is next: its wire EDM, welding and passivation each go to a specialist, in
series. C1, C2, D and E are ordinary work that instant-quote services and job shops turn quickly.

*Section 3.2 (Utah shops and online services) is being filled in.*

### 3.3 The parts that most need a machinist's review before release

In order of the risk they carry to the schedule:

1. **The chamber lid:** the cover-slide drawer slot is drawn enclosed and can't be cut. Open it from below, then cut the
   ledges with a 1/4 in. keyseat cutter, or plan a sinker EDM ([`machining.md`](machining.md); `hours.csv`'s note).
2. **The frame (process chamber body):** a through-frame from 5-1/2 in. plate, its four walls cut on a rotary, 123 holes, the
   LW and BW ports, the upper inlet slot and Ra 0.8 µm seal lands. Its CAM is written and simulated for BYU's VF-4 and
   HRT210 ([`machining.md`](machining.md)), but an outside shop will program it again. Review the fixturing and the
   thin walls.
3. **B3's body:** a 112.52 × 51.4 mm bore with R5 corners and 10 mm walls, cut by wire EDM in 316L. The plate keeps a
   54–72 µm hot gap ([`decisions.md`](decisions.md), the B3 bore entry), so the wire's tolerance, the recast layer
   and the finish under the PTFE wiper matter. Ask where the start hole goes, and whether to stress-relieve the block
   first.
4. **The floor plate:** the 119 × 100 R12 port, the 135 × 129 R20 rebate 6 mm deep underneath it, with inserts in the
   rebate's ceiling, the O-ring groove and 82 holes.
5. **The camera viewport adapter and boss:** its bore and boss are on a compound angle. That needs a 5-axis machine or a sine
   plate on a 4th axis, or a redesign as a turned boss on a single-tilt seat.
6. **The door and the cover-slide drawer:** half-dovetail O-ring grooves. Use a dovetail cutter, or change to a plain groove
   with a molded seal.
7. **B3's rod end:** seven weld-in feedthroughs TIG-welded into a 316L block. Check weld distortion and leak tightness, and
   order the feedthroughs early (§2).
8. **The weldments:** the overflow bin, the three plenums and the optics bridge posts. Their flange faces are machined after
   welding, and the posts' tube is closed inside.
9. **The zero-point posts, plates and B3's arms:** their interface to the SPC-HT pin is drawn from an assumed size (§1.3
   item 6).
