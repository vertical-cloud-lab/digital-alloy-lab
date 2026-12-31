# FT-1's argon: a gas-tight blower, a recirculating loop, and the cheaper once-through fixes (issue 426)

FT-1T3 runs its cross-flow once-through from the cylinder. `fast_track.py` counts 15 std m³ a three-bar build at
86 L/min, which is 1.6 size-300 cylinders. PR 397's gas study then set the T3's nozzle at 100-110 L/min.
Recirculation had been dropped because no gas-tight blower was found. This folder redoes that search, sizes the loop,
prices the cheaper once-through fixes with new CFD where PR 397's didn't answer, sources the argon price, and
compares them all in one table.

Everything here is a hand calculation, a CFD estimate or a published number with its source. Nothing is measured on
FT-1. Argon is in standard m³ (1 atm, 70 °F) at Provo, which is the box's m³ at +10 mbar and 25 °C times 0.844
(`fast_track.t3_std_factor`). A T3 build is `fast_track.py`'s three bars: 4.1 h with the laser on 80 % of it, the purge
to 100 ppm and the cool-down included.

## Short answer

| # | Option (T3, three bars) | Argon a build (std m³) | $ a build, industrial / UHP | Capital | Lead time; weeks added to the first print | O₂ and H₂O at the bed | Safety |
|---|---|---:|---|---|---|---|---|
| A | Once-through as drawn, 86 L/min (`fast_track.py`'s count) | 15 | 240-250 / 360-370 | $0 | 0 | O₂ <4 ppm, H₂O 4-5 ppm | all of it to the exhaust; nothing new to fail |
| A' | The same, as `ftctl` ran it before this change (full flow through the recoats) | 18-19 | 290-300 / 450-460 | $0 | 0 | as A | as A |
| B | PR 397's nozzle at its 110 L/min | 19 | 300-310 / 460-470 | about $500 (PR 397's stack) | about 1 week; 0 if cut with the other parts | as A | as A |
| C | B at 2.0 m/s instead of 2.5 (88 L/min) | 15-16 | 240-250 / 370-380 | $0 | two A/B test builds, after the first print | as A | as A |
| D | B with a 4 mm slot (98-99 L/min) | 17-18 | 270-280 / 410-430 | $0 if cut now | about 1 week | as A | as A; **not recommended**: under 10 % shear margin |
| E | B with a 3 mm slot | 15-16 | 250-260 / 380-390 | about $500 | about 1 week | as A | **rejected**: 0.144 Pa, over the 0.118 Pa lift threshold |
| F | One bar at a time, across the flow (three runs) | 18-20 | 280-320 / 430-490 | $0 | 5.7 h of machine time a set | as A | **rejected**: no saving |
| G | One bar at a time, along the flow: a 29 × 8 mm slot at 41-45 L/min (three runs) | 9-11 | 140-170 / 210-260 | about $500 (a new stack) | about 1 week; 5.7 h a set | as A | as A; shear at the lift threshold |
| H | B with low flow whenever the laser is off, real switching times | 20-21 (23-24 without) | 330 / 500-510 | $0 (`ftctl`) | a bench test of the sheet's return | as A | as A |
| I | B from a 180 L liquid cylinder | 19 | about $210 at 4 builds a month, $160 at 8 | $0 (rented) | about 1 week; EHS's O₂-deficiency review | as A | 138 std m³ in one vessel in the room, venting about 1.8 std m³ a day |
| J | Partial recirculation with an ejector | 6-9 | 90-140 / 140-210 | $1,500-3,000 | 1-3 weeks | O₂ <6 ppm, H₂O 4-10 ppm | 26-38 L/min to the exhaust; no moving parts |
| K | **The loop, with Becker's gas-tight side-channel blower and a dryer** | **1.1-1.7** | **20-30 / 30-40** | **$4,500-10,500** | blower: quote; the rest 1-2 weeks; after the first print | O₂ 9-48 ppm; H₂O 2-3 ppm with the dryer (32-117 without) | 2 L/min to the exhaust; see §3.4. A dust hazard analysis first (§3.6) |
| L | **The loop, with a 24 V blower sealed in a can and a dryer** | **1.1-1.7** | **20-30 / 30-40** | **$4,500-10,500** | 2-3 weeks with a leak test; after the first print | as K | as K |

Prices are $16 (industrial) and $24 (UHP) per std m³: a size-300 cylinder on E&I's Airgas contract with a month's
rental, and the delivery and hazmat charges shared by two cylinders (§5). The sourced range is $10-30. The full table
with every column, the exact ranges and the notes is [`../out/argon/options.md`](../out/argon/options.md), written by
[`options.py`](options.py).

