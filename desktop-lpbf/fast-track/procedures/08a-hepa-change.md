# P-08a HEPA filter change

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.1, 2026-12-17 (issue 491).
> Closes the every-step video's gaps at 3:05:21 (beat 8.0026, "Not written yet: the filter procedure, to be agreed
> with EHS before the first aluminum build") and 3:12:52 (beat 8.0062, "Not written yet: the filter procedure").
> **Not settled here:** the element and its change point (the rated final pressure drop, beat 8.0020) are the gas and
> filtration thread's to choose, and the pressure-drop gauge (beat 8.0061) with them (issue 495, PR 517, still open on
> 2026-12-17). §2 quotes PR 517's picks as they stood; check them when it merges. Reviewers: EHS (the whole
> procedure, the glove bag, and the passivation route with the waste contractor; questions EHS-H1 to EHS-H4 in
> [`questions-ehs-lso.md`](questions-ehs-lso.md)).
> Brought in line with the $35,000 plan's `now` set (`budget-35k/README.md`), 2026-12-17: the housing is opened in an
> argon-flushed glove bag, not a glovebox; the lab's full-face respirators; the room's Amerex B570.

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
  (*source*: parts.csv G4's and G3b's notes; the transmitter, G6, is `later`, `budget-35k/README.md` cut 20). Its ports
  are 1/2 in. NPSC (G4's note). The housing is steel, Ø3 3/4 in. (95 mm) by 3 5/8 in. (92 mm) high, with its inlet boss
  57 mm from the axis and bracket tabs at ±61 mm (*source*: `desktop-lpbf/vendor-parts.csv`, from McMaster's CAD); the
  element is 2 1/2 in. across, 1 1/2 in. bore and 2 11/16 in. high (*source*: `desktop-lpbf/mcmaster-parts.csv`).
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
     sooner if parts show more porosity. (A plume that lingers would show on the layer camera, MON1, which is `later`,
     `budget-35k/README.md` cut 11; the box has no viewing window.) Weigh what comes out of the first elements (§5
     step 6) and set the count, or a mass, from that.

  A clean HEPA reads about 0.25 kPa (1 in. of water) (*source*: maintenance plan, weekly). G4's own drop at 86 L/min
  isn't published (an estimate of 0.9–2.3 mbar for its media, *source*: G4's note). The plan expects 2–12 changes a year
  as designed, 2–8 per 250 days of running with a settling trap (*estimate*: beat 8.0061; maintenance plan).
- **Until the gauge is fitted,** the count of builds is the only trigger.

## 3. The proposed method: close it under argon, open it in the glove bag, drop it into oil

Three routes are on the table (*source*: maintenance plan; `safety.md` §7.2; NFPA 660 22.15 as cited):

| Route | How | For | Against |
|---|---|---|---|
| **A. Mineral oil (proposed)** | the housing closed under argon, opened in the argon-flushed glove bag, the element straight into a steel can of mineral oil | named in NFPA 660 22.15; no hydrogen; the glove bag is in the `now` set (Sigma-Aldrich AtmosBag Z530212, `budget-35k/adds.csv` A01), and the housing with its valves fits it with room to work (*estimate*: about 0.3 m long against the bag's 39 × 48 × 15 in.) | needs isolation valves on the housing (not in the design); the bag's polyethylene film isn't static-dissipative and nothing reads the O₂ inside it ([P-07a](07a-hopper-fill.md) §1), so EHS has to accept it (question EHS-H2). The glovebox (parts.csv P1) is `later` (`budget-35k/README.md` cut 5) |
| B. Controlled oxidation | step the oxygen in argon (0.1 %, 1 %, 5 %, 21 %) with a thermocouple in the cake, pausing until it cools; or air at no more than about 0.3 L/min | leaves a dry element | needs a gas-mixing setup and a thermocouple FT-1 doesn't have; the steps are an estimate for the DHA to confirm (*source*: `safety.md` §7.2) |
| C. Water | flood the element before it is opened | named in NFPA 660 22.15; the usual practice in one maker's patent (*source*: maintenance plan) | 1.25 L of hydrogen per gram of aluminum (*source*: `safety.md` §7.2): only with venting and a hydrogen assessment, and only if EHS chooses it |

**Route A needs two parts not in the design** (rows in [`tools-and-supplies.csv`](tools-and-supplies.csv), phase
`later`: bought before the first HEPA change after an aluminum build, so outside the $35,000 `now` total; the gas and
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
   Until the exhaust's percent-range O₂ transmitter (G6) is fitted, the build's vent is a timed air purge
   ([P-06a](06a-operating-sop.md) §6 step 1 and §7 step 3; `budget-35k/README.md` cut 20).
3. **Lock out** as [P-06f](06f-lockout-tagout.md) §4 has it for the HEPA element: the argon (E8, the cylinder valve
   closed and tagged) and the control cabinet (E2, its plug lockout), so the stages and heaters can't start while the
   housing is off.
4. **Clear the area** of other combustibles and ignition sources: no grinding, hot work or open flames in the room;
   non-sparking tools (S18) (*source*: maintenance plan; `safety.md` §12 item 6).
5. **At hand:** the room's Class D extinguisher (S3: the Amerex B570, in CB 154 since February 2026, issue 126; it
   covers the bench within 75 ft of travel, NFPA 10, `budget-35k/README.md` cut 8; *gap*: no record says it is
   wall-mounted yet, `pareto/byu-built/inventory.csv`) and the Class D agent or dry sand (S19); the bonding cables
   (S17).
6. **PPE, for both people:** the lab's full-face respirator with P3 filters (S13, S14: "already in the lab",
   `budget-35k/README.md` cut 22), for a person fit-tested on it that year; its label must show NIOSH P100 approval
   (*source*: `pareto/byu-built/inventory.csv`). The lab has two, shared with the atomizer, so both people must be
   fit-tested on them. With the full facepiece on, separate goggles aren't needed. Also the FR coat (S15) and nitrile
   gloves (S16) (*source*: `safety.md` §7.3; what EHS requires is question EHS-P1).
7. **The glove bag, ready but open** (the AtmosBag Z530212, [P-07a](07a-hopper-fill.md) §1, on a clear bench): in it, a
   steel can for the element, one of S21's 1 gal cans (bom-full B0500; the element, 2 1/2 in. across and 2 11/16 in.
   high, fits one, *estimate*: the can's inside size isn't in the repo), with enough mineral oil to cover the element
   by at least 2 cm (*estimate*, as [P-07h](07h-fines-waste.md) §3); its lid; a label; mineral-oil-wetted wipes; the
   new element in its bag; and S17's bonding cables, led out of the bag (*gap*: through the closure, as P-07a §1).
   The bag is zipped and purged once the housing is in (§5 step 5).
