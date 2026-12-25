# Decisions for Sterling, in one list (2026-12-05; decided 2026-12-09)

For [PR #266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266) (issue #260). Sterling asked for every open
decision in one place: round 6's seven, the README's four, new or used laser, and which machine is built first. Those are items
1–13. Items 14–22 are decisions that came with the PRs folded in on 2026-12-05, or that the fold surfaced; item 23 came from
the drawings run of 2026-12-06. Each item gives the choice, what waits on it, and the pick. Nothing here has been built, quoted
by a shop, or reviewed by BYU's Laser Safety Officer, EHS or export-control office.

**On 2026-12-09 Sterling answered the list:** items 1, 2, 4, 7, 8, 12, 13, 15, 16, 21 and 22 as suggested; item 14 confirmed;
item 17 changed (a robot, not a person); item 18 at 20–63 µm, with a question about qualification; item 19 done; and the cam
brackets (item 23) as the drawings run proposed. **Later the same day he answered three of the four left open and changed
two** ([The second set, 2026-12-09](#the-second-set-2026-12-09)): item 2 made precise (the used IPG is FT-1's; a new
single-mode laser is budgeted later for this machine), item 3 (used purchases are fine; no PRC-made laser, new or used;
lifted on 2026-12-11, D9), item 5 (EHS has approved the aluminum work; the laser safety office was found on BYU's public pages), item 6 (no go/no-go
point: the lab builds its own machines), and item 14 reversed: the machine is to be able to run closed-loop once its
sensors are in. **Only item 20 stays open.** Items 9, 10 and 11 and the design half of 16 were decided earlier (2026-12-05
and 06). [Decided on 2026-12-09](#decided-on-2026-12-09) says what each decision unblocks and what was drawn for it.
**D8 (later on 2026-12-09) answered D7's open items** ([D8](#d8-2026-12-09-the-window-b3-by-robot-no-prc-optics-or-control)): the
chamber window goes to 8 mm (safety factor 12), the robots handle B3's plate and module, and item 3's rule now covers optics
and control electronics as well as lasers. **D9 (2026-12-11) lifted that rule** ([D9](#d9-2026-12-11-prc-made-parts-can-be-considered);
Sterling: "PRC parts can be considered"): PRC-made lasers, optics, control electronics and other parts can be considered, new
or used, on the funds, for FT-1 and for this machine. No number changed, and every part's country of manufacture is still
recorded.

**BOM total: $123,548 – $196,280** (71 lines, [`bom.csv`](bom.csv); +$49–59 on 2026-12-16 for the guard door's eight carriage wheels and two stiffener tubes, [`guard-door/README.md`](guard-door/README.md); the low end takes the cheapest listed option on every line and
the high end the premium one; T5, T6, P3 and P4 are options at qty 0, outside it). At the design's spec it is $135.0k all new, $91.5k–97.2k with the
laser chain and the other large items bought used, and $88.2k–93.9k with cheaper same-spec catalog parts as well
([`cost-scenarios.md`](cost-scenarios.md), on listings re-read on 2026-12-05). The 2026-12-09 changes added $182 at the low end and $1,340 at
the high end (it was $88,256 – $177,860); [What the 2026-12-09 changes moved](#what-the-2026-12-09-changes-moved) says where.
Decision 3 then added $19,700 at the low end: with no PRC-made laser, both ends of L1 are IPG's quote. The used and at-spec
figures do not move, since none of them took the PRC unit. **Decision 4's tensile-bar modules then added about $9,500 at the low
end and $18,000 at the high end** (it was $108,138 – $179,200; [what they moved](#what-the-tensile-bar-modules-moved-2026-12-09)),
all on lines with no used or cheaper option, so every scenario moves by the same amounts. **D8 then added about $6,000 at the low end
and took off about $1,000 at the high end** (it was $117,629 – $197,013): L5's low end is a Thorlabs head now that the Sino-Galvo one is
out ([D8](#d8-2026-12-09-the-window-b3-by-robot-no-prc-optics-or-control) item 3), and B3's zero-point pins and longer posts add $250–620 (item 2).
D9 (2026-12-11), which lifts the rule on PRC-made parts, moves nothing: the PRC-made options it lets back in are not re-added
or re-costed ([D9](#d9-2026-12-11-prc-made-parts-can-be-considered)).

| # | Decision | Waits on it | Decision, or pick if open |
|---|---|---|---|
| 1 | Which machine is built first: the fast track (PR 294) or this one | every order and the shop's time | **decided 2026-12-09:** the fast track's FT-1, with the used laser chain |
| 2 | New or used laser | the schedule (12–15 weeks new, about 1 week used) and about $20k | **decided 2026-12-09:** the used IPG, tested inside its return window, for FT-1; a new single-mode laser budgeted later for this machine (L1, IPG's quote) |
| 3 | Is a PRC laser acceptable on the funds? And a used one? | items 1 and 2 | **changed 2026-12-11 ([D9](#d9-2026-12-11-prc-made-parts-can-be-considered)): PRC-made parts can be considered**, new or used; no number changed, and every part's country of manufacture is still recorded. Before that, **decided 2026-12-09:** used purchases are fine; no PRC-made laser (Raycus, MAX or others), new or used. Taken out of the BOM's options. **D8:** no PRC-made optics or control electronics either; L5's Sino-Galvo and Sunny Galvo heads, C1's JCZ card and four more parts are out ([D8](#d8-2026-12-09-the-window-b3-by-robot-no-prc-optics-or-control) item 3) |
| 4 | Which plate size do the coupons need: Ø25, Ø50 or Ø75? | which build module is machined first, and whether tensile bars are in scope at all | **settled 2026-12-09:** the sub-size E8/E8M flat bar, three a build, flat (B3, a 112 × 51 mm module) and upright (C: the M50 with a 110 mm stroke, the M50C); the small plates (S25, M50, L75) kept for small batches and density cubes; Ø50 first among the round ones. Drawn in the model ([below](#what-the-tensile-bar-modules-moved-2026-12-09)) |
| 5 | Who are the LSO and EHS contacts? | the laser registration, the dust hazard analysis, every purchase of a laser | **decided 2026-12-09:** EHS has approved the aluminum work. The laser safety office is BYU Risk Management and Safety's Academic and Laboratory Safety; its public route goes into PR 294's `day0/` request. Nobody contacted |
| 6 | Which week is go/no-go? | whether to finish a build or buy a commercial unit | **decided 2026-12-09: none.** The lab builds its own machines; the commercial-unit fallback is out of README §5 |
| 7 | The layer camera's light outside the chamber, behind a new back-wall window | a port in the frame, so before the frame is machined | **decided 2026-12-09: yes.** Drawn in the default model; the LED bar is out of the chamber |
| 8 | The upper inlet slot: its own feed, and a larger blower | the blower's order (G4) and the back wall's drawing | **decided 2026-12-09: yes:** keep the slot with its own feed, and size the blower for 240 L/min. Drawn |
| 9 | How the overflow drains the slot's back end | the parts under the slot | **decided 2026-12-06:** no funnel; a bin the length of the slot, sealed to the floor's underside, drawn ([`powder-recovery.md`](powder-recovery.md) §3) |
| 10 | The overflow's clamp, which the robot could not open | whether the robot can empty the overflow alone | **decided 2026-12-06:** two cam shafts with a crank each in place of the toggle clamp, drawn; the robot's bin job passes |
| 11 | The door: keep the fixed, shimmed hinge, or redesign the latches | the door and frame drawings | **decided 2026-12-05:** keep the hinge; the door gets balance springs and a friction pack, drawn |
| 12 | A gland plate with no screw in front of the rod end | the gland plates' drawings | **decided 2026-12-09:** accepted |
| 13 | S25's handle: fit it before the rod, or change it | S25's assembly order | **decided 2026-12-09:** fit it before the rod (operation A1 on S25) |
| 14 | ~~Monitoring stays open-loop~~ The machine is closed-loop capable | what the control software may do; which sensors to plan; what to cut before machining; how the machine is classified for export | **reversed 2026-12-09:** closed-loop capable once its sensors are in ([`monitoring/closed-loop.md`](monitoring/closed-loop.md)). The question to BYU's export-control office is rewritten for it ([`drafts/`](drafts/export-control-closed-loop.md)), not sent; it goes before the coaxial sensors or the controller are ordered |
| 15 | Line L4 now buys a shutter and a beam dump | $1,500 at the low end | **decided 2026-12-09:** keep both |
| 16 | Cut the monitoring ports when the frame is machined, and buy steps 0–6 | two ports in the frame and one in the lid; $9,881–13,365 | **decided 2026-12-09:** cut the ports; buy steps 0–6 in order; T5 stays out. The ports with their windows, the purge and the lid port's blank are in the default model (the purge tube and the side camera's feedthrough decided 2026-12-05) |
| 17 | Who moves powder from the atomizer's pot to a reservoir, and where | the first build with our own powder | **decided 2026-12-09: a robot, not a person.** Redesigned in [`modules.md`](modules.md) §3.1; the hand procedure stays only as the fallback |
| 18 | The LPBF sieve cut: 15–63 µm (this folder) or 20–63 µm (PR 175) | the sieve order and every spreading number | **decided 2026-12-09: 20–63 µm.** The qualification question is answered in [`powder-spec.md`](powder-spec.md) (D5's pass and PR 340's deeper pass, folded into one file); the spreading numbers are re-run |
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
| 1 | FT-1 (PR 294) is built first, with the used laser chain | PR 294's orders and its shop hours come first; README §5's phases 0 and 1 become FT-0 and FT-1, and the engraver route drops out (item 22). This machine's long-lead work keeps moving: its plates and sheet parts can go out to vendors meanwhile ([`outsourcing.md`](outsourcing.md)) | – (item 6: no go/no-go point) |
| 2 | The used IPG, tested inside its return window, for FT-1; a new single-mode laser budgeted later for this machine | the returnable YLR-400-SM listing ([`cost-scenarios.md`](cost-scenarios.md) §1) and its acceptance test: fire into a dump at 10–100 % on a power meter, read the status registers, inspect the fiber end, and ask IPG about back-reflection protection and stand-alone use, all inside 30 days. If it fails, return it and order from IPG. Item 3 allows used purchases, so nothing else waits. This machine's L1 stays IPG's new-laser quote, $23,000 | read the unit's country of manufacture off its label before paying (item 3; since [D9](#d9-2026-12-11-prc-made-parts-can-be-considered) to record it, not to rule the unit out); check its analog power input and gate response, which closed-loop control needs ([`monitoring/closed-loop.md`](monitoring/closed-loop.md)) |
| 3 | Used purchases are fine; no PRC-made laser, new or used (**lifted 2026-12-11, [D9](#d9-2026-12-11-prc-made-parts-can-be-considered): PRC-made parts can be considered**) | the used laser chain for FT-1 (item 2), on the funds. **In the BOM:** L1's low end, a Raycus or MAX unit at $3,300, is gone, so both ends are IPG's quote (+$19,700 at the low end, $108,138 – $179,200); the engraver scenario, whose Gztech source is PRC-made, is no longer printed ([`cost-scenarios.md`](cost-scenarios.md)); the funding-office draft is reduced to the used purchase's mechanics ([`drafts/purchasing-used-laser.md`](drafts/purchasing-used-laser.md), optional) | D8 extended the rule to optics and control electronics, and D9 lifted both on 2026-12-11. Still to settle: the parts whose makers state no country of origin (ask on each quote, since every part's origin is still recorded). The monitoring cameras and lenses, the fiber amplifier and the D-sub cable found made in China ([D8](#d8-2026-12-09-the-window-b3-by-robot-no-prc-optics-or-control) item 3) no longer need a swap ([D9](#d9-2026-12-11-prc-made-parts-can-be-considered)) |
| 4 | Ø50 first; then (Sterling on PR 339) the sub-size E8 flat bar, three a build, flat and upright, with the small plates kept | the M50 module's parts first (cylinder, honed Ø50.8 bore, rod, heater stack) and its honing quote; the M reservoir; S25 and L75 later; and, since the tensile-bar decisions, B3 and the M50C: the 119 × 100 floor port and its insert, the Ø100 window and slide, the KR2602A-0160 and the frame 140 mm taller. **Drawn** (PR 266, 2026-12-09) | a B3 campaign unbolts the two zero-point clamps (B3 goes in and out by hand); the M50C's side reservoir with an auger (BOM R2, not designed); a quote for the Ø100 slides (BOM A2) |
| 5 | EHS has approved the aluminum work; the laser safety office found | EHS: the dust steps can go ahead under that approval; who gave it is not recorded here. The laser safety office: BYU's Laser Safety program is run by Risk Management and Safety (RMS), and its program page asks for a BYU sign-in. RMS's public [Who should I contact?](https://risk.byu.edu/training-matrix/who-should-i-contact) page lists the program manager for laser, radiation and laboratory safety in its Academic and Laboratory Safety office; RMS's public route is its [contact page](https://risk.byu.edu/about/contact-us), its main line (801-422-4468) and risk_mgmt@byu.edu (read 2026-12-09 from BYU's network). That goes into PR 294's `day0/` laser request ([`drafts/pr294-changes.md`](drafts/pr294-changes.md)) | someone with a BYU account sends PR 294's day-0 requests; check that EHS's approval covers the powder station's steps (item 17) and the dust hazard analysis ([`safety.md`](safety.md)) |
| 6 | No go/no-go point | README §5 rewritten as FT-0, FT-1 and this machine's phases, with no commercial unit as a fallback; the AO Metal and Xact units stay only as cost comparisons | – |
| 7 | The layer light outside, behind the back-wall (BW) window | the BW port in the frame's 4th-axis setup; the LED bar and its feedthrough come out of the chamber, so BOM E5's FA11643 feedthrough and M6's bar are not bought. **Drawn** | the LED, its diffuser and its driver, not chosen yet ([`monitoring-bom.csv`](monitoring-bom.csv) M3-02 prices them as an estimate; the heat sink, clamp and bracket are drawn) |
| 8 | The upper slot kept, with its own feed; the blower sized for 240 L/min | the blower's order (G4: 240 L/min at about 2.5–4 kPa, gas-tight; still no catalog part found); the upper slot through the back wall at z 110–114 and its plenum, in the frame's 4th-axis setup. **Drawn**: the slot (frame operation FR-14; three windows with two ribs since the chamber FEA), its 316L plenum on four M4 screws and two dowels, a 1/2 in. riser from the inlet plenum's top at x −24 and a throttling valve with face-seal ends between the riser's two stubs, so it goes in sideways | a blower quote; the valve's choice. The CFD at z 110–114 and the chamber FEA are done, with two ribs across the slot (below) |
| 12 | The gland plate with no screw in front of the rod end, accepted | the gland plates' drawings as they are | check the squeeze on the first module with a feeler gauge |
| 13 | S25's handle fitted before the rod | S25's assembly order (operation A1). **Changed in `operations.py`** | – |
| 14 | Closed-loop capable (reversed the same day; confirmed open-loop that morning) | the three modes and the interlocks a person controls ([`monitoring/closed-loop.md`](monitoring/closed-loop.md) §4); the sensors (§2); the control hardware, BOM option line T6 at qty 0 (§3); the checks before machining (§5); README §3.8, `monitoring.md` and `monitoring/sync-and-data.md` rewritten | the checks before machining (§5); send [`drafts/export-control-closed-loop.md`](drafts/export-control-closed-loop.md) before the coaxial sensors (T2, T4 steps 5–6) or T6 are ordered |
| 15 | L4 buys both the shutter and the beam dump | L4 at $2,008–2,508 as it stands | a quote for a ≥ 500 W shutter (no catalog part found) |
| 16 | Cut the ports with the frame; buy steps 0–6 in order; T5 stays out | the LW and BW ports in the frame's 4th-axis setup and the LP bore in the lid, and step 0's parts with the frame. **Drawn** in the default model: the ports, their windows and clamps, the LW purge tube and its lever, and a blank on the LP port | the purge fitting's part (an envelope today); steps 1–6 as each one's question comes up |
| 17 | A robot moves the powder, not a person | the station in [`modules.md`](modules.md) §3.1, which replaces the twelve hand steps: an argon glovebox with a UR3e inside and a robot-operated heated antechamber, and the MiR250 with its UR12e outside, which carries the reservoirs and bins to and from the printer (those two jobs are the printer's, and pass). P2 stays as the hand fallback; the station is a new line, P3, at about $100,000–200,000 (an option, outside the printer's total) | its five checks (§3.1: the antechamber, EHS (which has approved the aluminum work, item 5; the check is that the approval covers an unattended station), drying, the yield per build, the arm in argon); the UR3e's 26 grasps pass on a first layout (below), but the paths between them, the held parts against the fixtures and the UR12e at the antechamber wait for a CAD cell of the station and its jobs |
| 18 | The sieve cut is 20–63 µm | the sieve stack (PR 175's, which cuts 20–63 µm); the spreading numbers re-run on it; a powder specification ([`powder-spec.md`](powder-spec.md)): a written limit at each end, size, O and H on every run before blending, flow and density on every lot, and the lot checks as BOM line P4 (qty 0, the lab's) | a measured PSD of our own powder, and the spreading numbers re-run on it |
| 19 | Done: PR 331 merged into `main` (`e633e9f`), PR 302 closed | the collection cup's parts order (the atomizer's) | – |
| 21 | Narration for the build animation | the script ([`build-sequence.md`](build-sequence.md#narration-script)); a later run records the voice and renders the video once, on this run's model | a voice and the render |
| 22 | The engraver dropped; the CubXL left until item 17 is defined | README §7's engraver question is closed | the CubXL question, now that item 17 is a robot's job |
| 23 | The bin's cam brackets: plain Ø4.5 holes, the screw head on the foot | the brackets' drawing and machining. **Drawn** | – |

**Still open: 20** (the fast track's ten, in PR 294).

### The second set, 2026-12-09

Sterling's words, then what changed:

- **Item 2** ("Used, test in window as you described, new later"): FT-1 gets the used IPG, tested inside its 30-day return
  window as [§2](#2-new-or-used-laser) describes; this machine budgets a new single-mode laser later, so L1 stays IPG's
  quote.
- **Item 3** ("Used is fine, no PRC"): used purchases are allowed on the funds; no PRC-made laser, new or used. L1's Raycus
  or MAX low end is gone (+$19,700 at the low end), the reseller notes say no PRC laser, and the engraver scenario is no
  longer printed. The funding-office draft is now an optional note on the used purchase's mechanics
  ([`drafts/purchasing-used-laser.md`](drafts/purchasing-used-laser.md)). **Lifted on 2026-12-11**
  ([D9](#d9-2026-12-11-prc-made-parts-can-be-considered)): PRC-made parts can be considered; the BOM is not re-costed.
- **Item 5** (EHS "already approved the aluminum stuff"; the laser safety person is not known): EHS's approval is recorded
  without a name. The laser safety office and its public route were found from BYU's public pages (the table above); nobody
  was contacted.
- **Item 6** ("No go/no-go"): README §5 has no go/no-go point and no commercial unit as a fallback.
- **Item 14, reversed** ("Assume we'll move to closed loop control and have the ability to do that as soon as we have the
  appropriate sensors installed"): the machine is designed to be able to run closed-loop, in three modes a person turns on
  one at a time (supervised, layer to layer, within a layer), with the safety interlocks outside the software
  ([§14](#1418-from-todays-fold), [`monitoring/closed-loop.md`](monitoring/closed-loop.md)).
- **Item 18** ("For PSD, use Edison and manual search"): PR 340's deeper pass (issue 337) is merged and folded into one
  [`powder-spec.md`](powder-spec.md).

### What the 2026-12-09 changes moved

**The model.** The default model (`cad/lpbf_low.py`, no flags) has 322 parts on M50, up from 292: 36 added, 6 removed, 7
reshaped, the rest unchanged in shape and place (`analysis/audit/model_diff.py` on snapshots of 811d3c6 and of this run's
model). With the monitoring instruments on it has 372 (was 365). What was added:

- **Item 16:** the LW, BW and LP ports cut in the frame and the lid, with their windows, clamps, the LW purge (tube, fitting,
  needle valve, stop bracket and lever) and the LP blank. The instruments behind them stay behind `monitoring=True`.
- **Item 7:** the layer light behind the BW window: a white LED in the BW light's heat sink, split clamp and L bracket, with
  an SM1 tube and a diffuser. The in-chamber LED bar and its feedthrough are gone.
- **Item 8:** the upper slot (FR-14; later three windows with two ribs, below), its 316L plenum on four M4 screws and two dowels, the riser from the inlet plenum's top
  with its throttling valve, and the blower relabeled for 240 L/min. The lid has 18 screws (the two at x ±20 sat over the
  slot).
- **Item 23:** the cam brackets with plain Ø4.5 holes and M4 × 50 screws up through each leg, heads on the foot (the
  brackets gain 57 % in volume without their counterbores).
- **Item 13:** S25's handle goes on before the rod (operation A1).

**What the checks changed.** Seven things moved after the first drawing, each because a check found it:

| What | First drawn | Now | Found by |
|---|---|---|---|
| The riser's x | 40 | 16, then −24 | exact interference (at x 40 it sat on an inlet-plenum screw's head); the hand run (A2.35: at x 16 the riser and its valve stood in the x 10 rail-hole plug screw's driver path) |
| The valve's ends | compression | face-seal unions, the valve dropped in sideways | the hand run (A2.30): a compression end needs 20 mm of axial play, and two fixed stubs give none |
| The BW window's corners | chamfered 2 mm | 3 mm | the hand run (A2.22): the window's corners stood 0.6 mm into the seat's R4 corners |
| The layer light bracket's two M4 holes | z 69.25 | z 72.25 (the frame's tapped holes with them) | the machining re-run: an M4 socket head would have sat 1.15 mm into the bracket's arm; now it clears it by 1.9 mm |
| The upper slot's outer step | ending at x ±50, with the exit | x ±50.5 | the machining re-run: the 1/8 in. end mill's shank passed 0.16 mm from the step's end walls |
| The upper slot | one 100 mm window | three windows, leaving two ribs at x ±17, 5 mm wide through the 4 mm exit and 4 mm through the step | the chamber FEA (case 1, the lid's whole load on the top land): the ledge over the window took the frame's peak to 98.8 MPa, Goodman 1.5 against 2; with the ribs it is back to 54.4 MPa at the door opening's corner, where it was without the slot |
| The station's layout (item 17) | the pot, grate and doser stacked | a grate over a transfer cup, poured into the doser by the arm | `analysis/robot/station_reach.py`: the stacked pot's top was out of the UR3e's reach |

**The checks, in `machining.md`'s order.**

- **Exact interference** (`analysis/interference.py`): on de783ac's model (riser at x −24, the valve and the window as now),
  M50, S25 and L75, each with and without the monitoring hardware, and M50 with the brush cartridge, with and without: 6 static
  states and 12 sweeps each, 0 interferences. On the model after two of the fixes below (the bracket's holes 3 mm higher and the slot's step 0.5 mm longer, after de783ac), M50 with and without the monitoring hardware, and with the brush cartridge with and without it: 0 again in every state and sweep. On the final model, with the slot's two ribs, M50 with and without the monitoring hardware: 0 again, 6 states and 12 sweeps each, and both results files differ only in their run times (the ribs are inside the back wall, where no part goes). S25 and L75 on the final model, each with and without the monitoring hardware: 0 again, 6 states and 12 sweeps each. Their reports list 16 fewer designed contacts than this morning's, every one the chamber body against a part inside it (the liners, the windows and their gaskets, the floor O-ring, the blade). Every run on the model before the slot's step was lengthened, this morning's S25 and L75 runs among them, had meshed the chamber body as its convex hull: with the step ending exactly where the exit ends, the two stadiums' ends met tangentially, the frame's mesh was not closed (manifold3d: not manifold), and `interference.py` fell back to the hull without saying. The hull's designed contacts are exactly the 17 those reports listed with the chamber body. It changed no result, since every other pair the hull flagged went to the exact boolean, which found nothing. The 0.5 mm the step now runs past the exit, made for T15's shank, closed the mesh too: on the final model the chamber body meshes closed for all three modules, its volume within 0.01 % of the B-rep's, and the fallback now prints the part's name.
- **Hand operations** (`analysis/ops/run_ops.py`): M50 113 pass, 1 warn, 22 fail (was 105 / 1 / 22 at 811d3c6); with the
  monitoring hardware 112 / 1 / 22 (was 107 / 1 / 22); the brush route 16 / 0 / 0 (was 14 / 0 / 0); S25 99 / 1 / 13 (was
  75 / 1 / 13 on fewer steps). The fails are the same steps as at 811d3c6, renumbered by the new ones; the new steps (the LW purge fitting, the upper slot's
  valve, the plug screws, the windows, the bin's cranks and grip) all pass. Re-run on the final model (the bracket's holes and the slot's step moved), M50 gives 113 / 1 / 22 again, step for step: the results file differs only in its run-time line.
- **Assembly planner** (chapters C and F, the robots' build): run 17 on de783ac's model, chapters C and F (M and T are run 16's): 114 of 117 checked steps pass (112 of 116 in run 16) and 140 of 141 screws are driven (137 of 139). Every new robot step passes: the upper-slot plenum's O-ring, the plenum on its dowels and its four screws, and the cam brackets' M4 x 50 from below, now by the screwdriver 2.2 mm clear (the nutrunner touched the bracket in run 16). F18s passes now; F18, F35 and F39 fail as before. A person does four more steps: the port windows with the purge, the layer light, the valve and the LP port's blank ([`assembly.md`](assembly.md), round 12).
- **Robot jobs** (`analysis/robot/ops.py`, the UR12e on the MiR250): 22 of 22 pass on M50, S25 and L75, and 14 of 14 on M50 with
  the monitoring hardware. With the brush cartridge, its two jobs (the cartridge out, the chamber vacuum) pass as they did before (closest 2.0 and 3.0 mm). The riser and the BW window are behind the back wall, outside every job's path.
- **Machining** ([`machining.md`](machining.md), 2026-12-09): 74 machined parts (was 68), 359.1 h with the 4th axis (was 331.0).
  The back wall's program is rewritten so each feature has its own operation (one profile of every outline would have cut the
  BW seat through the wall), with a new tool for the slot's 4 mm exit, a 1/8 in. long-length end mill (T15, now
  `tooling-bom.csv` line A15). CAMotics: no rapid through stock, no gouge over 1 mm, in all eight setups. Holder check: no collision.
  The frame re-run on the fixed model (the bracket holes, the slot's step): only the back wall's program changed, the
  hours and setups did not move, T15's shank clears the stock by 0.58 mm (was 0.16), the holder check is still clear in
  all eight setups, CAMotics shows no rapid through stock and no gouge, and the bracket's thinnest web is 3.15 mm (was
  0.15).
- **Gas-flow CFD** ([`gas-flow.md`](gas-flow.md) §0.8), item 8's other open check: the `fix` case at 200 + 40 L/min with the
  upper slot where it is drawn, z 110–114 (the CFD had it at 114–118; the rest of its mesh is cell for cell round 6's). The
  bed doesn't change (2.95 m/s at 3 mm over Ø75, CoV 6 %, 587 Pa). The sweep under the cover slide is weaker, 0.20 m/s
  toward the door against 0.29, and still keeps it clean: 0.3 % and 0.9 % of the risen condensate reach its recess,
  against 0.1 % and 0.2 % at the old height and 4.2 % and 16.3 % without the slot. Re-run with the two ribs (below): the
  bed is the same (2.94 m/s, CoV 6 %, 586 Pa), the slide's sweep 0.22 m/s toward the door, 0.7 % and 1.2 % of the risen
  condensate reach the recess (10 and 18 of 1,500), and the gas flowing back over the plate at z 30–120 goes from 9 % to
  16 % (64 % with no slot). One coarse run each, so these are trends.
- **Chamber FEA and the ledge over the upper slot** (`analysis/fea/fea.py` cases 1 and 1b; [`ledge_check.py`](analysis/fea/ledge_check.py)
  reads the stresses in the wall above the slot back from the results). Over the slot the wall is 4.8–6 mm thick under the
  lid's land and 2.2–3.35 mm under the O-ring's groove. With the slot as one 100 mm window, case 1, the check every frame change has
  passed (the frame open at the top, full vacuum, the lid's whole load on the top land), failed: the frame's peak moved
  from 54.1 MPa at the door opening's corner to 98.8 MPa at the slot's end, a yield factor of 2.8 but Goodman 1.5 against
  2 (the ledge itself 91.3 MPa, [`ledge_check_no_ribs.json`](analysis/out/fea/ledge_check_no_ribs.json)). With the lid
  bonded on (case 1b, the other bound) the ledge saw 21.4 MPa. A contact FEA would say where between the two the real lid
  puts it; two ribs settle it either way, so the frame now cuts the slot as three windows, leaving ribs at x ±17, 5 mm
  wide through the 4 mm exit and 4 mm through the step (`UPPER_SLOT` ribs and rib_w, operation FR-14). Re-run on that
  model: case 1's peak is back at the door opening's corner, 54.4 MPa, yield 5.1, Goodman 2.7: pass, and the lid's land
  sags 82.7 µm under the lid (174.6 µm with one window, 83.3 before the slot). The ledge sees 17.1 MPa in case 1 (6.7 MPa
  in the web under the groove) and 21.2 MPa in case 1b (21.4 with one window: with the lid bonded on, the lid carries it
  either way). Case 1b's peak, 32.9 MPa, is now at a window's end on the inner face (yield 8.4, Goodman 4.5: pass;
  [`ledge_check.json`](analysis/out/fea/ledge_check.json), [`fea.md`](analysis/out/fea/fea.md)). The ribs take 40 of the slot's 400 mm² (the CFD above). The hand calculation
  this replaces (`analysis/upper_slot_ledge.py`, about 257 MPa at the end radii if the ledge carried the lid's whole
  share) treated the ledge as a 2D beam and overstated the 98.8 MPa about 2.6 times. Not run: a contact model of the lid
  on its O-ring, which the ribs make unnecessary for the ledge.
- **The machining chain for the ribs** ([`machining.md`](machining.md)): the frame-only chain again on the model with the ribs. Only the back wall's program changed (each window slotted and its exit profiled on its own); CAMotics shows no rapid through stock and no gouge over 1 mm; the holder check has no collision and T15's shank still clears the stock by 0.58 mm; hours and setups did not move (359.1 h); the frame is 1539.1 cm³ (was 1538.1).
- **Drawings** ([`drawings/`](drawings/README.md)): regenerated on the final model, ribs and all: 165 part sheets (163 on 2026-12-06) and the six assembly sheets. New: the upper-slot plenum (a weldment, filed as bought until 76aa37e), and two made parts the set had missed because it drew only the M50 with the monitoring hardware and the brush cartridge: the LP blanking cap (the adapter boss takes its place there) and the recoater's blade holder (the brush cartridge's holder takes its place). `cad/drawings.py` now also builds the default M50 and draws what only it has. The BW LED's bracket, clamp and heat sink are the layer light's now; the LP window's retaining ring, an SM1-class threaded ring, is a bought part. Changed sheets: the frame (the ports, FR-14's three windows, the plenum's holes), the floor plate and the cam brackets (the M4 x 50 screws), the lid, and the inlet plenum (the riser's socket). The sheets' date was a constant left at 2026-12-06 (`TODAY` in `drawings.py` and `drawings_assembly.py`); it says 2026-12-09 now. No machinist or engineer has checked them.
- **BOM:** $88,438 – $179,200 in 68 lines (was $88,256 – $177,860): G4 +$150–450 (the valve with face-seal ends), T4
  −$263 / +$287 (the drawn layer light, $250–800 with its made parts, in place of the $513 bar), M6 −$20–60 and E5 −$108 at
  the high end (the LED bar and its feedthrough out), FX +$11.17 (regenerated: 28 part numbers, 301 pieces), X1 +$304–760
  (185.3 h, from the machining re-run), and P3 new at qty 0. Then the second set: L1 +$19,700 at the low end (item 3) and
  P4, the powder lot checks, new at qty 0, for $108,138 – $179,200 in 69 lines; then T6, the closed-loop control hardware (item 14), new at qty 0, for the same total in 70 lines. `bom_reconcile.py`: everything agrees. The completeness audit
  maps every new part to a line (318 parts in the default model, 368 with monitoring).
- **Mass budget** (`analysis/mass_budget.py`, [`mass.md`](analysis/out/mass.md); last run 2026-12-06): 291.5 kg on the
  tray (was 290.4), against the Kardex tray's 490 kg. Most of the 1.1 kg is the upper slot's valve and plenum (0.6 kg)
  and the LW purge's valve, fitting and stop (0.2 kg); the 240 L/min blower is still carried as a 9.0 kg envelope.
- **MuJoCo** (`analysis/mujoco_check.py`, [`mujoco.md`](analysis/out/mujoco.md); last run 2026-12-06): 151 bodies (was 133).
  The actuator efforts and the door let go with nothing holding it are unchanged. The sweeps add one contact, the recoater
  against the chamber body where it parks, 1.06 mm into the frame's convex pieces; the exact sweep is clear there (the
  recoater's position magnet stays 1.50 mm from the frame, as at 811d3c6, and the blade 0.05 mm over the floor). The
  drawer in the lid's slot, a designed contact, now shows 10.7 mm deep in the convex pieces (was 6.0). On the tray the
  process module, now 95.5 kg, slides 1.31 mm at the worst assumed acceleration (was 1.29) and 0.93 mm at 6 m/s² sideways
  (was 0.88), with the same feet in contact as before.

**One thing the re-runs found that stays open.**

- **The BW slot notches the back-left inside corner.** The obround through the back wall runs 0.94 mm past the left wall's
  inner face, into the R10 corner. It has done so since PR 281 drew the port; the default model now has it. It is a small
  pocket where powder can sit, behind the left liner. Moving the port 11 mm to the right would clear the corner, and would
  move the light's line of sight with it, so it is left for whoever next touches the light (`monitoring/mechanics.md`).

**Item 17's station, checked** (`analysis/robot/station_reach.py`, [report](analysis/out/robot/station_reach.md)): the UR3e reaches all 26 grasps of steps 4–15 in a first layout of the glovebox, with its links and gripper at least 5 mm from everything and every joint under 80 % of its torque maximum, nine of them with the grasp turned the way the part allows. The layout before it (the hopper under the grate, one reservoir nest) passed 16 of 25, which is why F3 is now a grate over a transfer cup and F7 has two nests. The heaviest load is the overflow bin coming off the tray, at 45 % of the elbow's maximum; the closest call is the bin held upside down over the drying pan, 7.1 mm. These are poses, not paths: the motions between them, the held parts against the fixtures and the UR12e at the antechamber are not checked yet ([`modules.md`](modules.md) §3.1).

### What the tensile-bar modules moved (2026-12-09)

Item 4, settled: Sterling's answers on [PR 339](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/339) ("B and C
both now", "Yes, year one", "Three bars on both"; [`tensile-bars.md`](tensile-bars.md) §5.3 and §10) are drawn into the
default model and checked in [`machining.md`](machining.md)'s order.

**The model** (`cad/lpbf_low.py`, `cad/modules_low.py`, `cad/module_params.py`). On M50 it has 327 parts (322 before);
with B3 and the L reservoir 318, with the M50C 327, with L75 327 and with S25 326. What changed:

- **B3, three flat bars:** a 112 × 51 mm plate (three 104 × 13 mm blanks a build) in a 112.52 × 51.4 mm wire-EDM bore, a
  316L body 132.5 × 71.4 mm under the floor with its own plug and flange in the floor's port, six 50 W heaters and a 20 mm
  stroke. Four M4 screws from below hold it. It takes the L reservoir, with a 70 mm outlet insert, and its own 80 × 37 mm
  field-stop slot.
- **One floor port for every module:** 119 × 100 mm with R12 corners, and a 6 mm rebate (135 × 129 mm, R20) under it. The
  round modules' Ø96 H7 bore and its 2-238 seat moved into a 6061 port insert, which fills the port for S25, M50, the M50C
  and L75 and comes out for B3. Either one seals on the rebate's ceiling with the floor's 3.53 mm FKM cord.
- **The lid stack:** a Ø88 lid bore under Edmund's Ø100 × 5 mm NIR II window (#29-606), a Ø100 cover slide (#29-621) in a
  drawer whose back is a half circle, and the gas knife moved out to y −52..−46. The two front lid screws at x ±42 are gone
  (the drawer's slot is there now).
- **C, three upright bars:** the M50C, an M50 with a 110 mm stroke, on THK's KR2602A-0160 (250 mm rail). Every module now
  uses one 161 mm rod (was 91), so one Z travel serves them all, and the frame, with the robot cell's tray and table, stands
  140 mm taller: 719.6 mm from the tray to the highest part (580 before).
- **The swaps:** S25, M50 and L75 still swap in, each with its own field stop and reservoir. Their smallest loads are S25
  26 g, M50 70 g, L75 138 g, B3 187 g and the M50C about 520 g (517 g dosed for a 107 mm build: the M reservoir five times
  over, or the side reservoir with an auger that BOM line R2 budgets and nobody has designed).
- **A second module-present sensor,** for B3 (H-14 in [`electrical-io.csv`](electrical-io.csv)).

**What the checks changed.** Nine things moved after the first drawing, each because a check found it:

| What | First drawn | Now | Found by |
|---|---|---|---|
| The window flange | Ø132 | a Ø107 core with six screw lugs out to r 64; the LP port 4 mm further out on the same bearing | exact interference: the flange ran into the layer camera's adapter, the LP port's cap and the reservoir's load cell |
| The floor port and its rebate | 124 × 100, rebate x ±70 | 119 × 100, rebate x ±67.5 (B3's plug keeps a 3.1 mm wall); the bin's left bracket legs 7 mm wide; one Z-flange screw 4 mm back | exact interference: the rebate cut into the inserts for the bin's left brackets and that screw |
| The O2 sample line | behind the outlet hose | in front of the hose's drop | exact interference: the 140 mm rise carried the hose through it |
| B3's bore along x | 112.4 (the study's) | 112.52 | `thermal_bar.py`, a new 3D model: hot, the plate's ends closed the 0.20 mm cold gap to −6 µm; now they keep 54 µm at build start and 72 µm at build end |
| B3's way in and out | the round modules' path, by the robot | by hand, between campaigns, with both zero-point clamps unbolted; the front edges of the Z stage's mounting flange (y 60 → 65.5, behind the rebate) and its bracket (3.5 mm) moved back, with the flange's two front screws 2 mm back; B3's own path, 1 mm to +x and up to z −23 | `interference.py`'s module sweep: the clamps' plates, the Z bracket and the outlet plenum's KF-25 flange stood in B3's way, and B3 has no zero-point arms |
| The floor plate's CAM | the port's rebate never cut | the rebate milled from below in setup B, before the drills (5.8 min with T9) | CAMotics: 33.6 cm³ left in the rebate, and six drill rapids running 3 mm through it |
| The robot's module swap | the floor plate the only fixture of the 40 mm drop | the port insert too, tessellated as fine | the robot jobs: 6 frames of contact at the spigot's 0.1 mm fit, now in the insert |
| The powered door's robot job | one place for the arm | five tried | the robot jobs: after the rise, the wrist camera ran into the latch actuators in 15 frames from the MiR at x 0; the job now tries five MiR positions and passes from x 450, 30.8 mm clear |
| B3's plate | out by the robot's plate fingers (tensile-bars.md §10.3: "across its 51 mm") | out by hand, as B3's module goes in and out | the robot jobs: the fingers close along x, across the plate's 112 mm, past the 2F-85's 85 mm stroke, and a plate in a rectangular bore can't take the bayonet's twist; the drawbar job failed in all five MiR positions |

**The checks, in `machining.md`'s order.**

- **Exact interference** (`analysis/interference.py`), 6 static states and 12 sweeps each, on the final model: 0
  interferences on M50 (327 parts), B3 with the L reservoir (318), the M50C (327), L75 (327) and S25 (326), and with
  the monitoring hardware on M50 (377) and B3 (365). The first run, on the first drawing, found 14 clashes in
  every state on M50 (the window flange and the port's rebate, in the table above); the first B3 runs found B3's way out
  blocked.
- **The gas** (`analysis/tensile/b3_full_machine_cfd.py`, [`b3_full_machine_cfd.md`](analysis/out/tensile/b3_full_machine_cfd.md)):
  B3 under the new lid stack, on both meshes, and the 140 mm inlet slot. B3's plug, the round modules' port insert and every
  plate are flush with the floor, so the module adds no walls to the gas volume; what changed is the lid stack, 106 to 127 mm
  above the powder. With the upper slot where the model draws it (z 110–114, two ribs; the earlier B3 runs had it at z 114–118 as one window), on the fine mesh the three blanks average 2.90 m/s, the slowest point 2.52, all three blanks at 2.5 m/s or more and the plate at 97.4 %, for 608 Pa: nothing at B3 moved beyond each run's scatter. A 140 mm inlet slot (233 + 47 L/min) doesn't raise B3's slowest point, since its jet's fast edges fall outside the blanks' ends, so the slot stays 120 mm. On the default case (M50, 115 L/min) the Ø88 lid stack leaves the bed, its shear and the pressure drop where they were, but the gas under the slide runs about a third faster and about 1.6–1.9 times as many particles reach the slide's recess (150 µm spatter 15.7–16.7 % against 10.2–10.3 %; [`default_scatter_lid88.md`](analysis/out/cfd/default_scatter_lid88.md)), whose opening is 2.4 times the area.
- **Thermal** (`analysis/thermal_module.py`, 52 steady cases and 9 transients, [`thermal.md`](analysis/out/thermal/thermal.md);
  [`deep_end.md`](analysis/out/thermal/deep_end.md)):
  - S25, M50 and L75 on the 161 mm rod: heater power moves by at most 0.05 W. The Z coupling's magnet sits 70 mm further under
    the gland plate and runs 9–23 K cooler (M50 at build end 59 → 35 °C), so the washer or SH-grade magnet `thermal.md` asked
    for in the powder-filled M50 case is no longer needed (74 → 40 °C).
  - The M50C is an M50 at build start (72.9 W). At its deep end (the plate at z −110) it needs 33 W, so the start stays the
    heater's worst case; the bore seal reaches 131 °C and the rod glands 126 °C (72 K and 23 K of margin), the magnet 37 °C.
    From the deep end it takes 66 min to cool to the door interlock's 50 °C (M50: 29 min). With the laser's heat the deep end
    is the hot case: a dense layout needs each layer's dwell stretched about 2.5 times, or a fan or jacket on the module.
  - **B3** (`analysis/thermal_bar.py`, new: a 3D CalculiX quarter model on two meshes, [`b3_3d.md`](analysis/out/thermal/b3_3d.md)):
    131 W at build start and 134 W at build end (six 50 W cartridges are 2.25 times that); the plate's top within 2.2 K at
    its ends and 3.0 K at its corners at build start (4.1 and 5.4 K at build end), 2.7 and 4.1 K under the three blanks; the
    bore seal 90 °C, the port O-ring 59 °C, the rod glands 86 °C and the magnet 32 °C at worst. On the study's 112.4 mm bore
    the hot plate's ends closed the 0.20 mm cold gap to −6 µm; on 112.52 they keep 54 µm (72 µm at build end) and the
    sides 106 µm.
  - The overflow bin (`analysis/mech/overflow_bin.py`): one L reservoir's worth of B3 fills 42 % of it; the M50C fills it as
    the M50 does.
- **Robot jobs** (`analysis/robot/ops.py`, the UR12e on the MiR250): all 27 jobs pass ([`ops_tensile_2026_12_09.md`](analysis/out/robot/ops_tensile_2026_12_09.md), each against the run before): M50's 14, the plate, module and bin jobs on S25, L75 and the M50C, and the bin on B3. The tray stays on the VLM's table, so the chamber is 140 mm higher above the MiR: the bin's elbow torque is 57.8 % of its limit (was 50.5 %), the blade cartridge's tightest pair is now the wrist camera and the VLM's header (2.8 mm), and the module job's is the floor plate (2.8 mm; it was the Z flange at 0.5, before the flange moved back). Two jobs needed changes, and B3's plate isn't a robot job (the table above).
- **Assembly planner** (chapters M, C and F, the robots' build; [`assembly.md`](assembly.md) round 13): after three runs of
  fixes, run 21 passes 113 of 118 checked steps (run 17: 114 of 117) and drives 140 of 143 screws (140 of 141). The port
  insert's new steps pass (C02c, C02d), and so do the field stop by the small-part nozzle, the Ø100 window by the ring pad
  and F35, the window's lower O-ring, which failed before. The fixes: Fixture B's columns 140 mm shorter, the upright module
  nest 80 mm higher, a 300 mm bit for the legs and 110 mm bits at the rod end, the hoist lifting 140 mm more. A person does
  two more steps (19): the port insert's cord, on the bench, and the window's Ø100 flat ring. Three steps that passed now
  fail in part: C15 (3 of 4 screws) and F03 (2 of the 4 optics posts), because the 300 mm bit and the 511 mm posts hang into
  the arm's own tool stand at its park pose, where the planner starts every step; and F06 (7 of 8 screws from under the base
  plate, now 140 mm lower). F18 and F39 fail as before.
- **Machining** ([`machining.md`](machining.md)): 76 machined parts (74); 370.0 h with the 4th axis (was 359.1) and 389.4 h on 3-axis (377.3); 185 / 92 setups (180 / 89). CAMotics on the re-posted floor and frame: 0 rapids through stock in all 8 setups, nothing gouged or left deeper than 1 mm; the holder check: 0 collisions. New: the port insert (4.2 h, B1's) and the zero-point valve's bracket (3.5 h, B4's). The recoater motor bracket, drawn as a block, grew with the rise (+0.7 h). X1 is 187.0 h (185.3).
- **Drawings** ([`drawings/`](drawings/README.md)): 180 part sheets (165), with no failures and no invalid solids: B3's 13 and the M50C's 4 are new, and so are the port insert, the valve bracket and the new lid stack's flange, ring and LP cap. The six assembly sheets carry 526 balloons (516), and `drawing-set.pdf` has 186 pages.
- **BOM:** $117,629 – $197,013 in 71 lines: about +$9,500 at the low end and +$18,000 at the high end, every added amount an estimate except the window's ([`README.md`](README.md) §6 lists each line). The large ones: A2 +$3,600–4,500 for six Ø100 slides, B1 +$2,500–7,000 for B3, the port insert and the M50C, R2 +$1,000–2,500 (new: the M50C's side reservoir, not designed), H1 +$1,000–1,500 for B3's heater stack, S9 +$500–1,000 for the guard 140 mm taller, and L7 +$610 for the Ø100 window. The completeness audit maps every new part to a line once two lines' text named them (the window's 2-043 and 2-044 rings in `seal-parts.csv`, the port screws in B2): 323 parts (318), 2 missing, the same two as before. `bom_reconcile.py` agrees everywhere.
- **Mass on the tray** (`analysis/mass_budget.py`, [`mass.md`](analysis/out/mass.md); the transit alone in
  `analysis/tray/transit_check.py`, [`transit.md`](analysis/out/tray/transit.md)): 299.2 kg on the tray (was 291.5) of its
  490. The process module is 103.2 kg (was 95.5), and the rise lifted its center of mass from 273 to 369 mm over the tray,
  so standing alone it tips at 0.50 g (was 0.68). In the transit check's assumed pulses on rubber feet it slides 1.13 mm at
  6 m/s² sideways (was 0.93) and 1.56 mm in the worst case (was 1.31), rocks as it did before, and ends level. The tallest
  part, the laser guard's top panel, is 719.6 mm over the tray (was 580): inside Kardex's published 727.5 mm, over the
  Modula bay's 695 mm.
- **FEA, outside this round's list** (`analysis/fea/fea.py`, [`fea.md`](analysis/out/fea/fea.md)), because the lid's bore and the
  window changed. The lid and window cases now read the window's opening and the drawn window from the model (they had the Ø56
  bore and the Ø50.8 × 8 mm window written in).
  - **The lid at vacuum** (case 2): 45.1 MPa at worst (was 50.5), a yield safety factor of 6 (5); the window seat sags 130 µm (68)
    and tilts 620 µrad (157), far inside the beam's ±3.7 mm Rayleigh range. Pass.
  - **The Ø100 × 5 mm window at 1 atm** (case 7): 10.2 MPa at its center, simply supported on its seat O-ring (Ø92; Roark), a
    safety factor of **4.9** against fused silica's 52.4 MPa abraded strength. The case asks for 6, so it is marginal; 5.6 mm
    would make 6 (the study, by Edmund's formula: about 5). The FEA's own peak sat on its ring of fixed nodes, a line support
    that also stops the plate's edge from turning, so the formula governs.
  - **The chamber at vacuum** (cases 1 and 1b), because the floor port is now a rebated rectangle: open-topped, 54.1 MPa at
    worst (was 54.4), a yield safety factor of 5.1, 2.0 against the welded HAZ and 2.7 by Goodman; with the lid bonded on,
    39.7 MPa (32.9), 7.0 (8.4) and 3.7 (4.5), and the window seat moves 79 µm (51). The vacuum now pulls the port insert
    or module up with 1,524 N inside its rectangular O-ring (733 N on the Ø96 bore), and the case puts that load on the
    rebate's ceiling. Pass.

**What stays open.** [D8](#d8-2026-12-09-the-window-b3-by-robot-no-prc-optics-or-control) closed four of these: B3's
plate by the robot, the window's strength, a B3 campaign's procedure (which is now the fallback), and the robots' build's
C15, F03 and F06.

- **B3's plate by the robot.** It needs fingers that grip it across its 51 mm. Until then a person takes each B3 plate
  out, so a B3 build ends with someone at the machine.
- **The M50C's powder.** The side reservoir with an auger (BOM R2, $1,000–2,500) is not designed. Until it is, a
  full-height build refills the M reservoir about five times, and each refill opens the chamber.
- **The Ø100 cover slides.** They need a quote: the $600–750 each is from Edmund's UK prices. They also need a changing
  interval, now that about 1.6–1.9 times as much spatter and condensate reaches the recess. The adapter ring that holds
  the round modules' Ø50 slides in the Ø100 drawer is not drawn.
- **The window's strength.** Edmund's Ø100 × 5 mm #29-606 holds 1 atm at a safety factor of about 4.9, under the 6 that
  `fea.py` asks of the window (the old Ø50.8 × 8 mm one had 46). A window 5.6 mm or thicker, or a smaller unsupported
  diameter, makes 6; or the lab accepts about 5, as the study did.
- **The VLM.** At 719.6 mm over the tray the machine fits Kardex's published 727.5 mm, not the Modula bay's 695 mm.
- **The M50C's deep end.** Under laser heat it is the hot case, so a dense layout needs each layer's dwell stretched
  about 2.5 times, or a fan or jacket on the module.
- **The robots' build** ([`assembly.md`](assembly.md) round 13). C15 and F03 need a carry pose that clears the arm's tool
  stand, for the 300 mm bit and the 511 mm optics posts, and F06's sixth screw, under the lower base plate, needs a pose.
  M19's two-hand hold on the gland plate is lost (M20 drives all six screws). **Since D8** (item 4) C15, F03 and F06
  pass (runs 22 and 23); M19's hold is still lost.
- **A B3 campaign's procedure is not written:** unbolting the two zero-point clamps, B3 in by hand, and back. **Since D8**
  the robots swap B3 on the clamps, and the procedure by hand is written as the fallback ([`modules.md`](modules.md) §2.1).
- **Not re-run on this model** (outside this round's list): the hand operations (`run_ops.py`), MuJoCo,
  `beam_path.py` and `thermal_lens.py` (still on the old window), and the build animation.

## D8 (2026-12-09): the window, B3 by robot, no PRC optics or control

Sterling's answers to D7's open items, in his words, then what changed. Nothing was bought and nobody was contacted.

1. **The window reaches a safety factor of 6** ("Go thicker to reach 6"). Edmund's #29-631, Ø100 × 8 mm UV fused silica with
   a YAG-BBAR coat (≤ 0.25 % a face at 1064 nm), $635 and one in stock, replaces the 5 mm #29-606 ($905). Edmund lists no
   Ø100 window between 5 and 8 mm. `fea.py` case 7 gives it **12.5** at 1 atm (Roark, simply supported on its O-ring line;
   the FE plate 15.5), against 4.9 for the 5 mm one. Its seat is 3 mm deeper, so the window's bottom stays at z 148, and the
   lens comes down 0.93 mm, since the window and slide now shift the focus 3.10 mm (`beam_path.py`; the shim stack
   is re-cut). Re-run: `fea.py` cases 2 and 7 (the lid at vacuum: 45.0 MPa, a yield safety factor of 6, as before), `beam_path.py`, `thermal_lens.py` and its
   CalculiX check (both had stayed on the old window since D7), the back reflection (0.25 % a face: about 2.5 W at 500 W
   from the window's two faces) and the lid stack's interference on M50 (0 interferences). BOM: L7 −$270; A2's six Ø100
   slides read on Edmund's US page at $605 each (+$30 low, −$870 high). Edmund India gives Vietnam as the country of
   origin of every Ø100 window; a US-made fallback (Esco Optics, Oak Ridge, New Jersey: Ø101.6 × 9.53 mm, uncoated, $355,
   AR coat by quote) is in L7's notes.
2. **The robots handle B3** ("Design robot handling now"). **All 29 robot jobs pass**: B3's plate, module and bin, and the
   round modules' 26 from the same MiR positions and with the same clearances as before
   ([`ops_d8_2026_12_09.md`](analysis/out/robot/ops_d8_2026_12_09.md); [`robot-ops.md`](robot-ops.md) has every MiR
   position of B3's two new jobs). [`modules.md`](modules.md) §2.1 has the design and the manual procedure, the fallback.
   - **Fingers:** a second pair of caps for the 2F-85, the B3 plate fingers (robot-tooling.csv RT2b), with cranked lips
     21 mm outboard of the pads that span 34–119 mm. They take the 112 × 51 mm plate by its two ends, in its rim groove
     (118 mm open, 109.1 closed): across its 51 mm the fingers would have to close along the approach. They hang in a
     second fork stand on the MiR (RT3b). No tool changer and no second gripper.
   - **Plate:** no bayonet. A Ø12 pull stud with a 0.6 mm neck is held down by four ball-nose spring plungers in the
     heater block (McMaster 85015A47, $7.17 each), and the plate lifts straight out at about 50–60 N.
   - **Module:** the zero-point clamps hang 44 mm lower (pin faces at z −165; the four posts are 115 mm, were 71), so
     B3 passes over them, and B3 has two arms and pins of its own, so the clamps hold it as they hold every module. Its
     four port screws are gone, and nothing is unbolted. The clamps' springs (2 × 0.5 kN) squeeze the port's 3.53 mm
     cord about 20 %, enough to seal, and the pump-down's air load (about 1.2 kN) closes the flange onto the rebate's
     ceiling; the turbo port stays unconnected. Check the first B3 swap with the rate-of-rise test.
   - **The audit's two faults in the first drawing**, both fixed: the stud's first neck (1.5 mm) was deeper than the
     plungers' travel, and with the clamps 39 mm lower B3's gland-plate screw heads touched a clamp plate.
   - **Interference:** 0 in every state and sweep on M50 (327 parts), S25 (326), L75 (327), the M50C (327) and B3 (325,
     was 318), and with the monitoring hardware on M50 (377) and B3 (372).
   - **Still by hand:** the round modules' port insert (four M4 from below) comes out between a round-module campaign
     and a B3 one, and goes back for the return. With no release air, the clamps are unbolted as before D8.
   - **BOM:** B3 +$250 / +$620 (the pins for B3 and the M50C, which the count had left out, and the longer posts); the
     plungers are inside B1's estimate. The fingers and the stand are in robot-tooling.csv, not priced.
3. **No PRC-made optics or control electronics** ("Yes, no PRC optics/control"). **Lifted on 2026-12-11**
   ([D9](#d9-2026-12-11-prc-made-parts-can-be-considered)): PRC-made optics and control electronics can be considered again.
   The swaps below stand, and the origins read here stay recorded. A sweep of the laser path and the control
   electronics read each part's country of origin from its maker's or a distributor's page (2026-12-09). Changed in the BOM:

   | Line | Out (made in) | In (made in) | Change |
   |---|---|---|---|
   | L5 | Sino-Galvo SG7110/SG7210 marking heads, the low end ($419; Sino-Galvo (Beijing), sold by Cloudray of Nanjing); Sunny Galvo SG S9320D (Beijing) | low end: Thorlabs QS20XY-Y1 + GPWR15 supply ($6,494; origin not stated, ask); options: SCANLAB intelliSCAN III 20 (quote; SCANLAB makes in Germany); used SCANLAB heads in [`cost-scenarios.md`](cost-scenarios.md) | +$6,075 low |
   | C1 | JCZ DLC2-M4-2D (Beijing JCZ) | used SCANLAB RTC5 PCIe ($1,521), Raylase SP-ICE-3 or Novanta ScanMaster (quotes), Mesa 7I96S ($149, DIY); OPAL stays the low end (Teensy 4.0 made by SparkFun in Colorado) | none |
   | A2 | ten trial protective windows (Cloudray PW02FS50X2 / Raytools PW02FYZ50X2, JGS1 glass; likely PRC) | dropped; the Edmund 36-299 slides are made in Japan | −$120 / −$160 |
   | L3 | the Wavelength COL-1070-D25-F30 collimator option (Nanjing Wavelength's brand; likely PRC) | dropped from the options | none |
   | C3 | AutomationDirect SureStep STP-DRV-4830 stepper drive (China or Vietnam) | Geckodrive G201X ($117; made in the USA) | +$18 |
   | H2 | Omron K8DT-TH1CD plate < 50 °C relay (China; 19 weeks) | AutomationDirect SOLO SL4824-RR-D, a 1/32 DIN controller whose relay does the job (made in India; in stock) | −$112 |

   [`electrical-bom.csv`](electrical-bom.csv), [`optics-bom.csv`](optics-bom.csv) and the cost scenarios are regenerated.
   Not PRC-made: SCANLAB, Teknic (USA), Kron (Canada), Red Pitaya (Slovenia), Pico Technology (UK), NI's USB-6366
   (Hungary), the Raspberry Pi 5 (UK), Banner's XS26-2 (USA), most AutomationDirect parts, and Edmund's Ø100 windows and
   slides (Vietnam), 36-299 (Japan), 73-122 (Germany), 15-808 (Lithuania) and 57-983 (USA).

   **For Sterling** (since [D9](#d9-2026-12-11-prc-made-parts-can-be-considered), the questions whether the rule covers
   these parts are moot; the origin reads and the RTC serial check stay):
   - **Origin not stated** by Thorlabs, Sill, IPG, Gentec-EO, Ophir, Precitec and Kowa for any part, nor by TI for the
     SN75174N: ask each to state it on the quote. Thorlabs also makes parts in Shanghai.
   - **Found made in China, not swapped yet:** the layer camera's 12 mm lens (monitoring-bom M3-01, Edmund 58-001: every
     Edmund and Fujinon 12 mm lens read is made in China, and Kowa states none); the IMX296 camera boards (M6-02, M7-12,
     InnoMaker; likely), for which an Allied Vision Alvium 1800 U-158m ($414, Germany; IMX273, USB3) would do; the Nikon
     50 mm lens of the side camera (M7-09; a Sigma 50 mm f/1.4 Art, made in Aizu, Japan, $949); the route-C SWIR lens
     (M8-11, Edmund 23-224; Edmund 68-690, Japan, $2,540); the Pi 16 mm lens (SC0123). Are monitoring cameras and lenses
     "optics" under the rule? If so, these go next.
   - **Control-side parts with no confirmed swap:** the Omron E3NX-FA41 fiber amplifier (A1; China; Banner's and SICK's are
     made in China too; Keyence FS-N41N/P is probably Japan, ask for it in writing) and the ZL-DB15-CBL-2 D-sub cable
     (C1, passive; a Phoenix Contact 2302078, Germany per RS, price not read).
   - **Power electronics** are outside the rule as given: Mean Well's HDR-100-24, DDR-30G-5 and LRS-350-24 and the Socomec
     main disconnect are made in China (ABB's OT40F3, from Finland, is UL 508, not UL 98). Say if the rule covers them.
   - **Used RTC cards:** avoid any shipped from China or Hong Kong (clones are sold there); check a card's serial with
     SCANLAB before paying.
4. **The robots' build** ("If time allows": a carry pose for C15 and F03, a pose for F06's sixth screw, then record run 22;
   [`assembly.md`](assembly.md) round 14). **Runs 22 and 23, recorded: 116 of 118 checked steps pass (run 21: 113) and 142
   of 143 screws are driven (140).** C15, F03 and F06 pass, and chapter C is whole again (27 of 27, 46 of 46 screws).
   - **The carry pose.** A step whose park pose would put what the arm carries into its own tool stand now starts from a
     carry pose instead: park with the elbow 20° less bent, or the first of 15 other offsets that is 10 mm clear. That covers
     C15's 300 mm bit and F03's 511 mm posts.
   - **F06's sixth screw.** The angle head may now come in from 150 or 100 mm out, still under the plate, where the 220 mm
     slide has no IK. The three hardest screw steps try up to three rolls per dock.
   - **M29 and M30.** Their grasps went down 44 mm with the zero-point arms' plates, which run 22's first pass found.
   - **What still fails:** F18 (the rail's third screw) and F39 (the drawer) fail as in runs 17–21, and D8 changed neither.
   - **The recordings.** `rec_check.py`, replaying run 22 as the video draws it, found two faults the planner can't see. In
     C13b the gripper sat inside the longer Z actuator where it takes it. F06's way to the eighth screw ran 50 mm into the
     long table, which the planner had never checked. Run 23 has both fixed:
     - C13b's grasp is at the actuator's free end;
     - the long table's top, legs and stretchers are in the planner's world.

     Run 23's replay finds only the known pairs, in F39 and in one sample of F18. Its table picks plan 62 of 80 (F03's fail:
     its posts are 511 mm long), and its MiR drives are 197 of 197 clear.
   - **The hand operations,** re-run over the whole catalog: M50 112 pass, 2 warn, 22 fail; S25 111, 2, 22; L75 112, 2,
     22. Each fails the same 22 steps as M50 did before the tensile-bar modules. The gland plate's six screws from below now
     warn on all three: since the 161 mm rod, a hex key reaches them, but a torque screwdriver doesn't.
   - **Not done:** the frame audit and the robot-build video, which still shows run 15.

## D9 (2026-12-11): PRC-made parts can be considered

Sterling changed item 3's answer on 2026-12-11. To README §7's open question 1 ("Is a PRC fiber laser acceptable on the
intended funds?") he answered "PRC parts can be considered", for this machine and for the fast track. That lifts item 3's
rule of 2026-12-09 (no PRC-made laser, new or used) and D8 item 3's (no PRC-made optics or control electronics). PRC-made
lasers, optics, control electronics and other parts can now be considered, new or used, on the funds, for FT-1 (PR 294)
and for this machine. Nothing was bought and nobody was contacted.

- **No number changes with this record.** [`bom.csv`](bom.csv) and its total ($123,499 – $196,221), L1 (IPG's quote,
  $23,000) and the 2026-12-09 swaps stay as they are. The options dropped for being PRC-made can come back as options, each
  on its own merits: L1's Raycus or MAX low end ($3,300), L5's Sino-Galvo and Sunny Galvo heads, C1's JCZ card, A2's trial
  protective windows and L3's Wavelength collimator. None is re-added or re-costed here. The engraver route stays dropped
  under item 22.
- **Every part's country of manufacture is still recorded,** as D8 did, and a used laser's is read off its rating label
  before paying.
- **A PRC-made part is judged on its spec like any other.** For a laser that means the M² and the fiber's core diameter in
  writing ("single-module" describes the package, not the beam), back-reflection protection, the control interface and the
  mains.
- **Used RTC cards** shipped from China or Hong Kong still need their serial checked with SCANLAB before paying, because
  that is where the clones are sold. The check is about counterfeits, not about where a card was made.
- **D8's open questions are moot:** whether the rule covered the monitoring cameras and lenses, the fiber amplifier, the
  D-sub cable and the power supplies. Nothing has to be swapped for being PRC-made.
- **Candidates.** PRC-made candidates for FT-1 are in PR 294's
  `desktop-lpbf/fast-track/sourcing/2026-12-11-prc-candidates.md`
  ([PR 374](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/374), into
  [PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294)'s branch). Three PRC makers state M² ≤ 1.1
  for a 500 W laser sold for metal printing:
  - Maxphotonics' Elite MFSC 500, on a 10 µm core;
  - Raycus's RFL-C500AM, on a 14 µm core (a German distributor's data sheet), with back-reflection protection and
    analog control;
  - Huaray's YFCW500, on a 14 µm core.

  All three are water-cooled and sold by quote, so none has a price yet. The same file covers PRC options for the other
  parts. The only clear saving there is a JGS2 cover slide.

## 1. Which machine is built first

**The choice.** [PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294) designs a second, smaller machine
(README [§5b](README.md#5b-the-fast-track-pr-294-is-a-second-machine)). The two compete for the same shop hours and the same
safety reviews.

| | Fast track, FT-1 (PR 294) | This machine (PR 266) |
|---|---|---|
| What it is | a purge box: used IPG 400 W laser, used hurrySCAN 25, RTC4, f = 254 mm lens, two stock stages, one Ø40 mm heated plate | three build modules on a VLM tray, pumped and purged, robot-served, with the monitoring ports |
| Cost | $30.6k–49.8k with its monitoring set | $123.5k–196.3k all new across the BOM's range (since D8; $117.6k–197.0k after item 4's tensile-bar modules, $108.1k–179.2k after item 3, $88.4k–179.2k before); at spec, $134.9k all new and $91.4k–97.1k with used majors ([`cost-scenarios.md`](cost-scenarios.md)) |
| First result | first coupons 3.5 to 11 weeks after the orders, set by how the shop is staffed | assembled at 10–11.5 weeks with the laser chain used and the parts split between BYU's shop and vendors; 13–16 weeks with a new laser; commissioning follows |
| Shop hours | 81–166 | 370 on the 4th-axis plan since the tensile-bar modules (331 when this was decided) |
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

**Decided on 2026-12-09 (Sterling: "Used, test in window as you described, new later").** The used IPG is FT-1's laser,
bought and tested inside its return window as above; item 3 allows used purchases, so nothing else waits. This machine
budgets a new single-mode laser later: L1 stays IPG's quote for a new YLR-500-U3-SM-AC ($23,000). Two checks join the test
in the window. First, read the country of manufacture off the unit's rating label before paying, since the listings don't
state it (item 3 ruled out PRC-made lasers until [D9](#d9-2026-12-11-prc-made-parts-can-be-considered) lifted the rule on
2026-12-11; the origin is still recorded). Second, closed-loop control (item 14, reversed) changes the laser's
power through its analog input, so check that this unit has one and how fast it follows a step
([`monitoring/closed-loop.md`](monitoring/closed-loop.md)).

## 3–6. The README's four ([§7](README.md#7-open-questions-for-the-lab))

3. **Is a PRC fibre laser acceptable on the intended funds, and is a used one?** The BOM's low end ($3,300) is a Raycus or MAX
   unit, unconfirmed as single-mode. A used US-listed IPG costs less than that and meets the spec, so the PRC question matters
   only if used is not allowed either. This is a question for the funding office, and it gates item 2.
   **Decided on 2026-12-09 (Sterling: "Used is fine, no PRC").** Used purchases are fine; no PRC-made laser (Raycus, MAX or
   others), new or used. The BOM's low end for L1 is now IPG's quote, like its high end ($108,138 – $179,200); the used
   listings in [`cost-scenarios.md`](cost-scenarios.md) were already IPG units, but one is sold from China, so its label
   is read first. The rule as given names lasers; L5's low end (a Sino-Galvo head) and C1's JCZ option are PRC-made too and
   stay listed until Sterling says otherwise. **D8 (2026-12-09; Sterling: "Yes, no PRC optics/control"):** they are out, with the
   other PRC-made parts found in the laser path and the control electronics
   ([D8](#d8-2026-12-09-the-window-b3-by-robot-no-prc-optics-or-control) item 3).
   **Changed on 2026-12-11 ([D9](#d9-2026-12-11-prc-made-parts-can-be-considered); Sterling: "PRC parts can be
   considered").** PRC-made lasers, optics and control electronics can be considered, new or used, on the funds. The BOM is
   unchanged; the PRC-made options dropped above can come back, each on its own merits, and every part's country of
   manufacture is still recorded.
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

   **Settled on 2026-12-09** (Sterling on [PR 339](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/339): "B and C
   both now", "Yes, year one", "Three bars on both"; [`tensile-bars.md`](tensile-bars.md) §5.3 and §10). The specimen is E8/E8M's
   sub-size flat bar, three a build, flat and upright, and the small plates stay for small atomization batches and density cubes.
   This run drew it into the model (PR 266):
   - **B3, three flat bars:** a 112 × 51 mm module that fills a 119 × 100 mm floor port with its own plug and flange. The round
     modules seal in a 6061 insert in the same port. The lid stack opens to Ø88 under Edmund's Ø100 × 5 mm window (#29-606) and a
     Ø100 cover slide, and B3 takes the L reservoir with a 70 mm outlet insert and its own 80 × 37 mm field-stop slot.
   - **C, three upright bars:** the M50C, an M50 with a 110 mm stroke, on THK's KR2602A-0160. One 161 mm rod serves every
     module, and the frame stands 140 mm taller (719.6 mm over the tray, inside Kardex's published 727.5 mm and over the Modula
     bay's 695 mm).
   - **The swaps:** S25, M50 and L75 still swap in, each with its own field stop and reservoir. Their smallest loads are S25
     26 g, M50 70 g, L75 138 g, B3 187 g and the M50C about 520 g (517 g dosed for a 107 mm build: the M reservoir five times
     over, or a side reservoir, BOM R2).
   - **B3's way in and out:** by hand, between campaigns. B3 has no zero-point arms (four M4 screws from below hold it), and
     its 132.5 mm body can't drop past the zero-point clamps' plates, so for a B3 campaign a person unbolts the two clamps
     (two posts each, and the release-air tube at its push-in elbow). The Z flange's and bracket's front edges moved back
     behind the port's rebate, and B3's path runs 1 mm to +x of the round modules', clear of the outlet's KF-25 flange.
     With those, `interference.py`'s module sweep is clear for B3. See
     [What the tensile-bar modules moved](#what-the-tensile-bar-modules-moved-2026-12-09). **Since D8** the clamps hang
     44 mm lower and B3 has arms of its own: the robot swaps it, and only the round modules' port insert is changed by hand
     ([D8](#d8-2026-12-09-the-window-b3-by-robot-no-prc-optics-or-control) item 2).
5. **Who are the LSO and EHS contacts?** Needed for the laser registration and the NFPA 484 dust hazard analysis, and before
   any laser is bought. PR 294's `day0/` folder has the requests drafted; they need a BYU account and a person to send them.
   The export-control office is a third contact (item 14).
   **Decided on 2026-12-09 (Sterling: EHS "already approved the aluminum stuff"; "Not sure who is the laser safety
   person").** EHS has approved the aluminum work; the person is not named here. BYU's Laser Safety program belongs to
   Risk Management and Safety (RMS); its program page ([risk.byu.edu/ehs/shp/laser-safety](https://risk.byu.edu/ehs/shp/laser-safety))
   asks for a BYU sign-in, but RMS's public "Who should I contact?" page lists a program manager for laser, radiation and
   laboratory safety in its Academic and Laboratory Safety office, and RMS's contact page gives the office's main line
   (801-422-4468) and risk_mgmt@byu.edu (both read 2026-12-09 from BYU's network). The office and that route go into PR
   294's `day0/` laser request, on PR 294's branch, so the change is listed in
   [`drafts/pr294-changes.md`](drafts/pr294-changes.md) for a later ping there. Nobody was contacted.
6. **Which week is go/no-go, and are README §5's criteria the right ones?** The criteria were written for the engraver route.
   If FT-1 is first (item 1), the natural point is FT-1's first coupons: continuous tracks and dense cubes there are the
   evidence for finishing this machine, and their absence is the case for a commercial unit.
   **Decided on 2026-12-09 (Sterling: "No go/no-go").** The lab builds its own machines. README §5 now runs FT-0, FT-1
   and this machine's phases with no go/no-go week and no commercial unit to fall back on; FT-1's first coupons still
   feed this machine's open questions (item 1).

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

14. **~~Monitoring stays open-loop~~ The machine is closed-loop capable** (reversed 2026-12-09; README
    [§3.8](README.md#38-in-situ-monitoring-closed-loop-capable), [`monitoring/closed-loop.md`](monitoring/closed-loop.md)).
    The 2026-12-05 rule (issue 305) left closed-loop control out, because it is the fourth element of ECCN 2B910 and the
    machine has the other three: a laser, inert gas and co-axial sensors. Sterling confirmed that rule on the morning of
    2026-12-09, then reversed it the same day: "Assume we'll move to closed loop control and have the ability to do that as
    soon as we have the appropriate sensors installed. We may not necessarily prioritize that, but we will have the
    capability. By extension, we should also be planning for sensors that would allow said closed loop control."
    **Decided:**
    - The software is designed to change the laser power, the scan path or the settings during a build, in three modes a
      person turns on one at a time: supervised, layer to layer, within a layer. Open-loop stays the default.
    - The laser safety chain stays outside the software. A person controls a closed-loop enable key switch, whose relay sends
      the recipe straight to the laser when the key is out, a hardware power ceiling, and a limits envelope signed before each
      build.
    - The sensors, the control hardware (BOM option line T6, qty 0), the checks before machining and FT-1's share are in
      `closed-loop.md`.
    - With closed-loop control the full machine meets all four elements of 2B910. What that does and doesn't mean is in
      `closed-loop.md` §6. The question to BYU's export-control office is rewritten for it
      ([`drafts/export-control-closed-loop.md`](drafts/export-control-closed-loop.md)), for Sterling to send before the
      coaxial sensors or T6 are ordered. Nobody has been contacted.
    - [`monitoring/sync-and-data.md`](monitoring/sync-and-data.md) §4.3 still doesn't let the supervisor move on to the next
      layer by itself after a stop. Holds, stops and hazards are the same in every mode.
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
    **Decided on 2026-12-09: 20–63 µm, with a question** (*"do people do a lower threshold sieve? If so, i.e., if this is
    important for qualification, add that in"*), **answered the same day** in [`powder-spec.md`](powder-spec.md). Two passes
    answered it, D5's and PR 340's (issue 337, Edison and a manual search, as Sterling asked: *"For PSD, use Edison and
    manual search"*), and they are folded into that one file. The fines *limit* is part of qualification: NASA-STD-6030
    (Table 9 d) and MSFC-SPEC-3717 require explicit weight-percent limits on fine and coarse particles in the powder
    specification. The *step* that removes them is not. Ours: ≤ 5 wt% over 63 µm by sieve, ≤ 5 vol% under 20 µm by laser
    diffraction, O ≤ 0.10 %, H reported; size, O and H on every run before runs are blended; flow and density on every lot,
    in the glovebox; a lot that fails goes to development builds, and an ultrasonic sieve is bought only if failures become
    routine. The lot checks are BOM line P4 (qty 0: a $4,000–6,000 kit and about $500 a lot). The confidential GKN sheet
    D5's pass had quoted is gone; other suppliers' public sheets stand in for it.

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
| 14 | issue 305; Sterling, 2026-12-09; README §3.8; [`monitoring/closed-loop.md`](monitoring/closed-loop.md) |
| 15 | this fold's BOM reconciliation ([`analysis/out/audit/bom-reconcile.md`](analysis/out/audit/bom-reconcile.md)) |
| 16 | PR 281 ([`monitoring.md`](monitoring.md)) |
| 17, 18 | this fold ([`modules.md`](modules.md) §3.1) |
| 19–21 | byu-vcl PR 318's integration plan |
| 22 | README §7, questions 3, 5 and 6 |
