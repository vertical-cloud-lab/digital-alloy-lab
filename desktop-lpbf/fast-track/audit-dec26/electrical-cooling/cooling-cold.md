# FT-1 audit, Dec 26: cooling, cold pass

Written on 2026-12-28 before opening any earlier review (`shop/rubber-duck-dec18.md`, `shop/duck/`, the
assumptions audit, the ablation study, the scan controller's system review). Where a design file says "changed by
the Dec 19 rubber-duck, section 5", I read the design file and not the review. The comparison with the earlier
reviews comes later, in the main report.

**What was audited.** FT-1's cooling as it would be ordered on Jan 4: a TEYU CW-6000 (or the CW-5200 fallback)
feeding a Procon booster pump with an external relief valve, the laser alone on the booster's line with a Gems flow
switch, the scan head on a needle-valved branch, and the beam dump on tap water ("loop R").

**Where it is written down.**

| Branch (commit) | File | What it describes |
|---|---|---|
| PR 294, `claude/desktop-lpbf-fast-track` (499a3a4) | `shop/jan4-changes/cooling.csv`, `cooling/layouts.py`, `cooling/out/layouts.md`, the header of `cooling/series.md` | loop R: the current plan |
| PR 294 (499a3a4) | body of `cooling/series.md` | the series loop it replaced (relief at 45 psi, CW-5300DH) |
| PR 500 (7fdcf98) | `install/chilled-water.md` section 0 | an older loop: CW-6000DN, a ball-valve bypass at the chiller, no booster |
| PR 506 (2837a3a) | `wiring/README.md` 3.9, `wiring/out/core-maps.csv`, `field-cables.csv`, `terminals.csv` | the `water` cable for a flow switch in the head's return |
| PR 510 (bda5bdc) | `control/ftctl/supervisor.py`, `config.py`, `cooling/README.md` 2.5 | WATER_OK in software; the hardware string (K6) only with the later building loop |
| PR 505 (59cf1d8) | `procedures/01-receiving.md`, `06a`, `06d`, `06f` | receiving, start order, hazards |

All five branch heads match the commits listed in the task.

**How.** I read the files above, wrote two checks of my own (`checks/cooling_hydraulics.py` and
`checks/cooling_thermal_circuit.py`, results in `checks/out/`; the second look at the end added
`checks/cooling_second_look.py`), and read makers' documents where the runner was let
in. Each number is labeled: *sheet* (a maker's document I read), *repo* (the design's own value, not re-derived),
*calculated* (my scripts), *estimate*, or *suspected*.

## Findings, in rank order

| ID | Rating | Finding |
|---|---|---|
| C1 | **must-fix** | One hand-set relief valve is all that stands between the booster and the laser's 3.5 bar limit. The pump's own relief is set to 17 bar and cannot be set under 10 bar, and the motor holds 6 bar all day. Nothing says to set the external valve before the laser is connected. |
| C2 | should-fix | The booster's start interlock can lock itself out: the booster runs only while the chiller reports no alarm, and a stopped booster of this type blocks the chiller's flow. The lockout procedure's power-up order is the one that would do it. A ten-minute bench test settles it; a push button or a check valve cures it. |
| C3 | should-fix | The used laser's water circuit gets no pressure test on arrival. It traveled from west Texas to Utah in late December; the receiving step only looks for "dry". The first water it sees would be at 2.4 bar with the return window nearly closed. |
| C4 | should-fix | Loop R has no drawing, no wiring and no commissioning steps of its own. The wiring, the supervisor's texts, the budget rows and the procedures each describe a different, older loop. Its joints are one $150 line with no part numbers (retry run: joint by joint in `cooling-joints.md`). |
| C5 | should-fix | The flow switch proves 1.2 to 2.3 L/min, which is 35 to 65 % of the laser's 3.5 L/min minimum, and it acts only through software, only while armed. Everything above that rests on the laser's own over-temperature trip, which nobody has read from this laser's manual yet. |
| C6 | later | If the chiller stops chilling while its pump runs, the water passes 25 °C in 2 to 3.4 minutes at full power, and the chiller's own alarm, at the 10 K default the seller's CW-5200 manual gives, stays quiet for 7 to 11 minutes. |
| C7 | later | The CW-6000 at the chosen seller may be a 220 V unit (two search summaries; the seller's store names the voltage on its CW-5200 and not on its CW-6000), though the retry run found it listed as available, not sold out; the repo already makes the order wait on the seller's word. The CW-5200 fallback carries 60 to 97 % of its nominal rating at 400 W continuous. |
| C8 | later | The dump's flow switch (L11) has no input to land on, and the dump's tap-water hoses bring an unlimited supply into the process box. |
| C9 | later | The booster takes 9 L/min through the chiller's own pump. The CW-6000's small pump leaves 0.06 to 0.44 bar at the booster's inlet; the CW-5200's smallest leaves -0.21 to +0.01 bar, at Procon's limit. |
| C10 | later | Water chemistry is undecided: the inhibitor is on hold, the head's wetted metal is unread, and the vane pump's carbon fines go straight to the flow switch and the laser. |
| C11 | later | Small corrections to the parts' data: the power relay's control range and missing motor rating, the motor's self-resetting protector, one receptacle for two plugs. |
| C12 | later | (Added in the retry run.) The head gets about 1 L/min, a fifth of SCANLAB's typical 5 L/min, and must stay under its 4 bar; under 1 K of warming at FT-1's power. |

### C1 (must-fix). The booster can put 1.5 to 4 times the laser's rated water pressure on it after one mistake or one stuck part

**Place.** `shop/jan4-changes/cooling.csv` rows A36 (Procon 113A140F31BA 250), A37 (Marathon 4725) and A39 (Aquatrol
55B-50, "set to 35 psi"), on 499a3a4; `cooling/layouts.py` (`relief()` and the "Dead-headed" line of
`out/layouts.md`); `cooling/series.md` ("Procon's own internal relief is for transient overpressure only, so the
external one is required").

**What goes wrong.** The booster is a positive-displacement pump: it moves 8.8 L/min whatever the pressure. The
laser's line takes 3.6 to 5.9 L/min, so the external relief valve carries the rest all the time, and it alone sets
the pressure. The design's worst case ("a blocked laser line reads 2.6-2.9 bar") assumes that valve works and is
set right. If it is not:

- **As delivered.** Aquatrol's part number ends in the set pressure, so a 55B-50 arrives set to 50 psig (*sheet*,
  the maker's page; its catalog says to "specify series, size ID, & set pressure" when ordering). At 50 psi the
  laser's inlet runs at 2.4 to 3.1 bar, inside the window, but reads 3.7 bar if its line is blocked (*calculated*,
  table I). With the flow switch and meter moved to the return, as C5 suggests, it runs at 3.3 to 3.7 bar, over the
  3.5 bar limit at the top (table H). So the
  valve has to be set, and it is set by hand under a hex cap, on a spring that sellers give as 0 to 100 psi and
  the maker's catalog as good to 200 psi. Turned the wrong way, it goes to the next row.
- **Not opening** (set to its stop, stuck, or its return hose kinked or valved off), with the laser's line clear: the
  whole 8.8 L/min goes through the laser and the head. The laser's inlet reads 3.0, 5.3 or 8.0 bar for a laser whose
  own drop is 0.6, 1.2 or 2.0 bar at 3.5 L/min (calculated; table C in `checks/out/cooling_hydraulics.md`).
- **Not opening, and anything downstream shut:** the pressure climbs until the pump's own relief opens (it cracks
  about 50 psi under its 250 psi setting, Procon says) or the 1/4 hp motor stalls, at about 10 to 15 bar (tables D
  and E).

The motor does not limit any of this in time. Procon's horsepower table puts the 140 GPH pump at 0.25 hp, the
motor's rating, at about 86 psi (6.0 bar), so the motor holds 6 bar indefinitely without tripping (*sheet*, table
E).

