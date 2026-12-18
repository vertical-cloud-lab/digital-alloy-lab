# P-07i Attendance: who stays with a running build, and overnight builds

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.2, 2026-12-18
> (independent review fixes, issue 491).
> Closes the every-step video's gap at 2:52:14 (beat 7.0052): "Not written: whether a build may run unattended, or
> overnight". Reviewers: EHS and the LSO (questions EHS-A1 to EHS-A3, LSO-A1).
> Brought in line with the $35,000 plan's `now` set (`budget-35k/README.md`), 2026-12-17.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. Why it needs a rule

- **Builds are long.** The 15 mm first-coupon build on the Ø40 bed (500 layers) is 5 h 44 min from start to
  safe-to-open, 4 h 21 min of it layers (*model*: `ftctl`'s simulation of that build,
  `video/every-step/ch7/sim-15mm-d40.json`; beats 7.0050 and 7.0059). Three T3 bars take 4.1-6.2 h of layers with the
  block 20 K under the plate, 5.5-11.0 h with both at 200 °C (*model*: README §3.10). Many builds will end after hours.
- **What stops FT-1 on its own** (*source*: README §3.7, beats 7.0035, 7.0047, 7.0051, 8.0030): the hard-wired chain cuts
  the laser on any open contact; a limit controller on its own thermocouple cuts the heaters at 240 °C and latches;
  the room O₂ monitor shuts the argon; `ftctl` stops a layer above 1500 ppm O₂, holds before a layer at 1000 ppm, and
  ends in a safe stop on any fault.
- **What nothing watches yet:** the HEPA's pressure drop (no gauge, *gap* 8.0061) and so a loading filter; smoke or a
  glow in the box (no detector in the design); the argon's level (no transducers, *gap* 8.0013); and there is no
  alarm that reaches a person outside CB 154 (none in the design). PR 517 (still open) adds the HEPA gauge (G4b), the
  cylinder transducers (G2d) and an automatic changeover (G2c); PR 510 (still open) teaches `ftctl` to read a UPS.
- **What the $35,000 plan defers until after the first coupons** (`budget-35k/README.md`: the layer camera, extra
  thermocouples and G6 cuts): the layer camera (MON1), so nothing shows the layers from outside the box, which has no
  viewing window; the window ring's, the beam tube's and the box air's thermocouples (MON6, C7), so their watches wait
  (a fouled cover slide, a stray beam, the stages' 50 °C rating), and S6's 75 °C bimetal switches on the tube and the
  ring stay in the chain as the backstop ([README](README.md) §4 finding 13); and the exhaust's percent-range O₂
  reading (G6), so the vent at the end is timed (finding 10).
- **What others say:** NIH's SOP template for 3D printers with metal powders: "It is recommended not to leave 3D
  printers unattended (Note: Consult with DS to review operations involving lengthy printing time)" (*source*: NIH
  Division of Safety, `3d-printing-sop-for-metal-powders.docx`, read 2026-12-17). No university rule for overnight
  metal powder bed fusion was found in a short search.

## 2. The rule (draft)

**A. Commissioning (until the LSO's Class 1 check has passed and ten builds have run without a safety stop,
*estimate*):** a trained operator ([P-06c](06c-training-records.md), level B) stays in CB 154 for the whole build, from
the purge to safe-to-open. No exceptions.

**B. Routine builds in working hours:**

1. A trained operator is **responsible for the build** from the purge to safe-to-open, and is named in the attendance
   log ([`forms/attendance-log.csv`](forms/attendance-log.csv)).
