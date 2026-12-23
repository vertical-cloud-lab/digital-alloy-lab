# Chapter 8, v2: what changed since v1

v1: 90 beats, about 18.7 min, 28 gap banners. v2: 89 beats, about 25.7 min (`es.py check 8`), 26 gap banners,
69 % of beats an image or a clip (41 images, 20 clips). The design is FT-1's as of 2026-12-18 (V2.md): the
$35,000 hardware cap, the Pico 2 scan controller board, the BYU screw piston with three build modules, one argon
cylinder used once through, the TEYU chiller and the laser's 208 V circuit.

## Removed

- **The Windows PC and its RTC4 card as the scan path** (v1's "The scan head and its card", "The PC, the Pi and the
  software", the PC's disk image). The Pi runs ftctl, the scan controller board drives the head (PR 556), and the used
  RTC4 is only the fallback, in a borrowed or refurbished PC.
- **The Teensy XY2-100 fallback controller** (v1's gap on "Scan head: restart"): replaced by the Pico 2 board.
- **Building chilled water** ("The cooling water stops", and the gap about Facilities' shutdown notices): FT-1 has
  its own chiller now; the water loop is a later line.
- **The argon manifold's cylinders, transducers and automatic changeover**: FT-1 has one cylinder, used once
  through; recirculation is later.
- **Two O₂ sensors cross-checking each other**: under the cap only the used trace analyzer; the percent sensor (G6)
  waits.
- **"Today, a fault ends the build"**: PR 510 adds hold and resume.
- To make room for the new material: the study's own chart, the anecdotes beat, the events chart, the X4
  sensitivity beat, "What the study could not settle", and the separate restart beats (ten of them) and the
  cracked-window and back-reflection follow-ups. Each restart now ends its fault's diagnose-and-fix beat.

## Added

- **What the cap changes for service**: no layer camera, window-ring thermocouples, percent O₂ sensor, bump-test kit,
  contact inputs, UPS or Windows PC (PR 562's `budget-35k/out/later.csv`, and its re-run of the budget).
- **Before each build**: the one argon cylinder against the build (argon-per-build chart from PR 562's
  `modules.json`); the chiller under the laser's 3.5 bar with PR 500's bypass (chiller-pressure chart); the right
  module plugged in (ID resistors, `MODULE_MISMATCH`).
- **Servicing the new parts**: the screw drive's tilt check (PR 561, risk 9); swapping a module cold; the modules'
  FKM seals and the tall module's hot tube; the cross-flow nozzle and collector (PR 562; their cleaning is a gap); the
  chiller's own service (fill, constant-temperature mode, alarm in series with the head's flow switch, bucket test;
  PR 500); the laser's 208 V circuit and two-pole breaker (PR 500); the scan controller board's faults, spares and
  reflashing (PR 556); falling back to the RTC4; the piston and hopper board against the Teensy; the used recoater
  with no encoder.
- **Spares under the cap**: what is bought now and what waits, in two tables.
- **Hold and resume** (PR 510): the hold-resume chart, the resume steps, and the fault flow redrawn with the hold.
- **The audit's risks that would show up as faults** (PR 561: four of its top ten risks and three register rows).
- **The HEPA change procedure and the incident plan** (PR 505, P-08a and P-08c).

## Numbers that changed (each read from its file by the builder)

- Monthly laser power: v1 had no pass mark; now within ±5 % of the set curve (PR 561).
- HEPA change: v1 had no change point; now a rise of 7.5 mbar on the Ø40 bed (warn at 5.5), 1.5 mbar on the T3, or
  after 10 builds the first time (PR 517; PR 505's procedure).
- Span gas, regulator and spare cell: v1 "not quoted"; now $120.99 + $409.95 and $572.00, all later (PR 517).
- Piston drag: v1's stroke-current check was a gap; now the screw piston's scale lag, warn 4 µm, stop 10 µm
  (PR 510, estimates).
- Recoater: re-homed every 5 layers, drift warn 6.1 µm, stop 50 µm, current capped (PR 510).
- Hold: up to 10 h, heaters on below 10,000 ppm O₂, reset at the machine within 15 min, at most 2 holds a layer,
  15 fault codes may hold, off by default (PR 510).
- Cooling: the chiller at 22 °C, constant mode (estimate); the bypass at 2.5 bar (2.0–3.0) on the chiller's gauge
  (PR 500, model); the pump's readings near shut-off, 2.7 / 2.8–4 / 5.2 bar (PR 561).
- Spares bought now: 2 cover slides (not 20), 4 spare scan boards beyond the one fitted, the RTC4 card.
- The budget: PR 562's re-run, $34,028.82 bought now, $971.18 under the cap; $26,069.18 of hardware waits.
- Argon: a three-bar T3 build takes 1.67–2.23 cylinders (PR 562), so the T3 builds one bar at a time.

## v1 gaps that open PRs answer

| v1 gap | Now |
|---|---|
| The stroke-current check in ftctl; the piston current logged each layer | PR 510 (scale lag and stroke logs) |
| The HEPA element's rated final pressure drop | PR 517 (change point from the box's relief) |
| How far the laser's power may drift | PR 561 (±5 %) |
| The monthly checks scripted in ftctl's commissioning module | PR 510 (`commission.monthly_checks`) |
| The certified span gas and spare cell, not quoted | PR 517 (priced; later under the cap) |
| Hold and resume in ftctl (two beats) | PR 510 (written, off by default) |
| The filter procedure (two beats) | PR 505 (drafted; awaiting EHS, still a banner) |
| The dust hazard analysis and the incident plan | PR 505 (drafted; awaiting EHS, still a banner) |
| PC and SD-card images, a read-only root, a spare Pi | PR 510's recovery.md (written; the spare card and Pi wait) |
| An input per contact | PR 510 (designed; the input module is a later line, still a banner) |
| The dew-point check at arming | PR 510 (`DEW_POINT`; its room sensor waits) |
| The Teensy XY2-100 fallback | PR 556 (the Pico 2 firmware; not on hardware yet, still a banner) |

## Gaps still open (banners in v2)

Not bought under the cap: most of the study's spares and gauges, the 20 cover slides, the cylinder's transducer, the
chiller's relief valve, the HEPA's pressure-drop gauge, the input module, the layer camera and window-ring
thermocouple, the bump-test kit, the spare Pi and card, a UPS. Not in the budget's total: PR 506's box gauge. Waiting
on people: EHS on the HEPA change and the incident plan; Facilities on the 208 V circuit; IPG on this laser's
back-reflection trip level. Not settled or not written: the screw drive's tilt on class C rails, cleaning the nozzle's
screens and the collector's baffle, the breakaway blade mount, the chiller in the reliability study, the Pico 2 board
on hardware (the Jan 12 bench gate). The files disagree on the piston's controller (custom-pcbs' board or the Teensy).

## Open PRs this chapter rests on

| PR | Pinned head | What the chapter takes from it |
|---|---|---|
| 510 | bda5bdc | ftctl: hold and resume, the fault table, stroke and re-home checks, monthly checks, recovery.md |
| 562 | 85ab455 | the build modules (ID resistors, seals, argon per build, CAD), the budget under the cap, later.csv |
| 561 | 7df1093 | the assumptions audit: ranked risks, the laser-power pass mark, the chiller's pressures, the rails |
| 517 | 4395741 | the HEPA's change point, the gauges, span gas and spare cell |
| 505 | 59cf1d8 | the HEPA change (P-08a), the incident plan (P-08c), service |
| 556 | efac29e | the Pico 2 scan firmware: faults, watchdogs, flashing, the RTC4 fallback |
| 500 | 7fdcf98 | the 208 V circuit and breaker, the chiller's hookup, bypass and bucket test |
| 506 | 2837a3a | the box gauge (Magnehelic) the HEPA's drop and the decay are read on |
