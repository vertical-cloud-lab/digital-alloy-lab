# FT-1 audit, Dec 26 (3 of 8): laser, optics and melting

Asked in [issue 662](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/662): will the used 400 W fiber
laser, the hurrySCAN 25, the f = 254 mm f-theta lens, the window stack and the beam dump make three dense sub-size
tensile bars, and what in this part of FT-1 could damage the laser or the head, hurt someone or cost a week?

- **Audited:** PR 294's head `499a3a4` (`desktop-lpbf/fast-track/`), with PR 505 `59cf1d8` (written procedures),
  PR 508 `c7437d4` (commissioning), PR 517 `4395741` (fab and shop plan), PR 556 `6b4855a` (the scan controller's
  firmware and field calibration), PR 562 `85ab455` (build modules) and PR 653 `43c39a4` (scan controller) where
  they change this topic, and PR 504 `cf54bf0` for the head plates' and collar's machine programs (F10). The
  other heads the request lists (PRs 498, 500, 506, 510, 511 and 649) were searched for the same subjects and
  change no finding. Every head the request names with a commit was still
  at that commit when last checked (Dec 29, 03:20 UTC).
- **Findings F1 to F11 were written cold,** before I opened the earlier reviews (`shop/rubber-duck-dec18.md`,
  called "the Dec 18 review" below, `assumptions-audit/`, `ablation/` and `study-rev-a1/review/system/`); that
  version is commits `af26180a` and `5e7d202d` on this branch. Section 6 compares with the earlier reviews and lists what I changed here after
  reading them. Design files that already carry an earlier review's outcome (for example
  `shop/jan4-changes/optics.csv`) count as the design.
- **Nothing was measured on hardware.** The laser, head and stage were due the day this was written. Every number
  below is calculated or simulated by the scripts in this folder, read from a file at a named commit, or read from a
  maker's data sheet. Each finding says which.
- **Report only.** No design file, order or other PR was changed.
- **Passes by helpers,** each checked by me before I used it: an independent recount from the inputs only
  (section 7), "the citation check" of every file citation against its commit, a consistency check of this
  report against its own saved outputs, and a re-check of each round of corrections. The last re-checks found
  that two of my own scripts had the box's window stack at the optics note's height, not the CAD's (F7).

Words used below, for a reader new to the design:

- **FT-1** is the fast-track machine; **FT-0** is its first half, without the stages. **S1** and **S2** are the
  design's first two build states: in S1 only the guide laser runs, and S2 is the first with the main laser on,
  into the dump and onto test plates in the closed box. **T3** is the larger bed and build for three sub-size
  tensile bars; **the Ø40** is the 40 mm round plate the first coupons are built on. A **rung** is one step of
  the design's ladder of first tests (rung 1 a bare plate, rung 2 single tracks). **CB 154** is the room.
- **`ftctl`** is the machine's control software (`control/ftctl/`); its **supervisor** checks every layer before
  the scan controller gets it. **Sky writing** means keeping the mirrors moving past the ends of a vector with
  the laser off, so that the laser switches at full speed; this scan path does not have it.
- **The keep-out** is the circle of 15 mm radius around the lens axis, at machine (0, −30), in which `ftctl` refuses any
  mark, because a flat surface there sends the beam back into the fiber.
- **k** is the design's telecentricity number: the scanned beam pivots about a point 254.4/k mm above the bed,
  so a lower k means a wider cone of beam positions at the window.
- **MK-** numbers are the made parts in the CAD and shop lists: MK-02b the window flange, MK-09 the scan head's
  mounting plates, MK-10 the beam tube with its lens collar (MK-10c), MK-18b the anodized calibration plate,
  MK-31 the dump's stand. **NIR II** is Edmund's broadband anti-reflection coating on the window. **A35** is the
  Jan 4 order list's line for the dump's diverging lens.

## 1. Findings

Ratings: **must-fix** could hurt someone, damage the laser or head, or stop the machine working. **Should-fix** would
cost about a week or about $500. The rest is **later**.

| # | Rating | What goes wrong | Smallest fix | Who, by when |
|---|---|---|---|---|
| F1 | **must-fix** | The used head's input turret holds a lens of unknown focal length, between the collimator and the galvo mirrors. The design's notes know it ("check with the guide laser that the beam leaves it collimated, or take the lens out"), but no step that someone will run has the method or a pass mark: PR 505's task says "set to infinity" and lists the method as a gap. A lens that once collimated a bare fiber's cone would focus the IPG collimator's 5 mm beam inside the head | Before anything above the guide laser: look into the turret and take the lens cell out (or measure it). Pass mark with the guide beam: about 5 mm across at the head's exit and still about 5 mm one meter on | Whoever unpacks the head; before S1's alignment, and written into the arrival checks now |
| F2 | **should-fix** | The supervisor's default back-reflection rule cuts each hatch line at the point nearest the lens axis and runs both halves toward it. On the T3 flat bars that puts 6,000 to 14,000 pairs of vector ends, with no overlap and no sky writing, inside each bar's reduced section, the 32 × 6 mm waist that is machined into the blank and holds the 25 mm gauge length ("gauge section" below). As planned there are none | For tensile builds, hatch only at 50° to 60° either side of the bar's axis (30° to 60° for upright bars): the seam then misses every gauge section, with no code change. For coupons, overlap the halves and retune the off delay; section one seam before any tensile build | Commissioning owner before the first pads (PR 508's check 15, where the nominal pad sits on the seam); recipe and `ftctl` owners before the first tensile build (late January). It touches no order |
| F3 | **should-fix** | The first-light focus ladder steps the plate ±1 mm. The beam's Rayleigh range is 3.88 mm, so the spot changes 3 % across the whole ladder: it cannot find the focus. No commissioning check has a focus pass mark or a hot-against-cold focus test | Ladder from −8 to +8 mm in 1 mm steps (or one line on a plate tilted 10°); pass mark ±1 mm; repeat after 5 min of hatching at 255 W | Commissioning (PR 508) owner; before S2 |
| F4 | **should-fix** | The f-theta lens's own heating is not in the fast-track plan. Its glass and CW rating are not published. For crown glass my model gives 0.3 to 1.5 Rayleigh ranges of focus shift while hatching at 255 W, astigmatic and changing within a layer, and 6 to 20 mm for a beam parked at 400 W | Measure it: F3's hot-against-cold ladder at S2. Buy nothing until it is measured. The CAD already lets the head go about 4 mm down and 20 mm up with the beam tube closed | Commissioning owner at S2 |
| F5 | **should-fix** | No S2 power-ladder procedure fits the dump that was bought, and the README's lens layout does not fit the box. PR 508's ladder scans a Ø10 mm circle "on the absorbing cone" of the EKSMA dump. The dump bought is Kentek's TRAP-IT behind a Ø6 mm diverging lens: that circle puts more than 94 % of the power on the lens's rim and holder, and without the lens it is five to nine times Kentek's 150 W/cm². The README parks the beam instead, which the supervisor's 100 mm/s floor refuses, and it draws the dump as a flat target 137 mm or more below the lens. The dump is a cylinder 114 mm long (138 mm with its fittings) that stands on the deck: the beam meets its absorber about 47 mm under the lens at about 930 W/cm², six times Kentek's limit, so the lens on the order list (A35, Ø6 mm, f = −12 mm) is the wrong focal length where the list and the README put it. It meets the limit only from the window's seat, and there it is too narrow. The stand and the lens holder for the Kentek are drawn nowhere, and PR 517's shop plan still makes the EKSMA's stand on Jan 6-7 | Measure the dump when it arrives and lay it out in the box before A35 is ordered (the list lets that line wait to Jan 15). The layout that works at 400 W: a plate in the window's seat with an Ø8 or Ø9 mm lens of −12 mm, concave face up, and elbows under the dump (the list's −13.5 mm alternate is good to about 340 W there). That is for the CAD's lid height; a lower lid needs a shorter lens (−9 mm at the optics note's height), so measure the Wiegmann's lid first. One procedure, written into PR 508: a Ø0.5 mm circle at 100 mm/s or more through the lens (or a dump exposure the supervisor accepts at S2 only), with a burn-paper check of the spot first. Draw the Kentek's stand and lens holder, and leave PR 517's MK-31 unmade | Whoever orders (hold the lens on Jan 4); commissioning owner, by the Dec 30 decision on how S2 runs; CAD and fab owners for the stand and holder, before the shop's first day (Jan 6) |
| F6 | later (cheap) | A 255 W command puts 221 to 237 W on the powder. Until the laser's power table is measured, a command is watts at the laser, and the lens, mirrors, window and slide take 10 to 13 % of it. Once the table is measured (under the lens, with the window and slide out), the window and the uncoated slide still take 7 to 8.5 % | Command each recipe's power divided by the stack's transmission: 0.92 to 0.93 by calculation (uncoated slide 0.934, window 0.98 to 0.994). The dump can confirm it only roughly: with the window in, F5 holds it to 64 W with the lens on the list, where the ratio of two readings is good to ±4 to 7 % at Kentek's low-power flow, and only to ±14 to 23 % at the 3 L/min that the Jan 4 list's flow switch asks for (PR 508's check 4 takes the second reading only when the laser reads low) | Recipe owner; before the first coupons |
| F7 | **should-fix** | The window stack is drawn for the Saginaw box's lid as the CAD has had it since Dec 10; its ring and flange are bought (the order is on hold) and its slide holder is on the Jan 4 list. The design's optics note and the Dec 18 review work out the beam's clearance with the stack 15.7 mm lower, and the box is now the Wiegmann, whose lid height is in no document. The clearance at bar 3's far corners is good or gone within a few millimeters of lid height: at the CAD's height nothing clips; at the optics note's it is under 1 W to 18 W at 400 W (the review's ray trace); with the slide holder's cover as the Jan 4 list has it (26.6 mm) on a lid 10 mm lower than the CAD's it is up to 10 W of 255 W, and at 15 mm lower up to 75 W; with the 10.9 mm cover its programs still make, up to 1.2 W at 15.7 mm lower and up to 8 W at 20 mm lower | Read the Wiegmann's lid height off the box, put it in the CAD and run the cone again before the beam tube is made (the held order for the ring and flange can go as drawn if it is ready first); hold the slide holder's cover (MK-02e, on the Jan 4 list at 26.6 mm; the design's fab note lists it as not resolved) until the lid is read, then make it for that height, keeping the slide at z 130; bring the optics note to the same height; measure k along x and y at S2; leave out the 3 to 5 mm spacer under the head that an older note suggests | CAD owner when the box arrives (due about Dec 30); whoever orders on Jan 4 (hold MK-02e); the shop for the tube; commissioning owner |
| F8 | later | The window's ghosts come to a focus inside the lens (4 to 11 mm above its last surface with the optics note's stack, 30 to 41 mm with the CAD's), over half of bar 1, and stay in one place whenever a beam is parked under the window. With the window's NIR II coat it is 31 to 112 kW/cm² at 255 W; with the uncoated alternate window it is 380 to 600 | Never run above about 100 W with the uncoated alternate (#17-561); park a beam only with the window and slide out, as the README says (F5's small circle spreads the ghost 33 times and may keep them in); look at the lens's protective glass after the first full-power hour | Whoever orders on Jan 4; operator |
| F9 | later | Starting set: I found no reason to change it. My own Eagar-Tsai model reproduces the design's pool (177 µm wide against the design's 176, 83 µm deep, lack-of-fusion sum 0.45). The margin is thin only when F4 and F6 add up on a cold plate | Keep the coupon matrix; add one coupon at 0.9 times power | Recipe owner |
| F10 | **should-fix** | The head tilt is still undecided. The README calls 1° a proposal, the Dec 18 review asked for 1.5° as a planned part, and the CAD has none. Meanwhile the head's mounting plates (MK-09) are on the Jan 4 list as drawn for a level head, and the lens collar (MK-10c) is clamped on the lens and joins a tube that is fixed to the box: the lens's nose moves 5 to 8 mm, and that joint has 0.5 mm of play | Decide before the Jan 4 order. Tilt: slot the MK-09 plates 9 mm before ordering and hold the collar. Level: say so, order as drawn, and state which back-reflection rule the first builds run under | Sterling and the CAD owner; before the Jan 4 order |
| F11 | later | The contour (150 W, 0.8 m/s) is at the lack-of-fusion edge once F6 is counted: 130 to 139 W on the powder is 1,710 to 1,830 W per mm of beam diameter against a published floor of 2,000 for AlSi10Mg. It is machined off the tensile bars, but it can read as open porosity on the Archimedes coupons | Add a 200 W contour to the coupon matrix | Recipe owner; first coupons |
| F12 | later | S1's guide-laser field check reads the field's scale in red light through a lens made for 1,064 nm. The lens is 1.5 to 3.2 % shorter in red, and the red spot lands 0.8 to 2.7 % nearer the lens axis than the infrared one. Color alone uses 40 to 80 % of the ±2 % mark for a crown lens and can use all of it for a flint one, so a good head can fail it, and a gain "corrected" in red is wrong in the infrared | Use the guide beam for axes, sign, the lens axis and a first rough scale; take the scale that counts from the burned grid (check 7), and burn one over the T3 field before a T3 build (PR 556's notes already ask for that one) | Commissioning owner; before S1 |
| F13 | **should-fix** | SCANLAB cools this head's mirrors with air (20 L/min of clean, filtered air) and gives its 1,500 W rating "with air cooling". The design has the requirement in its I/O list, a hose drawn from the head to a free end marked "the air supply", and the tubing on the Jan 4 list. Nothing is at the other end: no source, filter, regulator, flow check or commissioning step, and the README quotes the rating without the condition | Add a filtered, oil-free branch from CB 154's compressed air to the Jan 4 list (coalescing filter, regulator, flowmeter, fitting), and a flow check before S2 | Sterling (Jan 4 list); cooling and commissioning owners before S2 |
| F14 | **must-fix** | The scan controller's field-calibration grid (PR 556, `fieldcal.py` and `calibration.md`) burns 12 of its 113 crosses inside the 15 mm back-reflection keep-out, one of them on the lens axis itself, and its orientation mark 2 to 5 mm from the axis, at 40 W on a flat aluminum plate, loaded straight to the controller with no keep-out check. By the design's own study a smooth surface there returns 40 to 80 % of the power into the fiber's core. PR 508's and PR 505's versions of the same step leave those crosses out, and PR 505 says in a clause not to use PR 556's grid for this reason; but both end in SCANLAB's correXion, which the custom controller cannot use, and the code and its document are unchanged | In `fieldcal.grid_points`, drop every cross whose arms come inside the keep-out (the fit does not need them), move the orientation mark to the side away from the lens axis, and burn the grid through the supervisor's checks. Make PR 508's check 7, PR 505's A11 and PR 556's `calibration.md` one procedure | `ftctl` and commissioning owners; before the grid is burned at S2. It touches no order |
| F15 | later (cheap) | The back-reflection rule turns the hatch toward the lens axis but exempts contours, and every closed contour runs outward somewhere. By the design's own return table, scaled to the contour's 150 W, that is up to 7.4 W into the fiber's core on the flat bars and about 10 W on pads and coupons, against 2.6 W for the turned hatch; a 1° head tilt leaves five sixths of it. The table is a worst case over pool shapes, and my own estimate for a pool as deep as the contour's is far lower | Tensile blanks are machined on every face: build them without a contour. For coupons and pads, split each contour at the two points where it runs neither toward nor away from the lens axis, and run both halves toward the axis; then check contours like hatch | Recipe and `ftctl` owners; before the first pads. It also bears on F10's decision |

Four findings touch the Jan 4 orders or the first machining: F10 (the head's mounting plates are on the list as
drawn for a level head, and the lens collar is shop work from Jan 6), F13 (one small line to add), F7 (the slide holder's cover, on the Jan 4 list at 26.6 mm, and the beam tube, shop work, follow a lid height that the new box may not have: hold the cover and the tube until the lid is read; the window ring and flange order, on hold, can go as drawn) and F5 (the dump's lens on the Jan 4 list, A35, is the wrong focal length where the list puts it and too narrow where it would work, so hold that line; and PR 517's
shop plan would machine the stand of a dump that was not bought, on Jan 6-7, while the stand that is needed is
not drawn). Two notes for whoever orders on Jan 4: the fallback window #29-605 is good enough to order (section 3),
and the uncoated alternate #17-561 is not for full power (F8). Nothing else in this topic touches an order or
machining.

F1 and F14 are the two clearest ways to damage the used laser or head. Both can be closed on paper, and have to
be before first light. Neither is a discovery: the design's notes already say to check the input lens (F1), and
PR 505's alignment procedure already says not to burn PR 556's grid (F14). Both are still open where it counts,
in the step or the code that someone will run. F15 would join them if the design's own table of returned light
is taken at face value; my own estimate is far lower, which is why it is rated later.

## 2. Each finding

### F1. The lens in the used head's input turret (must-fix)

- **Place:** `fast-track/README.md` (499a3a4) lines 695-698, the seller's description: the head comes with "an
  adjustable focusing input lens, a goniometer-adjustable input mirror and a water-cooled entrance aperture".
  `cad/vendor/laser-optics/FIDELITY.md` row "hurrySCAN input stack": a focusing turret (sleeve Ø54, brass focus ring,
  lock ring) with a Ø32 lens cell, between the 45° mirror block and the head's entrance. `process/README.md` §6: "The
  head's adjustable input lens must be set to infinity (collimated) for the LINOS lens, or it moves the focus."
  - The design's notes on PR 294 know about it in three more passages (found by the citation check, after my
    cold pass):
    - `desktop-lpbf/pareto/process/README.md` lines 686-688: "The fast track keeps the hurrySCAN's input stack,
      whose turret holds "an adjustable focusing input lens" (parts.csv L3, with no focal length given), so check
      with the guide laser that the beam leaves it collimated, or take the lens out."
    - `day0/safety-equipment.md` §2: the arrival notes "check the head's input lens with the guide laser".
    - the same §6 of `process/README.md`: "On arrival, run only what needs no beam: the head's status, the
      mirror positions and the input lens's setting."
  - So the check, and the fix below, are already the design's intent. What is missing is a step that someone will
    run: the measure-on-arrival list (`README.md` §3.10a, lines 1279-1306) does not name the lens, nor do PR 508's
    checks (c7437d4), and PR 505's receiving procedure checks only that the input stack is there. The CAD and the BOM inventory keep the
    "hurrySCAN turret's lens cell" in the beam path in every build state (`bom-full/out/inventory.csv`), and
    `bom-full/gaps.md` lists the turret and its lens cell as open, drawn from listing photos.
  - PR 505's alignment procedure (59cf1d8, `procedures/06d-alignment.md`) does list it, as task A3: "The head's
    input lens set to infinity (collimated)", with the guide laser, pass mark "as SCANLAB's manual sets it (gap:
    the method isn't written down; the head came without its manual); A9 confirms it". It treats a wrong setting
    as a moved focus only, and A9 is the ±1 mm focus ladder, which cannot see it (F3).
- **What goes wrong:** FT-1 mounts IPG's own collimator on the mirror block's port, so a collimated 5 mm beam goes
  through whatever is in that turret. What is in it is not known. Two cases:
  - **A single lens that collimated a bare fiber end.** The path from the port to the lens cell is about 104 mm
    (50 mm down to the fold mirror, 54 mm along the input axis), so such a lens has a focal length of roughly 100
    to 160 mm. That is an inference from the geometry, not a measurement. It brings a collimated 5 mm beam to a
    focus 30 to 50 µm across, 100 to 160 mm later: inside the head, near the galvo mirrors. At 10 W that is 1.1
    to 2.8 MW/cm² at the focus (`beam_chain.py`, `turret_lens`), and the laser cannot emit less than 40 W: 4 to
    11 MW/cm². A single lens has no "infinity" setting for a collimated input.
  - **A two-lens focus adjuster or small beam expander.** It does have an afocal setting, but then the ring's
    position sets the divergence, and the beam after it is 5 mm times its magnification, so the 76 µm spot and
    every number built on it change.
  - A weak leftover lens is not harmless either: f = ±5 m moves the focus 13 mm (3.3 Rayleigh ranges), ±1 m moves
    it 62 to 68 mm.
