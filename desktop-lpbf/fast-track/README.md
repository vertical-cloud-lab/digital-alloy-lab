# Fast-track alternatives: a working desktop LPBF in 3–6 weeks

For [issue #260](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260), 2026-11-26. Sterling asked on PR 266
for "alternative designs that could simplify the process and lead to a working product in a shorter lead time (e.g., 3-6
weeks from start to finish)". This note compares those alternatives, recommends one, and gives its parts, costs and
schedule. It is stacked on PR 266's design and reuses its numbers. Nothing here has been bought, built, quoted by a
person, or reviewed by BYU's Laser Safety Officer (LSO) or EHS.

"Start" here means the day the decision is made and the orders go out. "Finish" means the first multi-layer test coupons
in an Al alloy: the smallest result that shows a working LPBF machine.

**Budget (2026-12-17, issue 544): $35,000 of hardware now, labor excluded.** The first working FT-1, with the Ø40 bed
for first coupons and the T3 bed for three sub-size E8 bars after them, buys about $34,500 of hardware with tax and
shipping where known ($34,746, $254 under; [`budget-35k/t3.md`](budget-35k/t3.md)). That needs the T3 block from
Xometry with its bore, and the Nilfisk vacuum and EHS's OK on a second cylinder to pass. About $24,500 more waits for a
later budget: the monitoring, the chilled-water loop, the Zaber upgrades and the safety items EHS hasn't asked for.
BYU's own shop time (about $9,500) is labor and sits outside the cap; bought services count. The cut plan is in
[`budget-35k/`](budget-35k/README.md), each row of `parts.csv` and `bom-full/bom-full.csv` carries a `phase` column
(`now`, `later`), and `bom-full/check.py` fails if the `now` total passes $35,000. The cost ranges further down are
`parts.csv`'s for the whole FT-1.

