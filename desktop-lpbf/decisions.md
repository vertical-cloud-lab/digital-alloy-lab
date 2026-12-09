# Decisions for Sterling, in one list (2026-12-05; decided 2026-12-09)

For [PR #266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266) (issue #260). Sterling asked for every open
decision in one place: round 6's seven, the README's four, new or used laser, and which machine is built first. Those are items
1–13. Items 14–22 are decisions that came with the PRs folded in on 2026-12-05, or that the fold surfaced; item 23 came from
the drawings run of 2026-12-06. Each item gives the choice, what waits on it, and the pick. Nothing here has been built, quoted
by a shop, or reviewed by BYU's Laser Safety Officer, EHS or export-control office.

**On 2026-12-09 Sterling answered the list:** items 1, 2, 4, 7, 8, 12, 13, 15, 16, 21 and 22 as suggested; item 14 confirmed;
item 17 changed (a robot, not a person); item 18 at 20–63 µm, with a question about qualification; item 19 done; and the cam
brackets (item 23) as the drawings run proposed. **Four stay open: 3, 5, 6 and 20.** Items 9, 10 and 11 and the design half of
16 were decided earlier (2026-12-05 and 06). [Decided on 2026-12-09](#decided-on-2026-12-09) says what each decision unblocks
and what was drawn for it.

**BOM total: $88,034 – $178,090** (68 lines, [`bom.csv`](bom.csv); the low end takes the cheapest listed option on every line and
the high end the premium one; T5 and P3 are options at qty 0, outside it). At the design's spec it is $125.3k all new, $81.7k–87.4k with the
laser chain and the other large items bought used, and $78.5k–84.1k with cheaper same-spec catalog parts as well
([`cost-scenarios.md`](cost-scenarios.md), on listings re-read on 2026-12-05). The 2026-12-09 changes took $222 off the low end and added $230 at
the high end (it was $88,256 – $177,860); [What the 2026-12-09 changes moved](#what-the-2026-12-09-changes-moved) says where.

| # | Decision | Waits on it | Decision, or pick if open |
|---|---|---|---|
| 1 | Which machine is built first: the fast track (PR 294) or this one | every order and the shop's time | **decided 2026-12-09:** the fast track's FT-1, with the used laser chain |
| 2 | New or used laser | the schedule (12–15 weeks new, about 1 week used) and about $20k | **decided 2026-12-09:** used, tested inside its return window; IPG's quote kept open. The purchase still waits on item 3 |
| 3 | Is a PRC laser acceptable on the funds? And a used one? | items 1 and 2 | **open.** A question to the funding office is drafted ([`drafts/`](drafts/funding-office-prc-laser.md)); not sent |
| 4 | Which plate size do the coupons need: Ø25, Ø50 or Ø75? | which build module is machined first, and whether tensile bars are in scope at all | **decided 2026-12-09:** Ø50 first; the tensile specimen to be settled with whoever tests |
| 5 | Who are the LSO and EHS contacts? | the laser registration, the dust hazard analysis, every purchase of a laser | **open:** Sterling names them; the day-0 requests are drafted in PR 294 |
| 6 | Which week is go/no-go? | whether to finish a build or buy a commercial unit | **open:** with item 1 decided, the natural point is FT-1's first coupons |
| 7 | The layer camera's light outside the chamber, behind a new back-wall window | a port in the frame, so before the frame is machined | **decided 2026-12-09: yes.** Drawn in the default model; the LED bar is out of the chamber |
| 8 | The upper inlet slot: its own feed, and a larger blower | the blower's order (G4) and the back wall's drawing | **decided 2026-12-09: yes:** keep the slot with its own feed, and size the blower for 240 L/min. Drawn |
| 9 | How the overflow drains the slot's back end | the parts under the slot | **decided 2026-12-06:** no funnel; a bin the length of the slot, sealed to the floor's underside, drawn ([`powder-recovery.md`](powder-recovery.md) §3) |
| 10 | The overflow's clamp, which the robot could not open | whether the robot can empty the overflow alone | **decided 2026-12-06:** two cam shafts with a crank each in place of the toggle clamp, drawn; the robot's bin job passes |
| 11 | The door: keep the fixed, shimmed hinge, or redesign the latches | the door and frame drawings | **decided 2026-12-05:** keep the hinge; the door gets balance springs and a friction pack, drawn |
| 12 | A gland plate with no screw in front of the rod end | the gland plates' drawings | **decided 2026-12-09:** accepted |
| 13 | S25's handle: fit it before the rod, or change it | S25's assembly order | **decided 2026-12-09:** fit it before the rod (operation A1 on S25) |
| 14 | Monitoring stays open-loop | what the control software may ever do; whether the machine is export-controlled | **confirmed 2026-12-09.** The question to BYU's export-control office is drafted ([`drafts/`](drafts/export-control-coaxial-sensors.md)), not sent; it goes before the coaxial sensors are ordered |
| 15 | Line L4 now buys a shutter and a beam dump | $1,500 at the low end | **decided 2026-12-09:** keep both |
| 16 | Cut the monitoring ports when the frame is machined, and buy steps 0–6 | two ports in the frame and one in the lid; $9,881–13,365 | **decided 2026-12-09:** cut the ports; buy steps 0–6 in order; T5 stays out. The ports with their windows, the purge and the lid port's blank are in the default model (the purge tube and the side camera's feedthrough decided 2026-12-05) |
| 17 | Who moves powder from the atomizer's pot to a reservoir, and where | the first build with our own powder | **decided 2026-12-09: a robot, not a person.** Redesigned in [`modules.md`](modules.md) §3.1; the hand procedure stays only as the fallback |
| 18 | The LPBF sieve cut: 15–63 µm (this folder) or 20–63 µm (PR 175) | the sieve order and every spreading number | **decided 2026-12-09: 20–63 µm.** The qualification question is answered in [`powder-spec.md`](powder-spec.md); the spreading numbers are re-run |
| 19 | Merge PR 331 (the collection cup) and close PR 302 | the cup's parts order | **done:** PR 331 merged into `main` (`e633e9f`); PR 302 closed |
| 20 | The fast track's own ten decisions | PR 294 | **open:** answer them there |
| 21 | Narration for build animation v5 | the next video run | **decided 2026-12-09:** add it. The script is in [`build-sequence.md`](build-sequence.md#narration-script); a later run records it with the re-rendered video |
| 22 | The README's older questions: the CubXL's scope, and which engraver | nothing, unless the engraver route comes back | **decided 2026-12-09:** drop the engraver; leave the CubXL until item 17 is defined |
| 23 | The bin's cam brackets: their Ø8 × 33 mm counterbores break through the back pair's legs (drawings run, 2026-12-06) | the brackets' drawing and machining | **decided 2026-12-09:** plain Ø4.5 holes, the screw head on the foot. Drawn |

## Decided on 2026-12-09

Sterling's answers, with what each unblocks. "Drawn" means the default model (`cad/lpbf_low.py`, no environment flags) has it
since this run; [§ What the 2026-12-09 changes moved](#what-the-2026-12-09-changes-moved) has the re-runs.

| # | Decision | What it unblocks | Still needed |
|---|---|---|---|
| 1 | FT-1 (PR 294) is built first, with the used laser chain | PR 294's orders and its shop hours come first; README §5's phases 0 and 1 become FT-0 and FT-1, and the engraver route drops out (item 22). This machine's long-lead work keeps moving: its plates and sheet parts can go out to vendors meanwhile ([`outsourcing.md`](outsourcing.md)) | the go/no-go week (item 6) |
| 2 | A used laser, tested inside its return window; IPG's quote kept open | the returnable YLR-400-SM listing ([`cost-scenarios.md`](cost-scenarios.md) §1) and its acceptance test: fire into a dump at 10–100 % on a power meter, read the status registers, inspect the fiber end, and ask IPG about back-reflection protection and stand-alone use, all inside 30 days. If it fails, return it and order from IPG | item 3 first: whether used equipment is allowed on the funds |
| 4 | Ø50 first | the M50 module's parts first (cylinder, honed Ø50.8 bore, rod, heater stack) and its honing quote; the M reservoir; S25 and L75 later | which tensile specimen (if any), settled with whoever tests, before the module is machined |
| 7 | The layer light outside, behind the back-wall (BW) window | the BW port in the frame's 4th-axis setup; the LED bar and its feedthrough come out of the chamber, so BOM E5's FA11643 feedthrough and M6's bar are not bought. **Drawn** | the light's own choice (below, in the changes section) |
| 8 | The upper slot kept, with its own feed; the blower sized for 240 L/min | the blower's order (G4: 240 L/min at about 2.5–4 kPa, gas-tight; still no catalog part found); the upper slot through the back wall at z 110–114 and its plenum, in the frame's 4th-axis setup. **Drawn**: the slot (frame operation FR-14), its 316L plenum on four M4 screws and two dowels, a 1/2 in. riser from the inlet plenum's top at x −24 and a throttling valve with face-seal ends between the riser's two stubs, so it goes in sideways | a blower quote; a CFD re-run at z 110–114 (the CFD ran 114–118) |
| 12 | The gland plate with no screw in front of the rod end, accepted | the gland plates' drawings as they are | check the squeeze on the first module with a feeler gauge |
| 13 | S25's handle fitted before the rod | S25's assembly order (operation A1). **Changed in `operations.py`** | – |
| 14 | Monitoring stays open-loop, confirmed | the rule for the control software (README §3.8); the question to the export-control office ([`drafts/export-control-coaxial-sensors.md`](drafts/export-control-coaxial-sensors.md)) | send it before the coaxial sensors (T2, T4 steps 5–6) are ordered |
| 15 | L4 buys both the shutter and the beam dump | L4 at $2,008–2,508 as it stands | a quote for a ≥ 500 W shutter (no catalog part found) |
| 16 | Cut the ports with the frame; buy steps 0–6 in order; T5 stays out | the LW and BW ports in the frame's 4th-axis setup and the LP bore in the lid, and step 0's parts with the frame. **Drawn** in the default model: the ports, their windows and clamps, the LW purge tube and its lever, and a blank on the LP port | the purge fitting's part (an envelope today); steps 1–6 as each one's question comes up |
| 17 | A robot moves the powder, not a person | the station in [`modules.md`](modules.md) §3.1, which replaces the twelve hand steps: an argon glovebox with a UR3e inside and a robot-operated heated antechamber, and the MiR250 with its UR12e outside, which carries the reservoirs and bins to and from the printer (those two jobs are the printer's, and pass). P2 stays as the hand fallback; the station is a new line, P3, at about $100,000–200,000 (an option, outside the printer's total) | its five checks (§3.1: the antechamber, EHS, drying, the yield per build, the arm in argon); the station's CAD cell and its robot jobs, which are not drawn yet |
| 18 | The sieve cut is 20–63 µm | the sieve stack (PR 175's, which cuts 20–63 µm); the spreading numbers re-run on it; a powder specification ([`powder-spec.md`](powder-spec.md)) | a measured PSD of our own powder |
| 19 | Done: PR 331 merged into `main` (`e633e9f`), PR 302 closed | the collection cup's parts order (the atomizer's) | – |
| 21 | Narration for the build animation | the script ([`build-sequence.md`](build-sequence.md#narration-script)); a later run records the voice and renders the video once, on this run's model | a voice and the render |
| 22 | The engraver dropped; the CubXL left until item 17 is defined | README §7's engraver question is closed | the CubXL question, now that item 17 is a robot's job |
| 23 | The bin's cam brackets: plain Ø4.5 holes, the screw head on the foot | the brackets' drawing and machining. **Drawn** | – |

**Still open: 3** (a PRC laser, and a used one, on the funds: the question to the funding office is drafted in
[`drafts/funding-office-prc-laser.md`](drafts/funding-office-prc-laser.md), not sent), **5** (who the LSO and EHS contacts are),
**6** (the go/no-go week) and **20** (the fast track's ten, in PR 294).

### What the 2026-12-09 changes moved

The model changes for items 7, 8, 13, 16 and 23 are being drawn and re-checked in the run that recorded these
decisions; this section is filled in when the re-runs finish.

## 1. Which machine is built first

**The choice.** [PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294) designs a second, smaller machine
(README [§5b](README.md#5b-the-fast-track-pr-294-is-a-second-machine)). The two compete for the same shop hours and the same
safety reviews.

| | Fast track, FT-1 (PR 294) | This machine (PR 266) |
|---|---|---|
| What it is | a purge box: used IPG 400 W laser, used hurrySCAN 25, RTC4, f = 254 mm lens, two stock stages, one Ø40 mm heated plate | three build modules on a VLM tray, pumped and purged, robot-served, with the monitoring ports |
| Cost | $30.6k–49.8k with its monitoring set | $88.0k–178.1k all new across the BOM's range; at spec, $125.3k all new and $81.7k–87.4k with used majors ([`cost-scenarios.md`](cost-scenarios.md)) |
| First result | first coupons 3.5 to 11 weeks after the orders, set by how the shop is staffed | assembled at 10–11.5 weeks with the laser chain used and the parts split between BYU's shop and vendors; 13–16 weeks with a new laser; commissioning follows |
| Shop hours | 81–166 | 331 |
| Oxygen | 100–1,000 ppm (flow purge, no vacuum) | about 1–2 ppm in theory, a few to tens of ppm at the sensor |
| What it leaves open | builds taller than 15 mm, plates other than Ø40, vacuum, the robot | nothing in scope, but nothing is learned on powder until it is assembled |

**What I would pick: FT-1 first, and keep this machine's long-lead work moving.** What FT-1 buys is either on this machine's BOM
(the laser chain, heater control, O₂ analyzer, safety parts, monitoring set) or becomes its phase 0 spreading rig. FT-1 on real
powder answers questions this design still carries: whether a moving hopper feeds our aluminium powders, the dose factor, the
plate's temperature under dense scanning and which spot size works. The cost of choosing it is shop time: 81–166 h that this
machine's 331 h then wait behind, unless this machine's plates and sheet parts go out to vendors meanwhile
([`outsourcing.md`](outsourcing.md)). Money points the same way: the kickoff conversation put the budget at about $50,000
([issue 277](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7123432962)), which FT-1 fits and
this machine does not, even with used parts.

**It changes the README's plan.** README §5 still describes the 2026-11-17 plan: a spreading rig, then a MOPA engraver, then a
go/no-go. If FT-1 is first, FT-0 and FT-1 replace phases 0 and 1, and the engraver drops out (item 22).

## 2. New or used laser

**The choice.** IPG quoted a new YLR-500-U3-SM-AC at about $23k, 10–12 weeks after the order
([`quotes/`](quotes/ipg-ylr-500-u3-sm-ac.md)); with BYU's purchase order and freight it arrives at 12–15 weeks. Used single-mode
IPG lasers of 400–500 W are listed in the US for a tenth of that, some with 30-day returns, and ship in about a week. The one to
try first, a YLR-400-SM-EOS at $2,099.99 or best offer with 30-day returns, was still listed at the same price on 2026-12-05,
16 days after it was first read. [`cost-scenarios.md`](cost-scenarios.md) §1 has the listings, the picks and two things to settle
before buying the rest of the used chain (the lens's focal length, and the scan card's interface);
[`sourcing/`](sourcing/README.md) has the rest.

**What a used laser risks** (none of the listings states any of these): back-reflection protection, which matters on aluminium;
hours; whether an EOS-variant unit runs stand-alone on the standard interface; and no vendor support. A 400 W unit is also below
the design's 500 W: enough for the process window in [`optics.md`](optics.md) (about 320 W on a 96 µm spot), and short of the
keyhole boundary that PR 249's models put near 390 W at that spot ([`monitoring/melt-pool.md`](monitoring/melt-pool.md) §2.2).

**What I would pick: buy the returnable used laser, and test it inside the return window.** Give IPG the serial number and ask
about back-reflection protection and stand-alone use before the window closes. Fire it into a dump at 10–100 % with a power
meter, read the status registers, and check the fibre end. If it fails, return it and place the IPG order. Both machines in item
1 use this laser, so the purchase doesn't wait on that decision. It does wait on item 3.

## 3–6. The README's four ([§7](README.md#7-open-questions-for-the-lab))

3. **Is a PRC fibre laser acceptable on the intended funds, and is a used one?** The BOM's low end ($3,300) is a Raycus or MAX
   unit, unconfirmed as single-mode. A used US-listed IPG costs less than that and meets the spec, so the PRC question matters
   only if used is not allowed either. This is a question for the funding office, and it gates item 2.
4. **Which plate size do the coupons need?** The model takes Ø25, Ø50 and Ø75 modules in one floor port
   ([`modules.md`](modules.md) §2). Each module is its own cylinder, rod, heater stack and honing job, so the first one sets the
   first build. My pick is Ø50: it is the model's default, a 15 mm build uses about 80 g, and the M reservoir matches it. Ø25
   saves powder (about 18 g) at the cost of the smallest coupons; Ø75 needs the L reservoir and about 2.3 times the powder.
   - **Tensile bars decide more than the diameter does.** The piston's stroke is about 40 mm and the largest plate is Ø75, so a
     100 mm sub-size ASTM E8 flat bar fits none of the three. The kickoff conversation said the same of any small plate: no
     "tensile tests in an accepted form" ([issue 277](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7123432962)).
     Density cubes, hardness and miniature bars are what these plates give. Whether a small round specimen machined from a blank
     laid across a Ø50 or Ø75 plate is acceptable is a question for whoever does the testing, and it should be asked before a
     module is machined.
5. **Who are the LSO and EHS contacts?** Needed for the laser registration and the NFPA 484 dust hazard analysis, and before
   any laser is bought. PR 294's `day0/` folder has the requests drafted; they need a BYU account and a person to send them.
   The export-control office is a third contact (item 14).
6. **Which week is go/no-go, and are README §5's criteria the right ones?** The criteria were written for the engraver route.
   If FT-1 is first (item 1), the natural point is FT-1's first coupons: continuous tracks and dense cubes there are the
   evidence for finishing this machine, and their absence is the case for a commercial unit.

## 7–13. Round 6's seven ([`followup-checks.md`](followup-checks.md) §0, "Still not done")

Each blocks a drawing or an order.

7. **The layer camera's light outside the chamber, behind a new window low in the back wall** ([`optics.md`](optics.md) §9.2).
   Nothing electrical, hot or outgassing then sits in the argon. It adds a port to the frame's back wall. PR 281 has since drawn
   it (the model with `monitoring=True`), programmed it and priced it in line T4, and the BOM now assumes it: M6 no longer buys
   the second light, and E5's LED-bar feedthrough ($0–1,571 with the other options) is not needed. The default model still draws
   the LED bar inside. **Pick: yes.** After a yes, the back-wall window becomes part of the default model and the inside bar and
   its feedthrough come out.
8. **The upper inlet slot needs its own feed and a larger blower** ([`gas-flow.md`](gas-flow.md) §0). Without the slot, 9–16 %
   of the rising condensate enters the cover slide's recess, against 0.2–0.5 % with it. It needs a branch off the blower with a
   needle valve and a plenum, and a blower of 180–250 L/min at 2.5–4 kPa (G4). Not drawn. **Pick: yes**, because the cover
   slide is the part that fouls first.
9. **How the funnel drains the slot's back end** ([`hot-swap.md`](hot-swap.md)). With its outlet at the slot's front end the
   pocket slopes 13°, and fine aluminium powder needs 55–60°. The options are a vibrator, an argon pulse, or a bin the length of
   the slot. **Pick: decide it in the next run**, which compares brush-based powder recovery and redraws the overflow; a brush
   that sweeps the slot may make this moot. Until then the funnel block is not machined.
   **Decided on 2026-12-06 (Sterling: decide the overflow with the brush; `hot-swap.md` lists a slot-length bin as an option
   "before the funnel block is machined").** [`powder-recovery.md`](powder-recovery.md) §3 compares the funnel as drawn, a
   vibrator on it, an argon pulse and a bin. **Picked and drawn: a bin the length of the slot, and no funnel.** The funnel's
   pocket holds back about 17 g of each alloy (14–18 g for a repose angle of 30–45°,
   [`overflow_bin.md`](analysis/out/mech/overflow_bin.md)); a vibrator or a pulse moves that powder without removing the surface
   it sits on, and the bin has no fixed surface below the floor plate.
   - **Drawn** (`cad/lpbf_low.py`, `BIN`): the slot is 20 × 144 mm (y −66 to 78; it was 20 × 104). A 316L bin with a 27 × 148 mm
     mouth, 52 mm deep over the right-hand zero-point module and 85 mm deep in front of it, holds 260 cm³ (221 usable; the jar
     held 104). A 2-047 FKM face O-ring in the bin's own flange seals it to the floor's underside. The funnel block, its KF-40
     port, the jar and the toggle clamp are gone.
   - **What it gives:** the bin fills after 136 mm of build on M50, 61 mm on L75 and 545 mm on S25 at a dose factor of 1.8 (the
     jar: 64, 29 and 257 mm). The fixed surface the overflow passes is the slot's own walls, 66 cm², against 105 cm² and a
     pocket with the funnel; what the next alloy can pick up from it is estimated at 2–98 mg, against 53–535 mg from the
     pocket and 3–158 mg from the funnel's walls ([`recovery.md`](analysis/out/powder/recovery.md); estimates, not measured).
     One bin per alloy, like the reservoirs.
   - **With it, the recovery itself:** a brush cartridge on the recoater, one per alloy, in the blade cartridge's pocket
     (`LPBF_BRUSH=1`). Of the four ways compared it leaves the least for the next alloy, and it is the only one that sweeps the
     strip under the dose chute ([`powder-recovery.md`](powder-recovery.md) §2).
   - **Checked:** exact interference is 0 in six states and twelve sweeps in all eight runs: M50, S25 and L75, each with and without the
     monitoring hardware, and M50 with the brush cartridge, with and without it. The build module passes 2.7 mm from the bin's
     cam brackets and 9 mm from its grip block on its way out. The tray carries 290.4 kg (291.1). Item 10 has the hand and
     robot checks.
   - **What it costs:** a full bin is 85 mm deep at its front end, the deepest powder bed in the vacuum, so the soft-pump
     start goes back from 16 s to 24 s and three purge cycles take about 12 minutes instead of 11
     ([`seals.md`](seals.md) §6). The chamber's vacuum FEA, re-run with the bin's 502 N on its land round the 144 mm slot, still
     passes: 54.1 MPa open-top (yield safety factor 5.1, as with the funnel) and 30.3 MPa with the lid (9.1, was 10.0), the floor
     joint closed ([`powder-recovery.md`](powder-recovery.md) §7).
   - **Still open:** a leak check of the cam-clamped face seal on the bench; a cap for the bin on its way to the glovebox (in
     line P2); the bristle material; and how the bed's own unfused powder leaves (with the module, or raised in
     steps and brushed into the bin: [`powder-recovery.md`](powder-recovery.md) §6), which is ten times what is on the floor.
10. **The jar's toggle clamp.** The robot removes the jar but can't open its clamp. A lever the gripper can push, or a powered
    clamp, makes the jar fully robot-tended. **Pick: with item 9**, because the overflow is redrawn there.
    **Decided on 2026-12-06, with item 9. Picked and drawn: two cam shafts under the bin, a crank on each.** The bin's two
    Nitronic 60 rails stand on four eccentric lobes (Ø10, 1.5 mm off center) on two Ø5 17-4 PH shafts; half a turn of each
    shaft lifts the bin 3 mm onto its O-ring, and released the rails lie on the lobes' low sides and the bin slides out to the
    front over them. Nothing is taken off and put down, which is what the toggle clamp needed.
    - **Drawn:** the shafts in C-shaped bores of four 6061 brackets under the floor and of a 6 mm plate on the front-right leg's
      front face; E-style retaining rings as the bin's stop; on each shaft's front end a crank (15 mm arm) with a revolving
      acetal grip, which the gripper carries round a half circle without turning its wrist; a grip block under the chamber's
      front edge.
    - **Sized by hand** ([`overflow_bin.md`](analysis/out/mech/overflow_bin.md)): the seal needs 332–889 N (539 nominal), which
      is 0.15–1.05 N·m per shaft (0.44) and 10–70 N at a crank's grip (29); the lobes' line contact on the rails is 270–437 MPa
      (hence Nitronic 60); the cranks' side load leaves the shafts' front ends at a safety factor of 2.6 or more.
    - **Checked:** the robot's bin job passes on M50, S25 and L75, with and without the monitoring hardware, with 70 N applied at
      each crank's grip: 626 frames, none in collision, 34.9 s, the sliding bin 1.0 mm from its brackets, the elbow at 50.5 % of
      its torque limit ([`robot-ops.md`](robot-ops.md)). The module swap still passes on all three beside it (0.5 mm, as before).
      By hand the steps pass on M50, S25 and L75 (U4.7–U4.12, and A2.12–A2.20 for the assembly;
      [`operations.md`](operations.md)). In 140 combined states (a crank part-way round with the door open, the left crank with the
      right one released, the released bin with the door at eight angles, the module on its way out) every overlap is a designed
      contact (`analysis/mech/bin_states.py`, [`bin_states-M50.md`](analysis/out/mech/bin_states-M50.md)).
      The first two drawings did not pass: the robot could not turn L-handles on the shafts' axes, and a wider grip block
      clipped the build module ([`powder-recovery.md`](powder-recovery.md) §3 has the table).
    - **What it asks of the cell:** the chamber door is shut for the bin's steps (fully open it lies over the cranks; the door
      stays wherever it is left, so the job shuts it first); the right crank is released first and clamped last; the cart stands
      left of the opening for this job.
    - **Still open:** nothing but friction holds the cranks clamped (self-holding within ±30° of top at the lowest friction
      assumed, ±90° nominal), so a detent is worth drawing; the bin's sensor sees the rail clamped and released alike, so it
      cannot tell the two apart; the left grip moves up to 1 mm under 70 N; and the bin sensor's nuts can't be reached with
      everything in place (M10.4), as the jar sensor's could not.
11. **The door: keep the fixed, shimmed hinge, or redesign the latches to pull inside the bearing** ([`seals.md`](seals.md)).
    With the hinge holding the bottom edge and the latches at about 0.75 kN, the squeeze is 23.6–25.8 % (17.3 % at the worst
    tolerance). **Pick: keep the hinge.** It works in the model; the cost is shimming the knuckles at assembly.
    **New on 2026-12-05, from the MuJoCo re-run:** gravity no longer holds the unlatched door shut (it did up to 11° on
    2026-11-21, when the door was 1.46 kg). Released from closed, the door, now 2.30 kg with what it carries, reaches 1.89 m/s
    at its free edge. Nothing here says what holds it once the latches release: show that the door's rotary actuator does, powered and
    unpowered, or add the damper [`low-profile.md`](low-profile.md) §4.2 asks for. That is the next run's work.
    **Decided on 2026-12-05 (Sterling: the door must never swing free, latched or not, powered or not; compare at least three
    ways, pick one and draw it).** The rotary actuator can't hold it (it is pneumatic), and a damper only slows a falling door.
    [`analysis/door/door_hold.py`](analysis/door/door_hold.py) compares six ways ([`door_hold.md`](analysis/out/door/door_hold.md)
    §2): a power-off brake on the drive, a catch at shut with the one-way damper, springs alone, springs with friction, taking
    mass off, and a self-locking drive. **Picked and drawn: a torsion spring at each end of the hinge axis and a friction pack.**
    It is the only one that holds at every angle in every state without anything being switched: the brake must be released
    whenever the door moves, the worm drive takes hand operation away, a catch holds only at shut, and springs alone or less
    mass leave the door moving by itself.
    - **Drawn** (`cad/lpbf_low.py` §8, `DOOR_BALANCE`; `cad/automation.py`): 6061 cranks screwed and doweled to the door's end
      faces; two springs (302 SS wire Ø2.5, mean Ø30, 7.75 turns, axial ends, 0.478 N·m/rad each, wound 12.3° at shut) on
      arbors, each in a 1 mm cover tube; at the right end a 303 shaft through a 6061 housing flanged onto the chamber's right
      side face, with a slip-clutch facing on each face, two disc springs and a lock nut, set to 1.1 N·m at assembly; at the left
      the spring's seat on the door drive, whose shaft now keys into the left crank.
    - **What it gives:** the door, now 2.51 kg, is balanced to ±0.24 N·m over 0–95° and held by 0.95–1.25 N·m of friction: 4×
      margin, 1.15× with one spring broken. Let go at every 5° in MuJoCo it moves at most 0.1° (0.34° with a spring broken; with
      both broken, friction alone holds it to 33°). The one fault it doesn't ride through is the friction pack losing its preload
      entirely: the springs alone then let the door swing at up to 0.66 m/s at its edge, a third of the fold's 2.0 m/s. Its nut
      is a lock nut with a tab washer, its disc springs take up the facings' wear, and the force to start the door is checked at
      each service. The springs are at 622 MPa at 95°, a safety factor of 1.6 static and 1.3 in
      fatigue at 10⁶ cycles. The drive, now supplied at 0.6 MPa (2.2 N·m against at most 1.5 N·m needed), opens or closes the door
      in 2 s, and stops it where it is if the air is lost. A person or the robot moves it with 7–14 N at the handle.
    - **The hinge-or-latches question, settled with it:** keep the fixed, shimmed hinge, since the springs and friction pack sit on
      its axis. The latches stay as drawn; they now only squeeze the seal (23.6–25.8 %, unchanged: [`seals.md`](seals.md)).
    - **Checked:** the door's FEA (9.9 MPa, SF 28) and the door-seal FEA (the squeeze as before); exact interference on M50 (0 in
      every state and sweep); the robot's door jobs (the door stays where the robot lets go at 20°; the drive does the rest, since
      the arm can't pull the door further by its handle from any of its positions); every M50 hand operation, with and without the
      monitoring hardware (the fold's results in every step, plus the balance's own assembly step, A2.57). Pinch: the drive closing
      on a finger stalls at 11 N at the free edge and 48 N in the hinge-side gap, so it closes only with nobody at the door (the
      guard door's interlock, or the robot's cell); the coils are covered. **On the merged model** (with item 16): the full MuJoCo
      check lets the door go at every 5° and it moves at most 0.09° (with nothing holding it, 1.93 m/s at its free edge), and its
      sweep meets only the balance's own housing and facings round the turning shaft (the convex decomposition fills the bore; the
      exact check is clear); the robot's 22 jobs all pass, with and without the monitoring hardware; S25's and L75's hand operations
      (S1–S3, U1, U2, U4, M3, M8) give the fold's result in every step; exact interference is clear on M50, S25 and L75, with and
      without the monitoring hardware, in the six states and the eight sweeps, and so is the robot features' check
      (`automation_check.py`). The closest new gap is the balance's shaft, 2.5 mm from the overflow jar's grip fin.
    - **Still to do:** the springs and facings are estimates until a spring maker and a supplier quote them (BOM G1, +$80–200);
      set the friction at assembly and check it at each service (6.6–13.7 N to start the door at its handle).
12. **A gland plate with no screw in front of the rod end** ([`assembly.md`](assembly.md)). The six M4 sit on an arc behind the
    rod end so a torque screwdriver reaches them. They give an estimated 11–16 kN of preload against at most 0.3 kN from the
    O-ring, and vacuum closes the joint. **Pick: accept it**, and check the squeeze on the first module with a feeler gauge.
13. **S25's handle.** Its two screws sit over the rod-end block, so operation A1.22 fails on S25 only. Fit the handle before
    the rod goes through the gland plate, or move the handle's screws. **Pick: fit it first.** It costs nothing and S25's rod set
    screws point sideways, so the handle doesn't block them.

## 14–18. From today's fold

14. **Monitoring stays open-loop** (README [§3.8](README.md#38-in-situ-monitoring-is-open-loop-and-why), issue 305). The
    machine has a laser, inert gas and co-axial sensors. Closed-loop control that changes the laser, the path or the settings
    during a build in response to those sensors is the fourth element of ECCN 2B910, so the design leaves it out. The monitor
    may log, flag, and ask for a hold or a stop, and a person decides what happens next. Learning runs between builds.
    **To confirm:** that this is the rule for the software, and that BYU's export-control office is asked before the coaxial
    sensors are ordered, since the office, not this note, decides what the machine is. One change follows from the rule:
    [`monitoring/sync-and-data.md`](monitoring/sync-and-data.md) no longer lets the supervisor move on to the next layer by itself
    after a stop.
15. **L4 buys both a shutter and a beam dump.** The line priced one or the other ($508–2,000). The optics list and
    [`safety.md`](safety.md) need both: a monitored shutter in the safety chain and a 500 W dump for commissioning. It is now
    $2,008–2,508. **Say so if one was meant**; the shutter alone is a quote item (estimate $1,500–2,000).
16. **The monitoring ports and steps** ([`monitoring.md`](monitoring.md) §9). The frame's walls are cut in one setup, so a
    port costs minutes then and a re-fixture later. PR 281 draws a blanked viewport in the left wall, the back-wall light
    window (item 7) and a second lid port. Line T4 buys steps 0–6 ($9,881–13,365: ports, clock and recorder, the tuned layer
    camera, acoustic emission, the two-colour coaxial channel and the coaxial camera). Line T5 holds steps 7–8 ($11,736–19,694:
    the side high-speed camera and the cooling channel) at quantity 0. **Pick: cut all the ports with the frame, buy step 0 with
    the frame and steps 1–6 in order as each one's question comes up; leave T5 out.**
    **New on 2026-12-05, from the hand and robot operations run with the monitoring hardware on** (the first time anyone ran
    them; [`analysis/out/audit/fold-2026-12-05/`](analysis/out/audit/fold-2026-12-05/README.md) §3a):
    - **Step 0's left-wall purge tube pins the left liner.** The 1/8 in. tube comes in through the wall's Ø4 passage and a Ø5
      hole in the liner, then bends down inside the liner to blow across the cover slide. With it fitted, the liner can't move
      the 4 mm in off the wall that starts its way out, by hand (M3.6) or by the robot, so it can't come out for an alloy change.
      Bent, the tube can't be drawn back out through its Ø4 passage either. One of these has to change before the port is cut:
      the liner's hole (slotted to the liner's edge), the tube (straight, withdrawn from outside), or where the nozzle is held.
      Not drawn: that is the next run's work.
    - **With T5's side camera fitted, its hood blocks the recoater shaft's feedthrough** on its way off the left wall (M8.4).
      Taking the camera and hood off first isn't in the operation list. This matters only if T5 is bought.
    **Decided on 2026-12-05 (Sterling: a straight tube withdrawn from outside, sealed at the wall with a positive stop; the
    shaft must come out with the side camera fitted, preferably with no added step). The ports and steps 0–6 stay open.**
    - **The purge tube, drawn** (`cad/monitoring_parts.py`, `PURGE`, in `_lw`): a straight 1/8 in. 316 tube along the wall's
      normal, through a bored-through SAE-4 fitting with an O-ring sliding seal, the wall's Ø4 passage and the liner's Ø5 hole.
      Its open end blows into the plenum of a 0.5 mm sheet channel spot-welded onto the slide's clip, which ends in a 1.5 × 23 mm
      slot 1 mm above the opening, blowing down across the slide. Outside, the tube bends up to the needle valve, which rides on
      it. **The stop:** a sleeve on the riser runs in the slotted fork of a bracket clamped on the fitting's hex; the slot's closed
      end sets the depth and its sides keep the riser upright, so the tube goes back to the same depth and aim each time. The valve
      sits in a 58 mm gap the forearm can't reach, so a lever turning on a pin in the same bracket carries a knob out in front of
      the chamber's left side, and its forked tip draws the sleeve (the pull, below). The slide's clip now stops 0.5 mm above the liner's bottom edge (it hung 2 mm below it and met the open door).
    - **The purge still does its job there** ([`purge_jet.md`](analysis/out/monitoring/purge/purge_jet.md), a plane-jet
      estimate): the channel's 1.5 × 23 mm slot is within a millimetre of the one plume.md's CFD modelled, and its sheet at the slide matches that slot's within
      about 10 % (0.31 against 0.33 m/s and 42 against 44 % of its own gas at 1 L/min; 1.22 against 1.32 m/s at 3 L/min), so
      the CFD's 13–45× cut in condensate carries over. The bent tube's tip covered about half the opening. **Against
      gas-flow.md:** the aim is the same (down across the slide), and the CFD that ran this slot inside gas-flow.md's
      recommended layout found the flow over the plate unchanged within 0.5 % with the purge on; it is 0.4–1.25 % of the
      chamber's 240 L/min, and its exit momentum is 1/42 of the bent tube's.
    - **The pull: a lever, since 2026-12-06** ([`purge_pull.md`](analysis/out/monitoring/mech/purge_pull.md)). As first drawn,
      a Ø6 rod brazed to the valve carried the knob 113–133 mm in front of the tube's axis and 52 mm above it, so the 1/8 in. tube
      would have yielded at a 4.1–4.7 N pull, while its O-ring seal needs 1.7–10.8 N to keep sliding and 5–32 N to break free
      after standing (Parker's friction method); pulled that far off its 38 mm guide, even a stiff tube would jam. The hand check
      had passed it, because it checks paths, not forces. Now the knob is on a 3 mm 316 lever turning on a Ø4 pin in a plate on
      the stop bracket: 31 mm from the pin to a fork that bears on the key sleeve (now 20 mm long, just above the bend) 12 mm above
      the tube's axis, and 90 mm to the knob. At the seal's highest break-out the knob takes 11 N and moves 29 mm, the tube is at
      a safety factor of 1.5, and the guide doesn't jam even dry. Swept through its 18° with the tube, the lever touches nothing:
      0.05 mm on the sleeve and 0.1 mm on its pin by design, 7.6 mm from the side camera's hood; with the tube out its knob is
      3.9 mm from the door's left draw-latch actuator, at any door angle (M3 has the door open, so the actuator is away then).
    - **The steps** (`analysis/ops/operations.py`, [`operations.md`](operations.md) "Item 16"; monitoring model only): M3.6, a hand
      on the lever's knob; M3.7, the knob pushed 29 mm to the right, which draws the tube 10 mm out (the tube's end is then 4.9 mm
      inside the wall, clear of the liner's hole); M3.8, the left liner out; and after the liners are back in, M3.12, the knob
      pulled back until the sleeve stops. **A person does them,
      not the robot:** M3 needs a person anyway (the four back liner pieces have no robot tab, and the passivation and cleaning are
      hand work), and it is a minute's work. The robot's `liner_left` starts with the tube pulled out ([`robot-ops.md`](robot-ops.md)).
    - **The side camera's hood: no change, and no added step.** No reshaped hood clears the documented way: with the hood gone,
      the camera body itself stops the feedthrough 6 mm later, and the hood's duct stops the way up. The feedthrough has another
      way off: 45 mm out sideways as before, down 106 mm behind the camera, then out the front under the camera's bracket and the
      door drive and over the gas hoses (`FEEDTHROUGH_UNDER_CAMERA`, tried after the documented paths).
    - **Checked on the merged model (with item 11's door):** with the monitoring hardware on, M3 and M8 pass their new and changed
      steps on M50, S25 and L75 (M3.6–M3.8 at 0.06–0.36 mm, M8.4 at 0.3 mm) and give every other step as before; the whole M50
      catalogue gives the fold's result in every other step (101 pass, 1 warn, 23 fail; [`operations.md`](operations.md) "Item 16");
      the robot's 22 jobs all pass, the left liner from x −450 with 1.6 mm closest and 33.6 % elbow; exact interference is clear on
      M50, S25 and L75 in the six states and the eight sweeps, with every sweep's tightest gap as before, and the only new designed
      contact is the key sleeve brazed on the tube's riser
      ([`interference-monitoring-M50-M.md`](analysis/out/monitoring/mech/interference-monitoring-M50-M.md)). **All of it was re-run
      with the lever (2026-12-06) and gives the same:** M3 and M8 on the three modules, the whole M50 catalogue, the robot's 22
      jobs (the lever in none of their closest pairs) and the interference on the three modules, with the lever as a part and no
      new designed contact. Without the monitoring hardware nothing changed.
    - **Still open:** cutting the ports and buying steps 0–6 (this item's pick above). The fitting is an envelope: no catalogue
      part was found that is bored through for 1/8 in. tube with an SAE-4 thread (Swagelok's bored-through SAE connector is for
      1/4 in. tube, Ultra-Torr connectors are NPT, and 1/8 in. SAE connectors are SAE-2, 5/16-24), so pick the fitting before
      the port is cut, and cut the port to suit it. M0-12 and M0-15 are not re-priced. The valve's supply hose has to flex 10 mm,
      and isn't drawn; whether the liner's hole meets the tube each time it goes back is not checked, and neither is the seal's
      friction on a real part (the pull's numbers are Parker's method, for a lubricated ring). **The servo in front of the feedthrough still can't come off (M8.1–M8.3, fix 8 in operations.md), on either
      model.** With T5 fitted it is boxed in: the hood in front, its duct above, the guard to the left, its bracket below and an
      optics bridge post behind; no two-leg way out was found. Whatever fixes the servo for the default model has to work with
      T5's hood too, or take the hood off as a step.
17. **From the atomizer's pot to a reservoir** ([`modules.md`](modules.md) §3.1). Nothing defines it: the container, the gas,
    the sieve, the drying, the funnel, the balance and the lot record. Of what the step needs, the BOM has only the glovebox.
    **Pick: a person in the glovebox for the first builds**, with the step written out and its small parts priced in the next
    run.
    **Written out on 2026-12-06** ([`modules.md`](modules.md) §3.1): twelve steps from the capped pot to the docked reservoir
    and back from the overflow bin, with the gas and the record at each; one kit per alloy (reservoirs, bin, brush cartridge,
    funnel, scoop, pans, jars); the step's mass balance; and the ten questions of 2026-12-05 answered. Its small parts are BOM
    line P2, $510–1,820 for two alloys (estimates, no quotes). **Four checks come before anything is bought:** whether the
    glovebox's airlock passes the capped pot (about 125 × 190 mm), the L reservoir and the bin; EHS on opening fresh aluminum
    fines and on the bin traveling capped but in air; a drying oven that can be backfilled with argon; and the atomizer's
    yield in the sieve cut. The lower cut is item 18 and is not decided here. Sterling's yes or no on "a person, in the
    glovebox, and nowhere else" is what this item still waits for.
18. **The sieve cut.** [PR 175](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/175)'s stack cuts 20–63 µm; the
    spreading, dosing and process notes here assume 15–63 µm (D50 36 µm, assumed, not measured). **Pick: 20–63 µm**, since it
    is the stack the lab is buying, and re-run the spreading numbers on the measured distribution when there is one.

## 19–22. Elsewhere

19. **Merge [PR 331](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/331) and close PR 302.** 331 contains 302
    and redesigns the atomizer's collection cup to a student's measurements of 2026-12-04. It is the atomizer's part, not this
    machine's; item 17 is where the two meet.
20. **The fast track's ten decisions** are in PR 294's README §7 (FT-0 then FT-1 or straight to FT-1V; whether 100–1,000 ppm
    O₂ is acceptable; buying the used chain; staffing the shop; the 208/240 V circuit; monitoring from FT-0; the Ø40 mm plate;
    the gantry's joints; who sends the day-0 requests; and who asks BYU's metal-AM lab about a reduced-volume insert for its
    Concept Laser M2). They stay there. Item 1 here decides whether they matter now.
21. **Narration for build animation v5.** Sterling asked for narration on
    [2026-11-19](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260#issuecomment-7025709787); that run was
    cancelled, and versions 3 to 4 went up with captions and no voice. Is it still wanted? **Pick: add it in v5**, since the
    request was never withdrawn.
22. **The README's older questions.** §7 also asks which engraver to buy and whether the CubXL should fill cartridges. The
    used CW laser costs a third of the engraver and is the real source ([`cost-scenarios.md`](cost-scenarios.md) §3), so the
    engraver question is closed unless item 2 fails. The CubXL question is item 17's "by hand or by robot". §7's plate-preheat
    question is answered: the model's heater rides on the piston ([`modules.md`](modules.md) §1).

## Where each came from

| Items | Source |
|---|---|
| 1, 2 | Sterling's request of 2026-12-05; PR 294; [`cost-scenarios.md`](cost-scenarios.md); [`robot-build/lead-times.md`](robot-build/lead-times.md) |
| 3–6 | README §7, questions 1, 2, 4 and 7 |
| 7–13 | [`followup-checks.md`](followup-checks.md) §0 (round 6, 2026-11-25), "Decisions for Sterling" |
| 14 | issue 305; README §3.8 |
| 15 | this fold's BOM reconciliation ([`analysis/out/audit/bom-reconcile.md`](analysis/out/audit/bom-reconcile.md)) |
| 16 | PR 281 ([`monitoring.md`](monitoring.md)) |
| 17, 18 | this fold ([`modules.md`](modules.md) §3.1) |
| 19–21 | byu-vcl PR 318's integration plan |
| 22 | README §7, questions 3, 5 and 6 |