2. **Until an alarm reaches the operator wherever they are, the operator or a second trained operator stays in
   CB 154 for the whole build,** from the purge to safe-to-open: today nothing outside the room would tell them (§1;
   C's first row; question EHS-A2). They **look at the machine at least every 30 minutes** (*estimate*): the O₂ trend
   on `ftctl`'s screen, and the argon cylinder's gauge, by eye (*source*: beat 7.0052's list). The looser rule this
   draft first proposed, the operator anywhere in the building within 5 minutes of the machine (*estimate*), waits
   for that alarm. The `now` set rents one cylinder for the Ø40 bed (G2), with no switch-over mid-build, so its
   contents are checked before the build ([P-07a](07a-hopper-fill.md) §1). Two of the beat's checks wait for parts
   the $35,000 plan defers (§1): the layer camera's frames for streaks, bumps and bare patches (MON1), and the window
   ring's temperature (MON6). Until they come, nobody sees the layers during a build (*gap*).
3. Hand-overs are to another trained operator only, in person, and are logged.
4. **A build starts only if a trained operator will be there until safe-to-open.** If not, shorten or split it, or
   start it another day.
5. The first hour of every build (the purge, the heat, arming and the first layers) is watched in person (*estimate*).
6. A build in HOLD (waiting for O₂ or box air) or HELD (PR 510's hold after a fault, still open and off by default) is
   never left: the operator stays until it resumes or ends (*estimate*). PR 510 ends a hold after 10 h (*source*: its
   `config.py`, `Hold.timeout_s`, after Moser et al. 2024).

**C. Overnight or unattended builds: not allowed** until EHS and the LSO agree in writing, and all of these exist:

| Needed | Status |
|---|---|
| An alarm that reaches a person outside the room: `ftctl` faults, the room O₂ monitor, smoke or heat | not designed (*gap*) |
| A smoke or heat detector over the machine, or confirmation that CB 154's own covers it | not known (question EHS-A2) |
| A gauge on the HEPA's pressure drop, logged and alarmed | proposed in PR 517 (G4b, read by the Pi as G-17, with a warning at 3/4 of the change point), not merged (*gap* 8.0061) |
| Argon for the whole build plus margin, read by transducers | the `now` set rents one cylinder for the Ø40 bed (G2), and the T3 bed's two-cylinder header (G2b) waits for the College of Engineering's industrial hygienist (`budget-35k/README.md`, "Kept"); PR 517's transducers (G2d) and changeover (G2c) aren't merged (*gap* 8.0013) |
| Notice of outages on the chiller's own 120 V 20 A circuit: the `now` set cools the laser with a TEYU CW-6000DN chiller (`budget-35k/adds.csv` A06), and the building loop (L10w) is `later` (`budget-35k/README.md`, "Cooling"). A loss of flow while the laser is armed faults the build (`ftctl`'s COOLING_FAULT on the head's flow switch, `control/io-list.csv` H-03, WATER_OK), and the laser stops itself when its water warms: 1.6-2.9 min for the building loop (*model* beat 8.0068), not modeled for the chiller (*gap*) | the circuit is Facilities' work and isn't installed yet; outage notices open with Facilities (*gap* 8.0069) |
| A view of the layers from outside the room | the layer camera (MON1) is `later`: after first coupons (the layer camera cut) |
| The window ring's, the beam tube's and the box air's temperatures, logged and alarmed | MON6 and C7 are `later`: after first coupons (the extra thermocouples cut; [README](README.md) §4 finding 13) |
| At least 25 attended builds of the same kind without a safety stop, logged (*estimate*) | none yet |
| A UPS on the controls, so a power cut ends in a known state | `ftctl` can read one (PR 510, not merged); the UPS itself is not in parts.csv (*gap* 8.0084) |

**D. Lone work.** Whether one trained person may run FT-1 alone in CB 154 is EHS's to say (question EHS-A1). This
draft asks for a second person **in the room** for open powder at the machine (filling the hopper, the cup and the
overflow, depowdering), the HEPA change (always two people, [P-08a](08a-hepa-change.md)) and any service that needs a
lockout ([P-06b](06b-service.md) §4) (*estimate*; question EHS-P4 asks whether EHS requires it for powder); and for
someone who knows the operator is there for everything else.

## 3. Record

The attendance log: build id, start and end, who was responsible, hand-overs with times, and each check (time,
what was seen). `ftctl`'s own build log keeps the machine's side.
