# CuDED-1 CAD fidelity 3 of 6: powder feeders and gas (issue 518)

[Issue 518](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/518) rebuilds the powder feeders and the
gas parts of the CuDED-1 model (`custom-ded/cad/`, PR 471) at their real size: the two bought disc feeders, a new
lab-built weighing feeder, the hoses, the Y mixer, the carrier-gas mass-flow controllers (MFCs) and the gas panel.
The numbers below come from `custom-ded/cad/out/feeders-gas.md`, which `feeders_gas_report.py` writes.

## Answer first

- **The feeders now stand on the floor at the machine's right side.** Before, they sat on a shelf outside the frame
  at Z 1450. Every cabinet disc feeder with published dimensions is 0.95-1.73 m tall, so one on that shelf would put
  its hopper lid at about Z 2425. The weighing feeder has its own 750 mm stand at the front right. The Y mixer hangs
  on the right top rail, and the gas panel moved to the back face.
- **Hose bends:** the tightest bend in any powder line is now 110 mm, up from 159 mm before, in both the baseline
  and the rack variant. The main hose has a fixed 110 mm bend over the top rail and then an S-span to the head. The
  feeder hoses bend at 136-181 mm. The 100 mm limit is an estimate: no maker publishes a powder-flow bend rule, and
  SMC's 15 mm is a kink limit.
- **Heel:** the weighing feeder leaves 0.05 g, plus a tail of 1.4-1.6 g that still feeds out. For the bought
  feeders the heel depends on the hopper bottom. It is about 0.4 g over a steep cone, about 50 g (1 mm blade gap)
  or 100 g (2 mm) over a flat bottom swept by a stirrer, and about 660 g over a flat bottom with no stirrer. The
  feedstock study assumes 30 g. The NTO unit's hopper bottom is not published.
- **Weighing feeder:** the whole module (hopper, disc, motor, housing and powder) sits on one 5 kg TAL220B cell, so
  the carrier gas's drag and pressure act inside the weighed body. The module weighs 3.0 kg, so with a 0.5 kg lot
  the cell carries 70% of its rating.
- **Gas panel plumbing (sized, not drawn):** the main and purge path needs 10 mm tube. At the gas budget's 200 L/min
  purge, a 4 mm bore would run 52 m/s and lose 0.54 bar per meter. The regulator and the valves are big enough.
  The purge rotameter (RMC-104) tops out at 161 L/min of argon, which covers the 100 L/min purge but not 200 L/min;
  the RMC-105, in the same body, would.
- **Checks:** `checks.py` finds 0 clashes in all 8 build states of the baseline and all 7 of the rack variant.
- **Merging:** a local trial merge with the other five CAD branches built and passed `checks.py` in both variants,
  with no clash in this subsystem. The main hose follows the head branch's new gland on its own (open question 10).
- **Grades** (61 parts in this subsystem): A 3, B 23, C 1, D 6, M 28. The six D parts are the two bought feeders,
  three parts each. They are drawn as a class proxy (Raycham RC-PGF-S, 35 x 45 x 100 cm) because the NTO unit's
  size is not published anywhere this run could reach: it is listed only on Alibaba, which showed a captcha on every
  route from the runner and the lab Pi, and the NTO family's reseller page shows its cabinet without dimensions.
  Eight of the eleven cabinets whose makers publish a size would fit the floor zone, including a pair of
  Guosheng-size units (533 x 480 x 1617 mm) or one two-tube unit of that size, which Demark, the NTO head's
  reseller, also sells. A Greenstone or Metco dual-hopper cabinet, or two Xinghe Keer monocular units, would not.

## Before and after

| | Before (main at 6ff38827) | After (this branch) |
|---|---|---|
| Machine | ![](before-machine.png) | ![](after-machine.png) |
| Powder path | ![](before-powder-path.png) | ![](after-powder-path.png) |
| Gas panel | ![](before-gas-panel.png) | ![](after-gas-panel.png) |
| Weighing feeder (new) | | ![](after-weighing-feeder.png) |
| Weighing feeder, cut through its axis | | ![](after-weighing-feeder-section.png) |
| Mixer and the main hose's bend | | ![](after-mixer.png) |
| Purge rotameter from Dwyer's STEP, side profile (retry run) | | ![](after-rotameter.png) |

The machine view uses the same camera in both columns. The other after views follow the parts to where they moved.
The animation was not re-rendered, as the task asked.

## Where everything is (world mm, baseline)