The pump's own relief gives no protection here. Procon's model-number matrix reads "BA 250" as valve type B (solid),
spring A (151 to 250 psi), set to 250 psi (*sheet*). Spring A cannot be set under 151 psi (10.4 bar). Procon's
catalog adds that its relief valves "protect your pump against only short periods of over-pressure" and that the
setting must not be tampered with (*sheet*). The 0-60 psi gauges would be pegged, so nobody could read how high it
went. If the acrylic flowmeter sits before the laser it sees 4 to 9 bar in the second case (table C's tee pressure). In
the laser's return it would not (C5). *Added in the retry run, from the makers' sheets (`cooling-joints.md`, section
3):*

- **The gauges.** Their over-pressure limit is 75 psi (5.2 bar, ProSense). At the laser's inlet the second case
  reads 5.3 or 8.0 bar in two of its three rows, which damages that gauge as well as pegging it.
- **The flowmeter.** McMaster rates it 150 psi (10.3 bar) at 70 °F. It holds in the second case, but not at the
  top of the third.
- **The hose joints.** Parker rates its clamped brass barbs, the loop's usual hose joint, to 150 psi too. At the
  top of the third case, a hose can come off its barb on the pressure side and spray the bench.

**How bad is it?** I can't say that this laser would leak at 5 to 8 bar. Its label gives 3.5 bar, it is 11 years
old, and a leak inside its chassis would end it. I rate this must-fix because the rule is "could damage the laser"
and the fix costs about $50 and one written step. Someone weighing it by likelihood alone could fairly call it
should-fix.

**The arrangement itself is sound.** A chiller maker's service manual for the same family of Procon pumps
(NESLAB's "PD Pump Systems") describes exactly this: an external relief on the discharge for "primary pressure
control" and the pump's internal relief as "a safety feature", adjusted in a set order. The difference here is that
the internal relief sits at five times what the load can take.

**How I know.** *Sheet:* Procon "Series 1-6 Rotary Vane pumps - Model Number Matrix" (the copy the repo's PR 500
cites, read again for this audit); Procon's pumps catalog (the capacity and horsepower table, the relief valve
text); Aquatrol's Series 55 page. *Calculated:* `checks/cooling_hydraulics.py`, my own model of the pump, the
relief, the laser's line and the head's branch. *Estimate:* the motor's breakdown torque. The relief's rise with
flow I first swept from 10 to 50 % (tables A to C). I then found the maker's capacity table: the Series 55 passes
5.7 GPM at a 30 psi setting and 6.5 GPM at 40 psi, both at 25 % over (*sheet*, Aquatrol's 2014 catalog, page 16).
The booster's whole flow is 39 % of that, so the rise is about 10 %, the low end of my sweep (table I). I first
estimated the motor's limits from an assumed pump efficiency (table D), then found Procon's table and worked them
again from it (table E): 5.8 to 8.0 bar against 6.0 bar at rated power, 9 to 19 bar against 10 to 15 bar at stall.

**What is fine.** With the relief working at 35 psi the loop sits inside IPG's window over every case I swept: 3.6
to 5.9 L/min at 1.7 to 2.6 bar at the laser, and 2.6 to 3.5 bar with the laser's line blocked (tables A and B). With
the maker's capacity figure it is 3.6 to 5.7 L/min at 1.7 to 2.2 bar, and 2.6 bar blocked (table I). That agrees
with the design's own figures, and the valve is big enough: it works at a tenth to a fifth of its rated flow.

**Smallest fix.**

1. Write the setting order and follow it: build the booster, relief, gauge and a hose loop with a ball valve in
   place of the laser. Run it, set the relief to 35 psi on the gauge, then close the ball valve and read the
   dead-head pressure. Connect the laser only if that reading is under 3.3 bar. Then cap and tag the relief.
2. Add a second relief of the same kind (about $50, same seller) teed in beside the first and set to about 42 psi,
   so that no single valve can fail the laser. With the first stuck shut, the second holds the laser's inlet at 2.1
   to 2.6 bar, and a blocked line at 3.1 bar (table I). Ask whether the seller can supply them set by the maker to
   35 and 42 psi, so that neither rests on a hand setting alone. Give the second valve its own return hose, with
   no valve in either return, so that one kinked or closed return cannot shut both. A pressure switch at the
   laser's inlet that drops the booster's power relay does the same job, and does not share the returns at all.
3. Or buy the pump with a low internal setting. Procon's catalog offers relief settings from 60 psi, and from
   30 psi "on certain models"; in the matrix that is spring D, 30 to 59 psi, which the solid valve (B) may have, so
   the code would end "BD" in place of "BA". The stocked beverage pump is the 250 psi one.

4. *(Added in the retry run, Dec 29.)* The scan head is on the same pressurized line. SCANLAB's series sheet
   limits its water to under 4 bar ("p < 4 bar"), and in the stuck-relief cases its tee is at 4 to 9 bar. Put the
   head's needle valve on its inlet side, with nothing in its return, so the head stays near its return's pressure
   whatever the tee does (details under "The head" in the checked list), and draw it that way on C4's page.

**Who and when.** Sterling: add the second relief (and a spare ball valve) to the Jan 4 list. Whoever commissions
the loop: step 1 before the laser's first water (about Jan 12).

**A second, independent confirmation.** (a) Read the relief setting stamped on the pump's nameplate or acorn cap
when it arrives; (b) ask the pump's distributor what "BA 250" means on this stock number (Sterling's call; these
runs don't contact vendors); (c) a second reader decodes "113A140F31BA 250" against Procon's Dwg 2033 without my
reading in front of them.

### C2 (should-fix). The booster's interlock can lock itself out at start

**Place.** `shop/jan4-changes/cooling.csv`, the IoT Power Relay row: "The booster's motor plugs into a normally-off
outlet. The input comes from the WATER_OK loop after the chiller's closed-when-OK contact" (499a3a4). PR 505
`procedures/06f-lockout-tagout.md` line 156: "re-energize: the chiller first (E5), then the cabinet and the stages
(E2 to E4), the laser last" (59cf1d8).

**What goes wrong.** The booster gets power only while the chiller's alarm contact is closed. TEYU's manual lists a
blocked water loop, a water shortage and a failed pump (all alarm code E6), the temperature alarms and a power failure as
causes that open that contact (*sheet*, the table's cells partly garbled in my copy). With the booster stopped, the
only path for the chiller's water is through a stationary vane pump and then the laser's line. Procon's catalog
says which pumps pass water when stopped: those with its "by-pass" relief valve, which "permits fluid flow from the
inlet to the discharge of the pump when the pump is not operating" and is "available only on brass pumps - Series
1, 2 & 4" (*sheet*). The pump on the list is a stainless Series 3 with the solid valve (code B), so it should be
taken to block the line, apart from leakage past its vanes. The chiller then alarms on no flow, the contact opens,
and the booster can never start. The loop works only if the cabinet's 24 V is already on when the chiller is
switched on, and only if the chiller waits longer before alarming than the relay and motor take to start. After any
later flow alarm (PR 500 cites TEYU's manual for air bubbles tripping it on a first run) the booster would stay off
until someone cycles the chiller. The lockout procedure's order, chiller first and cabinet second, is the order
that fails. The cost is a day or two of confusion at commissioning, and then a habit of moving the booster's plug to
the always-on outlet, which removes its dry-run stop: Procon allows two minutes dry (*sheet*).

**How I know.** *Sheet* for the pump blocking the line and for the alarm's causes; *suspected* for the outcome,
because two things I could not read decide it: how much leaks past a stopped pump's vanes at about 1 bar, and the
threshold and delay of TEYU's flow alarm. The rating is borderline: the cost is days, not a week.

**Smallest fix.** A bench test the day the chiller and booster arrive (ten minutes, no laser: chiller on first,
then the 24 V; then the other order; then pull the booster's plug and put it back). If the booster starts every
time, write the power-up order into the procedures and stop there. If it locks out, there are three cures. Put the
first two on the Jan 4 list (about $20 together) so that the test does not cost a second order.

- **A momentary push button** across the chiller's contact at the power relay's input. Held for a few seconds, it
  starts the booster, the flow clears the chiller's alarm, and the contact takes over. A stopped booster still stops
  the flow, so the flow switch still sees it.
- **A 3/8 in. spring check valve** piped around the booster from its suction to its discharge. The chiller's pump
  then moves water through the laser's line before the booster starts, and the valve shuts once the booster makes
  pressure. No one has to press anything. The cost: if the booster's motor trips, the chiller's pump alone gives
  the laser 1.9 to 5.2 L/min (54 to 149 % of IPG's minimum, depending on the chiller's pump and the laser's drop),
  and the flow switch stays closed in 12 of my 15 cases (*calculated*, table G of
  `checks/out/cooling_hydraulics.md`). The flow switch would no longer report a stopped booster.
- **Procon's own way**, a pressure switch at the booster's suction that "will shut the pump motor off" (*sheet*,
  its piping layout), as the power relay's control. It suits only a chiller pump that holds the suction well above
  zero: on the CW-6000's small pump I get 0.06 to 0.44 bar (C9), too little to switch on.

**Who and when.** Sterling, Jan 4 list (a push button and a check valve); the commissioner, on arrival.

**A second confirmation.** The bench test above is the confirmation. On paper: TEYU's manual for the flow alarm's
threshold and delay, and Procon's literature for flow through a stopped pump.

### C3 (should-fix). No pressure test of the used laser's water circuit on arrival

**Place.** PR 505 `procedures/01-receiving.md`, the L1 row (59cf1d8): "the water circuit dry (no ice damage after
winter freight) ... Ask the seller to drain the water circuit before shipping". `parts.csv` L1 (499a3a4): a 30-day
guarantee from delivery.

**What goes wrong.** The laser was bought on Dec 18 and is due on Dec 28, so it traveled from west Texas to Utah in
late December. If the seller left water in it, a cold plate or tube may have split. A look at the ports cannot show
that. The first real test would then be the loop's first fill, at 2.4 bar, with the chiller due about Jan 8 to 19
and the return window closing about Jan 27 to 30. A split plate found then leaks inside the chassis, and it is
found late or after the window.

**How I know.** *Measured on the files:* the receiving step is a visual check. *Suspected:* I don't know whether the
seller drained it or what temperatures the crate saw.

**Smallest fix.** The working day after it lands, before any water: let the crate stand at room temperature for a
day, then cap one water port, put a tee with a gauge and a valve on the other, fill with dry air or nitrogen to
2 bar (under the 3.5 bar rating), shut the valve and watch the gauge for 15 minutes. A fall means a leak: stop and
tell the seller inside the window. Parts: two fittings for the laser's ports (read on arrival), a 0-60 psi gauge
(two are already on the list) and a hand pump or regulated air.

**Who and when.** Whoever unboxes the laser, Dec 29 to Jan 5.

**A second confirmation.** Ask the seller whether the circuit was blown out (Sterling's call; these runs don't
contact vendors); or look for water when the port caps come off. *(Retry run, a second search:)* across PRs 294, 500, 505, 506, 508 and 510 the only
water pressure test is the building skid's (`cooling/README.md` §2.7, step 1), with the laser and the head valved
off; the Jan 4 list's planning note ("the cooling loop filled, leak-tested and run in", `shop/jan4_list.py`) is
a test with water, after the chiller arrives.

### C4 (should-fix). Loop R is not drawn, wired or given commissioning steps anywhere I could read; four branches describe four loops

**Place and what I found (measured on the files).**

- **The loop itself.** Outside the Dec 19 review note, loop R exists as a docstring in `cooling/layouts.py`, a
  paragraph at the top of `cooling/series.md` and the notes column of `shop/jan4-changes/cooling.csv` (499a3a4).
  There is no diagram that shows the order of strainer, booster, relief tee, head tee, switch, meter and gauges, and
  no commissioning list. The fittings are one line, A41, "$150, estimate", with no part numbers.
- **PR 500 (7fdcf98),** `install/chilled-water.md` section 0, is the only commissioning procedure. It is for a
  CW-6000DN with a ball-valve bypass and no booster ("close the bypass slowly until the chiller's front-panel gauge
  reads 2.5 bar"). None of its pressure steps apply to loop R.
- **PR 506 (2837a3a)** wires one switch: `water`, "Head cooling-water flow switch (H-03), in the return hose at the
  bench's front right", cut to 2,000 mm for a need of 1,961 mm. Under loop R the switch is on the laser's supply
  line, the head has no switch, and three more runs are needed that are in no cable list: a two-core lead to the
  chiller's alarm port, the control wire to the booster's power relay, and that relay's 0 V return. The README
  says "X3 has no free position and the cabinet no spare gland". The order in the string matters too: the relay's
  control must be taken between the chiller's contact and the flow switch. Taken after the switch, the booster can
  never start, because the switch closes only on the booster's flow. No drawing shows the order.
- **PR 510 (bda5bdc)** raises "scan head cooling water flow lost", and its `now_set()` is "the TEYU CW-6000DN".
- **PR 505 (59cf1d8)** has the chiller as a CW-6000DN at 17.4 A, checks "the head's flow switch made", and says "A
  chiller leak: the laser stops on its flow switch".
- **The budget** (`budget-35k/adds.csv`, 499a3a4) still has A39 "set to 45 psi" and A40 "into the laser's hardware
  interlock through a relay"; no such relay is on any list, and the wiring lands the switch on a Pi input.

**What goes wrong.** Whoever builds the loop in the week of Jan 11 has to assemble it from a spreadsheet's notes
column, and the cabinet will have been wired a week earlier for a switch in a different place. The likely cost is
days of rework at commissioning, and a wrong assembly is how C1 happens.

**Smallest fix.** One page before Jan 4: a diagram of loop R with every tee, valve and gauge in order; the fittings
by part number (`cooling-joints.md` has the joint table to start from); the three extra runs and where each lands; and the commissioning order (C1's step 1, C2's
power-up order, the chiller's settings from C6). Then point the four branches at it.

**Who and when.** A Claude run on the cooling thread, before the Jan 4 orders; Sterling to approve the fittings.

**A second confirmation.** Search the four branches for "booster", "Aquatrol" and "FS-380": I found them only in the
files named above.

**The joints, one by one** (added in the retry run; the full table, with each port's source, is in
`cooling-joints.md`). The Jan 4 list names the loop's parts but almost none of what joins them. Every adapter, nipple,
tee and clamp of the chiller loop is inside A41's $150. The barbs and tees that the list does name (B0305, B0306,
B0309, A34) are all the dump's. Port by port (*sheet* for each port, *measured on the files* for the list):

- **The chiller.** Its ports are Rp 1/2 (BSP, female), as A41 says. A 1/2 in. NPT part has the same 14 threads per
  inch, so it starts by hand and then leaks. Name 2 x R 1/2 male x 3/8 in. NPT female adapters.
- **The strainer, the booster and the relief.** The strainer and the booster are both 3/8 in. NPT female, so they
  need a nipple between them. The booster's outlet needs a nipple and a 3/8 in. NPT female tee for the relief's male
  inlet, and the relief's 1/2 in. NPT female outlet needs a 125HBL-6-8 barb.
- **The flow switch and the flowmeter.** The FS-380 168433 has male ends, and Gems calibrates it "with units in
  horizontal position". The flowmeter has polypropylene female ports and mounts vertically, flow up. So they join
  through a street elbow, not nose to tail. The meter's plastic threads take tape and no force.
- **The gauges.** The two are 1/4 in. NPT male and have no tees. Add 2 x 2203P-4 and 4 x 125HBL-6-4, the same
  pattern as the dump's thermocouple tees.
- **The head.** Its push-ins are still unmeasured, and the only tube on the list is 6 mm (B0084). The head was due
  Dec 28, so measure them on arrival.

That comes to about two dozen parts and as many clamps: about $200 at the list's own barb prices (*estimate*). A41's
$150 also has to buy 20 ft of hose ($80 at B0313's price), the needle valve, the spinner and the motor's cord set, so
it is probably $200 to $250 short (*estimate*). Each missing part costs no more than a hardware-store trip, except the
BSP adapters, which local stores may not stock (*suspected*). So this belongs on C4's page and the Jan 4 order, not
in a finding of its own. The helper also counted one M25 gland for the dump's two hoses. That was wrong: B0091 is a
pack of five, and the CAD draws two glands.

**A first sketch, to start that page from** (added after the comparison with the earlier reviews). This is the order
that `checks/cooling_hydraulics.py` assumed, read from the change list's rows, with this audit's changes marked.
It is not a design: every position needs the cooling thread's agreement, and the fittings are not chosen.

```
chiller OUT (Rp 1/2)
   |
   +-- compound gauge                                   [add: C9]
   |
 Y-strainer, 100 um
   |
   +----------------------------+
   |                            |
 Procon booster           spring check valve            [add: C2, only if the bench test shows a lockout]
 (motor on the power            |
  relay's switched outlet)      |
   |                            |
   +----------------------------+
   |
   +-- relief 1, set to 35 psi -------------> chiller IN
   +-- relief 2, set to about 42 psi -------> chiller IN        [add: C1]
   |
   +-- needle valve -- spinner -- scan head -> chiller IN       (about 1 L/min; the valve before the head)
   |
 gauge at the laser's INPUT (0-60 psi)
   |
 LASER
   |
 gauge at the laser's OUTPUT (0-60 psi)
   |
 flow switch (FS-380), then the flowmeter               [move: C5; the list says only "the laser's own line"]
   |
 chiller IN
```

`cooling/layouts.py` also names a back-pressure valve after the laser. Its own note says that is needed only on
a chiller's own pump, so it is not in the sketch; no such valve is on the Jan 4 list.

The water string, in the same way: +24 V, then the chiller's alarm contact (closed while healthy), then a tap to
the power relay's control input, then the flow switch, then the WATER_OK input. A push button across the
chiller's contact is C2's first cure. The relay's control return goes to 0 V. None of these three runs is in
PR 506's cable list.

### C5 (should-fix). What tells the laser that its water has stopped

**Place.** `shop/jan4-changes/cooling.csv` rows A40 and the flowmeter (499a3a4); PR 506 `wiring/out/wire-list.csv`
wires 607 and 627 (2837a3a); PR 510 `control/ftctl/supervisor.py` lines 395 to 403 and `faults.py` line 71
(bda5bdc).

**The path today.** Flow switch and chiller contact in series, to an opto input, to Pi GPIO 2, to `ftctl`, which
raises COOLING_FAULT only `if self.armed`, then stops the list and commands emission off. `faults.py` gives its
hardware action as "-". The scan controller has no water input. The hardware string (relay K6 into both G9SE
channels) is a `later` line with the building loop.

**What it does not cover.**

- **Low flow.** Gems' sheet gives the FS-380 a set point of ±20 % and a differential of up to 20 %, calibrated on
  rising flow, horizontal (*sheet*). The 0.5 gpm unit therefore opens on falling flow somewhere between 1.21 and
  2.27 L/min (*calculated*), which is 35 to 65 % of IPG's 3.5 L/min. The repo gives 1.2 to 1.8. A half-blocked
  line can leave WATER_OK true. So can a stopped booster, if anything lets the chiller's pump push water past it
  (C2's check valve, table G). At 1.2 L/min and 400 W the water leaves the laser 9 to 14 K warmer than it went in
  (*calculated*).
- **No software.** With `ftctl` not running or not armed (bench work on the laser's own controls, S1 and parts of
  S2), nothing reads the switch.
- **Warm water.** See C6.

**What does cover those cases** is the laser's own temperature sensors. PR 500 relies on them ("the laser's own
overheat status (STA bit 1)"), and I expect IPG fitted them, but the 2015 EOS model's manual is not in the repo and
I could not read one. With the flow stopped and emission on, my estimate is 26 to 110 seconds to an 8 K rise in the
laser's cold plates (*estimate*, `checks/out/cooling_thermal_circuit.md` table 1), so software or the laser's own
trip is fast enough if either one works.

**Smallest fix.** No part. (1) Put the flow switch and the flowmeter in the laser's return hose, after the laser.
The parts list says only "the laser's own line", and PR 506's cable already assumes a return hose. There the
switch proves flow through the laser itself, a hose that comes off anywhere before it opens the switch, and the
acrylic meter never sees the booster's pressure. The laser's inlet then reads 2.35 to 2.87 bar, still inside IPG's
window (*calculated*, table H). (2) When the laser's manual is read (Dec 29 to Jan 5), write down its water flow,
pressure, temperature limits and what it does on overheat. (3) At S2, at 10 % power into the dump, stop the booster
and log which trips first and when: WATER_OK, the laser's alarm, or neither. Don't go to full power until one of
them has been seen to work. (4) After the first flow reading, choose the switch that opens nearest above 3.5 L/min
at this loop's real flow; the flowmeter on the list is what makes that possible.

**Who and when.** The person bringing up the laser, at stage S2 (about Jan 13 to 15).

**A second confirmation.** The stage S2 test in (3); and the manual's alarm table. *(Retry run:)* I re-read
Gems' FS-380 page first-hand: 168433 is the 0.50 gpm brass part, "Set Point Accuracy ±20% Maximum", "Set Point
Differential 20% Maximum", calibrated "on increasing flow with units in horizontal position". By hand, 1.89 L/min
±20 % closes at 1.51 to 2.27 L/min and opens up to 20 % lower, from 1.21 L/min: the same 1.2 to 2.3 L/min. It
also has to be mounted level, which the joint table (`cooling-joints.md`) carries.

### C6 (later). The chiller's own alarms as shipped

*Sheet:* TEYU's CW-6000 manual gives the T-506 controller an intelligent mode that follows the room, and says the
T-506H ships in constant-temperature mode at 25 °C. The seller's own CW-5200 manual lists that chiller's
parameters, in two columns of defaults: F0, the set point, 25 °C; F3, the control mode, 1 (intelligent) in one
column and 0 (constant) in the other; F4, the "overheated water alarm", 10 K over the target, adjustable from 1 to
20; F8 and F9, the highest and lowest set points allowed, 30 and 20 °C. I did not read the CW-6000's own defaults.
*Calculated:* if the compressor stops and the pumps run on, the 12 L tank and loop warm at 0.9 to 1.4 K a minute at
400 W, so the water passes IPG's 25 °C in 2.1 to 3.4 minutes (1.2 to 2.0 minutes on the CW-5200's 6 L). An alarm
set 10 K over the set point comes only after 7 to 11 minutes (4 to 6.5 on the CW-5200).

Fix, at commissioning: put the controller in constant-temperature mode (F3 = 0); set F4 to 3, so that the
chiller's contact opens 3 K over the set point; read and record every F-parameter; consider a set point of
23 °C, which centers IPG's 21 to 25 °C against the chiller's ±0.5 K cycling. PR 500's step 8 already sets the mode
and 22 °C. In a cold room the chiller has no heater, so run the pumps until the water reads 21 °C before emission
(the YLR-1000-K sheet I read lists a 20 °C cold-start minimum).

### C7 (later). Which chiller actually arrives

*Sheet:* TEYU's CW-6000 table read today gives the 110 V DH and DI 0.4 to 10.1 A and the DN 7.5 to 17.4 A, as the
repo has it. With the booster's 5.0 A (*sheet*, the motor seller's nameplate table) circuit C carries 15.1 A, 76 % of
20 A, and 22.4 A with a DN (*calculated*). The repo's rule, order only on the seller's word that the unit is a
110 V DH or DI, is right and must hold. Two signs that it may not be one: a reseller's listing of the same seller's
CW-6000 shows a 208-230 V BN model, and a search summary on Dec 28 reported the seller's $1,395 page as sold out (I
could not open the page: HTTP 429). *(Retry run, Dec 29 about 02:00 UTC:* the product page still refuses the runner, but the seller's store
search returns its product data: SKU 400019 reads `"available": true`, with one variant, "Standard", and no voltage
anywhere in its title or text. The same search lists the CW-5200 as two SKUs by voltage, "110v" (400018) and "220v"
(400070), both available. So the sold-out report is not borne out, and the voltage question is sharper: the seller
names the voltage on the CW-5200 and not on the CW-6000.*) If the CW-5200 is bought instead, the loop's 0.85 to 1.4 kW at 400 W continuous
is 60 to 97 % of its 1.43 kW nominal rating (*calculated*); that is enough for LPBF's duty and for minutes-long
power checks, as the repo says, with no margin for a hot room. The seller's CW-5200 manual (*sheet*) gives the
110 V models 4.5 to 6.5 A (11.5 A with the booster), a 6 L tank, hose ports of 10 or 8 mm where A41 assumes the
CW-6000's 1/2 in. threads (3/8 in. hose seals on the 10 mm barb with a clamp, but not on the 8 mm one;
`cooling-joints.md`, J1-alt), and three pumps: 10 m and 10 L/min, 15 m and 16 L/min, 25 m and 20 L/min. It also says
its chillers need 110 V "or in some cases 220V". So the question to the seller, for either chiller, is three
things: the voltage, the full-load current and which pump.

### C8 (later). The dump on tap water

- `cooling.csv` moves the flow switch L11 to the dump's line, "wired to a spare input of C3's 16-input board that
  ftctl's S2 mode requires". PR 506 replaced that board with a 12-input one: ten channels used, two spare, and "No
  GPIO is left" (`wiring/README.md` 2.2 and 2.4, 2837a3a). So the switch has an opto channel but no Pi pin.
- The dump sits inside the closed box on 10 mm push-in fittings, fed from the sink through a regulator. A tube that
  pops off sprays tap water into the box with no limit on volume and nothing to detect it; a switch upstream of the
  break still reads flow. Keep these checks attended with a hand on the tap's valve, keep powder out of the box
  while the dump is in it, stand the dump in a tray, and buy braided hose: the kit says only "vinyl", and plain
  vinyl tube is not made for a closed valve downstream of a regulator.
- Put the kit's ball valve before the dump and leave the drain end open. A valve after the dump puts the
  regulator's pressure on it, and more if a cheap regulator creeps at no flow; the repo gives the Kentek 50 psi.
- January tap water may be colder than the room's dew point (*suspected*; neither is measured). Look for sweat on
  the dump and its hoses, which sit inside the box with the optics.
- *(Retry run, `cooling-joints.md` D3 and D9.)* The kit has nothing that joins its hose-thread parts to the 3/8 in.
  hose: add a GHT female x 3/8 in. barb. The hose through the box's two M25 glands has to be 13 to 18 mm OD to seal:
  801-6 (16 mm) or 3/8 x 5/8 in. braided vinyl, not 3/8 x 1/2 in. (12.7 mm).

### C9 (later). The booster's suction

All of the booster's 9.0 L/min (Procon's table at 50 psi) comes through the chiller's own pump, and Procon's rule
is that the supply to the inlet must be "greater than the pump's flow rating" (*sheet*). Procon does allow up to
6 ft of suction lift, which is -0.18 bar. TEYU's older manual gives the CW-6000's small (H) pump 12 m and
13 L/min; its current table gives 0.05 kW, about 1.1 bar and a "rated flow" of 8 L/min; the seller's manual gives
the CW-5200's smallest pump 10 m and 10 L/min (*sheet*, all three). The pumps' curves are not published, so I
bracketed them (*calculated*, table F of `checks/out/cooling_hydraulics.md`, with a clean strainer):

| Chiller pump | At the booster's inlet, bar gauge |
|---|---:|
| CW-6000, small pump (12 m, 13 L/min) | 0.06 to 0.44 |
| CW-6000, next pump up (25 m, 16 L/min) | 0.77 to 1.5 |
| CW-5200, 30 W pump (10 m, 10 L/min) | -0.21 to +0.01 |
| CW-5200, 55 W pump (15 m, 16 L/min) | 0.34 to 0.83 |
| CW-5200, 88 W pump (25 m, 20 L/min) | 1.04 to 1.78 |

So the CW-6000 works with little to spare, and the fallback with its smallest pump sits at Procon's limit before
the strainer has caught anything. A vane pump cavitates and wears when starved. Fix: ask the seller which pump the
unit has (C7), and put a compound gauge (or the tee for one) on the booster's suction, read at commissioning and
whenever the strainer is checked. If it reads under zero, a short 1/2 in. hose and a 1/2 in. strainer on the suction side
recover most of the 0.2 to 0.3 bar lost there, and a chiller with the larger pump cures it.

### C10 (later). Water chemistry and debris

- The corrosion inhibitor is on hold "only if the laser's manual asks". The scan head is on the same water as the
  brass switch, bronze relief and brass fittings, and I could not read what SCANLAB's cooled parts are made of. If
  they are aluminum, plain distilled water in a loop with copper alloys pits them over months. Read both manuals
  before the first fill and decide then; the inhibitor ships in days.
- The strainer is on the booster's suction. Carbon fines from the vanes therefore go straight to the flow switch,
  which Gems says needs 100 micron filtration (*sheet*), and to the laser. A second strainer or a filter after the
  pump costs about $20.

### C11 (later). Data corrections

- The power relay's maker gives its control input as 3.3 to 48 VDC, polarity sensitive, about 0.2 mA
  (*sheet*, the maker's FAQ); the repo says 3 to 60 V. 24 V is inside both. The maker publishes no motor rating; the
  load here is a 5.0 A, 1/4 hp split-phase motor on a 12 A breaker.
- The motor's overload protector resets by itself (*sheet*). After a trip it restarts on its own if the relay is
  still on.
- *(Retry run.)* The motor's cord set (inside A41) joins the motor's leads somewhere among the water hoses. Make
  that joint in the motor's own terminal box, or a box with a strain relief, and land the cord's green on the
  motor's frame. The seller's page doesn't say how the leads come out.
- Ask Facilities for a duplex receptacle on circuit C: the chiller and the power relay each have a plug.

### C12 (later, added in the retry run). The head's water is a fifth of SCANLAB's typical flow

SCANLAB's series sheet gives the 20 to 30 mm heads "typical water requirements 5 l/min at ∆p < 0.1 bar, p < 4 bar"
(*sheet*); loop R gives the head about 1 L/min through its needle valve (row A41, 499a3a4), on purpose, so that the
laser keeps its 3.5 L/min. At FT-1's power that warms the head's water by under 1 K (*estimate*), so it costs no
damage and little drift. The smallest fix is to write the choice and SCANLAB's figure on C4's page, and to log
TEMPOK and the marks' drift through the first hour at power. The details, and the mirrors' air cooling that loop R
does not provide, are under "The head's water against SCANLAB's own sheet" below. **New.**

## Checked and found fine

- **The operating point.** My own model puts the laser at 3.6 to 5.9 L/min and 1.7 to 2.6 bar, with the relief
  passing 1.9 to 4.2 L/min, over laser drops of 0.6 to 2.0 bar and relief rises of 10 to 50 %. Inside IPG's window
  in every case; the tightest is 3.64 L/min.
- **A blocked laser line with the relief working:** 2.6 to 3.5 bar at 35 psi over my sweep, and 2.6 bar with the
  maker's capacity figure. The change from 45 to 35 psi was right.
- **The relief valve's size and kind.** Aquatrol's catalog lists the Series 55 with its liquid relief and by-pass
  valves and gives it 6.1 GPM at 25 % over a 35 psi setting (*sheet*); the booster's whole flow is 2.3 GPM.
- **The flow switch part.** 168433 is the brass 3/8 in. NPT 0.50 gpm unit, SPST 20 VA, open at no flow, good to
  1,500 psi (*sheet*). At the opto input's 4.9 mA it is far inside its rating. A cut wire, a dead chiller and no
  flow all read as a fault.
- **The chiller's contact.** TEYU lists a power failure among the causes that open it, and rates it under 5 A and
  300 V (*sheet*), so "closed when healthy" exists; which pin pair it is must be found with a meter, as PR 500 says.
- **Circuit C** with a DH or DI and the booster: 15.1 A, and 17.6 A by the rule of 125 % of the larger motor plus
  the other, both under 20 A. If both motors start in the same instant they draw perhaps 60 to 90 A for a fraction
  of a second (*estimate*), under a 20 A breaker's instantaneous trip.
- **The hose** (added by the audit's lead). Parker's catalog 4400, page A-38, read first-hand in a distributor's
  copy: 801 Push-Lok in 3/8 in. (801-6) is rated 350 psi (2.4 MPa), water to 85 °C, smallest bend 75 mm, and is
  "not recommended for applications where extreme pulsation is encountered" (a vane pump's flow is smooth). The
  rating goes with Parker's own Push-Lok fittings (its 82 series): "No clamps or special tools are required".
  Row A41 says "barbs and clamps" with no part numbers, and the barbs that the Jan 4 list does name (Parker
  125HBL and 126HBL, rows A34, B0305 and B0306) are plain brass hose barbs, not the 82 series. Parker rates those
  barbs, with its 97HC worm clamps, "up to 150 psi" (catalog 3501E, section I, read in the retry run), so on them
  the hose's 350 psi does not apply, and C1's stuck-relief cases put 4 to 17 bar on the hose: name the fittings on
  C4's page. The list's hose row
  (B0313) gives 300 psi; Parker gives 350.
- **Condensation.** A 22 °C set point is far above any dew point CB 154 will see in winter. The supervisor's
  warning when no room sensor is fitted is the right level for now.
- **The head.** With the relief working, its branch never sees more than the relief's pressure, under SCANLAB's
  4 bar (*repo*). In C1's stuck-relief cases the tee is at 4 to 9 bar. Where the needle valve sits then decides
  what the head sees: on the head's inlet side it takes nearly all of that drop and the head stays near its
  return's pressure; on the outlet side the head sees all of it. Row A41 does not say which side. Put it on the
  inlet side, as the sketch under C4 has it, with no valve in the head's return, and say so on C4's page.
  Losing the head's flow costs drift, not damage, at 400 W (*estimate*).
- **The head's water against SCANLAB's own sheet** (added in the retry run, Dec 29). SCANLAB's hurrySCAN series
  data sheet, read first-hand: the 20, 25 and 30 mm heads have water connections "for the entrance aperture,
  electronics and galvanometer scanners" as standard, with "typical water requirements 5 l/min at ∆p < 0.1 bar,
  p < 4 bar", and air cooling of the mirrors, "20 l/min at ∆p < 2 bar, clean, filtered air" (*sheet*). So the 4 bar
  limit above is now the maker's figure, not the repo's, and C1's stuck-relief cases (4 to 9 bar at the head's tee)
  exceed it unless the needle valve is on the head's inlet side. Loop R gives the head about 1 L/min, a fifth of the
  typical figure, on purpose: the booster makes 9 L/min in all, and the laser needs 3.5 or more of it. The heat
  the head's water carries at FT-1's power is tens of watts (the servo amplifiers on ±15 V, and stray light on the
  aperture), so 1 L/min warms it by under 1 K (*estimate*: 50 W at 1 L/min is 0.7 K); the head's own drift figures
  are 15 µrad/K and 25 ppm/K. Later: write the 1 L/min choice and SCANLAB's 5 L/min on C4's page, and log TEMPOK
  and the marks' drift through the first hour at power. Loop R gives the mirrors no air, which SCANLAB lists for the
  20 to 30 mm heads; at 400 W on the mirrors' coatings that is unlikely to matter (*estimate*), but if the purge
  gas or the room's air is ever piped to the head's air port, it must be clean and dry. Label: **new** (the flow
  and the air); the 4 bar limit was known.
- **The booster's power relay** (added in the retry run). The Digital Loggers IoT Relay II's own sheet: "The durable
  SPDT control relay is rated at 30/40A, 400,000 operations at 12A resistive"; "Multiple AC loads of up to 12 Amps
  total"; a 12 A thermal breaker; a C14 inlet with a 16 AWG cord for 12 A (*sheet*). The 5.0 A, 1/4 hp motor is
  inside that, and its starting current (several times 5 A for a fraction of a second, *estimate*) is under the
  contacts' 30/40 A. Nothing else is planned on its switched outlets.
- **A short mains dropout** (added in the retry run). The three circuits are separate. If only circuit C drops, the
  water stops with the laser still powered: that is C5 (the flow switch acts only through software while armed). If
  circuit B drops, the safety chain opens and the laser's enable goes with it, and the G9SE wants a manual reset
  after. If everything drops and comes back, the chiller restarts by itself and the booster's start depends on the
  order the chiller and the 24 V return in: that is C2. Nothing new beyond C2 and C5.
- **IPG's numbers.** The YLR-1000-K sheet I read has the same form as the sheet the repo cites: tap or DI water,
  21/22/25 °C "always above dew point", 1.5 to 3.5 bar, a minimum flow.
- **The booster's stock** (retry run, Dec 29 about 02:58 UTC). GovETS still lists the Procon 113A140F31BA 250 as
  "In Stock" with "Lead Time: Ships in 1 days", FNPT intake (read first-hand); several sellers list the Marathon
  4725 in stock (a search summary). Nothing here moves loop R's Jan 12 arrival.

## What I could not check

- **The laser's own manual** (YLR-400-SM-EOS, 2015): its flow, its pressure drop, what it does on overheat, its
  water rules and its fittings. Not in the repo; not found online. C1's limit and C5 rest on a sibling model's sheet
  and on a label photo the repo cites. In the retry run a copy of IPG's YLR-Series user guide (2012) refused the
  runner (HTTP 403), and a YLR-2000 pre-installation guide that a search summary says makes a chiller flow
  interlock mandatory would not load; passed to the safety audit as a lead.
- **How long the Aquatrol 55's metal seat lasts passing 2 to 4 L/min all day.** The maker's catalog names by-pass,
  regulation and continuous relief as uses of its Series 69 and shows the Series 55 on the same pages, with a
  capacity but no life.
- **TEYU's flow-alarm threshold and delay, the CW-6000's own F-parameter defaults, and which pins of the alarm
  port are closed when healthy.** The CW-6000 manual's tables came through scrambled and the port's diagram is a
  picture. The F-parameters in C6 are the CW-5200's.
- **The chiller seller's product pages** (HTTP 429, twice; the retry run read the store's own search data instead,
  C7) and **the motor's real nameplate** (a seller's table only).
- **The strainer's flow coefficient.** I did not read its seller's sheet; table F sweeps the strainer. (The
  flowmeter's rating, which the first pass couldn't read, came through in the retry run: 150 psi at 70 °F.)
- **The laser's water ports and the head's push-ins** (thread and size, or push-in). Neither is in the files.
  A41b and A41 both wait on them (`cooling-joints.md`, section 5).
- **How much leaks past a stopped Procon's vanes** at about 1 bar. (Its dry-run limit, two minutes, I did read:
  the repo has it right.)
- **SCANLAB's water data for the hurrySCAN 25**: the series sheet's flow and pressure are now read (above, retry
  run); the wetted materials are still not. **Kentek's sheet** for the dump.
- **Where the hoses run** relative to the cabinet and the laser's rear panel: no loop R route exists in the CAD.
- **The Dec 19 review's section 5**, by the rule of the cold pass. It may hold loop R's missing details.

## For the other audits

- **Procedures and safety:** `06a-operating-sop.md` (PR 505) says a chiller leak stops the laser through the flow
  switch. On a pumped loop a leak after the switch does not lower the flow at the switch until the tank is empty,
  about 80 seconds at 8.8 L/min (C5's first step helps). There is no leak detector or drip tray on the `now` list,
  and the motor beside the pump is open drip-proof at 115 V.
- **Procedures:** `06f-lockout-tagout.md` re-energizes the chiller before the cabinet (see C2).
- **Electrical (the main session):** the three undrawn runs of C4 and X3's lack of a free position; the dump
  switch's missing Pi pin (C8); a duplex receptacle on circuit C; a ground for the booster's motor through its cord.
- **Firmware and supervisor:** WATER_OK is checked only while armed; the fault text and `now_set()` describe the
  old loop.
- **Orders:** A41's fittings have no part numbers. The Jan 4 list needs a second relief valve, a spare ball valve,
  a push button, a check valve and a compound gauge for the booster's suction: about $120 in all, plus about $20
  for a second strainer after the pump if C10's fines are a worry. If the CW-5200 is bought, the chiller-side adapters change (C7).

## Sources read for this pass

- Procon, "Series 1-6 Rotary Vane pumps - Model Number Matrix": https://mmrc.caltech.edu/Procon/Procon%20Pump%20ID.pdf
- Procon, pumps catalog (three rules, relief valves, Series 3, capacities and horsepower, piping layout): https://www.acomee.com.mx/catalogos/catalogosp/PROCON-PRODUCTS%20PUMPS%20CATALOG.pdf
- NESLAB, "PD Pump Systems" service manual (internal and external relief valves on a Procon pump): https://mmrc.caltech.edu/Procon/Procon%20pump.pdf
- Aquatrol, Series 55: https://www.aquatrol.com/series-55
- SCANLAB, hurrySCAN series data sheet ("06_hurrySCAN"; the technical table's power, water and air requirements
  and footnote 9): read in the retry run from a distributor's copy (Laser 2000) of SCANLAB's own sheet
- Digital Loggers, IoT Relay II spec sheet (2022): https://www.digital-loggers.com/iot2Spec.pdf
- Aquatrol, 2014 catalog, pages 14 to 16 (liquid relief valves; Series 51 and 55 dimensions, ordering and water capacity): https://www.mmcontrol.com/aquatrol/pdf/2014-Catalog.pdf
- Taylor Valve (Aquatrol), brass valve booklet, pages 4 and 5 (Series 69 uses and liquid capacity): https://taylorvalve.com/wp-content/uploads/2026/04/BrassBooklet-Web.pdf
- Gems Sensors, FS-380 series catalog page G-8: https://static.chipdip.ru/lib/176/DOC029176902.pdf
- IPG, YLR-1000-K specification G22-29704 rev 01, section 4 (a sibling model): https://chelyabinsk.rustan.ru/sites/default/files/instructions/ylr-1000-k-specification-g22-29704-rev01.pdf
- TEYU, CW-6000 specification table: https://www.teyuchiller.com/cw-6000-air-cooled-chiller-system-for-co2-laser-system_cl5
- S&A (TEYU), CW-6000 user manual, pages 6, 10, 13 and 14: https://www.manualslib.com/manual/1754721/SAnda-Cw-6000.html
- The chiller seller's CW-5200 operator's manual, pages 18 to 23 (parameters F0 to F9, the alarm contact's rating, the model table): https://bosslaser.com/wp-content/uploads/2025/11/QM-855-913-Boss-CW-5200-Water-Chiller-Manual-001.pdf
- Marathon 4725 as listed by its seller: https://electricmotorwarehouse.com/4725-marathon-1-4-hp-carbonator-pump-motor-1800-1500-rpm-115v-48y-odp-frame-resilient-base/
- Digital Loggers, IoT Relay FAQ: https://www.digital-loggers.com/iot2faqs.html
- Aquatrol 55B-50, sellers' listings (search results; two pages refused the runner) for the 0 to 100 psi range.
- Parker, catalog 4400 US, page A-38 (801 Push-Lok Plus), a distributor's copy: https://www.mecampbell.com/media/pdf/PARKHAE00175_A38spec.pdf
- Retry run, for the joints (`cooling-joints.md` lists the rest of the helper's sources): McMaster-Carr 4350K47:
  https://www.mcmaster.com/product/4350K47/ ; ProSense SS case gauges: https://cdn.automationdirect.com/static/specs/prosensesscbwpressuregauges.pdf ;
  Parker catalog 3501E, section I (brass hose barbs): https://www.wilson-company.com/images/document/FSC/3501E-I.pdf ;
  the pump's listing: https://www.govets.com/procon-510-g2188453.html ; the relief's listing:
  https://jahnda.com/products/adjustable-relief-valve-3-8x1-2-in-50psi

---

## Second look at C1 to C5 (the audit's lead, separately from the pass above)

- **C1, confirmed in substance, three ways.**
  1. I decoded "113A140F31BA 250" from Procon's matrix myself: rotary vane (1), NSF listed (1), Series 3 stainless
     (3), clamp-on (A), 140 GPH, nitrile (F), clockwise with slinger (3), standard clearance (1), valve type B
     (plastic, high temperature, *solid*), spring A (151 to 250 psi), set to 250 psi. Spring D (30 to 59 psi,
     default 50) exists, and the matrix's note 6 does not exclude it for valve type B.
  2. The motor: 8.83 L/min against 6 bar is 88 W of hydraulic power. At the 50 % efficiency of a small vane pump
     that is 0.24 hp, so a 1/4 hp motor does hold about 6 bar all day. This matches Procon's table (0.25 hp at
     86 psi) without using it.
  3. Scaling: a line that drops 0.6 to 2.0 bar at 3.5 L/min drops 3.8 to 12.6 bar at 8.8 L/min. With the head's
     branch taking its share, the script's 3.0 to 8.0 bar follow.

  I keep it must-fix, the only cooling item at that level: the part at risk is the laser, and the fix is one
  written step and a $50 valve. What nobody could confirm is this laser's own pressure limit: 3.5 bar is IPG's
  figure for sibling models and the repo's reading of the label.
- **C2, the logic confirmed; the outcome still rests on a bench test.** The change list's row does take the power
  relay's input "after the chiller's closed-when-OK contact", and PR 505's lockout step does power the chiller
  first. Whether the booster then starts depends on how long TEYU's flow alarm waits, which neither of us could
  read.
- **C3, confirmed.** PR 505 `procedures/01-receiving.md` line 115 is a visual check only.
- **C4, confirmed.** A search of PRs 500, 505, 506, 510 and 556 for "booster", "Aquatrol" and "FS-380" finds them
  in no design file; they are only on PR 294's head (`cooling/layouts.py`, `cooling/series.md`, the change list).
- **C5, confirmed.** PR 510 `control/ftctl/faults.py` line 71 gives COOLING_FAULT as the "flow switch open (Pi
  input WATER_OK) while the laser is armed", and `supervisor.py` line 400 raises it only inside that test.
- Both scripts were rerun and give the saved outputs; the hand checks of C1 are in `checks/cooling_second_look.py`.