8. **Its argon** (*gap*): step 3 locks FT-1's one cylinder (G2) shut, and the plan has no hose from a cylinder to the
   bag (P-07a §1). Either the bag is filled from another cylinder, or from a branch the lockout doesn't close; the gas
   and filtration thread and EHS to settle it (question EHS-H5; [README](README.md) §4 finding 16). Without argon for
   the bag, the element isn't changed after an aluminum build (§7).

## 5. The change

1. **With the argon closed** at the cylinder (§4 step 3), let the box and line settle to the room's pressure through
   the vent. (The box is at air after the build's vent; the housing may still hold argon.)
2. **Close both isolation valves** on the housing (route A's added parts).
3. **Bond** the housing to the frame with the bonding cable before undoing anything (*source*: `safety.md` §7.3).
4. **Undo the two unions** outside the valves, lift the housing with its valves off the cradle, and cap the open
   lines on the machine side. Keep it level; don't knock it.
5. **Into the glove bag** through its open zipper, with the kit (§4 step 7). Bond the housing and the oil can to
   ground with S17's cables, zip the bag shut, and purge it: fill it with argon and flatten it, three times
   (*estimate*, as [P-07a](07a-hopper-fill.md) §1; *gap*: how low that brings the O₂, which nothing reads). A bag has
   no antechamber and no vacuum cycle, so the closed housing never holds pressure against an evacuated chamber
   (*estimate*).
6. **In the glove bag:** open the housing and lift the element out. Weigh it, if the balance is in the bag and takes it
   (the 0.001 g balance stops at 120 g, *source*: its row in [`tools-and-supplies.csv`](tools-and-supplies.csv)),
   against its weight when new (step 7): the difference is the condensate, which sets §2's count. Then lower it
   straight into the oil can. Wipe the housing's inside with the oil-wetted wipes; they go into the same can. Put the
   can's lid on loosely (*estimate*: any gas the oil displaces can leave), and close it after 1 h (as P-07h §3).
7. **Fit the new element,** weighed and logged first, and close the housing. Unzip the bag only once the housing is
   closed and the can's lid is on (*estimate*). Open the housing's valves only once it is back on the machine.
8. **Refit the housing,** remove the caps, make the unions, open the valves.
9. **Label the can** (contents: aluminum condensate in mineral oil, HEPA element; date; build count; who) and take it to
   the waste place ([P-07h](07h-fines-waste.md) §4). Log it in the powder log ([`forms/powder-log.csv`](forms/powder-log.csv)).

**If the element warms, smokes or glows** at any step: drop it into the oil can or cover it with the Class D agent or
sand; if it spreads, leave and call 911 ([P-06a](06a-operating-sop.md) §9.1). **Never water.** If it happens outside the
glove bag, stop the change there and call EHS.

**If the bag tears, or a glove leaks, with the housing open:** drop the element into the oil can and close the
housing, then treat it as [P-07a](07a-hopper-fill.md) §7's torn bag: respirator on, unzip, take everything out;
condensate outside the bag is a spill ([P-07b](07b-spill-response.md)). The next change needs a new bag (*estimate*).

## 6. Restart

1. **Release the lockout** (E2, then E8) as [P-06f](06f-lockout-tagout.md) §5 step 9 has it, with its checks after
   service.
2. **Leak check:** close the box, hold it at +10 mbar and watch the decay (*source*: maintenance plan; beat 8.0062).
   Then **purge** as for a build ([P-06a](06a-operating-sop.md) §4.2); the exhaust's O₂ on the trace analyzer (G5)
   must fall as usual.
3. **Log the new element's pressure drop** on the gauge at the build's flow, and the box's pressure while lasing, as
   the zero for the next change point (*source*: beat 8.0062; PR 517 §3.3 asks for both), once the gauge is fitted.
4. **The service log** ([`forms/service-log.csv`](forms/service-log.csv)): date, the two people, the builds since the
   last change, the element's pressure drop before and after, the can's id, anything unusual; and a downtime-log row.

**Time:** 0.5–2 h once written and practiced (*estimate*: the maintenance plan's model input), plus passivation away
from the machine.

## 7. If route A can't be used

- **EHS doesn't accept the plain glove bag** (its polyethylene film is insulating, "so not for routine sieving",
  *source*: `pareto/safety/options.csv`, SAF-GLOVEBAG; question EHS-H2): a static-dissipative bag, or the glovebox
  (parts.csv P1, `later`: "next budget (if EHS or the first loads call for a glovebox)"). Until one of them is
  accepted, the element isn't changed after an aluminum build.
- **No argon for the bag** while FT-1's cylinder is locked out (§4 step 8): the same.
- **No isolation valves yet** (they are `later` rows in [`tools-and-supplies.csv`](tools-and-supplies.csv)): don't
  change the element after an aluminum build until they are fitted, or until EHS accepts another route (question
  EHS-H3). (Before the first aluminum build, the element is clean and can be changed like any filter.)
- **EHS prefers route B or C:** this procedure is rewritten around it, with the hydrogen assessment in
  [P-08b](08b-dust-hazard-analysis.md) for route C (question EHS-H4).