**First print: once-through, as drawn (A, B).** Nothing here should hold up the first print.
- Fit PR 397's nozzle and run its 110 L/min.
- At that flow a build takes 20-21 std m³ if `ftctl` drops the flow between scans, and 23-24 if it doesn't. Either is
  more than the 19 std m³ in the manifold's two size-300 cylinders. Keep a third cylinder by the manifold, and pick a
  manifold with a valve on each pigtail so an empty one can be swapped mid-build.
- Buy industrial or prepurified argon through BYU Purchasing, not UHP at retail.
- Don't cut the 4 mm slot: a slot cut 0.5 mm narrow crosses the lift threshold.
- Turn on `ftctl`'s low flow between scans (`Config.argon_low_between_scans`, added here, off by default) once a bench
  test shows the sheet is back over the bed in time.

**Steady use: the recirculating loop (K or L), with a dryer.**
- It cuts a build from about 19 std m³ to 1.1-1.7 and saves about $280-430 a build, so its $4,500-10,500 of parts pay
  back in 11-38 builds.
- While the layers run, 2 L/min goes to the exhaust instead of 110.
- The parts include a 3A molecular-sieve column on the whole flow and a dew-point transmitter (§3.3). Without the
  dryer the loop holds 32-117 ppm of water, 6-23 times the 5 ppm that Al LPBF has been run at. AlSi10Mg is the alloy
  most prone to hydrogen porosity (Edison's review, §3.6). The transmitter is the larger cost, $1,000-3,500.
- Before the first aluminum build in the loop, do a dust hazard analysis (NFPA 484/652), bond every joint, and write
  down how the HEPA is changed without its catch meeting air (§3.6).
- Order it after the first print. Ask Becker for the gas-tight VASF first. If its price or lead time is poor, use the
  canned 24 V blower. Prove the can with a cheap test blower before buying the Micronel.
- The purge stays once-through, with the blower running, since its outlet feeds the trace O₂ sample. Once-through
  stays the fallback.

The passive relief, the room O₂ monitor and the O₂ interlock's thresholds and trip are unchanged. The loop fails to a
safe state: the laser off, the blower off, and the box at rest under argon on the bleed (§3.4). Three reviews of the
loop's control added one check, which applies once-through too: the purge ends only once the trace O₂ cell has
shown it is sampling the box (§6).

## 1. Where today's number comes from

| What | Std m³ a build | Source |
|---|---:|---|
| `fast_track.py`, 86 L/min while lasing, 2 L/min between scans | 14.9-15.3 | `argon_t3()` |
| The same, as `ftctl` ran it: the full flow through every recoat, the hold flow only in thermal dwells | 18.4-18.8 | `options.py` row A' |
| PR 397's 110 L/min, instant switching | 18.8-19.3 | row B |
| PR 397's 110 L/min, a 0.3 s hold after each scan and a 0.5 s settle before the next | 20.2-20.7 | row H |
| PR 397's 110 L/min as `ftctl` ran it | 23.3-23.8 | row H's note |

Two things change the issue's 15 std m³. PR 397's nozzle needs 110 L/min, not 86, to hold 2.5 m/s over the far bar.
And the controller didn't do what the count assumed: it kept the full flow through every recoat. `ftctl` now has the
switch (`Config.argon_low_between_scans`, control README §1.6). It stays off until a bench test, an anemometer at the
bed while the supervisor switches, shows the sheet is back within 0.5 s.

The $32/std m³ at the top of the old range was a guess. The sourced top is $30: UHP delivered one cylinder at a time.
The issue's $175-490 a build becomes $150-460 at 86 L/min. That is about $240-250 of industrial argon or $360-370 of UHP.

## 2. The blower search (step 1)

76 movers are in [`blowers.csv`](blowers.csv), each with its URL, read time, a verbatim snippet and a verdict. The
notes are in [`research/`](research/):
- side-channel and regenerative blowers: [`research/side_channel_blowers.md`](research/side_channel_blowers.md);
- sealed brushless, canned, fuel-cell, claw and scroll movers: [`research/sealed_movers.md`](research/sealed_movers.md);
- diaphragm, metal-bellows and magnetic-drive pumps: [`research/diaphragm_bellows.md`](research/diaphragm_bellows.md);
- ejectors: [`research/ejectors.md`](research/ejectors.md);
- what research LPBF machines, commercial machines and gloveboxes use: [`research/who_uses_what.md`](research/who_uses_what.md),
  with its 375-row table in [`research/who_uses_what.csv`](research/who_uses_what.csv).

The spec, from §3:
- T3: 120 L/min of argon at 4.6 kPa, or 5.5 kPa with the dryer (§3.3), which both blowers below clear easily.
- Ø40: 47 L/min at 2.3 kPa.
- Gas at 30-45 °C after the cooler.
- 120 V or 24 V.
- A helium leak rate low enough for 100-500 ppm O₂.

What fits:

- **Becker VASF 2.50/2-1.AC115 gas-tight** (two-stage, SC-C2; the single-stage /1-1 is SC-C1).
  - It is the only blower found with a published helium leak rate at this size on 115 V: under 1 × 10⁻⁵ mbar·L/s for
    the whole unit, tested on a helium leak detector.
  - Its own inverter sets the speed, so one blower covers both beds.
  - The gas limit is 45 °C, so the cooler goes before it.
  - The gas-tight version is quote only. The standard VASF 2.50/2-0 lists at about €1,500, so `parts.csv` G11 carries
    $1,500-3,000 as an estimate.
- **A 24 V brushless radial blower sealed in a stainless can** (Micronel U65HN-024KS-6, SM-S13, about $500-1,000 with
  its driver and supply, plus about $1,000-1,500 for the can and feedthrough).
  - The blower has no leak rating, so the can sets the tightness. It is an ISO-K DN100 nipple with two blank flanges
    and a KF-50 Sub-D feedthrough for the motor's wires. The blower's corners don't fit a KF-50 or DN63 bore (the CAD,
    §6).
  - It has to be leak-tested, and a cheap turbo-blower kit can prove the can first.
  - Its motor's whole input, 16-47 W, goes into the gas, which leaves the can at 41-68 °C. A second cooler coil after
    the can (a second G11e) brings it to 31-42 °C before the dryer (`loop.md`, the dryer).
  - Inert's gloveboxes mount their blowers "inside an enclosure" on KF-40 ports in the same way.
