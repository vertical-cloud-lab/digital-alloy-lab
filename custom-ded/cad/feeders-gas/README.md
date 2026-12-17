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
- **Checks:** `checks.py` finds 0 clashes in all 8 build states of the baseline and all 7 of the rack variant.
- **Grades** (60 parts in this subsystem): A 2, B 23, C 1, D 6, M 28. The six D parts are the two bought feeders,
  three parts each. They are drawn as a class proxy (Raycham RC-PGF-S, 35 x 45 x 100 cm) because the NTO listing
  showed a captcha from the runner and through the lab Pi. If the real unit is bigger, a pair of Guosheng-size
  cabinets (533 x 480 x 1617 mm) would still fit the floor zone. A Greenstone or Metco dual-hopper cabinet would not.

## Before and after

| | Before (main at 6ff38827) | After (this branch) |
|---|---|---|
| Machine | ![](before-machine.png) | ![](after-machine.png) |
| Powder path | ![](before-powder-path.png) | ![](after-powder-path.png) |
| Gas panel | ![](before-gas-panel.png) | ![](after-gas-panel.png) |
| Weighing feeder (new) | | ![](after-weighing-feeder.png) |
| Weighing feeder, cut through its axis | | ![](after-weighing-feeder-section.png) |
| Mixer and the main hose's bend | | ![](after-mixer.png) |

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
| Alicat BASIS 2 MFCs: 3 x BC-010L (carriers), 1 x BC-050L (shield) | B | spec sheet DOC-SPECS-BASIS p. 3; connector position scaled (C) |
| ASCO 8262H022 24/DC solenoid valves (4: main, purge, carrier, shield) | B | ASCO 8262/8263 catalog, construction ref. 4 |
| Dwyer RMC-104-SSV purge rotameter, surface-mounted | B | Bulletin F-43 fig. 2; valve knob scaled (C) |
| Victor GT350-60-580 two-stage regulator, CGA 580 | C | catalog size and mass; gauges and ports scaled from a photo |
| SMC KQ2E06-00 bulkhead unions (6) | B | SMC KQ2 catalog |
| TAL220B 5 kg load cell | B | data sheet |
| Adafruit 4538 NAU7802 amplifier | A | Adafruit's STEP |
| Pololu Tic T500 stepper controller | A | Pololu's STEP |
| Pololu 2267 NEMA 17 stepper | B | data sheet and dimension diagram |
| ISO 4762 M5 x 16 lid screws | B | the standard |
| Antistatic 6 x 4 PU powder hoses (SMC TAU0604); carrier lines and the gas loop (TU0604) | B | SMC tubing catalogs |
| Bought disc feeders (2 x cabinet, disc housing and hopper, outlet fitting) | D | class proxy: Raycham RC-PGF-S maker's page and scaled photo |
| Weighing feeder made parts, stand, mixer and its bracket, clamp, panel plate, shelves, brackets, standoffs | M | designed here (`feeders_gas.py`) |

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

### Hoses and the Y mixer

- **Powder lines:** antistatic 6 x 4 mm polyurethane (SMC TAU0604, conductive, 15 mm kink radius), with
  compression fittings and no push-in fittings: a thermal-spray maker advises against quick-connect fittings on
  powder lines ([Thermach](https://www.thermach.com/post/technical-tip-why-quick-connect-fittings-don-t-belong-on-powder-feeders)).
- **Lines:** at 5 L/min of argon (estimate), the gas speed in the 4 mm bore is 6.63 m/s (Re 1,940), and transit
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
about 20 mm for a plug and its cable bend (estimate). Shelf 2 has 335 mm free for two more MFCs.

**Carrier lines.** Three 6 x 4 mm PU lines (SMC TU0604, R 15 minimum) run from the bulkhead unions' backs through the
40 mm gap behind the panel, down the machine's back-right corner outside the frame, and along the right side at Z 150.
They end at a carrier-gas inlet on each cabinet's back face (its position is an estimate: the NTO's is not published)
and at the weighing feeder's clip post, where the line continues as the feeder's gas loop. Line 3 passes under the
weighing feeder's powder hose, which arcs over the gas port, with 14 mm (baseline) and 11 mm (rack) to spare. The
panel's internal tubing (regulator, valves, MFCs, rotameter) is not drawn.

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
  regenerates `bom.csv`, `out/bom-totals.md` and the cost table in `architecture.md`.

## Open questions and hand-offs

1. **Head (another child):** `model.head_parts()` builds the distributor ring, the four ring-to-jet hoses, the
   gland-to-ring hose, the plate gland and its elbow with subsystem `feed`, and they are still D. They ride on the
   head, so I left them to the head's reconstruction. The main hose ends at the elbow's side port, (head_x + 115,
   head_y, plate0 + 38). If the gland moves, `feeders_gas.main_hose_span()` needs the new point.
2. **NTO feeder size and hopper bottom:** ask the seller (Shenzhen YC-Mech) for an outline drawing, the hopper
   bottom (cone or stirred flat) and the remote speed input. Then swap `CAB` in `feeders_gas.py` and re-run the
   checks. If the unit is taller than 1.25 m, it must start at X 1135 or more.
3. **Heel in the feedstock study:** `custom-ded/lab-fit/feedstock_use.py` uses HEEL_G = 30 g. That is within the
   bought-feeder range above. The weighing feeder's heel is 0.05 g, so lots run on it waste almost nothing.
4. **O2 analyzer (BOM G05, no owner here):** it is still a box outside the right side panel at Z 1250-1400. A real
   analyzer should keep at least 69 mm from the weighing feeder's hose, or the hose moves.
5. **Animation and docs that still show the old shelf:** media/anim.py's name patterns (the animation was not
   re-rendered), `model.py`'s docstring line 4 ("two powder feeders on a side shelf"), `cad/README.md`'s
   footprint, state 5 and powder-path paragraphs, `render.py`'s name lists, and `media/README.md`'s shot table.
   `checks.py` still has nine designed-contact rows for the old shelf and its "Feeder 1/2 outlet hose" parts.
   They match nothing now. I left them so that the rows next to them, which other children edit, merge cleanly.
6. **BOM, for the integrator:** `bom.py`'s totals text counts only 2026-12-16 reads as live, so this run's
   2026-12-17 reads count as "reused". `architecture.md`'s sentence after the cost table still says the two disc
   feeders are $5,000 (estimate). They are now a listing read (line H03). The price audit in
   `custom-ded/design/audit/` read H03, G01, G02 and G03 too. Its G03 has 3 MFCs, this branch has 4.
7. **Controls (another child):** the C line for PWM-to-0-10 V converters has 4. Driving every MFC and both bought
   feeders by analog needs 6. The Alicats' RS-232 would need none.
8. **Not modeled:** the argon cylinder and its two-cylinder manifold (BOM G08), the panel's internal tubing, and
   the shield and purge lines from the panel into the chamber (they end at the head's and the chamber's ports).
