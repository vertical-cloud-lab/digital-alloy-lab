# P-08a HEPA filter change

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.2, 2026-12-18
> (independent review fixes, issue 491).
> Closes the every-step video's gaps at 3:05:21 (beat 8.0026, "Not written yet: the filter procedure, to be agreed
> with EHS before the first aluminum build") and 3:12:52 (beat 8.0062, "Not written yet: the filter procedure").
> **Not settled here:** the element and its change point (the rated final pressure drop, beat 8.0020) are the gas and
> filtration thread's to choose, and the pressure-drop gauge (beat 8.0061) with them (issue 495, PR 517, still open on
> 2026-12-18). §2 quotes PR 517's picks as they stood; check them when it merges. Reviewers: EHS (the whole
> procedure, the glove bag, and the passivation route with the waste contractor; questions EHS-H1 to EHS-H5 in
> [`questions-ehs-lso.md`](questions-ehs-lso.md)).
> Brought in line with the $35,000 plan's `now` set (`budget-35k/README.md`), 2026-12-17: the housing is opened in an
> argon-flushed glove bag, not a glovebox; the lab's full-face respirators; the room's Amerex B570.
> **No HEPA change after an aluminum build until EHS-H1, H2, H3 and H5 are answered** (§7). Before the first aluminum
> build the element is clean and is changed like any filter.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. Why it needs its own procedure