| Part | Where | Why |
|---|---|---|
| Two bought disc feeders (BOM H03) | on the floor at the right side, X 1060-1510, Y 15-366 and 466-817 | 1 m cabinets on casters; hopper lid at Z 975, the height of a workbench |
| Weighing feeder (BOM H05) | 750 mm welded stand at the front right, X 1140-1560, Y -340 to -40; hopper cap at Z 1001 | small lots are loaded most often, so it is the nearest to the operator |
| Y mixer, 5 into 1 (BOM H04) | under the right top rail at (1110, 425), Z 1400-1470, on a bracket | short, rising feeder hoses; two spare inlets |
| Main hose clamp | on the right top rail at (1000, 425, 1620) | the main hose's fixed bend (R 110) ends here, so the S-span to the head starts from a fixed point |
| Gas panel (BOM G01-G04, G09) | back face, X 380-980, Z 600-1120, on 40 mm standoffs off the lower-bay back skin | near the chamber's back-wall diffusers and the cylinder; the floor feeders take the right side |
| Carrier lines, panel to feeders | behind the panel (Y 861), down the back-right corner, then along the right side at Z 150 | 1.3, 1.8 and 3.2 m of 6 x 4 PU; no line crosses another |

The footprint with this subsystem is X 0-1560 and Y -340 to 1066. Without it, the footprint is X 0-1100 and Y -21 to
850. The O2 analyzer (BOM G05, not this subsystem) is 69 mm from the weighing feeder's hose and 140 mm from the
mixer.

## Parts and grades

Each part's source, with its link and the date read, is in `custom-ded/cad/FIDELITY.md`. The vendor files read are
listed there with their URL and sha256. They are not committed.

| Part | Grade | Source |
|---|---|---|
| Alicat BASIS 2 MFCs: 3 x BC-010L (carriers), 1 x BC-050L (shield) | B | spec sheet DOC-SPECS-BASIS p. 3, base holes from its bottom view; connector position scaled (C) |
| MFC screws: 8 x ISO 4762 M3 x 8, from under the shelves | B | the standard's table |
| ASCO 8262H022 24/DC solenoid valves (4: main, purge, carrier, shield) | B | ASCO 8262/8263 catalog, construction ref. 4 |
| Dwyer RMC-104-SSV purge rotameter, surface-mounted | A | Dwyer's STEP of the RMC series; knob position from the outline drawing (B), its diameters scaled (C) |
| Victor GT350-60-580 two-stage regulator, CGA 580 | C | catalog size and mass; gauges and ports scaled from a photo |
| SMC KQ2E06-00A bulkhead unions (6) | B | SMC KQ2 catalog, July 2025 edition |
| TAL220B 5 kg load cell | B | data sheet |
| Adafruit 4538 NAU7802 amplifier | A | Adafruit's STEP |
| Pololu Tic T500 stepper controller | A | Pololu's STEP |
| Pololu 2267 NEMA 17 stepper | B | data sheet and dimension diagram |
| ISO 4762 M5 x 16 lid screws | B | the standard |
| Antistatic 6 x 4 PU powder hoses (SMC TAU0604); carrier lines and the gas loop (TU0604) | B | SMC tubing catalogs |
| Bought disc feeders (2 x cabinet, disc housing and hopper, outlet fitting) | D | class proxy: Raycham RC-PGF-S maker's page and scaled photo |
| Weighing feeder made parts, stand, mixer and its bracket, clamp, panel plate, shelves, brackets, standoffs | M | designed here (`feeders_gas.py`) |

**Maker CAD (second search, retry run, 2026-12-17 06:55-07:25 UTC).** Only Dwyer publishes CAD for any of these
parts without a login.

- **Dwyer RMC (now A).** The RMC-104-SSV page links a STEP of the RMC series and an outline drawing. The page answers
  curl with "Access Denied" but loads in a plain browser with no challenge, and the files download directly.
  - `rmc_104()` is rebuilt from the STEP's numbers and matches the maker's solid to 0.1 % by volume. The knob
    region is left out of that comparison, because the STEP has no valve.
  - Three things changed. The front face is not flat: it is 50.0 mm deep at the inlet end and rises 1.98 deg to
    63.5 mm at the outlet end, so the old model was up to 13.5 mm too deep at the bottom. The cover has R 5.08 mm
    corners. The 1/2 NPT ports and two blind 3/8-24 mounting holes are in the back face.
  - The knob's tip is 100 mm from the back (the drawing's G + I, so B). Its diameters are scaled from the drawing,
    which is not to scale (C).
  - Neither file is committed: the page states no CAD license, and the drawing is marked as Dwyer's property.
