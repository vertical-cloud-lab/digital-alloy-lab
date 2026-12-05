# Open decisions for Sterling, in one list (2026-12-05)

For [PR #266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266) (issue #260). Sterling asked for every open
decision in one place: round 6's seven, the README's four, new or used laser, and which machine is built first. Those are items
1–13. Items 14–22 are decisions that came with the PRs folded in today, or that this fold surfaced. Each item gives the choice,
what waits on it, and what I would pick. The picks are mine: nothing here has been decided, built, quoted by a shop, or reviewed
by BYU's Laser Safety Officer, EHS or export-control office.

**BOM total: $87,290 – $174,507** (66 lines, [`bom.csv`](bom.csv); the low end takes the cheapest listed option on every line and
the high end the premium one). At the design's spec it is $124.5k all new, $81.0k–86.7k with the laser chain and the other large
items bought used, and $77.7k–83.4k with cheaper same-spec catalogue parts as well ([`cost-scenarios.md`](cost-scenarios.md), on
listings re-read on 2026-12-05).

| # | Decision | Waits on it | My pick |
|---|---|---|---|
| 1 | Which machine is built first: the fast track (PR 294) or this one | every order and the shop's time | the fast track's FT-1, with the used laser chain |
| 2 | New or used laser | the schedule (12–15 weeks new, about 1 week used) and about $20k | used, tested inside its return window; keep IPG's quote open |
| 3 | Is a PRC laser acceptable on the funds? And a used one? | items 1 and 2 | ask the funding office now; it decides item 2 |
| 4 | Which plate size do the coupons need: Ø25, Ø50 or Ø75? | which build module is machined first, and whether tensile bars are in scope at all | Ø50 first; settle the tensile specimen with whoever tests |
| 5 | Who are the LSO and EHS contacts? | the laser registration, the dust hazard analysis, every purchase of a laser | Sterling names them; the day-0 requests are drafted in PR 294 |
| 6 | Which week is go/no-go? | whether to finish a build or buy a commercial unit | set it when item 1 is decided |
| 7 | The layer camera's light outside the chamber, behind a new back-wall window | a port in the frame, so before the frame is machined | yes |
| 8 | The upper inlet slot: its own feed, and a larger blower | the blower's order (G4) and the lid's drawing | yes: keep the slot and size the blower for 240 L/min |
| 9 | How the funnel drains the slot's back end | the funnel block's machining | decide in the next run, with the brush |
| 10 | The jar's toggle clamp: a lever the gripper can push, or a powered clamp | whether the robot can empty the jar alone | decide in the next run, with item 9 |
| 11 | The door: keep the fixed, shimmed hinge, or redesign the latches | the door and frame drawings | keep the hinge |
| 12 | A gland plate with no screw in front of the rod end | the gland plates' drawings | accept it |
| 13 | S25's handle: fit it before the rod, or change it | S25's assembly order | fit it before the rod |
| 14 | Monitoring stays open-loop | what the control software may ever do; whether the machine is export-controlled | confirm, and ask BYU's export-control office before the coaxial sensors are ordered |
| 15 | Line L4 now buys a shutter and a beam dump | $1,500 at the low end | keep both |
| 16 | Cut the monitoring ports when the frame is machined, and buy steps 0–6 | two ports in the frame and one in the lid; $9,881–13,365 | cut the ports; buy the steps in order |
| 17 | Who moves powder from the atomizer's pot to a reservoir, and where | the first build with our own powder | a person in the glovebox for now; define it in the next run |
| 18 | The LPBF sieve cut: 15–63 µm (this folder) or 20–63 µm (PR 175) | the sieve order and every spreading number | 20–63 µm, and re-run the spreading numbers on it |
| 19 | Merge PR 331 (the collection cup) and close PR 302 | the cup's parts order | merge 331, close 302 |
| 20 | The fast track's own ten decisions | PR 294 | answer them there |
| 21 | Narration for build animation v5 | the next video run | add it: it was asked for on 2026-11-19 and never done |
| 22 | The README's older questions: the CubXL's scope, and which engraver | nothing, unless the engraver route comes back | drop the engraver; leave the CubXL until item 17 is defined |

## 1. Which machine is built first

**The choice.** [PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294) designs a second, smaller machine
(README [§5b](README.md#5b-the-fast-track-pr-294-is-a-second-machine)). The two compete for the same shop hours and the same
safety reviews.

| | Fast track, FT-1 (PR 294) | This machine (PR 266) |
|---|---|---|
| What it is | a purge box: used IPG 400 W laser, used hurrySCAN 25, RTC4, f = 254 mm lens, two stock stages, one Ø40 mm heated plate | three build modules on a VLM tray, pumped and purged, robot-served, with the monitoring ports |
| Cost | $30.6k–49.8k with its monitoring set | $87.3k–174.5k all new across the BOM's range; at spec, $124.5k all new and $81.0k–86.7k with used majors ([`cost-scenarios.md`](cost-scenarios.md)) |
| First result | first coupons 3.5 to 11 weeks after the orders, set by how the shop is staffed | assembled at 10–11.5 weeks with the laser chain used and the parts split between BYU's shop and vendors; 13–16 weeks with a new laser; commissioning follows |
| Shop hours | 81–166 | 287 |
| Oxygen | 100–1,000 ppm (flow purge, no vacuum) | about 1–2 ppm in theory, a few to tens of ppm at the sensor |
| What it leaves open | builds taller than 15 mm, plates other than Ø40, vacuum, the robot | nothing in scope, but nothing is learned on powder until it is assembled |

**What I would pick: FT-1 first, and keep this machine's long-lead work moving.** What FT-1 buys is either on this machine's BOM
(the laser chain, heater control, O₂ analyzer, safety parts, monitoring set) or becomes its phase 0 spreading rig. FT-1 on real
powder answers questions this design still carries: whether a moving hopper feeds our aluminium powders, the dose factor, the
plate's temperature under dense scanning and which spot size works. The cost of choosing it is shop time: 81–166 h that this
machine's 287 h then wait behind, unless this machine's plates and sheet parts go out to vendors meanwhile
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
10. **The jar's toggle clamp.** The robot removes the jar but can't open its clamp. A lever the gripper can push, or a powered
    clamp, makes the jar fully robot-tended. **Pick: with item 9**, because the overflow is redrawn there.
11. **The door: keep the fixed, shimmed hinge, or redesign the latches to pull inside the bearing** ([`seals.md`](seals.md)).
    With the hinge holding the bottom edge and the latches at about 0.75 kN, the squeeze is 23.6–25.8 % (17.3 % at the worst
    tolerance). **Pick: keep the hinge.** It works in the model; the cost is shimming the knuckles at assembly.
    **New on 2026-12-05, from the MuJoCo re-run:** gravity no longer holds the unlatched door shut (it did up to 11° on
    2026-11-21, when the door was 1.46 kg). Released from closed, the door, now 2.30 kg with what it carries, reaches 1.89 m/s
    at its free edge. Nothing here says what holds it once the latches release: show that the door's rotary actuator does, powered and
    unpowered, or add the damper [`low-profile.md`](low-profile.md) §4.2 asks for. That is the next run's work.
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
17. **From the atomizer's pot to a reservoir** ([`modules.md`](modules.md) §3.1). Nothing defines it: the container, the gas,
    the sieve, the drying, the funnel, the balance and the lot record. Of what the step needs, the BOM has only the glovebox.
    **Pick: a person in the glovebox for the first builds**, with the step written out and its small parts priced in the next
    run.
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
