# A BYU-built recoater for FT-1, and the January tests that decide it against the used Zaber (PR 484)

**Dec 19, 2026.** Sterling bought the used Zaber X-LSM150A (eBay 257294464067) on Dec 18 as the hedge. It lands
about Dec 29-30, and its 30-day return window closes about Jan 29 (`budget-35k/bought.csv` M1d). This folder
designs a BYU-built recoater that could replace it, plans the bench tests that decide between them by Jan 20, and
prices both against the $35,000 cap. Every number is labeled published, model or estimate where it's first used;
the tests turn the estimates into measurements.

![The module in FT-1's box, T3 bed, left park](out/render_iso.png)

## Recommendation

**Zaber now and custom later.** Keep the used Zaber for first coupons, and build the BYU stage after them as the
upgrade in place of the base plan's $3,004 X-LSM150B (route B in [Cost](#cost-and-the-35000-cap)). The January
bake-off below (route C) doesn't fit under the cap. It would need about $930 of room by Mon Dec 21; the remedies
here find about $500, and the other $430 or so would have to come out of the base plan's now list. If Sterling finds
that room, the Zaber goes back only if the BYU stage passes T1, T1b, T2 and T3 by Tue Jan 19, and he decides on Wed
Jan 20.

- **The money doesn't work the way the brief expected:**
  - The BYU parts come to $1,561 with tax and shipping. A Zaber return brings back only $873-1,172, because the
    import fee and the return shipping stay spent.
  - The base plan itself has only $787 of headroom today (base branch 5e5e60ac, Dec 19).
  - So holding both through January is $930 over the cap, and stays over if the BYU stage fails. A pass and a
    return leave between $56 over and $243 under, not about $1,300 of headroom.
  - The remedies (brass fittings for the purge branch, the shop's 6061 and screws, a beam coupling, ME Orders) find
    about $500, mostly estimates. That still leaves January $432 over. Venting the pocket instead of sweeping it
    would save about $100 more than the brass branch, but the buoyant model says the vent may fail T3
    ([`out/purge_model.md`](out/purge_model.md)).
- **Over the whole machine, both BYU routes beat the base plan,** because the stage replaces the later X-LSM150B:
  - route B saves about $1,100 and leaves January's cap alone;
  - route C saves $1,900-2,200, if it passes.
- **Test the Zaber when it lands, whichever route.** It is used and has no encoder, so T0 and T1 are its
  acceptance test, run the day its X-USBDC lands: Dec 30 if it is in, but Zaber's holiday notice may hold it to
  about Jan 8-13 (estimate), so by Wed Jan 13 at the latest. If it fails, it goes back: any return on it is opened
  by Fri Jan 22, a week inside the window that closes about Jan 29 (the base branch's rubber-duck,
  `shop/rubber-duck-dec18.md` section 7). The
  indicator for it (the iGaging 35-A67-25 on the shop's stand, $129 with tax) is needed on either route.
- **Route B's risk is the Zaber's own T1.**
  - On a clean bench (no powder, so without the arm's share), the model gives the used Zaber 0.5-1.6 µm of scatter
    and the BYU stage 0.4-1.3 µm, against the 1.5 µm mark ([`out/requirements.md`](out/requirements.md) §1). So
    the Zaber could fail.
  - If it does, it goes back, and the BYU stage is built in January on route C's dates with the refund paying for
    it. That lands at the cap ($56 over to $243 under before remedies), so take the brass branch or the shop's 6061
    as well.
  - Order the BYU parts the day T1 fails. If that is Dec 30 and the stock lands by Jan 6, the shop dates hold; a
    fail on Jan 8-13 moves them by about as many days. Either way, first coupons wait for the BYU stage.
- **On paper the BYU stage is a little more precise than the Zaber, because its arm is stiffer.**
  - Predicted blade-height scatter in FT-1: 0.7-1.8 µm (one sigma) for the BYU stage, against 0.7-2.4 µm for the
    X-LSM150A ([`out/requirements.md`](out/requirements.md) §1, model). On the clean bench: 0.4-1.3 µm and
    0.5-1.6 µm.
  - Much of it is the arm and the powder's push on the blade. CalculiX, by the base FE's method, gives the BYU arm
    and its seat 10.2-12.2 µm/N of lift at the blade (Ø40-T3), against 11.0-16.8 µm/N for the hopper on the
    X-LSM's upright with its carriage taken rigid ([`out/arm_fe.md`](out/arm_fe.md), model). The seat's contacts
    are about 3 µm/N of that (Hertz).
  - The rest is the guide's running scatter, an estimate for both. Only T1 can say which stage is better, so T1
    runs on both, and T1b measures each arm's stiffness.
  - Not counted: the BYU seat's re-seat after each dose (below), which no model gives.
- **Its crash breakaway lets go lower than first drawn:** 2.5-4 N along x at the blade, not 8-10 N
  ([`out/seat_statics.md`](out/seat_statics.md), model), and while spreading the seat still holds about 5 times the
  powder's drag. A hit then peaks at 8-15 N, inside the 20 N limit, if the return also runs at 40 mm/s. At ftctl's
  104 mm/s the hopper and arm alone could reach 22-40 N on the fresh layer ([`out/requirements.md`](out/requirements.md)
  §3, upper bounds).
- **But the hopper's vibration motor will knock it loose at every dose** (same file, model). The motor's unbalance
  turns 19-36 N at 133-183 Hz; the seat holds 2.4-3.6 N at the motor, and the arm on its seat has modes in that band,
  so nothing isolates it. More magnet pull or a bigger seat can't close that gap. The vibrator stops before the
  plate, so this costs precision only if the seat doesn't come back to the same height after each dose. T1b
  measures exactly that: first the seat alone on the bench on Fri Jan 8, then a dosing run (T1 at point C with a
  dose before each stroke) on Jan 13. If it fails, the arm gets bolted down and the breakaway goes, which is a
  redesign: one more reason not to bet January on the BYU stage.
- **It does what the used Zaber can't:**
  - 40 mm/s spreading, where the used Zaber tops out at 26 mm/s;
  - a closed loop: the CL42T's encoder reads 2.5 µm a count, and the X-LSM150A has no encoder;
  - no motor or electronics inside the box.
- **It is built for dry argon and powder, but not yet tested in them.**
  - The frame is metal, and the motor sits outside the box behind a sealed stainless housing.
  - The switches are inductive, and the covered pocket is swept with argon.
  - The review is in [`argon-review.md`](argon-review.md). What still breaks Sterling's materials rule as bought:
    - the MGN12H's plastic end caps;
    - the ball nut's plastic parts;
    - the PVC cordsets.
  - The BOM's `later` lines replace them (THK RSR12M1N, PTFE cordsets) if T3's moisture reading or a powder check
    asks for it.
- **Why not "custom" now:**
  - Nothing is tested yet.
  - The SFU1610 kit's only US seller has no feedback.
  - Returning the Zaber before the tests would bet the first coupons on an unproven stage.
- **Why route B, not route C:**
  - Route C is over the cap even with every remedy.
  - The breakaway's response to the vibrator is unknown until the early seat check on Fri Jan 8, after the parts
    are bought.
  - January's shop and people are already busy with FT-1. Route C fits about 35 h of making and 22.5 h of tests into
    the gaps; route B does the same work after first coupons.
  - First coupons were already planned on the used Zaber ([the PR's answer](../README.md#the-answer)), and its
    section 1 accepts slower spreading for them, so route B changes nothing there.
  - Route C's gain over route B is the Zaber's refund, about $800-1,100, and only if it passes.

## Pass marks

From [`tests/README.md`](tests/README.md), which has the steps as a checklist. Every mark is this plan's, set from
[`requirements.csv`](requirements.csv); the analysis script [`tests/analyze.py`](tests/analyze.py) applies them.

| Test | Pass mark |
|---|---|
| T0, indicator floor | sigma ≤ 0.5 µm; for an indicator with 1 µm counts, all 20 readings on two adjacent digits |
| T1, blade-height repeatability: 20 strokes at each of L, C, R (x = -45, 0, +45) and both ends of the cord | at every point: sigma ≤ 1.5 µm; every stroke within ±5 µm of the point's mean (goal ±3 µm); the last five strokes' mean within 2 µm of the first five's. Straightness is recorded and flagged over 30 µm, not gated |
| T1b, the arm and the breakaway (BYU; the stiffness on both) | early, on the bench: 20 doses read at the blade meet T1's marks, before and after 3,000 more, and the height moves ≤ 5 µm; release along ±x between 2 and 20 N at the blade (model 2.5-4.2); tipping forward takes ≥ 2 N pulled down at the blade; 30 s of the hopper's vibration moves the blade ≤ 5 µm; every re-seat (after a release, or set back by hand) within ±5 µm of their mean; the dosing run (T1 at point C, a dose at the left park before each stroke) passes T1's marks. The blade's stiffness is recorded and flagged over 25 µm/N (model about 12 for the BYU T3 arm) |
| T2, 3,000 strokes in AlSi10Mg (or the surrogate) | no CL42T alarm; every home edge within ±0.1 mm of the first homing; the spread current's median over the last 100 strokes ≤ 1.2 times the first 100's; then T1 passes again, with each point's height moved ≤ 5 µm |
| T3, the box with the module (B) against FT-0's purge (A) | to 1000 ppm O₂: ≤ A + 1 min and ≤ 1.3 A; idle floor ≤ A + 50 ppm and < 500 ppm; O₂ rise in a 30 min hold ≤ 1.5 times A's; water at the end of the purge no higher than A's within the sensor's resolution |
| Seal check (proposed) | the turning shaft's seal leaks ≤ 0.02 mbar·L/s more than a blank flange |

**Rule (route C):** return the Zaber only if the BYU stage passes T1, T1b, T2 (with T1 after it) and T3 by Tue Jan
19. Sterling decides and opens the eBay return on Wed Jan 20, and any return on the stage by Fri Jan 22 at the
latest. If the Zaber fails its own T1, return it whatever the BYU result. If a BYU test is late or unclear, keep the
Zaber. On route B the same marks decide whether the BYU stage replaces the X-LSM150B upgrade.

## Dates

From [`schedule.md`](schedule.md), a draft for the people named to confirm. The table is route C. On route B only the
Zaber's own T0 and T1 stay in December and January; the BYU build and tests run after first coupons, ordered through
ME Orders, on the same sequence.

| Date | What |
|---|---|
| by Mon Dec 21 | Sterling picks the route. On route C, he orders `bom.csv`'s `now` lines and the lean `tool` lines on the card; on route B, only the indicator (the iGaging 35-A67-25) for the Zaber's T1 |
| by about Dec 22 | The recoater's step/direction channel goes onto the piston and hopper board before its JLC order |
| Dec 22-30 | Parts arrive; the screw kit is measured and `SCREW_EXTRA` set; CAM (Audrey, Brandon reviews) |
| Dec 30, or the day its X-USBDC lands (about Jan 8-13 if Zaber's holidays hold it) | T0 and T1 on the Zaber at 26/26 mm/s, and T1b's stiffness check (Josh, Audrey); its acceptance by Wed Jan 13 at the latest |
| Mon Jan 4 | The deck MK-01 goes to OSH Cut with the ten M5 holes added to its DXF, whichever route |
| Jan 6-11 | Made parts in 117 EB in the hours the shop plan leaves free: 18.5 h of machine time (one of Jacob, Carl or Gage; Ronnie on Jan 8) |
| Fri Jan 8 | T1b's early seat check: the carriage and the Ø40 arm on the bench, 20 doses read, 3,000 more, 20 read again (about 1 h). If the seat doesn't come back, the BYU route stops that day |
| Tue Jan 12 | Bench work, seal check, assembly (Ronnie and the helper) |
| Wed Jan 13 | T0 again; T1 at 40/104 and 26/26 mm/s; T1b, the arm and the breakaway, with its dosing run |
| Thu-Fri Jan 14-15 | T2, 3,000 strokes; T1 after T2 |
| Tue Jan 19 | T3: the module goes into FT-1's box as its recoater (Chris, Josh) |
| **Wed Jan 20** | **Decision; Sterling opens the eBay return if the BYU stage passed** |
| Fri Jan 22 | The last day to open any return on the Zaber |
| about Fri Jan 29 | The return window closes |

- **First tracks (about Jan 14) don't move.** FT-0 is spread by hand, without stages.
- **First coupons (about Jan 26-27) move 0-1 working day.** That covers half a day to commission the recoater as
  ftctl's second step/direction axis. If the BYU stage fails, the Zaber goes into its drawn place on Jan 20 instead.

## The design

The base design's recoater ([`fast-track/cad/`](../../cad/)) carries the X-LSM150B behind the bed. The box is a
bought 16 x 12 x 8 in. enclosure, so redrawing it wasn't needed: the BYU module fits in the same place, at the same
volume, with two new holes in the left wall. CAD: [`cad/byu_recoater.py`](cad/byu_recoater.py) (CadQuery 2.8). Fit
check: [`out/fit_check.md`](out/fit_check.md).

![Section through the module](out/render_section.png)

- **Guide (beside the bed, not under it):**
  - Two MGN12 rails, one above the other, on the back face of a vertical 416 stainless rail plate MK-41.
  - Its front face is a solid wall 42 mm behind the T3 plate's back edge (56 mm behind the Ø40's) and 22.5 mm
    behind the T3 well block.
  - 416's expansion is close to the rails', so the rails barely bow. The plate is held at its left end and slides in
    x-slots elsewhere, so what bow is left goes sideways, not up and down
    ([`out/review_calcs.md`](out/review_calcs.md) F1, F1d, F2).
- **Carriage MK-43:** one 6061 piece. Its top carries a magnetic kinematic seat:
  - three 440C balls in the arm's foot sit in three pairs of hardened 52100 pins (416 pins would dent: 1.9 GPa of
    contact pressure at rest, [`out/seat_statics.md`](out/seat_statics.md));
  - two pot magnets hold it down, with 304 shims to set their gap;
  - along x the arm lets go at about 2.5-4 N at the blade ([`out/seat_statics.md`](out/seat_statics.md), model).
    The blade is 91.5 mm in front of an 11 mm seat, so the twist sets the release more than the magnets do.
  - Each bed keeps its own arm and hopper: MK-46 for the T3, MK-47 for the Ø40. Both keep the base arm's front end,
    so the hoppers bolt on as drawn.
  - In a crash the arm tips off the seat. It doesn't drive the blade into the plate.
  - The hopper's vibrator lifts it at every dose (model), so it re-seats before every stroke. T1b's dosing run
    measures how well.

  ![The breakaway seat and the arm's foot](out/render_breakaway.png)
- **Screw:** an SFU1610 (16 mm, 10 mm lead, C7) on a BK12, floating in a 440C 6000-2Z at the right.
  - The desktop-LPBF recoater's screw is McMaster's M12 x 10 mm (4566N101 with its 4566N401 nut). That costs $433
    before supports, and it comes 500 mm long with plain ends, so BYU would cut it and turn both journals.
  - The SFU1610 kit has the same lead, machined ends and both supports for $57
    ([`reads/bom-reads-2026-12-19.md`](reads/bom-reads-2026-12-19.md) §1). McMaster's delivers next day, so it is
    the backup if the kit's seller doesn't ship.
  - The piston's SFU1204 is the drawn fallback, and it also fits (`python fit_check.py sfu1204`).
  - The kits are sold 300 mm overall, and the drawing has 280.5 mm. Measure the kit and set `SCREW_EXTRA`: the
    floating bearing moves into a block MK-42d past the right end plate. 26.5 mm fits with no clashes
    ([`out/fit_check_extra26.5.md`](out/fit_check_extra26.5.md)).
- **Motor, outside the box:**
  - A second 1-CL42T-S05-V41 kit, the piston's own model: one driver type, and ftctl's step/direction backend for
    both axes.
  - It turns the screw through a 1:1 GT2 belt (30T pulleys, 56 mm centers) and a Ø10 h6 hardened 420 stainless
    shaft. The shaft runs in a turned 303 housing MK-48 through the left wall, with two 440C bearings, two FKM lip
    seals and an FKM face O-ring.
  - The belt is there because FT-1's gantry has a brace pivot right in line with the screw outside the wall. The
    motor slides 2.5 mm either way on its plate to tension it.
  - An all-metal bellows coupling joins the shaft to the screw inside.
- **Sensors:** inductive M8 home and over-travel sensors (no contacts in the box), on a 304 bar above the nut,
  facing 430 flags on the carriage. Their cordsets leave through the box's existing M20 gland.
- **What it shares with the piston:** the CL42T kit and ftctl's step/direction backend, MGN12 rails and the
  DW-AS-623 sensors. It doesn't use the piston's AS5311 magnetic scale:
  - on the piston, the scale checks step-to-step travel, which sets the layer thickness;
  - the recoater only has to stop to about a millimeter in x, and the CL42T's encoder already reads 2.5 µm a count
    ([`out/requirements.md`](out/requirements.md) §2);
  - a scale would put a powered board and a moving cable in the box and still wouldn't measure blade height. T1
    measures that directly.
- **Covers:**
  - bent 304 sheet in two halves, with PTFE lips over the carriage's slot;
  - FKM wipers in 304 retainers on both ends of each block;
  - an end cap over the floating bearing.
- **Purge:** the covered pocket holds 0.92 L of gas (CAD; the purge model takes 1.0 L). A 1/8 in. 316 branch from a new left-wall bulkhead
  sweeps it at 1.5 L/min. The box then reaches 100 ppm O₂ in 4.7 min, against 4.4 min with no stage
  ([`out/purge_model.md`](out/purge_model.md), model).
- **Grounding (S17):** a braid from the carriage to the fixed holder bar, and a jumper across the breakaway (not
  drawn).
- **Lubricant:** flush the factory grease, then a thin film of Krytox GPL 205 (PFPE in PTFE, to 204 °C) on the
  rails, screw and bearings. The module runs at 35-39 °C with the box fan (71 °C without). The T3 block's 200 °C
  face puts about 0.5 W on the rail plate (model).

**What changes in FT-1:**
- two holes in the box's left wall (Ø40 for the housing, Ø12 for the purge bulkhead);
- ten M5 tapped holes in the deck MK-01. Add them to its DXF before the Jan 4 OSH Cut order whichever route is
  chosen, as the base branch's rubber-duck asks: cut there they cost nothing, while a finished deck goes back on the
  VF-4 for about 1.5-2.5 h (its estimate). The deck sits inside the box, so unused holes don't leak;
- the well-block leads re-routed over the module's left end to their gland;
- the vibration motor's cable re-routed over the back cover;
- the Zaber, its shield MK-12 and its bracket out;
- in ftctl's `config.py`, the recoater on the second step/direction axis and `return_speed` 40 mm/s, so a hit on the
  fresh layer stays inside the crash limit (`out/requirements.md` §3).

If the Zaber stays, the Ø40 hole gets the blank flange and the Ø12 hole a plug.

**Inside the box:**
- 6061, 416, 304, 316, 430 and 440C, the seat's 52100 pins, plus the 303 housing and the 420 shaft where the drive
  comes through the wall;
- NdFeB magnets in plated steel cups;
- FKM, PTFE, PFPE grease;
- as bought, also the MGN12H's end caps, the ball nut's parts and the PVC cordset jackets (the `later` lines).

The hopper's vibration motor (QFF-130DHVZ-12290, the base design's) is a brushed DC motor by every sign. That breaks
the no-brushes rule for FT-1 whichever stage carries it. It belongs to the hopper, not to this module.

**Drawings** for every made part (DXF profiles and STEP solids): [`cad/drawings/`](cad/drawings/README.md).

![Drawings 1](out/drawings_1.png)

### Checks

- **Fit in FT-1, 0 clashes:**
  - checked at both hard stops, both soft ends, both parks, the middle and between the parks;
  - for both beds and both screws, and with the longer screw;
  - the drive outside the wall clears the gantry's brace pivot and back upright.
- **Crash, model ([`out/requirements.md`](out/requirements.md) §3):**
  - A hard hit peaks at F = v·√(m·k), with k the arm's stiffness along x at the blade. These are upper bounds: a
    rigid obstacle, no damping, and the silicone cord, which a low curl meets first, left out.
  - With the seat jammed, the BYU stage's 10 mm lead gives 39-71 N at 40 mm/s and 101-186 N at 104 mm/s (T3 and
    Ø40 arms). The X-LSM150A gives 28-101 N at its 26 mm/s top, with no breakaway.
  - Once the breakaway lets go, only the hopper and arm hit: 8-15 N at 40 mm/s, but 22-40 N at ftctl's 104 mm/s
    return, which passes over the fresh layer before the plate steps down. So the BYU stage returns at 40 mm/s too
    (a setting: about 2.1 s more a layer, still about 1.9 s quicker than the used Zaber).
  - The crash limit is then 20 N at the blade on both strokes, set by the breakaway, not by motor current.
- **A 50 N hit with the seat jammed (hand calc, this README, and CalculiX):**
  - Load: 50 N in x at the blade, 91 mm below the T3 arm's center line. That twists the arm by 4.6 N·m, and bends
    it by up to 5 N·m where the gusset ends (y 63), for a hit at the blade's far end.
  - On the arm's 16 x 8 mm bar that is about 18 MPa in torsion and up to 15 MPa in bending: about 35 MPa combined
    (von Mises, with both peaks taken at one point). The riser's 40 x 8 mm section sees up to 9 MPa in torsion and
    under 1 MPa in bending.
  - 6061-T6 yields at 276 MPa, a factor of about 8, so nothing yields.
  - CalculiX on the arm and hopper, with the seat held rigid ([`out/arm_fe.md`](out/arm_fe.md)), agrees away from
    the joints: the 99.9th percentile in the 6061 is 36-45 MPa. The peaks sit at the sharp corner where the arm
    meets the hopper's end wall: 78-123 MPa in the 6061, and 143-168 MPa in the 304 sheet, which yields at about
    205 MPa (annealed, minimum). Nothing yields. The hopper, the same on both stages, comes closest, and a fillet
    or the real riveted joint would ease the corner.
  - A jammed seat can hit harder than 50 N (above). Scaled linearly, the 304 corner's peak reaches its yield at
    about 72 N on the T3 arm and 61 N on the Ø40's. So a jammed hit at 104 mm/s would yield it locally on either
    arm, and so would one at 40 mm/s on the Ø40 (71 N, about 17 % past its 61 N). It is a mesh-sensitive peak at a
    sharp corner, a small plastic zone rather than a failure, and one more reason for the breakaway and the slower
    return.
  - The MGN12H blocks see about 5 N·m; HIWIN rates their static moments in the tens of N·m.
- **Thermal ([`out/review_calcs.md`](out/review_calcs.md)):**
  - 416 plate sliding on the base plate: 0.0 µm/K in z, 1.6 µm/K sideways over 300 mm.
  - Bolted along its foot, as first drawn, it would be 1.0 µm/K in z, and up to 2.7 µm/K counting the deck under
    the base plate. The 0.0 assumes the Belleville washers let the plate slip in its slots; no test here checks it.
  - The motor outside: the shaft seal's 0.8-2.5 W while turning at 40 mm/s (2.0-6.5 W at ftctl's 104 mm/s return)
    goes into the housing and the wall.

## Cost and the $35,000 cap

From [`bom.csv`](bom.csv) and [`cost.py`](cost.py) → [`out/cost.md`](out/cost.md). It reads the base branch's
`budget-35k` without changing it, and the cap check (`bom-full/check.py --cap`) still passes on the base branch as it
is now (5e5e60ac, Dec 19): $34,213 now, $787 of headroom.

All but two of the BOM's 39 lines have a price:
- 31 from the vendors' pages. Four of these have an estimated part: a pulley, a cut length, a bar size, or
  shipping.
- 3 from search snippets, and 3 estimates.
- The two left are later lines that need quotes.

The reads are in [`reads/`](reads/). With 7.45 % tax on the card:

| phase | what | total |
|---|---|---:|
| now | the January build: 27 lines | **$1,561** |
| tool | the indicator kit for T0-T2 (lean: iGaging 35-A67-25 on the shop's stand, a current sensor, a humidity sensor) | $155 lean, $518 with the Mitutoyo set ($547 with T05's glass beads) |
| fallback | the SFU1204 kit, only if the SFU1610 hasn't shipped by Wed Dec 23 | $67 |
| later | the box version's upgrades (full-metal sensors, Krytox LVP, a stainless braid, a thermocouple; THK guides and PTFE cordsets need quotes) | $444 so far |

The biggest `now` lines are the 416 rail-plate sheet ($215), the purge branch ($204), the bellows coupling ($152),
the 6061 bar ($121), the bearings ($88) and the 303 housing bar ($85 with shipping).

**Against the cap (lean tools):**

| scenario | now total | headroom |
|---|---:|---:|
| Today, base branch: the Zaber bought | $34,213 | $787 |
| The Zaber only, with the indicator for its T0 and T1 | $34,342 | $658 |
| January, both held | $35,930 | **-$930** |
| January, both held, with every remedy | $35,432 | **-$432** |
| The BYU stage passes and the Zaber goes back | $34,757-35,056 | $243 to -$56 |
| The BYU stage fails and the Zaber stays | $35,930 | **-$930** |

**Remedies for the overlap** (Sterling's choice; none is in `bom.csv`):
- brass compression fittings and copper tube for the purge branch, about $123; the sweep stays. Venting the pocket
  instead would save $220, $97 more than the brass, but the buoyant model gives 3.7-4.4 min to 1000 ppm against
  T3's 3.94 min mark, set by the top cover's lips, so it may fail T3 ([`out/purge_model.md`](out/purge_model.md));
- the shop's own 6061, $130, and its screws, $43;
- a one-piece all-metal beam coupling instead of the bellows, about $109;
- SMT's all-440C bearings, $35;
- 3/8 in. 416 with the plate redrawn at 9 mm, $24;
- the parts that can wait through ME Orders on Jan 4, $33 of tax. The eBay screw kit (its journals set the end
  plates' drawing), the GT2 drive (VXB ships in 5-10 business days) and the seat's magnets, balls, pins, grease and
  ground braid (the seat check is Fri Jan 8) still go on the card on Dec 21.

Together that is about $500 ($498), against the $930 needed.

**The whole machine, now plus later, against the base plan (A):**

| route | now | later | against A |
|---|---:|---:|---:|
| A. The Zaber kept, the X-LSM150B later (the base plan) | $34,342 | $25,346 | $0 |
| B. The Zaber kept, the BYU stage after first coupons in place of the X-LSM150B | $34,342 | $24,239 | **-$1,108** |
| C. The BYU stage in January passes, the Zaber goes back | $34,757-35,056 | $22,755 | **-$1,877 to -$2,176** |
| D. The BYU stage in January fails, the X-LSM150B later | $35,930 | $25,346 | +$1,588 |

D's parts aren't wasted: a stage that fails a January test can be fixed and become B's later upgrade. Every
scenario, with the refund and tax arithmetic, is in [`out/cost.md`](out/cost.md).

## Not done, and open risks

- **FE covers only the arm and hopper.** CalculiX gives their stiffness and the 50 N hit, with bonded joints on a
  rigid seat (lower bounds on the compliance, as in the base FE). The rail plate's curl, the carriage and the
  blocks are hand calculations and beam models.
- **The breakaway seat is a model, and it lets go lower than first drawn.**
  - Statics of its six contacts ([`out/seat_statics.md`](out/seat_statics.md)) put the release along x at 2.5-4.2 N
    at the blade, not the 8-10 N first estimated. More magnet pull barely raises it (3.4-5.8 N at K&J's full rating),
    because the blade's 91.5 mm reach twists an 11 mm seat.
  - That meets the 20 N crash limit, with the return at 40 mm/s (Checks). The risk runs the other way: while
    spreading, the seat holds 1.9 N more at the blade, about 5 times the powder's 0.4 N of drag, and the hopper's
    vibration motor shakes it.
  - Nothing here models whether the seat comes back to the same height after it lets go; T1b measures it. Nothing
    detects a release either: the motor then feels no load, so the CL42T's position-error alarm doesn't trip, and
    the build would go on without a blade until someone sees it. A third inductive sensor that sees a flag on the
    arm whenever the carriage parks at the left would catch it within a stroke; it isn't drawn or priced.
  - It tips forward at 3.3 N pulled down at the blade, from an estimated 46 N of pull at the 0.5 mm gap (K&J rates
    each magnet 54 N on thick steel with no gap). Its contacts add about 3 µm/N at the blade (Hertz).
  - The hopper's vibration motor will open it at every dose (model: 19-36 N turning at 133-183 Hz against
    2.4-3.6 N held at the motor, with the arm's modes in that band). The seat then re-seats every layer, and its
    re-seat scatter joins every stroke's, which the precision budget doesn't count. The chatter also hammers the
    contacts; the pins are now hardened 52100 for that. T1b measures both: the dosing run, and the early bench check
    before and after 3,000 doses (T2 can't: with AlSi10Mg in air the brushed vibrator stays off). If the
    dosing run fails, the fixes are a slower vibrator (if the hopper still doses) or a bolted arm. A hard hit on a
    bolted arm peaks at 39-71 N at 40 mm/s (model, upper bounds), and the CL42T's position-error alarm must then stop
    the push.
  - A sturdier redesign, not drawn: carry the arm on a short slide along x (a mini rail) with a detent that lets go
    along x only, and turn the vibrator so its force turns in y-z. The rail then holds the blade's height through
    the vibration, and a crash slides the arm back without lifting the blade. It changes how the hopper shakes, so
    the dose would need checking again (a base-design question).
  - T1b measures all of it. If the seat slips while spreading, a 14 mm seat radius on a larger foot gives 3.4-5.3 N,
    or 5.3-8.9 N with the magnets at full pull (model): a new foot and mount block, about 2-3 h in the shop.
- **Part numbers clash with PR 562,** which uses MK-40 (its tall well) and MK-41 (its hopper). The base branch's
  rubber-duck asks for one set to be renumbered before either PR merges; this PR's MK-40 to MK-49 aren't renumbered
  yet.
- **The screw kit's journals are unknown** until it arrives. The CAD adapts (`SCREW_EXTRA`), but the drawings of
  MK-40, MK-42b and MK-42d wait for the measurement.
- **The ten new M5 holes in MK-01:** checked against the deck's DXF (`flat/out/dxf/MK-01.dxf` on the base branch).
  - The nearest existing hole is the Zaber's M3 tap at (103.7, 96), 5.4 mm edge to edge from the new one at
    (112, 93).
  - The deck's Ø5.5 back-right corner hole at (114.9, 137.1) sits under the base plate, just as it sits under the
    Zaber. Whatever goes in it must stay flush with the deck.
- **Materials as bought** break the rule in three places (the guide's end caps, the nut's plastics, the PVC
  cordsets). The THK guides have no price or lead time yet.
- **PFPE breakdown on fresh aluminum** (Nye: "Lewis acid sites ... on metal surfaces"). Check the grease's color at
  each powder change.
- **The vibration motor's brushes** (a base-design issue, flagged here).
- **The piston and hopper board** needs the recoater's channel before its JLC order (about Dec 22). Otherwise the
  recoater runs from a bare Pico 2.
- **January's people (route C):** the plan needs one of Jacob, Carl or Gage from Jan 6. Ronnie alone moves the
  decision to about Jan 26.
- **The GT2 pulleys have no in-stock US source yet.**
  - The 30T x 10 mm from VXB takes 5-10 business days to ship.
  - No in-stock 30T x 5 mm was found (DigiKey's is back Jan 22).
  - On route C, confirm both with VXB on Dec 21, or change the belt drive to pulleys McMaster stocks. On route B,
    VXB's lead time and DigiKey's restock both land before the build.
- **Prices still estimated** (`bom.csv` marks each):
  - the O-ring order, the screws, the current sensor;
  - part of the 6061 bar and some shipping;
  - the seal and the stainless braid, from search snippets.
  - The remedies' coupling and brass-fitting prices weren't read either.
- **The vented option** (no purge branch) isn't a design, and the buoyant model says it may fail T3: 3.7-4.4 min to
  1000 ppm against the 3.94 min mark, set by the top cover's lips ([`out/purge_model.md`](out/purge_model.md)). The
  CAD draws the branch, and the remedies count brass fittings for it instead.

## Files

| File | What it is |
|---|---|
| [`requirements.py`](requirements.py), [`requirements.csv`](requirements.csv), [`out/requirements.md`](out/requirements.md) | the requirements, from the recoater and powder studies, ftctl and the loop simulation |
| [`cad/byu_recoater.py`](cad/byu_recoater.py) | the module (CadQuery 2.8): `python byu_recoater.py` writes `cad/step/` |
| [`cad/fit_check.py`](cad/fit_check.py), [`out/fit_check*.md`](out/fit_check.md) | the fit check in FT-1's model (both beds; `sfu1204`; `BYU_SCREW_EXTRA`) |
| [`fe/arm_fe.py`](fe/arm_fe.py), [`out/arm_fe.md`](out/arm_fe.md) | CalculiX on the BYU arm and hopper by the base FE's method: the lift at the blade per newton, and the 50 N hit with the seat jammed (gmsh and ccx; about 2 min a bed) |
| [`fe/seat_statics.py`](fe/seat_statics.py), [`out/seat_statics.md`](out/seat_statics.md) | the breakaway seat's six contacts: the release along x, the tip and the lift at the blade, without friction and with it; the hopper's vibration motor against the seat (statics, and the arm as a rigid body on the contacts' Hertz stiffness); the pins' contact pressure (numpy and scipy) |
| [`cad/drawings.py`](cad/drawings.py), [`cad/drawings/`](cad/drawings/README.md) | the made parts: DXF profiles, STEP solids, an index |
| [`cad/render.py`](cad/render.py), `out/render_*.png`, `out/drawings_*.png` | renders and drawing sheets |
| [`argon-review.md`](argon-review.md), [`review_calcs.py`](review_calcs.py), [`purge_model.py`](purge_model.py) | the dry-argon and powder review and its arithmetic |
| [`bom.csv`](bom.csv), [`cost.py`](cost.py), [`out/cost.md`](out/cost.md), [`reads/`](reads/) | the BOM with live prices, the cap scenarios, the reads behind them |
| [`schedule.md`](schedule.md) | the build and test dates, shop hours, who |
| [`tests/`](tests/README.md) | the January test checklist, the Pico stroke program, the Zaber script and the analysis |