- **The element holds the build's condensate:** fine, oxide-poor aluminum that can ignite when it meets air (*source*:
  maintenance plan, "Filter change"). LPBF condensate has "very low minimum ignition energy (< 1 mJ)"; aluminum filter
  dust runs at a KSt of 964 bar·m/s with an MIE under 3 mJ (*source*: `safety.md` §7.1; PR 266's
  [`powder-spec.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-260-20261113-2332/desktop-lpbf/powder-spec.md)
  §6, the same file on PR 517's
  [branch](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/ft1-gas-powder-order-gaps-20261217/desktop-lpbf/powder-spec.md);
  both open).
- **Water is the known way to get this wrong.** In 2023, at an LPBF machine maker in Shanghai, water sprayed on aluminum
  dust in a dust-collector filter made hydrogen, and water poured on the hot filter set off a second deflagration; two
  people died (*source*: maintenance plan, after Dust Safety Science).
- **NFPA 660 22.15** (section number mapped from the committee draft, not read): condensate on filter media and in
  containers "shall be passivated using mineral oil or water, unless a DHA determines that dry or air passivation
  methods are as effective as these wet methods in inhibiting the spontaneous flash fire hazard" (*source*: the
  combustible metals committee's second-draft report, SR-169, its 12.15.5.4, read 2026-12-18; `powder-spec.md` §6
  maps its 12.x to the published 22.x). So the exception covers dry or air passivation only.
- **NIST's metal-AM lab** flagged filter changes as the main hazard of its machine, and its changes on an EOS M270 took
  about an hour with two people (*source*: `safety.md` §7.4; maintenance plan, after NIST TN 1801).

## 2. FT-1's filter

- **What it is:** a HEPA housing and element, McMaster 5169K72 + 9179K14 (parts.csv G4), on the once-through
  exhaust: box, collector, HEPA, check valve, building exhaust (*source*: README §3.4). It lies on a made V cradle under
  the exhaust's check valve (Control Devices CB75), on a hex nipple, its outlet toward the exhaust's O₂ transmitter
  (*source*: parts.csv G4's and G3b's notes; the transmitter, G6, is `later`, `budget-35k/README.md`, the G6 cut).
  Its ports are 1/2 in. NPSC (G4's note). The housing is steel, Ø3 3/4 in. (95 mm) by 3 5/8 in. (92 mm) high, with its
  inlet boss 57 mm from the axis and bracket tabs at ±61 mm (*source*: `desktop-lpbf/vendor-parts.csv`, from McMaster's
  CAD); the element is 2 1/2 in. across, 1 1/2 in. bore and 2 11/16 in. high (*source*:
  `desktop-lpbf/mcmaster-parts.csv`). Its lid is held by two bail clips, which open by hand (*source*:
  `cad/vendor/gas-vacuum/FIDELITY.md`, from McMaster's CAD).
- **The order as drawn isn't README §3.4's.** The CAD puts the check valve ahead of the housing: the exhaust tee, the
  CB75, the hex nipple, the housing's side inlet, and its outlet open toward G6's place, with no duct to the building
  exhaust drawn (*source*: `cad/vendor/gas-vacuum/gv_model.py`, `box_exhaust_outside()`). So between builds the
  element's outlet side is open to the room, whatever the check valve does (*gap*: which order is meant, and the duct,
  are the gas thread's; [P-08b](08b-dust-hazard-analysis.md) §6 and §11).
- **What is on it:** the condensate the cross-flow carries out of the box (96–99 % of the fume released low over the
  bed in the CFD, *model*: README §3.4). How many grams a build leaves there hasn't been weighed (*gap*; P-07h's
  estimate is grams or less a build).
- **During the vent** the argon is off and air comes in through the vent valve's inlet filter (G-03) at about 10 L/min
  until the exhaust reads 19.5 % O₂: 19 min in the simulated 2 mm build (*source*: control README §1 and §1.1;
  `supervisor.py` `finish()`). Until G6 is fitted, the vent is a timed air purge ([P-06a](06a-operating-sop.md) §7
  step 3). With the door-top vent (G9) shut, that air leaves through the exhaust, and so through the housing
  (*estimate*). How far it passivates the element isn't known (*gap*). So when the housing's valves are closed after
  the vent (§5 step 2), its gas is argon, air or a mix, and nobody knows which. Treat every used element as
  unpassivated.
- **When to change it: whichever comes first of**
  1. **the pressure-drop change point the gas and filtration run sets.** On PR 517's branch (open, read 2026-12-18):
     keep the McMaster 9179K14 element; the gauge across the housing (G4b, a Dwyer MSX-W12-IN-LCD, 0-5 in. w.c., to
     the Pi as G-17) and the two spare elements are `later`, "after first coupons" (its `gas-monitoring/README.md`,
     "Under the $35,000 cap"). The element may rise by R − 2 mbar − p₀ over its reading when new, at the build's flow,
     where R is the relief's set point and p₀ the box's pressure while lasing with a new element. That gives a change
     at a rise of 7.5 mbar (3.0 in. w.c.) on the Ø40 bed, with a warning at 5.5 mbar, and at 1.5 mbar on the T3 bed
     with the CB75 check valve and the larger exhaust bores (*model*: PR 517's §3.3, from `fast_track.py`'s exhaust
     budget). With the CB75 and the bores as drawn, the T3 bed has no change window: its relief would have to open from
     23.2 mbar, over the 20 mbar ceiling (*model*: PR 506's `wiring/out/gas-calc.md`, open; PR 517 §3.3, "don't
     run"). Recompute both at commissioning from the relief's real set point. Compare readings at the same flow only.
     No rated final drop is published for the element (*source*: PR 517 §3.1);
  2. **a count of builds**, which PR 517 leaves to this procedure: after 10 builds the first time (*estimate*), or
     sooner if parts show more porosity. (A plume that lingers would show on the layer camera, MON1, which is `later`,
     `budget-35k/README.md`, the MON1 cut; the box has no viewing window.) Weigh what comes out of the first elements
     (§5 step 10) and set the count, or a mass, from that.

  A clean HEPA reads about 0.25 kPa (1 in. of water) (*source*: maintenance plan, weekly). G4's own drop at 86 L/min
  isn't published (an estimate of 0.9–2.3 mbar for its media, *source*: G4's note). The plan expects 2–12 changes a year
  as designed, 2–8 per 250 days of running with a settling trap (*estimate*: beat 8.0061; maintenance plan).
- **Until G4b is fitted, read the rise on the box's own gauge** (PR 506's Dwyer Magnehelic 2010, 0-10 in. w.c., on
  the gas panel: `now` in its `wiring/out/bom-rows.csv`, W13; PR 506, open), at the build's set flow: the element's
  drop is the only exhaust term that grows with use, so the box's rise is the element's (*source*: PR 517 §3.3, open).
  Log p₀, the box's reading while lasing with a new element, at commissioning and at each change. On the Ø40 bed at
  27 L/min, warn and order a spare at p₀ + 5.5 mbar (14.0 mbar, 5.6 in. w.c.), change at p₀ + 7.5 mbar (16.0 mbar,
  6.4 in. w.c.), and never let the box pass R − 2 mbar while lasing (16.5 mbar, 6.6 in. w.c., at R = 18.5) (*model*:
  the same section). The T3 bed with the CB75 changes at a 1.5 mbar rise (0.6 in. w.c.), small on a 10 in. dial: read
  it with care, or fit G4b first (PR 517's *estimate*). At commissioning, recompute the change as R − 2 − p₀ from the
  relief's real set point and the measured p₀, rounded down to the next 0.5 mbar (PR 517 §3.3). The count of builds
  (2.) applies as well.

## 3. The proposed method: close the housing (its gas unknown), open it in the glove bag, drop the element into oil

Three routes are on the table (*source*: maintenance plan; `safety.md` §7.2; NFPA 660 22.15 as cited):

| Route | How | For | Against |
|---|---|---|---|
| **A. Mineral oil (proposed)** | the housing closed by its valves after the vent, its gas argon, air or a mix (§2); opened in the argon-flushed glove bag once a handheld meter reads EHS's O₂ number; the element straight into a steel can of mineral oil | named in NFPA 660 22.15; no hydrogen; the glove bag is in the `now` set (Sigma-Aldrich AtmosBag Z530212, `budget-35k/adds.csv` A01), and the housing with its valves fits it with room to work (*estimate*: about 0.3 m long against the bag's 39 × 48 × 15 in.) | needs isolation valves on the housing (not in the design); the bag's polyethylene film isn't static-dissipative, and nothing in the kit reads the O₂ inside it ([P-07a](07a-hopper-fill.md) §1), so EHS has to accept it and set the number (question EHS-H2). The bag evidence in the repo (`pareto/safety/options.csv`, SAF-GLOVEBAG, line 61) is for a different bag, Thermo 092717.LK, 27 × 17 × 12 in., not the AtmosBag. The glovebox (parts.csv P1) is `later` (`budget-35k/README.md`, the P1 cut) |
| B. Controlled oxidation | step the oxygen in argon (0.1 %, 1 %, 5 %, 21 %) with a thermocouple in the cake, pausing until it cools; or air at no more than about 0.3 L/min | leaves a dry element; the draft's exception for "dry or air passivation" (§1), if the DHA shows it as effective | needs a gas-mixing setup and a thermocouple FT-1 doesn't have; the steps are an estimate for the DHA to confirm (*source*: `safety.md` §7.2) |
| C. Water | flood the element before it is opened | named in NFPA 660 22.15; the usual practice in one maker's patent (*source*: maintenance plan) | 1.25 L of hydrogen per gram of aluminum (*source*: `safety.md` §7.2): only with venting and a hydrogen assessment, and only if EHS chooses it |

**Route A needs parts not in the design** (rows in [`tools-and-supplies.csv`](tools-and-supplies.csv), phase
`later`: bought before the first HEPA change after an aluminum build, so outside the $35,000 `now` total; the gas and
filtration thread may fold them into its own pick):
- **two 1/2 in. stainless ball valves**, one on each port of the housing, so it can be closed and taken off as a
  unit, with unions outside them. The loop option already has the same idea at 3/4 in. (parts.csv G11g, at qty 0 for
  once-through). Today the housing hangs on a hex nipple under the check valve (G3b), so the valves change that joint:
  a change for the gas thread's drawing, not made here;
- **the fittings that join them.** The housing's ports are 1/2 NPSC female, which take NPT male (*source*:
  `desktop-lpbf/mcmaster-parts.csv`), and the valves and unions are female at both ends, so each port runs: close
  nipple, valve, close nipple, union. The inlet union's far half threads straight onto the CB75's hex nipple; the
  outlet union's far half is the discharge, as drawn (*estimate*);
- **blanks for the four open ends** once the housing is off: two on the machine, two outside the housing's valves. A
  pipe cap can't close a union's face, so each end takes the mating half of a spare union with a plug in its pipe end:
  two spare unions and four plugs (*estimate*).

**Where they go** (*gap*, for the gas thread's drawing): each port's stack adds about 110 mm (*estimate*: a valve and a
union end to end, less thread engagement; neither length was read). As drawn, neither port has that room. The inlet
hangs 30 mm under the CB75 with the housing resting on the bench, and the outlet is about 40 mm from G6's sensor face
(*source*: `gv_model.py`, `box_exhaust_outside()`). So the housing moves, or the line turns with an elbow. (The
keep-out note at `cad/ft_electrical.py` line 78, "the HEPA at x 275-365, y -210 to -120", doesn't match where
`gv_model.py` draws the housing, about x 226-319, y 224-320, under the exhaust tee at x 275, y 272; FT-1V's cradle
clearance at line 496 of the same file agrees with `gv_model.py`.)

**The gauge's taps** (PR 517 puts a 1/8 NPT tap in the line on each side of the housing): with the valves fitted, put
the taps between the housing and its valves, so the gauge reads the housing alone, and take the gauge's two tubes off
(capping the taps) before the housing comes off (*estimate*; for the gas and filtration thread's drawing).

## 4. Before the change

1. **Two people, both trained to level D, and at least one of them also level B** ([P-06c](06c-training-records.md)):
   level D builds on level A, who works under a level B user, while the shutdown in step 2 and the bleed in step 3
   are a level B user's (*source*: P-06c §2's table). The first change with EHS told in advance (question EHS-H1).
2. **The machine idle and cold:** the last build at SAFE TO OPEN, the plate under 60 °C (*estimate*), the key out.
   Until the exhaust's percent-range O₂ transmitter (G6) is fitted, the build's vent is a timed air purge
   ([P-06a](06a-operating-sop.md) §6 step 1 and §7 step 3; `budget-35k/README.md`, the G6 cut).
3. **Close and bleed the argon, then lock out** ([P-06f](06f-lockout-tagout.md) §4's HEPA row):
   - close the cylinder valve and tag it (E8);
   - **with E2 still on and the room O₂ monitor reading,** open the ARGON and VENT valves until both of the
     regulator's gauges read zero, then close them (*gap*: `ftctl` has no command yet to open a valve by hand). The gas
     leaves through the box and the housing, whose valves are still open, and through the vent's inlet filter;
   - only then lock the control cabinet (E2, its plug lockout) and the stages' 48 V supply (E4, its own plug lockout).
     E2 stops the heaters, the Pi node and so `ftctl`, and the scan controller board. The stages run off E4, a separate
     plug, so E2 alone doesn't stop them ([P-06f](06f-lockout-tagout.md) §3); E4 is locked so nothing in the box moves
     while its exhaust is open (*estimate*; P-06f §4's HEPA row).
   - **E2 also turns off the room O₂ monitor,** which runs on the cabinet's 24 V supply (*source*:
     `control/power-budget.csv`, circuit B, "2 x OX-6"). While E2 is locked, CB 154 has no O₂ monitor (question
     EHS-O8; step 8).
4. **Clear the area** of other combustibles and ignition sources: no grinding, hot work or open flames in the room
   (*source*: maintenance plan; `safety.md` §12 item 6). **No tools in the bag:** S18 is only an aluminum-bronze scoop
   and spatula (parts.csv), so the unions and valves are worked outside the bag with the housing closed (§5 steps 2-5),
   with the lab's own wrenches, and in the bag the lid's two bail clips open by hand (§2).
5. **At hand:** the room's Class D extinguisher (S3: the Amerex B570, in CB 154 since February 2026, issue 126; it
   covers the bench within 75 ft of travel, NFPA 10, `budget-35k/README.md`, the S3 cut; *gap*: no record says it is
   wall-mounted yet, `pareto/byu-built/inventory.csv`; question EHS-O7) and the Class D agent or dry sand (S19); the
   bonding cables (S17); a touch-free thermometer (not in the `now` set: a `lab` row in
   [`tools-and-supplies.csv`](tools-and-supplies.csv)).
6. **PPE, for both people:** the lab's two full-face respirators (in place of S13 and S14: "already in the lab",
   `budget-35k/README.md`, the S13/S14 cut), with NIOSH P100 filters, for a person fit-tested on them that year. The
   inventory lists their filters as P3, the EN class, so the label must show NIOSH P100 approval (*source*:
   `pareto/byu-built/inventory.csv`). The lab has two, shared with the atomizer, so both people must be fit-tested on
   them. With the full facepiece on, separate goggles aren't needed. Also the FR coat (S15) and nitrile gloves (S16)
   (*source*: `safety.md` §7.3; what EHS requires is question EHS-P1).
7. **The glove bag, ready but open** (the AtmosBag Z530212, [P-07a](07a-hopper-fill.md) §1, on a clear bench): in it, a
   steel can for the element, one of S21's 1 gal cans (bom-full B0500, Uline S-7342; PR 517, open, buys six McMaster
   4084T66 in its place, 6 1/2 × 7 1/2 in., its `budget-35k/adds.csv` A32; the element, 2 1/2 in. across and
   2 11/16 in. high, fits either), with about 1.9 L of mineral oil, enough to cover the element by at least 2 cm
   (*estimate*: a can about 165 mm across inside; as [P-07h](07h-fines-waste.md) §3); its lid; a
   label; the wipes, damp with mineral oil (question EHS-W5), lying in the can's oil until used; the new element in its
   bag; S17's bonding cables (§5 step 6); and a handheld percent-range O₂ meter with its sensor inside the bag (*gap*:
   which meter, and whether it may go in a bag with fines; question EHS-H2).
   **Weigh the closed can** with its oil and the wipes in it, outside the bag, on a balance that takes it (about
   2.2 kg, *estimate*) to 0.1 g: a borrowed top-loading balance, a `lab` row in
   [`tools-and-supplies.csv`](tools-and-supplies.csv). Nothing is weighed in the bag: the 0.001 g balance stops at
   120 g, would come out with fines on it, and the element goes straight into the oil.
   The bag is zipped and purged once the housing is in (§5 step 6).
8. **Its argon** (*gap*): step 3 locks FT-1's one cylinder (G2) shut, and the plan has no hose from a cylinder to the
   bag (P-07a §1). Either the bag is filled from another cylinder, which would be a fourth in CB 154 (PR 517 counts
   FT-1's own as a third beside the atomizer's two, its `gas-monitoring/README.md`, open), or from a branch the lockout
   doesn't close; the gas and filtration thread and EHS to settle it (question EHS-H5; [README](README.md) §4 finding
   16). Three fills of the 280 L bag take up to 0.84 m³ (*model*: 3 × 280 L), about 9 % of a size-300 cylinder's
   9.5 std m³ (*source*: parts.csv G2b), and each flattening pushes the bag's gas out at the bench. **With E2 locked
   the room monitor is dark** (step 3), so the bag is flushed only while a portable O₂ monitor (borrowed from EHS,
   question EHS-O4) reads in the breathing zone, or before E2 is locked, which takes the housing off under E8 alone
   (*gap*: which of the two, for EHS, question EHS-O8). Without argon for the bag, or without an O₂ reading in the
   room while it is flushed, the element isn't changed after an aluminum build (§7).

## 5. The change

1. **Check the bleed held:** both of the regulator's gauges at zero (§4 step 3). The box is at air after the build's
   vent; the housing's gas is unknown (§2).
2. **Close both isolation valves** on the housing (route A's added parts).
3. **Read the housing's temperature** with the touch-free thermometer, on its painted can (*estimate*: bare metal reads
   low), before anything is undone. Go on only if it is within 5 °C of the room (*estimate*). If it is warmer, or
   rising, leave it closed, keep people back and read it again in 10 min; if it keeps rising, the condensate inside
   may be oxidizing: call EHS (*estimate*). `ftctl` vents only below 60 °C "so hot fresh condensate meets air slowly"
   (*source*: `config.py`, `open_plate_C`), but nothing reads the housing itself.
4. **Bond** the housing to the frame with the bonding cable before undoing anything (*source*: `safety.md` §7.3).
5. **Undo the two unions** outside the valves, lift the housing with its valves off the cradle, and blank the four open
   ends with the spare union halves (§3). Wipe each opened face with an oil-damp wipe before it is blanked
   (*estimate*). Keep the housing level; don't knock it.
6. **Into the glove bag** through its open zipper, with the kit (§4 step 7), and **move the bond into the bag.** It
   needs two bonds in the bag, the housing and the oil can, and S17 has one retracting cable with two clamps plus two
   10 ft grounding wires (*source*: parts.csv S17). Clamp the cable between the housing and the can, and run one
   grounding wire from the can to building ground, both led out through the closure (*estimate*; *gap*: how, as P-07a
   §1). That wire is taken off the box for the change and goes back in §6 step 1. Zip the bag shut, and purge it
   (§4 step 8 says when): fill it with argon and flatten it, three times (*estimate*, as [P-07a](07a-hopper-fill.md)
   §1). A bag has no antechamber and no vacuum cycle, so the closed housing never holds pressure against an evacuated
   chamber (*estimate*).
7. **Read the bag's O₂** on the handheld meter. Open the housing only once it reads at or below the number EHS sets
   (question EHS-H2). If it doesn't get there, purge again, up to two more times (*estimate*); then stop, leave the
   housing closed and call EHS.
8. **In the glove bag:** open the housing's lid (its two bail clips) and lift the element straight into the oil can.
   Wipe the housing's inside with the wipes from the can, wring them out over it, and drop them back in. Put the
   can's lid on loosely (*estimate*: any gas the oil displaces can leave), and close it after 1 h (as P-07h §3).
9. **Fit the new element,** weighed and logged first, and close the housing. Unzip the bag only once the housing is
   closed and the can's lid is on (*estimate*). Open the housing's valves only once it is back on the machine.
10. **Weigh the closed can** once its lid is closed, on the same balance as in §4 step 7: the gain, less the old
    element's mass when new (from its log), is the condensate, to about ±2 g (*estimate*: some oil stays on the
    housing's wall). It sets §2's count.
11. **Refit the housing,** take off the blanks, make the unions, open the valves.
12. **Label the can** (contents: aluminum condensate in mineral oil, HEPA element; date; build count; who) and take it
    to the waste place ([P-07h](07h-fines-waste.md) §4). Log it in the powder log
    ([`forms/powder-log.csv`](forms/powder-log.csv)).

**If the element warms, smokes or glows** at any step: drop it into the oil can or cover it with the Class D agent or
sand; if it spreads, leave and call 911 ([P-06a](06a-operating-sop.md) §9.1). **Never water.** If it happens outside the
glove bag, stop the change there and call EHS. **If the bag itself catches fire,** its film is fuel: leave it, get out,
pull the alarm and call 911 ([P-08c](08c-incident-plan.md) §3).

**If the bag tears, or a glove leaks, with the housing open:** drop the element into the oil can and close the
housing, then treat it as [P-07a](07a-hopper-fill.md) §7's torn bag: respirator on, unzip, take everything out;
condensate outside the bag is a spill ([P-07b](07b-spill-response.md)). The next change needs a new bag (*estimate*).

## 6. Restart

1. **Release the lockout** (E4 and E2, then E8) as [P-06f](06f-lockout-tagout.md) §5 step 9 has it, with its checks
   after service. Put the grounding wire back on the box and check every bond with an ohmmeter (P-08b §8). With E2 on,
   the room O₂ monitor comes back: it must read about 20.9 % before the cylinder is opened, as in the daily check
   ([P-06a](06a-operating-sop.md) §4.1).
2. **Both isolation valves open, their handles tied or tagged open** (*estimate*: a cable tie and a tag, "OPEN:
   HEPA exhaust"), checked by the second person before the next build. A shut valve stops the cross-flow and sends the
   argon out through the box's relief, whose window is 18.5-20 mbar on the T3 bed with the larger bores (*model*: PR
   506's `wiring/out/gas-calc.md`, open). Nothing in `ftctl` sees that until the box-pressure transmitter (G6b,
   `later` on PR 517) is fitted; only PR 506's box gauge shows it. The SOP's daily check needs the same line
   ([P-06a](06a-operating-sop.md) §4.1).
3. **Leak check:** close the box, hold it at +10 mbar and watch the decay (*source*: maintenance plan; beat 8.0062).
   Then **purge** as for a build ([P-06a](06a-operating-sop.md) §4.2); the exhaust's O₂ on the trace analyzer (G5)
   must fall as usual.
4. **Log the new element's zero** for the next change point, at the build's flow: its drop on G4b once that is
   fitted, and the box's pressure while lasing, p₀, on PR 506's gauge until then (*source*: beat 8.0062; PR 517 §3.3
   asks for both).
5. **The service log** ([`forms/service-log.csv`](forms/service-log.csv)): date, the two people (`who`,
   `second_person`), the builds since the last change (`builds_since_change`), the pressure drop before and after
   (`dp_before_mbar`, `dp_after_mbar`: the box gauge's rise until G4b is fitted), the can's id (`can_id`), the bond
   readings (`bond_ohm`), anything unusual; and a downtime-log row.

**Time:** 0.5–2 h once written and practiced (*estimate*: the maintenance plan's model input), plus passivation away
from the machine.

## 7. If route A can't be used

- **Until EHS-H1, H2, H3 and H5 are answered, no HEPA change after an aluminum build** (question EHS-H2's
  meanwhile). The element stays in its housing, and builds stop when it reaches its change point (§2).
- **EHS doesn't accept the plain glove bag** (its polyethylene film is insulating; the bag the repo's note is about,
  "insulating film, so not for routine sieving", is a different one, Thermo 092717.LK: `pareto/safety/options.csv`,
  SAF-GLOVEBAG; question EHS-H2): a static-dissipative bag, or the glovebox (parts.csv P1, `later`: "next budget (if
  EHS or the first loads call for a glovebox)"). Until one of them is accepted, the element isn't changed after an
  aluminum build.
- **No argon for the bag** while FT-1's cylinder is locked out, or no O₂ reading in the room while the bag is flushed
  (§4 step 8; questions EHS-H5 and EHS-O8): the same.
- **No handheld meter for the bag, or the bag doesn't reach EHS's number** (§5 step 7): the same.
- **No isolation valves yet** (they are `later` rows in [`tools-and-supplies.csv`](tools-and-supplies.csv)): don't
  change the element after an aluminum build until they are fitted, or until EHS accepts another route (question
  EHS-H3). (Before the first aluminum build, the element is clean and can be changed like any filter.)
- **EHS prefers route B or C:** this procedure is rewritten around it, with the hydrogen assessment in
  [P-08b](08b-dust-hazard-analysis.md) for route C (question EHS-H4).

## 8. What this draft doesn't settle (for the gas and filtration thread)

- **Closing the valves before the vent.** Could the housing's valves be closed at the end of the build, before the
  vent, with the vent's air leaving through the door-top vent (G9) instead of the exhaust? The element would then stay
  under argon until it is in the bag. Each build would start with the valves to be opened (step 2 of §6).
- **Position switches on the two valves,** wired into `ftctl`, so a build can't start with either one shut.
- **The exhaust's order and its duct:** check valve before or after the housing, and the duct to the building
  exhaust, which isn't drawn (§2).
- **Where the valves, unions and blanks fit** (§3), and the gauge's taps with them.
- **A valve service command in `ftctl`** for the bleed in §4 step 3 (for the supervisor thread).