- **SMC bulkhead union (part change).** SMC discontinued the KQ2E06-00 in 5/2012. The current KQ2E06-00A (brass,
  or -00N nickel-plated) has the same M14 x 1 thread and 17 mm hex, but it is 27.3 mm long instead of 34.5 and
  weighs 28 g ([KQ2 catalog, July 2025 edition](https://content2.smcetech.com/pdf/KQ2_New.pdf), p. 128). The
  model and BOM line G09 now use it. SMC's CAD needs a login.
- **Still B or C.**
  - Alicat gives CAD only through a request form, and ASCO's CAD sits behind Emerson's sign-in. The MFCs now
    have their base holes from the spec sheet's bottom view (p. 3): two M3 x 0.5 tapped 6 mm deep and two 3.18 mm
    through holes, diagonally opposite. On the 10 SLPM body the tapped holes are 12.0 and 72.0 mm from the inlet
    end, 3.7 mm in from the long sides. The sheet stacks the top, front and bottom views in line, so the bottom view
    keeps the top view's left end, where the flow arrow starts (the inlet), and its LED side at the top
    (third-angle). On the 50 SLPM controller the holes sit 18.8 to 76.5 mm from the inlet end of a 114.8 mm body,
    so the controller's extra length is at the outlet end. The March 2024 revision of the sheet (in the BASIS 2
    manual, p. 5) agrees: it puts the controller's through hole 38.1 mm from the outlet end, 1.1 mm from the current
    sheet's 39.2. Each shelf has 3.4 mm holes under the tapped ones, and M3 x 8 screws come up through the 3 mm
    shelf, 5 mm into the 6 mm thread.
  - Nobody publishes CAD for the Pololu 2267 stepper or the TAL220B cell. HT Sensor's December 2024 catalog
    agrees with the cell's data sheet.
  - The SMC tubing needs no CAD.

The GT350 stays C. No dimensioned drawing or maker's CAD of it was found without a login (searched 2026-12-17):
ESAB's manual library and esab.com, Victor's old site in the Wayback Machine, Josef Gases' spec sheets, Airgas and
Grainger had none, and Zoro, GrabCAD and TraceParts blocked the runner or need a login. The nearest drawing is the
single-stage G350's, figure 7-2 of ESAB's G-series manual
[0056-3764](https://ldgsesabwe.blob.core.windows.net/instructionmanuals/BrandsVictor/0056-3764_AB.pdf). It is a
different regulator, but it shows the family's outlet 45 deg below horizontal; the photo-scaled GT350 outlet is at
48 deg. The retry searched ESAB's public Manual Finder (nothing for GT350 or G350; part 0781-4264 finds only other
manuals), Victor's regulator manual 0056-1625 (no dimensions) and likely file names in ESAB's manual store, with no
GT350 drawing found. ESAB's US product pages for the GT350 and G350 return 404.

## Design notes

### Weighing feeder (the whole module on the cell)

- **Why weigh the whole module.** The powder column rests on the disc. A cell that carries only the hopper misses
  about (outlet stress x outlet area), which is 15 to 30 g for a 3 cm2 outlet slot at 0.5-1 kPa (estimate), and that
  error drifts with the fill level. Loss-in-weight practice weighs the whole feeder, "mounting of a feeder on a
  weight scale ... or suspension of the feeder on load cells" ([Coperion K-Tron, Powder and Bulk Engineering,
  2018](https://coperion-live.azurewebsites.net/media/5195/2018_powderbulkengineering_20180901_0024_feeders_en.pdf)).
  Flexible connections at the inlet and the discharge are mandatory ([Coperion K-Tron
  2016](https://coperion-live.azurewebsites.net/media/4319/2016_en_tnc_improving-accuracy-in-pharma-feeders.pdf)).
- **Layout, from the floor up:** a neoprene pad, then a base plate. On the base, a shim carries the cantilevered
  TAL220B, two overload stops sit 1 mm under the module, and the electronics box (NAU7802, Tic T500) sits beside
  them. The load post on the cell's free end carries the module plate. Under the plate hangs the stepper. On the
  plate stand the grooved stainless disc (Ø100, a 3.5 x 0.3 mm groove at R 32: Metco's groove for up to 5 g/min,
  [DSE-0122](https://www.metcojoiningcladding.com/ecoma/files/DSE-0122_Twin150-LC_EN.pdf)) and the sealed
  aluminum housing (Ø150). The housing's lid holds the hopper collar.
- **Hopper:** 176 mL of 316L with a 15° cone (half-angle). That is mass flow for the low and expected powder
  (Arnold-McLean limit 28.4° and 19.7°, less Wassgren's 3° margin) and funnel flow for the high case, which still
  drains because the wall is steeper than the wall friction. Its outlet tube ends 0.3 mm over the disc, within the
  range of Metco's suction and spreader units (d = -0.2 to +1.5 mm, DSE-0122). It holds a 0.5 kg lot (110-120 mL) with room to spare. The screw cap seals, so
  the hopper can be filled in the glovebox and carried over.
- **Gas.** The carrier enters the housing and leaves with the powder through the PTFE pickup. Both lines are slack
  loops from the module to a clip post on the base, so only the loops cross from the weighed to the fixed side. The
  powder loop bends at R 110 or more. The gas loop bends at R 29, which is above the 15 mm minimum for TU0604; it
  carries no powder. A 1/8 NPT port takes a pressure transducer, used to correct the weight for pressure and for
  argon's buoyancy.
- **Cell load:** a 3.0 kg module plus a 0.5 kg lot is 70% of the 5 kg rating, and 76% with the hopper full (about
  785 g).
- **Caveat: creep and thermal drift.** The TAL220B's creep (±0.1 %FS over 3 min) and zero drift (±0.05 %FS per
  10 °C) come to ±5 g and ±2.5 g on the 5 kg cell ([data sheet](https://cdn.sparkfun.com/assets/e/5/f/5/6/TAL220B.pdf)).
  That is about what the feeder delivers in 3 minutes at 2 g/min (6 g). So the rate has to come from a fit over
  longer windows, at a steady temperature. The stepper hangs under the weighed plate and dissipates about 9 W at its
  rated 1.68 A (2 x I² x R with the data sheet's 1.65 ohm), so run it at reduced current. The plate, housing and lid
  are 1.9 kg of aluminum. A module lightened to about 2.1 kg (estimate) could sit on the 3 kg TAL220B, which would
  cut both figures by 40%, but a full hopper would then load that cell to about 97%. This is an open question for
  the bench test.

### Bought disc feeders (BOM H03)

- The NTO listing (BOM H03) was behind Alibaba's captcha from the runner, and through the lab Pi on 2026-12-17.
  Guessed store pages for the seller showed the same captcha, and Made-in-China's feeder pages list no NTO unit,
  so its size, hopper bottom and heel are unknown.
- The CAD draws a class proxy: the Raycham RC-PGF-S, a single-hopper touch-screen disc feeder of 35 x 45 x 100 cm
  with a 3 L hopper and a 10 x 0.8 mm groove (maker's page). Its stack is scaled from the maker's photo at
  2.01 mm/px. The proxy keeps the D grade, because it is another maker's product.
- Published cabinets range from 0.95 to 1.73 m tall and up to 647 x 671 mm. The fit table in `out/feeders-gas.md`
  shows that a pair of Guosheng-size units (533 x 480 x 1617 mm, 75 kg) would fit at X 1135-1615. A Greenstone dual
  (647 x 671 mm) or a Metco Twin 150 (645 x 622 mm) would not fit between the mixer and the robot scene (X 1700).
- **Second search (retry run, 2026-12-17 06:53-07:11 UTC).** No outline, mass, hopper size or count, hopper bottom,
  groove or remote input for the NTO unit turned up anywhere. The listing exists only on Alibaba. Its trade search,
  showroom pages, guessed seller minisites and the Spanish and German mirrors all showed the captcha, and 1688 showed
  its own. Made-in-China, AliExpress, Global Sources (403) and eBay (403) have no NTO feeder. The Wayback Machine
  has no copy either (CDX API, 07:51-08:08 UTC, while it answered only intermittently): 41 captures under
  `alibaba.com/product-detail/NTO*`, none of a feeder or cladding product, and none under `2024-`, `2025-` or
  `2026-New-NTO`. Its crawler gets Alibaba's captcha page too (`_____tmd_____/punish` captures). Through the lab
  Pi at 08:39-08:40 UTC, Global Sources loads, but its 24 results for "NTO powder feeder" are vibratory feeders,
  a formula maker and pet bowls; eBay's home page loads, but its search returns eBay's error page.
  - "NTO" is a Chinese cladding-head brand. Its reseller Demark, which the BOM audit also saw on Alibaba, shows the
    family's feeders on its
    [NTO head page](https://www.demarkchina.cn/laser-surface-treatmenta/laser-cladding-head/nto-laser-cladding-head-quenching-head.html):
    a white double-barrel cabinet on four casters, with a 7 in. class touch screen, a selector and start and stop
    buttons, a rotameter on each side panel and two clear tube hoppers on round disc housings, and a six-hopper
    version. It gives no dimensions.
  - Scaled from that photo at about 1.45 mm/px (an assumed 200 mm screen bezel, checked against the buttons' 22 mm-type
    bezels; estimate), the double-barrel cabinet is about 455 mm wide over its rotameters and 0.83-0.9 m to the hopper
    caps. Its depth is not visible. It would fit the floor zone if it is less than 680 mm deep.
  - That photo is not the H03 unit, which may have one hopper or two, so it doesn't raise the grade. The proxy stays
    the Raycham, whose maker publishes its size.
  - Five more cabinets with a published size are now in the fit table: Greenstone's PVS modular single tube
    (250 x 290 x 945 mm) and PVS cabinet (535 x 480 x 1400 mm), Xinghe Keer's monocular (600 x 500 x 1400 mm) and
    binocular (500 x 570 x 1300 mm), and Nistar's PFM01 (360 x 480 x 1355 mm, listed at about $8,000). Only
    Oerlikon Metco publishes a dimensioned outline drawing. None of them publishes a STEP.
  - **One cabinet, one tube or two (read 08:42 UTC).** Guosheng lists "Powder tube quantity 1/2" for its
    533 x 480 x 1617 mm, 75 kg cabinet (6 L per tube, 4-200 g/min, 1-25 L/min of carrier gas). Demark sells the
    two-tube version as its
    [laser cladding powder conveyor](https://www.demarkchina.cn/laser-surface-treatmenta/laser-cladding-head/laser-cladding-powder-conveyor.html),
    the page after its NTO head, with the same numbers. That page's photo shows the gray Guosheng-style cabinet,
    not the white one on the NTO head page, so it doesn't give the NTO unit's size either. One two-tube cabinet
    would serve both feed lines and fits at X 1135-1615, taking 533 mm along Y (the fit table's last row).

### Hoses and the Y mixer

- **Powder lines:** antistatic 6 x 4 mm polyurethane (SMC TAU0604, conductive, 15 mm kink radius), with
  compression fittings and no push-in fittings: a thermal-spray maker advises against quick-connect fittings on
  powder lines ([Thermach](https://www.thermach.com/post/technical-tip-why-quick-connect-fittings-don-t-belong-on-powder-feeders)).
- **Lines:** at 5 L/min of argon (estimate), the gas speed in the 4 mm bore is 6.63 m/s (Re 1,976), and transit
  takes 0.11-0.17 s per line (slip 0.8, estimate). Lengths: feeders to the mixer 0.80-0.93 m, mixer to the head 0.58-0.61 m.
- **The 159 mm bend:** the old main hose bent hardest where it left the mixer for the head. It now rises from the
  mixer to a clamp on the top rail through a fixed R 110 bend. From the clamp, the S-span to the plate gland's elbow
  stays above R 260 over the head's 0-200 mm of travel. It clears the frame rails by 14 mm at z = 0 (`checks.md`).
- **Mixer:** a 5-into-1 aluminum body with internal bores, six compression fittings, and plugs in the two spare
  inlets (0 and 2). It is ready for up to five feeders.

### Gas panel

A 600 x 520 x 3 mm aluminum plate carries the regulator on a bracket, four valves in a row (flow vertical), the
rotameter through the plate (Dwyer's surface-mount holes), two MFC shelves and six bulkhead unions along the top
edge. The outlets are carriers 2, 1 and 3, shield, chamber purge and a spare (that order lets the three carrier
lines leave without crossing). The room over each MFC's connector is 67 mm (shelf 1) and 79 mm (shelf 2), against
about 20 mm for a plug and its cable bend (estimate). Shelf 2 has 335 mm free for two more MFCs. The MFCs sit base
down on shelves because the BASIS 2 manual says the flow body must be mounted horizontally, with the flow arrow
parallel to the ground (Operation Manual rev 4, p. 5); the spec sheet adds that it is calibrated that way (p. 1).
Two M3 screws from under the shelf hold each MFC by its tapped base holes (spec sheet p. 3).

**Carrier lines.** Three 6 x 4 mm PU lines (SMC TU0604, R 15 minimum) run from the bulkhead unions' backs through the
40 mm gap behind the panel, down the machine's back-right corner outside the frame, and along the right side at Z 150.
They end at a carrier-gas inlet on each cabinet's back face (its position is an estimate: the NTO's is not published)
and at the weighing feeder's clip post, where the line continues as the feeder's gas loop. Line 3 passes under the
weighing feeder's powder hose, which arcs over the gas port, with 14 mm (baseline) and 11 mm (rack) to spare. The
panel's internal tubing (regulator, valves, MFCs, rotameter) is not drawn; it is sized below.

**Panel plumbing (sized, not drawn).** The numbers are in [`out/feeders-gas.md`](../out/feeders-gas.md) ("Gas panel
plumbing"), from `feeders_gas_flow.panel_plumbing()`, with argon's density and viscosity from the
[NIST WebBook](https://webbook.nist.gov/cgi/fluid.cgi?ID=C7440371&Type=IsoTherm&T=20&PLow=1.01325&PHigh=6.01325&PInc=0.5&TUnit=C&PUnit=bar&DUnit=kg%2Fm3&VisUnit=uPa*s).

- **Tube sizes.** The main and purge path (regulator, main valve, purge valve, rotameter) should be 10 x 6.5 mm
  (SMC TU1065, 27 mm minimum bend radius), and the carrier and shield branches 6 x 4 mm. At the gas budget's
  200 L/min purge and a 60 psig set point (estimate), a 4 mm bore runs 52 m/s and loses 0.54 bar per meter; a
  6.5 mm bore runs 20 m/s and loses 0.054 bar per meter. Dwyer also asks for piping at least the rotameter's
  1/2 in. port size ([RM manual](https://assets.omega.com/manuals/RM-Series_manual.pdf)). The BOM already listed a
  3/8 in. purge line; G09 now says 10 mm for the whole main path.
- **Valves and regulator are big enough.** Each ASCO 8262H022 has a 5/32 in. orifice and Cv 0.52 (catalog p. 32) and
  drops 0.27 bar at 200 L/min of argon ([Swagelok MS-06-84](https://www.swagelok.com/downloads/webcatalogs/EN/MS-06-84.pdf)
  gas equation); two are in series. 200 L/min of argon is 498 SCFH of air on a regulator chart, where the GT350's
  60 psig curve droops about 4 psi (Victor catalog p. 2-38, read by eye). This answers the question BOM G01 left open.
- **The rotameter tops out at 161 L/min of argon.** The RMC-104's 40-400 SCFH air scale reads 0.85 of itself on argon
  (the float balances rho v^2; a model), so 16-161 L/min. That covers the gas budget's 100 L/min purge but not
  200 L/min. The RMC-105 (60-600 SCFH air, same body, so the CAD would not change) reads 24-241 L/min. Open
  question 9.
- **Fittings that fit.** On the MFCs' 3/8 NPT ports, push-in male elbows (SMC KQ2L06-03S size: tube axis 22.6 mm
  from the port face, 12.8 mm body) take 58 mm between neighboring MFCs, and the shelves leave 61 mm; straight
  adapters would leave no room to turn the tube. The rotameter's 1/2 NPT ports are on its back, behind the plate
  (bottom rear in, top rear out). A 10 mm male elbow there (KQ2L10-04S size) reaches 37 mm behind the port face,
  inside the 43 mm that the plate and its 40 mm standoffs leave. A straight fitting plus a 27 mm bend would need
  about 59 mm. For the same reason the purge line should cross the plate through a bulkhead elbow (KQ2LE10-00), with
  the elbow behind. The chamber line then leaves from the rotameter's top-rear outlet, and the top-row union drawn
  for the chamber purge becomes a second spare.
- **Why it isn't drawn yet.** The 10 mm line's 27 mm bend radius does not fit the current layout. The regulator's
  outlet points down-left 62 mm above the plate's bottom edge, too low for the line to turn under the bracket and
  back up to a valve. A 10 mm outlet elbow on a valve laid flat would also hit the valve's own conduit hub (by
  0.25 mm). Drawing it means raising the regulator about 50 mm, with the shelves above it (open question 8).

## Checks

| Check | Baseline | Rack variant |
|---|---|---|
| Clashes, every build state | 0 (8 states) | 0 (7 states) |
| Tightest powder-line bend | 110 mm (main hose's fixed bend, weighing hose, weighing loop) | 110 mm |
| Feeder hoses to the mixer | 141.6 and 136.2 mm | 180.8 and 173.2 mm |
| Every powder line ≥ R 100 | yes | yes |
| Model | 153 parts, 688.5 kg | 135 parts, 750.6 kg |

`python custom-ded/check_all.py` passes (spelling, prices in prose, contact details, quick model checks).

## Files

- `custom-ded/cad/feeders_gas.py`: part builders, the layout (`LAY`), designed contacts (`JOINTS_FG`), the
  powder-line report, sources (`SRC_FG`) and the vendor files read (`VENDOR_FG`).
- `custom-ded/cad/feeders_gas_flow.py`: heel, mass-flow cone angle, line speed and transit (no CadQuery).
- `custom-ded/cad/feeders_gas_report.py`: writes `out/feeders-gas.md`, `out/feeders-gas.json` and
  `out/vendor-feeders-gas.json` (read by `fidelity.py`).
- `custom-ded/cad/feeders-gas/render_fg.py`: these stills, from an export.

Re-run, from the repo root:

```bash
python custom-ded/cad/model.py && python custom-ded/cad/model.py --variant rack
python custom-ded/cad/checks.py && python custom-ded/cad/checks.py --variant rack
python custom-ded/cad/feeders_gas_report.py && python custom-ded/cad/fidelity.py
python custom-ded/design/bom.py
xvfb-run -a python custom-ded/cad/feeders-gas/render_fg.py custom-ded/cad/out after
```

**Changes to shared files.** These cover only this subsystem's parts and rows:

- `model.py`: imports `feeders_gas`. `feeder_parts()` and `hose_route()` call it, the lower bay's gas-panel box
  is replaced by the panel's parts, and the flex hose's radius comes from `LAY`. The CHANGES entries "Feeders" and
  "Gas panel, O2 analyzer" are updated.
- `checks.py`: adds `JOINTS_FG`, the powder-line rows in the bend check, the cabinet, stand and panel modules in
  the fit check, and the report text.
- `fidelity.py`: the upgrade notes for `feed` and `gas`, and a hook that lists each subsystem's
  `out/vendor-*.json`.
- `custom-ded/design/bom.py`: rows H03-H06, G01-G04 and G09, edited in place with no new rows. Running it
  regenerates `bom.csv`, `out/bom-totals.md` and the cost table in `architecture.md`. G02 now has the maker's own
  price and lead time: Dwyer's store lists the RMC-104-SSV at $275.35, made to order in 3 weeks (read through the
  lab Pi at 08:11 UTC on 2026-12-17; curl from the runner gets a 403). The row had a reseller's $247.82 and 15+ weeks. The
  expected total rises by $28 and the rounded totals don't change. H06 and G09 (SMC tubing and fittings) stay
  estimates: the SMC distributor smcpneumatics.com answers "Access Denied" from the runner and through the lab Pi
  (08:45 UTC), and SMC's own prices need a login.

## Open questions and hand-offs

1. **Head (another child):** `model.head_parts()` builds the distributor ring, the four ring-to-jet hoses, the
   gland-to-ring hose, the plate gland and its elbow with subsystem `feed`, and they are still D on this branch.
   They ride on the head, so I left them to the head's reconstruction (PR 531 redraws them). The main hose ends at
   the gland elbow's side port. `feeders_gas.gland_end()` reads the gland (offset, riser and outlet angle) from the
   head's module when the model has it as `M.CH`, as PR 531 does, and otherwise uses this branch's envelope point,
   (head_x + 115, head_y, plate0 + 38). So when the two branches meet, keep `hose_route`'s one-line delegation to
   `FG.main_hose_route` and the hose follows the new gland with no further edit (item 10).
2. **NTO feeder size and hopper bottom:** ask the seller (Shenzhen YC-Mech) for an outline drawing, the hopper
   count and bottom (cone or stirred flat), the disc groove and the remote speed input. Messaging the seller needs an
   Alibaba sign-in, so a person has to ask. Then swap `CAB` in `feeders_gas.py` and re-run the
   checks. If the unit is taller than 1.25 m, it must start at X 1135 or more. If the seller can't send a drawing,
   the alternative is a feeder whose maker publishes its size (the fit table in `out/feeders-gas.md`). That
   would move these six parts to B or C. The nearest is one Guosheng-size two-tube cabinet (533 x 480 x 1617 mm,
   75 kg, 2 x 6 L), sold by Guosheng and by Demark: one cabinet serves both feed lines, and it fits.
3. **Heel in the feedstock study:** `custom-ded/lab-fit/feedstock_use.py` uses HEEL_G = 30 g. That is within the
   bought-feeder range above. The weighing feeder's heel is 0.05 g, so lots run on it waste almost nothing.
4. **O2 analyzer (BOM G05, the enclosure branch's):** PR 529 takes it over (`enclosure_parts.exhaust_parts`) but
   still draws main's box outside the right side panel at Z 1250-1400. A real analyzer should keep at least 69 mm
   from the weighing feeder's hose, or the hose moves.
5. **Animation and docs that still show the old shelf:** media/anim.py's name patterns (the animation was not
   re-rendered), `cad/README.md`'s footprint, mass, state 5 and powder-path paragraphs, `render.py`'s name lists,
   and `media/README.md`'s shot table. `cad/README.md`'s totals (mass, footprint, grades) change with every
   branch, so they are left for whoever merges the six. This branch removed the nine designed-contact rows in
   `checks.py` for the old shelf and its "Feeder 1/2 outlet hose" parts, which matched nothing, and fixed
   `model.py`'s docstring. A test merge showed that neither edit adds a conflict with the other five branches.
6. **BOM, for the integrator:** `bom.py`'s totals text counts only 2026-12-16 reads as live, so this run's
   2026-12-17 reads count as "reused". `architecture.md`'s sentence after the cost table still says the two disc
   feeders are $5,000 (estimate). They are now a listing read (line H03). The price audit in
   `custom-ded/design/audit/` read H03, G01, G02 and G03 too. Its G03 has 3 MFCs, this branch has 4.
7. **Controls (another child):** the C line for PWM-to-0-10 V converters has 4. Driving every MFC and both bought
   feeders by analog needs 6. The Alicats' RS-232 would need none.
8. **Not modeled:** the argon cylinder and its two-cylinder manifold (BOM G08), the panel's internal tubing, and
   the shield and purge lines from the panel into the chamber (they end at the head's and the chamber's ports).
   In the merged model (item 10), the shield line would end at the +x push-in elbow on the head's window block
   (PR 531's "Gas push-in fittings (2, window block)", 6 mm), which moves with Z like the main hose, and the purge
   line at PR 529's "Ar diffuser plenums (2)" low on the chamber's back wall, which have no inlet drawn yet. Once
   the plenums have one, the purge line can leave from the rotameter's top-rear outlet behind the panel.
   To draw the tubing, raise `GP["reg"]` by about 50 mm and `GP["shelves_v"]` with it, lay the main and purge
   valves flat on the 10 mm path along the bottom, and route as "Panel plumbing" says. Then add the fittings'
   contacts to `JOINTS_FG` and re-run the checks.
9. **Purge rotameter range (BOM G02):** the RMC-104 reads 16-161 L/min of argon. If purges at 200 L/min are wanted,
   order the RMC-105-SSV (24-241 L/min, same body) instead. The low end then rises from 16 to 24 L/min.
10. **Trial merge with the other five branches (local only, never pushed).** On 2026-12-17 at 06:15 UTC, again at
    07:05 UTC on the same heads, and at 08:13 UTC on this branch's `e9d06e15` (rotameter from Dwyer's STEP, the
    shorter KQ2E06-00A unions, the MFC screws) with the same five heads, I merged the heads of PRs 531 (coaxial
    head, `96bf6a80`), 536 (motion and bed, `d6be186b`), 538 (lower bay, `d043f8d4`), 529 (enclosure, `74aeee7e`)
    and 534 (laser and fiber, `86c1f717`) into this branch in a scratch worktree. Three conflicts, all mechanical:
    - `checks.py`: each branch appends its own `JOINTS += ...` line at the same spot. Keep all of them.
    - `model.py`, `hose_route`: keep this branch's one-line delegation (item 1). PR 531's `MIX_Z` and `HOSE_K` go
      with it; nothing else uses them.
    - `model.py`, `machine_parts`: PR 538 ends with `return LB.swap(...)` and PR 529 with `return ENC.swap(...)`.
      Chain them: keep PR 538's two lines above its return (the `sys.path` line and `from lower_bay import layout
      as LB`), then `ps = LB.swap(ps, sys.modules[__name__], state)`, then PR 529's return line. Dropping the import
      gives `NameError: name 'LB' is not defined`.

    The merged model (216 parts at 08:13, 215 before the MFC screws) built and passed `checks.py` in both variants
    each time. No clash involved this subsystem
    in any build state. The one clash was between two enclosure parts, the laser-safety window frame and the glove
    ports (36 mm³, state 7, in both variants). The main hose, now ending at PR 531's gland, keeps its 110 mm minimum radius at the rail
    bend. The span's own minimum radius is 283 mm or more, the hose clears the frame rails by 14.6 mm (14.1 on this
    branch), and it is 666-685 mm long instead of 580-608.