- **Senior Metal Bellows MB-602** (SM-B01): hermetic welded bellows, about 1 × 10⁻⁷ mbar·L/s of helium, and enough flow
  in one unit. It is quote only, over 300 W, and pulses.

What doesn't, or is unknown:
- Standard side-channel blowers aren't gas-tight. The "sealed" versions are rated at 5-15 cc/min, about
  0.08-0.25 mbar·L/s: 100 times the loop's budget or more.
- AMETEK Rotron's MD 101 magnetic-drive blower (about $5,000-10,500, 4-6 weeks) publishes no leak rate.
- Diaphragm pumps big enough for 110 L/min are heavy and pulse.
- An ejector (J) needs no moving parts, but 26-38 std L/min of motive argon goes to the exhaust.

Who uses what:
- Every small commercial machine that describes its gas system recirculates, through filters and a pump, and draws
  0.3-5 L/min while running. Renishaw's RenAM 500 runs at +10 mbar and draws under 0.8 L/min.
- Both documented lab-built machines recirculate: NIST's AMMT with a 4 kW compressor, and DTU's OpenAM-PBF.
- Machines with vacuum-rated chambers pump down before back-filling. FT-1's hinged lid can't, so its purge dominates
  its gas use once the loop is closed.

Eight quote requests are drafted in [`quote-requests.md`](quote-requests.md): Becker, Senior, AMETEK Bison, Air
Squared, Busch, EagleBurgmann, KNF/Fox/Anver, and a moisture transmitter from Vaisala or Michell. **None was sent.**
Each needs a person's name and a lab reply address, which this run can't put into an outside service. Send Becker's
and Senior's first.

## 3. The loop (step 2)

[`loop.py`](loop.py) writes [`../out/argon/loop.md`](../out/argon/loop.md). The loop runs:

    box -> collector -> settling trap -> HEPA (two isolation valves) -> tee: vent check valve to the hood
        -> cooler (a coil under a fan) -> gas-tight blower -> check valve -> dryer (3A molecular sieve)
        -> guard filter -> 3/4 in. line -> nozzle -> box
    make-up: a fixed argon bleed into the blower's inlet (needle valve), and the purge flow as an O2-controlled boost

### 3.1 Pressure

