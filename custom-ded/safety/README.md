# Safety of the custom copper DED routes in CB 154

For [issue 469](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/469) (custom copper DED study,
PR 471). Routes: laser powder DED (1070 nm IR fiber at 0.5-2 kW, 450 nm blue diode at 0.2-1 kW, 515 nm green),
arc wire or powder DED (TIG, pulsed MIG/CMT, PTA), on a gantry in an enclosure or on the lab's UR12e cobot.

This builds on the PR 245 survey (`equipment/printer-survey/ded-options.md`), whose section 8 covers beryllium and
nickel, and on the desktop LPBF safety work in this repo (PR 266 and PR 294, branch `claude/desktop-lpbf-fast-track`,
folders `desktop-lpbf/pareto/safety/` and `desktop-lpbf/fast-track/day0/`), whose sourced prices and CB 154 facts are
reused here. **It is a screening study for design choices. BYU's Laser Safety Officer (LSO), EHS and Fire Marshal
have not seen it, and their evaluation decides.** Every number has a source, a script in this folder, or the label
"estimate".

## Answer first

1. **Every laser route has to be a Class 1 machine in CB 154.** At 1 kW IR the direct beam past the focus stays
   above the eye MPE for 71-118 m, and so does its mirror image off polished copper (70-117 m). At 500 W blue the
   figures are 47-88 m (75-141 m on the 10 s basis) and 35-65 m. The convex melt pool and the powder still
   reach 0.7-5.6 m and 1.6-2.1 m. The beam and mirror zones are about ten times the size of the room (about
   8 x 10 m), and the pool's glints cross much of it. So either the beam is fully enclosed with interlocks
   (Class 1), or the whole room becomes a laser-controlled area that the atomizer and LPBF users can't enter
   without eyewear. A gantry inside a sealed steel argon box is Class 1 almost by construction.
   A laser head on the UR12e can point anywhere, so it needs a walk-in cell with a roof, which costs about twice as
   much ([`laser_hazard.py`](laser_hazard.py), [`out/laser_hazard.md`](out/laser_hazard.md)).
2. **Eyewear and windows are wavelength-specific.** For eyewear, the full beam in the pupil needs OD 5.7 at 1 kW
   IR (10 s) and OD 5.7-6.1 at 500 W blue (0.25-10 s). Buy OD 7+ at 1070 nm and OD 6+ (7 if available) at
   445-455 nm. IR eyewear is designed to pass visible light, so it does nothing at 450 nm or 515 nm. A window in a
   Class 1 enclosure is rated against the 30 000 s limit; blue light is photochemically hazardous there, with a
   limit 50 times lower than at 1070 nm. A window 0.3 m from the pool needs OD 2.5 (IR 1 kW) or OD 3.9 (blue
   500 W) for the pool's glints, and OD 5.2 or 6.1 if the mirror return off a flat substrate can reach it. Use a
   camera behind a small rated window instead of a large window.
