# Motion for a lab-built copper DED head: UR12e on a MiR250, a Cartesian gantry, or a converted mill

Part of the custom copper DED study (issue 469). Prepared 2026-12-16 from web sources, the lab's earlier work and a
small model, [`robots_motion.py`](robots_motion.py) (run `/tmp/venv312/bin/python custom-ded/lab-fit/robots_motion.py`;
tables A-E below come from it). Every number has a link, comes from that script, or is labeled **estimate**. Nothing
here was quoted by a vendor or reviewed by BYU's Laser Safety Officer (LSO). This study builds on the PR 245 survey
(`equipment/printer-survey/ded-options.md`) and on the desktop LPBF fast track (PR 294, `desktop-lpbf/fast-track/`).

## Answer

1. **Fast track: a small dedicated Cartesian machine (option b).** Fix the head on a Z axis over a 200-300 mm XY table,
   inside a sealed box that argon flows through, with the beam fully enclosed and an interlocked lid so the machine is
   Class 1. This reuses the LPBF fast track's box, gas and interlock approach, which cut that machine's safety kit from
   $15,500-25,500 to $7,500-11,500 (PR 294, `desktop-lpbf/fast-track/day0/safety-equipment.md`).
   - A 0.22 m³ box reaches 1000 ppm O₂ with 1.3-1.9 std m³ of argon, which takes 26-38 min at 50 L/min. A whole 4 h
     build uses 0.6-1.0 size-300 cylinders (table C).
   - The fiber, powder lines and coolant lines stay put (the head moves only in Z).
   - Motion-ready in 3-6 weeks (**estimate**). It adds $15,000-32,500 to the head, laser and feeder (**estimate**).
2. **Full machine: the same idea, scaled up (option b).** Use a 300 mm class gantry (moving XY table, Z head, and a
   tilt-rotate table later if needed) inside a glovebox with a recirculating purifier.
   - Hold O₂ at or below the ≤50 ppm the InssTek MX-Lab specifies. The LENS 450 claims under 10 ppm, and FormAlloy at
     JHU under 100 ppm (PR 245 survey).
   - Add 2-4 feeders.
   - It adds $42,500-106,500 (**estimate**; breakdown in section 3).
   - Use the UR12e/MiR250 pairs for logistics around it: carrying sealed powder jars from the atomizer to the
     glovebox antechamber, and coupons to characterization. Don't use them as the deposition motion.
3. **Do not deposit with a UR12e that is still on its MiR250.** The head itself fits: a 5 kg coaxial head plus
   1.5-3 kg of hoses is 52-64 % of the 12.5 kg rating. Everything around it fails:
   - **Docking.** MiR250 docking leaves 4-26 mm of error at the nozzle (table B). That is 21-132 times the
     0.2 mm a layer stack tolerates (**estimate**).
   - **Laser safety.** An open 1-2 kW beam has a diffuse-reflection hazard distance of 1.4-3.5 m (table E). That
     turns most of CB 154's containment enclosure into a laser-controlled area.
   - **Argon.** A 2.5 m robot cell cannot be inerted: 104-167 std m³ of argon to reach 1000 ppm (table C), enough
     to drop the containment enclosure to about 1 % O₂ (table D).
   - **Sharing.** The shared arm becomes a Ni-dusted DED tool.

   If the lab wants robot DED anyway, bolt the arm to a fixed pedestal. For wire NAB and CuNi demonstrators, use
   Mines' UR10e + Fronius CMT cobot, which already exists.
4. **Mill conversion (option c) comes second for both.** It is rigid and runs G-code, and Mines already runs laser-wire
   DED on a 3-axis CNC machining center. But:
   - A benchtop mill's enclosure is leaky, so reaching 50 ppm takes 11-22 std m³ (table C, **estimate**).
   - Ni-bearing powder and fume get into the ways and the spindle.
   - Sealing it, swapping the windows for laser-rated ones and adding interlocks is about as much work as building
     the box in (b).

## 1. What the head asks of the motion