- **Why it is still must-fix,** although the design knows of it: the one written task (A3) asks for a setting
  that a single lens does not have, gives no method, and leans on a test that cannot see the answer. The first
  emission is 40 W at the least, so a wrong guess is found on a mirror or in the f-theta lens.
- **How I know:** calculated two ways (the Gaussian chain in `beam_chain.py`, and thin-lens conjugates by hand: a
  collimated beam through a lens of focal length f_t, d before the f-theta's front principal plane, shifts the
  focus by −F²/(F + f_t − d), with F the f-theta's 254.4 mm and d about 300 mm, my estimate of that path). That an optic is there is from two sources: the seller's words, and the
  reconstruction from the listing's photos. SCANLAB's 08/2003 data sheet says the entrance has "a fine-pitched thread
  for attaching focusing lenses and apertures", so a lens there is an ordinary fitting. What it is, is unknown,
  which is the finding.
- **Smallest fix:** add to the arrival checks, before the collimator goes on: open the turret and note what is in
  it (one element or two, any marking). Take the lens cell out unless it proves to be an afocal pair that is wanted.
  Then, with the guide laser only and the f-theta off, hold a card at the head's exit and one meter below: the spot
  should be about 5 mm (or 7.5 mm) at both. Do not fire above the guide laser until that passes.
- **Who, when:** whoever unpacks the head; before S1's guide-beam alignment.

### F2. The inward-hatch rule puts vector ends inside the gauge sections (should-fix)

- **Place:** `control/ftctl/backref.py::_turn` and `make_inward` (499a3a4; the same on PR 653's head), applied by
  default in `supervisor.py` line 80 (`cfg.backref.direction == "inward"`). The recipe:
  `process/out/build_t3_three_bars_11mm.npz`.
- **What goes wrong:** to keep the melt pool's front wall from facing the lens, each hatch vector is made to run
  toward the lens axis. A vector that passes its nearest point to the axis is cut there, and "both halves then end
  at the foot". So every such hatch line gets two laser-off events at one point in the middle of the part.
  - On the T3 flat bars that seam is a straight line through the lens axis, at right angles to the hatch. With the
    hatch along the bar it crosses the bar at mid-length, across the full gauge width, at right angles to the load.
  - Counted on the committed build file with my own implementation of the rule (`inward_seam.py`):

    | | Seam somewhere in the bar | Seam inside the machined reduced section (32 × 6 mm) | Vector-end pairs inside it | As planned |
    |---|---|---|---:|---:|
    | bar 1 (nearest the lens axis) | 366 of 366 layers | 239 layers (65 %) | 13,811 | 0 |
    | bar 2 | 354 | 149 (41 %) | 8,483 | 0 |
    | bar 3 | 288 | 106 (29 %) | 6,036 | 0 |

    As planned, every hatch end lies in the 3.5 mm of stock that machining removes. Inside the 25 mm gauge
    length itself the seam falls on 197, 118 and 82 layers.

    ![Vector-end pairs per mm² on the three flat bars with the hatch turned inward, summed over 366 layers](img/inward-seam-t3.png)

    Each layer's seam is a straight line through the lens axis, so over the build the ends fill a fan. Bar 1, nearest
    the axis, takes the most (`seam_figure.py`).
  - For three upright blanks on the Ø40 (PR 562's first tensile build, my own placement) the seam crosses each 6 × 6 mm
    gauge cross-section on 11 to 12 % of layers, about 120 of the 1,067 layers in the reduced section.
  - It reaches commissioning first. PR 508's check 15 (c7437d4, `commission.pad_layer`) melts six 5 × 5 mm pads
    hatched along X and turned inward. Pads B and E sit at x = 0, straight in front of the lens axis, so all 50
    hatch vectors in each are cut at mid-pad (`pads_seam.py`). Pad B is the nominal set. Check 15 then sections
    pad B "across the hatch at mid-pad", which is the plane of the seam, and asks for 95 % of its area continuous.
    Depending on how the head settles at a vector's end (the table below), the seam leaves from nothing to 6 % of
    the pad bare, and its end craters lie in the cut either way. The check's rule "If B fails and A passes" would
    then carry the wrong hatch spacing to the coupons. Hatched 22° or more from X, no pad is cut.
  - This scan path has gate delays of the kind SCANLAB's RTC cards use, and no sky writing (PR 653's `firmware-requirements.md` FW-14: 250 µs on,
    500 µs off). I simulated the melt at a vector's end with the mirror lagging the command by the head's 0.5 ms
    tracking error (`seam_melt.py`: a transient Gaussian source on a half-space, conduction only). How this head
    settles when the command stops is not published, so the committed case is run with three servo models that
    all lag 0.5 ms at constant speed (SCANLAB's 08/2003 sheet gives the 25's tracking error as 0.50 ms; its
    06/2002 sheet gives it as under 3 mrad at 5 rad/s, which is under 0.6 ms):

    | Case | Melting stops short of the cut | Unmelted between the two halves | Deepest melt near the end |
    |---|---:|---:|---:|
    | as committed (off delay 0.5 ms), first-order lag, 255 W on the powder | 0.15 mm | 0.30 mm | 100 µm (steady: 80) |
    | as committed, second-order servo (critically damped) | 0.09 mm | 0.18 mm | 96 µm |
    | as committed, pure delay (the ideal servo) | passes it by 0.06 mm | none | 80 µm |
    | first-order, the same at 221 W | 0.16 mm | 0.31 mm | 92 µm (72) |
    | first-order, a 0.7 ms lag (worn galvos), the off delay scaled with it | 0.24 mm | 0.47 mm | 104 µm |
    | first-order, a 0.7 ms lag, delays left as committed | 0.35 mm | 0.70 mm | 96 µm |
    | first-order, off delay 1.0 ms | passes it by 0.02 mm | none | 120 µm |
    | second-order, off delay 1.0 ms | passes it by 0.07 mm | none | 120 µm |
    | first-order, off delay 1.5 ms | passes it by 0.09 mm | none | 132 µm |

    So with the delays as committed, the seam is anything from closed (an ideal servo, for which an off delay
    equal to the lag is exactly right) to a strip of unmelted powder 0.2 to 0.3 mm wide across the gauge in that
    layer (0.5 to 0.7 mm with worn galvos), which the next layer has to melt through at twice the powder depth.
    Which it is on this 2003 head is not known until the delay pattern is burned (PR 505's task A13, which has no
    numeric mark yet). Lengthen the off delay to
    close it and the pool is 1.5 to 1.65 times deeper where the two ends meet. The model's own surface temperature is
    above boiling even in the steady track, so the real pool has a vapor depression and a dwell deepens it; the
    design's own track map puts 255 W at 0.62 m/s in the keyhole corner (`process/README.md` line 599). Either way
    the seam is a row of likely defects, and the rule adds no overlap.
  - It also makes hatching one-directional: jumps go from 222 m to 14,600 m a build, the scan time from 34.2 to
    41.0 s a layer (+20 %), and the vectors from 666,456 to 811,753 (+22 %).
- **How I know:** counted on the build file with my own code (the vector count equals the 811,753 in the repo's own
  `control/custom-control/out/program_limits.csv`); simulated for the gap, with three servo models, none of them
  a measurement of this head. The count of ends does not depend on the model; the gap does. Confirmed a second way from measurements in the literature:
  - AlSi10Mg printed without sky writing had over 0.8 % porosity in the thin slabs where hatch tracks start or
    end, against 0.1 % overall, as round keyhole-collapse pores; at higher speed the same place showed lack of
    fusion instead ([Englert et al. 2022](https://doi.org/10.1016/j.jmatprotec.2021.117331)).
  - In Ti-6Al-4V, 87 % of pores lay within 0.2 mm of the turn points, and switching the laser off at the turn did
    not prevent them; only a power ramp did ([Martin et al. 2019](https://doi.org/10.1038/s41467-019-10009-2)).
- **Smallest fix:** steer the seam with the hatch angle; the rule itself can stay. The seam is the line through
  the lens axis at right angles to the hatch, so the angle alone decides where it crosses a part (`seam_angles.py`).
  - Flat bars: with the hatch 40° to 140° from the bar's axis the seam misses all three reduced sections, and from
    50° to 130° it misses their fillets too. The recipe already keeps hatches within 60° of that axis (its ±30°
    exclusion about the gas flow), so the window that satisfies both is 50° to 60° and 120° to 130°: alternate
    layers at about 55° and 125°. Checked with the rule itself on generated hatches: 180 end pairs a layer inside
    the reduced sections at 0°, 69 at 30°, none at 53° or 127°.
  - Upright bars: 30° to 60° and 120° to 150° keep the seam out of all three 6 × 6 mm gauge sections.
  - The seam then crosses bar 1's grips instead, so the ends still need work for coupons and cubes, where no angle
    avoids it: in `_turn`, run each half about 0.15 mm past the cut, and set the off delay from the measured lag
    (or ramp the power down over the last 0.2 mm, the remedy in Martin 2019). Then section one coupon through a
    seam before any tensile build.
  - Commissioning pads (PR 508's check 15): hatch them 30° or more from X, or move the middle column off x = 0.
  - Keep the rule on. The design's own return study finds 16 to 26 W into the fiber's core with scan directions
    unrestricted (`shop/rubber-duck-dec18.md` §2), so dropping it is not the fix. My cold draft offered that as an
    option; I withdrew it after reading that study.
  - A way to recognize it: on the density cubes the seam crosses a cube on roughly one layer in eight. Pores lying
    along lines that point at the lens axis are this seam, not the parameter set.
  - A second mark of the same cause, at the skin. With the hatch turned, every vector in a part that the seam
    misses ends on the side facing the lens axis, 0.06 mm inside the contour's path (measured on the committed
    builds, `build_file_checks.py`). If this head stops short as the first- or second-order models do, a band 0.08 to 0.14 mm wide is left
    between the hatch ends and the contour's melt on that side (my arithmetic from the table above and the
    contour's 134 µm pool). As committed, with alternating directions, the neighboring vectors' starts cover it.
    Pores in a line just under the skin on the lens-axis side of a coupon point at the delays, not at the
    parameter set.
- **Who, when:** the commissioning owner for the pads, before check 15 (the first melt on powder); the recipe
  owner for the angles and the `ftctl` owner for the ends, before the first tensile build. The list-size effect
  matters to the scan controller now.

### F3. The focus ladder cannot find the focus (should-fix)

- **Place:** `control/ftctl/commission.py::focus_ladder` (499a3a4; unchanged on PRs 508, 556, 562, 649 and 653):
  `dz_mm=(-1.0, -0.5, 0.0, 0.5, 1.0)`. `control/README.md` §5: "one line per plate height from -1 to +1 mm". PR 508's
  checks (c7437d4; 1 to 17 and 12a) have no focus pass mark. PR 505's alignment procedure (59cf1d8) makes this ladder its task
  A9 and leans on it three times: it "confirms" the head's input lens (A3), "finds the real focus" for the head's
  height (A6), and is the re-check after any beam-path service (A16).
- **What goes wrong:** with a 5 mm beam the spot is 76 µm and the Rayleigh range 3.88 mm. Across ±1 mm the spot
  grows 3.3 %, and a burned line's width changes by about 2 µm in 100. The ladder shows five lines that look the
  same wherever the focus is within several millimeters.
  - How far off could it be? LINOS's catalog gives the focal length ±1 % (±2.5 mm here). The used collimator's
    residual divergence moves the focus 26 mm per milliradian (`beam_chain.py`). F4 adds a shift that grows with
    power. F1 can add anything.
  - With a 7.5 mm collimator the Rayleigh range is 1.72 mm and ±1 mm shows a 16 % change: better, but still not a
    range that brackets an unknown error.
- **How I know:** calculated from w(z) = w0·√(1 + (z/z_R)²), and from a threshold model of a burned line's width.
  Confirmed a second way from published tolerances: melt penetration falls off beyond ±0.3 Rayleigh ranges
  ([Reijonen et al. 2024](https://doi.org/10.1016/j.addma.2024.104180), abstract), which is ±1.2 mm here, and 316L
  density held at 99.6 to 99.8 % with the focus up to 0.6 Rayleigh ranges above the bed and dropped to 98.2 % at 1.0
  ([Thiel et al. 2015](https://www.wlt.de/lim/Proceedings2015/Stick/PDF/Contribution257_final.pdf), read off its
  figure). So the focus has to be known to about a millimeter, and a ±1 mm ladder cannot show it.
  - Simulated a third way (`ladder_resolution.py`): each line's width read with a random error, the focus fitted
    by least squares, 400 trials a case, for a mark that follows the beam's width and for one that follows a
    fluence threshold, with the true focus at the middle of the ladder or 3 mm off. The spread of the focus that
    comes out (1 sigma; the search runs over ±12 mm, so 3 mm and more means "anywhere"):

    | Ladder | Widths read to ±3 µm | to ±5 µm | to ±10 µm |
    |---|---:|---:|---:|
    | committed: −1 to +1 mm, 5 lines | ±1.7 to 7.0 mm | ±2.6 to 7.1 mm | ±3.2 to 8.4 mm |
    | −8 to +8 mm in 1 mm steps, 17 lines | ±0.06 to 0.19 mm | ±0.09 to 0.32 mm | ±0.18 to 0.65 mm |
    | −6 to +6 mm in 2 mm steps, 7 lines | ±0.10 to 0.33 mm | ±0.16 to 0.52 mm | ±0.32 to 1.21 mm |

    The committed ladder only works in the best case of all: a mark that follows the beam's width, read to ±3 µm,
    with the focus already inside the ladder (then 95 % of trials land within 0.8 mm; the 1.7 mm spread in that
    cell comes from the few trials that run off to the search limit). The 17-line ladder puts 95 % of trials
    within 0.65 mm when the widths are read to ±5 µm, and within 1.25 mm at ±10 µm: read the widths under a
    microscope, not by eye.
- **Smallest fix:** `dz_mm = range(-8, 9)`, or one line on a plate tilted 10° if the plate cannot rise 8 mm; fit
  width² against z; pass if the fitted focus is within ±1 mm of the powder plane (the spot is then within 3.3 %),
  and move the head otherwise. Run it twice: cold, and straight after five minutes of hatching at 255 W into a
  sacrificial plate. A second ladder at 400 W tells F4's size. Run it with the window and the slide in: the two
  move the focus 1.86 mm, half a Rayleigh range.
  - At S2 each plate height is a shim change with the box open, so 17 heights are 17 open-and-close cycles; the
    tilted plate does it in one. Seven heights 2 mm apart (−6 to +6 mm) still meet the ±1 mm mark, but only if the
    widths are read to ±5 µm or better (the table above). If it is used, it must lean away from the lens axis, with the line running up the
    slope: the design's return study finds that a plate leaning toward the axis, or sideways, sends tens to
    hundreds of watts back (`back-reflection/README.md` §10.3).
  - Moving the head by a known amount is not drawn either. The head plate's top flange sits on the two
    cross-beams' top faces (`cad/ft_model.py` lines 1109-1125), so one way is to set the beams about 5 mm low and
    seat the flange on a 5 mm pack of shims: the head can then go down as well as up in known steps. The frame's
    owner may have a better one.
- **Who, when:** the commissioning owner, before S2.

### F4. The f-theta lens's own thermal lens (should-fix)

- **Place:** `process/out/ft1t3-optics.md` and `process/README.md` (499a3a4) treat thermal lensing in the window and
  the cover slide only. The parent design did flag the lens (`desktop-lpbf/optics.md`: "The f-theta has no CW rating,
  and its own absorption could move the focus", 3.6 to 3.7 Rayleigh ranges for N-BK7-type glass at 500 W parked);
  the fast-track notes dropped it.
- **The maker's documents** (read directly): the data sheet (LINOS 4401-288-000-20, V4 2021.12 and V5 2025.09)
  gives transmission over 96 % and a coating damage threshold of 10 J/cm² for 9 ns pulses at 100 Hz, with no CW
  figure, no glass type and no absorption. Its page 2 says "effects such as thermal focus shift depend on the
  specific system setup and laser parameters. We recommend testing". Excelitas's laser-processing catalog (2025-10)
  lists this part under "F-Theta-Ronar 1064 nm, optical-glass", and says of the other family that "fused-silica
  lenses provide minimized thermal focus shift" and that "the most important strategy for reducing the thermal
  focus shift is to use materials that inherently absorb less energy". So the lens is optical glass, not fused
  silica: the first row of the table below does not apply to it. Its protective glass is 4401-288-005-01
  (Ø113 × 3 mm, coated for 1,064 nm and the visible).
  - The design's return study credits the lens with "absorption ≤ 20 ppm at 1,064 nm"
    (`desktop-lpbf/analysis/optics/back-reflection/README.md` §10.7). In the same catalog that figure is the
    coating on the other family: "Low absorption coating for fused-silica lenses ≤ 20 ppm at 1064 nm". It does
    not describe this lens, whose glass absorbs in its bulk, about 0.1 % per cm for a crown glass.
  - The literature answer behind that section
    (`desktop-lpbf/analysis/optics/back-reflection/edison/sim-damage/answer.md`) was asked about "the
    fused-silica f-theta lens used in the described system", and already says that "The allowable input power,
    absorption, thermal-focus shift, and coating LIDT must be obtained from the lens manufacturer". Nobody has
    asked the maker.
- **What goes wrong:** absorbed power makes each element a weak extra lens. In units of the Rayleigh range the shift
  is C × G, where C = χ·P_abs/(κ·M²·λ) depends only on the glass and the absorbed power, and G only on how the beam
  moves over the element (0.5 for a parked beam). χ is the glass's change of optical path with temperature
  (dn/dT plus the bulge of its faces) and κ its thermal conductivity.
  - G, from my own heat-flow solver (`thermal_lens.py`; it returns 0.499 for a parked beam, the known 0.5): on the
    lens's front element 0.10 to 0.18 averaged over a layer (0.13 and 0.18 for the flat bars at the two hatch
    angles, 0.10 for upright bars, 0.17 for cubes) and up to 0.24 at its peak, along y, because the beam's center moves
    over only about 20 × 3 mm of that element. On the window and slide it is under 0.03.
  - In millimeters, for a 255 W hatch and a 5 mm beam (`thermal_lens_cases.py`; whole-lens absorption put at the
    front element, so the upper end of each family):

    | Glass family (absorbed share) | Hatching, mean over a layer | Hatching, peak | Parked at 400 W |
    |---|---|---|---|
    | fused silica (0.01-0.05 %) | under 0.5 mm | under 0.8 mm | 0.5-2.4 mm |
    | crown, N-BK7 type (0.2-0.5 %) | 0.6-3.8 mm | 1.3-5.9 mm | 6-20 mm |
    | flint or lanthanum type (0.2-0.5 %) | 1.2-11 mm | 2.7-17 mm | 13-58 mm |

  - The shift is astigmatic (larger along y than x by up to 0.8 Rayleigh ranges for crown glass on the flat bars) and
    rises and falls within each layer, so one head-height setting cannot take it all out.
  - A sooted cover slide adds its own: 1 % absorbed gives 1.6 mm, 3 % gives 4.8 mm.
- **What it does to the melt:** one Rayleigh range off, with 221 W on the powder, my model keeps the
  lack-of-fusion sum at 0.52 under the design's calibration. Two off, the pool is a quarter shallower than planned.
  The model holds the absorptivity fixed; a defocused beam also couples less, so the real loss is larger. Crown
  glass at the low end is harmless and at the high end it is not.
- **How I know:** simulated (G) and calculated (C); my parked-beam value at 500 W and 0.3 % is 3.1 to 3.9 Rayleigh
  ranges against the parent design's 3.6 to 3.7. Not measured. The glass type is unknown, which is why this is a
  test and not a purchase. Confirmed a second way from measurements in the literature:
  - single thin lenses under a 5 mm beam shift the focus by D·P/(M²·λ) Rayleigh ranges, with D = 1.5 to 1.9 ×
    10⁻⁶ mm/W for N-BK7 and 0.55 × 10⁻⁶ mm/W for fused silica ([Faas et al. 2018](https://doi.org/10.1364/OE.26.026020)). That
    is 0.33 to 0.41 Rayleigh ranges per N-BK7 element at 255 W parked. My model gives 1.7 × 10⁻⁶ for one such
    element, and the lens has three or four (my inference from the seven back-reflex foci its sheet lists);
  - N-BK7 absorbs 0.12 % per cm at 1,060 nm, 60 times fused silica
    ([Bonhoff et al. 2017](https://www.wlt.de/lim/Proceedings2017/Data/PDF/Contribution31_final.pdf)); SCHOTT's own
    sheet gives 0.999 internal transmittance through 10 mm, about 0.1 % per cm at that table's resolution;
  - a fused-silica beam path in an LPBF machine shifted 0.65 Rayleigh ranges at 400 W with a 12.7 s time constant
    ([Goossens et al. 2018](https://lirias.kuleuven.be/retrieve/523828)), and a commercial machine 0.9 at full power
    (Thiel 2015). A flat bar takes about 11 s to hatch and a layer 34 to 41 s, so the focus drifts within every
    layer;
  - the shift is toward the lens, so the hot focus sits above the bed: the less tolerant side in Thiel's density
    plot.
- **Smallest fix:** F3's hot-against-cold ladder is the measurement. Do not order a second lens before it.
  - Head height: the CAD allows it. The cross-beams clamp anywhere on the posts, and the lens collar is a sleeve on
    the lens body with 30 mm of grip and its floor ring 4 mm under the lens's rim (`cad/ft_model.py` lines
    1559-1564). So with the beam tube closed the head can go up about 20 mm and down about 4 mm. A hot focus above
    the bed asks the head to come down, the short side. If the ladder asks for more than 4 mm, face the tube's
    center section shorter then. Nothing changes before machining.
- **Who, when:** the commissioning owner at S2.

### F5. No S2 power-ladder procedure fits the dump that was bought, and its lens layout does not fit the box (should-fix)

- **Place:** documents that do not agree.
  - PR 508, `commissioning/README.md` §5 and `control/ftctl/commission.py::dump_circle_layer` (c7437d4): "Scan a
    closed Ø10 mm circle at the dump's center, continuously, at 1000 mm/s ... This spreads the heat on the absorbing
    cone ... read in EKSMA's manual".
  - `fast-track/README.md` (499a3a4) lines 722-760: the dump is Kentek's TRAP-IT ABD-2CNP (2 in. target, under
    150 W/cm²) behind Edmund's #21-027 lens (Ø6 mm, 5.4 mm clear aperture), "set it on the guide beam to ±0.5 mm". "Park the beam at
    the field's center: the lens is 6 mm across, so S2 fires no vectors into the dump."
  - PR 505, `procedures/06d-alignment.md` tasks A7 and A8 (59cf1d8): the first emission and the power ladder go
    into "the water-cooled dump (L9) on its stand", the beam circling "PR 508's Ø10 mm circle at (0, 0), 1000 mm/s",
    and its rule 10 is "Never park the beam, on a plate or in the dump". No lens is mentioned.
  - `control/ftctl/config.py` `FIELDS` still sizes S2's field for the EKSMA's Ø66.3 aperture, and the supervisor
    refuses any mark slower than 100 mm/s, which a parked beam is.
  - The stand. PR 517 (4395741, last changed Dec 18) draws the dump stand MK-31 (`fab/parts.py::mk31`,
    `E = M.LO.EKS`: EKSMA's M6 tap and banjo positions, a 28 mm stand) and puts it in the shop's plan for Jan 6-7
    (3.7 h, `shop/order-now.md`, `shop/break-plan.md`). That is the stand for the EKSMA dump, which was not
    bought. PR 294's head does not have MK-31 in the January shop list, and says "The stand and the lens holder
    are redrawn once Kentek's drawing is in hand" (`README.md` lines 770-771). I found no stand for the Kentek and no
    holder for its Ø6 mm lens in `cad/` or `fab/` on any of 16 PR heads, the 14 the request lists and the two earlier-review PRs, 561 and 564 (searched for
    Kentek, TRAP-IT, ABD-2CNP, 21-027 and "lens holder"). The Dec 18 review wanted both drawn by Jan 6 and made
    by Jan 11.
  - The lens is on the Jan 4 list: `shop/out/jan4.csv` (499a3a4), line A35, Edmund #21-027, for "S2 full power
    (S2b)".
- **What goes wrong:**
  - S2 cannot start without the Kentek's stand and the lens holder, and if PR 517 is merged as it is, the shop's
    plan makes the EKSMA's stand in their place.
  - **The README's lens layout does not fit the box.** It treats the dump as a flat 2 in. target "137 mm or more
    below the lens", with the lens at h = 120 mm: a target 17 to 20 mm below the powder plane. The 2 in. is the
    mouth of a cylinder. The drawing that Kentek's distributor Laser Components publishes for the ABD-2C (the
    -2CNP is the same head with "No Post") gives a body Ø69.8 × 114.3 mm, 137.9 mm long with the two water
    fittings on its back. The enclosure's floor is 62.7 mm below the powder plane and the deck 52.7 mm
    (`cad/ft_model.py`, `levels()`), so the lens is 173 mm above the deck, and the dump stands mouth up on that
    deck with its fittings under it.
    - With 28 mm under the dump for elbow fittings (the height of the EKSMA's stand), the mouth is 30 mm under the
      lens. The beam's center meets the tip of the absorber's inner cone about 47 mm under the lens, where the
      beam is 10.5 mm across: about 930 W/cm² at 400 W, six times Kentek's 150. The limit is reached at 64 W.
    - With the slide holder out and the lens at h = 140 mm, the README's other case: 16.5 mm and about
      380 W/cm², 2.5 times the limit, reached at 160 W.
    - With the straight fittings Kentek supplies and 25 mm to bend the tubes, the mouth is 10 mm under the lens.
    - The cone's tip is about 16 mm inside the mouth and the absorber's deepest point about 83 mm: both are
      scaled from the drawing's hidden lines, not dimensioned (a helper scaled them again from the drawing's
      vector paths: 16.5 and 83.2 mm). Counted to the deepest point, the lens at h = 120 is 113 mm above it,
      short of the README's 137. At h = 140 it is 134 mm above it, more than the README's 114: that case fails
      only because the beam meets the inner cone first, so it rests on the -2CNP having the cone that the
      distributor draws (the data sheet's photo shows one).
    - The lens A35 (#21-027, f = −12 mm) is on the order list for h "about 120 mm" (`shop/out/jan4.csv`: "the
      slide holder's lip is at z 125.5, so README's 140 mm collides"). At both heights it is the wrong focal
      length: a 26 mm beam at the cone's tip needs about −4.5 mm with the holder in, or −7.5 mm with it out.
    - These figures hold the beam's peak to Kentek's 150 W/cm², the measure the README uses ("150 W/cm² at the
      center"). Kentek's manual does not say peak or mean. Read as the power over the beam's 1/e² circle, half
      the peak, the two layouts are 3.1 and 1.25 times the limit: over it either way. Kentek's "up to
      500 watts/cm2" with a chiller would cover the holder-out case (380) and not the holder-in one (930).
  - Run as PR 508 writes it with the lens in: at the lens's height the Ø10 mm circle is still 7.2 to 7.8 mm across,
    on a lens with a 5.4 mm clear aperture. Only 1.5 to 5.5 % of the power goes through the lens; the rest lands on its
    rim and holder in a 2.4 mm spot, 18 kW/cm². (My cold draft said "never touches": I had left out the cone's
    convergence, which the Dec 18 review has right.)
  - With the lens out, and the target 100 to 125 mm above the focus where the beam is widest (2.0 to 2.5 mm), the
    circle spreads 400 W over 0.5 to 0.6 cm² of track: 670 to 850 W/cm² averaged over the track's width (1,070 to
    1,350 on its center line) and 17 to 26 kW/cm² as the beam passes, against 150. Lower down the beam is smaller
    and it is worse, and the Kentek's cone would sit lower, 70 to 95 mm above the focus. The Dec 18 review left this
    check "not done"; it settles the choice: without the lens the circling setup is five times (over the track's
    width) to nine times (on its center line) Kentek's
    limit.
  - Parked through the lens onto a flat target 140 mm below it, as the README has it, the design's own figure is
    150 W/cm² at the center (mine 144). If
    the focus sits 10 mm high the spot shrinks to 24 mm and the peak is 175 W/cm²; 20 mm high gives 216. F4 says a
    parked 400 W beam can do that by itself. And the supervisor will not run it.
  - 1 mm off center, the lens's edge takes 1.4 W; 0.5 mm off, 0.1 W.
  - The stand also has to follow the beam's slant. Parked at (0, 0) the beam is 30 mm from the lens axis and leans
    3.9 to 4.1° from the vertical (k 0.575 to 0.60; 5.4° at k 0.80, the value behind the Dec 18 review's −11.3 mm). The
    review puts the lens where the beam crosses h = 120 mm ("y −8.5 to −11.3") and gives no offset for the
    dump: over the 47 to 67 mm from the lens to the cone's tip the beam's center moves 3 to 6 mm farther
    along +y. The lens steers it too: 0.5 mm off the beam, the README's tolerance, turns the beam 2.3°, another
    2 to 3 mm at the tip. Neither loses power at the Ø50.8 mm mouth, where the beam is under 14 mm across.
    (For a flat target 140 mm below the lens, as the README has it, the same two effects would put 6 to 44 W
    outside the target; `dump_circle.py` block 5 keeps that case.)
  - The lens is set on the guide beam, and the guide beam is red. At h = 120 mm the red beam runs 0.1 to 0.4 mm
    nearer the lens axis than the infrared one (F12's trace, `red_scale.py`), up to most of the README's ±0.5 mm. The
    Dec 18 review saw the question ("So the guide laser has to set it, and it is red"); this is its size. The
    burn-paper shot over the lens holder is what settles the centering.
  - The README's centering shot is "5-10 W ... of under 1 s". The laser's floor is 40 W
    (`control/README.md`: "`Laser.setpoint_pct` never goes below its 10 % minimum"; IPG's sheet: "power tunability
    10-100 %"), so that shot is 40 W or a gated average.
- **How I know:** calculated (`dump_circle.py`, with the lens geometry of `beam_chain.py`); the mismatch is read
  from the files. The fit in the box is the dump's length from the distributor's drawing against the CAD's own
  levels (`dump_circle.py` block 6); a second way to the same height is the design's EKSMA, 140 mm tall on a
  28 mm stand "so its top stays under the cover-slide holder". The CAD's roof is the Saginaw box's
  (`levels()`: "the door's inner face"); the Wiegmann's inside depth may differ by a few millimeters, and the
  window, the holder and these heights move with it. The distributor's data sheet lists the -2CNP as
  "2\" Beam Dump, Water-cooled, No Post" with a 2 in. aperture. The slant agrees with the review's own crossing
  (8.5 mm in 120 mm is 4.05°). The limits are confirmed a
  second way in Kentek's own manual (TRAP-IT operation manual, rev. 04/23, read directly): 2.00 in. target,
  "1000 watts", "150 watts/cm2", and "we recommend users expand the beam size with a negative lens to lower the
  power density level". The same page says the rating "can increase up to 500 watts/cm2" with an external chiller
  "based on settings", so the target likely has real margin above 150; the design should not count on it without
  Kentek's settings.
- **Smallest fix:** one procedure, written into PR 508, PR 505's A7 and A8, and `commission.py`.
  - Through the lens, either a Ø0.5 mm circle at 100 mm/s or more (0.02 W outside the lens's clear aperture, 0.3 W
    with the lens 0.5 mm off center; above the speed floor), or a parked dump exposure that the supervisor allows
    at S2 only.
  - The circle is the better of the two, because of the window. PR 508's ladder runs with the window and slide in,
    and a beam held still under the window holds its ghost in one place inside the lens (F8: 49 to 175 kW/cm² at
    400 W). Under the Ø0.5 mm circle the ghost circles too, and its time average is about 30 times less (33 for
    the circle as commanded, 28 as the old galvos would trace it at 300 mm/s): 1.5 to 5.3 kW/cm², about what the
    main beam itself puts on the lens (4.1 kW/cm², `field_ghosts.py`). The temperature rise in each pass falls
    by less: a spot that small settles in 0.4 to 0.7 ms, and at 100 mm/s the beam dwells on it 0.8 ms, so run
    the circle at about 300 mm/s. On those numbers the window and slide can stay in with the circle. The
    README's rule, window and slide out, stays the safe choice, and a parked exposure needs it.
  - Measure the dump when it arrives (it was due Dec 28 to 31) and lay it out in the box before the lens A35 is
    ordered. The order list lets that line wait ("can wait: approve by Fri Jan 15 and it is still in time"), so
    hold it on Jan 4. Kentek's own drawing of the -2CNP is still the document to read; the Dec 18 review
    already said "Read Kentek's drawing first".
  - Choose the lens and its height together. There are three places for it: under the slide holder (h = 120 mm,
    where the order list puts it), in the holder's place with the holder out (h = 140 mm, the README's other
    case), or on a plate in the window's seat with the window out as well. The seat is at z 167.7 in the CAD
    (`cad/out/checks.md`, "window ring ledge"). Edmund lists two families of small plano-concave lenses coated
    for 1,064 nm: the fused-silica V-coat one that #21-027 is from, and YAG-BBAR on glass. With elbows under the
    dump, the peak at the cone's tip at 400 W, in multiples of Kentek's limit (halve each for the other reading
    of the limit), and the power on the lens's own rim in the seat (centered, and 0.5 mm off):

    | Lens | h = 120 | h = 140 | Window's seat, 167.7 | On its rim in the seat |
    |---|---|---|---|---|
    | #21-027, Ø6 × −12 mm, fused silica (A35, on the list) | 6.2 | 2.5 | **0.94** | 1.9 W, 4.0 W |
    | Thorlabs LC4291-1064, Ø8 × −12 mm, as the list's alternate row gives it (I did not read its listing) | 6.2 | 2.5 | **0.94** | 0.03 W, 0.1 W |
    | #21-307, Ø9 × −12 mm, N-SF11 | 6.4 | 2.6 | **0.98** | none |
    | #21-029, Ø9 × −13.5 mm, fused silica (the list's alternate) | 7.6 | 3.1 | 1.2 | none |
    | #21-026, Ø6 × −9 mm, fused silica | 3.7 | 1.5 | **0.54** | 1.9 W, 4.0 W |
    | #21-301, Ø6 × −6 mm, N-SF11 | 1.9 | **0.71** | 0.26 | 1.9 W, 4.0 W |

    So −12 mm is the right focal length from one place only, the window's seat, which neither the README nor
    the order list uses, and there the beam is 3.3 mm across: too wide for an Ø6 mm lens. The README already
    runs the power steps with the window and slide out, so the seat is free. On the CAD's lid, a plate in it with an
    Ø8 or Ø9 mm lens of −12 mm is the layout that works at 400 W (the −13.5 mm alternate is good to about 340 W). From h = 140 mm only #21-301 does, and from under
    the slide holder nothing in either family does.
    - The seat's height is the lid's, and the right focal length follows it. The CAD has the seat for the Saginaw
      box, 15.7 mm higher since Dec 10 than the design's optics note still has it (F7), and the Wiegmann's lid
      is not in the repo. Each millimeter the seat comes down costs about 4 %. At the optics note's 152 mm the
      lens on the list is 1.6 times the limit, and a −9 mm lens meets it (#21-026 at 0.93, or #21-306, Ø9 mm,
      at 0.96). At 142 mm only the −6 mm one does (0.66). With Kentek's straight fittings in place of elbows
      the lens on the list is 1.4 times at the CAD's height.
    - In the seat the lens's flat face is where the window's faces were, so its reflection (at most 0.25 %, 1 W)
      would come to a focus inside the f-theta, as the window's does (F8). Mount the lens concave face up: that
      face's reflection passes through a focus 3 mm above it, in air, and spreads.
    - N-SF11 absorbs more than fused silica, but little: SCHOTT's sheet gives 0.999 through 10 mm at 1,060 nm, so
      a lens 1.5 mm thick takes about 0.06 W of 400 W, under 10 K from its center to its edge by my estimate.
      Neither coating has a published limit for continuous light (Edmund gives pulsed ones only).
    - Edmund's lists showed stock for #21-027, #21-029 and #21-307 when I read them (Dec 29), and no stock count
      for #21-026 or #21-301.
    - Until the layout is settled, #21-027 holds the dump to 64 W (h = 120) or 160 W (h = 140) at Kentek's limit.
  - Put elbows on the dump's 1/4 in. BSPP ports in place of the straight fittings, and keep the stand under it as
    low as they allow: every millimeter under the dump comes off the beam's drop.
  - Set the dump on the beam, not under the lens: 3 to 7 mm toward +y at the cone's tip (the more, the higher
    the lens sits), with a few millimeters of travel, checked with the guide beam.
  - Before each ladder, a gated shot at the 40 W floor onto burn paper over the dump's mouth: the mark should be
    centered in the mouth, and of the size the layout predicts.
  - Reset S2's field in `config.py` to the lens.
  - Draw the Kentek's stand and the lens holder (with the ±0.5 mm centering that the README asks for), and do not
    machine PR 517's MK-31. The dump's front face has tapped holes for accessories (4-40 on a 57.1 mm circle, by
    the same drawing), which could carry the lens holder. A holder that sits level needs none of the README's 2
    to 3° lens tilt: the beam already meets it 3.9 to 4.1° off square. A tilt toward the lens axis would undo
    that.
- **Who, when:** the commissioning owner for the procedure; whoever orders for the lens A35 (hold it on Jan 4;
  the list's own date for it is Jan 15); the CAD and fab owners for the stand and holder, before the shop's
  first day (Jan 6). `shop/jan4-changes/optics.csv` says the S2 method is picked by Dec 30.

### F6. Power on the powder is 7 to 13 % under the command (later, cheap)

- **Place:** `control/ftctl/config.py` `Laser.calibration` (499a3a4): "Setpoint % -> output W, measured with the
  calorimetric check on arrival; linear until then". `fast-track/README.md` §3.2: the power steps run "with the
  window and the cover slide out". `shop/out/jan4.csv`: the cover slides on the Jan 4 list are uncoated (Esco
  P140040). `process/README.md`: the 255 W starting set.
- **Numbers** (`beam_chain.py`, power budget): lens 0.96 to 0.985, three mirrors 0.995 each, window 0.980 to 0.994
  (1.0 % a face at the coat's limit, 0.28 % in Edmund's typical file), uncoated slide 0.934.
  - Before the table is measured, a 255 W command is 255 W at the laser: 221 to 230 W on the powder (346 to 360 W
    of 400 W).
  - After it is measured at the dump, under the lens, a 255 W command is 255 W there, and the window and slide
    leave 233 to 237 W. The dump itself reads 0.5 to 4 % low (the Dec 18 review's estimate), which pushes the true
    figure up by as much.
  - V-coated slides would give back 6 % in either case.
- **Effect:** at 221 W my model's pool is 163 × 75 µm (lack-of-fusion sum 0.54): still inside the window. It matters
  when results are compared with published sets, and to F9 and F11.
- **Fix:** put the stack's transmission in the laser's calibration, so that a recipe's watts mean watts on the
  powder.
  - The cheap way is arithmetic: 0.92 to 0.93 for the window and slide (the uncoated slide's 0.934 is set by
    fused silica's index, and the window takes another 0.6 to 2 %).
  - The dump can confirm it only roughly: the ratio of two readings, with the window and slide in and with them
    out, is good to about ±3 to 7 %, against a loss of 7 to 8.5 %. What counts is the water's temperature rise,
    not the power. It is 1.3 K at 400 W and the loop's 4.5 L/min, and 1.5 K at 100 W with the flow turned down to
    Kentek's 0.94 L/min for 1 to 200 W; at 100 W and 4.5 L/min it is 0.3 K, and nothing is resolved. The probes
    are good to 0.03 K by PR 508's model ("5 % is 3σ of the calorimeter at 300 W", at 2 L/min) or 0.05 K by the
    README. So the flow has to come down with the power. Even then the reading with the window and slide in
    needs the dump's lens under the slide holder, where F5 holds the dump to 64 W with the lens on the list:
    1.0 K at 0.94 L/min, a ratio good to ±4 to 7 %. That barely resolves the loss. Use the arithmetic, and let
    F9's coupon at 0.9 times power show whether it matters.
  - The Jan 4 list has since given the dump its own tap-water line (2.84 L/min, where 400 W is a 2.0 K rise by
    the list and by my formula), with a flow switch set at about 3 L/min on an input that "ftctl's S2 mode
    requires" (`shop/out/jan4.csv`, 499a3a4: the tap-water kit and row L11). Turning the flow down to 0.94 L/min
    opens that switch, and at 3 L/min 64 W is a 0.3 K rise: a ratio good only to ±14 to 23 %
    (`dump_circle.py`). On that line the reading with the window and slide in resolves nothing.
  - PR 508's check 4 takes the reading without the window and slide only "if it fails" (under 360 W at 100 %);
    its check 13 compares a used slide with a new one, which is a different number.

### F7. The window stack is drawn for a lid height that the optics note, the CAD and the new box do not share (should-fix)

- **Place:** `process/out/ft1t3-optics.md` §2 (499a3a4), which already notes that the two galvos have different k;
  `cad/out/checks.md` and `cad/ft_model.py` (`levels()`); `shop/order-now.md` (499a3a4): the window ring MK-02a
  and flange MK-02b are in an outside order "on hold since Dec 20", and the slide holder's parts MK-02c, MK-02d
  and MK-02e ("26.6 tall") were planned for Dec 17-18 but not bought then (they are not in
  `budget-35k/bought.csv`). They are on the Jan 4 list (`shop/out/jan4.csv`, 499a3a4): MK-02d at priority 1,
  MK-02c and MK-02e at priority 3, to "buy as drawn (the default)", and the cover's row adds "can wait: approve
  by Thu Jan 7 and it is still in time". `fab/README.md` (499a3a4) says "MK-02e and MK-02j are not resolved":
  the covers "are 26.6 and 26.7 tall, more than their 1/2 in. plate", and "Their programs and hours are still
  for the 10.9 and 11.0 mm covers."
- **Check of k:** a two-group thin-lens model pinned to the data sheet (effective focal length 254.4, back focal length 299.1, flange
  focal length 344.8) and the head's mirror positions gives k = 0.575 to 0.597 for the Y mirror and 0.457 to 0.480
  for the X mirror (`field_ghosts.py`). So 0.58 to 0.60, the low end of the design's range, is the value to design
  to, not the CAD's 0.645. The Dec 18 review reached 0.60 (0.56 to 0.83 possible) by a different route, scaling
  from the lens's 980 nm twin.
- **Which stack.** The design's optics note (`process/out/ft1t3-optics.md`, Dec 13) and the Dec 18 review's cone
  check (`shop/duck/window_cone.py`) have the window at z 152.0 to 157.0 and MK-02b's flange at 157.5 to 163.5.
  The CAD at the same commit has everything on the lid 15.7 mm higher (`cad/out/checks.md`: window ledge 167.7,
  flange 173.2 to 179.2; `cad/README.md`: "The box's lid is 15.7 mm higher", since Dec 10). My cold pass took
  the optics note's heights, and so did this finding until a helper's re-check caught it.
- **In watts,** worst point over the three blanks (`field_ghosts.py`, my paraxial model, at 255 W):

  | k along y / along x | The optics note's stack | The CAD's stack | The Dec 18 review's ray trace (the optics note's stack, at 400 W) |
  |---|---:|---:|---:|
  | 0.60 / 0.48 | under 0.01 W | none | 0.7 W (the envelope at twice the beam's 1/e² radius is 0.84 mm past the bore) |
  | 0.58 / 0.46 | 0.4 W | under 0.01 W | 18 W (1.78 mm past) |
  | 0.575 / 0.457 | 1.2 W | 0.01 W | |
  | 0.55 / 0.43 | 37 W | 2.2 W | |

  - At the optics note's height the worst point is always a far corner of bar 3 at MK-02b's Ø88 bore, 1.5 beam
    radii from its edge. At the CAD's height the flange clears, and the tightest opening for those corners is the
    slide holder's Ø92 lip at z 125.5, 2.1 beam radii from its edge. The CAD's own table agrees: 7.75 mm of
    margin at the flange's lower face and 4.5 mm at the holder's lip. The review's table has the holder's lip,
    which did not move, at −0.40 mm at k 0.58 and +0.33 mm at 0.60: about 0.2 W at 400 W at the worst.
  - The review's trace follows both mirror pivots and the glass; mine treats the two axes separately and leaves the
    glass out. Its edge sits about 1 mm further out than mine at the same k, which is 0.02 in k. On the optics
    note's stack both say the same thing: a cliff between k 0.58 and 0.62, at the value the data sheet points
    to. On the CAD's stack the cliff is below k 0.55.
  - So the review's actions 4 and 5 (measure k, and trim the blanks to x ±50 below k 0.62) answer a clip that, on
    the CAD's stack, shrinks to a graze at the holder's lip. Which stack is right depends on the lid, and the lid is now the Wiegmann's, which
    is not in the repo.
  - How much the lid matters (`field_ghosts.py`, my model, 255 W, over the data sheet's k range). With the lid at
    the optics note's height the far corners of bar 3 lose 0.01 to 1.2 W; 5 mm higher, under 0.1 W; 5 mm lower,
    0.2 to 11 W; 10 mm lower, 4 to 57 W. The margin is good or gone within 5 mm of lid height, and the two
    heights in the repo are 15.7 mm apart.
  - The Wiegmann's lid height is in no document I found: its maker's sheet gives only the nominal 16 × 12 × 8 in.
    The Saginaw's lid stands 25 mm above its 8 in. body because of a formed collar and a poured gasket bead
    (`cad/vendor/enclosure-frame/ef_saginaw.py`). A box without such a collar would put the window stack at
    or below the optics note's height, not at the CAD's.
  - The stack hangs from the lid, so the slide holder's cover decides what a lower lid does. With the cover as
    the Jan 4 list has it (26.6 mm, for the CAD's lid), the slide and the holder's Ø92 lip come down with
    a lower lid, into a wider part of the scanned cone. With the lid 5 mm lower than the CAD's the far corners of
    bar 3 lose under 1 W of 255 W at that lip; 10 mm lower, 0.2 to 10 W; 15 mm lower, 7 to 75 W; 20 mm lower,
    73 to 200 W (`field_ghosts.py`, the output named "as ordered").
  - With the 10.9 mm cover that its programs still make, the lip and the slide sit 15.7 mm higher on the same
    lid, and the flange's bore is the limit: under 0.1 W down to a lid 10 mm lower than the CAD's, 0.01 to 1.2 W
    at 15.7 mm lower (this is the optics note's stack), 0.1 to 8 W at 20 mm lower and 3 to 47 W at 25 mm lower
    (`field_ghosts.py`, "short cover"). A cover matched to the measured lid, with the lip kept at z 125.5, has
    the same limit.
  - The short cover on a lid as high as the CAD's has a cost of its own. The slide is then at z 145.7, and the
    ghosts of the uncoated slide's two faces focus 6 to 8 mm under the lens's last surface, not 38 to 39 mm:
    77 to 104 kW/cm² on that surface at 255 W, against 4 as drawn (`field_ghosts.py`, my estimate, 3.4 % a
    face). A slide 19 mm higher than drawn would put the focus on the surface (350 to 380 kW/cm²). So match the
    cover to the lid and keep the slide at z 130.
  - Bars 1 and 2 clip nothing on either stack. What is clipped lands on a bore inside the closed stack, at the
    grip ends of bar 3; it is a loss of power there, not a hazard.
- **One more input to k.** `process/README.md` §5 item 4 (lines 737-738) still lists "Possibly a 3–5 mm spacer
  under the head (lens ghost, §1.5)", to move the lens's own ghost foci off the mirrors (its review note R3.1 says CAD v2's
  estimate "already amounts to" that spacer). Both predate the mirror heights read from SCANLAB's drawing
  (`process/optics_v2.py`, issue 364: the Y mirror 18.6 mm before the lens's first surface, the X mirror 48.5 mm).
  - With those heights the nearest ghosts are 1.0 mm from the Y mirror (the one LINOS lists at 19.6 mm) and 4.1 mm
    from the X mirror (52.6 mm). By the design's own scaling that is about 1.9 kW/cm² per watt of ghost on the Y
    mirror, and a ghost is 0.6 to 1.3 W at 255 W (0.25 to 0.5 % a surface): no more than the main beam's own
    2.6 kW/cm² there.
  - A 3 to 5 mm spacer would now put the 52.6 mm ghost on the X mirror and lower k by 0.012 to 0.020, toward the
    cliff above. So leave the spacer out.
- **How I know:** the heights are read from the files at 499a3a4; the clip is calculated (`field_ghosts.py`). A
  helper recomputed the edge distances at bar 3's far corner its own way (2.28 mm at the flange at z 157.5,
  4.58 mm at 173.2, 2.60 mm at the holder's lip) and they match mine; a second helper, given only the formula
  and the heights, recounted both lid sweeps (the holder's lip on a lid 5 to 20 mm lower, the flange at z 157.5,
  152.5 and 147.5) and got the same watts, and it found the fab note on MK-02e; the Dec 18 review's ray trace gives the
  same picture on the optics note's stack; and the CAD's own table gives its margins at the CAD's height. The
  Wiegmann's lid height is not known: that part is suspected, and one measurement settles it.
- **Fix:** read the Wiegmann's lid height off the box when it arrives (the door's inner face above the inside
  floor; the Saginaw's is 226.5 mm in the CAD), put it in the CAD, and run the cone again at that height.
  - Two pieces follow the lid millimeter for millimeter and should not be ordered or cut before that: the slide
    holder's cover MK-02e and the beam tube MK-10a (BYU shop work). Hold MK-02e on the Jan 4 list until then
    (its row lets it wait to Jan 7, and the fab note already has it open). Its height is 26.6 mm for the CAD's
    226.5 mm and 1 mm less for each millimeter the Wiegmann's door face is lower, so that the slide stays at
    z 130 and the lip at z 125.5.
  - The base MK-02d and the clamp ring MK-02c are the same at any lid height (the list ties MK-02d and MK-02e
    to the tilt decision as well, F10).
  - The held order for MK-02a and MK-02b can go as drawn if it is ready before the box is. The ring does not
    depend on the lid, and the flange's Ø88 bore starts to clip only on a lid about 10 mm or more below the
    CAD's, where the Dec 18 review's answer (trim the blanks to x ±50 below k 0.62) still applies. If the box
    is in hand first, run the cone before releasing it.
  - Bring the optics note and `window_cone.py` to the same height. Measure k along both axes at S2 all the
    same: PR 505's task A12 measures it with crosses along y only; add two along x (for example at (±40, 0)),
    because the X mirror's k is the lower one and sets the clip at the bars' ends. My cold draft suggested
    re-boring MK-02b to Ø90; the review is right that this alone does not help, because the beam tube is Ø88
    on the same center.
- **Who, when:** the CAD owner, the day the box arrives (due about Dec 30); whoever orders on Jan 4 (hold
  MK-02e); the shop for the tube, not before the lid is read; the commissioning owner for k at S2.
- **The other side of the plate has no room either.** Bar 1's contour is 16.1 mm from the lens axis (measured on
  the build file, `build_file_checks.py`), 1.1 mm outside the 15 mm keep-out, and S1 passes the lens axis anywhere within ±2 mm of
  (0, −30) (PR 508, check 1). If the axis turns out more than 1.1 mm toward +y, the supervisor refuses the T3
  build once the measured axis is entered, and moving the bars toward +y moves bar 3 toward the openings' edges
  (the flange's bore on the optics note's stack, the holder's lip on the CAD's). Re-lay the T3 plate after k,
  the axis and the lid's height are measured, not before.

### F8. A ghost focus inside the lens (later)

- **Check:** paraxial ghost foci (`field_ghosts.py`). With the window where the design's optics note has it
  (152.0 to 157.0), its faces' ghosts focus at 305.2 and 312.1 mm above the powder plane and the slide's at 261.9
  and 263.2. These match the note's 305.3, 312.2 and "z ≈ 262". The lens's last optical surface is at 301.0, so
  those ghosts focus 4 and 11 mm inside the lens. With the window where the CAD has it (167.7 to 172.7, see F7)
  they focus 30 to 41 mm inside, about halfway up the lens's 62 mm of glass and air; whether that point is in
  glass I can't tell without the lens's layout. Either way the focus is almost straight above the spot being
  scanned, and for 50 % of bar 1 (and 4 % of bar 2) that point is inside a Ø70 exit aperture.
- **The slide's own ghosts** focus 38 to 39 mm under the lens's last surface and put about 4 kW/cm² on it at
  255 W with the uncoated slide. That holds while the slide stays at z 130; F7 has what a higher slide does.
- **Size:** 44 kW/cm² per watt of ghost. NIR II at its 1 % limit, 255 W: 112 kW/cm². Typical 0.28 % (Edmund's file): 31. The uncoated
  alternate window: 380 at 255 W, 596 at 400 W. A beam parked at 300 W with the stack in would be 131 kW/cm², held
  still. No procedure does that now: the README's parked dump step runs with the window and slide out, and PR
  508's checks 4 and 13 circle the beam (Ø10 mm at 1000 mm/s, "never parking the beam"), so the ghost circles
  with it. (An earlier version of this report said check 13 parks the beam. It does not.)
- **With F5's change:** F5 rules out that Ø10 mm circle for the Kentek dump and puts a Ø0.5 mm circle in its
  place. The ghost traces the same small circle, and its average there is 33 times less than parked: 1.5 to
  5.3 kW/cm² at 400 W with the NIR II window, 18 with the uncoated one. On the time average, then, the window
  and slide can stay in for PR 508's ladder with the circle, run at about 300 mm/s (F5 has the reason).
  They have to come out for a truly parked beam (49 to 175 kW/cm² at 400 W).
- **Why only "later":** the design already tells the operator to look at the lens's nose after the first full-power
  build, and warns against the uncoated window. I add only that for the near bar the focus is inside the lens, not
  on the metal, and that a parked beam would hold it in one place.

### F9. The starting set (later)

- **Check:** my own Eagar-Tsai integral (`melt.py`; it returns 1,445.7 K against 1,446.9 K for a point source, and,
  with the design's inputs, a pool 177 µm wide and 83 µm deep, a lack-of-fusion sum of 0.45 and a normalized
  enthalpy of 22, against the design's 176, 83, 0.45 and 22). The lack-of-fusion sum is Tang's criterion,
  (hatch/width)² + (layer/depth)², which fails above 1; the normalized enthalpy is King's, with keyholing above
  about 30.
- **Sensitivity** (hatch 0.10 mm, layer 30 µm, 1.25 m/s, plate 200 °C, absorptivity 0.20 as calibrated):

  | Case | Width, depth, µm | Lack-of-fusion sum (fails above 1) |
  |---|---|---:|
  | 255 W on the powder, in focus | 177, 83 | 0.45 |
  | 221 W (F6's low end) | 163, 75 | 0.54 |
  | 221 W, one Rayleigh range off (F4) | 169, 72 | 0.52 |
  | 221 W, two off | 186, 63 | 0.51 |
  | 221 W, plate at 25 °C | 130, 57 | 0.87 |
  | 244 W (about the most the optics can pass, 244 to 245 W with V-coated slides), 290 °C (top of an upright bar): the keyhole side | 203, 97 | 0.34 |

  - Charging all the latent heat at the pool's edge, a deliberately harsh variant, the nominal case goes to
    114 × 47 µm and 1.18. The 0.20 absorptivity is a fitted number that already hides latent heat, so the margin
    rests on the published tracks it was fitted to, not on first principles. The coupons settle it.
- **Real powder layer (the "60 µm, not 30" of the earlier audit):** at 50 % packing the powder under the beam is
  about 60 µm deep once the bed reaches steady state. Each layer still adds 30 µm of solid, and the pool has to
  reach through that 30 µm of new solid into the layer below, so the lack-of-fusion sum is computed with 30 µm and
  does not change. What changes is the powder dose (for the powder audit) and that the first five to eight layers
  are thinner.
- **Against published sets, with no model** (`published_sets.py`): the plan is 68 J/mm³ and 204 J/m as commanded,
  and 59 to 63 J/mm³ and 177 to 190 J/m on the powder (F6).

  | Published AlSi10Mg set | J/mm³ | J/m | W per mm of spot | Result |
  |---|---:|---:|---:|---|
  | 232.5 W, 1.2 m/s, hatch 0.10, layer 30 µm, 75 µm spot ([Van der Rest et al. 2025](https://doi.org/10.1016/j.msea.2025.148885)) | 65 | 194 | 3,100 | porosity 0.002 to 0.035 % by CT |
  | 158 W, 0.69 m/s, 0.10, 30 µm, 70 µm spot ([Patel et al.](https://arxiv.org/abs/2105.07920)) | 77 | 230 | 2,260 | 99.98 % |
  | 129 W, 0.79 m/s, same | 55 | 164 | 1,840 | 99.54 % |
  | 218 W, 0.50 m/s, same | 145 | 436 | 3,110 | 97.51 %, keyhole pores |
  | 225 W, 1.0 m/s, 0.13, 30 µm, 40 µm spot ([Englert et al. 2022](https://doi.org/10.1016/j.jmatprotec.2021.117331)) | 58 | 225 | 5,630 | 0.08 % by CT |
  | **FT-1 hatch on the powder: 221 to 237 W, 1.25 m/s, 0.10, 30 µm, 76 µm spot** | **59-63** | **177-190** | **2,900-3,110** | |

  - The nearest set (Van der Rest) is within 10 % on every axis and is dense. The window that
    [Leis et al. 2021](https://doi.org/10.3390/ma14185255) give for AlSi10Mg, 2,000 to 5,200 W per mm of spot
    diameter, holds FT-1's hatch until the spot has grown to 1.05 to 1.19 Rayleigh ranges of defocus.
  - The measured pool at 227 W and 1.25 m/s is 158 ± 12 µm wide and 83 ± 10 µm deep (Patel). With those in place
    of my model's pool, the lack-of-fusion sum is 0.53, and 0.64 at the low end of the scatter.
  - Keyholing: the design's own normalized enthalpy is 22 against its threshold of 30, and the published keyhole
    set above is at 436 J/m, more than twice FT-1's.
- **Published layer depths** say the same and more: 49.5 µm calculated for a 30 µm step (Spierings 2009), 4
  to 5.5 times the step measured ([Wischeropp et al. 2019](https://doi.org/10.1016/j.addma.2019.04.019),
  abstract), and 191 µm for a 40 µm step ([Jansen et al. 2021](https://doi.org/10.1016/j.jmatprotec.2021.117305)).
- **If the collimator turns out to be the 7.5 mm one** (it is affixed, so "Use the 5 mm beam" in
  `process/README.md` is not a choice): the spot is 51 µm and the hatch is at 4,350 to 4,670 W per mm of spot,
  near the top of the published window, where the design's own notes call the window "a thin band". Running
  1.9 mm out of focus gives back the 76 µm spot and every number above, at the price of a focus tolerance set by
  a 1.72 mm Rayleigh range. Worth writing down before the beam is measured (F1's check gives the diameter).
- **Overhangs:** none. The blanks are rectangles on a solid base, flat (T3) or upright (PR 562), with no supports.
- **Build time:**
  - Flat bars: my count of the committed T3 file is 34.2 s a layer as planned (the design says 34.3) and 41.0 s
    with the hatch turned inward (F2). That is 4.7 h for three bars with the base's 5.6 s recoat, not 4.1; with PR
    562's 11.8 s recoat on the used stage it is 5.4 h, not 4.6.
  - Those are floors. The design's own figure is 5.5 to 11.0 h, because the plate cannot shed the laser's heat
    faster (`README.md` lines 344-347: 8.3 kJ a layer; 54 to 108 s a layer to hold the plate within +10 K). My
    count of the build file is 8.2 kJ a layer (`build_file_checks.py`), and 8.2 kJ at 30 to 60 % absorbed over
    46.1 W is 53 to 107 s, so I get the same range. The 6.8 s a layer that F2 adds comes out of that dwell, so it
    does not lengthen the build within the design's range of absorbed share. Only if the plate takes up less
    than 26 to 30 % of the laser's energy do the scan and recoat times set the layer time: 4.7 to 5.4 h.
  - Upright bars (PR 562, 85ab455): 3,567 layers at 3.1 + 7.6 s is 10.6 h; I get the same scan time from the
    section (312 mm² at 0.10 mm hatch and 1.25 m/s is 2.5 s, plus contours and jumps). If the inward rule adds
    the same fifth to the scan time it is about 0.6 h more.
- **What strength to expect:** on a 200 °C plate AlSi10Mg over-ages during the build. Published as-built values on
  a 200 °C plate are 160 MPa yield and 310 MPa ultimate
  ([Van Cauwenbergh et al. 2021](https://doi.org/10.1038/s41598-021-85047-2)), against 250 and 435 MPa without
  plate heating in the same study (EOS's data sheet gives 270 and 460, plate temperature not stated). An upright
  bar spends 10 h at 200 to 290 °C. So a sound FT-1 bar will test well under the data-sheet figures; that is the
  plate temperature, not porosity. A second study measured about 100 HV after 10 h of printing on a 200 °C plate,
  past peak hardness ([Bosio et al. 2021](https://doi.org/10.1007/s11837-020-04523-8)).
- **The one addition to the coupon matrix:** a coupon at 0.9 times the nominal power (230 W commanded). Until
  F6 is measured the powder may already be getting 221 W for a 255 W command, so this coupon shows whether
  density holds one more step down, on the lack-of-fusion side.

### F10. The head tilt is still undecided, and the parts it changes are on the Jan 4 list as drawn (should-fix)

- **Place:** four documents, three positions.
  - `fast-track/README.md` (499a3a4) lines 234-238 and 784-796: tilt the head 1° "the right way about the bed (a
    shim, and the head moved back 6 mm), a proposal", checked with a digital angle gauge, which
    `shop/jan4-changes/optics.csv` adds for "FT-0 head tilt".
  - `shop/rubber-duck-dec18.md` §2, action 6: "Make the head tilt a planned part, not a fallback": 1.5° about the
    bed, the mount slotted for a 9 mm move, the collar cleared for the nose's 7.8 mm move, by a CAD run "by FT-0 in
    the box, about Jan 26". And "Until it is fitted, single tracks and pads go 30 mm or more from the lens axis";
    `process/README.md` lines 611-617 now carry that as "every line above 50 W goes 30 mm or more from the lens
    axis".
  - `cad/ft_model.py` and `cad/ft_checks.py`: no head tilt at all (no parameter, no check). `control/ftctl`'s
    keep-out is 15 mm, and the T3 blanks start 16 mm from the axis.
  - `shop/out/jan4.csv`: the head-plate set (MK-09a, c, d, e, f, g) is on the Jan 4 list as drawn, about $900 of cut
    plates from two outside shops (11 pieces; the four MK-09c angle brackets are over half of it); the lens collar (MK-10c, 5.4 shop hours) and the tube (MK-10a) are BYU shop work
    due about Jan 7 (`shop/order-now.md`).
  - The same list's rows for the slide holder (MK-02d and MK-02e) carry the tilt too: a decision was due "by Tue
    Dec 22" on whether the holder's bore is redrawn "for the 1.5 degree head tilt (Ø94 at (0, -5))", and "if
    not, buy as drawn (the default) and remake MK-02d and MK-02e with the tilt". F7 asks for MK-02e to be held
    for the lid's height in any case.
  - PR 504 (cf54bf0, last changed Dec 18) carries the machine programs for the same parts
    (`shop/programs/haas/`, MK-09a, c, d, e, f and g and MK-10c, posted Dec 17 from the drawings as they stand):
    no slots for the mount's move, and the collar's Ø121.2 lens bore concentric with its outside (read from the
    programs' own tool paths).
- **What goes wrong:** the Jan 4 order buys the head's mount for a level head, three weeks before the date the
  earlier review set for drawing the tilt.
  - Turned 1° about the bed, the lens exit, 298 mm up, moves 298 × tan 1° = 5.2 mm toward −y (the README's own
    figure; 7.8 mm at 1.5°), and the mount moves 6 to 9 mm. Plates cut as drawn have no slots for that.
  - The collar is a sleeve clamped on the lens with 0.7 mm of radial clearance, carrying the tube's upper spigot
    (`ft_model.py` lines 1559-1564); the half-shells sit on 3 mm spigots with 0.5 mm of play. The earlier review
    holds "the beam tube and its collar fixed to the box" and lets the nose move inside the collar. As drawn that
    cannot happen: a new collar, bored off center, is part of the tilt.
  - Optically the tilt is not a problem. The earlier review's ray trace has the footprint move 2.7 mm at the
    window for 1°: the flange's margin improves by 1.2 mm (−0.84 to +0.35 mm at k 0.60) and the cover-slide
    holder's worsens by 0.45 mm (+0.33 to −0.12 mm), which is why the review redraws the holder's bore. The
    tilt defocuses the T3 plate's edges by ±0.4 mm, a tenth of the Rayleigh range. (My cold draft said the cone
    would run out of margin in the tube; the review's trace shows it does not.)
  - A level head is not free either: the interim rule keeps every line above 50 W 30 mm or more from the lens
    axis. That is the back half of the Ø40 plate, and it cuts out the middle of bar 1 of the flat build, gauge
    section included (16 to 29 mm from the axis).
  - And the interim rule is prose only. `ftctl`'s keep-out is 15 mm at any power. The committed rung programs have
    9 of 18 lines (`process/out/rung1_bare_plate.npz`) and 12 of 25 (`rung2_single_tracks.npz`) nearer than 30 mm
    (measured on the files; the notes say "Re-lay the rung programs to suit", and nobody has). PR 508's pads,
    written the day before the rule, put their front row 24.5 mm from the axis at 255 W. In the committed
    first-coupons build (`build_first_coupons_15mm.npz`) cubes A and B sit just outside the line (30.2 mm), but
    cube C lies wholly inside it (18.2 mm at its nearest) and so do 98 % of the vectors of the two small cubes
    (24.2 mm); on the T3 build it is 48 % of bar 1 (`build_file_checks.py`). `ftctl` passes all of them.
- **What the tilt is for.** The design's own return study
  (`desktop-lpbf/analysis/optics/back-reflection/README.md` §10.4, §10.7 and §10.9) gives, for a level head and a smooth
  pool at 400 W, 4.1 to 4.65 W into the fiber's core, 16 to 18 W into its cladding, and 258 to 293 W at one point
  inside the scan head beside the Y mirror (87 W averaged), which it calls a data gap. With 1° of tilt: 1.1 to
  1.3 W into the core and 86 to 98 W inside the head.
  - My own estimate agrees in kind (`backreflect.py`): a mirror-like surface r from the lens axis sends its return
    back as a collimated beam displaced 2·k·r from the outgoing one. Past 11 to 14 mm from the axis its center is
    off the 25 mm mirrors and it lands inside the head; almost nothing of it reaches the core past 5 mm. A smooth
    curved pool returns at most 0.8 % into the core at the keep-out's edge (2.6 W at 400 W) and 0.05 % at the
    bars' ends.
  - The yardstick the review holds 4.1 W against is "a 1 W estimate". That figure is a fiber-fuse estimate from
    the return study's own notes, not IPG's. IPG's user guide describes a factory-set trip: emission switches off
    when "the back reflected power exceeded the preinstalled maximal applicable level". So nobody knows yet whether
    4 W is a damaged laser, a stopped build or nothing; the question to IPG is written and, per the review, not
    sent.
  - One more input to the decision: the tilt does little for scans that run outward (the study's own column:
    29 W level, 24 W at 1°), and contours are exempt from the direction rule. By the same table the contour
    returns more than the hatch with or without the tilt (F15), and running contours inward costs nothing.
- **How I know:** read on the files; the 5.2 mm is trigonometry and matches the README. Confirmed a second way on
  the CAD's own numbers: the tube's lower counterbore is Ø92 on a Ø91 spigot (0.5 mm radial play) and both
  spigots are 3 mm long, so a collar that moves 5.2 mm sideways or leans 1.5 mm across its Ø88 cannot seat.
- **Smallest fix:** decide before the Jan 4 order, and make the order match.
  - If the tilt is still wanted: add the slots for the 9 mm move to the MK-09 plates before they are ordered (it
    costs nothing at the cutter), and hold the collar (MK-10c) until its off-center bore is drawn. The tube's
    center section and the window stack do not change. PR 504's programs for those parts are then posted again.
  - If FT-1 starts level: say so in the README and the process notes, order as drawn, and state which rule the
    first builds run under (the 30 mm rule, or the level-head figures accepted with the laser's back-reflection status bit watched). If it
    is the 30 mm rule, put it in `ftctl` (a second radius for marks above 50 W) and re-lay the rung programs and
    PR 508's pads behind it.
- **Who, when:** Sterling decides; the CAD owner slots the plates. Before the Jan 4 order.

### F11. The contour is at the lack-of-fusion edge (later)

- **Place:** `process/README.md` (499a3a4): contour 150 W at 0.8 m/s, offset 0.08 mm.
- **Check:** with F6's losses the contour has 130 to 139 W on the powder: 163 to 174 J/m and 1,710 to 1,830 W per
  mm of beam diameter. My model gives a 134 × 59 µm pool at 130 W. The published floor is 2,000 W/mm (Leis 2021), and a contour at 194 J/m left an
  open lack-of-fusion defect and Ra 9 µm in Van der Rest 2025 (the same energy per length as that paper's dense
  hatch: a contour has no neighboring track to close what it leaves).
- **Effect:** none on machined bars. On 10 mm coupons weighed for density, open pores at the skin lower the reading.
- **Fix:** one coupon with a 200 W contour, run toward the lens axis (F15), and judge density on a polished
  section as well as by weighing.

### F12. S1 reads the field's scale in red light (later)

- **Place:** PR 508, `commissioning/README.md` check 1 (c7437d4), in its summary table: with the guide laser,
  "±20 mm square within ±2 % in scale", on the basis "hurrySCAN 25 gain and offset (source) at f = 254.4 (model)".
- **What goes wrong:** the lens is made for 1,064 nm and is not color-corrected. In the red of the guide laser a
  lens's focal length is shorter by (n_IR − 1)/(n_red − 1): 1.5 to 1.6 % for N-BK7 or fused silica, 1.6 to 1.9 %
  for a lanthanum crown, 2.8 to 3.2 % for a dense flint, for a guide laser between 635 and 660 nm (`red_scale.py`,
  from the glasses' published dispersion formulas).
  - The square is read on the bed, which sits at the infrared focus, and on this head the beam does not come
    down square to the bed (k 0.46 to 0.60). So the red spot is off by less than the shortening. Traced through
    the lens model of `field_ghosts.py` (two thin groups pinned to the data sheet), it lands nearer the lens axis by 0.8 to 1.6 % for a crown, silica or lanthanum
    crown lens and by 1.5 to 2.7 % for a dense flint one, more along x (1.0 to 2.7 %) than along y (0.8 to
    1.9 %). If the two groups are of different glasses it is 0.5 to 3.6 %. The red focus is 5 to 16 mm above the
    bed, so the red spot there is 0.1 to 0.3 mm across.
  - A good head therefore reads 0.8 to 2.7 % small against a ±2 % mark: a crown lens uses 40 to 80 % of the
    mark, and a flint lens is at the mark or past it along x.
  - If someone trims the gain until the red square is right, the infrared field is 0.8 to 2.7 % too big: 0.7 to
    1.8 mm at bar 3's far corners, where the margin depends on the lid's height (F7).
- **How I know:** calculated; the glass and the layout are not published, so the range is the finding. Marking
  software carries a separate scale setting for the red pointer for this reason. (Until the last re-check this
  section gave the lens's shortening, 1.5 to 3.2 %, as the field error. That holds only when the beam comes down
  square to the bed everywhere (k = 0);
  the helper that re-checked the corrected lines caught it, and I repeated the trace myself.)
- **A second reason the first square can be off.** The design's scale, 368.6 bits per mm, assumes that the head's
  full range is ±0.35 rad (`process/README.md` line 252). That is SCANLAB's typical angle for the hurrySCAN 20 (the same notes use
  ±0.26 and ±0.40 rad for the angle range, so the design has both).
  For the 25 its sheets (as archived in 2003, 2005 and 2012, read directly) give ±0.26 rad for scanner 1 and
  ±0.40 rad for scanner 2, and none gives the angle per bit. So the first S1 square may be off by 10 % or more,
  and not equally in x and y. That is the unknown calibration, not a failed head. Check 1 should say so: set a
  first scale from the red square, which takes out this unknown but still reads 0.8 to 2.7 % small, and leave the
  ±2 % judgment to the burned grid.
- **The grid does not reach the bars either.** Check 7's grid covers ±20 mm and PR 556's a 60 mm circle, and PR
  556's table is flat outside what was measured. PR 556's `calibration.md` §4 says so itself ("The T3 plate's
  blanks span x ±52 mm, past both") and asks for the remedy: "For T3: repeat the procedure on a sacrificial plate
  in FT-1 (Ø120.3 field)". What I add is the size of what is left until then. With no correction, two galvo mirrors and an ideal f-theta lens
  put the far corners of bar 3 0.50 mm long in x and 0.86 mm short in y (0.11 and 0.41 mm on bar 1;
  `grid_keepout.py`): each blank comes out bowed toward the lens axis by 0.4 to 0.9 mm at its ends, and 0.2 to 1 %
  long (bar 1 to bar 3). The 13 mm blanks can take that, with little to spare at the grips.
- **Fix:** in check 1 use the guide beam for axes, sign, the lens axis and a first rough scale. Take the scale
  that counts from check 7's burned grid. Before any T3 build, burn the grid over the T3 field as PR 556's `calibration.md` §4 already asks.
  That step has no plate yet (MK-18b is 80 × 80 mm; the bars span 104 mm) and is in no T3 checklist; the
  keep-out has to stay clear in it too (F14).

### F13. The scan head's mirror air has a hose and no supply (should-fix)

- **Place:** `control/io-list.csv` row H-04 (499a3a4), "Mirror air": compressed air, "clean dry air, 20 L/min at dp
  < 2 bar", a push-in fitting, from "lab air or N2 through a filter-regulator".
  - What the design has: the hose. `cad/ft_electrical.py` routes a "Head purge air hose, Ø6 PU" from the head's
    push-in "under the bench to the chiller and the air supply", where it stops at a free end, and
    `shop/out/jan4.csv` has the 6 mm tubing for "the head's cooling water in and out, and its purge air". The
    every-step video's chapter 4 says "Where the water and air come from is chapter 5"; chapter 5 covers the water
    only.
  - What it lacks: the supply. I found no air source, filter-regulator, flowmeter or flow check in `parts.csv`,
    `shop/out/jan4.csv`, `shop/order-now.md`, the README, the cooling README, PR 508's checks or PR 505's
    procedures, and none on any of the other 15 heads, the request's and PRs 561 and 564 (searched for the words mirror air, purge air,
    compressed air, lab air, shop air and filter-regulator).
  - `parts.csv` L3 ("1064 nm, rated to 1500 W") and the README's arrival check 5 ("rated to 1500 W at 1064 nm")
    quote the rating without the condition.
  - Three earlier reviews have the requirement in passing and none acts on it: PR 561's assumptions audit
    records the rating's conditions (LAS-24: "standard system, 100 % duty, air cooling") and marks it confirmed;
    the Dec 18 review quotes "20 L/min of clean air as typical" in its row on cooling for a guide-beam check;
    and the evidence file of PR 653's system review quotes the requirement.
- **The maker's documents** (read directly):
  - SCANLAB's hurrySCAN 20/25 data sheet of 08/2003, the year this head was tested: "water cooling of the entrance
    aperture, electronics and galvanometer scanners, supplemented by air cooling of the deflection mirrors. This
    also ensures reliable operation with applications requiring high laser powers"; "Air requirements: clean,
    filtered air, 20 l/min at ∆p < 2 bar"; "Water requirements: 5 l/min at ∆p < 0.1 bar, p < 4 bar".
  - SCANLAB's current product page: "Max. laser power (standard systems, 100 % duty cycle): 1500 W @ 1064 nm with
    air cooling".
- **What goes wrong:** without the air the 1,500 W figure does not apply, and SCANLAB publishes no figure for a
  head run without it.
  - Size: a 5 mm beam at 400 W is 4.1 kW/cm² at its center on each mirror. A mirror that absorbs 0.1 to 0.5 % takes
    0.4 to 2 W. With still air around it and little heat path through its shaft (about 0.045 W/K by my estimate)
    it settles 9 to 45 K above the head.
  - That is probably not damage for a clean dielectric mirror, but it can show as drift: SCANLAB's own figures are
    25 µrad/K and 80 ppm/K, so 20 K at a galvo is about 0.13 mm at the bed, most of check 8's 0.15 mm pass band.
    If a mirror turns out to be metal-coated (`process/README.md` notes the X mirror looks gold), it absorbs
    several watts and the air is not optional.
  - Shop air with oil or water in it is worse than no air: it goes straight onto the mirrors.
- **How I know:** read in the two SCANLAB documents and in the design's own I/O list; the temperature rise is my
  estimate, not a measurement.
- **Smallest fix:** CB 154 has compressed air (`day0/cb154-facility.md`: an airline was added for the vacuum), so
  put the other end of the hose on the Jan 4 list: a coalescing, oil-removing filter, a regulator set under
  2 bar, a small flowmeter and the fitting to the room's line (roughly $100 to $200, my estimate). Argon from the
  cylinder is not a substitute: 20 L/min is more than a cylinder per long build. Add a flow check to the S1 or S2
  checks. When the head is open for F1, note each mirror's coating, and read the wavelength on the head's type
  plate: the listing says 1,064 nm, and a mirror set made for another wavelength absorbs watts, not tenths of a
  watt.
- **Who, when:** Sterling for the Jan 4 list; the cooling and commissioning owners before S2.

### F14. The calibration grid on PR 556 burns a cross on the lens axis (must-fix)

- **Place:** PR 556 (6b4855a), `control/ftctl/fieldcal.py::grid_points` and `grid_layer`, and
  `control/xy2-100/calibration.md` step 2: `grid = fieldcal.grid_points(5.0, 60.0)` then
  `card.load_layer(fieldcal.grid_layer(grid))`, 40 W at 500 mm/s, on the black-anodized MK-18b plate at the powder
  plane. Its test asserts 113 points, all within 30 mm of machine (0, 0). PR 508 (c7437d4),
  `commissioning/README.md` check 7, is the same step written a second time.
- **What goes wrong:** the lens axis is at machine (0, −30), on the edge of that 60 mm circle. Built from the
  file's own description with my code (`grid_keepout.py`, which reproduces the 113):

  | Grid | Crosses | With an arm inside the 15 mm keep-out | Nearest to the lens axis |
  |---|---:|---:|---|
  | PR 556, the grid | 113 | 12 | 0 mm: the cross at (0, −30) is on the axis |
  | PR 556, its half-pitch check grid | 97 | 9 | 7.3 mm |
  | PR 508, check 7 as written | 73 | 0 | 17.2 mm |
  | PR 508, its check grid | 60 | 0 | 16.7 mm |

  - PR 508's text is explicit: it leaves out the eight crosses "whose arms would reach into the 15 mm keep-out"
    and says "No mark at the lens axis itself ... it is the center of the keep-out". My count agrees with its
    eight and its four. PR 505's alignment procedure (59cf1d8) says the same in its rule 9, "No vector within
    15 mm of (0, −30) ... a cross's arms included", and its task A11 burns PR 508's 73 crosses and adds: "Not PR
    556's grid: 12 of its 113 points lie within 15.6 mm of the lens axis (*model*)". That is the same 12 that I
    counted, before I had read that clause (the citation check found it). So the hazard is known to the
    procedure's author, two of the three documents have it right, and the third is the one that ships with the
    controller.
  - The grid's orientation mark is nearer still. `grid_layer` draws an "L" 1.5 mm up and right of "the
    lowest-left point", which it finds by sorting on y and then x. `calibration.md` calls that "the corner
    cross", but in a round grid the lowest point is the bottom node, which is the cross on the lens axis. So the
    L (4.5 mm of marking, 9 ms at 500 mm/s) lies 2.1 to 4.7 mm from the axis, where my overlap model puts a
    mirror-like return at 17 to 31 % of what is reflected, averaged along the mark, and 38 to 54 % at its corner
    (`grid_keepout.py`). PR 505's count of 12 points does not include it.
  - PR 556's grid goes to the controller directly (`card.load_layer`), not through the supervisor, so the
    keep-out is never checked. The controller's own field check (FW-7) is the bed's box, not the keep-out.
  - PR 508's and PR 505's versions cannot simply be used instead: their acceptance step hands the measurements to
    SCANLAB's correXion pro to write an RTC correction file. With the custom controller, the table comes from PR
    556's `fieldcal`, and `calibration.md` is the only place that says how. So an operator who wants the board's
    table has two documents: A11, which burns the right crosses for a tool the board cannot use, and
    `calibration.md`, which makes the table from a grid with a cross on the axis. What stands between that grid
    and the laser is one clause in another PR's table, and no code.
- **How much comes back.** On the axis the beam meets the plate square on, at focus, which is the one geometry
  where a flat surface sends the beam back along its own path.
  - The design's own study, quoted in `control/ftctl/backref.py` (499a3a4): "a polished plate returns 274-311 W
    into the fiber core on the axis, a smooth melt pool up to 166 W", of 400 W. At 40 W that is 27 to 31 W, and up
    to 17 W.
  - My overlap model (`backreflect.py`, `grid_keepout.py`): a mirror-like flat spot on the axis returns all it
    reflects into the core. The cross at (0, −25), 4.4 mm away at its nearest, returns about 2 % (7 % at most);
    the other ten under 0.3 %. So the hazard is one cross and the orientation mark beside it, and to a much
    smaller degree a second cross.
  - Is the spot mirror-like? That depends on the sheet's roughness inside the 76 µm spot, which nobody has
    measured. The coherent share of a reflection is exp(−(4πσ/λ)²): 0.4 % at 0.2 µm rms, a quarter at 0.1 µm,
    70 % at 0.05 µm. Black dye absorbs little at 1,070 nm. What is scattered couples of the order of 0.01 % into
    the core (my estimate from the mode's solid angle).
  - The mark also melts the metal under the anodize if a quarter or more of the 40 W is absorbed (peak 500 °C at
    20 % absorbed, 740 °C at 30 %, 1,210 °C at 50 %; the alloys melt near 600 °C), and a melt surface that shallow
    is smooth and nearly flat. The procedure's own aim, "the anodizing should whiten without a deep cut", is tuned
    on the second plate, so nobody knows yet which side of melting the mark is on.
  - Each arm is 1.2 mm at 500 mm/s, 2.4 ms: the cross's two arms hold the beam within 0.6 mm of the axis for
    about 5 ms.
- **What it could cost.** IPG's user guide names the fault, "the back reflected power exceeded the preinstalled
  maximal applicable level", with the advice to check that "there are no surfaces, which can lead to the high
  level of back reflection", and its warranty terms list "back reflection" among the causes of damage they
  exclude. Whether this used laser's protection trips before something burns is the question to IPG that has not
  been sent (F10). The laser is the hardest part of FT-1 to replace.
- **How I know:** counted on the file's own definition (my code, not the repo's; the 113 agrees with the repo's
  test, PR 508's eight and four agree with mine, and PR 505's "12 of its 113" is the same count made by someone
  else). Then run on PR 556's own code (`pr556_grid_run.py`, on an extracted copy of 6b4855a): the layer that
  `calibration.md` step 2 builds has 228 marks at 40 W and 500 mm/s, 25 of them with a point inside the keep-out,
  two through the axis itself. PR 556's own supervisor rule (`backref.check_layer`) refuses that layer: "25 of
  228 vectors within 15 mm of the lens axis". Its simulated controller, on the calibration bed, accepts all 228,
  which is also what its test `test_grid_layer_burns_through_the_controller` asserts. So the rule that would stop
  it exists and is bypassed. The size of the return is confirmed two ways: the design's
  own study and my overlap model. That the surface is smooth enough is suspected, not shown.
- **Smallest fix:**
  - In `fieldcal.grid_points`, drop every cross whose arms come within `BackReflection.r_min_mm` of the lens axis,
    in the grid and in the check grid. The fit does not need them: it returns the axis from the other points, and
    no build scans there.
  - Put the orientation L beside a cross on the side away from the lens axis (+y). Dropping the crosses alone is
    not enough: the lowest point left is then (−15, −25), and its L would still reach 13.7 mm from the axis, inside the keep-out.
  - Burn the grid through the supervisor's release checks (`cfg.for_state("S2")`), so that a wrong offset or a
    changed grid is refused and not burned.
  - Make check 7, PR 505's A11 and `calibration.md` one procedure, with one grid, one power and one pass mark
    (they differ in all three: 73 crosses at 50 W and ±50 µm against 113 at 40 W and ±75 µm).
  - The same holds for the larger grid that F12 asks for before a T3 build.
- **Who, when:** the `ftctl` owner (PR 556) and the commissioning owner (PR 508); before the grid is burned at S2.

### F15. Contours are exempt from the back-reflection rule (later, cheap)

- **Place:** `control/ftctl/backref.py` (499a3a4), module docstring and `violations`: "Contours (kind 1) are
  exempt: a closed loop must point outward somewhere." The design's return study,
  `desktop-lpbf/analysis/optics/back-reflection/README.md` §10.4 and `out/pool_direction.json`, gives the worst
  return into the fiber's core at 400 W against the angle between the scan direction and straight outward: 29 W
  straight outward, 4.1 W from 90° on, over the blanks. Its tilt table has a column "Core, any hatch direction":
  29 W with the head level, 24 W at 1°, 9.3 W at 3°. Neither the study nor any review says what the exempt
  contours return.
- **What it adds up to,** using the study's own table scaled to each vector's power (`contour_return.py`; the
  table is the design's, the walk over the committed T3 file is mine):

  | | Worst return into the core | Where |
  |---|---:|---|
  | hatch, turned inward, 255 W | 2.6 W | 16 to 20 mm from the axis; 0.6 W beyond 30 mm |
  | contours of the three flat bars, 150 W | 7.4 W | bar 1's long side, 24° from straight outward |
  | a contour that runs straight outward, 150 W | 9.7 to 10.8 W | 16 to 40 mm from the axis: every pad, cube and upright bar on the Ø40 has such a stretch |
  | the same with the head tilted 1° | about 9 W | the study's "any hatch direction" column, scaled |

  - On the flat bars the contours spend 0.05 s a layer above the hatch's worst and 0.02 s above 4.1 W, of 0.88 s
    of contour.
  - So by the design's own table, once the hatch is turned, the contour is the largest return in every layer, and
    the tilt that F10 is about barely touches it.
- **How much to believe the table.** It is a worst case "over depth 1-20 um, width 40-60 um" (the file's note): its worst pools are
  1 µm deep, nearly flat mirrors. A flat facet that faces the lens returns everything it reflects; a curved one returns
  1/(1 + (z_R/R_c)²) of that. With a pool that reflects 85 %, that is 7 % of the beam at a 1.2 mm radius of
  curvature (the table's 29 W of 400) and 0.01 % at the
  40 µm that a pool 59 µm deep and 134 µm wide has (my model's contour pool, `melt.py`). On that estimate the
  real return is well under 0.1 W, for the contour and for the hatch alike. I cannot check that on hardware, and
  the study says a rippled pool can return more.
  - Either way the rule is inconsistent with itself: if the table is the yardstick that justifies turning the
    hatch and tilting the head, the contour breaks it by a factor of three to four; if it is not, neither is
    needed for the reason given.
- **How I know:** the exemption is read in the code; the watts are the design's own table applied to the committed
  build with my code; the second estimate is my overlap formula (`backreflect.py`), which is the same physics
  with a realistic curvature. Suspected, not measured.
- **Smallest fix:**
  - The tensile blanks are machined on every face, so a contour does nothing for them: build flat and upright
    blanks without one. That also removes F11 from the tensile builds.
  - For pads and coupons, split each contour at the two points where it runs neither toward nor away from the lens
    axis, and run both halves toward the axis, as `make_inward` does for hatch; then drop the exemption and check contours like
    hatch. A square pad's contour then has two starts at its far corner and two ends at its near corner.
  - Until then, watch the laser's back-reflection status bit on the first pads (PR 508's check 15 already asks
    for "STA bit 3 clear" during the scan): a trip on the contour and not on the hatch is this.
- **Who, when:** the recipe owner (no contour on blanks) and the `ftctl` owner (contours inward); before the
  first pads.

## 3. Checked and found fine

- Spot and depth of focus: 76.2 µm and 3.88 mm for a 5 mm beam, 50.8 µm and 1.72 mm for 7.5 mm (M² 1.1). Matches.
- Focus shift through 6 mm of fused silica: 1.861 mm. Off axis it is 0.07 mm astigmatic at 10°: negligible.
- Irradiance on the window and slide at 400 W: 9 to 16 kW/cm², about 1,200 to 1,600 W/cm (the window at the
  CAD's height; 11 kW/cm² on it at the optics note's). Fine for clean fused
  silica.
- The dump lens's arithmetic: virtual source 13.6 mm above the lens, a 26.6 mm spot and 144 W/cm² at 140 mm
  (`dump_circle.py`), as the Dec 18 review's table has it. The README's 26.1 mm and 150 W/cm² belong to 137 mm
  (section 6.2, item 6). The arithmetic is right; the 140 mm does not exist in the box (F5).
- The dump lens's own reflections (at most 1 W a face at 400 W), with the lens at h = 120 mm: with the flat face
  up, the ghost comes to a focus 120 mm above the lens, in the air about 60 mm under the f-theta's nose; with the concave face up it spreads
  into a cone of more than ±20°. The Dec 18 review has both cases (`shop/duck/dump_lens.py`): about 1 mW into
  the fiber's core if the lens sat on the lens axis, and at the park point "effectively nothing reaches the
  core, and 1 W lands near the f-theta's exit rim". Not a risk either way up at that height. In the window's
  seat the flat face's ghost would focus inside the f-theta, so there the concave face goes up (F5).
- Spot ellipticity and field flatness over the bars: the chief ray is at most 10° off vertical (8° along y and
  5° along x at bar 3's far corners), which stretches the spot by about 1.5 %.
- The scan speed: SCANLAB's 08/2003 sheet lists 0.8 m/s marking and 5.0 m/s positioning for the 25 under
  "Typical Speeds", at f = 163 mm (its 06/2002 sheet for the 25 gives 1 and 6 m/s). Scaled to f = 254.4 mm that is 1.25 and 7.8 m/s, so the 1.25 m/s hatch is exactly the head's typical
  marking speed, and 7 m/s jumps are under its positioning speed.
- Light returned into the fiber (`backreflect.py`, my own overlap integral, which equals its closed form): a
  mirror-like surface returns under 4 % of what it reflects into the core at 5 mm from the lens axis and under
  0.02 % at 8 mm, so the 15 mm keep-out more than covers the core; a smooth curved pool returns at most 0.8 % at the keep-out's edge, 1.6 W at 255 W and 2.6 W
  at 400 W, against the design's 4.1 to 4.65 W at 400 W. Same order; the design's is the higher.
  - IPG's YLR user guide (2012 copy) has a status bit for "High Back Reflection Level" and a fault that switches
    emission off when "the back reflected power exceeded the preinstalled maximal applicable level". It gives no
    limit in watts. So the first cost of a large return is a stopped build, not necessarily a damaged laser.
- The lens's own ghost foci against the mirrors: see F7.
- The galvos' angle range: SCANLAB's sheet for the hurrySCAN 25, as archived in May 2003, gives 0.52 and 0.80 rad in all for
  scanners 1 and 2, the design's ±0.26 and ±0.40 rad. The flat bars' far corners need 0.204 rad along x and
  0.240 rad along y, as `process/out/ft1t3-optics.md` says (14 mm of margin at the bed on the tighter galvo).
- Scan order against the gas flow: the committed T3 build scans bar 3 (at +y, downstream) first, then 2, then 1,
  with the hatch stepping toward −y and contours last in each layer. The gas flows toward +y, so each track is
  laid upwind of the last, as `process/README.md` line 648 asks. Read from the build file's own metadata and
  layer tables, not from the notes.
- The laser's 40 W floor against the committed programs: the lowest power in any of the four programs in
  `process/out/` is 50 W (rung 1), and PR 508's focus ladder, crosses and pads command 50 W or
  more; its power ladder starts at the floor itself (10 %). The only steps under the floor are the "5-10 W" centering shots in the README and the Dec 18 review (F5).
- The laser's heat against the build time: 8.2 kJ a layer on the flat bars by my count of the build file, the
  design's 8.3 kJ; its 54 to 108 s layers and 5.5 to 11.0 h follow (F9).
- The collimator's mount and the fiber's route: the adapter (MK-22b, a slit sleeve bored to the collimator's
  measured diameter) is made after the collimator is measured on arrival, and the fiber's route is modeled with
  IPG's bend radius (`cad/ft_model.py`, `shop/order-now.md`). Nothing to add.
- The laser's collimator: IPG's sheet gives a 5 mm affixed collimator as standard up to 400 W, with 2.5 and 7.5 mm
  options, and power tunable from 10 to 100 %. The design's 5 or 7.5 mm branches and its 40 W floor match.
- The window's and the dump lens's coatings: Edmund lists #29-606 as NIR II on Corning 7980 fused silica, at most 1.0 %
  reflected per face from 800 to 1,550 nm, and its typical-transmission file for a 3 mm NIR II window gives
  99.44 % through both faces at 1,070 nm; #21-027 is a 1,064 nm V-coat, under 0.25 %, on the same glass. Both match the design's figures.
- The fallback window, #29-605 (NIR I), which the Jan 4 list takes if #29-606 has no ship date
  (`shop/jan4-changes/optics.csv`: "NIR I's band ends near 1050 nm and its reflectance at 1070 nm isn't given (ask
  Edmund, out/questions-dec19.md)"). Edmund's own typical-transmission file for NIR I on a 3 mm fused-silica window (read directly) gives
  98.85 % at 1,070 nm, 98.90 % at 1,064 nm and 99.05 % at 1,050 nm. That is about 0.6 % a face at 1,070 nm: twice
  NIR II's typical 0.28 %, and inside the 1.0 % a face that NIR II guarantees and the design's ghost figures
  already allow for. It costs 0.6 % more of the beam. Typical data, not a guarantee, but enough to order on if it
  comes to that.

## 4. Not checked, and why

- Anything on the hardware: the collimator's beam diameter and collimation, the turret's contents, the mirrors'
  coatings, the galvos' real tracking error, the laser's interface and its back-reflection bit.
- The lens's glass type and absorption: not published (the maker's catalog says only "optical glass").
- IPG's limit for returned light: IPG publishes none. I did not redo issue 451's ray study; `backreflect.py` checks
  only its order of magnitude and its geometry.
- The galvo mirrors' coatings, their absorption and SCANLAB's power limit without mirror air: not published.
- SCANLAB's definitions of "marking speed", and what the head's PowerOK and TempOK lines trip on: not found in any
  SCANLAB document I could open. The 2003-era manual was not found.
- Any specification for the "-EOS" variant of the laser (it is a YLR-400-SM-EOS): none is published.
- The head's angle per bit (its XY2-100 scale): not in any SCANLAB sheet I could open (F12). S1's guide-beam
  square gives it to within the red light's 0.8 to 2.7 %, and the burned grid gives it exactly.
- Residual stress and bow of the 104 mm flat bars on the plate. Published cantilevers showed no obvious deflection
  on a 200 °C plate (Bosio et al. 2021), which is encouraging but is not this geometry.
- The seam model (`seam_melt.py`) is conduction only, with assumed servo models (first-order, second-order, pure
  delay). It brackets the gap between none and 0.3 mm, and says nothing about pores; only the delay pattern and a
  sectioned coupon do that.

## 5. For the other audits

- **Frame, box and beam tube:**
  - F10 is a decision for whoever owns MK-09 and MK-10: a level head, or a tilt that is drawn.
  - The box is now a Wiegmann in place of the Saginaw the CAD draws (from the request in issue 662; the repo at
    499a3a4 still has the Saginaw on order and a Wiegmann only as a fallback in `shop/out/jan4.csv`). At bar 3's far corners the clipping margin
    moves about 0.15 mm for each millimeter the window stack sits higher or lower (`field_ghosts.py`; a helper's own count agrees), and
    the design's optics note and the CAD disagree about that height by 15.7 mm at the same commit: the margin is
    negative at one and clear at the other (F7). Read the new box's lid height (the door's inner face above the
    inside floor) and door thickness off the part, and put them in the CAD, before MK-02b's bore and the beam
    tube's length are trusted. The cover-slide holder's height follows the lid as well: it hangs from the lid
    and its lip stays at z 125.5. A lid 10 mm below the optics note's would clip 4 to 57 W of 255 W at bar 3's
    far corners (F7).
  - F3 needs a way to move the head a known millimeter (shims under the head plate's top flange are one way).
  - The tube's center section may need a facing cut after the hot focus is measured (F4). Do not fit the 3 to 5 mm
    spacer under the head that `process/README.md` §5 item 4 still lists (F7).
- **Scan controller and `ftctl`:**
  - F2's turned program has 811,753 vectors and up to 12,606 commands a layer, and PR 653's own review found the
    turned T3 program refused for short marks on 242 of 366 layers, against 84 as committed, and did not trace
    why. The cause is the cut: where the foot falls within about 27 µm of a vector's end, one half is a sliver
    that the firmware's still-exposure rule (FW-5) refuses. My count of single marks under that length is 72
    layers as committed and 236 turned, 340 new slivers in all (`short_marks.py`). `backref._turn` drops only
    halves of exactly zero length; it should not cut within about 0.05 mm of an end. F2's hatch angles do not
    change this: as committed, 18 of the 66 layers already hatched 50° to 60° either side of the bar's axis have
    a mark under 27 µm at a corner, against 72 of 366 over all angles. The hatch generator should drop such
    slivers whatever the angle.
  - F5 needs either a parked exposure or a marked Ø0.5 mm circle at S2, close to the firmware's short-mark and
    still-exposure rules (FW-5) and its longest gate-on time (in FW-8's limits block).
  - F14: the calibration grid in PR 556's `fieldcal.py` needs the keep-out, and should go through the
    supervisor's checks like any other layer.
  - The head's scale may differ between x and y (F12). `fieldcal` fits one scale and leaves the rest to the
    65 × 65 table; check that the table's correction bound has room for a difference of several percent.
  - The committed off delay (0.5 ms) equals the head's tracking error. That is exactly right for a servo that
    behaves as a pure delay; for a first-order lag the gate drops with the beam 0.23 mm short of a vector's end,
    for a critically damped second-order servo 0.17 mm short (`inward_seam.py`, `seam_melt.py`). PR 505's delay
    pattern (A13) decides which, and has no numeric pass mark yet.
- **Electrical:** SCANLAB's sheet asks for ±(15 + 1.5) V DC at up to 6 A each. Set the two supplies (not bought
  yet) so the head's connector sees 15 to 16.5 V under load, not 15.0 V at the supply's terminals.
- **Cooling:**
  - The head's mirror air (F13).
  - SCANLAB's water figures for the head are 5 L/min at under 0.1 bar of drop and no more than 4 bar. Kentek's for
    the dump are 2.83 L/min at 201 to 500 W and no more than 50 psi. The laser and the head's aperture need water
    before first light, and the chiller is not bought.
  - The dump's two ports are on its back, which faces down in the box, and are 1/4 in. BSPP (parallel thread) by
    the distributor's drawing. F5 asks for elbows there in place of the supplied straight fittings.
  - `README.md` §3.2 and `cooling/README.md` should say the same thing about series or parallel flow.
- **Powder and recoating:** powder lying over melted metal is about 60 µm deep, and the flat bars cover 71 % of
  the T3 plate. So a T3 layer takes about 290 mm³ of loose powder, where the plate's area times the 30 µm step
  gives 171 mm³. Published layer depths run 1.7 to 5.5 times the step. Check the dose factor against that.
- **Gas:** size the argon for the README's 5.5 to 11.0 h for three flat bars (the plate's heat sets the layer
  time), not for the 4.1 to 5.4 h of scanning and recoating. F2's extra scan time comes out of the dwell.
- **Fab and shop:** PR 517's MK-31 is the EKSMA dump's stand; the Kentek's stand and its lens holder are not
  drawn (F5). When they are, start from the dump's real body (Ø69.8 × 114.3 mm, 137.9 mm with the fittings on
  its back, an 8-32 thread in its side) and a lens plate in the window's seat (F5). The head plates (MK-09) and the lens collar (MK-10c) wait on the tilt decision (F10). The slide holder's cover (MK-02e), the window flange (MK-02b) and the beam tube (MK-10a) wait on the new box's lid height (F7). MK-02e is on the Jan 4 list as a 26.6 mm piece from a sheet cutter, and the design's own fab note says that is more than its 1/2 in. plate: it needs a drawing that can be made before it is ordered.
- **Safety:** the head's mirror air (F13) leaves the head at 20 L/min, above the box and inside the powder
  enclosure. Check that against the room's rule on compressed air near powder. The collimator-to-head path and the
  dump on its stand have to be inside the enclosure that the Class 1 claim covers. A dump target that
  fails (F5) reflects inside the closed box. With F1's lens in place the beam leaving the head is not the beam the
  enclosure was checked for.
- **Build modules (PR 562):** the upright bars' top runs about 85 to 95 K above the plate by my fin estimate (PR 562
  says 83 K). The strength to expect is in F9.

## 6. Against the earlier reviews

Read after the cold pass was pushed: `shop/rubber-duck-dec18.md` with `shop/duck/` and `shop/jan4-changes/`
(499a3a4; called "the Dec 18 review" above), `assumptions-audit/` (PR 561, 7df1093), `ablation/` (PR 564, 1edb650)
and `study-rev-a1/review/system/` (PR 653, 43c39a4). PR 505's written procedures (59cf1d8) are not a review, but
I read its alignment procedure only after the cold pass too, and it changes two labels (F1 and F14). A helper read all 2,292 lines of the Dec 18 review against my
findings; I read the passages it pointed to myself before writing this.

### 6.1 Each finding, labeled

| # | Label | Where an earlier review has it | What is new here, or still open |
|---|---|---|---|
| F1 | **known and still open** (I first labeled it new; the citation check found the design's notes) | No review has it, but the design does: the Pareto process notes say to "check with the guide laser that the beam leaves it collimated, or take the lens out", `process/README.md` §6 lists "the input lens's setting" among the arrival checks, and PR 505's alignment procedure has it as task A3 with its method a gap. The Dec 18 review has no word on the turret, and the questions drafted for SCANLAB do not ask | The size of the hazard (a focus inside the head at the 40 W floor), that a single lens has no infinity setting, a pass mark, and that A3's confirming test (the ±1 mm ladder) cannot see it |
| F2 | **new** (the seam); the rule is known | The Dec 18 review §2: the inward hatch "has to stay on". PR 653's system review (its finding S12, and rows F12 and F13 of its own fix list, which are not this report's F12 and F13): the turned T3 program is refused on 242 of 366 layers, "I did not trace why" | Where the cut ends land, the unmelted gap, and the hatch angles that steer the seam out of the gauge sections |
| F3 | **new** | Nowhere. `process/README.md` names a ladder on a tilted plate for rung 1, with no routine and no pass mark | All of it |
| F4 | **new** to the fast-track reviews; known in the parent design | `desktop-lpbf/optics.md` flagged the lens's own heating; PR 561's thermal-lens rows (C04) cover the window and slide only; the Dec 18 review has nothing | The size while hatching, the maker's "optical glass" listing, the measurement to make |
| F5 | **known and still open**; the fit in the box is **new** | The Dec 18 review §6: "ftctl can't run S2 as written", two ladders on two PRs, pick one setup by Dec 30, and "Kentek's drawing isn't in hand"; PR 653's review C1: the dump circle's lists are refused | The check the review left "not done" (circling without the lens is five to nine times Kentek's limit), Kentek's manual, the 40 W floor, that PR 517's shop plan still makes the EKSMA's stand while the Kentek's stand and lens holder are not drawn, and, from the distributor's drawing, that the README's lens layout does not fit the box |
| F6 | **known and still open** | PR 561 (PW-01, PW-17, C01): "255 W at the powder" is 293 W at the laser; the Dec 18 review §6 for what the dump reads | The two cases, before and after the table is measured. PR 561's pass mark "about 0.87 of set at the plate" is right only for the first |
| F7 | the clip is **known**; that it is worked out at a height the CAD left on Dec 10, and what the lid's height does to the stack with either cover, are **new**; that the slide holder's cover MK-02e is not resolved is **known and still open** (the design's `fab/README.md`) | The Dec 18 review §2 (actions 4 and 5), PR 564 | The stack's height (found by a helper's re-check of my own numbers, which had the same fault), and the stale spacer note. On the same stack the review's ray trace is the better figure |
| F8 | **known and fixed** | The Dec 18 review §2 and §6; the README now runs S2's parked power steps with the window and slide out, and PR 508's checks 4 and 13 circle the beam | Only that for the near bar the focus is inside the lens, and the 100 W limit for the uncoated alternate window. My earlier label, "open for one check", was wrong: check 13 does not park the beam |
| F9 | **new** as a check; nothing wrong found | No earlier review re-derived the pool or compared the set with published ones | See 6.2 for the "60 µm layer" |
| F10 | **known and still open** | The Dec 18 review §2, action 6: "Make the head tilt a planned part"; PR 564 (O2) | The date clash with the Jan 4 list, and that the collar is clamped on the lens |
| F11 | **new** | Nowhere | All of it |
| F12 | **partly known** | The Dec 18 review §6 notes that the guide beam is red and the lens's lateral color unpublished, for centering the dump lens. PR 556's `calibration.md` §4 already says the grids do not reach the T3 bars and asks for a T3 grid | Its size, what it does to check 1's scale mark, and the size of the uncorrected error on the bars |
| F13 | **new** (the missing supply); the requirement is known | The requirement is in `control/io-list.csv` and the hose is drawn; PR 561 (LAS-24) records "air cooling" among the rating's conditions; the Dec 18 review quotes the 20 L/min for a guide-beam check; PR 653's review evidence quotes the requirement. No review noticed that nothing supplies it | The missing supply, and the size of the effect |
| F14 | **known and still open** (I first labeled it new; the citation check found PR 505's clause) | PR 505's task A11: "Not PR 556's grid: 12 of its 113 points lie within 15.6 mm of the lens axis". PR 508's check 7 and PR 505's rule 9 leave the keep-out crosses out. PR 653's system review ran PR 508's 9 × 9 grid through the controller and did not look at PR 556's. No review lists it | That one of the 12 is on the axis itself, what it returns there, that nothing in code stops it, and that the other two versions end in a SCANLAB tool the custom controller cannot use |
| F15 | **new** | The exemption is written in `backref.py`; the return study has an "any hatch direction" column; no review applies it to the contours | All of it |

### 6.2 Earlier conclusions I think are wrong, or not supported

1. **PR 561, C64, C65 and PW-04: "Tang sum 0.45 becomes 0.84" at a 60 µm layer, so "the set has little margin".**
   I think this is wrong, and it is the earlier audit's first-ranked finding.
   - The 60 µm is real: it is the depth of loose powder at steady state, the 30 µm step divided by 50 % packing.
     Every machine that steps 30 µm runs on it.
   - The criterion's layer term is the thickness of solid each layer adds, 30 µm. The pool depth it is compared
     with is measured from the top of the consolidated track, in the model and in the sections the model was
     fitted to. A pool 83 µm deep therefore reaches 53 µm into earlier layers whatever the loose depth was.
   - Evidence that does not depend on my model: the nearest published set (232.5 W, 1.2 m/s, 0.10 mm, 30 µm step,
     75 µm spot) has 0.002 to 0.035 % porosity by CT, and the pool measured at 227 W and 1.25 m/s in powder is
     83 ± 10 µm deep (section 2, F9).
   - What follows from it: PR 561's day-0 measurement 8 has the pass mark "effective layer 66 µm or less". A
     normal bed at 45 % packing reads 67 µm and would fail it. The measurement is worth making for the powder
     dose; the pass mark should go.
2. **PR 561, C59: the 1.75 and 2.5 m/s rungs "are beyond the rated speed".** SCANLAB's 08/2003 sheet lists 0.8 m/s at
   f = 163 mm under "Typical Speeds", next to writing-quality figures in characters per second. It is not a rating,
   and I found no SCANLAB limit on marking speed. What does grow with speed is the lag: 0.5 ms is 1.25 mm at
   2.5 m/s, so on a 9 mm track only the middle third is at speed. Judge the fast rungs there. Overstated, not
   wrong in spirit.
3. **PR 564: "Add a 1° tilt shim under the scan head", "about $50 (estimate)".** The Dec 18 review already corrected this (a
   shim turns the head about its seat and returns 3.0 W, not 1.1 W). PR 564's text still says it.
4. **The Dec 18 review §2 (line 537; action 6 builds on it): the tilt's shifts "hold the beam tube and its collar fixed to the box".** The CAD's
   collar is clamped on the lens body, so it moves with the nose (F10). Not wrong as an intent; it needs a new
   collar that the action does not list.
5. **The Dec 18 review §2: 4.1 W into the core "against a 1 W estimate".** The 1 W is a fiber-fuse estimate from
   the return study's notes, not a figure from IPG, and IPG's guide describes a factory-set trip. The 4.1 W is
   the worst over pool shapes that include pools 1 µm deep, and it leaves out the contours, which by the same
   table return more (F15). The comparison is not supported either way until IPG answers (F10).
6. **The README (lines 746-747): "draw it at 140 (26.1 mm spot, 150 W/cm² peak at 400 W)".** Those two numbers
   belong to 137 mm; at 140 mm the Dec 18 review's own table and my calculation give 26.6 mm and 144 W/cm². The
   slip is the README's; the review's table is right. No consequence.
7. **The return study §10.7: the f-theta lens has "absorption ≤ 20 ppm at 1,064 nm".** The maker gives that
   figure for the coating on its fused-silica lenses; FT-1's lens is the optical-glass kind (F4). With 20 ppm the
   lens's own heating would be negligible; the listing does not support that.
8. **The Dec 18 review, actions 4 and 5, and the optics note (`process/out/ft1t3-optics.md` §2 and its ghost
   table): the window at z 152.0 to 157.0 and MK-02b's flange at 157.5.** The CAD at the same commit has them
   15.7 mm higher (`cad/out/checks.md`; `cad/README.md`, Dec 10). At the CAD's height the flange clears and the clip
   that the review's actions answer shrinks to a graze at the slide holder's lip (about 0.2 W at 400 W at k 0.58,
   from the review's own table), and the window's ghosts focus 30 to 41 mm inside the lens, not 4 and 11 (F7,
   F8). My own first numbers had the same fault. Neither height is the Wiegmann's.

### 6.3 In the earlier reviews, in this topic, still open, and not found by my cold pass

Listed so the combined audit sees them; I did not re-derive these.

- The CAD's aperture check still uses one pivot for both galvos (`cad/ft_model.py` line 138); the Dec 18 review's
  action 5 asked for the two-pivot model by Jan 11.
- The bead-blasted plate for the 50 W first shot, which the back-reflection basis relies on, is on no list.
- The question to IPG about back-reflection protection for this serial number is written and not sent.
- The T3 window (#29-606) is on the Jan 4 list only on condition of a ship date; the cover-slide holder's bore
  decision (due Dec 22) fell to its default, as drawn.
- Two different power ladders, as the Dec 18 review records them: the README's (50, 100, 200 and 400 W) and the
  10, 25 and 50 % of PR 563's test T-L1 (a PR I did not read), against PR 508's (10 to 100 % in 10 % steps).
  PR 505 carries both, one in its task A8 and one in its receiving procedure P-01 (part of F5).
- The dump lens has no CW rating; the review's "Inspect and wipe the lens before each step" is in no procedure.

### 6.4 What I changed in sections 1 to 5 after reading the earlier reviews and the makers' documents

- F2's fix: the option to stop cutting vectors inside a part is withdrawn (the return study needs the rule on);
  the hatch-angle fix is added.
- F4: the head-height item is settled on the CAD and no longer touches machining; the lens is now known to be
  optical glass.
- F5: the Ø10 mm circle's size at the lens corrected (it is 7.2 to 7.8 mm there, not 10); the no-lens flux
  recomputed; "flat target" dropped.
- F6: split into before and after the power table is measured; the slides are on the Jan 4 list, not bought.
- F7: the review's ray-traced clipping replaces mine as the figure to use; the Ø90 re-bore suggestion is withdrawn.
- F7, F8 and F5, on Dec 29 after the last helper re-check: the window stack's height. `field_ghosts.py` and
  `beam_chain.py` had the optics note's heights (window 152.0 to 157.0); the CAD's are 15.7 mm higher. Both are
  now run. F7 no longer says the beam grazes the flange at the CAD's height, F8 gives both focus depths, and F5's window-seat
  layout is at the CAD's 167.7 mm, where the lens on the list meets Kentek's limit but is too narrow.
- F7, later on Dec 29, after a helper's recount of the lid sweeps: I had written that the slide holder's parts
  "were ordered Dec 17-18". The order sheet only plans them for those days; they are on the Jan 4 list, and
  the design's fab note lists the cover MK-02e as not resolved. F7 now gives the lid sweep for both covers
  (26.6 and 10.9 mm) and the slide's ghost for a slide that sits higher, and asks for MK-02e to be held on
  Jan 4 until the lid is read.
- F10: rewritten around the Jan 4 list and the collar; my claim that the cone runs out of margin in the tube is
  withdrawn.
- F12 and F13 were added after the cold pass, from the makers' documents, and so were F14 and F15: F14 from
  checking how the custom controller corrects the field, F15 from asking what the direction rule leaves out.
- After the citation check: F1 and F14 relabeled known and still open; F8 relabeled known and fixed (check 13
  does not park the beam).
- F5: the missing stand and lens holder for the Kentek added, with PR 517's plan for the EKSMA's stand.

## 7. The checks

| Script | What it does | Self-check |
|---|---|---|
| `beam_chain.py` | Gaussian beam from the collimator to the powder: spot, beam size and irradiance on each surface, clipping, the dump lens, the turret lens, the power budget | none needed beyond the hand values |
| `thermal_lens.py` | heat flow in a thin element under the scanned beam, exact in time, for four builds and four elements | a parked beam gives G = 0.499 (0.5 expected) |
| `thermal_lens_cases.py` | turns G into millimeters for three glass families | parent design's parked figure reproduced |
| `melt.py` | Eagar-Tsai melt pool, Tang and King criteria, sensitivity to power, focus, plate temperature | point source: 1,445.7 K against 1,446.9 K |
| `inward_seam.py` | applies the inward rule to the committed T3 build and counts vector ends in the gauge sections; scan time; galvo lag at a vector end | vector count equals the repo's 811,753 |
| `field_ghosts.py` | k from the data sheet, clipped watts at each opening and ghost focus heights, for the optics note's stack and for the CAD's; the clip by lid height with the 26.6 mm and the 10.9 mm cover; the slide's ghosts by slide height | ghost heights equal the design's on the optics note's stack; the CAD's stack reproduces the heights in `cad/out/checks.md` |
| `seam_melt.py` | melts the two halves of one turned hatch vector with the committed gate delays and a lagging mirror (three servo models); reports the unmelted gap at the cut | steady track: 80 µm deep against `melt.py`'s 83; the first-order rows are unchanged by the rewrite that added the other two models |
| `seam_figure.py` | draws `img/inward-seam-t3.png` from `inward_seam.py`'s counts | none |
| `published_sets.py` | energy per length, per volume and per spot diameter for the plan and for published AlSi10Mg sets; defocus at which the plan leaves the published window | none needed: arithmetic |
| `backreflect.py` | overlap of a returned beam with the fiber's mode for a flat and a curved reflecting surface; where a mirror-like return lands | numeric overlap equals the closed form (0.01246) |
| `contour_return.py` | walks the contours of the committed T3 build in 1 mm pieces and applies the design's own table of return against scan direction, scaled to each vector's power | the turned hatch comes out at 90° or more from outward everywhere, and at the study's own 4.1 W scaled to 255 W |
| `grid_keepout.py` | builds the two versions of the field-calibration grid from their descriptions, counts the crosses inside the keep-out and the core share each returns; peak temperature under the mark; the uncorrected two-mirror field error over the bars | 113 crosses, as the repo's own test asserts; PR 508's eight and four left-out crosses reproduced; stationary spot 1,252 K against 1,253 K in closed form |
| `pr556_grid_run.py` | runs PR 556's own grid (its code, not mine, from an extracted copy of the branch) through its own supervisor rule and its own simulated controller | the supervisor's rule refuses 25 of 228 marks; the controller accepts all 228, as PR 556's own test asserts |
| `ladder_resolution.py` | Monte Carlo of a focus ladder: line widths read with an error, the focus fitted; the committed ladder against two wider ones | none beyond the 3.3 % width change over ±1 mm, which it prints and which equals the hand value |
| `dump_circle.py` | the S2 power check against the Kentek dump and its Ø6 mm lens: PR 508's Ø10 mm circle with the lens in and out, the README's parked beam, a Ø0.5 mm circle, what the lens's edge takes off center, where a slanted beam lands on a flat target, whether the layout fits the box (the dump's real length against the CAD's levels), and what the dump's calorimeter resolves | a centered beam through the aperture equals the closed form; the lens's steering worked two ways; the focal-length solver inverts the beam-size formula |
| `build_file_checks.py` | three readings of the committed build files: each part's distance from the lens axis against the 15 mm keep-out and the interim 30 mm rule; the laser energy a T3 layer puts into the plate and the layer time the design's heat figure then allows; where hatch ends sit against the contour's path | 666,456 vectors, as the other scripts and the repo's table give; 8,206 J a layer against the design's 8.3 kJ |
| `red_scale.py` | how much shorter a lens made for 1,064 nm is in the guide laser's red, where the red spot then lands on the bed, and where the red beam crosses the dump lens's height (traced through the two-group model, both mirrors), for six glasses and three guide wavelengths | each dispersion formula returns the catalog index n_d to 1e-5; the infrared ray lands at EFL × angle; the trace through one thin lens equals the closed form |
| `pads_seam.py` | the inward rule on PR 508's six commissioning pads, at several hatch angles | none beyond `inward_seam.py`'s |
| `short_marks.py` | marks short enough to be refused as still exposures, per layer, before and after the inward rule, and by hatch angle as committed | 72 and 236 layers against the 84 and 242 that PR 653's review reports with its fuller rule |
| `seam_angles.py` | the hatch angles at which the inward rule's seam misses each gauge section, for the flat and the upright bars | the rule itself on generated hatches: 180, 69, 0 and 0 end pairs a layer at 0°, 30°, 53° and 127° |

Run each with Python 3, numpy and scipy (matplotlib for the figure): `python <script>`; outputs go to `out/`.
`pr556_grid_run.py` also needs a copy of PR 556's `control/` folder; its header says how to make one.
A few figures are printed by a script and not saved under `out/` (F8's ghost irradiances, `field_ghosts.py`).
Hand arithmetic from saved values is marked "my arithmetic" or "my estimate" where it appears.

**An independent recount.** A helper that was given only the inputs (the build file, the rule's text, the beam and
dump geometry) and told not to open this folder wrote its own code and returned the same numbers: 666,456 and
811,753 vectors; 239, 149 and 106 layers and 13,811, 8,483 and 6,036 cut points in the three reduced sections,
none as planned; the seam clear of all three for hatch angles from 39.4° to 140.6°, and from 48.5° to 131.5° with
a 6 mm margin; a 76.25 µm spot and 3.880 mm Rayleigh range, 3.27 % growth at 1 mm; 1.11 and 2.83 MW/cm² at 10 W
behind a 160 and a 100 mm lens; 2.36 mm at the dump lens, 26.6 mm and 144 W/cm² on the target; a 7.2 to 7.3 mm
circle at the lens with 4.7 to 5.5 % of the power through it (for the Y mirror's k of 0.58 to 0.60; F5's 7.2 to
7.8 mm and 1.5 to 5.5 % also cover the X mirror's 0.46 to 0.48); 17 mW outside the aperture for the Ø0.5 mm circle
and up to 0.26 W with the lens 0.5 mm off center. It also compared its turned program with the repo's own
`make_inward`: identical.

## 8. Sources

Makers' documents, each read directly in the maker's own file (or an archived copy of it) unless marked:

- LINOS F-Theta-Ronar 4401-288-000-20 data sheet, Qioptiq/Excelitas, V4 2021.12 and V5 2025.09; Excelitas "Laser
  Material Processing" brochure (the optical-glass and fused-silica lens tables, the thermal focus shift page).
- SCANLAB data sheets, each an archived copy of scanlab.de's own file: "hurrySCAN 25" (06/2002, as archived in
  May 2003), "hurrySCAN 20, hurrySCAN 25" (08/2003, as archived in 2005) and the hurrySCAN family sheet (02/2012);
  and SCANLAB's current hurrySCAN 25 product page. No manual for a 2003 head was found.
- IPG "YLR Series" data sheet (collimators, 10-100 % tunability, 0-50 kHz modulation); "YLR-Series User Guide"
  P21-010078 rev. A, 2012, in a third-party copy (status bit 3, the back-reflection fault and the warranty's
  exclusions; found by a helper, and I read those passages myself).
- Edmund Optics product pages for #29-606 and #21-027 and Edmund's typical-transmission files for NIR II and NIR I
  on fused silica (the pages read by a helper; the two files' numbers read by me).
- Edmund Optics family lists, read directly: "1064nm Laser Line Coated UV Fused Silica Plano-Concave (PCV)
  Lenses" (<https://www.edmundoptics.com/f/PdfExport/39856>) and "YAG-BBAR Coated Plano-Concave (PCV) Lenses"
  (<https://www.edmundoptics.com/f/PdfExport/39896>): diameters, focal lengths, glasses and stock on Dec 29.
- SCHOTT data sheet "N-SF11", read directly (internal transmittance at 1,060 nm 0.999 through 10 mm and 0.998
  through 25 mm; thermal conductivity 0.950 W/(m·K)):
  <https://media.schott.com/api/public/content/78e83df5ca2c4da4ad4490a52c80a146>.
- Kentek "TRAP-IT Laser Beam Dumps Operation Manual", rev. 04/23 (archived copy).
- Laser Components (Kentek's distributor), drawing "LC-ABD-2C" (12/23, V6) and data sheet "Laser beam dumps"
  (12/23, V6), read directly:
  <https://www.lasercomponents.com/fileadmin/user_upload/home/Datasheets/kentek/beam-dumps/lc-abd-2c-beam-dumps-drawing.pdf>,
  <https://www.lasercomponents.com/fileadmin/user_upload/home/Datasheets/kentek/beam-dumps/laser-beam-dumps.pdf>.
  The drawing gives the body (Ø2.75 × 4.50 in., 5.43 in. with fittings, Ø2.00 in. aperture), the 150 W/cm²
  limit, the 1/4 in. BSPP ports and the flows; the data sheet lists the -2CNP as the same dump with no post.
  Kentek's own drawing of the ABD-2CNP was not found.
- SCHOTT N-BK7 data sheet (internal transmittance at 1,060 nm; read by a helper).
- EOS's material data sheet for AlSi10Mg on the M 290 (2017; as-built strength of horizontal bars; read by a
  helper).

Papers (the helper that searched them read each in full text unless marked):

- Thermal focus shift: [Faas et al. 2018](https://doi.org/10.1364/OE.26.026020);
  [Bonhoff et al. 2017](https://www.wlt.de/lim/Proceedings2017/Data/PDF/Contribution31_final.pdf);
  [Goossens et al. 2018](https://lirias.kuleuven.be/retrieve/523828);
  [Thiel et al. 2015](https://www.wlt.de/lim/Proceedings2015/Stick/PDF/Contribution257_final.pdf) (density values
  read off a figure); [Reijonen et al. 2024](https://doi.org/10.1016/j.addma.2024.104180) (abstract only).
- AlSi10Mg parameter sets and pools: [Van der Rest et al. 2025](https://doi.org/10.1016/j.msea.2025.148885);
  [Patel et al.](https://arxiv.org/abs/2105.07920); [Leis et al. 2021](https://doi.org/10.3390/ma14185255).
- Vector ends: [Englert et al. 2022](https://doi.org/10.1016/j.jmatprotec.2021.117331);
  [Martin et al. 2019](https://doi.org/10.1038/s41467-019-10009-2).
- Powder layer depth: Spierings and Levy, SFF Symposium 2009 (calculated);
  [Wischeropp et al. 2019](https://doi.org/10.1016/j.addma.2019.04.019) (abstract only);
  [Jansen et al. 2021](https://doi.org/10.1016/j.jmatprotec.2021.117305).
- Plate at 200 °C: [Van Cauwenbergh et al. 2021](https://doi.org/10.1038/s41598-021-85047-2);
  [Bosio et al. 2021](https://doi.org/10.1007/s11837-020-04523-8).

No publisher PDF is committed here; the links are to the publishers or to open copies.

## 9. Second read by the retry (Dec 29, 03:22 to 04:15 UTC)

The first run ran out of credits at 03:22 UTC, just after its final report. A retry on another model read the
report and checked the items below a second way, without re-running this folder's other scripts. Nothing in
sections 1 to 8 changes. 9.2 adds the Wiegmann's drawing, which makes F7 likely to close.

- **The branch** was fully pushed at 0abba19d, with nothing uncommitted.
- **The 16 PR heads** at 03:24 UTC: every one at the commit the report names (PR 294 499a3a4, 498 fe653cc,
  500 7fdcf98, 504 cf54bf0, 505 59cf1d8, 506 2837a3a, 508 c7437d4, 510 bda5bdc, 511 cc3a034, 517 4395741,
  556 6b4855a, 561 7df1093, 562 85ab455, 564 1edb650, 649 24ce205, 653 43c39a4).
- **Read again on the files:**
  - F1: the seller's words in the README, the note in `pareto/process/README.md`, and A3 in PR 505's
    `procedures/06d-alignment.md` (59cf1d8: "set to infinity", with the method marked as a gap).
  - F3: `focus_ladder`'s five heights, −1 to +1 mm (499a3a4).
  - F5: A35 (#21-027) and its alternate (#21-029) in `shop/out/jan4.csv`, both "can wait: approve by Fri Jan 15".
  - F7: the window at z 167.7 to 172.7 in `cad/out/checks.md` and at 152.0 to 157.0 in
    `process/out/ft1t3-optics.md`, 15.7 mm apart; MK-02e on the Jan 4 list, 26.6 mm tall.
  - F10: MK-09a, c, d, e, f and g on the Jan 4 list.
  - F13: `control/io-list.csv` row H-04 asks for 20 L/min of clean dry air through a filter-regulator; the Jan 4
    list has the tubing ("its purge air") and no filter, regulator or flowmeter for air.
  - F14: PR 556's `calibration.md` step 2 calls `fieldcal.grid_points(5.0, 60.0)` about the plate's center and
    loads it straight to the card, and `config.Scan.y_offset_mm = -30.0` puts the lens axis on the grid's lowest
    node, the one the L is drawn beside.
- **Recalculated** with `retry_checks.py`, written cold from the inputs listed in its header (`out/retry_checks.json`):

| Item | Report | Retry |
|---|---|---|
| Spot and Rayleigh range (5 mm beam, M² 1.1) | 76 µm, 3.88 mm | 76.1 µm, 3.87 mm |
| Spot growth over the committed ±1 mm ladder | 3.3 % | 3.29 % |
| F14: crosses; nodes on the axis; crosses with an arm inside 15 mm | 113; 1; 12 | 113; 1; 12 |
| F14: the L's distance from the lens axis | 2.1 to 4.7 mm | 2.12 to 4.74 mm |
| F5: f −12 mm lens at h 120, peak over Kentek's 150 W/cm² | about 6 (930 W/cm²) | 5.98 (897 W/cm²) |
| F5: the same, by the mean over the beam | 3.1 | 2.99 |
| F5: f −12 mm lens in the window's seat at the CAD's height (z 167.7) | 0.94 | 0.90 |
| F5: in the seat at the optics note's height (z 152.0) | −9 mm needed (0.93) | −12 mm: 1.53; −9 mm: 0.89 |
| Lack-of-fusion sum at 30 and at 60 µm | 0.45 and 0.84 | 0.45 and 0.84 |
| F10: committed rung lines above 50 W nearer than 30 mm to the lens axis | 9 of 18; 12 of 25 | 9 of 18 (the 200 to 400 W lines); 12 of 25 (the 255 to 355 W lines) |
| F10: first-coupons cubes A, B; C; d, e (nearest; share of vectors inside 30 mm) | 30.2 mm; 18.2 mm, all; 24.2 mm, 98 % | 30.2 mm, 0 %; 18.2 mm, 100 %; 24.2 mm, 98 % |
| F10: T3 bar 1 (nearest; share inside 30 mm); bars 2 and 3 | 16 mm, 48 %; outside | 16.1 mm, 48 %; 32.1 and 48.1 mm, 0 % |
| F2: vector-end pairs in bars 1, 2 and 3's reduced sections; vectors after the cut | 13,811, 8,483, 6,036; 811,753 | 13,811, 8,483, 6,036; 811,753 |
| Energy at 255 W, 1.25 m/s, 0.10 mm, 30 µm | 204 J/m | 204 J/m, 68 J/mm³ |

The retry's dump model treats the lens as thin and the beam as a geometric cone, and runs about 4 % under the
report's figures. Every conclusion of F5 stands.

- **F10, one more thing the recount shows:** the rung lines inside 30 mm are each rung's hottest, because both
  programs step the power up toward the lens axis (rung 1's 200 to 400 W lines, rung 2's 255 to 355 W). Under a
  level head the interim rule therefore cuts the top of both power ladders, not a sample of them.
- **Not re-checked by the retry** (no time left in the job): F2's melt at the cut and its 20 % of scan time, F4's
  thermal lens, F7's clipped watts and F13's mirror warm-up. The makers' documents are in 9.1. F2's counts come
  from a model simpler than `backref.make_inward` (cut each hatch line at the foot of the perpendicular from the
  lens axis) and still match exactly.
- **F2's fix, checked by geometry:** for a hatch at angle θ to the bars' axis the seam is the line through the lens
  axis normal to the hatch, which crosses height y at x = −(y + 30) tan θ. It misses bar 1's reduced section
  (|x| ≤ 16, y from −10.5 to −4.5) for |θ| > 39.4°, bar 2's for |θ| > 24.3° and bar 3's for |θ| > 17.3°, up to
  90°. The report's 50° to 60° is inside that range with about 10° to spare.

### 9.1 Makers' documents, read a second time

- **F13:** SCANLAB's hurrySCAN series sheet and product page, as quoted in a fresh search's results (the retry did
  not open the pages; the series PDF it fetched was a page without the table), give, for the 20, 25 and 30,
  "air cooling of the deflection mirrors", clean, filtered air at 20 l/min and Δp < 2 bar, and the 25's 1,500 W
  rating "with air cooling". Water: 5 l/min, Δp < 0.1 bar, p < 4 bar. As the report says.
- **F4:** as quoted in a fresh search's results (pages not opened), DigiKey lists the LINOS 4401-288-000-20 as
  "Optical Glass 1064nm 254mm 20mm", and Excelitas's catalog
  puts it in the 1064 nm table headed "Optical Glass", a family apart from the fused-silica lenses. As the report says.
- **F5:** Laser Components' drawing of the LC-ABD-2C (12/23, V6, read directly): body Ø2.75 in. [69.8 mm], 4.50 in.
  long and 5.43 in. with the fittings (114.3 and 137.9 mm), a Ø2.00 in. aperture, "Maximum damage threshold: 150
  watts/cm²", fittings on 1/4 in. BSPP, 50 psi at most, and 0.94, 2.83 and 5.67 L/min for up to 200, 500 and
  1,000 W. As the report says.

### 9.2 The Wiegmann's lid: its drawing puts it at about the CAD's height (F7)

- **Place:** `cad/out/checks.md`, `cad/ft_model.py` and `cad/vendor/enclosure-frame/ef_saginaw.py` at 499a3a4: the
  lid's inner face 226.5 mm above the box's floor, measured on Saginaw's STEP (an 8 in. body, a formed collar 18 mm
  off the flange, and a door that "stands 27.1 mm proud of the flange"). The box that was bought is the Wiegmann
  SSN4161208.
- **What the maker's drawing shows:** Wiegmann's sales drawing HWDSSN4161208-S
  (<https://hubbellcdn.com/salesdrawings/HWDSSN4161208-S.pdf>; Hubbell's server refuses the runner, so it was read
  through a lab Pi; not committed, as it is marked proprietary) gives an 8.00 in. tub depth and a 9.03 in. overall
  depth. Its section B-B shows the lid as a formed pan on a collar that rises from the tub's flange, like the
  Saginaw's. Both the bottom view and section B-B are drawn to scale (the 9.03 in. scales to 9.03): measured on the
  drawing's lines, the lid's top stands 1.03 in. (bottom view) to 1.08 in. (section B-B) above the tub's rim, 26 to
  27 mm, where the Saginaw's door stands 27.1 mm proud of its flange. With about 1.9 mm of sheet in the back and in
  the lid (14 ga, as the Saginaw's; the Wiegmann's gauge is not on the drawing), the lid's inner face comes to about
  225.5 to 227 mm above the inside floor: **within about 1 mm of the CAD's 226.5 mm.** From the drawing only;
  the box (due about Dec 30) settles it.
- **What follows:** this is the case in F7 where nothing clips: by F7's own sweep (`out/field_ghosts.json`) the
  slide holder's cover as listed (26.6 mm) takes at most 0.01 W of 255 W at the CAD's height and at most 0.5 W
  5 mm lower (`clip_as_ordered_on_a_lower_lid`), so the drawing makes F7's costly branch unlikely. The dump's
  lens stays where F5 puts it for the CAD's height: −12 mm, Ø8 or Ø9 mm, in the window's seat.
- **Smallest fix:** unchanged from F7: read the lid's inner face off the box the day it arrives and put it in the CAD
  before MK-02e is ordered and MK-10a is made. If it is within a few millimeters of 226.5 mm, order as drawn.
- **Rating:** F7 stays should-fix until the box is measured; on the drawing, it is likely to close.
- **Correction:** the first version of this section (77bdeef4, 6273fb9f) said the lid was probably 20 to 24 mm
  lower. That came from reading the drawing's text, which gives the tub's depth but not the collar. The section
  view, read at 03:36 UTC, shows the collar. The retry's comment on issue 662 was corrected at the same time.

### 9.3 For the other audits, from the Wiegmann's drawing

- **Frame and box:** the lid is 14.19 × 10.38 in. on a 16.00 × 12.00 in. tub, on a collar like the Saginaw's
  (whose opening is 9.50 × 13.50 in. in the CAD): check the Wiegmann's opening against the deck and the build
  module. It hangs on a 13 in. continuous hinge, where the Saginaw has two concealed hinges, so check the door's
  swing against the beam tube's lens collar again (the CAD opens the Saginaw's door 21° and notes that at 26° its
  camera port meets the collar). Four hold-down clamps and a hasp; four external mounting feet. The wall thickness
  is not on the drawing; the listed 24 lb suggests sheet about 2 mm thick (an estimate).
