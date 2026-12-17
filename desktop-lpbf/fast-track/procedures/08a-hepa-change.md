# P-08a HEPA filter change

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.1, 2026-12-17 (issue 491).
> Closes the every-step video's gaps at 3:05:21 (beat 8.0026, "Not written yet: the filter procedure, to be agreed
> with EHS before the first aluminum build") and 3:12:52 (beat 8.0062, "Not written yet: the filter procedure").
> **Not settled here:** the element and its change point (the rated final pressure drop, beat 8.0020) are the gas and
> filtration thread's to choose, and the pressure-drop gauge (beat 8.0061) with them (issue 495, PR 517, still open on
> 2026-12-17). §2 quotes PR 517's picks as they stood; check them when it merges. Reviewers: EHS (the whole
> procedure, and the passivation route with the waste contractor; questions EHS-H1 to EHS-H4 in
> [`questions-ehs-lso.md`](questions-ehs-lso.md)).

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. Why it needs its own procedure

- **The element holds the build's condensate:** fine, oxide-poor aluminum that can ignite when it meets air (*source*:
  maintenance plan, "Filter change"). LPBF condensate has "very low minimum ignition energy (< 1 mJ)"; aluminum filter
  dust runs at a KSt of 964 bar·m/s with an MIE under 3 mJ (*source*: `safety.md` §7.1; PR 266's
  [`powder-spec.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-260-20261113-2332/desktop-lpbf/powder-spec.md)
  §6).
- **Water is the known way to get this wrong.** In 2023, at an LPBF machine maker in Shanghai, water sprayed on aluminum
  dust in a dust-collector filter made hydrogen, and water poured on the hot filter set off a second deflagration; two
  people died (*source*: maintenance plan, after Dust Safety Science).
- **NFPA 660 22.15:** condensate on filters and in containers "shall be passivated using mineral oil or water" unless
  the dust hazard analysis shows another way works as well (*source*: `powder-spec.md` §6, from the committee's
  second-draft text).
- **NIST's metal-AM lab** flagged filter changes as the main hazard of its machine, and its changes on an EOS M270 took
  about an hour with two people (*source*: `safety.md` §7.4; maintenance plan, after NIST TN 1801).

## 2. FT-1's filter

- **What it is:** a HEPA housing and element, McMaster 5169K72 + 9179K14 (parts.csv G4), on the once-through
  exhaust: box, collector, HEPA, check valve, building exhaust (*source*: README §3.4). It lies on a made V cradle under
  the exhaust's check valve (Control Devices CB75), on a hex nipple, its outlet toward the exhaust's O₂ transmitter
  (*source*: parts.csv G4's and G3b's notes). Its ports are 1/2 in. NPSC (G4's note).
- **What is on it:** the condensate the cross-flow carries out of the box (96–99 % of the fume released low over the
  bed in the CFD, *model*: README §3.4). How many grams a build leaves there hasn't been weighed (*gap*; P-07h's
  estimate is grams or less a build).
- **During the vent** the box takes air in slowly through its inlet filter (control README §1.1). How much of that air
  reaches the element, and so how far it is passivated by the time the lid opens, isn't known (*gap*). Treat every
  used element as unpassivated.
- **When to change it: whichever comes first of**
  1. **the pressure-drop change point the gas and filtration run sets.** On PR 517's branch (2026-12-17): keep the
     McMaster 9179K14 element, buy two spares, and read a Dwyer MSX-W12-IN-LCD gauge across the housing (parts.csv
     G4b there, 0-5 in. w.c., to the Pi as G-17); change the Ø40 bed's element at a rise of 7.5 mbar (3.0 in. w.c.)
     over the new element's reading at the build's flow, with a warning at 5.5 mbar, and the T3 bed's with the CB75
     check valve at 1.5 mbar; recompute both at commissioning from the relief's real set point (*model*: PR 517's
     `gas-monitoring/README.md` §3.3, from `fast_track.py`'s exhaust budget). Compare readings at the same flow only.
     No rated final drop is published for the element (*source*: the same section);
  2. **a count of builds**, which PR 517 leaves to this procedure: after 10 builds the first time (*estimate*), or
     sooner if parts show more porosity or the plume lingers on the camera. Weigh what comes out of the first
     elements (§5 step 6) and set the count, or a mass, from that.

  A clean HEPA reads about 0.25 kPa (1 in. of water) (*source*: maintenance plan, weekly). G4's own drop at 86 L/min
  isn't published (an estimate of 0.9–2.3 mbar for its media, *source*: G4's note). The plan expects 2–12 changes a year
  as designed, 2–8 per 250 days of running with a settling trap (*estimate*: beat 8.0061; maintenance plan).
- **Until the gauge is fitted,** the count of builds is the only trigger.

## 3. The proposed method: close it under argon, open it in the glovebox, drop it into oil

Three routes are on the table (*source*: maintenance plan; `safety.md` §7.2; NFPA 660 22.15 as cited):

| Route | How | For | Against |
|---|---|---|---|
| **A. Mineral oil (proposed)** | the housing closed under argon, opened in the glovebox, the element straight into a steel can of mineral oil | named in NFPA 660 22.15; no hydrogen; the glovebox is already in the plan (parts.csv P1) | needs isolation valves on the housing (not in the design) and a housing that fits the glovebox's antechamber (*gap*: to check) |
| B. Controlled oxidation | step the oxygen in argon (0.1 %, 1 %, 5 %, 21 %) with a thermocouple in the cake, pausing until it cools; or air at no more than about 0.3 L/min | leaves a dry element | needs a gas-mixing setup and a thermocouple FT-1 doesn't have; the steps are an estimate for the DHA to confirm (*source*: `safety.md` §7.2) |
| C. Water | flood the element before it is opened | named in NFPA 660 22.15; the usual practice in one maker's patent (*source*: maintenance plan) | 1.25 L of hydrogen per gram of aluminum (*source*: `safety.md` §7.2): only with venting and a hydrogen assessment, and only if EHS chooses it |

**Route A needs two parts not in the design** (rows in [`bom-rows-for-pr473.csv`](bom-rows-for-pr473.csv); the gas and
filtration thread may fold them into its own pick):
- **two 1/2 in. stainless ball valves**, one on each port of the housing, so it can be closed under argon and taken
  off as a unit, with unions outside them. The loop option already has the same idea at 3/4 in. (parts.csv G11g, at
  qty 0 for once-through). Today the housing hangs on a hex nipple under the check valve (G3b), so the valves change
  that joint: a change for the gas thread's drawing, not made here;
- **caps or plugs** for the valves' open ends once the housing is off.

**The gauge's taps** (PR 517 puts a 1/8 NPT tap in the line on each side of the housing): with the valves fitted, put
the taps between the housing and its valves, so the gauge reads the housing alone, and take the gauge's two tubes off
(capping the taps) before the housing comes off (*estimate*; for the gas and filtration thread's drawing).

## 4. Before the change

1. **Two people, both trained to level D** ([P-06c](06c-training-records.md)). The first change with EHS told in advance
   (question EHS-H1).
2. **The machine idle and cold:** the last build at SAFE TO OPEN, the plate under 60 °C (*estimate*), the key out.
3. **Clear the area** of other combustibles and ignition sources: no grinding, hot work or open flames in the room;
   non-sparking tools (S18) (*source*: maintenance plan; `safety.md` §12 item 6).
4. **At hand:** the Class D extinguisher (S3) and the Class D agent or dry sand (S19); the bonding cable (S17).
5. **PPE:** the respirator with P100 filters (full facepiece if EHS asks for a higher protection factor, parts.csv S13's
   note), goggles, the FR coat (S15), nitrile gloves (*source*: `safety.md` §7.3; what EHS requires is question
   EHS-P1).
6. **In the glovebox, ready:** a steel can big enough for the element (one of S21's 1 gal cans if it fits; *gap*: the
   element's size against the can's) with enough mineral oil to cover the element by at least 2 cm (*estimate*, as [P-07h](07h-fines-waste.md) §3), its lid, a label, mineral-oil-wetted wipes, the new element in
   its bag, and the glovebox purged to its working O₂.

## 5. The change

1. **Close the argon** at the cylinders and let the box and line settle to the room's pressure through the vent. (The box
   is at air after the build's vent; the housing may still hold argon.)
2. **Close both isolation valves** on the housing (route A's added parts).
3. **Bond** the housing to the frame with the bonding cable before undoing anything (*source*: `safety.md` §7.3).
4. **Undo the two unions** outside the valves, lift the housing with its valves off the cradle, and cap the open
   lines on the machine side. Keep it level; don't knock it.
5. **Into the glovebox** through the antechamber. If its cycles pull a vacuum, the closed housing then holds about
   1 bar over its outside: check the housing's rating for that first, or flush the antechamber with argon instead
   of evacuating it (*estimate*; the 5169K72 is sold as a vacuum intake filter, so its rating against pressure inside
   is a *gap*).
6. **In the glovebox:** open the housing and lift the element out. Weigh it, if a balance there takes it (the
   0.001 g balance stops at 120 g, *source*: its BOM row), against its weight when new (step 7): the difference is
   the condensate, which sets §2's count. Then lower it straight into the oil can. Wipe the
   housing's inside with the oil-wetted wipes; they go into the same can. Close the can's lid loosely at first
   (*estimate*: any gas the oil displaces can leave), and close it after 1 h (as P-07h §3).
7. **Fit the new element,** weighed and logged first, close the housing, and open its valves only once it is back on
   the machine.
8. **Refit the housing,** remove the caps, make the unions, open the valves.
9. **Label the can** (contents: aluminum condensate in mineral oil, HEPA element; date; build count; who) and take it to
   the waste place ([P-07h](07h-fines-waste.md) §4). Log it in the powder log ([`forms/powder-log.csv`](forms/powder-log.csv)).

**If the element warms, smokes or glows** at any step: drop it into the oil can or cover it with the Class D agent or
sand; if it spreads, leave and call 911 ([P-06a](06a-operating-sop.md) §9.1). **Never water.** If it happens outside the
glovebox, stop the change there and call EHS.

## 6. Restart

1. **Leak check:** close the box, hold it at +10 mbar and watch the decay (*source*: maintenance plan; beat 8.0062).
2. **Purge** as for a build ([P-06a](06a-operating-sop.md) §4.2); the exhaust's O₂ must fall as usual.
3. **Log the new element's pressure drop** on the gauge at the build's flow, and the box's pressure while lasing, as
   the zero for the next change point (*source*: beat 8.0062; PR 517 §3.3 asks for both), once the gauge is fitted.
4. **The service log** ([`forms/service-log.csv`](forms/service-log.csv)): date, the two people, the builds since the
   last change, the element's pressure drop before and after, the can's id, anything unusual; and a downtime-log row.

**Time:** 0.5–2 h once written and practiced (*estimate*: the maintenance plan's model input), plus passivation away
from the machine.

## 7. If route A can't be used

- **The housing doesn't fit the glovebox:** a static-dissipative glove bag flushed with argon around the housing on the
  bench, with the oil can inside it (*estimate*; a row in `bom-rows-for-pr473.csv` at qty 0). EHS to accept (question
  EHS-H2).
- **No isolation valves yet:** don't change the element after an aluminum build until they are fitted, or until EHS
  accepts another route (question EHS-H3). (Before the first aluminum build, the element is clean and can be changed
  like any filter.)
- **EHS prefers route B or C:** this procedure is rewritten around it, with the hydrogen assessment in
  [P-08b](08b-dust-hazard-analysis.md) for route C (question EHS-H4).