| Requirement | Value | Basis |
|---|---|---|
| Travel speed | 5-20 mm/s | Study brief |
| Z registration | about 0.2 mm (layers 0.3-0.5 mm) | **estimate** |
| Head mass | 3-6 kg for a lab-built 1-2 kW powder head; 5 kg for a commercial 4-6 kW coaxial powder head ([Greenstone GST-LD](https://www.greenstone-tech.com/machinery-equipment/greenstone-gst-ld-ip65-coaxial-powder-laser-cladding-head-water-cooled-up-to-6-kw/)); about 5 kg for Fraunhofer ILT's coaxial wire head ([AR16 P64](https://www.ilt.fraunhofer.de/content/dam/ilt/en/documents/annual_reports/AR16/TF2/AR16_P64_coaxial-wire-feed-laser-metal-deposition.pdf)) | Lab-built range: **estimate** |
| Lines to the head | Process fiber, 1-4 powder lines with carrier gas, shield gas, coolant in and out, sensor cables | **estimate** |
| Atmosphere | Commercial compact DED holds O₂ ≤ 50 ppm (MX-Lab), < 10 ppm (LENS 450) or < 100 ppm (FormAlloy, JHU) | PR 245 survey |
| Laser | 1-2 kW IR, Class 4 when the beam is open | PR 245 survey |

Powder lines should be short and should not sag. Powder settles at a low point in a sagging hose and feeds in pulses
([US 4540120](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/4540120)), and long delivery hoses give
unstable flow and high carrier-gas pressure ([Greenstone PVS feeder](https://www.greenstone-tech.com/?p=5734)).
Powder Motion Labs designs its feeder cores to sit "near or directly at" the process
([DirectIndustry listing](https://www.directindustry.com/prod/powder-motion-labs/product-4602471-2710259.html)).

A head that stays still keeps every line about 1 m long (**estimate**). A head on a 1.3 m arm needs about 3-4 m of
line and a dress pack (**estimate**), and the line flexes on every move.

## 2. Option (a): UR12e on a MiR250

### The arm

The UR12e ([datasheet](https://www.universal-robots.com/manuals/latest/en/datasheets/ur12e/)):

- 12.5 kg payload and 1300 mm reach;
- ±0.05 mm pose repeatability (ISO 9283);
- 33.5 kg with its cable, 26.0 kg of moving mass;
- IP54, which under IEC 60529 is dust-protected but not dust-tight;
- 615 W maximum power;
- tool I/O of 12/24 V at 2 A.

A reseller lists it at about $44,500 ([Vention](https://vention.io/parts/universal-robots-ur12e-collaborative-robot-arm-3443)).
The lab already owns the arms, so that is replacement value, not new spend.

**Payload.** A 5 kg coaxial head plus 1.5-3 kg of bracket and hoses uses 52-64 % of the rating (table A). Fraunhofer
ILT built its 5 kg coaxial wire head so that its weight and size "allow use in systems with low load capacity"
([AR16 P64](https://www.ilt.fraunhofer.de/content/dam/ilt/en/documents/annual_reports/AR16/TF2/AR16_P64_coaxial-wire-feed-laser-metal-deposition.pdf)). UR rates
payload against the offset of the center of gravity, so check the UR12e payload chart for the real head.

The Meltio Engine is out of reach. Its deposition head weighs 23 kg dry and up to 27.5 kg with hoses and liquids,
which is 196-244 % of the UR12e's rating. Meltio recommends:

- a robot with 45-60 kg payload and ±0.06 mm repeatability;
- a floor-mounted robot;
- a laser-safe cell of at least 3 × 3 × 3 m for a 2 m reach arm;
- ABB, KUKA, FANUC or Yaskawa
  ([Meltio Engine Blue robot requirements](https://meltio3d.com/wp-content/uploads/2025/03/Meltio-Engine-Blue-Robot-Requirements.pdf)).

**Path and path-speed accuracy are not published.** UR publishes only pose repeatability
([UR forum, UR10e question](https://forum.universal-robots.com/t/accuracy-of-path-and-pathspeed/30841)). The only UR
stiffness data found are for a UR5 ([Pollák et al. 2024](https://doi.org/10.3390/app14219845)):

- static compliance of 0.004-0.02 mm/N;
- about 1.1 mm of deflection at 50 N in one horizontal direction;
- under 0.1 mm of drift over 8 h.

On those figures, a hose bundle pulling 5-20 N, varying with pose, could move the nozzle 0.02-0.4 mm (**estimate**).
That is comparable to a DED layer. The UR12e should be stiffer, but nobody has measured it.

**Constant speed and blending.** `movep` moves "in linear motion at constant speed with circular blends", with three
limits ([UR article](https://www.universal-robots.com/articles/ur/programming/circular-path-using-movepmovec/)):

- Smaller blend radii lower the TCP speed.
- The radii of two neighboring waypoints must add up to less than the distance between them.
- The robot cannot wait on I/O mid-path, so laser and powder switching has to run without waits.

Slicer paths break curves into 0.5-1 mm segments. That forces blend radii of 0.25-0.5 mm or less, so the arm slows at
corners and deposits extra material there (**estimate**). The fix is to tie laser power to the measured TCP speed:

- On the UR, RTDE streams state at up to 500 Hz on e-Series
  ([RTDE guide](https://docs.universal-robots.com/tutorials/communication-protocol-tutorials/rtde-guide.html)).
- A gantry running GRBL-type firmware does this natively. Its M4 mode "will automatically adjust laser power based on
  the current speed" ([GRBL wiki](https://github.com/gnea/grbl/wiki/Grbl-v1.1-Laser-Mode)).

**Interfaces.**

- On the robot itself: URScript, PolyScope and URCaps.
- Fieldbus: Modbus TCP, EtherNet/IP and PROFINET (datasheet).
- RTDE at 1-500 Hz.
- The ROS 2 driver ([Universal_Robots_ROS2_Driver](https://github.com/UniversalRobots/Universal_Robots_ROS2_Driver)).
  It covers the whole UR line including the UR12e, runs on Humble and Jazzy, and uses the External Control URCap.
  Its trajectory control takes position commands only.

**Published UR metal AM.** Mines' ADAPT lab runs a wire-arc AM cobot: a UR10e with a Fronius TPSi400 CMT, which "can
accept G-code from Cura" ([Mines ADAPT](https://adapt.mines.edu/capabilities/)). I found no published laser powder DED
on a UR arm. The robot LMD cells found use industrial arms, for example
[Fraunhofer ILT's](https://www.ilt.fraunhofer.de/content/dam/ilt/en/documents/annual_reports/ar14/AR14_P74.pdf).

### The base

MiR250 docking accuracy ([specification, 2023-06-28](https://www.hartfiel.com/wp-content/uploads/2024/04/MiR250-Specs.pdf))
is given for one robot with no payload, on a flat, clean floor with good localization:

| Marker | Docking accuracy |
|---|---|
| L-marker | ±6 mm (x), ±3 mm (y), ±1° |
| V-marker | ±9 mm, ±17 mm, ±3° |
| VL-marker | ±3 mm, ±3 mm |
| Bar-marker | ±18 mm, ±4 mm, ±1.5° |

With the nozzle 0.6-1.3 m from the arm base, the 1° yaw alone moves it 10-23 mm. Worst-case errors at the nozzle are
4 mm for the VL-marker and 15-26 mm for the L-marker (table B). A third-party precision dock claims ±1 mm
([ROEQ via MiR](https://mobile-industrial-robots.com/products/mir-go/roeq-precision-docking); the page returned 404
on 2026-12-16, so the figure is from search-indexed text). That is still 7 times the tolerance.

So, after every dock:

- **Re-register the work frame.** Touch off, or point a camera at fiducials on the plate.
- **Keep the base still for a whole build.** Nobody has shown that a 97 kg wheeled base stays still for 4 h under an
  arm with 26 kg of moving mass. Fix it with floor cones and jacks, or move the arm onto a dowel-pinned pedestal, which
  takes about 1-2 days and costs about $1,000-3,000 (**estimate**).

**Power.** The MiR250 battery holds 1.63 kWh, and the robot cannot drive while its cable charger is connected
(specification). A 4 h build at 300-600 W arm power (**estimate**) needs 1.2-2.4 kWh, so it has to run on shore
power.

**Mobility buys nothing during a build.** The fiber, powder, gas and coolant umbilical tethers the base anyway.

### The cell

**Laser safety.** An open 1-2 kW IR beam is Class 4 and needs a laser-controlled area run under ANSI Z136.1:

- LSO-approved controls and training ([ASU](https://www.asu.edu/ehs/documents/laser-safety-manual.pdf));
- interlocked access doors, tested quarterly
  ([OSU](https://ehs.osu.edu/sites/default/files/laser_safety_procedures_manual.pdf));
- signs and eyewear ([Purdue, Z136.1-2022 based](https://www.purdue.edu/REM/documents/programs/laserguide.pdf)).

The diffuse-reflection hazard distance at 1070 nm is 1.4-3.5 m for 1-2 kW (table E, **estimate**). The containment
enclosure is about 3.9 × 3.9 m if it is 2.4 m high (**estimate**, from its ~1,300 ft³ in PR 294's
`desktop-lpbf/fast-track/day0/cb154-facility.md`). So either the whole enclosure is the controlled area during every
build, which closes it to atomizer users, or the robot gets its own walled, interlocked cell.

The PR 245 survey prices an interlocked laser-controlled area at about $10,000-30,000, against about $1,000-3,000 for
the SOP of a Class 1 machine (both estimates).

**Atmosphere.** Inerting a 2.5 m cell takes 104-167 std m³ of argon to reach 1000 ppm, which is 11-18 cylinders
(table C). Released into the 36.8 m³ enclosure, that would leave about 1 % O₂ (table D). A robot therefore gets local
shielding only (coaxial gas plus a trailing shield), with much more O₂ at the melt pool than in a box. This study
measured no O₂ figure for that.

Process gas alone, 15-25 L/min for 4 h, would pull the enclosure to 17.8-19.0 % O₂ with no fresh air. PR 294 specifies an
O₂ monitor that alarms at 19.5 %. Holding 19.5 % needs at least 0.21-0.35 m³/min of fresh air (7-12 CFM) or a capture
hood. The same holds for every option, but a box vents through one duct and an open cell does not.

**Cost.** About $14,000-44,500 on top of the arm the lab already owns (all **estimates** except the cell, which is
the PR 245 survey's estimate):

| Item | Cost |
|---|---|
| Dowel-pinned pedestal | $1,000-3,000 |
| Dress pack and hose balancer | $1,000-3,000 |
| Arm jacket | $500-1,500 |
| Interlocked laser cell | $10,000-30,000 |
| Gas capture hood and duct | $1,000-5,000 |
| Trailing shield | $500-2,000 |

**Sharing.** A UR12e used for DED collects Ni-bearing powder and fume. It needs a jacket, decontamination before it
returns to other work, and its TCP and frames re-taught after every swap. Each build also takes a shared robot for 4 h
or more, plus setup.

## 3. Option (b): a dedicated Cartesian machine in an inert enclosure

**Layout.** For the fast track, fix the head on Z and move the part in XY, as the LENS machines do. The head, fiber,
powder and coolant lines then stay still: no dress pack, no hose drag, and the shortest powder line.

**Motion.** Ball-screw stages position to 0.01-0.05 mm (**estimate**) and hold the programmed feed. GRBL-type firmware
(M4) or LinuxCNC scales laser power with the actual speed through corners.

**Atmosphere.** A sealed 0.22 m³ box (table C):

- needs 1.3-1.9 std m³ of argon to reach 1000 ppm, which takes 26-38 min at 50 L/min;
- needs 2.0-3.0 std m³ to reach 50 ppm;
- uses 0.6-1.0 size-300 cylinders per 4 h build, process gas included.

A glovebox around a 300 mm gantry needs 6-9 std m³ (2-3 h at 50 L/min) for its first purge, then holds O₂ on a
purifier. Exhaust goes through a HEPA filter to the building exhaust, as in PR 294.

**Laser safety.** With the beam enclosed and the lid interlocked, every step above the guide laser runs closed. PR 294's
design argues that this needs no service barrier or room-level controlled area, so atomizer users are not affected.
The LSO has not reviewed that argument yet.

**Cost.** About $15,000-32,500 for the fast-track box (**estimate**):

| Item | Cost |
|---|---|
| Stages and controller | $3,000-10,000 (**estimate**) |
| Sealed box with laser window and interlocks | $3,000-8,000 (**estimate**) |
| Gas controls and O₂ sensor | $1,500-3,000 (**estimate**) |
| Class 1 safety kit | $7,500-11,500 (PR 294) |

For the full machine, the glovebox version adds about $42,500-106,500 (**estimate**):

| Item | Cost |
|---|---|
| Glovebox with purifier | $30,000-80,000 (**estimate**) |
| Gantry and controller | $5,000-15,000 (**estimate**) |
| Class 1 safety kit | $7,500-11,500 (PR 294) |

**Weak points.**

- It has to be built.
- The envelope is small, and with 3 axes overhangs need a tilt table later.
- As a homebuilt machine it probably falls under IFC 2024 §319. PR 294 estimated a field evaluation at
  $2,500-20,000 and 2-8 weeks after assembly for its LPBF machine. Whether DED on argon counts as "industrial AM" is a
  question for the Fire Marshal. A robot cell is homebuilt too, so this cost is the same for every option.

## 4. Option (c): converting a used benchtop mill

**Host.** Tormach retired the PCNC 440. Its successor, the 440M, starts at about $9,000 new
([Tormach](https://tormach.com/pcnc-440/)). A used benchtop mill costs about $3,000-8,000 (**estimate**).

**Precedent.** Mines' laser-wire DED system is a 3-axis CNC machining center with a 4 kW fiber laser and a wire feeder
([Mines ADAPT](https://adapt.mines.edu/capabilities/)).

**For it:**

- It is rigid and runs G-code.
- The enclosure already exists.
- It can machine as well as deposit. Facing library pads flat for XRF, hardness and conductivity would happen in
  place.

**Against it:**

- **Leaky enclosure.** Way covers and coolant drains leak, so reaching 50 ppm takes 11-22 std m³ (table C,
  **estimate**).
- **Windows.** Its polycarbonate windows are not laser-rated.
- **Contamination.** Abrasive, Ni-bearing powder and fume get into the ways, ballscrews and spindle bearings.
  Cutting oil and chips contaminate overspray kept for reuse.
- **Head beside the spindle.** That costs Z travel and needs an offset calibration.

**Cost and time.** It adds about $13,500-28,500 (**estimate**: a $3,000-9,000 host, a $3,000-8,000 enclosure retrofit
and the $7,500-11,500 Class 1 kit). That is close to (b), with more unknowns. Motion-ready in 5-10 weeks and first wall in 6-11 weeks
(**estimate**), because a used mill has to be found, moved and cleaned before the retrofit starts.

Facing pads on an ordinary mill after the build gives most of the hybrid benefit without the contamination (**estimate**).

## 5. Side by side

| | (a) UR12e docked on a MiR250 [or on a fixed pedestal] | (b) Cartesian, sealed box (fast track) / glovebox (full) | (c) Converted benchtop mill |
|---|---|---|---|
| Head fits | Yes: 52-64 % of 12.5 kg for a 5 kg head. Meltio Engine no (196-244 %) | Yes, no practical limit | Yes, a 5 kg head on Z |
| Position error at nozzle | 4-26 mm after docking [pedestal: ±0.05 mm repeatability; path accuracy unpublished] | 0.01-0.05 mm (**estimate**) | 0.01-0.05 mm (**estimate**) |
| Speed control at 5-20 mm/s | `movep` constant speed; slows at small blends; power-speed coupling via RTDE (custom) | Native in G-code firmware (M4) | Native |
| O₂ | Local shielding only | 100-1000 ppm by flow purge / ≤ 50 ppm with purifier | Likely 1000 ppm or more unless resealed (**estimate**) |
| Argon per 4 h build (to 50 ppm) | Inerting impossible (163-261 std m³); 3.6-6.0 std m³ local shielding | 0.6-1.0 cylinders / 1.4-2.1 cylinders | 1.6-3.0 cylinders |
| Laser safety | Class 4 open beam; hazard distance 1.4-3.5 m; controlled area about $10,000-30,000 | Class 1; safety kit $7,500-11,500 | Class 1 only after a window and interlock retrofit |
| Powder lines | About 3-4 m, flexing on the arm (**estimate**) | About 1 m, static | About 1 m, moving with Z |
| Sharing | Takes a shared robot; Ni dust on it | Own machine | Own machine (mill lost to machining) |
| Hybrid machining | No | Offline on a mill | Yes, in place |
| Added cost (excluding laser, head, feeder) | [$14,000-44,500 with pedestal and cell] (**estimate**; breakdown in section 2) | $15,000-32,500 / $42,500-106,500 (**estimate**) | $13,500-28,500 (**estimate**) |
| Motion-ready | [1-2 weeks on a pedestal] (**estimate**) | 3-6 weeks / 3-6 months (**estimate**) | 5-10 weeks (**estimate**) |
| First wall, if laser, head and feeder are on hand | 4-8 weeks, set by the laser cell and LSO approval (**estimate**) | 4-8 weeks / 4-7 months (**estimate**) | 6-11 weeks (**estimate**) |
| Main risk | Laser cell, oxidation, base drift | Build effort | Contamination, gas tightness |

**The laser sets the schedule more than the motion does.** PR 294 estimated 12-15 weeks for a new IPG fiber laser,
with a BYU purchase order and freight, and listed LSO and EHS approval taking more than 3 weeks as a risk.

## 6. Open items

- Get the UR12e payload chart for the real head center of gravity, and its stiffness. Only UR5 data are published.
- Test whether a docked MiR250 stays still under arm motion for 4 h. No data were found.
- Measure O₂ at the melt pool under local shielding against the flow-purged box. No measurement was found here for
  Cu-Ni-Al.
- Have the LSO confirm the hazard distance. Table E assumes a Lambertian reflector and a 10 s exposure.
- Get prices for stages, boxes and gloveboxes. These were not checked against live listings. The shared web-search
  budget ran out mid-study, so used-mill and glovebox prices remain estimates.
