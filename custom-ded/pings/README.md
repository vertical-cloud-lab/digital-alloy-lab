# Drafted next pings for the copper DED (not posted)

Drafted 2026-12-16 by the issue 469 run, in the form of the desktop LPBF's children: the reconstruction children
348–353, the Pareto children 386–394 and the facility study, the 200 W study (450) and back reflection (451). **None of these
has been posted.** Each one is ready to paste as a new comment on issue 469, or on PR 471, with the opus handle in
front. The handle is left out here so that copying this file into a comment doesn't start a run by accident. Each
child opens a PR into `claude/custom-ded-cu-20261216` (PR 471), the way the LPBF children opened PRs into PR 294's
branch.

Order:

- **Wave A (decide before buying):** pings 1–3. Run them first and in parallel.
- **Wave B (CAD fidelity):** pings 4–9, six reconstruction children like 348–353. Run them in parallel on the
  current CAD. The fidelity roll-up of the 82 machine parts is 3 B, 52 D and 27 made (12 B, 58 D and 31 made with the 19-part robot scene) (`cad/FIDELITY.md`).
- **Wave C (after the build decision):** pings 10–12.

Every ping ends with the same logistics block, given once at the bottom of this file. Paste it under each ping.

---

## Wave A: decide before buying

### 1. CB 154 power for the copper DED (facility check)

**Copper DED, facility check: find the circuit a 1 kW DED laser can use in CB 154.** The study in PR 471
(`custom-ded/design/power_budget.py`, `out/power-budget.md`) found that the only possibly free circuit, the two-pole
outlet 1PA-3,5 (20 A assumed; its breaker is not on sheet E1.0), carries a 300–400 W laser at most with the rest of the machine. A 1 kW laser needs one of three
things:

- a new 208 V 40 A two-pole circuit;
- a 400Y/231 V panel on the atomizer's 30 kVA transformer, interlocked so the DED and the atomizer never run
  together;
- a panel on the 45 kVA transformer the atomizer's maker recommended (about 1.9 kW with both running).

1. Read everything the LPBF found about CB 154: PR 294's `desktop-lpbf/fast-track/day0/cb154-facility.md` and its
   chilled-water questions. Write the questions BYU Facilities must answer:
   - the breaker size, voltage and load of 1PA-3,5;
   - the spare capacity of the 480 V panel feeding the transformer;
   - whether the transformer is 30 or 45 kVA, and what a 400Y/231 V panel with a lockout interlock would take;
   - cost and lead time of each route.
2. Price both routes from public electrical-contractor data, labeled as estimates. Write a one-page Facilities request
   in the style of the LPBF's day-0 requests, and update `power_budget.py` with whatever is confirmed.
3. List what the Laser Safety Officer must review for a Class 1 enclosure around a 1 kW Class 4 laser
   (`custom-ded/safety/`), and draft that request too.

Results go in `custom-ded/day0/`.

### 2. Process trial before buying: atomizer powder on Mines' and Utah's DED

**Copper DED, process trial plan: set the window on machines the lab can already use, with its own powder.** The
melt-pool model in PR 471 (`custom-ded/sim/meltpool/`) says CuNi and NAB walls need about 0.4–0.7 kW of IR, and pads
on a cold plate need 1.1–1.6 kW. Its IR validation points needed only about half the liquid-pool power, so measure
it.

1. Write a test matrix for three machines:
   - the Colorado School of Mines FormAlloy X2 (1 kW IR, 4 feeders);
   - its Fronius CMT cobot;
   - the University of Utah InssTek MX-Lab (500 W IR).
2. Cover these materials:
   - the lab's atomizer C63000 NAB lot and a bought gas-atomized CuNi 90/10 lot (the lab has made only C63000);
   - ERCuNiAl wire;
   - 99.99 % Cu wire with TIG in an argon tent, after the 102 % IACS result in `custom-ded/routes/README.md`.
3. Vary power, speed, feed, preheat and head tilt. Plan single tracks, a 60 × 10 × 30 mm wall and density cubes for
   each (Archimedes, polished section, hardness, conductivity), and a two-feeder Cu-Ni gradient on the X2.
4. Give the powder each test needs, which the 0.5 kg lots must cover (`custom-ded/lab-fit/feedstock_use.csv`). Give
   shipping and handling for Ni-bearing powder, the schedule, and what each result would change in CuDED-1: laser
   power, preheat, feeder count, or local shielding against the chamber.

Contact no one. Draft the requests to the two labs for Sterling to send. Results go in `custom-ded/trials/`.

### 3. Back reflection for CuDED-1 (as issue 451 did for the LPBF)