| File | What it is |
|---|---|
| [`../pareto/README.md`](../pareto/README.md) | 2026-12-12 (PR 294's Pareto study): the front for the machine BYU only assembles, with the picks, what would change them, each point's BOM, the requirements check and the decision video's A–F |
| [`README.md`](README.md) | this note |
| [`parts.csv`](parts.csv) | the parts for FT-0, FT-1 and FT-1V, with price, condition, availability as read, source and fetch time |
| [`live-reads-2026-11-26.csv`](live-reads-2026-11-26.csv) | every listing and vendor page read today through the lab Pi (BYU network), including the ones eBay refused |
| [`fast_track.py`](fast_track.py) | purge, argon, heat, optics and powder sizing; costs from `parts.csv`; the forward-pass schedule and Gantt chart |
| [`out/`](out/) | the script's tables (`summary.md`, `schedule.csv`, `purge.csv`, `build.csv`, `optics.csv`) |
| [`img/gantt.png`](img/gantt.png), [`img/ft1-section.png`](img/ft1-section.png) | the schedules, and FT-1's layout to scale |
| [`cad/`](cad/) | **the CadQuery model of FT-0, FT-1 and FT-1V, and the progression between them as parts arrive** (model, checks, schedule, renders, STEP); see [`cad/README.md`](cad/README.md) |
| [`../edison/ft-fast-track-review/`](../edison/ft-fast-track-review/) | Edison `LITERATURE_HIGH` review of minimal LPBF builds (query, answer, references, trajectory) |
| [`live-reads-2026-11-27.csv`](live-reads-2026-11-27.csv) | round 2's reads through the lab Pi (headed Chrome, real mouse clicks): eBay, Zaber, Thorlabs, Digi-Key, Digilent, box and heater vendors |
| [`process/`](process/README.md) | rounds 2–3: optics chain, back reflection, thermal lens, AlSi10Mg melt-pool model and starting set, the first build's scan program and RTC lists, build times |
| [`control/`](control/README.md) | round 2: the build supervisor `ftctl` (simulated and real backends, 54 tests), interlock check, I/O list, power budget, wiring diagrams, dwell study, commissioning |
| [`analysis/`](analysis/) | rounds 2–3: structural and thermal FEA (CalculiX) and gas CFD (OpenFOAM) of FT-1/FT-1V, on CAD v2 since round 3 |
| [`fab/`](fab/) | rounds 2–3: fabrication-ready parts (CAD v2 since round 3), FreeCAD CAM and G-code, voxel checks, drawings, shop hours |
| [`../edison/ft-round2-review/`](../edison/ft-round2-review/answer.md) | Edison round 2: seven design risks and the top five with first-week checks |
| [`video/`](video/README.md) | round 2: the progression video, S1 → FT-1V on the round-1 model with the real scan programs ([YouTube](https://youtu.be/kdaj7jzdJyI)), its pipeline, QA and frame audit |
| [`video/v3/`](video/v3/README.md) | 2026-12-12: the progression video, version 3, on #364's merged model ([YouTube](https://youtu.be/FVzxie8CCY8)): lids and doors swung on their hinges, every step checked against the assembly-animation skill's visibility rule, its QA, frame audit and a 720p copy |
| [`day0/`](day0/README.md) | round 3: every request a person has to send on day 0 (LSO, EHS and the Fire Marshal, Physical Facilities, sellers and makers, BYU Purchasing), and FT-1's laser-hazard numbers for the LSO |
| [`cooling/`](cooling/README.md) | #411 (2026-12-12): building chilled water (the atomizer's supply) instead of a chiller: heat loads by configuration, a closed secondary loop sized and drawn (`cad/ft_cooling.py`), the comparison with chillers and a recommendation per configuration; questions for Facilities in [`day0/chilled-water-questions.md`](day0/chilled-water-questions.md) |
| [`live-reads-2026-11-28.csv`](live-reads-2026-11-28.csv), [`…-notes.md`](live-reads-2026-11-28-notes.md) | round 3's reads through the lab Pi: SCANLAB's RTC4 package, PicoScope, the Pi HQ camera, the AE chain, Digi-Key, the cube's face opening, BYU's card rules and laser-safety pages |
| [`fab/review-r3.md`](fab/review-r3.md) | round 3: a separate review of the fabrication programs and the shop-hour allowances |
| [§FT-1T3](#ft-1t3-2026-12-09-three-tensile-bars-a-build), [`analysis/out/cfd/ft1t3.md`](analysis/out/cfd/ft1t3.md), [`analysis/out/fea/thermal_t3.md`](analysis/out/fea/thermal_t3.md), [`process/out/ft1t3-optics.md`](process/out/ft1t3-optics.md) | FT-1T3 (2026-12-09): three tensile bars a build on FT-1, with its gas CFD, thermal FE and optics checks |
| [`flat/`](flat/README.md), [`quotes/`](quotes/README.md) | 2026-12-11: FT-1's made parts redesigned as laser-cut, bent and stacked flat parts (DXF, STEP, checks, hours), instant quotes from OSH Cut and SendCutSend, and a 3-week schedule on the fastest options |
| [`day0/safety-equipment.md`](day0/safety-equipment.md), [`cad/ft_safety.py`](cad/ft_safety.py) | 2026-12-12 (#412), trimmed 2026-12-13 for a sealed Class 1 machine: the safety equipment (eyewear, signs, powder, argon, heat, lockout, first aid; no service barrier, with two fallbacks and the lit sign as the LSO's options), the full-power step audit, and the LSO's and EHS's questions, drawn in the CAD and the video's room model |
| [`budget-35k/`](budget-35k/README.md) | 2026-12-17 (issue 544): FT-1 under the $35,000 hardware cap: what is bought now (about $34,500 with tax and shipping, with the Ø40 and T3 beds; `t3.md` has the three variants), what waits and when (about $24,500), the cut list ranked by dollars per unit of risk, and the order list re-marked |
| [`lean/`](lean/README.md) | 2026-12-12: the lean FT-1 (Ø40 bed only, monitoring deferred, Thorlabs piston stage) costed all-in with tax, labor, gas, powder and contingency, two made-parts variants, the cuts a $35,000 total would need, and the parts list by vendor |
| [`../analysis/optics/back-reflection/`](../analysis/optics/back-reflection/README.md) | issue 451 (2026-12-15): how much of the beam comes back into the laser and where the rest lands. The first study's return model, then a ray trace of the whole beam path with the melt pool, the keyhole, stray light and ghosts; the ranked changes ([§10.8](../analysis/optics/back-reflection/README.md#108-the-design-search-and-the-ranked-changes)) |
| [`analysis/out/fea/fixturing.md`](analysis/out/fea/fixturing.md) | 2026-12-12 (#409): how the machine is held to its bench and the room (the bench and B1–B10, in the CAD and `parts.csv`), the gantry and the fiber mast on their real fixturing (CalculiX), and the tip, push, earthquake and cylinder checks |

## The Pareto front (2026-12-12)

The Pareto study on PR 294 puts the nine child runs, the 12-12 merges and the requirements audit (#401) on one front
for the machine BYU only assembles: [`../pareto/README.md`](../pareto/README.md). It ranks safety first (the strict
gate, with the safety kit (#412, trimmed 2026-12-13) in every bill), then function, then weeks, then price.

- **Nothing meets either threshold.** No design that passes the gate reaches first print in 6 weeks (expected) or
  costs under $35,000. The cheapest point is $63,500 all-in with CB 154's facility work apart ($77,500 before the
  safety kit was trimmed on 2026-12-13), and the best low end is 4.2 weeks.
- **The pick** once the requirements are applied is the used YLR-400 (L1), with Ø40 coupons and then the T3 bed for
  three sub-size E8 bars, and the gas run's 110 L/min recipe. It comes to $75,500 all-in ($85,000 with facility
  work; $89,500 and $99,000 before the trim), first E8 bars at 6.7 weeks (4.7–15.1), and a function score of 0.97. Its Ø40 coupons, at about 6.2 weeks,
  run on the drawn nozzle and are a shakedown, not the real part.
- **Three holds tie at days 19.5–23.5:** Facilities' cooling tie-in, EKSMA's dump and the field evaluation. The
  barrier's purchase order was a fourth until the safety kit was trimmed on 2026-12-13. Pulled in together, with the
  used laser passing its acceptance test (S2's full-power check), they bring the pick to 5.7 weeks.
  OSH Cut pickup and re-cuts don't move any point.
- **BYU's card limit holds the T3-first designs back.** Xometry's made parts and its share of the T3 pieces can't
  both go on cards on day 0. Under the order model's own rule, the pieces go a week later, or on a purchase order
  when they alone reach a card's $3,201 of goods, as the fastest mix's $3,239 does. The T3-first designs are now
  7.3 weeks at best and off the front (6.4 if BYU's shop made the other parts, so that Xometry's only order is the
  T3 pieces; R-BYU-ASSEMBLES rules that out). The pick's expected 6.7 weeks don't move, since its T3 pieces aren't needed
  until after the Ø40 coupons; its low end goes from 4.5 to 4.7 weeks (5.7 if purchasing wants the two orders two
  weeks apart).
- **No frame reaches 60 Hz on the bench.** Fixturing's FEA (PR 421, merged 2026-12-12) puts the design as drawn at
  33.7 Hz on the anchored bench, against 46.5 Hz on a rigid base (38.8 against 47.8 Hz on its finer mesh).
  Re-scored on the bench, every point's function falls by 0.05–0.09 and no pick changes. On the finer mesh it falls
  by 0.03–0.06, and the knee rule with the requirements applied would take a Ø40-only point with the steel portal
  over the pick.
- **None of the decision video's configurations is on the front.** A–D and F are each dominated by at least seven
  front points, and all six evaluated rows (D, used and new, among them) have BYU's shop make the machined parts. E (a new PRC-made 500 W laser, by quote) has no
  price, so it isn't evaluated.

## Short answer

Updated in round 3 (2026-11-28), for FT-1T3 (2026-12-09), and on 2026-12-12 for the safety equipment (#412), the Ø40
hopper's dose (#413) and the fixturing (#409). §0 lists what round 3 found, working through round 2's not-done list;
§0a lists what round 2's detailed design changed.

- **Safety equipment (#412, trimmed on 2026-12-13 to what a sealed Class 1 machine needs): $7,500–11,500 of each
  option**, down from #412's $15,500–25,500
  ([§3.7a](#37a-safety-equipment-412-2026-12-12-trimmed-2026-12-13), [`day0/safety-equipment.md`](day0/safety-equipment.md)).
  - **No service barrier.** Every step that fires the laser above the guide laser runs in the closed, interlocked box
    (the audit in `safety-equipment.md` §2), so service with the box open is guide laser only. Two fallbacks for the
    LSO are listed at zero quantity: a ceiling curtain at the strip doors (S9a, $2,000–3,000) and Newport's PLSP-02
    (S9b, $4,000 with tax: a purchase order and "5 Weeks").
  - **Eyewear:** three pairs of LG1, which fit over prescription glasses, for first light before the Class 1 check.
  - **Signs:** a NOTICE sign at the strip doors and the machine's labels. The lit door sign is the LSO's option.
  - **Powder, argon and room gear, unchanged:** respirators, a flame-resistant coat, bonding, non-sparking tools, a
    spill kit, storage, cylinder brackets, the O₂ bump test, lockout, first aid and an eyewash. CB 154 may already
    have the Class D extinguisher, the O₂ monitor, a qualifying vacuum, the eyewash and first aid; EHS is asked.
  - **Cost:** FT-1 now comes to $51,000–81,000, with the trimmed kit, #408's and #409's lines, and the building-water
    loop (L10w) counted in place of the chiller (L10; issue 493) (§3.8). With #412's full kit, before those lines, it
    was $55,000–89,000.

- **Fixturing and stability (#409, 2026-12-12)** ([`fixturing.md`](analysis/out/fea/fixturing.md)).
  - **The bench.** The machine now stands on a real bench, Global Industrial's 606987BL: 72 × 36 in., a 1-3/4 in.
    maple top, anchored to the slab.
  - **What holds it**, B1–B10 (about $1,700–2,200 a machine):
    - foot plates under the front posts;
    - hold-downs on the base frame;
    - chocks for the laser;
    - the fiber mast's base plate and a wall tie;
    - the argon stand's anchors and a second restraint for each cylinder;
    - the bench's floor anchors;
    - base plates under the cabinet stand: one under each upright and each leg of #408's table, through-bolted to
      the bench (merged with #408 on 2026-12-12);
    - knee braces in the base frame.
  - **Stable: yes.** Every tip, push, earthquake (ASCE 7-22, seismic design category D at Provo) and BYU cylinder
    check passes with these parts.
  - **Stiff: no.** On the bench, the first mode that moves the spot on the bed by half the motion or more is at
    33.7 Hz, against the 60 Hz minimum, and several modes sit in the fans' and pump's band. With MK-09's real
    10.37 kg it is 33.2 Hz. Only a welded steel frame on a rigid stand clears 60 Hz: see decision 9.

- **FT-1T3 (2026-12-09): three sub-size E8 tensile bars a build on FT-1**
  ([§FT-1T3](#ft-1t3-2026-12-09-three-tensile-bars-a-build)). FT-1's default bed is now a 112 × 51 mm plate in a
  136 × 91 × 40 mm heated well block, on an X-LSM150B, under a Ø100 window. 86 L/min of argon crosses it from a
  120 mm slot nozzle, which needs a screen pack and a deflector pin to make an even sheet (CFD). The Ø40 stays as a
  hand swap, and a Ø25 sleeve takes 15 g loads. **FT-1 now costs $37,500–61,500** (nearest $500), and its **first
  bars come at 4.6–12.0 weeks**, after its first coupons on the Ø40 at 4.2–11.0. FT-1V keeps the Ø40 bed: the
  X-LSM150B doesn't fit the cube.
- **The Ø40 hopper doses AlSi10Mg (#413, 2026-12-12)** ([§3.3](#33-the-powder-bed)). Its 3.0 mm slot kept pouring
  after the vibrator stopped, about 6 g a stroke, so a full hopper lasted 7 strokes (PR 355's DEM). MK-08 is re-cut to
  the T3's 1.5 mm slit with its lips 1.0 mm up, and the Ø40 and Ø25 beds dose with the hopper parked. In the DEM,
  three AlSi10Mg lots dose «AL_LAYERS» layers' worth a stroke at 30 µm, and a full hopper lasts «AL_STROKES» strokes.
  **316L runs free through the slit,** about «NP_LAYERS» layers' worth a stroke with no pulse at all, so a 316L build
  on the Ø40 needs the drawn backup shutter (parts.csv M3s, well under $500) or a narrower slit.

- **PR 266's design can't reach 6 weeks.** Bought new, the IPG laser alone takes 12–15 weeks to arrive. With the laser,
  scan head and card bought used, fabrication sets the date: about 10–11.5 weeks to an assembled machine
  ([`lead-times.md`](../robot-build/lead-times.md)). The 287 shop hours, the outside honing of the build module (3–6
  weeks, unquoted) and two safety switches with 19–27 week lead times are the long poles.
- **The recommended fast-track machine is still FT-1, a "purge box" LPBF:** a small LPBF built almost entirely from
  things that ship within days.
  - **Optics:** a used IPG 400 W single-mode laser, a used SCANLAB hurrySCAN 25, a used f = 254 mm lens and a used
    **RTC4 PCIe** card. The RTC5 named in round 1 can't drive this 2003 XY2-100 head without SCANLAB's converter
    ([`control/`](control/README.md) §6). The head and lens sit 30 mm in front of the plate's centre, so that a
    reflection off a flat aluminium plate can't go back into the laser's fibre ([`process/`](process/README.md)).
  - **Enclosure:** a stock 304 stainless NEMA 4X box (Saginaw SCE-16EL1208SSLP, $694.24) laid on its back, so its
    hinged door is the lid with the laser window in it. Argon flows through it; there is no vacuum.
  - **Powder bed:** two stock Zaber stages (1–5 day lead time). The X-VSR20A lowers a Ø40 mm heated plate in a heated
    aluminium well. The **X-LSM100B** moves a small gravity-fed hopper with the blade, as Heriot-Watt's rig did; Zaber's
    STEP showed round 1's X-LSQ075B is 285.9 mm long, too long for the deck. Since FT-1T3, FT-1's default bed is the
    112 × 51 mm three-bar plate, on the X-LSM150B.
  - **Custom parts:** 41 kinds of piece to FT-1 on CAD v2 (47 with FT-1V's), every machined one programmed in
    FreeCAD CAM: **81–164 shop hours** with PR 266's allowances, and 44–90 more for FT-1T3's 22 pieces (round 2's set on the round-1 model: 59–122; round 1
    guessed 25–40) ([`fab/`](fab/)). A separate review found fixes the programs needed before they run; round 3 made them, and the review's own hours for FT-1 on v2 are 107–137 h with a machinist. No honing, no vacuum seals, no 4th axis.
  - **Cost under the $35,000 hardware cap (issue 544):** about $34,500 now for FT-1 with the Ø40 and T3 beds, with
    tax and shipping where known, and about $24,500 later ([`budget-35k/`](budget-35k/README.md),
    [`budget-35k/t3.md`](budget-35k/t3.md)); BYU's own shop time apart. The ranges that follow are `parts.csv`'s for the whole FT-1, labor included.
  - **Cost:** **$51,000–81,000** with the monitoring set (camera, raking lights, coaxial photodiode, acoustic emission,
    digitizer) and FT-1T3's bed, **$44,000–72,000 without the monitoring set** (nearest $500, `out/summary.md`,
    2026-12-17, with the building-water loop L10w in place of the chiller L10, issue 493; $48,500–78,000 before), against $70.5k–154.1k for PR 266's BOM. The safety kit is $7,500–11,500 of it, trimmed on 2026-12-13
    from #412's $15,500–25,500 (§3.7a). Before #412's kit, FT-1 came to $42,500–67,500.
    Round 3, before FT-1T3, had $30.6k–49.8k; its rise was the shop time on v2's pieces.
  - **Time:** first tracks at 3.2–9.0 weeks, **first coupons at 4.2–11.0 weeks** and FT-1T3's first bars at
    4.6–12.0 weeks, with the shop giving 5–8 hours a working day. The shop, not the parts, sets the date, so how the stages are bought no longer matters. At 12 shop
    hours a day the coupons come at 3.6–7.1 weeks. **With two people programming and cutting full time for the first
    11 working days, every piece is ready when the build needs it: first coupons at 3.5 weeks at the expected hours,
    4.6 at the high ones** ([`fab/out/plan.md`](fab/out/plan.md)). One person gives 5.5 weeks.
- **FT-0 is FT-1's first half:** the same optics, box and heated plate without the stages, spread by hand with a 48 mm
  spreader bar. It lays single tracks and single-layer pads at **2.4–6.9 weeks for $37,500–60,500** ($31,000–53,000
  without monitoring, with the safety kit as trimmed on 2026-12-13 and the loop L10w in place of the chiller; $41,500–68,500 with #412's full kit), and it is
  worth doing even if FT-1 follows, because it checks the used laser chain inside its
  return windows.
- **What FT-1 gives up**, all of which can come back later:
  - O₂ of 100–1000 ppm by flow purge, against PR 266's 1–10 ppm by pump-purge. The purge CFD on CAD v2 has the box at
    1000 ppm in about 3.1 min and 100 ppm in about 5 min with a low diffuser and a vent at the top of the door. With
    the lid seated and the box at +5–10 mbar, leaks set a floor of a few ppm (0-D estimate). EOS M 290 work on Al
    uses a 1000 ppm threshold and small commercial machines purge to 1000–3000 ppm (PR 266 §2.3), and PR 266's own
    review found O₂ matters less than the powder's water ([`vacuum-and-purge.md`](../vacuum-and-purge.md)).
    FT-1V, the same machine in a stock vacuum cube (with the Ø40 bed), keeps pump-purge for $44,000–66,000, with
    first coupons at 5.2–13.9 weeks.
  - One 112 × 51 mm three-bar plate (FT-1T3), with the Ø40 and a Ø25 as hand swaps, instead of Ø25/50/75 modules;
    11 mm bars, and builds up to 15 mm on the Ø40.
  - No VLM tray fit, no robot features, no recirculating gas loop for the first print (argon runs once through; a
    loop is sized as the option for steady use, issue 426, [`analysis/argon/`](analysis/argon/README.md)).
- **What it keeps:** the physics PR 266 chose. A CW single-mode fibre laser at 1070 nm with a galvo and f-theta (76 µm
  spot), argon, a 200 °C plate, a few tens of grams of powder per build, hardwired interlocks and Python control (the
  supervisor `ftctl` runs a whole simulated build today: [`control/`](control/README.md)).
- **Heat, not the scanner, sets the build time.** The plate sheds the laser's heat to the block only through the 0.1 mm
  argon gap: 0.67 W/K from the substrate top in the thermal FEA. Without a dwell the substrate would run 41–106 K above
  200 °C. At that conductance a 10 mm build on CAD v2 takes 1.5–3.0 h holding the substrate within +10 K with the
  block at the set point, and **0.8–1.6 h with the block 20 K cooler** (absorptivity 0.3–0.6; scanning and recoating
  alone take 0.6 h; [`process/`](process/README.md) §R3.3). Round 2's +5 K hold gave 2.1–4.2 and 0.8–1.8 h
  ([`control/out/dwell-study-fe.csv`](control/out/dwell-study-fe.csv), [`analysis/out/fea/`](analysis/out/fea/)). The
  starting set for AlSi10Mg is 255 W, 1.25 m/s, 0.10 mm hatch, 30 µm layers ([`process/`](process/README.md)).
- **The long poles are now the shop and the approvals, not parts.** Registering a Class 4 laser with the LSO and an EHS
  look at aluminium powder have no published turnaround at BYU; FT-1 is a Class 1 enclosure (the beam is enclosed from
  the fibre to the plate) to make that review simple, and both requests should go out on day 0, with a Physical
  Facilities request for the laser's 208/240 V circuit if the room has none ([`day0/`](day0/README.md) has every
  request written out).
- **What round 3 changed in the design** (§0):
  - put the purge vent through the box's door, at its top;
  - measure the delivered door's return, and if it is under about 15 mm add a toggle clamp near each front corner:
    as drawn, the door's front corners lift off the gasket above about +22 mbar;
  - round the deck plate's corners to R 30, so the cassette lies flat in the cube at the estimated 250–260 mm face
    opening, and ask Ideal Vacuum for the frame's drawing before ordering the cube;
  - put focus ladders and reference crosses on the back half of the plate: its front 5 mm can return up to ~256 W of
    a polished plate's 342 W onto the scan mirrors. A ladder plate tilted 10° must lean its normal away from the lens
    axis (+y), never toward it or sideways: toward the axis it returns 225 W into the fiber's core from a polished
    plate and 165 W from the melt pool on any finish, and sideways (normal along x) the melt pool still returns 23 W
    (issue 451, [back reflection §10.3](../analysis/optics/back-reflection/README.md#103-power-into-the-fiber-from-the-plate) and
    [§10.8](../analysis/optics/back-reflection/README.md#108-the-design-search-and-the-ranked-changes));
  - brace the gantry's portals: with real bolted joints g3's first mode falls from 62 Hz to 44–54 Hz (34 Hz on bolted foot plates). A low diagonal in the front portal, one over the box at the back, a second bracket at each brace end and a thick plate under each foot bring it back to 62 Hz; then tap-test the built frame. Drawn as CAD variant g4b, the braces are clean in the box
    states, but FT-1V's cube needs its own back brace.
- **What the back-reflection study changed (issue 451, 2026-12-15;
  [`../analysis/optics/back-reflection/`](../analysis/optics/back-reflection/README.md#10-second-study-december-2026-the-whole-beam-path-the-melt-pool-and-stray-light)):**
  - the substrates (the Ø40 and Ø25 discs and the T3 plates: MK-05, MK-29b, MK-26) are glass-bead blasted evenly
    matte after facing. As faced, their tool marks return 4 W into the fiber's core (22 W in 1 % of spots) at
    400 W; blasted, 0.05 W;
  - `ftctl` refuses marks within 15 mm of the lens axis or slower than 100 mm/s, turns every hatch toward the lens
    axis, and won't arm with the laser's back-reflection bit set. A parked beam's keyhole is a cat's eye that
    returns up to 150 W, and a melt pool scanned outward returns up to 29 W into the core and 32 W into the
    cladding;
  - the beam tube (MK-10) stays bare inside, because the cover slide's ghost focuses on it;
  - the light the plate reflects heats the box too: another 54–95 W averaged over a layer, nearly half of it on the door.
    If all of it heated the box air, the air would reach 44 °C with the fan, 1 K under `ftctl`'s 45 °C hold
    (`fast_track.py` `heat()`, an upper bound; [§3.5](#35-heat));
  - **worst left** (with the V-coated slide): the melt pool, at 4.65 W into the core and 18 W into the cladding. If
    the pool's surface ripples, the core stays the same within the noise and the cladding can reach 23 W (an
    estimate). Tilting the head 1° the right way about the bed (a shim, and the head moved back 6 mm), a proposal, brings that to 1.3 W and 9.2 W (up to 2.4 W and
    13 W rippled); 3° brings it to 1.4 W and 6.7 W (up to 1.6 W and 15 W rippled). Tilted the wrong way, 1° returns 12 W into the core and 3° 188–313 W,
    so tilt it 1°, and check its sign and pivot with the guide beam
    ([§10.4](../analysis/optics/back-reflection/README.md#104-the-melt-pool-and-the-keyhole),
    [§10.9](../analysis/optics/back-reflection/README.md#109-worst-cases-left-400-w-watts)).
- **Two routes need no building and cost a phone call:** BYU's own metal-AM lab runs aluminium on a Concept Laser M2
  ([`safety.md`](../safety.md)); a reduced-build-volume insert there is how many groups screen alloys with little powder.
  And outside builds (a service bureau's reduced-volume machine, or the University of Utah's Aconity MIDI) can cover a
  specific alloy. Neither gives us our own machine or in-situ data.
- **Everything FT-1 buys carries into PR 266's machine:** the laser chain, the scan card, the stages, the heater control,
  the O₂ analyzers, the safety relay and the monitoring set. FT-1's box then becomes the spreadability rig of PR 266's
  phase 0.

![Forward-pass schedules of the four fast-track variants](img/gantt.png)

*Working days from the decision; dark bars are the early estimate and light bars run to the late one. Grey: approvals
whose length at BYU is unknown (assumed 1–3 weeks). Red: milestones. The shop rows ("S1 parts made" ...) are
`fab/`'s hours per state: the low hours at 8 shop hours a working day, early, and the full hours at 5, late. Every
duration and its basis is in [`out/schedule.csv`](out/schedule.csv).*

## FT-1T3 (2026-12-09): three tensile bars a build

Sterling chose three sub-size ASTM E8 flat bars a build on both machines
([PR 339](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/339)'s `tensile-bars.md`: §5.3 the decisions,
§5.4 what the X-LSM150B changes in this BOM, §10 FT-1T3's layout, gas, heater, window, powder and cost). This round
settles FT-1T3's plate and heated well block before the block is cut, draws them into FT-1, and re-runs the checks.
FT-1's first coupons still come off the Ø40 bed; the T3 bed replaces it by hand after them. FT-0 and FT-1V keep the
Ø40. The cube is 289.6 mm inside and the X-LSM150B is 290 mm long, so FT-1V keeps the X-LSM100B on its own 245 mm deck
under the Ø50.8 window.

![FT-1's three-bar bed, FT-1T3](img/cad-ft-1-bed-t3.png)

| | FT-1T3 (FT-1's default bed) | Was (the Ø40, kept as a hand swap) |
|---|---|---|
| **Plate** | 112 × 51 × 6 mm 6061 substrate on a 112 × 51 × 24 mm heater plate, three 104 × 13 mm blanks 11 mm tall; two Ø4 dowels and four M3 screws from below | Ø39.8 × 6 mm disc, three M2 from the top |
| **Well block** | 136 × 91 × 40 mm 6061, 112.2 × 51.2 mm R5 bore by wire EDM (outside); overflow slot past the plate's +x end over its own cup; 2 mm longer each end than first drawn, so the nozzle's and collector's screws have land | 80 × 80 × 40 mm, Ø40.00 bore |
| **Heaters** | 4 × 50 W in the plate, 4 × 50 W in the block from both end faces; a 600 W 24 V supply (Mean Well HRP-600-24, H2b) | 2 + 4, LRS-350-24 |
| **Rod** | stays on the Ø40's center (PR 339 §10.6), 8.5 mm in front of the plate's center | |
| **Recoater** | Zaber X-LSM150B-E03 (152.4 mm; 140.5 mm used, parks at x −64 and 76.5) on a 306 × 245 mm deck on the box's four studs | X-LSM100B on a 245 mm deck |
| **Hopper** | 30 × 57 mm, ~125 cm³ for the 164 g smallest load, 57 mm cord blade | ~30 cm³, 46 mm blade |
| **Gas** | 120 × 4 mm slot nozzle: a plenum fed at its center, 30 Ø1.5 distributor holes, a Ø4 deflector pin in the plenum on the feed's axis, and three 100 mesh 304 screens across the slot channel (the CFD's fix, MK-27e/f); 125 × 6 mm collector with a baffle, a rear manifold and two end ports. Both are 6061 on 2 mm PEEK base plates (the insulating spacers the thermal FE asks for). ½ in. branches to a tee, ¾ in. main to a new bulkhead; the feed tube and the exhaust move with the nozzle and collector; **86 L/min** | 45 × 4 mm slot, one hose, ~27 L/min |
| **Window** | Edmund #29-606, Ø100 × 5 mm fused silica, broadband NIR II, in a Ø120 ring held by M3 flat heads at r 55; a Ø120 cover-slide holder with a Ø92 opening for a Ø101.6 × 1.0 mm slide; beam tube Ø95 × Ø88; the head 1.4 mm lower (the thinner glass shifts focus 1.86 mm; the head is set for 1.89) | Ø50.8 × 9.53 mm V-coat, Ø44 holder |
| **Camera** | 8 mm lens (MON1b): 160 × 120 mm field, 39.5 µm/px, 1.7° Scheimpflug wedge | 16 mm lens |
| **Small loads** | a Ø25 sleeve in the Ø40 well, a Ø24.8 plate with one cartridge, and a 30 mm insert in the Ø40 hopper's outlet, for 15 g | |

The CAD is in [`cad/`](cad/README.md#ft-1t3-2026-12-09-three-tensile-bars-a-build-on-ft-1) (made parts MK-24 to
MK-30), with renders of the [Ø40](img/cad-ft-1-bed-d40.png) and [Ø25](img/cad-ft-1-bed-d25.png) swaps.

**The checks:**

- **Gas** ([`analysis/out/cfd/ft1t3.md`](analysis/out/cfd/ft1t3.md), OpenFOAM with the nozzle's and collector's
  manifolds in, on 0.21 / 0.72 / 1.38 M cells):
  - **The nozzle as first drawn did not make an even sheet.** Its 30 distributor jets crossed the 13 mm channel
    without merging, and the feed's jet drove a 10–14 m/s streak down the center. 3 mm above the bed only 35–47 % of
    the blanks were at 2.5 m/s or more (PR 339's uniform slot: 99 %). The bed shear reached 0.9–1.4 Pa, against
    about 0.118 Pa where 63 µm powder starts to lift, and 65–88 % of the fume was caught. Changing T3's keys alone
    (a bigger plenum, 60 smaller holes) didn't fix it. In the mesh study only the slot exit's averaged CoV converged
    (GCI 6 %): the local speeds moved with the streaks, but all three meshes gave the same answer.
  - **The fix is drawn** (MK-27e, MK-27f):
    - three 100 mesh 304 screens (0.114 mm wire) across the slot channel, 4 mm after the web: about 300 Pa at the
      channel's 3 m/s by Armour and Cannon's correlation;
    - a Ø4 dowel pin in the plenum on the feed's axis;
    - the plenum is now the fab's 10 × 10 channel, fed at z 8.
  - **With the fix, the three meshes agree on the plate** (0.21, 0.77 and 1.48 M cells):
    - the slot exit's CoV falls to 7–13 %, with no center streak;
    - 3 mm up, the plate averages 2.85–2.88 m/s (PR 339: 2.88), and 82–91 % of the blanks are at 2.5 m/s or more
      (100 / 99–100 / 46–74 % from the nozzle's side);
    - the shear peaks at 0.145–0.155 Pa, with 0.4–0.7 % of the plate over 0.118 Pa (PR 339: 0.138 Pa and 0.3 %);
    - 84–93 % of the fume is caught and 0.1–0.4 % escapes (PR 339: 97 % and 0.3 %);
    - the feed needs 2.0–2.2 kPa at the fitting, about 0.6 kPa more than as first drawn.

    What remains: the far blank. Its mean is 2.51–2.61 m/s on the three meshes, right at the 2.5 m/s mark, so the
    share of it over 2.5 m/s swings from 46 % (fine) to 74 % (medium); its slowest point is 2.1–2.3 m/s. About
    102 L/min, or a fourth or fifth screen, would lift it (neither was run). The screens' resistance comes from a correlation
    (±20 %), and their damping of the jets' turbulence is set by hand. The two 12 mesh spacers the fab put between
    them (52 % open) are not in the model: Wieghardt's formula gives them about 12 Pa each, 8 % on the screens' 300.
    The screens must also fill the channel's 4 mm height: a 0.2 mm gap over them would pass about a fifth of the
    flow.
  - **The collector works as drawn:** the baffle holes draw within 7–9 % of each other, the two ports split 49/51,
    and the box sits about 280 Pa over the port ends.

- **Argon line at 86 L/min** (hand calculations, `fast_track.py` `gas_line()`, [`out/summary.md`](out/summary.md)):
  - The CGA-580 flowmeter-regulators stop at 70 SCFH of argon, about 39 L/min in the box. FT-1 takes a regulator
    (Harris 25GX, whose argon capacity isn't published: ask, or buy Victor's SR450D) and a Dwyer RMC-104 flowmeter
    (184 SCFH at 86 L/min, ±3.7 L/min). The main solenoid goes between them, not after the meter.
  - **The exhaust as first drawn held the box at +19.6 mbar while lasing,** too near the door's +22 mbar lift.
    Thin-wall tube, a 1 in. bore outside and a HEPA housing with ¾ NPT ports give +14.9 mbar (+8.5 with a low-crack
    check valve). The HEPA element's drop isn't published: measure it at 86 L/min before the first T3 build.
  - A blocked exhaust takes the box from +10 to +22 mbar in 0.23 s, too fast for software: the relief has to be
    passive and pass about 119 L/min under +20 mbar.
  - A build takes about 15 std m³ of argon at 86 L/min, 1.6 size-300 cylinders: two on a manifold (G2b), or a 180 L
    liquid cylinder for about nine builds. At PR 397's 110 L/min it is 20–24 std m³, depending on whether `ftctl`
    drops the flow between scans: a third cylinder to swap in. At 86 L/min that is about $240–250 of industrial argon a
    build on a university Airgas contract, or $360–370 UHP ($150–460 at the sourced $10–30 per std m³; issue 426,
    [`analysis/argon/`](analysis/argon/README.md)). A recirculating loop would cut a build to 1.1–1.7 std m³.

- **Heat** ([`analysis/out/fea/thermal_t3.md`](analysis/out/fea/thermal_t3.md), `ft_thermal.py --bed t3`, CalculiX-checked
  FE of the T3 bed with its nozzle and collector and 86 L/min through them):
  - **Held at 200 °C it takes 165 W** with the fan and the argon on (30 W in the plate, 135 W in the block), 117 W
    idle, with the nozzle and collector bolted bare to the block's top: 92 W of the block's heat flows into them, and
    the argon leaves at 97 °C. 3 mm insulating spacers under them cut that to 106 W, the block's spread from 16 to
    7 K, and the exhaust to 62 °C, and bring the bed to temperature 3.7 min sooner. **As drawn, on 2 mm PEEK base
    plates (re-run on 262e1da), it takes 108.5 W** (31.3 + 77.2 W) with the argon on and 86.4 W idle, the block
    spans 6.2 K, the argon leaves at 63 °C, and the bed comes to temperature in 8.9 min (substrate) and 15.1 min
    (block).
  - The blanks' top face is uniform to 0.78 K; the plate's four cartridges are 6.6 times what it needs, and the
    block's four set the warm-up: substrate at 199 °C in 9.6 min, block in 18.5 min (14.8 with the spacers).
  - **The supply: a Mean Well HRP-600-24** (H2b). Eight cartridges draw 16.7 A at 24 V on warm-up, over the
    LRS-350-24's 14.6 A. The 600 W supply runs them at 67 %, and the held load at 14–18 % (MK-27 as drawn).
    Circuit B rises to 15.2 A of its 16 A continuous ([`control/power-budget.csv`](control/power-budget.csv)).
  - **The dwell sets the build time.** A layer of the bars delivers 8.3 kJ (11 times a layer of the Ø40's coupons).
    With no dwell the blanks run +18 K (A 0.3) to +59 K (A 0.6) over 200 °C: at A 0.6 the block heater switches
    off at about 116 W absorbed, 7 min into the build, and the block drifts to 211 °C. Holding the layers' mean
    within +10 K (46.1 W) takes 54–108 s layers: **5.5–11.0 h for the bars' 11 mm**, against 4.1 h with no dwell,
    and the block heater keeps 46–73 W in hand. Running the block 20 K under the plate with the plate's heater off
    gives **4.1–6.2 h**, with about 16 W of block heat in hand at +10 K; it runs out at about 100 W absorbed, the
    +20 K row. At A 0.6 one layer swings the blanks by 18 K, so the band has to apply to the layers' mean, not the
    peak. These are the laser cases re-run on MK-27 as drawn (the first run, with bare joints, gave 5.5–10.9 h and
    +50 K).
  - The X-LSM150B follows the box air: 39 °C with the fan, 71 °C without it, so the fan stays.
  - The Ø25 sleeve's one cartridge carries 7.4 W held, and the Ø24.8 top is within 0.06 K.
  - `ftctl`'s settings for the T3 bed are `Config().for_bed("t3")` (86 L/min, 4 + 4 heaters, the FE's heat
    capacities and conductances; the 136 mm block holds 616 J/K).

- **Optics** ([`process/out/ft1t3-optics.md`](process/out/ft1t3-optics.md)):
  - The field fits: 26.5 / 17.5 mm to spare in the lens's flat field, 14 mm of galvo 1's angle.
  - A level polished plate returns almost nothing from the blanks into the fiber's core (0.24 W at most at 400 W).
    The melt pool and an as-faced plate return more: see the back-reflection bullet in the summary (issue 451).
  - The window's NIR II coat (≤ 1 % a face) makes a 4 W ghost a face. Over 44–48 % of the blanks it focuses on
    the lens's nose or collar at 12–39 kW/cm²: **look at the nose after the first full-power build.** (Issue 451's
    full trace, [§10.6](../analysis/optics/back-reflection/README.md#106-ghosts-of-the-window-stack): up to 50 kW/cm², on the nose or collar at about
    55 % of the field points.)
  - **Use a V-coated cover slide.** An uncoated one costs 6.2 % of the power and makes a 13 W ghost a face. Its
    focus lands on the beam tube or the lens's nose at up to 567 kW/cm², enough to mark anodized aluminum; V-coated,
    42 kW/cm². Tilting the slide 2° moves the ghost without lowering it, and so does wedging the window 1–2° (issue 451,
    [back reflection §10.6](../analysis/optics/back-reflection/README.md#106-ghosts-of-the-window-stack)), and the beam tube (MK-10) is now bare inside.
  - The window's thermal lens while scanning is 0.05–0.25 mm, a few percent of the Rayleigh length. A sooted slide
    (1.0–2.0 mm) is still the larger risk.
  - Two openings were too tight at the far end of the scan pivot's range. **The holder opened to Ø92 and moved 1.5 mm
    toward the axis, and the beam tube moved 3 mm.** With the window flange since bored Ø88 about the tube (below),
    the report's re-run on the final stack gives every opening at least 2.21 mm, the least at the flange's lower
    face; the CAD's own check gives 2.09 there.
  - A build of 11 mm takes 4.06 h without a dwell, as PR 339 has. 169 of the 366 layers need more than one
    4,000-command RTC4 list, so use the card's single 8,000-entry list (`control/`'s `rtc4.py` loads one list a
    layer: not changed here).

- **Interference and the assembly steps** ([`cad/out/checks.md`](cad/out/checks.md), `ft_checks.py`, on the final
  CAD):
  - 0 clashes and 0 beam hits in all eight runs: S1, S2, FT-0, FT-1 with each of its three beds, FT-1 with the
    Thorlabs piston, and FT-1V.
  - The X-LSM150B's hopper over its whole travel and the plate over its stroke touch nothing.
  - The door swings free to 25° on its hinges' L-pins, with the layer camera on it or unclipped; at 26° the door's
    camera port meets the beam tube's lens collar (`ft_checks.py`, re-run 2026-12-17 for issue 493; the 26° here
    before was about an estimated axis, and #350's 21° came from an older mirror-block envelope). The bed swap and
    the renders open it to 21° (`P["door_open_deg"]`). The beam tube's half-shells slide out sideways with no contact.
  - Each plate-and-rod lifts 104 mm out of its bore clear. **The T3 block, with its nozzle and collector, comes out
    only with the cover-slide holder off.**
  - The worst beam margin over the blanks, counted to 2w at the far end of the pivot's range, is 2.1 mm, at the
    window flange's lower face.
  - **The scan field the openings pass** (#348, [`cad/out/checks.md`](cad/out/checks.md)): a round field up to Ø106 on
    the Ø40 bed (the cover-slide holder limits it), Ø49 in the cube, Ø61.7 into S2's dump; the T3 blanks pass as their
    rectangle. The lens's own field is 157 × 157 mm, so the scan card needs a field limit; `ftctl` has none yet (#352).
  - The 306 mm deck leaves 48 mm to the box's walls along x, and the box holds 23.6 L of gas with FT-1T3's parts in.
- **What the checks changed:**
  - The first pass found four clashes (the deck over the studs' bases, the door's latch against a Ø140 window
    ring, the tee against the collector's boss, the Ø25 sleeve's flange against the Ø40's cup). The sweep found one
    more contact (the Ø40's arm against its leads at the X-LSM150B's travel end). All are fixed.
  - The as-made pass took the fab's changes into the CAD, including the 306 mm deck and a 136 mm block.
  - **The window flange left a 1 mm light path out of the beam enclosure,** past the tube at +y, and its spigot hung
    over its bore. It is now bored Ø88 about the tube's center, with a Ø91 spigot in a counterbore in the
    half-shells. This also lifts the worst beam margin from 1.0 to 2.1 mm.

- **Fabrication** ([`fab/`](fab/README.md#ft-1t3-2026-12-09-the-t3-bed-the-ø100-window-stack-and-the-x-lsm150b)):
  FT-1T3 adds 22 pieces, the T3 bed's 17 and the Ø25 set's 5 (76 in all). Every machined one is programmed in
  FreeCAD CAM (138 mill setups and 428 operations in all, no errors) and voxel-checked. **FT-1T3's pieces take
  44 / 90 / 139 shop hours** (low / expected / high), against PR 339's guess of 40–60. MK-27b/d are milled from
  2 mm PEEK sheet. The screens are stacked with two 12 mesh spacers into a pack whose edges sit in grooves in the
  nozzle's roof and base plate. The block's bore and overflow slot go out for wire EDM: about 4.7–7.8 h of wire
  time, $350–1,250 and 6–16 working days (estimates, not quoted). The T3 pieces are made while FT-1 is commissioned
  on the Ø40, so they don't move FT-1's first coupons.

**Cost and schedule** ([`out/summary.md`](out/summary.md), rounded to the nearest $500):

| | FT-0 | FT-1 | FT-1V |
|---|---:|---:|---:|
| **Total** | **$24,500–41,000** | **$37,500–61,500** | **$44,000–66,000** |
| Without the monitoring group | $19,500–34,500 | $32,000–53,500 | $38,500–58,000 |
| Round 3 (2026-11-28) | $22.7k–39.7k | $30.6k–49.8k | $42.1k–63.5k |

- **FT-1T3's lines in FT-1 come to $10.4k–16.2k, some of them in place of the Ø40's:** the X-LSM150B, the Ø100 window,
  15 cartridges, the 600 W heater control, the 86 L/min regulator and flowmeter, a second cylinder and manifold, the
  ⅜–¾ in. gas line, the T3 stock, wire EDM, 44–90 shop hours and the 8 mm lens.
- **Schedule:** FT-1's first coupons come at 4.4–11.3 weeks, and **its first bars at 4.8–12.3 weeks**
  ([`out/summary.md`](out/summary.md), regenerated 2026-12-12 on the shop hours after #364's integration; they were
  4.2–11.0 and 4.6–12.0). On the progression's path (FT-0 first), they come at 3.8–10.1 and 4.2–11.9 weeks
  ([`cad/out/progression.md`](cad/out/progression.md); were 3.7–9.8 and 4.1–11.6).
- **Orders:** the two Zaber stages on one order come to $6,029, over the $3,500 card limit. FT-1's card orders come
  to about $38,500 at the high prices, 3.8 times one card's monthly limit.

**What FT-1T3 asks of the person running it:**

- **Every build's bars come out with the plate-and-rod.** The substrate's screws are under the heater plate, so
  unplug the pigtail at the rod-end block, loosen the clamp and lift the plate and rod 104 mm out of the bore, then
  unscrew the substrate on the bench.
- **Take the cover-slide holder off before lifting the T3 block out.** The Ø40 and Ø25 swaps don't need it.
- Measure the HEPA element at 86 L/min, and set the passive relief, before the first T3 build.
- Look at the lens's nose after the first full-power build (the window's ghosts).
- **Put two full argon cylinders on the manifold before each build:** a build takes about 15 std m³, 1.6 size-300
  cylinders. At PR 397's 110 L/min it takes 20–24 std m³, so keep a third by the manifold to swap in.
- **Choose the dwell before the build:** 5.5–11.0 h holding the layers' mean within +10 K with the block at the set
  point, or 4.1–6.2 h with the block 20 K under the plate and the plate's heater off.
- **Keep the box fan on:** the X-LSM150B runs at 39 °C with it and 71 °C without it, past its 0–50 °C rating.
  Counting the light the plate reflects (issue 451), the study's lumped box reaches up to 44 °C with the fan (an
  upper bound, [§3.5](#35-heat)), so log the box thermocouple in the first builds: `ftctl` holds between layers
  above 45 °C.
- **Seat the screen pack (MK-27e) fully** when the nozzle is assembled: a 0.2 mm gap over it would pass about a fifth
  of the flow.
- **Check the gas sheet over the plate at 86 L/min** with an anemometer before the first T3 build. The CFD sets the
  screens' damping of the jets' turbulence by hand.

**§7's decisions that this change touches** (listed, not answered):

- **1, FT-0 then FT-1, or straight to FT-1V:** as drawn, only FT-1 builds the three bars. FT-1V's cube can't take
  the X-LSM150B, so it keeps the Ø40 bed, the X-LSM100B and the Ø50.8 window.
- **2, purge-only O₂:** FT-1T3 runs 86 L/min through a longer nozzle and a two-port collector, so the purge and
  cross-flow numbers in §3.4 are the Ø40's. While lasing, the box's 23.6 L turns over every 16 s (every 52 s at the
  Ø40's 27 L/min). Through G9's low diffuser at 20 L/min, the Ø40 box's purge CFD reaches 100 ppm in about 4.9 min
  (§3.4), as fast as the pre-CFD mixing estimate's 4–10 min at 86 L/min; the T3 bed's purge has no CFD of its own.
  Whether a purge alone is enough is still for FT-0's O₂ log to answer.
- **4, staffing the shop:** FT-1T3's pieces add 44–90 shop hours (139 at the high allowances), and the block's bore
  goes out for wire EDM (6–16 working days, estimated, not quoted).
- **6, monitoring from FT-0:** the T3 plate needs the 8 mm camera lens and a shorter post (MON1b, $170–256); the 16 mm
  lens stays for the Ø40.
- **8, the Ø40 plate and 15 mm builds:** FT-1T3 makes the 112 × 51 mm plate FT-1's default, with 11 mm builds. The
  Ø40 stays as a hand swap and a Ø25 sleeve is new.
- **10, who sends the day-0 requests:** [`day0/`](day0/README.md) has new ones: a wire-EDM quote, the Harris
  regulator's argon capacity, Zaber's X-LSM150B acceleration, Edmund's damage threshold for #29-606, and EHS on two
  argon cylinders or a liquid one.

## 0. Round 3 (2026-11-28): the not-done list, worked through

Sterling asked on PR 294 to do the PR's "What wasn't done" list where it could be done. Round 3 re-ran every analysis
on CAD v2, now with the g3 gantry as the model's default. It also finished what round 2 had left open, read what the
lab Pi could reach, had the fabrication programs reviewed by a separate worker, and wrote out the requests that need a
person. The first attempt ran out of credits partway through; the retry merged its workers' commits and finished the
rest. Nothing has been measured, bought or sent.

| Not done in round 2 | Where | What round 3 found | What changes |
|---|---|---|---|
| Nothing bought, built, quoted by a person, or reviewed by the LSO or EHS | [`day0/`](day0/README.md) | every request a person has to send, written out: the LSO, EHS and the Fire Marshal, Physical Facilities, the sellers and makers, BYU Purchasing. FT-1's laser-hazard numbers by PR 266's method: eyewear OD ≥ 5.3 for the direct 400 W, NHZ 162 m for the direct beam through the f-theta ([`lso-numbers.md`](day0/lso-numbers.md)) | still needs a person on day 0. BYU's laser-safety pages need a BYU login, so the forms themselves are not known |
| The g3 gantry clash-checked only on its new members; renders on the braced frame | [`cad/`](cad/README.md) | g3 is the default. **0 clashes and 0 parts in the beam envelope** in S1, S2, FT-0, FT-1, FT-1V and the Thorlabs variant (29 / 53 / 88 / 106 / 108 / 105 parts); renders, STEP and progression redone. The head comes off with MK-09 once the collimator is out ([`head-service.md`](cad/out/head-service.md)) | none |
| The gantry FEA's joints bonded | [`struct.md`](analysis/out/fea/struct.md) | **With real bolted joints, g3 is under the 60 Hz minimum.** With each joint a single T-slot bracket (estimated 1–10 kN·m/rad and 10–50 kN/mm, from Huth's bolt-flexibility formula), mode 1 drops from 61.9 Hz bonded to 43.9–54.4 Hz with the feet fixed, 41.1 Hz on a thick foot plate and 34.1 Hz on a bolted plate. The 12 brace ends matter most among the joints, and the feet more than any joint. Options (feet fixed / thick plate / bolted plate): both portals braced with stiff brace ends 72.8 / 64.4 / 57.5 Hz; **a low front diagonal and a back diagonal, brace ends stiffened, 70.7 / 62.0 / 54.8 Hz** (60.1 Hz on the thick plate with the other joints at the soft end). No option passes on plain bolted foot plates | **brace the portals:** a diagonal low in the front portal (the left post's foot to the right post at z 140, about 590 mm, clear of the door's front gap) and one in the back portal over the box (about 480 mm); a second bracket or a doweled end plate at all 16 brace ends; a 12–15 mm plate under each front post, bolted to the bench, and each back post bolted to its base rail through an end plate. Then **tap-test the built frame** against 60 Hz (`struct.md` 4c has the procedure). **In the CAD** (variant g4b, [`cad/README.md`](cad/README.md)): the two diagonals draw clean in S1, S2, FT-0 and FT-1, out of the beam, and leave the lid's front gap and 24° swing as on g3 (25° on the merged model, issue 493). Make the lower front diagonal removable: it stops FT-1V's cube door at 8° and blocks the box sliding off its rails. In FT-1V the back diagonal runs through the cube, so FT-1V needs its own back brace and its own FEA. g3 stays the model's default; the foot plates and second brackets aren't drawn yet, and the CAD ends the back diagonal 20 mm lower (z 255, clear of a knee brace): re-run as drawn, **70.3 / 61.6 / 54.5 Hz** (feet fixed / thick plate / bolted plate), still over 60 Hz on the thick plates |
| Fabrication on the round-1 model | [`fab/`](fab/) | ported to CAD v2 with g3: **47 pieces** (v1 35), 85 setups and 261 FreeCAD operations (v1 63 / 188), re-posted with no errors after the review's fixes. **81 / 166 / 249 shop hours to FT-1** (low / expected / high; v1 59 / 122 / 189). v2 adds the monitoring hardware, g3's plates and brackets, and the deck clamps | the schedule and the shop-time lines of `parts.csv` use these hours (below) |
| The shop hours rest on allowances; nobody reviewed the programs | [`fab/review-r3.md`](fab/review-r3.md) | a separate review of round 2's 63 programs. The basics pass in all of them, but **six setups can't run with the tool library as defined, 194 Adaptive links would cut material as a Haas's dogleg rapids, MK-02a_B cuts its soft jaws, and the rod's 304 lead notch (MK-06) runs above the makers' charts**. The allowances' range is credible; its low end leaves out 10–20 h (fixtures, tool setting, sawing), and its expected case counts the CAM as written from scratch. FT-1 (v1): 77–98 h with the CAM fixed and a machinist on the floor, 92–125 h with a student doing half of it | **fixed on v2** ([`fab/README.md`](fab/README.md), round 3): 11,221 Adaptive links now run as feed moves, so no rapid cuts material on a Haas; the holder clears the stock in every setup; helix starts 1 mm up, outlines on flipped pieces split, a 304 cutter with a ramp entry, long-series drills. Two faults the v2 port had added are fixed too: MK-10c's lens bore left a 50 × 34 mm pillar, and its set-screw holes ran across the bore. 85 setups and 261 operations, no errors, with a setup sheet for each ([`setup-sheets.md`](fab/out/setup-sheets.md)). The review's own hours on v2: FT-1 107–137 h with a machinist, 129–178 h with a student, inside the allowances' 81–249 h |
| Structural FEA on the round-1 model (lid, cube plate, rod) | [`struct.md`](analysis/out/fea/struct.md) | **The Saginaw door, as drawn, doesn't hold its gasket at a +50 mbar fault.** With one latch and two hinges its front corners lift: the seal starts to open at about +22 mbar, and 155 mm of the 1,314 mm line is open at +50 mbar. A 15–20 mm door return, or a toggle clamp near each front corner (~140 N each at +50 mbar), keeps ≥ 0.5 mm of the 1.0 mm squeeze. The cube plate (SF 32), window (SF 74) and rod (Euler 88 kN at 200 °C) still pass | measure the delivered door's return (the CAD draws 5.5 mm, an envelope); if it is under ~15 mm, add the two front clamps; set the purge's relief below +20 mbar (`parts.csv` E6, new) |
| Process and optics on the round-1 model | [`process/`](process/README.md) | no part of v2 is in the beam (tightest: the cover-slide holder, 2.8 mm at the Ø40 plate's edge). **The plate's front 5 mm can return up to ~256 W of a polished plate's 342 W onto the scan mirrors**; the Ø30 build area returns ≥ 17.4 mm off and misses them. RTC4 lists: 803–1,105 commands a layer, so one list a layer. A 10 mm build takes 0.8–1.6 h with the block 20 K below the plate, 1.5–3.0 h with it at the set point (holding +10 K) | focus ladders and reference crosses go on the back half of the plate margin; `control/`'s scan offset set to −30 mm, the lens axis's offset |
| CFD on the round-1 model | [`results.md`](analysis/out/cfd/results.md) | the cross-flow is unchanged on v2 (2.50 m/s 3 mm up, 0.055 Pa bed shear, 94–99 % of fume caught). The low-diffuser purge takes 3.1 / ≈ 4.9 min to 1000 / 100 ppm (v1 2.6 / 5.0): the Saginaw's dished door holds the last third of the O₂ above any wall vent | **put the vent through the door**, at its top (`parts.csv` G9) |
| The purge CFD isothermal and leak-free | [`results.md`](analysis/out/cfd/results.md) | **Leaks (0-D, estimates):** with the lid seated and the box at +5–10 mbar the exhaust reads 2–6 ppm at 27 L/min (argon 5.0 is 2 of it), 9–48 ppm at a 2 L/min dwell; with no overpressure a 30 µm gap along the seam holds the purge at ~60 ppm. **Leak CFD:** O₂ that leaks in at the lid stays in the box: 1 mm over the build area it is about a tenth of the exhaust reading. **Heat (CFD, R3.7):** a 200 °C bed and block leave the jet as it was (2.52 m/s, 0.056 Pa), but their plume reaches the lid: 54–56 °C under the cover slide, 47 °C at the exhaust, 39 °C box average. Fume that escapes above the jet passes the slide at 40–70 mm, not 103 mm (rough: the plume moves). The plate loses 3.9 W by convection, as the thermal FEA has it | keep +5–10 mbar on the box; the exhaust analyzer gives the conservative number; expect the cover slide to foul faster than the isothermal runs suggested, and watch it in the first builds |
| The FT-1V purge CFD not run | [`results.md`](analysis/out/cfd/results.md) | the cube's flow purge (20 L/min, low diffuser, high vent) reaches 1000 / 100 ppm in 2.1 / ≈ 3.5 min, faster than the box; again the last air waits above the vent (32–48 % of the O₂ under the top plate). Two pump cycles to 1 mbar still do better: about 2 ppm in 5.0 min with 45 L of argon (0-D), where the flow purge needs ~75 L for 100 ppm (R3.6) | keep pump-purging FT-1V; if it is ever flow-purged, vent through the top plate |
| The cube's face opening unpublished | [`cad/`](cad/README.md), [`live-reads-2026-11-28-notes.md`](live-reads-2026-11-28-notes.md) | still unpublished: Ideal Vacuum's site blocks the Pi, and the frame's STEP was never archived. Estimated 250–260 mm from Ideal Vacuum's render, 243 mm from the brochure's volume. The deck has to lie in the cube's bottom pocket, which is as big as the face opening, so the opening must be ≥ 245 mm square (247 mm with 1 mm a side), or 245 + 0.586 r with corner radius r. Tilting the cassette doesn't help, and round 2's edge-on fallback can't lie flat either | **round the deck plate's (MK-01) corners to R 30**: it then fits a 250–260 mm opening with corners up to R 25.4. At 243 mm only a 240.2 × 197.3 mm deck fits. Ask Ideal Vacuum for P107540's drawing before ordering the cube |
| A 64-bit DLL for the RTC4 unconfirmed | [`control/`](control/README.md), [`live-reads-2026-11-28-notes.md`](live-reads-2026-11-28-notes.md) §2 | **it exists:** SCANLAB's public RTC4 Software 2023-11-02 has `RTC4DLLx64.dll` and a signed x64 driver, and SCANLAB's RTC4 brochure (11/2026) still lists the RTC4 PCIe. `rtc4.py`'s prototypes now match SCANLAB's `RTC4expl.h` (`select_rtc` fixed). The hardware list stop is wired to the RTC4's /STOP (laser connector pin 9) too (I/O list S-13) | run the RTC4's PC on Windows 10 x64: Windows 11 isn't named |
| Prices not read | [`live-reads-2026-11-28.csv`](live-reads-2026-11-28.csv) | PicoScope 4824A US$2,999, in stock. Acoustic emission: a PXR15 sensor and a used PAC 1220A preamp come to about $455 on eBay, against `parts.csv`'s $800–2,000. The Pi HQ camera (C/CS mount) is out of stock at every seller read (Digi-Key expects stock on 28 Dec); the M12 version is in stock. **The stray-beam thermostat in `parts.csv` was a normally open part**: the normally closed Sensata 67L075 ($8.11, 1,368 in stock) replaces it | `parts.csv` S6 and the monitoring lines |
| BYU's purchasing-card rules not checked | [`live-reads-2026-11-28-notes.md`](live-reads-2026-11-28-notes.md) §7 | $3,500 a purchase at most, no split purchases, $10k a month on a card ($20k on a department card); eBay isn't mentioned | `fast_track.py` totals the card orders: FT-1's come to about $29k at the high prices, 2.9 cards' monthly limit, so spread them over cards or months. Zaber's two stages ($5,896) need a Workday requisition |
| Progression video on the round-1 model | [`video/`](video/README.md) | **not re-rendered.** Its port to v2 was half done when the first attempt stopped (the planner's assembly paths still collided with v2's new parts), and a render takes hours | the round-2 video stands, labelled as round 1's model |

**Which model each analysis used, after round 3:**

| Work | Model |
|---|---|
| CAD checks, progression, renders, STEP | v2, g3 gantry (round 3) |
| Process and optics, RTC4 lists | v2 (round 3) |
| Structural FEA | v2 (round 3): door, cube plate, rod; the gantry g3 with bolted joints |
| Thermal FEA | v2 (round 2) |
| CFD | v2 (round 3) |
| Fabrication (pieces, CAM, hours) | v2, g3 gantry (round 3); drawings on v2 too (47 sheets) |
| Progression video | v1 (round 2) |

**What round 3 does to the dates and the cost.** The v2 fabrication set is 47 pieces (41 to FT-1), and its 81–166
shop hours now set FT-1's date. At 5–8 shop hours a working day FT-1's first coupons come at 4.2–11.0 weeks (round 2:
3.7–9.3), and at 3.6–7.1 weeks with 12 shop hours a day ([`out/summary.md`](out/summary.md)). The shop calendar's
two-person case still meets every date at the expected hours: two people who program and cut full time for the first
11 working days give first coupons at 3.5 weeks, 4.6 at the high hours ([`fab/out/plan.md`](fab/out/plan.md)). FT-1
costs $30.6k–49.8k ($25.4k–42.2k without monitoring), $1.5k–2.5k more than round 2, almost all of it shop time. FT-0
costs $22.7k–39.7k with first tracks at 2.4–6.9 weeks; FT-1V $42.1k–63.5k with first coupons at 4.9–12.8 weeks.

## 0a. Round 2 (2026-11-27): what the detailed design changed

Sterling asked for the design to be worked through properly: real vendor geometry, analysis, fabrication and a video.
This round did that in parallel workers, each in its own folder, and read prices and drawings live through the lab Pi
in headed Chrome with real mouse clicks. Each finding below links the folder with its numbers and method.

| Finding | Where | What changes |
|---|---|---|
| **With the lens over the plate's centre, a flat aluminium plate at focus would send about 342 W back into the used laser's fibre core** (R 0.9 at 400 W) | [`process/`](process/README.md) | the scan head and lens move **30 mm toward −Y** (the nozzle): every plate point is then 10–50 mm off axis and the return misses the core; the window stack moves to y = −11 mm (box) / −21 mm (cube); the cover-slide holder opens to Ø44 mm. First test on arrival: 50 W on a bead-blasted plate, watching the laser's back-reflection status bit; ask IPG with the serial number whether this unit has back-reflection protection (Edison's top risk) |
| **The RTC5 can't drive the 2003 hurrySCAN 25**: its head connector speaks only SL2-100, the head XY2-100 | [`control/`](control/README.md) §6 | a used **RTC4 PCIe ($400)**, which drives XY2-100 natively, replaces the RTC5 ($1,499.99); the supervisor has backends for both. Unconfirmed: a 64-bit DLL for the RTC4 |
| **Zaber's own STEP shows the X-LSQ075B is 285.9 mm long**, not the ~241 mm estimated last round, so it doesn't fit the deck or the cube | [`cad/`](cad/README.md) | the recoater is the **X-LSM100B-E03** (239.2 mm, 101.6 mm travel, $2,871, 1–5 days); the deck is 245 mm |
| The other bought parts measured from the makers' files: X-VSR20A 88 × 101 mm; hurrySCAN 20/30 housing 206.9 × 140 × 180 mm, 5.8 kg; LINOS working distance 296.2 mm; the box is a real part (Saginaw SCE-16EL1208SSLP, $694.24) | [`cad/`](cad/README.md), [`live-reads-2026-11-27.csv`](live-reads-2026-11-27.csv) | the model is redrawn on them (CAD v2) |
| **The laser's rating label** (listing photos): made Feb 2015, 1/N/PE 200–240 VAC, 10 A | [`control/`](control/README.md) §3 | the laser needs its **own 208/240 V, 15 A two-pole circuit**: a Physical Facilities request on day 0. Everything else is ~440 W on one 120 V 20 A circuit |
| **Safety chain:** Omron documents the G9SE-201 only with direct-opening switches and Type 4 OSSD sensors, and two lid switches in series mask each other's stuck contacts | [`control/`](control/README.md) §2 | **one Omron D4NS-2CF tongue switch per guard** (lid, beam tube), $96.91 each today; a contact-level check of the whole chain (1,048,576 transitions) never emits with a contact open |
| **The trace O₂ analyzer reads only to 10,000 ppm**, so it can't show the box is safe to open | [`control/`](control/README.md) §1 | a percent-range O₂ transmitter on the exhaust, a valve that keeps the trace cell out of air, possibly a sample pump |
| **The plate's heat sets the build time.** The thermal FEA (CalculiX, CAD v2) gives 0.67 W/K from the substrate top to the block (0.83 W/K across the 0.1 mm argon gap); without a dwell the substrate runs 41–106 K over 200 °C | [`analysis/out/fea/`](analysis/out/fea/), [`control/`](control/README.md) §7 | a dwell takes most of each layer: at the FE conductance a 10 mm build takes 2.1–4.2 h with the block at setpoint, **0.8–1.8 h with the block 20 K below the plate** (round 1 assumed 1.2–1.8 h with no dwell) |
| **Process window** from a melt-pool model calibrated on 15 published AlSi10Mg tracks | [`process/`](process/README.md) | starting set **255 W, 1.25 m/s, 0.10 mm hatch, 30 µm layers**; first build three 10 mm and two 5 mm cubes; 0.60 h for 10 mm before any dwell; RTC lists for commissioning rungs 1–3 |
| **Structure** (CalculiX) | [`analysis/out/fea/struct.md`](analysis/out/fea/struct.md) | a **sponge silicone gasket**, not a solid cord (the cord needs 4.0 kN to close); the gantry as drawn in round 1 has a **13 Hz** first mode, so **four 45 mm posts with braces** (79 Hz in an equivalent model). Drawn in CAD v2 and re-run as drawn: 43 / 60 / 67 Hz; with front knee braces, a top flange and gussets on the head plate (now drawn) **50 / 67 / 94 Hz**, the frame no longer racks, but mode 1 is still under the 60 Hz minimum: the head swings on the flange plate below the beams; moving the gussets under the head changes nothing (49.8 Hz), because the head's centre of mass sits 95 mm out from a plate held only near its top. **A support plate on the head's far face from both cross-beams (variant g3, drawn and clash-checked) gives 62 / 101 / 179 Hz**, over the minimum: that is the frame to build); the cube plate and window pass (SF 34 and 74); the X-VSR20A must pull the rod down past its O-ring drag (7–45 N); the Thorlabs stage needs one O-ring |
| **Cross-flow** (OpenFOAM, laminar and k-ω SST, 237k cells) | [`analysis/out/cfd/`](analysis/out/cfd/) | the slot jet holds 2.6–2.7 m/s over the build area; bed shear 0.03–0.05 Pa, below the 0.053–0.118 Pa that starts to lift 63 µm powder; 96–99 % of tracers released 0.5–3 mm up reach the collector |
| **Purge** (OpenFOAM, passive and buoyant two-gas runs) | [`analysis/out/cfd/`](analysis/out/cfd/results.md) | through the nozzle alone, as drawn, the box takes 33–50 min to 1000 ppm; **a low diffuser and a high vent reach 1000 ppm in 2.6 min and 100 ppm in about 5 min** (argon displaces the air from the floor up), faster than perfect mixing (6.2 / 8.9 min). Two bulkheads, a diffuser and a ball valve; the analyzer samples the vent |
| **Fabrication** (FreeCAD CAM, 66 setups, every program checked in a voxel simulation; 35 drawings) | [`fab/`](fab/) | with PR 266's per-part allowances, FT-1's parts need **about 59–123 shop hours, not 25–40**. The schedule below is redone on them |
| **Progression video** (5:51; every frame audited for collisions; PR 266's camera check passes; scan vectors from the process program) | [`video/`](video/README.md), [YouTube](https://youtu.be/kdaj7jzdJyI) | shows round 1's model and numbers, labelled as such |
| **Monitoring** after PR 266's `monitoring.md`: layer camera, two raking lights, a coaxial photodiode, acoustic emission, thermocouples, one digitizer on the laser's time base | [`cad/`](cad/README.md) (MON1–MON8), [`control/`](control/README.md) | $4.5k–6.2k at FT-0 and $5.3k–8.2k at FT-1 (`parts.csv` group "Monitoring") |
| **Edison round 2:** seven design risks reviewed; the top five with first-week checks | [`../edison/ft-round2-review/`](../edison/ft-round2-review/answer.md) | back reflection, piston binding at 200 °C, purge leaks, hopper dosing of fine Al, cover-slide fouling; the commissioning steps in `control/ftctl/commission.py` follow them |

**Which model each analysis used.** The CAD v2 model landed partway through the round, so not everything was re-run on
it:

| Work | Model | Note |
|---|---|---|
| CAD checks, progression, renders, STEP | v2 | [`cad/`](cad/README.md) |
| Thermal FEA | v2 | [`analysis/out/fea/`](analysis/out/fea/) |
| Structural FEA | v1 for the lid, cube plate, window and rod; the gantry also on v2's drawn frame | v2's frame: 43 / 60 / 67 Hz as first drawn, 50 / 67 / 94 Hz braced, 62 / 101 / 179 Hz with the head's far side supported (g3) ([`struct.md`](analysis/out/fea/struct.md) 4c addendum) |
| CFD | v1 (same box, cassette and nozzle) | [`analysis/out/cfd/`](analysis/out/cfd/) |
| Process and optics | v1 geometry, own optics model | its changes (lens offset, window position) are in v2 |
| Fabrication (pieces, CAM, drawings, hours) | v1 | v2's changes listed and costed in [`fab/out/v2/delta.md`](fab/out/v2/delta.md); `fab/parts.py` stops with a message on v2 until ported |
| Progression video | v1 | [`video/`](video/) |

## 1. What sets the schedule of PR 266's design

| Long pole | Time | Source |
|---|---|---|
| IPG YLR-500-U3-SM-AC, new | 10–12 weeks after the order, plus BYU's PO (10–14 days) and freight: 12–15 weeks | [IPG quote](../quotes/ipg-ylr-500-u3-sm-ac.md), [`lead-times.md`](../robot-build/lead-times.md) |
| IDEC HS6B guard switch (S2) and Omron K8DT relay (H2), as chosen | 27 weeks; out of stock until 2027-03-03 | `lead-times.md` §2 |
| 57 machined parts | 287.3 h with a 4th axis (CAM 132 h, setups 99 h); 134 BYU hours on the recommended hybrid | [`manufacturing-route.md`](../robot-build/manufacturing-route.md) |
| Build module: turn, weld, bore, honing sent out | 3–6 weeks, unquoted | `manufacturing-route.md` |
| Used majors + swapped switches + outsourcing split | assembled at 10.3–11.5 weeks; fabrication sets it | `lead-times.md` §1 |
| LSO registration, EHS dust hazard analysis, a 208–240 V circuit | unknown | [`safety.md`](../safety.md) |

The parts that make the machine slow come from requirements a first machine doesn't need:

| PR 266 requirement | What it forces | FT-1 |
|---|---|---|
| Pump-purge to 1–10 ppm O₂ | a vacuum-rated machined chamber, 29 glands, a scroll pump, a Pirani gauge, vacuum feedthroughs, a sealed rod exit | flow purge to 100–1000 ppm in a stock box; add the vacuum later (FT-1V, or PR 266) |
| Heated build modules Ø25/50/75 on a sealed piston | honed bores, hot sliding seals, clearances that close as the plate heats, zero-point clamps | one Ø40 mm plate in a well heated to the same temperature, so the clearance doesn't change |
| Fits a VLM tray (≤ 695 mm) | low-profile layout, folded Z, 12U rack, dock, UPS | a bench machine |
| Robot-tended | drawbar, grip blocks, liners, AprilTags, pneumatic door | Python control of every axis now; robot features later |
| Recirculating gas at 140–200 L/min | a sealed blower, plenums, a HEPA housing in the loop | once-through cross-flow from the cylinder for the first print (~27 L/min on the Ø40, 86–110 on the T3); a loop with a gas-tight blower is sized as the option for steady use ([`analysis/argon/`](analysis/argon/README.md), issue 426) |
| Class 1 guard around the whole machine | T-slot guard, sliding guard door, guard lock | the stainless box and a beam tube are the enclosure |

## 2. The alternatives

| | Alternative | Parts + shop time | First tracks | First coupons | O₂ | Heated plate | Main risk | Verdict |
|---|---|---|---|---|---|---|---|---|
| A | PR 266's design, fast-tracked (used majors, swapped switches, outsourcing split) | $70k–76k at spec with used majors (`lead-times.md`) | ~11.3–13.5 wk | ~12–15 wk | 1–10 ppm | Ø25/50/75 modules | honing, 134+ BYU hours | the long-term machine, not a 6-week one |
| **FT-0** | **Single-track bench**: used laser chain over a heated plate in a stainless box, hand-spread layers | **$22.7k–39.7k** ($18.0k–33.3k without monitoring) | **2.4–6.9 wk** | single layers and pads only | 100–1000 ppm (flow) | Ø40, 200 °C | the used laser's condition | **do first** |
| **FT-1** | **Purge-box LPBF**: FT-0 plus a heated well, a piston stage and a hopper-blade stage | **$30.6k–49.8k** ($25.4k–42.2k without monitoring) | **3.2–9.0 wk** | **4.2–11.0 wk** at 5–8 shop h a day; 3.5 wk with two people full time in the shop for 11 days | 100–1000 ppm (flow) | Ø40 well, 200 °C | shop hours; approvals; hopper flow with fine Al | **recommended** |
| FT-1V | FT-1 in a stock vacuum cube with a pump-purge kit | $42.1k–63.5k | 3.9–10.8 wk | 4.9–12.8 wk | < 100 ppm in 2–3 cycles | Ø40 well, 200 °C | stages and grease under vacuum; two POs | if O₂ below 100 ppm is required from day 1 |
| E | Laser engraver as the base (PR 266 §1b) | $7.5k–9.5k for a 200 W MOPA engraver | – | – | – | add-on | pulsed only: Monport's GT 200W has no CW or quasi-CW mode, and its board is closed (Sterling's 2026-11-19 update) | **dropped** (PR 266's [`decisions.md`](../decisions.md) items 22 and 3, 2026-12-09): pulsed only, and the engravers' sources are PRC-made |
| F | Buy a commercial desktop unit (AO Metal A30, Xact XM200C, ...) | $59k–130k (PR 266 §2.2) | vendor lead time + PO and any bid steps | – | ≤ 1000–3000 ppm typical | none listed on the desktop units | lead times not published; no heated plate | a cost comparison only: there is no go/no-go point and no commercial fallback; the lab builds its own machines (PR 266's [`decisions.md`](../decisions.md) item 6) |
| G | Reduced-build-volume insert in BYU's Concept Laser M2 | an insert, ~$1k–5k (estimate) | 2–6 wk (estimate; depends on that lab) | same | the M2's | check whether the M2 has one | the lab's willingness, warranty and schedule | ask this week |
| H | Outside builds (service bureau with a reduced build volume; the University of Utah's Aconity MIDI, ~1 kg fill) | per build | 1–3 wk per build (estimate) | same | theirs | theirs | 0.25–1 kg of powder per alloy; no in-situ data | only for one specific alloy |

A's weeks are `lead-times.md`'s 10.3–11.5 weeks to an assembled machine plus 1–2 weeks of commissioning (estimate). FT-0,
FT-1 and FT-1V come from `fast_track.py`. E, F, G and H are not costed in detail. FT-1's coupons feed PR 266's open
questions (section 4); they don't decide whether PR 266's machine is built.

## 3. FT-1 in detail

### 3.1 Layout

![FT-1 side section, to scale](img/ft1-section.png)

*FT-1 to scale, a sketch drawn by `fast_track.py` from its constants. The reference is the CadQuery model in
[`cad/`](cad/), redrawn in round 2 on the makers' STEP files and drawings (the LINOS lens's working distance is 296.2 mm
by its datasheet), with interference, beam, travel and fit checks. The structural and thermal FEA and the gas CFD are in
[`analysis/`](analysis/).*

```
                 IPG YLR-400-SM (on the bench or a cart) ── fibre ──┐
                                                                  collimator
                                                                     │
                     T-slot frame ──── hurrySCAN 25 + LINOS f = 254 mm
                                                     │ beam tube (enclosed, interlocked)
   ┌──────────── lid = the box's hinged door, Ø100 mm fused-silica window + cover slide ────────────┐
   │   argon in ▶ slot nozzle  ▼ beam (window ~150 mm above the bed)                     exhaust ▶ │── HEPA ── check valve ── building exhaust
   │   [hopper+blade on the Zaber X-LSM150B, under a sheet shield] ──▶ spreads left to right       │
   │                ┌── well block, 200 °C, 112 × 51 mm bore ────┐   overflow cup                   │
   │                │  heated plate + three-bar substrate, 200 °C│                                  │
   │  deck plate    └── Macor standoffs ──┘    │ rod             └── Macor standoffs                │
   └────────────────────────────────────────── O-ring gland ──────────── 16 x 12 x 8 in 304 box ────┘
                                               │                                  fan on the outside
                                    Zaber X-VSR20A (outside, under the box)
```

- **The box** is a 16 × 12 × 8 in 304 stainless NEMA 4X enclosure: Saginaw SCE-16EL1208SSLP, 0.075 in 304,
  quarter-turn latches, concealed hinges, poured-in-place gasket, $694.24 (read 2026-11-27; round 1's "SCE-16128CHNFSS
  class" isn't sold). It lies on its back, so the door is a hinged lid. **Keep a soft gasket:** the structural FEA found
  that a solid Ø3 mm FKM cord needs 4.0 kN to close, far beyond the clamps, while a closed-cell silicone sponge strip
  needs 0.54 kN and still seals at a +50 mbar fault ([`analysis/out/fea/struct.md`](analysis/out/fea/struct.md)). Holes:
  the window, two gas bulkheads, the O₂ sample line, IP68 cable glands, and the rod gland. Since FT-1T3 the deck is
  306 × 245 mm and sits on the box's four panel studs, to carry the X-LSM150B; FT-1V's cube keeps a 245 mm deck
  ([`cad/`](cad/README.md#ft-1t3-2026-12-09-three-tensile-bars-a-build-on-ft-1)).
- **The beam path is enclosed from the fibre to the plate:** collimator, scan head, lens, a tube from the lens to the
  window ring, the window, the box. With the lid shut there is no open beam, so the machine is Class 1 by construction.
- **The window** (FT-1T3, from S2 on: Edmund #29-606, Ø100 × 5 mm fused silica with the broadband NIR II coating,
  $905) sits in a Ø120 ring in the lid, about 152 mm above the bed and centered 6.5 mm in front of the plate's
  center, because the head and lens sit 30 mm in front of it (back reflection, [`process/`](process/README.md)). A
  Ø101.6 × 1.0 mm cover slide below it takes the spatter, in a holder with a Ø92 opening. At a 5 mm collimated beam
  the beam is 3.0 mm across at the window: 5.7 kW/cm² at 400 W. The scan over the three bar blanks sweeps a 74 × 38 mm
  patch of the window's Ø90 clear aperture (4.3 mm a side to spare); the tightest openings, at the worst pivot of the
  scan mirrors, are the window flange's Ø88 bore (2.2 mm a side), the inner clamp ring (2.8 mm) and the holder (2.9 mm)
  ([`process/out/ft1t3-optics.md`](process/out/ft1t3-optics.md)).
  The thinner window moves the focus 1.86 mm, so the lens sits 1.4 mm lower than with round 3's window (the head is
  set for 1.89 mm, from the 1.1 mm slide first drawn; commissioning's focus ladder takes up the 0.03 mm). FT-1V keeps
  round 3's Edmund 38-990 (Ø50.8 × 9.53 mm, 1064 nm V-coat) in the cube.

### 3.2 The laser chain, used

| Item | Listing (read 2026-11-26 through the lab Pi) | Price | Returns | Delivery to Provo |
|---|---|---|---|---|
| IPG YLR-400-SM-EOS, 400 W single-mode CW | [eBay 287712672728](https://www.ebay.com/itm/287712672728), OCO Industrial, El Paso TX | $2,099.99 or Best Offer + LTL freight ($300–600, estimate) | "Free returns" | freight, "Check the item description" |
| SCANLAB hurrySCAN 25, "for 1064nm up to 1500W w/ Optics", "Removed from a working system" | [eBay 358291508540](https://www.ebay.com/itm/358291508540), Leander TX | $1,286.29 or Best Offer | "Returns accepted" | "Estimated between Sat, Nov 28 and Wed, Dec 2" |
| ~~SCANLAB RTC5 PCIe with 3D option~~ (not chosen in round 2: it can't drive the XY2-100 head without a converter) | [eBay 358030746607](https://www.ebay.com/itm/358030746607), Leander TX, "LAST ITEM AVAILABLE" | $1,499.99 or Best Offer | not shown | "Estimated between Mon, Nov 30 and Thu, Dec 3" |
| **SCANLAB RTC4 PCIe** (round 2; native XY2-100) | [eBay 366737163447](https://www.ebay.com/itm/366737163447), Sacramento CA (read 2026-11-27) | $400.00 | returns accepted | "Estimated between Wed, Dec 2 and Tue, Dec 8" |
| LINOS F-Theta-Ronar f = 254 mm, 1064 nm | [eBay 298724791756](https://www.ebay.com/itm/298724791756) | $539.99 or Best Offer | "Free shipping and returns"; 30-day warranty | "Estimated between Mon, Nov 30 and Thu, Dec 3" |
| Backup laser: IPG YLR-200-SM-EOS, "Refurbished by the original Manufacturer" | [eBay 257041174571](https://www.ebay.com/itm/257041174571) | $2,450.00 | "Returns accepted" | not shown |

- **#348 redrew these parts from their drawings, the listings' photos and, for the beam dump, its maker's CAD
  (2026-12-10)** and found
  ([`cad/vendor/laser-optics/FIDELITY.md`](cad/vendor/laser-optics/FIDELITY.md)):
  - **L1's listing has ended:** "ended by the seller on Sun, Dec 6 ... because the item is no longer available". The
    backup, L1b (YLR-200-SM-EOS, $2,450), was still listed on 2026-12-10. Its photos show L1's 6U water-cooled chassis
    and connector strip (not the 4RU of IPG's brochure for the standard YLR-200), made in June 2009 for 230 VAC, 10 A;
    `P["laser"] = "L1b"` draws it in L1's place.
  - **L1 is a 6U (266 mm), water-cooled chassis** with no fans, its water in and out on the back, so it needs
    cooling water: the building chilled-water loop L10w (Sterling dropped the chiller, L10, on 2026-12-16; a
    CW-6000DN is the fallback if Facilities refuses, [`cooling/`](cooling/README.md)). Its process fiber leaves from the back through a ribbed bend restrictor and ends in IPG's own
    collimator, so L2 (a QBH collimator) isn't needed. MK-22b, now an adapter on the scan head's input plate, holds
    the collimator, bored to its measured diameter.
  - **The fiber's minimum bend radius is 100 mm unstressed, 200 mm stressed** (IPG's YLR user guide, p. 92). Its route,
    up from the laser's back, over the laser and down into the collimator, is 2.07 m with four bends at R 145, so lay
    it without tension, and coil the rest loosely at R ≥ 150 (IPG's YLS-SM datasheet offers 5–20 m; L1's length isn't
    stated). `ft_checks.py` checks the bends.
  - **The bench can't stand against a wall at its left end.** The laser stands with its back near the bench's back
    edge, so its rear block reaches 91 mm past that edge, its plugs and hoses 151 mm, the fiber's riser 172 mm and the
    spare coil (drawn as a keep-out: 2.9 m of a 5 m fiber at R 150) 179 mm
    ([`keepouts.md`](cad/vendor/laser-optics/out/keepouts.md)). The riser and the fiber's high run, 1.15 m above the
    bench, hang free in the model: a post or wall hook behind the bench must hold the riser and the coil, and something
    must hold the run's corner over the laser, so the fiber's weight doesn't hang on the collimator. Or the laser goes
    on a cart behind the bench.
  - **Superseded on Dec 18:** Kentek's TRAP-IT ABD-2CNP was bought in place of the EKSMA (item 4 of the laser's
    checks below), and the CAD still draws the EKSMA until Kentek's drawing is in hand.
    **The beam dump is Standa's 10BDWC01-2, and Standa publishes its CAD.** EKSMA's 990-0820 has Standa's description
    word for word and the same drawing, so the dump is now drawn from Standa's STEP (grade A; ours differs from it
    only by the water passages inside, [`vendor_cad.md`](cad/vendor/laser-optics/out/vendor_cad.md)), and Standa is a
    second source while EKSMA's is out of stock. Its water ports are M8 × 1.25, and the barbed elbows sold with an M8
    thread are M8 × 1, so in S2 each port takes a Parker 34982-8-4 banjo for 1/4 in. hose on a 3 mm spacer and an
    M8 × 1.25 × 20 banjo bolt (Stafford Vehicle Components M8x1.25-SBBP): 20 mm under the dump, where 28 is free. The
    spacer is there for the hose: the axis port's barb ends inside the dump's footprint, and its Push-Lok hose (Ø12.7)
    would sit 1.35 mm into the dump on the eye alone; with it, 2.65 mm clear. Its M6 sits on the barbs' line, not 90°
    round.
  - **The head's input mirror block takes the beam straight down** (L3's listing photos 06 and 08), so the
    collimator stands vertically over the head's entrance side. SCANLAB gives the beam displacement as 29.88 mm (the
    model had 30.4).
- **What the sellers' own descriptions say** (read today in the listings' description frames):
  - **hurrySCAN 25:** "removed from a system that we saw working before it was decommissioned several years ago. That
    system used a 400 watt laser. We did not test this scanner separately." It comes with an objective of unknown focal
    length (Photonic Devices, marked "5428AO-A"), an adjustable focusing input lens, a goniometer-adjustable input mirror
    and a **water-cooled entrance aperture**, and no cables or manual. So the LINOS lens is only needed if the included
    objective's focal length is wrong, and the aperture needs water (parts line L10w).
  - **RTC5:** "tested using an IPG Photonics YLR-Series Laser System and is in good working condition" (P/N 117540.04,
    0–10 V analog out, 16-bit digital I/O). That is the same laser family as L1. **Round 2 drops it:** its head
    connector speaks only SL2-100, and the hurrySCAN 25 (SCANLAB test sticker dated 24.10.03) is an XY2-100 head. The
    used RTC4 PCIe ($400, eBay 366737163447) drives it natively ([`control/`](control/README.md) §6).
  - **YLR-400-SM-EOS:** "USED - GOOD CONDITION", "Unit in mint condition", "All warranty seals are in place", a 100 lb
    crate. Cooling, supply voltage, hours and the fibre end are not stated. If it is water-cooled it needs a ~1.5–3 kW
    chiller, which parts line L10 allowed for (up to $1.5k, estimate). It is, and since 2026-12-16 the building
    chilled-water loop L10w cools it instead (issue 493).
- **Each of these is under BYU's $3,500 PCard limit** ([finserve.byu.edu](https://finserve.byu.edu/paying-for-goods-and-services)),
  so none waits for a purchase order. Whether a PCard may be used on eBay was not checked.
- **Check each inside its return window.** On arrival, only what needs no emission: the label, the interface, the
  hours and fault log, and the guide laser. Everything that fires the main laser (items 4, 6 and 8) runs at S2, in the
  closed, interlocked box with the beam into the dump, at day 21 expected, inside the 30-day window
  ([`day0/safety-equipment.md`](day0/safety-equipment.md) §2, 2026-12-13):
  1. the laser's interface: an EOS unit may carry EOS-specific settings. Find the analog power input (0–10 V), the
     modulation or gate input, the hardware interlock loop and the guide laser, from IPG's YLR user guide;
  2. its hours, fault log and cooling (forced air, or water and a chiller), and its mains supply (probably 200–240 V
     single phase; check the label, and ask for a circuit on day 0 if the room has none);
  3. whether the fibre ends in a collimator, and its beam diameter, from the collimator's label or from IPG with the
     serial number, not by firing the beam with the path open. IPG's standard beams are 5 mm (76 µm spot at
     f = 254 mm) and 7.5 mm (51 µm). A used IPG collimator was listed at $495 on 2026-11-20;
  4. output power against setpoint, with a calorimetric check (power = flow × heat capacity × temperature rise):
     - **The dump is Kentek's TRAP-IT ABD-2CNP** (L9, bought Dec 18 for about $420): water-cooled, a 2 in. target,
       rated to 1 kW. It replaces EKSMA's 990-0820, which was out of stock; the copper cone dump
       ([`budget-35k/byu-built.csv`](budget-35k/byu-built.csv)) stays only as a recorded fallback. Kentek's TRAP-IT
       listing gives its limits: under 150 W/cm² on the target, 10 mm OD tube, 50 psi (3.4 bar) at most, and 3/4 gpm
       (2.8 L/min) of water for 201–500 W.
     - **At 400 W the beam must be at least about 19 mm across on the target** (400 W over 2.7 cm²; 29 mm at 1 kW).
       The beam is Gaussian, and its center runs at twice the average, so aim for 26 mm (1/e²), which keeps the peak
       under 150 W/cm² too.
     - **Defocusing can't get there inside the box.** After the f-theta, a 5 mm beam converges to the 76 µm spot at the
       powder plane, so in the box it is never wider than about 2.8 mm (just under the window). It would be 19 mm only
       about 965 mm past focus, and a dump near focus takes the full 400 W in a spot. Without optics the Kentek takes
       about 9 W at most.
     - **So a diverging lens goes on the dump's stand**, between the window and the target: a UV fused silica
       plano-concave lens V-coated for 1064 nm (fine at 1070 nm), such as Edmund's 6.0 mm × −12 mm (Stock #21-027,
       $145, 3 in stock on Dec 19; earlier notes called it #47-630, which is only its page's id).
       - Placed h above the focal plane, with h more than |f|, the lens turns the converging beam (5h/254 mm across
         at the lens) into one that diverges from a point s = h|f|/(h − |f|) above the lens, so it is
         5h/254 × (1 + L/s) mm across at a distance L below the lens.
       - With the lens about 140 mm above the focal plane (just under the window) and the target 100–140 mm below
         the lens, f = −12 mm gives 24–32 mm; f = −15 mm gives 20–26 mm; −20 mm gives 15–19 mm and is too weak.
       - **Placement, checked in the Dec 19 rubber-duck (`shop/rubber-duck-dec18.md` §6, `shop/duck/dump_lens.py`):**
         the cover-slide holder's lower lip is at z 125.5, so with the holder in, the lens's center goes at about
         h = 120 mm. The beam on it is then 2.36 mm (1/e²), 18 kW/cm² peak. Edmund's −12.00 mm focal length is at
         587.6 nm; at 1070 nm (n 1.4496) it is −12.24 mm (model). The target has to sit 137 mm or more below the
         lens, so draw it at 140 (26.1 mm spot, 150 W/cm² peak at 400 W); at 100 mm it would see 263 W/cm². With
         the holder out, h = 140 works with the target 114 mm or more below.
       - #21-027's clear aperture is 5.4 mm. At h = 120 with a 5 mm beam it puts 0.01 W on its rim centered, 0.09 W
         at 0.5 mm off and 1.4 W at 1.0 mm off: set it on the guide beam to ±0.5 mm. With a 7.5 mm collimator it
         puts 3.8 W on its rim even centered, so read the collimator's label first and use an Ø8 mm × −12 mm or
         Edmund #21-029 (Ø9 × −13.5 mm) if it says 7.5 mm.
       - Run the power steps with the window and the cover slide out (MK-02b bolted down and the tube seated on it
         keep the stack closed). With the window in, the parked beam would park the window's ghosts inside the
         f-theta's last element (4 W a face with NIR II, 13.5 W uncoated). With both out, the reading loses only
         the lens's 0.5 % and the target's reflectance.
       - Tilt the lens 2–3° so its reflections miss the head. Park the beam at the field's center: the lens is 6 mm
         across, so S2 fires no vectors into the dump. `ftctl`'s S2 field (Ø62.1 mm, set by EKSMA's Ø66.3 mouth in
         [`control/ftctl/config.py`](control/ftctl/config.py)) still has to be redone for the Kentek.
       - Check the spot on the target with the guide laser before the lid closes. Then a 5–10 W shot of under 1 s on
         burn paper over the lens holder (centering) and at the target plane (spot 26 mm or more). Then step the
         power up (50, 100, 200, 400 W), reading the probes at each step.
     - **Water:** the dump is last in the series loop (laser, then head, then dump), so it takes the loop's whole flow,
       about 4.5 L/min, at the loop's lowest pressure, well under its 50 psi. At 400 W that warms the water about
       1.3 K (2.0 K at Kentek's 2.8 L/min). So zero the two probes against each other with the beam off, in the same
       flow; their difference is then good to about 0.05 K, or about 4 %.
     - **Parts:** a flowmeter (Gems FT-110 173931, 0.5–5 L/min, #348) and two type-T probes (Omega TC-T-NPT-U-72, in
       Parker 2203P-4 tees). The Kentek's 10 mm tubes meet the 3/8 in. lines in AutomationDirect NITRA MS10M-14N-B
       push-to-connect fittings (10 mm × 1/4 NPT, nickel-plated brass, rated for water) screwed into Parker
       126HBL-6-4 barbs. EKSMA's banjos, bolts, washers, spacers, 1/4 in. hose and reducers are dropped.
     - The CAD still draws the EKSMA on its 28 mm stand (MK-31). The stand and the lens holder are redrawn once
       Kentek's drawing is in hand.

     Then the spot: burn a focus ladder of short lines on anodized aluminum at low power, stepping the plate height,
     and measure the line widths (at S2, on a metal plate at the powder plane in the closed box). Edison
     found no published acceptance test of ex-EOS IPG lasers, and recommends exactly these checks plus a fibre
     inspection and a scanner field calibration before any powder;
  5. the scan head's mirrors and coatings (it is rated to 1500 W at 1064 nm), its ±15 V supply, its XY2-100 link to the
     RTC4, its water-cooled aperture, and the focal length of its own objective, with the guide laser only;
  6. back reflection (round 2; issue 451): with the head 30 mm in front of the plate's center, 50 W lines on a
     bead-blasted plate while the supervisor watches the laser's back-reflection status bit (at S2, in the closed
     box), then ramp. `ftctl` refuses to arm with the bit set, refuses marks within 15 mm of the lens axis or slower
     than 100 mm/s, and turns every hatch toward the lens axis
     ([back reflection §10.8](../analysis/optics/back-reflection/README.md#108-the-design-search-and-the-ranked-changes)). If the head is ever tilted (1° is the proposal), check the sign first:
     traced downward, the lens axis must lean toward the plate (+y), so that a digital angle gauge on the head's
     mounting face reads it falling toward the nozzle. Judge the lean, not where the head ends up: turned about the
     bed, the whole head moves toward the nozzle, its lens exit by 5.2 mm at 1°. Then hold one galvo command, with the
     guide beam over the plate (don't re-aim it after tilting), and mark the spot on a card on the plate and on the
     card 50 mm higher, head level and then tilted. The spot on the plate sits further toward +y than the one on the
     raised card; tilted the right way, that offset must grow by 0.87 mm at 1° (2.6 mm at 3°). If it shrinks, the sign
     is wrong. The head must also turn about the bed, not about its seat: a shim alone moves the axis 6 mm toward the
     plate at 1° and returns 3.0 W into the core rather than 1.1 W (4.1 W level; uncoated slide). At galvo zero, which
     lands over the nozzle, the spot on a card on the nozzle's top must land 0.24 mm toward −y of where it did with
     the head level (0.73 mm at 3°): about 6 mm toward +y means the head turned about its seat, so move it toward −y
     until it does
     ([back reflection §10.4 and §10.8](../analysis/optics/back-reflection/README.md#108-the-design-search-and-the-ranked-changes)).
     The wrong sign returns 12 W into the core at 1° and 188–313 W at 3° (with the V-coated slide). Ask IPG, with the serial number, whether this unit has back-reflection protection,
     and its core and cladding return limits;
  7. the country of manufacture on its rating label (2026-12-09: no PRC-made laser, new or used; used purchases are
     fine, PR 266's [`decisions.md`](../decisions.md) item 3). The listing states neither the country nor which IPG
     plant built the unit, so ask the seller for a photo of the label before paying, and read it again on arrival;
  8. the analog power input's step response (2026-12-09, for closed-loop control): whether this unit has the input at
     all, or takes its power only over RS-232 ([`control/`](control/README.md) §5), and how fast its output follows a
     10–90 % step, timed with a fast photodiode into the dump at S2, in the closed box (NIST measured 50–60 µs on a YLR-1000-SM; the 2007 YLR-SM
     sheet lists the YLR-500-SM at only 0–5 kHz modulation). Without the input, the in-layer mode acts on the gate
     instead ([`control/`](control/README.md) §12).
- **This laser is FT-1's** (PR 266's [`decisions.md`](../decisions.md) item 2): it is tested inside its return window
  as above, and PR 266's machine budgets a new single-mode laser later.
- **Scan-card software** (the RTC4 DLL and correXion) comes from SCANLAB's download portal after registration. **A
  64-bit RTC4 DLL exists** (round 3): SCANLAB's own loader `RTC4expl.cpp` (2013) loads `RTC4DLLx64.DLL` on 64-bit
  Windows, and SCANLAB's download page still carries an RTC4 package (2023.11.02); see [`control/`](control/README.md)
  §6. The correction file for this head and lens has to be made with correXion and a burned grid.
- **The new alternatives are slower or dearer:** Thorlabs' QS20XY-Y1 galvo is "Available: Today" at $5,893.56 but needs
  a PO; a new SCANLAB head and RTC6 are quote-only.

### 3.3 The powder bed

- **FT-1T3 (2026-12-09): FT-1's bed is now a 112 × 51 mm plate for three sub-size E8 flat bars**
  ([§FT-1T3](#ft-1t3-2026-12-09-three-tensile-bars-a-build), [`cad/`](cad/README.md#ft-1t3-2026-12-09-three-tensile-bars-a-build-on-ft-1)).
  The heated-well idea below is unchanged: a 112 × 51 × 6 mm 6061 substrate with three 104 × 13 mm bar blanks on a
  112 × 51 × 24 mm heater plate with four 50 W cartridges, riding in a 112.2 × 51.2 mm R5 bore (wire EDM) in a
  136 × 91 × 40 mm 6061 block with four more. The rod stays on the Ø40's center, 8.5 mm in front of the plate's,
  so the Ø40 still swaps in by hand with its own block, nozzle, collector and hopper, and a Ø25 sleeve in the Ø40
  well takes 15 g loads. Two dowels and four M3 screws hold the substrate from below, because the bars cover its
  top: **each build's bars come out with the plate and rod**, lifted 104 mm out of the bore (checked clear in the
  CAD), and the substrate is unscrewed on the bench. The Ø40 text below still describes FT-0, FT-1V and the swap.
- **A heated well, not a honed bore.** The plate (Ø39.8 × 28 mm 6061, with two 1/4 × 1 in. 50 W cartridge heaters in
  axial holes and a thermocouple, their leads run down the hollow rod; [`cad/`](cad/README.md#what-drawing-it-to-size-changed))
  rides in a Ø40.00 mm bore in a 6061 block. The block has its own two heaters and is held at the plate's temperature.
  Same alloy at the same temperature means the 0.1 mm radial clearance doesn't change when the machine heats up, which
  is what forced PR 266's honing and clearance study ([`preheat-and-plates.md`](../preheat-and-plates.md)). A fibreglass
  rope in a groove round the plate keeps powder out of the gap. Heat both together on start-up.
- **Thermal break:** the block stands on Macor standoffs. The plate sits on the rod, a thin-wall 1/2 in. 304 tube, which
  is its thermal break (about 2 W at 200 °C) and carries its leads out below the box.
- **The piston stage is outside the box,** under the floor: a Zaber X-VSR20A (20 mm travel, 0.095 µm microstep, 100 N).
  The rod enters through a lightly greased O-ring gland. With the box at +5–10 mbar of argon, that gland only has to
  stop gas, not hold vacuum. 20 mm of travel gives 15 mm builds and room to lift the plate for removal.
- **The recoater is a moving hopper with the blade on it,** on a Zaber X-LSM150B-E03 for FT-1T3 (152.4 mm, rated
  0–50 °C; $3,004, "Lead Time: 1-5 Days", read 2026-12-09; 290 mm long by Zaber's STEP, so it needs the box's
  306 mm deck: the hopper parks at x −64 to dose and at 76.5 while lasing, 140.5 mm of the travel). FT-1V's cube
  (289.6 mm inside) can't take it, so FT-1V keeps the X-LSM100B-E03 (101.6 mm, 104 mm/s, 25 N; $2,871; 239.2 mm
  long, so it fits a 245 mm deck; round 1's X-LSQ075B measures 285.9 mm, [`cad/`](cad/)). Either sits inside the
  box under a stainless shield. This is Heriot-Watt's arrangement ([Bidare et al. 2017](https://doi.org/10.1016/j.addma.2017.06.007),
  via [Edison](../edison/ft-fast-track-review/answer.md)):
  - a gravity-fed V-shaped reservoir travelled with the spreader on a stepper and lead screw;
  - the build support descended like a piston behind a Teflon O-ring;
  - rigid tungsten-carbide knife and cylindrical spreaders jammed, so it settled on a 3 mm silicone cord;
  - it made > 99 % dense 5 mm cubes (~125 layers) in ~1.5 h each, set by its 10 mm/s recoater.

  The Ø40's hopper holds ~30 cm³ and feeds through a 1.5 mm slit, pulsed by a small vibration motor with the hopper
  parked (#413, below); FT-1T3's is 30 × 57 × 95 mm
  (~125 cm³, a 57 mm blade), enough for its smallest build load of 164 g without a refill (PR 339 §10.2). Start with the silicone cord; keep an
  HSS blade as the alternative. PETRA III's synchrotron rig used the same idea, a gravity funnel with an elastomer lip
  (Uhlmann and Krohmer 2020, via Edison).
- **Seal and alignment details from a reduction kit.** An EOS build-volume reduction kit with a Teflon-ringed circular
  piston suffered piston rotation, which drifted the scan pattern, and powder spread beyond its frame
  ([Norouzi-Inallu et al. 2023](../edison/ft-fast-track-review/answer.md#2-fixed-powder-bed-designs-and-rectangular-piston-wells),
  via Edison). PTFE is near its continuous-use limit at 200 °C. So FT-1 uses a fibreglass rope rather than PTFE at the
  plate edge, clamps the plate to the rod without any rotational freedom, and keeps a skirt round the well top.
- **The sequence per layer:** scan, return the hopper-blade over the scanned layer, lower the plate one layer, spread
  forward into an overflow cup past the well. A compliant blade copes with raised edges on the return.
- **The substrate disc** (Ø39.8 × 6 mm 6061, three countersunk M2 screws at r = 17.1 mm, outside a Ø30 mm build area;
  an M3 head there would overhang the disc) lifts out with the
  coupons after a build. Make several.

**The Ø40's hopper, re-cut (#413, 2026-12-12).** Until #413 MK-08 fed through a 3.0 mm slot that kept pouring after
the vibrator stopped: in PR 355's DEM, about 6 g a stroke, 120 layers' worth at 30 µm, so a full hopper lasted 7 strokes
and the overflow slot filled in 3 layers. Issue 388's DEM found the fix, which is now in the design. MK-08 folds to the
T3's 1.5 mm slit with its lips 1.0 mm above the powder plane ([`cad/`](cad/README.md#the-ø40-hoppers-slit-and-shutter-413-2026-12-12)).
The Ø40 and Ø25 beds dose parked ([`control/`](control/README.md) §1.5): the vibrator pulses at the left park, is braked,
and the stroke starts 0.24 s later, once the heap under the slit has choked it, with the vibrator off. The same LAMMPS
slice, run through that sequence ([`analysis/configurations/`](analysis/out/configurations/README.md) §5):

«DOSE_TABLE»

The AlSi10Mg lots stop after the brake; the stroke drags a little more out of the slit before it chokes again. 316L
doesn't stop. With the vibrator off it pours until its own heap chokes the slit, and the stroke drags out more, so the
pulse can't set its dose. A 316L build on the Ø40 needs the backup shutter ([`cad/ft_shutter.py`](cad/ft_shutter.py),
parts.csv M3s, not in the first order) or a narrower slit. Neither is simulated, and whether the shutter doses 316L
well is open: closing, it leaves the slit's throat to empty, about 0.27 g of 316L (1.8 layers' worth). Each lot's pulse
is set on the bench before its first build (`commission.dose_calibration`, §3.11 rung 4).

**Powder:** a 10 mm build on Ø40 mm takes about 30 g of AlSi10Mg at a 1.8× dose, and a 15 mm build about 45 g
(`fast_track.py`, using `budgets.py`'s factors). A 10 mm build is 333 layers. Scanning and spreading take 0.6 h
([`process/`](process/README.md)); the dwell the plate needs to shed the laser's heat brings it to 0.8–1.8 h with the
well block 20 K below the plate, or 2.1–4.2 h with the block at setpoint ([`control/out/dwell-study-fe.csv`](control/out/dwell-study-fe.csv)).

### 3.4 Gas: flow purge and a once-through cross-flow

**FT-1T3 (2026-12-09):** the three-bar bed runs 86 L/min through a 120 mm slot nozzle with a screen pack and a
deflector pin, and out through a two-port collector. In the CFD, 82–91 % of the blanks are at 2.5 m/s or more (the
far blank, at about 2.5 m/s, is the weak spot) and the bed shear is at most 0.155 Pa. A build takes about 15 std m³ of argon, so two cylinders go on a manifold
([§FT-1T3](#ft-1t3-2026-12-09-three-tensile-bars-a-build)); at PR 397's 110 L/min it is 20–24 std m³, so a third
waits by the manifold. The purge table and the CFD below are the Ø40's.

| O₂ target | Volume changes (perfect mixing) | Expected at 20 L/min through G9's low diffuser (purge CFD) | Perfect mixing at 20 L/min (the slow end) | Argon |
|---|---:|---:|---:|---:|
| 1000 ppm | 5.3 | 3.1 min | 6.3 min | 0.06–0.13 m³ |
| 500 ppm | 6.0 | 3.6 min (interpolated) | 7.1 min | 0.07–0.14 m³ |
| 100 ppm | 7.6 | ≈ 4.9 min | 9.0 min | 0.10–0.18 m³ |

*Issue 493 settled the purge time on the CFD below (model): through the diffuser low on one wall, with the nozzle
off and the vent at the top open (`parts.csv` G9), argon fills the box from the floor up, faster than perfect
mixing. Perfect mixing is the slow end, if the plate's heat or a leak stirs the box. Before the CFD this table
expected 2–5× perfect mixing (13–31 min to 1000 ppm) for dead space and porous powder; the CFD's leak and powder
budget (R3.4) puts the hopper's powder at 1.6 ppm after 5 min. `ftctl`'s simulated purge now follows the CFD
(3.6 min to 1000 ppm, with the trace cell's 90 s of sampling; [`control/`](control/README.md) §1.1). The first
purge's O₂ log measures it. The T3 bed has no purge CFD, so its argon budget keeps the older allowance.*

- **Round 2's CFD of the purge** ([`analysis/out/cfd/results.md`](analysis/out/cfd/results.md), OpenFOAM, 23.2 L of
  gas meshed, 20 L/min, isothermal and leak-free):
  - **as drawn, purging through the slot nozzle alone is slow:** 33–50 min to 1000 ppm and 47–71 min to 100 ppm (no
    buoyancy, two meshes), past even perfect mixing's 6.3 / 9.0 min, because the jet runs straight into the collector.
    An analyzer on the collector's exhaust then reads about 4× under the box;
  - **a diffuser low on one wall and a vent under the lid on the opposite wall** let the denser argon fill the box from
    the floor and push the air out: **2.6 min to 1000 ppm and about 5.0 min to 100 ppm** (box average, with buoyancy),
    against 6.2 / 8.9 min for perfect mixing. A high diffuser mixes instead (about 4.7 / 6.8 min); a high diffuser with
    a low vent leaves the air on top (about 8.8 / 12.6 min);
  - **so:** add the diffuser (a sintered or mesh diffuser on a bulkhead) and the vent (a bulkhead with a ball valve),
    sample the analyzer from the vent line, purge with the nozzle off and the plate cold, then close the vent and start
    the cross-flow. The O₂ the real box reaches is then set by its leaks, not by the purge time;
  - **the cross-flow works as drawn:** the jet crosses the build area at 2.6–2.7 m/s and carries 96–99 % of the fume
    released 0.5–3 mm up into the collector; its shear on the bed (0.03–0.05 Pa) is at or under the lowest pick-up
    threshold for 63 µm AlSi10Mg (0.053 Pa). Fume that rises above the jet is only half caught. In FT-1V's cube the
    same jet gives 2.49 m/s over the build area and 95 % capture (k-ω SST, 233k cells).
- **Round 3's CFD on CAD v2** ([`results.md`](analysis/out/cfd/results.md) R3): the cross-flow is unchanged (2.50 m/s
  3 mm up, 0.055 Pa); the low-diffuser purge takes 3.1 / ≈ 4.9 min to 1000 / 100 ppm, because the Saginaw's dished door
  holds the last third of the O₂ above any wall vent, so **the vent goes through the door, at its top**. With the lid
  seated and the box at +5–10 mbar, the leaks the 0-D budget can name hold the exhaust at 2–6 ppm at 27 L/min and
  9–48 ppm at a 2 L/min dwell (estimates); O₂ that does leak in stays in the box, at about a tenth of the exhaust
  reading 1 mm over the build area (leak CFD). In FT-1V's cube the same flow purge reaches 1000 / 100 ppm in 2.1 / ≈ 3.5 min, but two pump cycles to 1 mbar still give about 2 ppm in 5.0 min. With the bed and block at 200 °C the jet is unchanged, but a plume reaches the lid (54–56 °C under the cover slide), and fume that escapes above the jet passes the slide at 40–70 mm instead of 103 mm (rough), so the slide may foul faster than the isothermal runs suggested.
- **Box gas volume:** ~23.5 L (25.2 L less 1.7 L of internals, measured in the CAD model; FT-1V's cube: ~22 L, which it
  pump-purges below 100 ppm in about 7 minutes with ~44 L of argon, [`cad/out/checks.md`](cad/out/checks.md)).
- **The nearest precedent got there by purging alone.** Heriot-Watt's 350 × 230 × 220 mm Perspex box reached < 0.5 % O₂;
  its reinforced high-pressure version reached < 0.1 % (1000 ppm) after about 10 min of argon
  ([Bidare et al. 2018](https://doi.org/10.1007/s00170-018-2495-7), via Edison). A sealed metal box should do at least
  as well.
- **What 1000 ppm costs AlSi10Mg:** going from 1000 to 100 ppm changed elongation by about 5.7 %, UTS by about 3 % and
  yield by about 1 %, at ~99.8 % density both ways (Baroutaji et al. 2023, via Edison). That is not evidence for 6061 or
  7075. Edison expects crack-prone alloys to be more sensitive to oxide films, which is a reason to log O₂ with every
  build and to keep FT-1V in view.
- **The floor is set by leaks and permeation, not the purge.** The box runs at +5–10 mbar behind a check valve, so gaps
  leak outward. Gaskets still let oxygen through. The used trace O₂ analyzer (Alpha Omega Series 3000, $650, "Returns
  accepted", read today) gives the real number on the first purge. If it stalls above ~500 ppm, swap the gasket first,
  then consider FT-1V.
- **Cross-flow:** a 45 × 4 mm slot nozzle at 2.5 m/s, ~27 L/min, a few mm above the bed, across the plate to an outlet
  on the far side. The exhaust goes through a HEPA housing (McMaster 5169K72 + 9179K14) and a check valve to the
  building exhaust. **Treat the filter as a fire hazard** (PR 266 §3.7): condensate can ignite on contact with air.
- **Argon use** (round 2, `ftctl`'s simulated builds at the FE conductance): with the cross-flow dropped to a 5 L/min
  hold during dwells, a 15 mm build uses about 1.6–3.0 m³ while building (1.8 m³ with the block 20 K cooler, A 0.45),
  plus about 0.4 m³ at the build flow while the plate heats and 0.06–0.18 m³ for the purge (the table above; issue
  493), so about 2–4 builds per size-300 cylinder. Without the low flow in dwells it is about
  three times that ([`control/`](control/README.md) §7).
- **The recirculating loop (issue 426, [`analysis/argon/`](analysis/argon/README.md)) is the fix once builds are
  routine.** A gas-tight blower moves the gas round through a settling trap, the HEPA, a cooler and a molecular-sieve
  dryer. A 2 L/min bleed and an O₂-controlled boost replace the once-through flow. That cuts a T3 build from about
  19 std m³ to 1.1–1.7, for about $4,500–10,500 of parts, which pay back in 11–38 builds. Becker's gas-tight VASF 2.50
  is the one blower found with a published helium leak rate at this size on 115 V. A 24 V blower sealed in a stainless
  can is the other route. The parts are in `parts.csv` (G11–G11m) at qty 0, and `ftctl` runs it with
  `Config().with_loop()` (control §1.6). The passive relief, the room O₂ monitor and the O₂ interlock's thresholds
  and trip are unchanged. One check from the loop's reviews applies once-through too, so to the first print: the
  purge ends only once the trace O₂ cell has shown it is sampling the box (control §1.1). A room O₂ alarm or a box that can't hold +2 mbar stops the blower in hardware. Edison's review of the loop asks for
  a dust hazard analysis (NFPA 484/652), bonding across every joint and a HEPA change-out procedure before the first
  aluminum build in it. The once-through exhaust collects the same condensate, so these apply today too
  ([`analysis/argon/`](analysis/argon/README.md) §3.6).
- **Water matters more than O₂ for Al** ([`vacuum-and-purge.md`](../vacuum-and-purge.md)): dry the powder in a vacuum
  oven and load it dry. Heating the plate drives water off the powder into the gas, which the once-through flow carries
  away. With the loop and no dryer, only the 2 L/min bleed carries it: 32–117 ppm of water at the bed (a −42 to −53 °C
  frost point), against 4–5 ppm once-through and the ≤5 ppm Al LPBF has been run at. So the loop takes a 3A
  molecular-sieve column on its whole flow, which holds 2–3 ppm, and a dew-point transmitter to show it.

### 3.5 Heat

**FT-1T3 (2026-12-09):** the three-bar bed holds 200 °C on 108.5 W with the argon on. Its nozzle and collector
sit on 2 mm PEEK base plates. Its 4 + 4 cartridges need a Mean Well HRP-600-24, and the dwell sets the build time:
5.5–11.0 h for 11 mm bars, or 4.1–6.2 h with the block 20 K under the plate
([§FT-1T3](#ft-1t3-2026-12-09-three-tensile-bars-a-build)). The table below is the Ø40's.

| | Value |
|---|---|
| Heater load at 200 °C (well block + plate, convection, radiation, standoffs) | ~56 W lumped; **11.0 W plate + 45.8 W block** in the thermal FEA with the fan (9.0 + 35.9 W in still air) |
| Installed heaters | 6 × 50 W Ø6 × 20 mm 24 V cartridges, 2 in the plate and 4 in the block (round 2; McMaster's page needs a login), margin 5× |
| Laser heat absorbed, averaged over a layer (400 W, 30 % of the plate scanned, absorptivity 0.3–0.6) | 46–91 W |
| Box air rise, still air | 32–46 K, so ~71 °C: **over the stages' 50 °C rating** |
| Box air rise with a fan blowing on the box | 9–14 K, ~39 °C |
| The light the plate reflects and the box absorbs, averaged over a layer (issue 451: 89 % of it from a blasted plate, most on the door) | 54–95 W |
| Box air rise with the fan, if all of that light heats the box air too (upper bound) | 18–19 K, ~44 °C: 1 K under `ftctl`'s 45 °C hold (61–63 K in still air) |

- **Put a fan on the box.** A 120 mm fan on the outside of the box (or a water-cooled deck) keeps the stages in their
  rating. The thermal FEA ([`analysis/out/fea/thermal.md`](analysis/out/fea/thermal.md), CalculiX-checked FE of the
  cassette on CAD v2) found that the recoater stage, which sits in the box, takes the box air's temperature: the
  X-LSM100B runs at 37 °C (39 °C peak) with the fan and **59 °C (71 °C peak) without it, over its 50 °C rating**. The
  X-VSR20A under the box stays at 27 °C either way.
- **What else the thermal FEA found** (round 2):
  - the Ø30 build area is uniform to 0.22 K at 200 °C; the plate thermocouple reads 1.7 K above the substrate top,
    so set the plate loop to ~201.7 °C;
  - warm-up from 20 °C takes 6.5 min to 199 °C at the substrate with the four block heaters (9.5 min with two);
  - **the 0.1 mm plate-to-bore gap does not bind:** at 200 °C the plate runs 2.5–5 K warmer than the bore, closing the
    gap by 1–2 µm; the worst case modelled (laser heat with the heaters off) closes it by 54 µm;
  - the gland O-rings run at 42–77 °C, fine for FKM or nitrile.
- **The plate's heat sets the build time** (round 2, [`control/`](control/README.md) §7 and the thermal FEA): the plate
  passes heat to the block through the 0.1 mm argon gap at 0.67 W/K (FE, substrate top), so without a dwell the
  substrate runs 41–106 K above 200 °C. Holding it within 5 K takes a dwell of most of each layer (10 mm in 2.1–4.2 h);
  running the block 20 K below the plate gives 0.8–1.8 h. The `ftctl` supervisor does either. The FEA confirms the
  lumped dwell model to about 10 % and adds two things: lower the plate's own set point when the block runs cooler, so
  its heater stays off (otherwise the gain is a fifth smaller), and apply the band to the layer average or the plate
  thermocouple, because each layer swings the bare substrate's top by 11–22 K (2–4 K once 15 mm is built). A graphite
  foil under the substrate gains only 16 %, and more cross-flow nothing.
- **Dense layers will push the plate above 200 °C,** as PR 266 found for its modules ([`heat.md`](../heat.md)): the laser
  can bring more heat than the heaters' load, so the controller just switches off. Scan less of the plate per layer,
  add an interlayer dwell, or log the plate temperature as a screening variable.
- **An independent limit** (DwyerOmega CN708, 6 in stock at Digi-Key on 2026-11-25) opens a contactor on the heater
  supply if the plate passes its setpoint, separately from the PID.

### 3.6 Control and software

- **One Windows PC** holds the scan card (an RTC4 PCIe in round 2) and runs the supervisor in Python. Round 2 wrote that
  supervisor, `ftctl`, with simulated and real backends and 54 tests ([`control/`](control/README.md)):
  - the RTC4 or RTC5 DLL through `ctypes`: lists of jumps and marks with laser delays, analog power on the card's laser port;
  - `zaber-motion` for both stages (daisy-chained over RS-232);
  - layer hatching with an open-source slicer such as PySLM, or simple hatches of cubes and tracks;
  - a Raspberry Pi 5 with a relay board for the argon valve and the hopper vibrator, and logging of O₂ and temperatures.
- **The heater PID and limit run on their own,** so a PC crash can't overheat the plate.
- **Backup scan controller:** an XY2-100 driver on a Teensy (OPAL, or DTU's open controller, PR 266 §3.6) if the RTC4
  or its software disappoints.

### 3.7 Safety

- **Class 1 by construction.** The interlocks are one direct-opening Omron D4NS-2CF tongue switch on the lid, one on the
  beam tube, an E-stop and a key switch (round 2: Omron documents the G9SE-201 with direct-opening switches, not coded
  reed switches, and two lid switches in series mask each other's stuck contacts). They run into an Omron G9SE-201
  safety relay, whose outputs open the laser's two hardware interlock loops. Software can only request emission. A
  contact-level model of the chain never emits with a contact open over 1,048,576 transitions
  ([`control/`](control/README.md) §2). An emission lamp sits on the frame.
- **No viewing window at first.** A camera looks through the lid instead. A laser viewing panel (Thorlabs LW1P1/M) can
  be added later. A clear polymer process box, like Heriot-Watt's, would not be a laser enclosure on its own (Edison);
  the stainless box is.
- **Stray-beam sensors.** MIT's high-pressure testbed shut its laser down from thermistors placed near the optics, in
  case a misaligned beam heated them (Griggs et al. 2022, via Edison). FT-1 puts two thermocouples on the beam tube and
  window ring, wired to a temperature switch in the safety chain.
- **Opening after a build.** NIST's AMMT let its door open only once the chamber O₂ was back above 19.5 % (Lane et al.
  2016, via Edison). FT-1 lets air back in slowly through the inlet filter, which also passivates fresh condensate, and
  the lid stays shut until a percent-range O₂ transmitter on the exhaust reads air (round 2: the trace analyzer reads
  only to 10,000 ppm).
- **Service with the box open is guide laser only (2026-12-13).** Every step that fires the laser above the guide
  laser runs in the closed, interlocked box: the calorimetric check, the focus ladders, the field calibration, the
  step responses, the Class 1 check and the cover-slide test ([`day0/safety-equipment.md`](day0/safety-equipment.md)
  §2). `ftctl` has no mode that emits with a guard open. Service needs:
  - a written SOP, and the enclosure behind the strip doors posted with the NOTICE sign while the box is open;
  - Thorlabs LG1 glasses for first light at S2, until the LSO's Class 1 check passes. At 300 W the beam needs
    OD ≥ 5.2, and LG1 has OD 7+, but its EN 207 rating (D LB6) holds the collimated beam only up to 98 W, which is
    why the beam never leaves the box;
  - no barrier, unless the LSO wants one of the two fallbacks (§3.7a).
- **Aluminum powder** (PR 266 §3.7; NFPA 484 is now NFPA 660, 2025: Chapter 7 for the dust hazard analysis,
  Chapter 22 for metals, 22.15 for AM):
  - a Class D extinguisher (McMaster 6435T23);
  - the box and stages bonded to ground;
  - powder loaded in a glovebox;
  - the HEPA element bagged out under argon;
  - a respirator when the lid is opened after a build;
  - a small powder inventory; anyone storing or processing 5 lb or more notifies the local emergency response agency
    and keeps a written emergency plan (NFPA 660 22.10.1.1);
  - a vacuum listed for aluminum dust;
  - fines kept under argon in small, labeled, bonded containers until passivated (PR 266's
    [`powder-spec.md`](../powder-spec.md) §6, [`safety.md`](../safety.md) §7.4).
- **What FT-1's powder is held to** (PR 266's [`powder-spec.md`](../powder-spec.md), 2026-12-09): 20–63 µm, at most
  5 wt% over 63 µm by sieve and 5 vol% under 20 µm by laser diffraction, O ≤ 0.10 %; size, O and H on every atomizer
  run before runs are blended; flow and density on every lot. A lot that fails the fines cap goes to development
  builds. FT-1's builds are development builds, so such a lot is still usable here, but its record says so.
  - FT-1 is the first machine to melt our powder, so its first lots set the specification's provisional numbers. The
    lot record (powder-spec.md §8) starts with FT-1's first lot: weigh every sieve fraction of the first aluminum run,
    which replaces the yield estimate (17 % of a run in the cut, PR 175's interval 8–30 %).
  - The spreading numbers on 20–63 µm are in powder-spec.md §10. Our powder is expected to be coarser than the
    distribution they assume (D10 36–45 µm), and FT-1's hopper and blade run on the same cut, so FT-1's first layers
    are the check.
- **Argon:**
  - a room O₂-deficiency monitor (Macurco OX-6), with a bump-test kit;
  - the exhaust to the building exhaust;
  - each cylinder strapped to the wall twice, as BYU's lab safety program asks (§3.7a).
- **Ask the LSO and EHS on day 0.** BYU's laser-safety pages need a BYU login. BYU's metal-AM lab already runs a Class 4
  machine on aluminum, so its SOPs and dust hazard analysis are the closest template. The questions on the safety
  equipment are in [`day0/safety-equipment.md`](day0/safety-equipment.md) §5.

### 3.7a Safety equipment (#412, 2026-12-12; trimmed 2026-12-13)

Where it is:
- **The kit, the full-power step audit, the fallbacks and the questions for the LSO and EHS:**
  [`day0/safety-equipment.md`](day0/safety-equipment.md).
- **Parts:** [`parts.csv`](parts.csv) S1–S28, with S9a and S9b.
- **Numbers for the eyewear and the fallback barriers:** [`day0/safety_kit.py`](day0/safety_kit.py).
- **Drawings:** [`cad/ft_safety.py`](cad/ft_safety.py), in the CAD and the video's room model. Redrawn on
  2026-12-13 for the trimmed kit: the NOTICE sign at the strip doors, the three pairs of eyewear on a shelf inside,
  and no barrier. [`img/video-room-safety.png`](img/video-room-safety.png) is the video's room model with the same
  kit ([`video/room_still.py`](video/room_still.py)). Videos published before 2026-12-13 were not re-rendered.

| Outside the strip doors | Inside, by the doors |
|---|---|
| ![door](img/cad-safety-door.png) | ![inside](img/cad-safety-inside.png) |

| Need | What | parts.csv | Price |
|---|---|---|---:|
| Class 1 | safety relay and interlock station, tongue switches on the lid and the beam tube, stray-beam thermostats | S1, S5, S6 | $1,500 |
| Eyewear | Thorlabs LG1 (OD 7+, EN 207 D LB6 at 1070 nm; fits over prescription glasses), three pairs, for first light before the Class 1 check | S2 | $500 |
| Signs and labels | the NOTICE sign at the strip doors (Thorlabs LSS10N), posted procedures and authorized-user list, labels on the machine, hot-surface labels and gloves | S10, S11, S24, S25 | under $500 |
| Powder | respirators and P100 filters, flame-resistant coats, gloves, bonding cables, bronze scoop and spatula, spill kit, steel cabinet and cans | S13–S19, S21 | $2,500 |
| Dust vacuum | the room's air-powered explosion-proof vacuum, if its nameplate lists Class II Group E; if not, McMaster 5572N116 | S20 | $0–3,000 |
| Room | Class D extinguisher, room O₂ monitor (CB 154 may have both: asked) | S3, S4 | $1,500–2,000 |
| Argon | wall brackets, a strap per cylinder, twice; O₂ bump-test kit | S22, S23 | $1,000 |
| Lockout, first aid, eyewash | lockout kit and two plug lockouts; ANSI Class B and burn kits; a self-contained eyewash outside the enclosure | S26–S28 | $500 |
| **Safety group** (`out/costs.csv`) | | | **$7,500–11,500** |
| Options for the LSO, at zero quantity | ceiling curtain at the strip doors (S9a, $2,000–3,000); Newport PLSP-02 (S9b, $3,720 list: a purchase order and "5 Weeks"); the lit door sign (S7, S8, $500); an eyewear dispenser (S12) | S7–S9b, S12 | $0 |

**No barrier: every step above the guide laser runs in the closed box.**
- **The audit.** `day0/safety-equipment.md` §2 lists 15 steps that fire the laser above the guide laser, from S1 to
  the first full-power build.
- **What moved.** Three were open-box as written, and each moves into the closed box:
  - S1's "first low-power marks" become S2's, on a burn plate inside the box;
  - an alignment burn, if the guide spot is faint, is made the same way;
  - the emission check on arrival becomes S2's first step, into the dump inside the box.
- **What changed in the procedure.** The interlock drop is timed on the lid and the beam tube with the laser's supply
  on (LASER START) and emission off (EMOFF), not with `ftctl`'s `arm()`, which sends EMON. #412's open-path alignment at 30 W is dropped: nothing in the plan needs it.
- **What service is now.** With the box open, it is guide laser only. The enclosure behind the strip doors is posted
  with the NOTICE sign during service, which is ANSI Z136.1's temporary controlled area for a Class 1 machine with an
  embedded Class 4 laser.
- **What stays.** Nothing that makes the machine Class 1 changes: the enclosure, the two windows (the baffled camera
  port's included), the G9SE-201 chain and the thermostats.

**The eyewear is for first light.** Until the LSO's Class 1 check at full power passes, the people in the powder
enclosure wear LG1 while S2 runs. The three pairs are for two operators and the LSO.

**Lit door sign: optional.** With it fitted (S7, S8), set `Config.door_sign = True`. `ftctl` then won't arm with the
sign dark, and stops a build if it goes dark (fault DOOR_SIGN_DARK; [`control/`](control/README.md) §2.1). Without it,
the supervisor doesn't read SIGN_LIT.

**Ordering.** Every safety line goes on a card now, and nothing in the kit needs a requisition. The schedule allows
2–5 working days for the safety parts (was 3–10), and no milestone moves (`out/summary.md`).

### 3.8 Parts and cost

From [`parts.csv`](parts.csv) (`python fast_track.py`, rerun 2026-12-13 with the trimmed safety kit, and 2026-12-17 with
the building-water loop L10w counted in place of the chiller L10, issue 493), each line rounded to
the nearest $500 on its own (so the groups need not add up to the total; exact sums in [`out/costs.csv`](out/costs.csv)).
Since FT-1T3 (2026-12-09), FT-1 carries the three-bar bed, the X-LSM150B, the Ø100 window, the 600 W heater supply and
the 86 L/min gas line; FT-0 and FT-1V keep the Ø40.

| Group | FT-0 | FT-1 (FT-1T3 bed) | FT-1V |
|---|---:|---:|---:|
| Laser and optics (used; with the cooling loop L10w) | $9,000–12,500 | $9,000–12,500 | $8,500–11,500 |
| Scan control and computing | $2,500–5,000 | $2,500–5,000 | $2,500–5,000 |
| Motion | $0–0 | $6,000–6,500 | $6,000–6,000 |
| Enclosure and chamber | $2,000–2,500 | $2,000–3,000 | $12,000–14,500 |
| Heated plate | $500–1,500 | $1,500–2,000 | $1,000–1,500 |
| Gas and O₂ | $3,500–5,500 | $4,500–7,500 | $3,500–5,500 |
| Safety (the trimmed kit, §3.7a) | $7,500–11,500 | $7,500–11,500 | $7,500–11,500 |
| Stock and shop time ($65/h) | $4,500–9,000 | $9,500–19,000 | $7,500–15,500 |
| Glovebox (if the lab has none free) | $0–2,500 | $0–2,500 | $0–2,500 |
| Monitoring (camera, lights, photodiode, AE, digitizer) | $6,000–7,500 | $7,000–9,000 | $6,500–8,500 |
| Bench and fixturing (#409) | $1,500–2,000 | $1,500–2,000 | $1,500–2,000 |
| **Total** | **$37,500–60,500** | **$51,000–81,000** | **$57,000–85,000** |
| Total without monitoring | $31,000–53,000 | $44,000–72,000 | $50,500–76,500 |
| With the chiller L10 counted instead of the loop (2026-12-13, before issue 493) | $35,000–57,500 | $48,500–78,000 | $54,500–82,000 |
| With #412's full kit (2026-12-12), before #408's and #409's lines | $41,500–68,500 | $55,000–89,000 | $61,500–93,500 |
| Before #412's safety kit (2026-12-12) | $29,000–46,500 | $42,500–67,500 | $49,000–71,500 |
| Round 3 (2026-11-28), before FT-1T3 | $22.7k–39.7k | $30.6k–49.8k | $42.1k–63.5k |

The trim takes $8,500–14,000 off each option before tax: the barrier ring, three pairs of eyewear, the lit sign and
its relay box, and the dispenser. The rerun also picks up lines merged since 2026-12-12: #408's braced cabinet table
(C6b, in scan control) and FT-0's shelf supply (H2c, in the heated plate), and #409's bench and fixturing (B1–B10).

- **Purchase orders.** The Zaber stages need one if both go on one order ($6,029 with the X-LSM150B; FT-1V's
  X-LSM100B pair is $5,896). Buying the piston stage from
  Thorlabs instead (MTS50/M-Z8 + KDC101, $2,179.18, both "Available: Today") keeps the stage orders under $3,500. Its
  44 N vertical rating carries the rod only with one O-ring at about 10 % squeeze (structural FEA). FT-1V adds a PO to
  Ideal Vacuum (~$9.5k). The trimmed safety kit (2026-12-13) needs no PO of its own:
  - **Laservision USA**'s barrier, #412's one safety PO, is out of the kit. The fallback that would need one is
    Newport's PLSP-02 (S9b, $4,000 with tax), if the LSO picks it.
  - **Thorlabs**' own lines now come to about $2,500 (three pairs of eyewear, the NOTICE sign and the photodiode branch),
    under the card limit. With #412's six pairs and the lit sign they were about $3,500 and needed a PO. If the
    monitoring lights (MON2) also come from Thorlabs at their high price, the order goes over again.
  - **McMaster**'s safety lines (the S3 extinguisher, and the S20 vacuum at up to $3,190 if the room's doesn't
    qualify) go with McMaster's other lines, below. Buy S20 on its own card order, as the Pareto does, so that it
    doesn't push a McMaster order over the limit.

  **At the high end McMaster's lines now come to about $5,500–6,500** (stock, the four-post frame,
  fittings, HEPA, extinguisher, and $3,000 for a dust vacuum if the room's doesn't qualify), over the $3,500 PCard limit: they fall naturally into orders days apart (S1's frame and
  stock on day 0, FT-0's gas and safety parts later), or go on BYU's McMaster account if it has one (not checked).
- **BYU's purchasing-card rules** (public page, read in round 3): at most $3,500 a purchase, no split purchases, and
  $10k a month on a card ($20k on a department custodian's card). Two Zaber stages on two charges would be a split
  purchase, so they need a Workday requisition, or the piston stage comes from Thorlabs. `fast_track.py` totals what
  is left for cards: FT-1's card orders come to about $49,500 at the high prices, 4.9 times one card's monthly limit,
  so they go on several cards or over two months. (They rose from $44,500 on 2026-12-13: Thorlabs' lines moved
  from a PO to a card, and #409's bench lines were added.) Public pages don't mention eBay.
- **Prices** are in [`live-reads-2026-11-26.csv`](live-reads-2026-11-26.csv) and round 2's
  [`live-reads-2026-11-27.csv`](live-reads-2026-11-27.csv) (all 14 eBay listings read; the Edwards RV3 pump had sold), and
  round 3's [`live-reads-2026-11-28.csv`](live-reads-2026-11-28.csv) (PicoScope, the Pi HQ camera, the AE chain, the
  normally closed thermostat, SCANLAB's RTC4 package, BYU's card rules).

### 3.9 What has to be made (FT-1)

Round 1 listed about 12 parts. Round 2's fabrication worker split them into the 31 kinds of piece a machinist makes up
to FT-1, made each fabrication-ready, programmed it in FreeCAD CAM and checked every program in a voxel simulation
([`fab/`](fab/)). The parts, all 2.5D, from McMaster stock that arrives in 1–2 days:
1. the deck plate (10 mm 6061, drilled; waterjet or SendCutSend if the mill is busy);
2. the window ring clamp and retaining ring;
3. the well block (80 × 80 × 40 mm, Ø40.00 bore, four heater holes, a thermocouple hole);
4. the heater plate (two heater holes, a thermocouple hole, a rope groove);
5. substrate discs (turned from 1-3/4 in. bar, several);
6. the piston rod and its stage bracket;
7. the rod's O-ring gland plate;
8. the hopper (bent 304 sheet), blade clamp and carriage arm;
9. the scan-head adapter plate and the collimator mount;
10. the beam tube and its flange;
11. the slot nozzle;
12. the stage shield (bent sheet).

**On CAD v2 that is 81–165 shop hours to FT-1** (FT-0: 66–132 h; FT-1V: 114–228 h; FT-1T3's 22 pieces another
44–90 h, 139 at the high allowances, with the well block's bore cut outside by wire EDM; round 2's set on the round-1
model: 59–122 h to FT-1), with PR 266's allowances for CAM, setups and deburring on top of the programs' cycle times
(the low end uses `robot-shop.md`'s smaller allowances). Round 3 ported the set to v2 with the g3 gantry: 47 pieces, 85
setups, 261 FreeCAD operations ([`fab/`](fab/)). Round 1's 25–40
hours left out most of the CAM and setup time. Most of it is CAM and setups, not cutting (about 4 h of programmed
cutting in all). Nothing needs a 4th axis, a long tool, honing or welding. At 5–8 shop hours a working day the shop,
not the parts, sets FT-1's date: first coupons at 4.2–11.0 weeks, or 3.6–7.1 weeks at 12 shop hours a day.

- **Matched to the shop's machine list** ([`shop/`](shop/), issue 455): a route for each of the 79 pieces on the
  ST-25Y, DM-1, VF-4, routers, press brake and printers, checked against each machine's envelope and materials, with
  hours per machine and the assembly order by state.
- **The shop calendar** ([`fab/out/plan.md`](fab/out/plan.md), round 3 on v2) puts each state's pieces against the
  dates the progression needs them (S1's by working day 4, S2's by 5, FT-0's by 9, FT-1's by 11). Two people who both
  program and cut for the first 11 working days meet every date at the expected hours (FT-1's pieces done on day
  10.6): first coupons at 3.5 weeks, 4.6 at the high hours. One person finishes FT-1's pieces on day 20.7, which moves
  FT-0's first tracks to 3.9 weeks and FT-1's first coupons to 5.5 weeks. Round 2's v1 set needed 8 days of two
  people. Sending FT-1's plates out saves little (one person finishes FT-1's pieces on day 20.1 instead of 20.7);
  sending S1's and S2's out would arrive too late (SendCutSend's 5–6 days, PR 266's quotes, not re-read).
- **The programs are written.** Round 2 put the v1 set's expected hours at 61.6 / 83.8 / 97.0 h to FT-0 / FT-1 / FT-1V
  if a programmer reviews and proves them out instead of writing CAM afresh (0.25 h a setup). Round 3's reviewed case
  on v2, built from the CAM review's evidence ([`fab/out/hours.json`](fab/out/hours.json) `reviewed`), gives 86–111 /
  107–137 / 132–173 h with a machinist on the floor, and 105–145 / 129–178 h to FT-0 / FT-1 with a student doing half.
- **The fabrication set follows CAD v2 since round 3** (round 2's estimate of v2 was about 155 expected hours to FT-1,
  [`fab/out/v2/delta.md`](fab/out/v2/delta.md); the port gives 166). The monitoring pieces can wait until after first
  tracks.
- **The programs were reviewed in round 3** ([`fab/review-r3.md`](fab/review-r3.md)), by a separate worker reading the
  posted G-code as a CAM programmer would: six setups the tool library couldn't cut, Adaptive links that a Haas would run as dogleg rapids into the material, an outline that cut its soft jaws, and a 304 cut above the makers' charts. Round 3 fixed them on v2, with two faults the port had added at MK-10c, and re-posted all 85 setups with no errors; [`fab/out/setup-sheets.md`](fab/out/setup-sheets.md) gives each setup's holding, stock, G54 and tools. The review's own hours, applied to v2's pieces: FT-1 107–137 h with a machinist on the floor, 129–178 h if a student does half of it, inside the allowances' 81–249 h. Still open: no Haas post, two walls deeper than their cutters' flutes (MK-15c_C, MK-11b_A), and no piece timed.

### 3.10 Day 0 and the weeks after

- **Day 0:**
  - order the laser chain, the O₂ analyzer and the stages;
  - order the McMaster, Digi-Key, Thorlabs and Edmund items and the box;
  - book an argon cylinder;
  - send the LSO the layout and interlock list, and send EHS the powder plan;
  - **export control** (2026-12-09): FT-1 has a laser (ECCN 2B910.a) and an argon purge (b: an inert gas
    atmosphere); its coaxial photodiode may count under c.3 as a "radiometer", which the office decides; with
    closed-loop software (d) FT-1 would meet 2B910 too. Send PR 266's question 8 in
    [`export-control-closed-loop.md`](../drafts/export-control-closed-loop.md) (and its
    [`closed-loop.md`](../monitoring/closed-loop.md) §6) to BYU's export control office before FT-1's closed-loop
    hardware (parts.csv MON10) is ordered. Nobody has been contacted;
  - check the room's power for the laser: it needs its own 208/240 V, 15 A two-pole circuit (rating label 200–240 V,
    10 A); if there is none, file the Physical Facilities request the same day;
  - book the shop: 81–165 hours to FT-1 on CAD v2 ([`fab/`](fab/)), so two people for the first 11 working days if
    the date matters, and 42–86 more for FT-1T3's pieces, made while FT-1 is commissioned on the Ø40;
  - for FT-1T3 (2026-12-09): the X-LSM150B in place of the X-LSM100B, Edmund #29-606 for the box's window, the
    regulator and flowmeter for 86 L/min (Harris 25GX or Victor SR450D, Dwyer RMC-104), a second argon cylinder and a
    manifold, and a wire-EDM quote for the T3 block's bore (the requests are in [`day0/`](day0/README.md)).
- **Week 1:** the shop starts on S1's parts (the head plate, collimator saddle, deck and target stand), then S2's; the
  laser chain arrives. Check it with the guide laser and the RTC4 as soon as the LSO allows and the circuit is in.
- **Weeks 2–3:** the stages arrive; assemble; purge and heat to 200 °C while logging O₂; commission the interlocks. First
  tracks on bare 6061 plate, then on powder.
  - **The gas lines' assembly order** (#363, [`cad/vendor/gas-vacuum/`](cad/vendor/gas-vacuum/README.md#assembly-order)):
    make up exhaust bulkhead union 1's inside nut on the bench with the right exhaust line, then fit the union from
    inside with the bed out; make up the exhaust tee before the electrical cables are routed past it; FT-1's union 2
    nut takes a 7/8 in. crowfoot on a 3/8 in. drive; make up the RMC-104's inlet bushing and adapter on the bench
    before the meter goes on the panel.
- **Weeks 3–6:** the dose calibration with each lot (#413), dose and spread; single-layer pads; then cubes 5–10 mm
  tall in AlSi10Mg first, then the alloys to screen.
- **After the first coupons (FT-1T3):** the T3 bed in by hand, the 86 L/min line commissioned (the HEPA element's
  drop measured, the passive relief set), then three E8 bars a build: 4.1–6.2 h for their 11 mm with the block
  20 K under the plate, 5.5–11.0 h with both at 200 °C (the thermal FE's dwell).

### 3.10a Measure on arrival (#364)

The parts the CAD could only scale from photos, or whose maker publishes no drawing, are drawn to estimates. Each
FIDELITY.md says what to measure when the part arrives; this is the one list of them, by subsystem. A measurement
lifts the part's grade (usually C to B) once it is redrawn, so the grades in
[`cad/out/grades.md`](cad/out/grades.md) don't count on any of these yet.

- **Laser and optics** ([FIDELITY](cad/vendor/laser-optics/FIDELITY.md)):
  - the collimator on L1's fiber: its diameter, **before MK-22b's bore is cut** to it (drawn Ø27.4 +2.1/−1.8);
  - the beam dump's banjos (L9): the eye, the bolt's head, and the hose's outside over the barb;
  - the laser's chassis (L1, or L1b): its rear plugs and front features, which are scaled from photos.
- **Motion and powder** ([FIDELITY](cad/vendor/motion-powder/FIDELITY.md)): the KT-CP0013 cartridges' leads, with
  calipers: the sleeve's and the braid's diameters and the sleeve's length (they set the 7.0 × 3.5 lead groove).
- **Gas and vacuum** ([FIDELITY](cad/vendor/gas-vacuum/FIDELITY.md)):
  - the Justrite 35306 stand: the panel's height and holes, the bracket's height and depth;
  - the Harris 9103310 header and its 9103308 bracket: the valve's CGA 580 height over the pipe, the bracket's legs
    and holes; the 25GX regulator's body;
  - the header outlet's three Harris parts (9005708 union bushing, 1/2 NPT coupling, 9005700 valve): their lengths.
    Then the 25GX turns 90° onto the valve's side outlet and the 7915A3 hose is laid again;
  - the Alpha Omega PMP-24 sample pump's outline, unless AOI sends a drawing.
- **Electronics** ([FIDELITY](../cad/vendor/electronics/FIDELITY.md)):
  - the Dell tower: the slot plane's depth behind the panel and the system board's face;
  - the used RTC4: its revision, and the D-subs' heights on the bracket;
  - the Zaber PS14S-48V37 supply: the label's model code, the feet and the DC boot.
- **Monitoring** ([FIDELITY](cad/vendor/monitoring/FIDELITY.md)):
  - the PicoScope 4824A: the depth, the bumpers, the frames' depth, the recess, the BNC necks and the grooves;
  - the L-com CA3A-90UB-1M cable: which way "up" is on L-com's orientation sheet, against the scope's port;
  - one Labfacility XE-3450-001 patch thermocouple.

### 3.11 The commissioning ladder

Edison's review recommends milestones of single tracks, then single layers, then small coupons, rather than full-height
specimens or robot-ready operation. Each rung below can start as soon as the one before works:

1. **Bare-plate tracks** on 6061 substrate discs, at room temperature: laser, scanner and interlocks proven together.
2. **Single-track screening on one powder layer** (FT-0 can do this). Bosio et al. (2019, via Edison) spread one 50 µm
   layer on a **40 mm disc**, the size of FT-1's plate. They laid 9 mm tracks at 25 power–speed pairs and classed them
   by continuity and regularity, then took the hatch spacing from the track widths.
3. **The same at 200 °C,** once the heated well is in. Edison ranks a room-temperature start with AlSi10Mg as a way to
   save days, so the heater does not gate rungs 1–2. It stays in FT-1 because the screening needs it.
4. **Multi-layer coupons:** 10 × 10 × 5 mm cubes in AlSi10Mg first (Bosio's validation size gave < 1.5 % porosity in an
   AlSi10Mg-4Cu alloy), then the crack-prone alloys.
   - **Set the dose on the bench first** (#413, [`control/`](control/README.md) §8): with the lot to be used,
     `commission.dose_calibration` weighs parked doses at pulses of 0 to 0.25 s in the overflow cup, sets the pulse
     for 2 layers' worth, and checks that the strokes with no pulse let out under half a layer's worth. A lot that
     runs free needs the backup shutter (parts.csv M3s). Then the 20-stroke dose-and-spread test.
   - **Make them at least 2–5 mm tall (50–125 layers).** Single tracks miss interlayer remelting, heat build-up,
     residual stress and hot cracking. Reviews warn this matters most for crack-prone aluminium (Martucci et al. 2023,
     via Edison). Edison found no agreed minimum height for hot cracking. Heriot-Watt's bed reached a steady melted
     layer after about 10 layers, so the first ~10 layers are not representative.
5. **Three sub-size E8 flat bars a build (FT-1T3),** once the Ø40's coupons are good: the T3 bed in by hand, the
   86 L/min line commissioned and its gas sheet checked over the plate, then 11 mm bars
   ([§FT-1T3](#ft-1t3-2026-12-09-three-tensile-bars-a-build)).

**Pass marks for each step (#489, [`commissioning/`](commissioning/README.md)).** The every-step video's chapter 6
showed 18 commissioning steps with no mark or method. Each now has its procedure, its pass mark, what a failure means,
and its basis (source, model or estimate). `ftctl`'s `commission.py` scores them, with the thresholds in
`commission.Marks`. In short:

- **S1:** the guide-laser field within ±2 % in scale and ±0.5 mm of its fit; the lens axis within 2 mm of (0, −30).
- **S2:**
  - every protective-earth bond ≤ 0.1 Ω;
  - each 75 °C thermostat opens the chain before 80 °C;
  - the calorimeter's zero steady within ±0.03 K, and 100 % delivers ≥ 360 W;
  - the power ladder: 10–100 % in 10 % steps, then 75, 50 and 25 %, each held ≥ max(120 s, 5τ + 60 s);
  - the gate's 10–90 % ≤ 20 µs and the analog input's ≤ 100 µs;
  - the burned grid within ±50 µm after correction;
  - drift over 0.5 mm fails a build.
- **FT-0:**
  - the trace O₂ cell's t90 ≤ 30 s at 0.5–1.0 L/min;
  - the Ø40's cross-flow at 1.75–3.25 m/s 3 mm up, with a 10 min blow test;
  - thermocouples within ASTM E230 at 0 °C and at the local 95.3 °C boil;
  - the cutout proven at a lowered 100 °C setpoint;
  - a cover slide retired at 2 % loss.
- **Rungs 1–4:**
  - one absorptivity fits rung 1's widths (RMS log error ≤ 0.25);
  - six single-layer pads pick the coupons' hatch;
  - the nominal coupons ≥ 98.5 % dense by Archimedes and ≤ 1.5 % porous in section (the variant cubes are scored,
    not judged).
- **Balances:** the dose calibration needs 1 mg, which PR 517's parts.csv row P4 (Ohaus Scout STX223, $784 at
  TEquipment) gives. The coupons' Archimedes density needs 0.1 mg (ASTM B311 for specimens under 10 g): borrow an
  analytical balance with a density kit first. Bought, the pair costs about $4,500 (source: TEquipment and Rice Lake,
  2026-12-17). Both balances are lines in [`bom-full/lines/monitoring-safety.csv`](bom-full/lines/monitoring-safety.csv)
  (P4, P7); P7 is proposed for parts.csv in [`commissioning/parts-row.csv`](commissioning/parts-row.csv).

## 4. What carries over to PR 266's machine

| FT-1 part | In PR 266's machine |
|---|---|
| Used YLR-400-SM, hurrySCAN 25, RTC4, f = 254 mm lens | L1, L5b, C1, L6 (PR 266 drew f = 160 mm for the VLM height; f = 254 mm is its README's first choice) |
| Zaber stages | a bench spreadability rig, or the recoater axis |
| Heater PID, limit controller, SSR, thermocouples | H2 |
| Safety relay, switches, E-stop, key, glasses, extinguisher, room O₂ monitor | S1–S8 |
| Trace O₂ analyzer | G6 |
| The box, well and hopper-blade | PR 266's phase 0 spreadability rig, in the glovebox |

FT-1's results answer PR 266's open questions on real powder: whether a moving hopper feeds our Al powders, the dose
factor, the O₂ a flow purge reaches, what the plate's temperature does under dense scanning, and which collimator
spot works.

## 5. Risks, and how to find out early

| Risk | Check | Fallback |
|---|---|---|
| The used laser is faulty or EOS-locked | interface and hours on arrival; the power check at S2, in the closed box, inside "Free returns" | the YLR-200-SM-EOS backup; the new IPG (12–15 weeks) |
| The RTC4 won't run with this head (the 64-bit DLL exists: round 3) | ask the seller for the card's driver package; guide-laser test in week 1; correXion grid | the RTC5 with SCANLAB's XY2-100 converter (quote), or a Teensy XY2-100 controller (OPAL / DTU) |
| Back reflection damages the used laser | the 30 mm lens offset; bead-blasted plates; `ftctl`'s back-reflection rules (15 mm keep-out, 100 mm/s floor, hatch toward the lens axis, no arming on STA bit 3); 50 W test on a bead-blasted plate watching the status bit; ask IPG about protection and its return limits. Worst left at 400 W, with the V-coated slide: the melt pool, 4.65 W into the core and 18 W into the cladding (up to 23 W if it ripples) ([back reflection §10.9](../analysis/optics/back-reflection/README.md#109-worst-cases-left-400-w-watts)) | tilt the head 1° **the right way** about the bed (a shim, and the head moved back 6 mm; a shim alone gets 3.0 W, not 1.1 W, uncoated), checked with the guide beam (pool 1.3 W / 9.2 W with the V-coated slide, up to 2.4 / 13 W if it ripples; the wrong way returns 12 W, against 188–313 W at 3°; defocuses the T3 plate's edges ±0.4 mm) |
| The shop can't give 8–12 hours a working day | book it on day 0 | send the plates and sheet parts out (fab/'s outsourced split) |
| The scan-head frame rings: on the anchored bench, the first mode that moves the spot on the bed by half the motion or more is at 33.7 Hz as drawn, against the 60 Hz minimum, with modes in the fans' and pump's band ([`fixturing.md`](analysis/out/fea/fixturing.md), #409) | tap-test the built frame on the anchored bench with the head on; an accelerometer on the head with the fans and the pump running | set the fans' speed away from the measured modes and keep the pump and chiller off the bench; for 60 Hz, a welded steel frame on a rigid stand (70 Hz in the FE) |
| LSO or EHS approval takes longer than 3 weeks | ask on day 0 with the Class 1 layout | FT-0's bench work waits; mechanics go on |
| The flow purge stalls above ~500 ppm | O₂ log on the first purge | better gasket; FT-1V's vacuum cube |
| Fine Al powder won't feed from the moving hopper | test the hopper on the bench with the real powder in week 1–2 | a second vertical stage as a supply piston (one more Zaber X-VSR20A) |
| Box air above the stages' 50 °C | thermocouple in the box during the first heat-up | fan, water-cooled deck, lower scan fill |
| No 208–240 V circuit where the machine goes | read the laser's label on day 0 | a Physical Facilities work order, or a portable step-up transformer if the LSO and electricians allow |

## 6. What Edison's review adds

Edison `LITERATURE_HIGH`, task `d0638a93…`, 61k characters, is in
[`../edison/ft-fast-track-review/`](../edison/ft-fast-track-review/) with its references and full trajectory. It
compared nine research LPBF platforms. Heriot-Watt, MIT's high-pressure testbed, NIST AMMT, KU Leuven, the ESRF, SSRL,
Diamond and PETRA III replicators, and DTU's controller are in its table. It ranks ten simplifications by the time they
save against the full design. Every one of them is in FT-1 or its commissioning plan:

| Edison rank | Simplification | Time saved (Edison's estimate) | In FT-1 |
|---:|---|---|---|
| 1 | An in-stock tested laser, scanner and lens, new or used | up to 8–12 weeks | the used YLR-400-SM, hurrySCAN 25, LINOS lens; acceptance checks in §3.2 |
| 2 | A small sealed metal box with flow-through argon instead of the machined vacuum chamber | 2–5 weeks | the stainless box (§3.1, §3.4) |
| 3 | A SCANLAB RTC5 with its DLL, the open controller postponed | 1–4 engineering weeks | the used RTC5; the Teensy controller as the fallback |
| 4 | One small circular bed, 3–10 mm usable height | 1–3 weeks | one Ø40 mm plate, 15 mm builds |
| 5 | A simple small piston with a replaceable seal, no honed bore | 1–3 weeks | the heated well with a rope wiper, anti-rotation (§3.3) |
| 6 | A travelling gravity reservoir with a compliant cord or lip | 1–2 weeks | the moving hopper with a silicone cord |
| 7 | Hand-spread single layers for commissioning | days to 2 weeks | FT-0 |
| 8 | Flow purge and once-through cross-flow | 1–3 weeks | §3.4 |
| 9 | Commission at room temperature, heat later | days to 2 weeks | rungs 1–2 of §3.11 |
| 10 | Milestones of tracks, layers, then 1–5 mm coupons | days to weeks of earlier data | §3.11 |

Edison's summary is that together these "can plausibly reduce the time to first multi-layer AlSi10Mg test coupons from
10–16 weeks to 3–6 weeks", which matches `fast_track.py`. Its cautions are in §5 and §3.3–§3.7: no published
acceptance test of ex-EOS lasers, PTFE near its limit at 200 °C, piston rotation in a reduction kit, and O₂
sensitivity of crack-prone alloys. Its time savings are engineering estimates, not sourced figures.

### 6.1 Edison round 2: seven design risks

A second `LITERATURE_HIGH` task (`61f66d54…`, in [`../edison/ft-round2-review/`](../edison/ft-round2-review/answer.md)
with its references and full trajectory) reviewed seven risks of this design and ranked the five most likely to cost
weeks, each with a check that fits in the first week. Round 2 acted on each:

| Rank | Risk | Edison's first-week check | What round 2 did |
|---:|---|---|---|
| 1 | Back reflection into the used YLR-400-SM (an ex-EOS unit may lack protection) | ask IPG with the serial number; 50 W on a bead-blasted plate off the field center, watching the back-reflection alarm | the 30 mm lens offset that keeps the specular return out of the core ([`process/`](process/README.md)); the supervisor stops on the laser's back-reflection status bit ([`control/`](control/README.md)). Issue 451 added bead-blasted substrates, `ftctl`'s back-reflection rules and a bare beam tube ([back reflection §10.8](../analysis/optics/back-reflection/README.md#108-the-design-search-and-the-ranked-changes)) |
| 2 | The heated piston binding or leaking powder | ten strokes at 200 °C with the drive force logged; bore and plate measured hot | the thermal FEA's hot clearance ([`analysis/out/fea/`](analysis/out/fea/)); the hot piston test in `ftctl/commission.py` |
| 3 | Purge leaks in the NEMA box | 20 L/min, time to < 500 and < 100 ppm; soap-test the seals if > 15 min | the purge CFD (a diffuser and a high vent reach the well-mixed time; [`analysis/out/cfd/`](analysis/out/cfd/)); a sponge gasket (structural FEA) |
| 4 | The gravity hopper dosing fine AlSi10Mg unevenly | 20 dose-and-spread cycles, each weighed and photographed under raking light; CV < 15 % | the 20-cycle dose test in `ftctl/commission.py`; the raking lights and layer camera (MON1–MON3) |
| 5 | Cover-slide fouling | 5 min at full power on Al, then the slide's transmission | the thermal-lens calculation for a sooted slide, and FT-1V's slide hung ~130 mm above the bed ([`process/`](process/README.md)) |

It also found that a 200 °C plate helps AlSi10Mg but did not stop hot cracking in 7075 at 100–200 °C (Velikajne 2026),
which matters for the alloys after AlSi10Mg. On heat, PR 266's own Edison review
([`../edison/followup-laser-heat/`](../edison/followup-laser-heat/answer.md)) had found that a recoat dwell of about
28–30 s kept heat from building up layer to layer (Bugatti and Colosimo 2024), the same order as the dwell `ftctl` needs
here with the block at setpoint.

## 6b. The CAD model and the progression

[`cad/`](cad/README.md) models FT-0, FT-1 and FT-1V in CadQuery as one machine that grows through five states as the
parts arrive: S1 the optics bench with the guide laser, S2 the box closed round the beam with full power into a dump,
then FT-0, FT-1 and FT-1V. Round 2 (CAD v2) redrew the bought parts that decide fit from the makers' STEP files and
drawings, and took the other workers' findings:

- **Vendor geometry** (`cad/ft_vendor.py`, checked against the makers' files): the X-LSM100B recoater (the X-LSQ075B is
  285.85 mm long and fits neither the deck nor the cube), so a **245 mm deck**; the X-VSR20A at 88 × 101 × 73 mm; the
  Thorlabs MTS50/M-Z8 as the PCard variant (`build(..., piston="thorlabs")`); the Saginaw box; the hurrySCAN 20/30
  housing (206.9 × 140 × 180 mm, 5.8 kg) hung by its entrance face; the LINOS lens from its datasheet.
- **Other workers' findings:** the lens axis 30 mm in front of the plate (back reflection) with the window stack and
  beam tube moved to suit; the cover slide 130 mm above the bed in both enclosures; Ø6 × 20 mm heaters and a 24 mm
  heater plate; a beam tube whose centre section is two half-shells, so the lid can open (round 1's tube trapped it); a
  48 mm spreader bar for FT-0 (the 70 mm applicator didn't fit between the nozzle and the collector); the structural
  FEA's **four-post gantry**, then braced in front and with the head's flange plate stiffened after the FEA re-ran it as
  drawn (13 Hz in round 1; 43 / 60 / 67 Hz as first drawn; **50 / 67 / 94 Hz braced**, still under the 60 Hz minimum in
  mode 1; a second support on the head's far face (variant `four_post_braced_front_g3`, the default since round 3)
  gives 62 / 101 / 179 Hz with bonded joints, over the minimum); one D4NS-2CF switch per guard; the rod-gland screws moved
  inside the gland's face seal (the fabrication worker found four leak paths outside it); a potted plug and a rod-end
  block for the heater leads.
- **Monitoring MON1–MON9** is drawn: a Pi HQ layer camera through its own lid port (17.8 µm per pixel across the plate),
  two raking LED lights through wall ports, a coaxial photodiode behind the head's input mirror, an acoustic-emission
  sensor on the rod-end block, thermocouples and the digitizer.
- **Checks:** 0 clashes and 0 parts in the scanned-beam envelope in every state and in the Thorlabs variant; the hopper
  over its full 101.6 mm and the plate over its 20 mm stroke without contact (exact booleans and a python-fcl mesh
  sweep). The box door now opens, but only 24° before the layer camera meets the lens collar (round 2; 25° on the
  merged model, below): tight for hand-spreading
  and plate changes. Gas: FT-0 24.2 L, FT-1 24.0 L, FT-1V 22.6 L.
- **Round 3:** full checks, renders, STEP and progression on g3 (0 clashes and 0 beam hits in every state, 29–108
  parts); the cassette into the cube ([`cad/out/cassette.md`](cad/out/cassette.md)): the deck lies in the bottom face's
  pocket, as big as the face opening, so the opening must be ≥ 245 mm square (247 with 1 mm a side), or 245 + 0.586 r
  with corner radius r; tilting doesn't help, and round 2's edge-on fallback can't lie flat. Rounding MK-01's corners to
  R 30 makes it fit the estimated 250–260 mm opening with corners up to R 25.4. Taking the head off
  ([`cad/out/head-service.md`](cad/out/head-service.md)): MK-09 lifts off with the head once the collimator is out.
- **Round 3, the gantry with real joints:** variants g4b (a low front diagonal and a back one, the frame the joint FEA
  recommends) and g4 (plus a higher front diagonal) are drawn and checked, not the default. g4b is clean in S1, S2, FT-0
  and FT-1 and keeps the lid's front gap; g4's upper diagonal narrows it to 50–70 mm at the plate. In FT-1V both fail:
  the back diagonal runs through the cube, and the front one stops the cube's door at 8° (g4: 2°) and blocks the box
  sliding off its rails, so the front one should be removable.
- **Still open:** the cube's face opening is unpublished (estimated 250–260 mm); the purge diffuser and the vent
  through the door that the CFD recommends are not drawn yet, nor the door's front clamps, the gantry's foot plates
  and second brace-end brackets, or a back brace for FT-1V.
- **FT-1T3 (2026-12-09)** ([`cad/`](cad/README.md#ft-1t3-2026-12-09-three-tensile-bars-a-build-on-ft-1)): FT-1's
  default bed is the 112 × 51 mm three-bar plate in a 136 × 91 × 40 mm well block, on an X-LSM150B (drawn from
  Zaber's STEP, 290 mm) and a 306 mm deck on the box's studs, with the Ø100 window stack; the Ø40 (`bed="d40"`)
  and a new Ø25 sleeve (`bed="d25"`) swap in by hand. Every state and bed checks clean (0 clashes, 0 beam hits,
  recoater and piston sweeps without contact), and a new bed-swap check lifts each plate-and-rod and block out
  along its path: all clear, but the T3 block needs the cover-slide holder off first. The first pass found five
  clashes (studs under the deck, the latch against a Ø140 window ring, the tee against the collector's boss, the
  Ø25 flange against the Ø40's cup, the Ø40's arm against its leads at the X-LSM150B's travel end), all fixed. The
  as-made pass took the fab's changes in. It drew the nozzle and collector in 6061 on 2 mm PEEK base plates with
  the CFD's screen pack and deflector pin, and bored the window flange Ø88 about the tube's center: as first drawn,
  it left a 1 mm light path out of the beam enclosure.

- **Checks after #364's integration** (2026-12-12, model hash `c0b997bfa4a2`,
  [`cad/out/checks.md`](cad/out/checks.md)): 0 clashes and 0 beam hits in all eight builds: S1 (142 parts), S2 (229),
  FT-0 (438), FT-1 with the T3 bed (526), with the Ø40 (519) and Ø25 (521) beds and with the Thorlabs piston (520),
  and FT-1V (548). The gas and vacuum lines (17-22 routes a build) have no failing bend, and no nut, backup or
  hand-turned fitting is blocked: 2-4 nuts a build need a stubby wrench, and FT-1's back-wall union 2 a 7/8 in.
  crowfoot.
  The door swing, the bed swaps, FT-1V's recoater sweep, the apertures and the tables were re-run after the
  integration. The door swings free to 25°, each bed's block comes out only with the cover-slide holder off, FT-1V's
  hopper travel has 0 clashes, and the scan-field limits are unchanged; the head's top reads 4.6 mm higher (532.7 mm
  above the bed in the cube). Every plug has 30 mm to pull it (`cad/out/electrical.md`). FT-1's and the other beds'
  recoater and piston sweeps, and FT-1V's piston sweep, are still the previous full run's
  ([`cad/README.md`](cad/README.md)).

**The progression's schedule** (`cad/out/progression.md`, on `fast_track.py`'s tasks and, since round 3, v2's shop
hours; regenerated 2026-12-12 on the shop hours after #364's integration): FT-0's first tracks at 2.6–7.1 weeks,
FT-1's first coupons at 3.8–10.1 weeks and its first bars (FT-1T3) at 4.2–11.9, FT-1V's coupons at 4.4–11.3 weeks if
the cube is ordered on day 0 (6.4–14.6 if it waits for FT-0's O₂ log); 0.1–0.4 weeks later than before, since the
integration's made parts take more shop hours (S1's 20.9–49.3, was 18.9–44.5). Round 2 had 1.9–5.2, 3.1–8.1 and 3.7–9.3 weeks on
the round-1 set's hours. How the stages are bought no longer moves FT-1, because the shop sets its date. Building FT-0
first does not delay FT-1: its commissioning happens while the shop makes FT-1's parts.

![The five states](img/cad-progression.png)

**Still open after #363's merge** ([`cad/README.md`](cad/README.md#the-merged-model-363-2026-12-10-the-doser-bridge-the-dumps-glands-and-what-is-still-open)):

- **The frame under MK-09's real 9.67 kg** (not the FEA's 7.14): re-run the structural FEA once #362's pivoted
  braces are modeled. Scaling alone gives about 53 Hz against the 60 Hz minimum, an upper bound on the drop.
  **#409 ran it** with FIDELITY.md's current 10.37 kg, on the real base frame and bench
  ([`fixturing.md`](analysis/out/fea/fixturing.md) §3). The first mode that moves the spot on the bed by half the
  motion or more is 42.9 Hz on a rigid base (46.5 at 7.14 kg) and 33.2 Hz on the anchored bench (33.7). The pivoted
  braces are still not modeled.
- **#361's gas findings:** the box at +21.3 mbar while lasing (measure the HEPA's drop first), the gas panel's order
  (re-plumb G-01 between the regulator and the meter) and the bulkheads' nuts (since #363 the right-wall union's
  inside nut is made up on the bench and the back-wall union 2's takes a 7/8 in. crowfoot on a 3/8 in. drive ratchet
  in the model; measure the real one).
- **The Ø40 hopper's shutter** (#355): drawn in #413 as a backup ([`cad/ft_shutter.py`](cad/ft_shutter.py), parts.csv
  M3s, well under $500, not in the first order), since the re-cut 1.5 mm slit doses AlSi10Mg parked without it. 316L
  runs free through the slit in the DEM, so a 316L build on the Ø40 needs it, and how well it doses 316L is not
  simulated.
- **The doser line** (#354, ~$1,000): drawn as FT-1's planned upgrade (`build("FT-1", bed="t3", doser=True)`); buy it
  once a bench day proves the line tube.
- **A two-sided recoat** (#422, [`two-sided-recoat/`](two-sided-recoat/README.md)): not adopted. Spreading on both
  passes would save at most 9 min of a three-bar build and 4 min of a Ø40 build, because the plate's heat sets most
  layers. On the T3 it needs more travel than the X-LSM150B has, unless it doses with a doser line at each end. Decide
  it again with the doser line, where a second line would hide the doser's 5–7 s a layer in the scan. To test at
  commissioning: step the plate before the return. In the DEM, the return at the spread's height drags the fresh
  layer, and stepping first stops that at no cost.
- **A rising dose chamber instead of the hopper** (#422, [`feed-piston/`](feed-piston/README.md)): not adopted. In
  the DEM the two lay the same layer within the spread between runs (dose factor 2, three runs each: packing 0.178
  from a loose chamber and 0.153 from the hopper, and the same solid per mg delivered), because the cord loosens
  either dose to the same heap. On the T3 the chamber has to be 85 mm deep, through the box floor. The Ø40 concept fits, but
  adds a third Zaber stage, a rope seal and an argon bleed for about $4,500–5,500. Its one gain is a dose set by volume
  whatever the lot: revisit it if the bench dose calibration (#413) scatters past the dose factor's margin.
- **The coupled chamber model** (#424, [`analysis/coupled/`](analysis/coupled/README.md), simulated): FT-1 needs its box
  fan (without it, box air reaches ftctl's 45 °C hold), an IR thermometer on the slide (the ring can't see soot), a
  room held to ±2 K, and a blow test for the bed's shear. The 57-job ORC sweep is written, not run.

## 7. Decisions for Sterling

1. FT-0 then FT-1, or straight to FT-1V if below 100 ppm O₂ is required from the start?
2. Is a purge-only O₂ of 100–1000 ppm acceptable for the first coupons? EOS M 290 work on Al uses a 1000 ppm threshold.
3. **Answered (2026-12-09): yes.** Used purchases are allowed on the funds, and the used IPG is FT-1's laser (PR 266's
   [`decisions.md`](../decisions.md) items 2 and 3); read the country on its label before paying (§3.2, check 7). The
   purchase's mechanics (PCard or PO, the return) are in PR 266's
   [`purchasing-used-laser.md`](../drafts/purchasing-used-laser.md), optional. The question was: buy the used laser
   chain now? The laser, the hurrySCAN 25, the LINOS lens and the **RTC4** (not the RTC5) come to
   about $4.1k–5.5k with freight and a collimator if needed; three of the four are returnable, and every route uses
   them, including PR 266's. **L1's listing ended on 2026-12-06** (#348); the backup L1b was still listed on
   2026-12-10. Both are water-cooled, so either needs cooling water: the building loop (L10w, Sterling 2026-12-16), or the
   CW-6000DN chiller if Facilities refuses the tie-in. SCANLAB's RTC4 package has a 64-bit DLL (round 3); ask the seller whether the card's
   driver package comes with it.
4. **Staff the shop.** FT-1's parts are 81–166 shop hours on CAD v2 ([`fab/`](fab/)). Two people who program and cut
   full time for the first 11 working days keep FT-1's first coupons at 3.5 weeks (4.6 at the high hours); one person
   full time gives 5.5 weeks, and 5 shop hours a day up to 11 weeks. Sending the plates and sheet parts out is the
   alternative.
5. **Ask Physical Facilities for the laser's 208/240 V, 15 A two-pole circuit on day 0** if the room has none.
6. **Monitoring from FT-0** (camera, raking lights, coaxial photodiode, digitizer, $4.7k–6.4k) or later? The
   photodiode's dichroic sits in the beam path, so it is cheapest to fit at S1 when the head is first aligned.
7. Who asks BYU's metal-AM lab about a reduced-build-volume insert for its Concept Laser M2?
8. Ø40 mm plate and 15 mm builds: enough for the first coupons?
9. **The gantry with real bolted joints** (round 3, [`struct.md`](analysis/out/fea/struct.md) 4c): the T-slot frame needs
   a low front diagonal, a back diagonal, a second bracket at each brace end and thick foot plates to reach 62 Hz, with
   little margin over the 60 Hz minimum. Build that and tap-test it, or go to a welded or doweled frame?
   **#409 ([`fixturing.md`](analysis/out/fea/fixturing.md) §6):**
   - **The 62 Hz doesn't hold.** It fixed the back posts at the support rail and took the feet as springs. With the
     base frame and the real bench, the frame as drawn (with B10's knee braces) reaches 46.5 Hz on a rigid base and
     33.7 Hz on the anchored bench.
   - **The bench is the limit.** Neither more brackets, welding or doweling the aluminum frame, nor a steel plate in
     the bench top reaches 60 Hz on it (36–57 Hz). A welded steel frame on a rigid stand does (70.1 Hz); that stand
     isn't priced.
   - **Recommended:** build the T-slot frame as drawn on the anchored bench for the first coupons, tap-test it on
     arrival, and set the fans' speed away from its modes. Go to welded steel on a rigid stand only if the test or the
     first tracks show the spot ringing.
10. **Who sends the day-0 requests** in [`day0/`](day0/README.md) (LSO, EHS and the Fire Marshal, Physical Facilities,
    the sellers, Purchasing)? They need a BYU account and a person.