The design point is the T3 at 110 L/min, with two HEPA housings in parallel and the vent's check valve at +5 mbar.
- The box sits at +12.7 mbar with clean elements and +13.7 loaded. The passive relief opens below +20.
- The blower's inlet is at +4.6 mbar, so every joint and the blower's own seals leak argon out, not air in.
- The blower lifts 3.1-3.2 kPa, about 6 W into the gas.
- The nozzle (PR 397's stack, 1.7 kPa) and the HEPA (0.2 kPa clean, an estimate) are the largest drops.
- The T3 nozzle's present Ø7 feed would add 5.3 kPa, so the loop's nozzle needs a 1/2 in. or larger feed.
- The dryer and its guard filter sit after the blower, on the pressure side, so they leave the box's and the inlet's
  pressures alone. They add 0.4-0.7 kPa: the blower lifts 3.4-3.8 kPa.
- The blower's outlet (+30 to +45 mbar) can feed the trace O₂ analyzer's sample, which the box's pressure can't. The
  sample then returns to the blower's inlet and costs no argon.

### 3.2 Temperature

The gas leaves the collector at 63 °C, or 97 °C with bare joints (`analysis/out/fea/thermal_t3.md`). The bare return
line takes it to 36-45 °C at the HEPA. Then 1.5 m of 1 in. tube coiled under a 120 mm fan takes it to 29-33 °C at the
blower, under Becker's 45 °C.

### 3.3 Make-up, O₂ and water

In a loop, the O₂ that leaks in stays until the vented make-up carries it out. At steady state,
x = x_argon + O₂ in / make-up.
- The leaks are `o2_budget.py`'s: 0.014 mL/min of O₂ for a tight box, 0.091 with the worst gap.
- The loop's 12 FKM joints add 2 × 10⁻⁵ mL/min.
- A gas-tight blower, read conservatively at 10⁻³ mbar·L/s (100 times Becker's rating), adds almost nothing.
- Make-up for 100 ppm: 0.14-0.93 L/min. For 500 ppm: 0.03-0.18 L/min.
- A "sealed" blower at 0.1 mbar·L/s would need up to 14 L/min for 100 ppm, if its rating held at the loop's
  pressures. That is why only gas-tight and hermetic movers fit.

Without a dryer the bleed would be set by water, not O₂. Powder gives up its water during a build. Once-through
flushes it at 110 L/min, which holds 4-5 ppm. A 2 L/min bleed holds 32-117 ppm, a −42 to −53 °C frost point. Dried
powder reaches the low end. That is 6-23 times the 5 ppm that Al LPBF has been run at (Cauwenbergh et al. 2019, via
Edison's review), so the loop gets a dryer (`loop.md` §4):
- A column of 3A molecular sieve takes the whole flow after the blower. 3A's pores take water and turn away argon
  and O₂. A side stream would need 13-87 L/min to hold 5 ppm, so it may as well take all of it.
- With the dryer's outlet at 1 ppm, the box holds 2-3 ppm on the T3 (1.5-4.2 over every powder case), against
  once-through's 4-5. The Ø40's 47 L/min holds 2-8.5 ppm.
- The pick is 200 mm of 8×12 mesh beads in a 6 in. (DN160) tube: 2.5 kg of sieve, 0.2 kPa at 110 L/min, and 3.1 L of
  gas that the purge now counts.
- A build gives it 0.01-0.06 g of water, plus up to 0.3 g from the air the purge displaces. At a 5 % working capacity,
  that is about 350 builds between bakes at 200-250 °C.
- A dew-point transmitter on the trace O₂ analyzer's sample line shows whether it works. 5 ppm is a −67 °C frost
  point at the box's pressure, so it has to read to about −80 °C.

At 2 L/min, O₂ sits at 9-48 ppm. The boost (the purge flow, through the same valve as today) opens if O₂ passes
100 ppm and shuts below 70.

### 3.4 What fails safe

[`../out/argon/loop.md`](../out/argon/loop.md) §6 has the table, and `ftctl` implements it (control README §1.6,
`tests/test_loop.py`):

| Failure | Caught by | Ends in |
|---|---|---|
| The blower stops | the nozzle's differential-pressure switch (LOOP_FLOW_OK): GAS_FLOW_LOST after 1 s | the laser off, the blower off, the boost shut and the bleed on, the box at rest at +5 mbar |
| A hose comes off on the supply side | LOOP_FLOW_OK; the box pressure switch (BOX_P_OK, +2 mbar) opens and stops the blower in hardware | as above; at most the loop's 30 L reaches the room at once |
| A hose comes off on the return side | before the HEPA, BOX_P_OK (the box falls under +2 mbar). Between the HEPA and the blower, the box stays at +8-11 mbar and the nozzle's flow holds, so neither switch sees it: the blower pumps room air in, and the trace cell on its outlet (§3.1) trips O2_HIGH within seconds, scanning or not | as the blower stopping |
| The supply or return is blocked | LOOP_FLOW_OK, and BOX_P_OK if the box is pulled down | the passive relief takes any rise |
| The make-up fails open or shut | the vent's rotameter, the cylinder's pressure, O2_HIGH | as once-through today |
| The dryer is spent | the dew-point transmitter: `ftctl` logs H2O_HIGH over −62 °C frost point (about 10 ppm); no interlock until A/B builds set a limit | the build goes on; the next waits for a baked column |
| A room O₂ alarm | the OX-6 drops K4, which closes both argon valves, the bleed's included, and now also the blower's relay coil | everything off; people leave |
| The PC loses the Pi | IO_LINK_LOST; the Pi's watchdog drops the heaters and the blower after 5 s | the laser off from the PC; the valves as they were, until the lid has been open 2 min: then the Pi shuts both argon valves and the trace sample itself (PR 683, `control/fault-campaign.md`) |
| A fault before the purge ends, or in the vent | the fault itself; a blower that won't run in the purge is GAS_FLOW_LOST after 60 s, since the trace O₂ sample needs it | the blower off; the valves as they were, as once-through (the bleed isn't opened into a box of air) |
| The loop's flow is lost with the laser off (heating, homing, the cool-down) | LOOP_FLOW, a warning: the trace cell's reading is frozen | the make-up shuts the boost and rests on the bleed until the flow is back; arming fails on GAS_FLOW_LOST |
| The trace cell's sample valve sticks shut | the cell must rise toward its range within 90 s of opening on a purge from air: O2_HIGH if it doesn't | the purge stopped; the valves as they were |

What changes for people:
- During the layers, 2 L/min of argon reaches the exhaust instead of 110.
- A loose hose can put the loop's 30 L into the room. Once-through, a loose hose puts the full flow there until K4
  trips.
- The HEPA gets two isolation valves, closed by hand before anyone opens the loop. Its condensate is a fire hazard
  in air (PR 266 §3.7).

### 3.5 Argon a build

| Bed | Once-through | Loop, 2 L/min bleed, and the boost 5 % of the time |
|---|---:|---:|
| T3 | 18.8-19.3 (110 L/min) | 1.1-1.7 |
| Ø40 | 8.4-8.9 (47.3 L/min) | 1.1-1.7 |

The loop's own 6.7 L, the dryer's 3.1 L included, joins the purge, and the purge is most of what is left. It purges
through the loop's dead legs, so the 2-5× mixing penalty applies to the loop's volume too.

### 3.6 Edison's review of the loop

Edison (literature, high effort) reviewed the loop as a critical reviewer, on 2026-12-13. The query, the answer and the
whole trajectory are in [`../../../edison/ft-argon-loop-review/`](../../../edison/ft-argon-loop-review/answer.md).

What it changed here:
- **Water.** It put the undried loop's 32-117 ppm at 6-23 times the ≤5 ppm that Al LPBF has been run at (Cauwenbergh
  et al. 2019; US20230356330A1). AlSi10Mg is the alloy most prone to hydrogen porosity (Weiss et al. 2022). The loop
  now has the dryer and the dew-point transmitter (§3.3; `parts.csv` G11k, G11l). `ftctl` reads the transmitter
  and warns (H2O_HIGH) when the box's frost point passes −62 °C, about 10 ppm.
- **The boost.** It asked for minimum on and off times (30-60 s) and a timer that flags a boost that can't recover
  (about 5 min). `ftctl` now holds each state for `boost_min_s` (30 s) and logs BOOST_LONG after `boost_warn_s`
  (300 s) (control §1.6, `tests/test_loop.py`).

Where the design already answers it:
- **Room O₂.** It asked that a room O₂ alarm close the bleed too. It already does. The bleed is ARGON_LOW's needle
  valve, and K4 closes both argon valves in hardware. The query only said the bleed stays on in the safe state.
- **The HEPA's temperature.** It took the HEPA to see 63-97 °C. The return line cools the gas to 36-45 °C at the HEPA
  (§3.2), which the query didn't say.
- **Pressure control.** It would rather control the make-up on pressure than run a fixed bleed. Here the vent's check
  valve holds the pressure. Any leak big enough to drop the box under +2 mbar opens BOX_P_OK. That stops the blower
  in hardware, and the laser too if it is armed (GAS_FLOW_LOST). A smaller leak shows as O₂, which the boost answers.
  Air drawn in faster than that trips O2_HIGH whenever the blower runs, scanning or not: a hose off between the HEPA
  and the blower keeps the box above +2 mbar, so only the O₂ shows it.

What it asks for that isn't done here (§8):
- **Combustible dust.** NFPA 484, with NFPA 652 and 654, asks for:
  - a dust hazard analysis;
  - bonding and grounding across every flexible joint and valve;
  - control of static.

  Fine aluminum dust ignites at about 50 mJ, and thin flakes at about 0.1 mJ. A badly grounded hose once gave about
  150 mJ (Cadwallader 2003). FT-1's once-through HEPA already collects the same condensate, so the analysis covers
  today's machine as well as the loop.
- **Changing the HEPA.** Closing its two valves doesn't passivate the catch. One LPBF patent floods the loaded filter
  with water before it is opened (EP2992942B1), which makes hydrogen. Another changes sealed canisters under argon
  (US20230150204A1). FT-1 needs a written procedure either way, once-through too.
- **The filter train.** Commercial machines put a cyclone and F9 prefilters ahead of the H13 HEPA and read the drop
  across each stage (EP2992942B1). The loop has a settling trap, one HEPA stage and only the vent tee's pressure tap.
  The loop now has a gauge across the HEPA and one on the box (G11m), read by eye. Transmitters and a cyclone
  would come next.
- **More interlocks:**
  - valve-position switches on the HEPA's two valves;
  - the blower's current;
  - the cooler's outlet temperature;
  - a high-high box pressure.
- **Stricter O₂ logic** for aluminum:
  - a rate-of-rise abort;
  - a 500 ppm scan inhibit, with 1000 ppm only as the purge's permissive;
  - a latching 1500 ppm trip;
  - a cross-check of the two O₂ sensors. `ftctl` now has one at the purge only: a trace cell that opens on a purge
    from air must rise toward its range, or the purge stops (control §1.1). A third review found a valve stuck shut
    could otherwise end the purge on the cell's sealed-in reading.

  This change leaves the O₂ interlock as it is, as the issue asks. A fault already ends the run, so the 1500 ppm trip
  needs a person to start again.
- **The safe state.** It would keep the blower running after faults that aren't the loop's own: the laser off, with
  verified recirculation and cooling. It would stop the blower only for a rupture, a fire or unsafe pressure.
  - `ftctl` stops the blower on every fault, and the Pi's watchdog stops it if the PC goes quiet. That is the
    simpler state, and nothing then pushes gas out of a broken hose.
  - The safe stop turns the laser and the heaters off, so no new heat or fume is made, and the bleed keeps the box
    under argon.

  It stays an open question for the dust hazard analysis.
- **The 2.5 m/s.** It agreed: 2.5 m/s is a reasonable lowest operating point and 2.0 m/s is marginal (§4.1). It asked
  for the sheet to be mapped hot with a loaded filter.

The sources these points rest on, as the review cites them:
- Van Cauwenbergh's 2019 thesis on hydrogen pores in LPBF AlSi7Mg0.6 (no link in the review).
- Weiss et al. 2022, [doi:10.1016/j.procir.2022.08.102](https://doi.org/10.1016/j.procir.2022.08.102): powder
  humidity in LPBF.
- Cadwallader 2003, [doi:10.2172/910731](https://doi.org/10.2172/910731): dust combustion safety.
- Pack and Libowitz 1969, [doi:10.1063/1.1683961](https://doi.org/10.1063/1.1683961): a glovebox's molecular-sieve
  purifier.
- Patents [EP2992942B1](https://patents.google.com/patent/EP2992942B1/en),
  [US20230150204A1](https://patents.google.com/patent/US20230150204A1/en) and
  [US20230356330A1](https://patents.google.com/patent/US20230356330A1/en).

The rest are in the review's `references.txt`.

## 4. The cheaper once-through fixes (step 3)

[`cfd_fixes.py`](cfd_fixes.py) writes [`../out/argon/cfd/fixes.md`](../out/argon/cfd/fixes.md).
- It adds 24 2D cases on PR 397's generator: OpenFOAM v2406, PR 397's medium mesh, 1500 iterations with the last 500
  averaged.
- It adds two small 3D cases: a half chamber on the coarse mesh, 600 iterations with the last 250 averaged.
- Each change's run flow is PR 397's 110 L/min scaled by its sheet speed per L/min.
- Its 3D peak shear is the 2D fit (τ = a qⁿ) times PR 397's own 3D/2D ratio at 110 L/min (1.15).
- 63 µm powder lifts at 0.118 Pa.

| Change | Run flow (L/min) | 3D peak shear at the run flow (Pa) | Verdict |
|---|---:|---:|---|
| 2.0 m/s instead of 2.5 | 88 | under 0.07 | needs evidence (§4.1) |
| 4 mm slot | 98-99 | 0.107-0.110 | passes, but a slot 0.5 mm narrow (PR 397's tolerance study, +15 %) crosses 0.118 |
| 3 mm slot | 90 | 0.144-0.145 | over |
| 2 mm slot | 82-92 | 0.243-0.288 | over |
| one bar across the flow | 96-103 | 0.086-0.096 | passes, but saves nothing over three runs |
| one bar along the flow, 29 × 8 mm slot (3D) | 41-45 | 0.100-0.102 at 41; 0.116-0.118 at 45 | at the threshold |
| one bar along the flow, 40 × 8 mm slot (3D) | 57-60 | 0.100-0.111 | passes |

The bar cases' pressure residual plateaus at 0.01-0.05 because the bar's wake sheds. The plateau averages match PR
397's converged 3D run of the same case (2.652 m/s and 0.080 Pa in 2D against 2.652 m/s and 0.081 Pa in 3D).

Two fixes need no CFD:
- **Per-layer low flow (H):** a software change, priced with real switching times. It is now `ftctl`'s
  `argon_low_between_scans`.
- **A liquid cylinder (I):** a 180 L industrial fill is $688 on E&I's contract (NAT-EI-08). With rental and 1.3 %/day
  evaporation it beats cylinders only at two or more builds a week. It needs EHS's review, and the loop makes it
  pointless.

### 4.1 The 2.0 m/s question

PR 397 designs for 2.5 m/s over every bar. 2.0 m/s would save about 3 std m³ a build at 88 L/min. Against it:
- Reijonen et al. 2020 ([doi:10.1016/j.addma.2019.101030](https://doi.org/10.1016/j.addma.2019.101030), via
  [Edison's design review](../../../edison/followup-design-review/answer.md)) kept porosity under 0.1 % at
  2.5-4.0 m/s. Melt pools went unstable and porosity rose below about 2.0 m/s.

For it:
- Shen et al. 2020 ([doi:10.1007/s11837-020-04020-y](https://doi.org/10.1007/s11837-020-04020-y)) put the floor
  near 1.5 m/s.
- Kjer et al. 2023 ([doi:10.3390/jmmp7040143](https://doi.org/10.3390/jmmp7040143)) asks for 1 m/s or more on
  average at the plate.

Where the speed is measured matters as much as the number. NIST mapped an EOS M290 at about 3.5 m/s at the nozzle
but about 2 m/s at 10 mm over mid-plate (Weaver et al. 2021,
[doi:10.6028/NIST.AMS.100-43](https://doi.org/10.6028/NIST.AMS.100-43)).

**What would allow 2.0 m/s on FT-1:**
- FT-1's own A/B test: two builds of the same bars at 110 and 88 L/min, with density by Archimedes and CT, and the
  fume on the cover slide.
- A hot-wire or vane map of the sheet over the plate, at 3 and 10 mm up, to tie the CFD's 2.5 m/s to the real
  nozzle.

Until both exist, 2.5 m/s stands.

## 5. Argon prices (step 4)

[`argon_prices.csv`](argon_prices.csv) has 65 sourced rows: Utah, national contract lists and liquid. Notes are in
[`research/argon_prices.md`](research/argon_prices.md).

| Basis | $/std m³ | Row |
|---|---:|---|
| low: industrial size 200, gas only, the University of Utah's stockroom (Airgas) | 10.04 | UT-01 |
| industrial size 300 on E&I's Airgas contract, Tier 2, a month's rental, delivery and hazmat shared by two | 16.01 | NAT-EI-02 |
| prepurified 4.8, the same terms | 18.18 | NAT-EI-05 |
| UHP 5.0, the same terms (the grade `parts.csv` G2 names) | 24.40 | NAT-EI-04 |
| high: UHP 5.0 delivered one at a time | 30.18 | NAT-EI-04 |

- Norco's site blocks automated reads, and Airgas's retail prices need a login or a ZIP code, which weren't entered.
  Matheson appears only through other states' bids (its rental terms, NAT-NE-02), with no Utah price.
- BYU's contract price isn't public. BYU Chemistry's stockroom adds $20 or 20 % to a special order (BYU-01). BYU
  Purchasing buys lab gases under commodity category SS, with no vendor or price published (BYU-02).
- A person with a BYU account should ask Purchasing for its argon price.

## 6. What this changed in the machine files (step 6)

- **`parts.csv`:** G11-G11m, all at qty 0, so FT-1's totals don't change. They cover:
  - the gas-tight blower, and the canned blower with its ISO-K DN100 can and feedthrough;
  - the trap, the second HEPA, the cooler, the check valves and the ball valves;
  - the switches, the blower's relay output and the tube;
  - the ejector;
  - the dryer with its guard filter, the dew-point transmitter, and two pressure gauges (the box, and across the
    HEPA).
- **`control/`:**
  - `Config().with_loop()` adds the blower, the 2 L/min bleed and the O₂-controlled boost.
  - The new fault is GAS_FLOW_LOST.
  - BLOWER is a ninth relay output on GPIO 6. K4 and BOX_P_OK sit in its relay's coil.
  - LOOP_FLOW_OK and BOX_P_OK reach the MCC 128 through dividers.
  - `argon_low_between_scans` drops the flow between scans once-through.
  - The boost holds each state for `boost_min_s` (30 s), and BOOST_LONG warns after `boost_warn_s` (300 s).
  - The dew-point transmitter is io-list G-13 on MCC 128 channel 5. H2O_HIGH warns over `h2o_warn_fp_C` (−62 °C).
  - The I/O list has rows G-10 to G-13. The power budget lists the blower after the circuit totals: Becker's 600 W
    needs its own receptacle.
  - After the purge, O₂ over the 1500 ppm trip with the blower on is O2_HIGH, scanning or not. A fault then leaves
    the box at rest on the bleed. Before the purge and in the vent, it leaves the valves as they were. The Pi's
    watchdog drops the blower.
  - The blower feeds the trace O₂ sample, so it runs through the cool-down with the make-up, and a blower that won't
    run in the purge stops it after 60 s. If the flow is lost while the laser is off, the make-up rests on the bleed.
    The vent stops the blower first.
  - The purge ends only once the trace cell has sampled for 90 s. A cell sealed in argon since the last vent reads
    low, so the purge used to end at about 1.5 % O₂ as the cell opened, once-through too.
  - A cell whose valve sticks shut never rises when it opens on a purge from air, and that now stops the purge. Before,
    the purge ended on its sealed-in reading. In the loop the make-up then shut the boost, and the layers scanned at
    about 8,000 ppm.
  - Once-through, a hold on the low flow turns the full flow back on.
  - `tests/test_loop.py` has 26 cases.
- **`fast_track.py`:** the sourced prices and a line comparing the issue's options.
- **The README:** the gas paragraphs.
- **The gas module's CAD** draws the loop behind a flag: `ft_model.build("FT-1", bed="t3", gas_loop=True)`
  ([`cad/vendor/gas-vacuum/gv_loop.py`](../../cad/vendor/gas-vacuum/gv_loop.py), its section in that folder's
  README, and `out/loop.md`). Every state builds as before with the flag off.
  - Drawn: the trap in the CB75's place, a ball valve, the 1 in. return, the HEPA moved to the bench's right end,
    the second valve, the vent tee with the CB75 on it, the cooler, the canned blower in its DN100 can, the check
    valve, and the dryer standing above it with its guard filter.
  - No clashes with the rest of the model; every bend and hand clearance passes.
  - The cooler fits only 0.96 m of tube. That still holds the blower's inlet at 31-38 °C.
  - Not drawn:
    - the supply line to the nozzle (no route past the box's left side was found: the frame's brackets and braces,
      the feed bulkhead and MON2's light port are in the way);
    - the second HEPA (it fits stacked on the first), the switches, the canned blower's after-cooler, and the trace
      sample line from the blower's outlet (the drawn line still starts at the trap, as once-through).

## 7. Rerun

```bash
/tmp/venv/bin/python desktop-lpbf/fast-track/analysis/argon/loop.py        # the loop -> analysis/out/argon/loop.*
/tmp/venv/bin/python desktop-lpbf/fast-track/analysis/argon/cfd_fixes.py table   # the CFD table (run / run3d need Docker)
/tmp/venv/bin/python desktop-lpbf/fast-track/analysis/argon/options.py     # the option table -> analysis/out/argon/options.*
/tmp/venv/bin/python desktop-lpbf/fast-track/fast_track.py                 # reads options.json for its argon line
cd desktop-lpbf/fast-track/control && python -m pytest -q tests/test_loop.py
python -m ftctl simulate --loop --layers 30                                 # or --low-between-scans, --fault blower@layer5
python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_loop.py             # the loop's CAD and its checks (cadquery; ~2 min)
```

## 8. Not done

- **No quote was sent** (§2). The Becker gas-tight price and lead time, and Senior's, are the two numbers the
  steady-use choice turns on.
- **BYU's own argon price** wasn't found (§5).
- **Nothing is measured.**
  - The HEPA element's drop.
  - The box's real leak rate (the trace analyzer's first purge).
  - The sheet's return time after a flow switch.
  - Whether a canned blower's can holds a helium leak rate.
  - The canned blower's heat, 16-47 W from its efficiency, which sizes its after-cooler.
- **The return-side hose**, between the HEPA and the blower, is caught by O2_HIGH in seconds (the trace cell's lag),
  not by a switch. A second pressure switch at the blower's inlet would catch it in under a second.
- **From Edison's review** (§3.6):
  - a dust hazard analysis, bonding and grounding, and a written way to change the HEPA, which today's once-through
    HEPA needs too;
  - a cyclone or prefilter, and transmitters across each filter stage (G11m's gauges are read by eye);
  - valve-position, blower-current and cooler-temperature interlocks;
  - the stricter O₂ logic;
  - the safe-state question.
- **The dryer is sized, not proven.** Its 1 ppm outlet and 5 % working capacity are glovebox and textbook numbers. It
  needs the dew-point transmitter, which `ftctl` only warns on for now. A water limit for AlSi10Mg needs A/B builds:
  the same bars with the loop and once-through, compared by density and CT.
- **The CAD leaves out** the loop's supply line (no route past the box's left side was found, §6), the second HEPA,
  the two pressure switches, the canned blower's after-cooler and the trace sample line from the blower's outlet.
- **The two O₂ sensors are compared only at the purge.** A trace sample valve that fails shut mid-build would freeze
  the cell's reading unseen, in both modes. A running cross-check against the percent sensor is part of Edison's
  stricter O₂ logic (§3.6).
- **No prices for the dryer or the transmitter** were read. They are estimates, because the run's web search budget
  ran out.