3. **Back reflection from copper is a machine-design problem, not only a safety one.** Polished copper reflects
   0.973 of 1070 nm light (0.54 at 450 nm). Square to the beam, the return goes straight back up the head: about
   810 W onto a 400 µm fiber core at 1 kW with 3 mm defocus (CuDED-1's 50 µm fiber is not yet run). A 1° tilt still leaves about 225 W. The design needs a
   head tilt of 3-6°, a rough or oxidized start surface, a power ramp at start, a return photodiode that trips the
   laser, and the laser maker's back-reflection protection. With those, what is left is the convex pool's
   return: about 4-12 W into the head at 1 kW IR, and 4-14 W at 500 W blue.
4. **Nickel-bearing fume decides the exhaust.** CuNi and NAB fume carries nickel, which NIOSH treats as a
   carcinogen with a REL of 0.015 mg/m³. Against the REL, every route needs about 97-99.9 % of its fume caught at
   the source: 99.6-99.9 % for CuNi 70/30. Room ventilation alone can't do it ([`gas_fume.py`](gas_fume.py)).
   Laser DED: a sealed chamber exhausted through a spark arrestor and HEPA to the building exhaust. Arc: a ventilated enclosure or a hood of
   150-800 CFM plus torch extraction. CB 154 (about 7,300 ft³, 9 ft ceiling) is below OSHA's 10,000 ft³ and 16 ft
   thresholds, so welding there needs local exhaust per 1910.252(c)(3), or 2,000 CFM of general ventilation per
   welder. Powder goes through the room's glovebox, with a combustible-dust vacuum, P100 or PAPR, and a Class D
   extinguisher. The no-beryllium rule stands.
5. **Argon: keep the big inventory out of the room and the people out of the argon.** In CB 154 (206 m³), one
   size-300 cylinder released leaves 20.0 % O₂ and two leave 19.1 %. A 180 L liquid cylinder leaves 12.3 %
   (6.4 % if it pushes out unmixed air). In the 37 m³ containment enclosure, one cylinder gives 16.6 %. Install a
   fixed O₂ monitor with alarms at 19.5 % and 18 % and a relay that closes the argon supply. Duct purge gas to the
   building exhaust. Never enter an argon-purged enclosure.
6. **A cobot carrying a Class 4 laser or an arc is not a collaborative application.** Power and force limiting
   protects against contact, not against a beam or an arc that injures from meters away. Guard the cell like an
   industrial robot cell: walls, an interlocked door, and a scanner or light curtain that stops the robot and cuts
   the beam or arc.
7. **Approvals.** Utah has enforced the 2024 IFC since 2026-07-01. Its section 319 puts a lab-built AM machine that
   uses inert gas or metal powder through a field evaluation (UL 2011) and an operational permit, estimated at
   $2,500-20,000 and weeks (`desktop-lpbf/pareto/safety/README.md`). Ask the Fire Marshal whether a wire-arc machine
   on argon counts.

### What each route needs, and what the controls cost

Costs are from [`controls-cost.csv`](controls-cost.csv) via [`cost_rollup.py`](cost_rollup.py)
([`out/cost_rollup.md`](out/cost_rollup.md)), rounded to $500. "Equipment" is what the lab buys. "Facility and
approval" covers the field evaluation, the exhaust duct and a welding circuit, all of which are estimates. Low assumes the
room's glovebox, vacuum and Class D extinguisher can be shared.

| Route | What it needs to be safe in CB 154 | Equipment | Facility and approval | Total |
|---|---|---|---|---|
| IR laser powder DED, gantry in a sealed argon box | Class 1 steel enclosure with interlocked doors, key switch, E-stop, emission lamp; camera or OD 6+ window at 1070 nm; OD 7+ eyewear for service; head tilt, return photodiode, power ramp; HEPA exhaust ducted out; glovebox powder handling; O₂ monitor | $15,500-51,500 | $5,500-32,000 | $21,000-83,500 |
| Blue (or green) laser powder DED, same box | Same, with eyewear and windows rated at 445-455 nm (515 nm); IR-rated items don't count | $15,000-51,500 | $5,500-32,000 | $20,500-83,500 |
| Laser head on the UR12e | A walk-in Class 1 cell with a roof and an interlocked door, a scanner, robot safety I/O tied to the laser shutter, plus everything above | $33,500-86,500 | $5,500-32,000 | $39,000-118,500 |
| Arc wire DED (TIG, CMT), gantry | Ventilated enclosure with shade 10-12 filter windows, screens, arc interlock into the source's external stop, hood or torch extraction with HEPA, its own welding circuit, O₂ monitor | $8,000-26,500 | $7,500-42,000 | $15,500-68,500 |
| Arc wire DED (CMT) on the UR12e | Screened cell (as at Mines), scanner or light curtain, torch extraction, welding circuit, O₂ monitor | $9,000-26,500 | $7,500-42,000 | $16,500-68,500 |
| PTA powder DED, gantry | Arc controls plus the powder-handling set | $11,500-50,000 | $7,500-42,000 | $19,000-92,000 |

**What drives the ranges:**
- **The approval and the duct.** The field evaluation ($2,500-20,000) and the exhaust duct ($3,000-12,000) are
  estimates until the Fire Marshal and Facilities answer.
- **Shared kit.** The low end assumes the room's glovebox, vacuum and Class D extinguisher can be shared.
- **For the laser routes:** whether the enclosure walls are bought or built.
- **For the arc routes:** whether CB 154 gets a new circuit.

**Comparison.** A laser on the cobot costs about $18,000-35,000 more in controls than the same laser on a gantry
in a box, because of the walk-in cell and the scanner.

The laser source and the arc power source come with their own built-in protections (a laser's key, shutter and
remote interlock connector; a welding source's voltage limits). They are not counted here.

## Hazard table

Severity: **H** = can kill, blind or burn down the room; **M** = serious injury or illness; **L** = minor.

| # | Hazard | Routes | Severity | Main control | Cost (lines in `controls-cost.csv`) |
|---|---|---|---|---|---|
| 1 | Direct beam and mirror return off copper (NHZ 22-264 m) | laser | H | Class 1 enclosure, interlocks, no line of sight; camera viewing | $3,000-8,000 box (LZ-01) or $20,000-40,000 cell (LZ-02); $1,500-3,500 interlocks (LZ-04) |
| 2 | Glints off the convex pool and powder (NHZ 0.5-12.5 m) | laser | H | Rated windows or camera; eyewear for service | $250-1,500 (LZ-03); $360-870 eyewear (LZ-06/07) |
| 3 | Wrong-wavelength eyewear (IR glasses at 450 nm) | blue, green | H | Eyewear labeled for each wavelength; no IR glasses where blue runs | in LZ-07 |
| 4 | Back reflection into the fiber and head (up to ~0.97 P on flat Cu) | laser (IR worst) | M (machine), H if the fiber burns open | 3-6° tilt, rough start surface, power ramp, return photodiode trip, laser's back-reflection option | $500-1,500 (LZ-08) + vendor option |
| 5 | Fire from the beam (≥10 W/cm² out to 2.7 m at 1 kW) and hot spatter | laser, arc | H | All-metal enclosure, nothing combustible inside, thermal switches, Class D and ABC extinguishers, hot-work rules | $200-500 (LZ-11), $0-920 (PW-03) |
| 6 | Skin burns from the direct beam (skin NHZ 5-10 m at 1 kW IR / 500 W blue) | laser | M | Enclosure; no hands in the cell with the beam armed | in LZ-01/04 |
| 7 | Arc UV, blue light and IR (eyes, skin) | arc, PTA | M | Enclosure windows shade 10-12, screens, helmets | $3,000-11,000 (AR-01/02/03) |
| 8 | Electric shock from the welding circuit; overloaded room supply | arc, PTA | H | Source to IEC 60974-1, frame grounded (OSHA 1910.254), dedicated circuit, lockout | $2,000-10,000 (AR-06) |
| 9 | Ni, Cu, Mn fume (Ni carcinogen, REL 0.015 mg/m³) | all | M (chronic) | Sealed chamber or ventilated enclosure, 97-99.9 % capture, HEPA, duct out; for arcs, local exhaust per OSHA 1910.252(c)(3) | $3,000-12,000 (GS-03) + $2,500-8,000 arc extraction (AR-04) |
| 10 | Combustible metal fines and filter condensate (Al-bearing NAB, fine Cu and Ni) | powder routes | H | Glovebox transfer, bonding, listed vacuum, wet-out or passivate fines, Class D | $2,000-21,000 (PW-01/02/06) |
| 11 | Inhaled powder during loading, cleaning and filter changes | powder routes | M | Glovebox; P100 or PAPR; respirator program with BYU RMS | $1,700-3,000 (PW-04/05) |
| 12 | O₂ depletion from argon (liquid cylinder in the room: 12.3 % O₂) | all | H | Liquid supply outside the room or monitored; O₂ monitor with supply shutoff; duct purge gas out; never enter purged enclosures | $1,600-3,600 (GS-01/02) |
| 13 | Robot strikes; robot carrying a beam or arc toward a person | cobot | H | Not collaborative: walls, interlocked door, scanner tied to robot stop and laser shutter or arc stop | $3,000-6,000 (RB-01) + cell |
| 14 | Beryllium (BeCu feedstock) | all | H | Prohibited in CB 154 (PR 245 survey section 8) | $0 |
| 15 | Hot parts and build plates | all | L | Gloves, hot-surface labels, cool-down before opening | in AR-07 |
| 16 | Code status of a lab-built machine (IFC 2024 section 319) | all | (admin) | Field evaluation, operational permit | $2,500-20,000 (AP-01) |
| 17 | Chilled-water leak onto the laser, welding source or wiring | all | M | Drip trays, a leak sensor wired into the interlock, hoses routed below electrical parts | $200-500 (EL-01) |

## 1. Laser (ANSI Z136.1-2022, Z136.9)

ANSI Z136.1 is the user standard; Z136.9 applies the same hazard evaluation and control measures to laser use in
manufacturing. Both are paywalled. The formulas below are the ones the university laser manuals reproduce (NIU
Laser Safety Manual 2023, https://housing.niu.edu/policies/_pdf/laser-safety-manual23.pdf), and they agree with ICNIRP's
2013 laser guidelines (https://doi.org/10.1097/HP.0b013e3182983fd4). [`laser_hazard.py`](laser_hazard.py) has the inputs.

### 1.1 MPE

| Wavelength | Eye 0.25 s | Eye 10 s | Eye 30 000 s | Skin 0.25 s | Skin 10 s and longer | Class 1 limit (t > 100 s) |
|---|---|---|---|---|---|---|
| 1070 nm | 12.7 mW/cm² | 5.06 mW/cm² | 5.0 mW/cm² | 15.6 W/cm² | 1.0 W/cm² | 1.92 mW |
| 515 nm | 2.55 mW/cm² | 1.01 mW/cm² | 1.0 mW/cm² | 3.11 W/cm² | 0.20 W/cm² | 0.385 mW |
| 450 nm | 2.55 mW/cm² | 1.0 mW/cm² (photochemical) | 0.10 mW/cm² (photochemical) | 3.11 W/cm² | 0.20 W/cm² | 0.038 mW |

Z136.1 uses 0.25 s for accidental viewing of a visible beam (the aversion response), 10 s for IR, and 30 000 s for
a working day of intended viewing, which is the basis for a window in a Class 1 enclosure. The Class 1 limits
reproduce IEC 60825-1:2014 (1.95 mW at 1070 nm). Skin limits are 5 times higher at 1070 nm (C_A = 5).

### 1.2 Nominal hazard zones

The NHZ headline is on the 10 s basis at 1070 nm and the 0.25 s basis at 450/515 nm, with the 10 s figure in
brackets. Ranges run from a wide head (cone 0.10-0.15 rad) to a narrow one (0.06-0.08 rad). The full table is in
[`out/laser_hazard.md`](out/laser_hazard.md) and every row is in [`out/laser_hazard.csv`](out/laser_hazard.csv).

| Source | Direct beam past focus | Mirror return, flat polished Cu | Convex pool (5-15 % in a 45-10° cone) | Diffuse (powder, oxide) | Skin, direct (10 s) |
|---|---|---|---|---|---|
| IR 0.5 kW | 50-84 m | 49-82 m | 0.5-3.9 m | 1.5 m | 3.6-6.0 m |
| **IR 1 kW** | **71-118 m** | **70-117 m** | **0.7-5.6 m** | **2.1 m** | 5.1-8.5 m |
| IR 2 kW | 100-167 m | 99-165 m | 1.0-7.9 m | 3.0 m | 7.2-12.0 m |
| Blue 0.2 kW | 30-56 m [48-89] | 22-41 m | 0.5-3.5 m [0.7-5.6] | 1.0 m [1.6] | 3.4-6.4 m |
| **Blue 0.5 kW** | **47-88 m [75-141]** | **35-65 m** | **0.7-5.6 m [1.2-8.9]** | **1.6 m [2.5]** | 5.4-10.1 m |
| Blue 1 kW | 67-125 m [106-199] | 49-92 m | 1.0-7.9 m [1.6-12.5] | 2.2 m [3.6] | 7.6-14.3 m |
| Green 1 kW | 100-167 m [159-264] | 77-128 m | 1.0-7.9 m [1.6-12.5] | 2.5 m [4.0] | 11.4-19.0 m |

- **Copper's reflectivity.** Polished copper at room temperature reflects 0.973 at 1070 nm, 0.588 at 515 nm and
  0.538 at 450 nm. These come from the optical constants of Johnson and Christy (1972),
  https://doi.org/10.1103/PhysRevB.6.4370, via refractiveindex.info. So the mirror return off a bare or
  freshly machined substrate is nearly as hazardous as the direct beam, and more so at 1070 nm than at 450 nm.
  This is the case at first light, before a pool forms, and when the beam crosses a smooth solidified track.
- **The pool.** A convex melt pool spreads its specular share over a cone, so its NHZ falls to meters. Our
  estimate for that share is 5-15 % of the beam, spread over a 10-45° half-angle. Diffuse light off powder and
  oxide reaches 1-4 m.
- **The comparison.** Blue at 500 W has a direct-beam NHZ similar to IR at 1 kW: the visible MPE is lower, but the
  power is half.

### 1.3 Eyewear and windows

**Eyewear.** The OD needed is log10(H0/MPE), with the full beam in a 7 mm pupil:

| | IR 0.5 / 1 / 2 kW | Blue 0.2 / 0.5 / 1 kW | Green 1 kW |
|---|---|---|---|
| OD for the full beam in the pupil | 5.4 / 5.7 / 6.0 | 5.3 / 5.7 / 6.0 (10 s: 5.7 / 6.1 / 6.4) | 6.0 (6.4) |
| OD for stray light at 1 m (worst of pool and diffuse) | 1.2 / 1.5 / 1.8 | 1.1 / 1.5 / 1.8 | 1.8 |
| Buy | OD 7+ at 1070 nm: Thorlabs LG1 (OD 7+, EN 207 D LB6 + IRM LB7 at 950-1080 nm, $217.47) or Phillips Safety NDY (OD 10+ at 990-1100 nm, $145-160, [Phillips](https://www.phillips-safety.com/prescription-laser-glasses)) | OD 6+ at 445-455 nm: Phillips Safety AKP (OD 6+ at 190-532 nm, $90-135, same page) | OD 6-7 at 515 nm (AKP covers 515 nm at OD 6+) |

- **Damage resistance matters as well as OD.** At 1 m, the mirror return of a 1 kW IR beam off flat copper is
  still about 69 W/cm². That needs at least EN 207 D LB5. Eyewear is for stray light during service; it doesn't
  replace the enclosure.
- **Why IR eyewear does not protect at 450 nm.** Eyewear for 1070 nm uses an absorber whose band sits in the near
  IR, and it is made to pass visible light so the wearer can see. LG1, for example, transmits 59 % of visible
  light (desktop-lpbf safety kit). It has no rated OD at 450 nm or 515 nm, and a lens that passes most visible
  light can't hold back a beam that needs OD 6. A blue beam goes through it nearly as if no glasses were worn. Blue eyewear is an orange filter rated at 445-455 nm, and green eyewear is a red or magenta
  filter rated at 515-532 nm. If both sources share the room, use dual-rated filters, which pass less light. In
  any case the label must name every wavelength in use.

**Viewing windows in a Class 1 enclosure.** A window is rated against the Class 1 limit (30 000 s) at the
distance it sits from the pool. Values for a window 0.3 m away:

| Window sees | IR 1 kW | Blue 0.5 kW |
|---|---|---|
| diffuse light only | OD 1.7 | OD 2.9 |
| glints off the convex pool (15 % into 10°) | OD 2.5 | OD 3.9 |
| the mirror return off a flat substrate | OD 5.2 (765 W/cm² on the window) | OD 6.1 (119 W/cm²) |
| the direct beam (robot fault) | OD 5.2 (786 W/cm²) | OD 6.3 (221 W/cm²) |

- **A gantry that only fires down.** The window can sit outside the specular path, where it sees only glints and
  diffuse light (OD ≥ 3 at 1070 nm, ≥ 4.5 at 450 nm, with margin).
- **A robot can aim at the window.** Anything the beam can reach must then be a guard tested to IEC 60825-4. No
  plastic window holds hundreds of W/cm² for long.
- **Use a camera instead.** A melt-pool camera behind a small rated window (OD 6+ at the process wavelength) is
  cheaper than a large window and lets nobody look in during the process (LZ-03).
- **Window materials.** Each kind has a different job:
  - absorbing polycarbonate or acrylic: cheap, but with a low damage threshold, so only for glints and diffuse
    light. Phillips Safety's HT-YAG acrylic is OD 6+ at 1064 nm for $1.58-3.15 per square inch
    ([Phillips](https://phillips-safety.com/shop/laser/laser-safety-windows/acrylic-laser-window/ht-yag-laser-protective-acrylic-sheet-pale-green/));
  - absorbing or coated glass filters: they take more heat (estimate);
  - a clear sacrificial cover on the process side, which keeps spatter and condensate off the filter and is
    swapped when it fogs (estimate);
  - a steel shutter for anything the robot could aim at.
- **One window for both IR and blue.** Laservision's gold polycarbonate window LV-LSW-P5P21 (12 x 12 in, $246)
  is rated OD 10+ at 180-460 nm, OD 9+ at 1055-1065 nm and OD 8+ at 1065-1075 nm
  ([Newport](https://www.newport.com/p/LV-LSW-P5P21-12X12)). That covers both the blue and the IR route for
  glints and diffuse light. It is a polycarbonate filter, not a guard: keep the beam and its mirror return from
  reaching it.

### 1.4 Class 1 enclosure or laser-controlled area; interlocks

- **Class 1 enclosure (recommended for every laser route).** The beam stays inside an interlocked housing, and
  nothing above the Class 1 limit can get out. In normal operation the room is not a laser-controlled area, and
  the atomizer and LPBF work can go on beside it. 21 CFR 1040.10(f) lists the engineering features for a Class 4
  product. It binds manufacturers, and a lab-built machine should copy it anyway:
  - an interlock on each removable part of the housing;
  - a remote interlock connector;
  - key control;
  - an emission indicator that lights before emission starts;
  - a beam attenuator or shutter;
  - manual reset after an interlock trip or a power loss over 5 s.

  The same list appears in the Stanford and Northwestern laser manuals and in the LPBF source log
  (`desktop-lpbf/notes/2026-11-20-safety-sources.md`). Add an E-stop at the operator position. Use guard-locking
  door switches that stay locked until the beam is off and the shutter is closed. The interlock chain should be at
  least PL d, the robot's own level, and both the robot stop and the laser shutter should be wired into it.
- **Laser-controlled area (only for service and alignment).** It needs a DANGER sign and a lit "laser in use" sign
  at every door, entry controls, eyewear for everyone inside, a rated curtain (LZ-10), and a written alignment
  procedure.
  - An open laser cell would need the whole of CB 154 to be the controlled area. The pool's glints alone reach
    5.6-7.9 m at 1-2 kW IR, and 12.5 m at 1 kW blue on the 10 s basis.
  - Z136.1 requires an LSO wherever Class 3B or 4 lasers are used, and university programs register each one
    (Stanford and Northwestern manuals, via the LPBF source log). A home-built machine "must be classified per the
    requirements of the ANSI Z136.1 standard" (Northwestern, same log).
- **Ask the maker of any machine bought for this:** Is it certified Class 1? What windows does it have? Is the
  interlock chain rated, and to what PL? This is question 7 of the PR 245 survey.

### 1.5 Fire

- **How far the beam ignites.** At 1 kW IR the direct beam stays above 10 W/cm² for 2.7 m past the focus, and
  above 2 W/cm² for 5.9 m. At 500 W blue the figures are 1.4 m and 3.2 m. The mirror return off copper is almost
  as strong. Both thresholds are LSO rules of thumb (estimate).
- **What that means for the enclosure.** Paper, cloth, plastic curtains, cable insulation and wood inside it, or
  in line of sight of a gap, will ignite. Make the interior all metal and fire-rated, and put thermal switches on
  the skin where a stray beam could land (LZ-11).
- **What else burns.** Copper powder in an inert chamber isn't the main fire risk. Condensate fines on the filter,
  and aluminum in NAB, are; they are covered in section 3. Keep a Class D extinguisher at hand.

### 1.6 Back reflection into the head and fiber

[`laser_hazard.py`](laser_hazard.py) section 3 models the head as a 100 mm collimator and a 200-250 mm focusing
lens, fed by a 200-600 µm fiber (estimate). It tracks how much reflected light re-enters the head's acceptance cone
and how much is imaged back onto the fiber core.

| Case (1 kW IR) | Into the head | Onto the core |
|---|---|---|
| flat polished Cu, square to the beam, at focus | 973 W | 973 W |
| same, 3 mm defocus | 973 W | 809 W |
| tilted 1°, 3 mm defocus | 295 W | 225 W |
| tilted 3° or more | 0 W (it misses the cone) | 0 W |
| convex pool, 15 % into 10°, square (narrow / wide head) | 4 / 12 W | 4 / 9 W |
| diffuse | about 1 W | small |

- **The worst case is a flat surface square to the beam.** A cold, polished copper substrate at first light, or a
  smooth solidified layer, sends almost the whole beam back. Defocus alone doesn't help much.
- **Blue and green.** At 500 W blue the flat case returns 269 W, because copper reflects less at 450 nm. Diode
  lasers have no gain fiber to amplify the return, but the connector and fiber end still absorb it (estimate).
- **What the design must add:**
  1. **Tilt.** Tilt the head (or the part) 3-6° from normal to the surface. The tilt must at least equal the
     head's focusing half-angle: 1.7-2.9° for the IR heads modeled, and 2.3-4.3° for the blue ones. Real heads
     have larger clear apertures and a nozzle that re-reflects light, so add margin.
  2. **Start surface.** Start on a grit-blasted, oxidized or steel start tab, never on polished copper.
  3. **Power ramp.** Ramp power over the first 50-200 ms while the pool forms (estimate), and skip full-power
     dwells on smooth tracks.
  4. **Return monitor.** Fit a return photodiode in the head (a pick-off at the beam splitter or a filtered diode
     viewing the collimator). It trips the laser through the interlock when the return exceeds a set level, for
     example twice the steady pool value for more than 1 ms (estimate).
  5. **The laser's own protection.** Buy the laser with its back-reflection protection: a return sensor or
     isolator, and core and cladding return limits in writing. IPG lists "back reflection protection" for its
     high-power fiber lasers
     ([IPG](https://www.ipgphotonics.com/products/lasers/industrial-cw-fiber-lasers/high-power-fiber-lasers)) but
     publishes no limit. The LPBF fast track also proposed asking IPG for these limits (`desktop-lpbf` notes).
  6. **Cooling.** Water-cool the fiber connector and the nozzle; they take the cladding and stray return.
- **What fiber lasers usually offer (general vendor practice, estimate; confirm per model):**
  - an internal return-power monitor that shuts the laser down above a threshold;
  - cladding-light strippers that dump returned cladding light as heat;
  - for single-mode or high-brightness lasers, a free-space isolator at the collimator or a fiber-to-fiber
    coupler, which keeps the return out of the gain fiber.

  None of these makes a mirror-like copper return harmless. They trip the laser or survive it, so the head-side
  measures above are still needed.
- **Process, not only safety.** The same physics is why IR at ≤ 1 kW struggles with pure Cu, and why blue is
  preferred for it (PR 245 survey section 2).

## 2. Arc DED (TIG, pulsed MIG/CMT, PTA)

**Radiation.** An open arc emits UV (UV-C to UV-A), intense blue light and IR. The UV causes photokeratitis
("arc eye") and skin erythema.
- **The limit.** The ACGIH TLV and the ICNIRP limit for actinic UV (180-400 nm) are both 3 mJ/cm² effective in a
  day. The allowed time is 0.003 J/cm² divided by the effective irradiance (Alaska Department of Labor UV data
  sheet, https://labor.alaska.gov/lss/pads/uv.htm; ICNIRP 2004, https://doi.org/10.1097/00004032-200408000-00006).
- **Measured arcs.** At 500 mm, the measured effective irradiance allows:
  - 3.3-33 s a day for GTAW of aluminum, at 0.10-0.91 mW/cm² (Nakashima et al. 2016,
    https://doi.org/10.2486/indhealth.2015-0141);
  - 0.23-5.9 s a day for GMAW of mild steel at 100-350 A (Nakashima et al. 2016,
    https://doi.org/10.1539/joh.16-0065-OA).
- **At 1 m** (inverse square, estimate), that is roughly 13-130 s for TIG and 1-24 s for MIG. Anyone in the room
  without a screen gets a day's dose within a minute.
- **Blue light.** The retinal (blue-light) hazard rises with current.

**Shade numbers by current (OSHA 29 CFR 1910.133(a)(5), minimum shade):**

| Process | Current | Minimum shade |
|---|---|---|
| GTAW (TIG) | < 50 A | 8 |
| GTAW (TIG) | 50-150 A | 8 |
| GTAW (TIG) | 150-500 A | 10 |
| GMAW (MIG, pulsed MIG, CMT) | < 60 A | 7 |
| GMAW (MIG, pulsed MIG, CMT) | 60-160 A | 10 |
| GMAW (MIG, pulsed MIG, CMT) | 160-250 A | 10 |
| GMAW (MIG, pulsed MIG, CMT) | 250-500 A | 10 |
| Plasma arc welding (PTA) | < 20 A | 6 |
| Plasma arc welding (PTA) | 20-100 A | 8 |
| Plasma arc welding (PTA) | 100-400 A | 10 |
| Plasma arc welding (PTA) | 400-800 A | 11 |

OSHA adds: "start with a shade that is too dark to see the weld zone", then go lighter but never below the minimum
(https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.133). Copper DED runs at roughly 120-250 A
(estimate), so plan on shade 10-12 for windows and helmets.

**Curtains and windows.**
- **Screens are required.** OSHA 1910.252(b)(2)(iii) requires noncombustible or flameproof screens or shields to
  protect people near the arc, with air circulation at floor level
  (https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.252).
- **What a curtain does and doesn't do.** Transparent welding curtains to ISO 25980:2023 protect passers-by from
  "harmful levels of optical radiation and spatter". They are "designed to be used at a distance from the arc of
  at least 1 m" and are "not intended to replace welding filters". They are also "not applicable to protection
  against laser radiation, for which ISO 19818-1 applies" (https://committee.iso.org/standard/80881.html?browse=ics).
- **On a gantry.** Use a sheet-metal enclosure with a shade 10-12 filter window or a camera.
- **On the cobot.** Screen the cell on all sides people can reach.

**Electrical safety of the welding source.**
- **Voltage and grounding.** OSHA 1910.254(b)(3) caps no-load voltage: 80 V AC for manual and 100 V AC for
  automatic welding, and 100 V DC for both. The frame must be grounded (1910.254(c)(2)), and the work lead firmly
  attached to the work (1910.254(d)(2)) (https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.254).
- **The source.** Buy one built to IEC 60974-1 with the "S" mark: no-load voltage below 48 V rms AC or 113 V peak
  DC, for use where the shock risk is higher (TWI,
  https://www.twi-global.com/technical-knowledge/faqs/faq-how-do-i-know-that-an-arc-welding-power-source-is-safe-for-welding-in-damp-conditions).
  Keep its covers on. Bond the gantry and the build plate to the work return, not to the building's conduits:
  1910.254(c)(2)(ii) forbids conduits as a return path. OSHA 1910.254(c)(3)(i) requires a disconnecting switch at
  or near each machine; lock it out before touching the torch or the wire feeder.
- **Power supply.** CB 154's 30 kVA transformer has about 8 kVA (~11 A per phase at 400Y/231 V) left after the
  atomizer (`desktop-lpbf/fast-track/day0/cb154-facility.md`, from sheet E1.0). A 300 A TIG source such as the
  Miller Dynasty 400 draws 36 A per phase at 208 V three-phase (300 A at 60 % duty, 13.1 kVA,
  [spec sheet](https://www.weldersupply.com/Content/files/ProductPDFs/Dynasty400SpecSheet.pdf)). An arc route
  therefore needs a new circuit (AR-06), and must not run from an extension cord or a shared receptacle.
- **High-frequency arc starting (TIG, PTA).** It can upset nearby electronics: the laser controllers, the
  atomizer's PLC and the Pis. Use lift-arc or shielded HF starting, and keep the cables short (estimate).

**Ozone and NO₂.** The arc's UV makes ozone and nitrogen oxides near the arc. OSHA's ozone PEL is 0.1 ppm, and NO₂
has a ceiling of 5 ppm (OSHA annotated Table Z-1, https://www.osha.gov/annotated-pels/table-z-1). The same
extraction that catches the fume handles them.

## 3. Fume and powder

**Exposure limits (8 h TWA):**

| Agent | OSHA PEL | NIOSH REL | ACGIH TLV | Source |
|---|---|---|---|---|
| Copper fume | 0.1 mg/m³ | 0.1 mg/m³ | 0.2 mg/m³ | [NIOSH](https://www.cdc.gov/niosh/npg/npgd0151.html), [TLV](https://www.osha.gov/chemicaldata/1031) |
| Copper dusts and mists | 1 mg/m³ | 1 mg/m³ | 1 mg/m³ | [NIOSH](https://www.cdc.gov/niosh/npg/npgd0150.html), [TLV](https://www.osha.gov/chemicaldata/1030) |
| Nickel metal and insoluble compounds | 1 mg/m³ | 0.015 mg/m³ (potential carcinogen) | 1.5 mg/m³ elemental, 0.2 mg/m³ insoluble compounds (inhalable) | [NIOSH](https://www.cdc.gov/niosh/npg/npgd0445.html), [TLV](https://www.osha.gov/chemicaldata/509) |
| Manganese fume and compounds | 5 mg/m³ ceiling | 1 mg/m³ TWA, 3 mg/m³ STEL | 0.02 mg/m³ respirable, 0.1 inhalable | [NIOSH](https://www.cdc.gov/niosh/npg/npgd0379.html), [TLV](https://www.osha.gov/chemicaldata/501) |
| Aluminum welding fume / respirable dust | none for fume; 5 mg/m³ respirable dust | 5 mg/m³ | 1 mg/m³ respirable (not confirmed) | [NIOSH fume](https://www.cdc.gov/niosh/npg/npgd0023.html), [NIOSH dust](https://www.cdc.gov/niosh/npg/npgd0022.html) |
| Iron oxide fume | 10 mg/m³ | 5 mg/m³ | 5 mg/m³ respirable | [NIOSH](https://www.cdc.gov/niosh/npg/npgd0344.html), [TLV](https://www.osha.gov/chemicaldata/206) |
| Chromium (VI), for CuCrZr | 5 µg/m³ (action level 2.5) | 0.2 µg/m³ | 0.2 µg/m³ | [OSHA 1910.1026](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1026), [TLV](https://www.osha.gov/chemicaldata/537) |
| Ozone (arcs) | 0.1 ppm | 0.1 ppm ceiling | 0.05-0.10 ppm by workload | [NIOSH](https://www.cdc.gov/niosh/npg/npgd0476.html), [TLV](https://www.osha.gov/chemicaldata/9) |
| Beryllium | 0.2 µg/m³ | | | [OSHA 1910.1024](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1024); prohibited here |

ACGIH values are as OSHA's Occupational Chemical Database quotes them, with their adoption years on those pages.
The current TLV booklet is paywalled, so EHS should confirm the values before design.

**How much fume, and how much must be caught.** [`gas_fume.py`](gas_fume.py) part B uses these fume formation rates:

| Route | Fume formation rate used (low-high) | Basis |
|---|---|---|
| pulsed GMAW / CMT | 0.035-0.27 g/min | Keane et al. 2014 (mild steel), https://doi.org/10.1093/annhyg/meu007: CMT 34.8 mg/min (0.92 mg per g of wire), pulsed spray 89 mg/min, axial spray 212 mg/min, spray up to ~390 mg/min. Steady-current GMAW 0.2-0.8 g/min (Castner 1994, https://www.osti.gov/biblio/115455). High end = pulsed spray x3 for Cu alloys (estimate; no Cu or CuNi wire rate found) |
| laser powder DED, 1-2 kW | 0.025-0.30 g/min (0.5-2 % of a 5-15 g/min feed) | estimate. No mass rate found. Measured: 10⁶-10⁹ submicron particles/min from IN718 DED (van Ree et al. 2023, https://doi.org/10.3390/ijerph20136206); 71.7 µg/m³ at the sampling point for 361 W cladding at 5.3 g/min (Kugler et al. 2021, https://doi.org/10.1016/j.sab.2021.106110); 0.60 mg/m³ Fe inside a DED cabinet (Noskov et al. 2020, https://doi.org/10.1038/s41598-020-78073-z) |
| GTAW (TIG) wire | 0.005-0.05 g/min | estimate (no metal crosses the arc) |
| PTA | 0.01-0.10 g/min | estimate |

- **Per kilogram.** CMT makes 0.92 g of fume per kg of steel wire and pulsed spray 1.5 g/kg (Keane et al. 2014).
  The laser DED estimate is 5-20 g per kg of powder fed, and is probably conservative.
- **Overspray.** The bigger loose mass in laser DED isn't fume. It is the powder that misses the pool, perhaps
  20-50 % of the feed on small parts (estimate). That is 1-7 g/min of coarse, combustible, nickel-bearing powder
  settling in the chamber. It sets the cleaning procedure (listed vacuum, PAPR) more than the exhaust does.
- **The model.** The fume is assumed to have the alloy's composition, with Mn enriched three times (estimate). The
  room is 206 m³ at 6 air changes an hour, with a mixing factor of 5 (estimate).
- **What it gives.** The share that must be captured at the source, at the high fume rate:
  - nickel against the NIOSH REL: 99.6-99.9 % for CuNi 70/30 on every route, and 97-99.5 % for NAB (4.5 % Ni);
  - copper against the OSHA PEL: 98.8-99.8 %;
  - manganese against the ACGIH TLV: 92-99 %.
- **What that rules out.** Even TIG, the cleanest arc, needs better than 99 % capture for CuNi 70/30. A loose hood
  next to an open arc will not reach that.
- **Laser DED.** Run in a sealed argon chamber exhausted at its purge flow (20-200 L/min, 1-7 CFM), through a
  spark arrestor and pre-filter, then HEPA, then the building exhaust.
- **OSHA's ventilation rule for arcs in CB 154.** OSHA 1910.252(c)(2) requires mechanical ventilation when welding
  in less than 10,000 ft³ per welder, or under a ceiling lower than 16 ft. CB 154 is about 7,300 ft³ under an
  assumed 9 ft ceiling, so it applies; any ceiling under 16 ft would trigger it anyway. The rule asks for 2,000 CFM per welder unless local exhaust hoods or booths per
  (c)(3) are used, so local exhaust it is.
- **Arc DED on the gantry.** Use a ventilated enclosure with at least 100 fpm inflow through its openings
  (54-216 CFM for 0.05-0.2 m² of openings, OSHA 1910.252(c)(3)(ii)). Add torch-mounted extraction.
- **Arc DED on the cobot.** Use torch extraction plus a hood whose HEPA extractor vents outside. The hood needs:
  - about 200-230 CFM at 15 cm and 750-780 CFM at 30 cm (Dalla Valle, flanged, 100 fpm);
  - by OSHA's own table, 150 CFM at 4-6 in and 600 CFM at 10-12 in (1910.252(c)(3)(i)).

  Sentry Air's HEPA extractors run up to 350 and 869 CFM ([Sentry Air](https://www.sentryair.com/welding-fume-extractor.htm)).
- **HEPA after capture.** It cuts what escapes about 3,000-fold (99.97 % at 0.3 µm), which puts every case under
  its limit, once the fume has been caught.

**Combustible dust and powder handling.**
- **Which powders burn.** Copper powder is far less reactive than aluminum or titanium.
  - OSHA's list of combustible metal dusts names "Aluminum, iron, magnesium, nickel, niobium, tantalum, titanium,
    zinc, and zirconium" but not copper. OSHA treats a Kst of 1.5 bar·m/s as the threshold for an explosion
    (OSHA Technical Manual section IV chapter 6, https://www.osha.gov/sites/default/files/otm_secIV_chap6.pdf).
  - Aluminum powder is strongly explosible: atomized Al has Kst 64-274 bar·m/s (AMG Alpoco, IChemE Hazards 30
    paper 47, as logged in the LPBF source notes). NAB carries 9-10 % Al.
  - Fine Ni and Cu condensate on filters can smolder. EOS reports that condensate formed in inert gas has a "very
    low minimum ignition energy (< 1 mJ)" (Fabbaloo report of EOS's technical notice, in the same notes).
  - No Kst or minimum explosible concentration was found for copper or CuNi powders. Test the actual powder
    (20 L sphere) or treat it as combustible.
- **Which rules apply.** NFPA 484 (now chapter 22 of NFPA 660, 2025) covers combustible metals and metal AM, and
  the LPBF work found that NFPA 660's dust hazard analysis applies (`desktop-lpbf` notes).
- **Plan for:**
  - powder transfer in the room's glovebox;
  - bonded, grounded containers and frames;
  - non-sparking tools;
  - a vacuum listed for combustible metal dust (Class II Div 1 Group E);
  - fines and filter condensate kept under argon, then passivated or wetted before disposal;
  - a Class D extinguisher at hand;
  - P100 respirators (APF 10 half mask, 50 full face) or a PAPR (APF 25 loose-fitting) for cleaning and filter
    changes (OSHA 1910.134 Table 1), under BYU's respiratory protection program.
- **Beryllium stays prohibited** (PR 245 survey section 8). BeCu would contaminate the atomizer, the chamber, the
  filters and the tools for every later user.

## 4. Argon

[`gas_fume.py`](gas_fume.py) part A models CB 154 as 206 m³: the public-plan floor of 25.8 x 31.4 ft with an
assumed 9 ft ceiling, as in `desktop-lpbf/pareto/safety/README.md`. The brief's 7 x 9 x 3.5 m (220 m³) gives
numbers within a few percent. Inside the room is a 37 m³ containment enclosure whose air is recirculated, so it
gets no dilution credit.

| Release | O₂ in CB 154 (mixed / unmixed push-out) | O₂ in the containment enclosure |
|---|---|---|
| one size-300 cylinder (9.5 m³), including a failed regulator, which empties it in 2.6 min | 20.0 / 19.9 % | 16.6 / 15.5 % |
| two size-300 on a manifold | 19.1 / 19.0 % | 13.8 / 10.1 % |
| 180 L liquid cylinder (143 m³ of gas) | 12.3 / 6.4 % | 4.3 / 0 % |

- **Continuous flows.** With the room ventilated at 2-6 air changes an hour, no process flow pulls the room
  average below 19.5 %: the 20-30 L/min of a DED nozzle or arc shield, the atomizer's 100 L/min and a 200 L/min
  chamber purge all stay above it. With the HVAC off (setbacks, a fan failure), a 200 L/min purge vented into the
  room reaches 19.5 % in 72 min, and the atomizer's purge in 2.4 h.
- **Argon pools.** It is 1.38 times as dense as air, so it collects low before it mixes. Floor-level and
  in-chamber concentrations can be far worse than the room average.
- **Effects of low O₂.** The CGA table in the CSB bulletin on inert-gas asphyxiation reads: at 16 % O₂, "impaired
  thinking and attention, reduced coordination"; below 10 %, "inability to move, loss of consciousness,
  convulsions, death" (https://www.csb.gov/hazards-of-nitrogen-asphyxiation/). Argon gives no warning by smell.
- **Purge gas per chamber.** A 1 m³ glovebox takes about 11.5 m³ of argon to reach 100 ppm O₂ (1.5 x ln(C0/C)
  volumes), which is more than one size-300 cylinder. A powder-DED chamber should therefore be as small as the
  part allows (0.25 m³ takes 2.9 m³ of argon).
  - **Daily use** (6 h of deposition plus one purge, estimate):
    - laser DED in a 0.25 m³ chamber: 10.1 m³ of argon, about 1.1 size-300 cylinders a day;
    - in a 1 m³ glovebox: 18.7 m³, about 2.0 cylinders a day;
    - arc DED with local shielding: 10.8 m³, about 1.1 cylinders a day.

    A 180 L liquid cylinder lasts 8-14 such days (`gas_fume.py` A4).
  - **Cylinders vs a liquid cylinder.** Cylinders are the safer inventory in the room. One can't take the room
    below 19.5 %, and two take it to 19.1 %, not below 18 %. A liquid cylinder is cheaper per m³ and lasts about 15 times longer, but one
    failure could bring the room to 12 % O₂. If the lab wants liquid supply, put the liquid cylinder in a
    ventilated gas room or outside, and pipe it in. If it must be in the room, put it on the O₂ monitor's shutoff
    and keep it out of the containment enclosure.
- **The monitor.** Install a fixed O₂ monitor near the machine at about 0.3-1.5 m height (heavier-than-air gas;
  estimate, follow the maker's guidance). Set alarms at 19.5 % (warning) and 18 % (evacuate; estimate, as in many
  university ODH programs). OSHA defines less than 19.5 % O₂ as deficient (1910.134 and 1910.146). Add a horn and
  strobe at the door, and a relay that closes a normally-closed argon solenoid at the source (GS-01).
  - Price: a Macurco OX-6 class wall monitor is $663-1,275 (LPBF kit). A PureAire O₂ deficiency monitor for argon
    is about $2,500 ([PureAire](https://www.pureairemonitoring.com/product-category/oxygen-monitors-o2/)).
  - The LPBF safety requests already ask EHS whether CB 154 has a monitor, since the atomizer purges argon.
- **Venting.** Duct the chamber vent and purge exhaust to the building exhaust, never into the room.
- **People and purged spaces.** Never put your head into an argon-filled chamber. A walk-in cell is never purged
  with argon. The UR12e routes use local shielding: the nozzle gas, a trailing shield, or a small purged tent
  around the part.

## 5. Robot (ISO 10218-1/-2:2025, ISO/TS 15066)

- **Collaboration belongs to the application, not the robot.** ISO 10218-2 and ISO/TS 15066 say an application is
  collaborative only if the risk assessment of the whole application allows people to share the space while it
  runs. That assessment covers the robot, the end effector and the process.
  - ISO 10218-2:2025 "specifies requirements for the integration of industrial robot applications and industrial
    robot cells" (https://www.iso.org/standard/73934.html). EU-OSHA notes that the 2025 revision took in the
    ISO/TS 15066 requirements, and that "cobots do not operate in isolation, but as part of a broader
    collaborative application" (https://oshwiki.osha.europa.eu/en/themes/collaborating-robots).
  - Universal Robots says the same: "Once an end-effector or tooling is added, the robot becomes a complete
    machine", and "the application risk assessment determines which mode(s) are appropriate"
    (https://www.universal-robots.com/articles/ur/safety/safety-faq). Its manual adds: "The end effector is not
    protected by the UR safety system"
    ([UR manual](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/prod-usr-man/complianceG5/PolyX_SW/psx_safety_func.htm)).
- **What power and force limiting can't cover.** It is the UR12e's mode, and it caps contact forces against the
  body-region limits of ISO/TS 15066 (29 body regions, via the LPBF source log). It does nothing against a Class 4
  beam whose NHZ is tens of meters, or against an arc that burns eyes and skin at a distance. The same goes for
  hot metal, spatter, and the head's own heat.
- **So a UR12e carrying a laser head or a torch is a robot cell, not a cobot application.** It needs:
  - walls: laser-rated with a roof for a laser, welding screens for an arc;
  - an interlocked door whose switch stops the robot through its safety I/O, closes the laser shutter or stops
    the arc, and needs a manual reset;
  - a safety laser scanner or light curtain at the opening, so the cell can't start with someone inside;
  - an E-stop at the operator position;
  - the program limits, through the robot's safety configuration, that keep the head pointing down and inside
    the guarded volume, and keep the focus away from the walls.
- **How far from the walls.** Rated laser barrier panels hold 2,500 W/cm² at 1050-1400 nm and 1,000 W/cm² at
  315-1050 nm for 100 s with a 1 mm beam (Newport PLSP, https://www.newport.com/f/laser-safety-barriers). The
  diverging beam falls below that rating at least 0.17 m past the focus at 1 kW IR, 0.24 m at 2 kW IR, 0.14 m at
  500 W blue and 0.27 m at 1 kW green (`laser_hazard.py`). A wide beam damages a panel at lower irradiance than a
  1 mm test beam, so set the robot's safety-rated limits to keep the focus at least 0.5 m from any panel
  (estimate). Otherwise use steel walls.
- **The UR12e** carries 12.5 kg at 1300 mm reach and up to 4 m/s at the tool
  (https://www.universal-robots.com/products/ur12e/). A powder head with its hoses (about 3-10 kg, estimate)
  is within payload. The 4 m/s and the reach set the cell size.
  - UR certifies its safety functions (TÜV Rheinland) to PL d, Category 3, with 16 dual-channel safety-rated I/O
    (UR safety FAQ above, whose table lists 17 functions). The current UR12e-1300 datasheet lists 23 configurable
    safety functions
    ([datasheet](https://www.universal-robots.com/manuals/EN/DataSheets/UR12e-1300_techsheet_pdf_online/UR12e-1300_techsheet_en.pdf)).
  - Wire the door switch, scanner and laser shutter or arc stop into that I/O, and keep the laser's interlock
    chain at PL d or better as well.
- **Never run the process on the MiR250 base.** Fix the arm to a bench inside the cell.
- **Teaching and service.** Teach with the beam off, using a pilot laser, and the arc off. Any teach mode with the
  process live needs the LSO's and EHS's written procedure.

## 6. SOP outline (one page, for the LSO and EHS to complete)

1. **Scope and people.**
   - Which route, source, power and alloy.
   - Authorized users: trained in laser safety, plus the BYU RMS courses for respirators and hot work as they
     apply, and in the machine itself.
   - Two-person rule for powder handling, filter changes and service.
2. **Before a run.**
   - Check the O₂ monitor (green; bump test monthly).
   - Confirm the exhaust is running: flow indicator, and the filter ΔP in range.
   - Confirm the argon supply: cylinders restrained, regulator checked.
   - Confirm the enclosure is closed, the interlocks tested (a daily door test), and the key held by an authorized
     user.
   - Check the eyewear for the wavelength in use is at the door.
   - Clear combustibles out of the enclosure.
   - Fit the start tab: rough, not polished copper. Check the head tilt (3-6°).
3. **Loading powder.**
   - Load in the glovebox only, using bonded containers and non-sparking tools.
   - Wear nitrile gloves and a lab coat; wear a P100 if the glovebox must be opened.
   - Label every lot with its alloy and Ni content. No BeCu, ever.
4. **Purge and start.**
   - Purge to the target O₂ with the vent going to the exhaust.
   - Arm the laser or arc only from outside the enclosure.
   - Run the power ramp, and watch the return photodiode and the melt-pool camera.
5. **During the run.**
   - Watch through the camera or the rated window, never through an open door.
   - Stop on any interlock, O₂ alarm, back-reflection trip or unusual smoke.
   - Nobody enters the robot cell.
6. **After the run.**
   - Cool down with gas flowing.
   - Hold the door until O₂ inside reads > 19.5 % (the door interlock).
   - Remove the part with heat gloves.
   - Clean with the listed vacuum while wearing a P100 or PAPR.
   - Keep fines under argon, then passivate them.
7. **Filter changes and waste.**
   - Bag out the HEPA under argon or wetted, with two people present and a Class D extinguisher at hand.
   - Dispose of the waste as Ni-bearing metal waste through EHS.
8. **Service and alignment.**
   - Work under a written alignment procedure.
   - Post a temporary laser-controlled area with a curtain, eyewear and the door sign.
   - Use the lowest power that does the job, and lock out the laser or welding source.
9. **Emergencies.**
   - Laser exposure: an eye exam within 24 h, and report it.
   - O₂ alarm: leave the room, and close the argon from outside if that can be done safely.
   - Metal fire: Class D or dry sand, never water or CO₂.
   - Burns, then injury reporting through BYU's incident system.
10. **Records.** Keep the interlock tests, the O₂ bump tests, the filter changes, the powder inventory, the
    back-reflection trips and the training records.

## Files

| File | What it is |
|---|---|
| [`laser_hazard.py`](laser_hazard.py) → [`out/laser_hazard.md`](out/laser_hazard.md), [`out/laser_hazard.csv`](out/laser_hazard.csv) | MPE, NHZ, OD, fire reach, back reflection per source and power |
| [`gas_fume.py`](gas_fume.py) → [`out/gas_fume.md`](out/gas_fume.md), [`out/gas_fume.csv`](out/gas_fume.csv) | O₂ depletion in CB 154 and the containment enclosure, purge gas, fume capture needed, hood and enclosure airflow |
| [`controls-cost.csv`](controls-cost.csv) | every safety control with quantity, low and high cost, source or "estimate" |
| [`cost_rollup.py`](cost_rollup.py) → [`out/cost_rollup.md`](out/cost_rollup.md) | the cost per route |

Run them with `python custom-ded/safety/<script>.py` (Python 3.10+). They use only the standard library.

## Caveats

- **Standards.** Z136.1-2022, Z136.9, IEC 60825-1/-4, ISO 10218 and ISO/TS 15066 are paywalled. The MPE formulas
  are the 2014 point-source values as university manuals and ICNIRP reproduce them; check them against the 2022
  text.
- **Head optics.** The head's cone, fiber and collimator are generic estimates. Rerun `laser_hazard.py` with the
  chosen head's numbers.
- **Melt pool.** The 5-15 % specular share and its cone are estimates. No measurement for CuNi or NAB pools was
  found. A photodiode ring or a goniometric measurement on the first coupons would replace them.
- **Fume rates.** The GMAW and CMT rates are steel-wire measurements (Keane et al. 2014), scaled up three times
  for copper alloys (estimate). The laser DED, TIG and PTA rates are estimates, because no mass emission rate was
  found. The capture conclusion holds across a factor of 10 either way: at a tenth of the TIG rate, CuNi 70/30
  still needs about 96 % of its nickel caught.
- **Costs.** Costs reuse public list prices read for the desktop LPBF (2026-12-12/13), and estimates elsewhere.
  Facility work and the field evaluation are the largest unknowns.