**Copper DED, back reflection: how much of a 1 kW IR beam comes back into the head and the fiber, and what stops
it?**

- **What the study found.** The safety study (`custom-ded/safety/README.md`) estimates that 810–970 W can return
  from flat polished copper under a straight-down beam. The melt-pool notes (`custom-ded/survey/physics.md`) say a
  molten Cu pool still reflects about 85 % at IR. The LPBF's own back-reflection study was corrected in seven places
  before it held, so do this one carefully.
- **What to model.** Ray-trace the Chinese coaxial head's optics: collimator, focus lens, protective window and
  nozzle bore. Use real lens data if a datasheet exists, or the LPBF study's method if not
  (`desktop-lpbf/analysis/optics/back-reflection/` on PR 294's branch). Cover:
  - flat, convex-pool and powder-covered surfaces of Cu, NAB and CuNi;
  - head tilts of 0, 3, 6, 10 and 15 degrees;
  - the starting moment on a cold plate.
- **What to give.**
  - the power into the fiber core and cladding;
  - the heating of the window and nozzle;
  - what the laser makers' back-reflection protection tolerates (Raycus, MAX and IPG datasheets);
  - a return photodiode and trip-time design;
  - the power ramp, and the start-pad choice (steel pad, grit-blasted, or powder first).

Results go in `custom-ded/analysis/back-reflection/`.

---

## Wave B: CAD fidelity, six children in parallel (as 348–353)

Pings 4–9 share one body. Paste the header of each, then this body:

> **Copper DED, high-fidelity reconstruction N of 6: <subsystem>.** The CuDED-1 model (PR 471, `custom-ded/cad/`)
> draws most bought parts as envelopes: no A, 3 B, no C, 52 D and 27 made among its 82 machine parts in `cad/FIDELITY.md`. I want each
> part as it really is: its real outline, mounting holes and bolt patterns, connectors and cable or hose exits,
> ports, fins and handles, and the clearances those imply. Six sessions are doing this in parallel, one subsystem
> each.
>
> 1. **Use the best source.** The vendor's own STEP comes first, then a dimensioned drawing or datasheet, then the
>    seller's photos scaled from a known dimension. If a site blocks the runner, retry through a lab Pi per
>    `CLAUDE.md`. Never sign in, and stop at a captcha.
> 2. **Grade every part** A, B, C or D in `cad/FIDELITY.md`, with the source link and the date read. The goal is no
>    D left.
> 3. **Licenses.** Vendor files are never committed: record the URL and sha256, and commit your own derived model.
> 4. **Swap and re-check.** Swap the parts into `cad/model.py` for this subsystem only, in every build state. Re-run
>    `cad/checks.py`: clashes, motion sweeps, standoff, bend radii, glove reach. Fix what the real geometry breaks.
> 5. **Record changes.** Render before and after stills, and record any part number, price or lead time that
>    changed in `design/bom.csv`.
>
> Edit only this subsystem's parts so the six branches merge cleanly. A later session merges all six, re-runs every
> check and re-renders the animation (`custom-ded/media/`).

| Ping | Subsystem | Parts, and the known problem to fix |
|---|---|---|
| 4 | The laser and the fiber | **Parts:** the 1 kW fiber laser chassis (Raycus RFL-C1000 or MAX MFSC-1000: front and rear panels, QBH exit, interlock and control sockets, water ports, handles), the armored fiber and its bend restrictor, the roof feedthrough. **Problems:** the 727 mm Raycus box leaves only a 67 mm fiber bend once its rear connectors get their ~90 mm, so design a separate 19-inch rack or a wider lower bay. The rack variant in `custom-ded/cad/` (section 8, 1,992 mm tall) is a starting point. The fiber bend is 150 mm against about 200 mm assumed for armored fiber. |
| 5 | The coaxial head | **Parts:** QBH collimator, focus module, protective-window cartridge, 4-jet nozzle with its water, gas and powder ports, the 3–6° tilt mount the safety study asks for, the Z bellows and the head clamp. **Problem:** check the 12 mm standoff and powder focus 2 mm below the surface against the real nozzle. |
| 6 | Powder feeders and gas | **Parts:** two disc feeders and the lab-built weighing feeder (hopper, disc, stepper, load cell; not in the CAD yet, so add it), hoses, the Y mixer, carrier-gas mass-flow controllers and the gas panel. **Problem:** the feeders currently sit on a shelf outside the frame. Check the hose bend (159 mm now) and the heel each hopper leaves. |
| 7 | Motion, bed and heater | **Parts:** the 300 × 300 mm ball-screw XY table and the 200 mm Z (FUYU FSL120 or another, with a folded motor no taller than NEMA 23; the inline-motor version does not fit centered), the 400 °C heater block, insulation, plate clamps. **Also:** the energy chain, the Mesa 7I96S and drives. Check the XY table's stiffness and thermal growth. |
| 8 | Enclosure, door, window and exhaust | **Parts:** the steel Class 1 chamber (0.38 m³), the interlocked door and its switch, the laser-safety window (OD from `custom-ded/safety/out/laser_hazard.md`), glove ports and gloves, the argon diffuser, the O₂ analyzer port, the HEPA unit and the exhaust duct. **Problems:** the baseline is 2,142 mm tall against a 2.0 m target (the rack variant in `cad/` section 8 is 1,992 mm), and its 850 mm frame depth needs the CB 154 door width. |
| 9 | Lower bay: cooling, power and safety | **Parts:** the brazed-plate heat exchanger, pump, reservoir, mixing valve, flow switches and the building chilled-water connection (`design/cooling.md`), the electrical cabinet (safety relay, contactors, power supplies, the power-budget breakers), the room O₂ monitor and the e-stops. |

---

## Wave C: after the build decision

### 10. Pareto studies per subsystem (as 386–394)

**Copper DED, subsystem Pareto studies, fanned out through the super-Claude workflow.** One child per subsystem,
each reading `custom-ded/fast-track/options.csv` and writing its own `options.csv` in the same columns. The
subsystems:

- the heat source at the CB 154 power limit: IR at 0.75, 1 and 1.5 kW, blue, and TIG or PTA as fallbacks;
- feeders for 0.5 kg lots: heel, response time, and the five feedstocks the Cu-Ni-Al-Fe-Mn box needs;
- atmosphere: flow purge against a glovebox with purifier, and local shielding for NAB and CuNi
  (`custom-ded/sim/stream-gas/`);
- motion;
- melt-pool monitoring and height control;
- controls and interlocks.

Each child confirms or refutes the fast track's assumption for its subsystem with live prices and lead times.

### 11. Fast-track build plan and order list

**Copper DED, fast track: order list, build sequence and first wall.** Take the fast-track pick in
`custom-ded/fast-track/README.md` and its order list. For every line give:

- the exact part numbers;
- live prices read through the lab Pi;
- lead times;
- used alternatives, with dates.

Then write:

- a build sequence a robot or a student can follow, as `desktop-lpbf/build-sequence.md` did;
- a commissioning plan: interlock tests, O₂ purge curve, power check, first single tracks;
- the first-wall test plan.

Check that the order and the circuit decision in ping 1 agree.

### 12. Narrated status video for the PIs (as issue 445)

**Copper DED, narrated status video.** Build a 5–8 minute narrated cut from:

- the text-free animation in `custom-ded/media/`;
- the melt-pool, Pareto and comparison figures;
- the CAD stills.

Use the LPBF pipeline (`desktop-lpbf/media/35k-options/` on PR 294's branch: Kokoro-82M voice `af_heart`, a Whisper
round-trip check, −16 LUFS, SRT captions). Upload it unlisted with `youtube/yt_service.py` as a preliminary cut. End
with questions for students and PIs, Q1–Q7 as in the $35k video, so the answers can come back as timestamped
comments and become the next pings.

---

## Logistics block (paste under every ping)

> Work on your own `claude/<slug>` branch started from `claude/custom-ded-cu-20261216` (PR 471), and open a PR with
> that branch as its base. If this run started on PR 471, create the branch with
> `bash <(git show origin/main:scripts/push_new_branch.sh) claude/<slug>` (CLAUDE.md, "Opening a new PR from a run
> started on a PR"). Push only to your own branch, with an explicit `git push origin HEAD:claude/<slug>`. Never use
> the action's push helper on someone else's branch, never force-push, and never push to `main`. Stay inside the paths named for your
> task, plus new files of your own, so parallel branches merge cleanly. Note anything you need from another task as
> an open question.
>
> **Use the full 6 hours.**
> - **Plan:** before any work, write a timed plan in your tracking comment. List extensions to take up if the main
>   items finish early.
> - **Jobs:** run independent jobs side by side, at most two heavy ones at a time on the 4-vCPU runner.
> - **Ending:** don't end before about 5 h 30 min unless everything is done. At about 5 h 40 min, stop starting new
>   work and write up.
> - **Pushing:** push after each finished piece, and re-mint the GitHub token before minute 55 of every hour
>   (`python scripts/refresh_github_app_token.py`).
>
> Every number needs a source link, a model, or the label "estimate". Round prices over $1,000 to the nearest $500
> in prose, and use US spelling. Don't print tokens. End with two lists, done and not done, and for each thing not
> done the command or step that resumes it.
