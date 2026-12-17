# Dose chamber on FT-1: the design concept (issue 422)

1. **Ø40 bed (primary): it fits.** The concept uses a 30 x 42 pocket, 36 mm deep, in a Ø40 block grown 17 mm to -x. The head is 9 mm thick and carries a 3 mm fiberglass rope. The rod is a hollow 3/8 in. tube with its own gland. A second Zaber X-VSR20A stands 45 mm out to -x and reaches the rod with an arm, because the bed's stage takes the space under the pocket. The fit check finds no interference with FT-1 at either end of either piston's stroke; the closest moving parts are 3.0 mm apart (the arm and the bed's rod-end block). BOM about $4,500 to $5,500, of which about $3,000 is the stage.
2. **T3 bed (secondary): it costs a lot more.** 80 mm of piston travel needs a 304 sleeve through the deck and the box floor, with a flange and a boot because the hot block moves. The drive needs about 90 mm of vertical travel, and only 168 mm of height is free under the box, which Zaber's 150 mm stage doesn't fit. The cord stroke also uses all but 1.4 mm of the X-LSM150B's travel. The fit check found one interference, the grown block under the left exhaust union (25 mm³). A 4.7 mm notch in the block's back corner clears it, and the re-run finds none. BOM about $6,000 to $8,500.
3. **The purge is part of the seal.** The plenum under the head grows by one dose every layer. If it were sealed, the first steps of a build would pull it 26 mbar (Ø40) or 64 mbar (T3) below the box, drawing gas, and powder with it, down through the rope. The argon bleed up the hollow rod has to keep up with each step: 33 mL/min for the Ø40's 0.13 s step, or 9 mL/min if the step is slowed to 0.5 s. Through the Ø40 chamber that bleed is 0.44 mm/s, under the minimum fluidization velocity of 40 µm particles (1.1 mm/s, Wen-Yu estimate) but not under that of the 20 µm fines (0.28 mm/s).

Model: [`../../cad/dose_chamber.py`](../../cad/dose_chamber.py) (CadQuery; `parts`, `fit`, `render`). BOM:
[`../../cad/dose_bom.py`](../../cad/dose_bom.py) writes [`bom.csv`](bom.csv). The chamber's place, depth and step
come from the layout model ([`../layout.md`](../layout.md)). Frame and FT-1's parts come from `cad/ft_model.py`:
mm, x along the recoat stroke, powder plane z = 0.

| File | What |
|---|---|
| `dose_chamber_d40.step`, `.stl` | the Ø40 variant's new and changed parts, chamber full (dose stroke 0) |
| `dose_chamber_t3.step`, `.stl` | the T3 variant's (coarse) |
| `dims_d40.json`, `dims_t3.json` | every part's volume and box, the cord's travel, the purge numbers |
| `fit_d40.json`, `fit_t3.json`, `fit.md` | interference with FT-1's parts, and the recoater's travel |
| `clear_d40.json`, `clear_t3.json` | static gaps between the dose drive and the bed piston's drive under the box |
| `section_d40.png`, `section_t3.png` | section through the chamber, piston, gland and drives, at the start and end of a build |
| `overview_d40.png`, `overview_t3.png` | the variant in FT-1, from below and in front |
| `bom.csv` | new and changed parts, in `parts.csv`'s columns |

## Ø40 bed (primary)

| Part | Key dimensions (mm) |
|---|---|
| Block FPV-04 (replaces MK-03 on the dose route) | 97 x 80 x 40, x -57..40, y -40..40, z -40..0; Ø40.00 bore and overflow slot as MK-03 |
| Pocket | 30 x 42 R2 at x -54..-24, y -21..21: 4 mm of land to the bore, 3 mm back wall; 36 deep, so the floor is 4 mm thick |
| Head FPV-07 | 29.7 x 41.7 x 9 R1.85 (0.15 mm a side). A 3 x 3 rope groove at mid-height. The top runs from z -25 at the start of a build to -5 at the end |
| Plenum under the head | 2 mm at the start (2.5 cm³), 27.6 cm³ at the end |
| Rod FPV-08 | 3/8 in. x 0.035 in. 304 tube at (-45, 0), 6 mm -x of the pocket's center, 110 long. A welded top plug carries an M5 stud into a blind tap in the head; two Ø1.5 cross holes under the head |
| Gland FPV-10 | 24 x 44 x 12 at x -57..-33 on the box floor's underside, two FKM -110 O-rings, 2 x M4 into deck taps. It sits 3 mm from MK-07, which is unchanged |
| Dose stage FPV-01 | X-VSR20A-E01, platform center at (-90, 0), housing to -x. Its base is at z -197.6 on a 35 mm riser and a bracket plate extension (x -170..-90.5). Platform top runs from -124.6 to -104.6 |
| Arm FPV-11 | 83 x 32 x 25, x -118..-35, a slit clamp on the rod: 45 mm of reach, 3 mm from the bed's rod-end block (x -32) |
| Cord | 46 mm, clamped 12 mm -x of the carriage's center as today. The stroke runs from x -55.5 (1.5 behind the back lip) to 23.5 (79 mm); the carriage runs -43.5..35.5 of the X-LSM150B's -69.95..82.45 |

**Seal.** The head carries the same 3 mm fiberglass rope as the plates (H4), in a 3 x 3 groove. Its outside sits at
the pocket's wall; the head has 0.15 mm a side, against the plates' 0.1. The alternative is a 1/8 in. PTFE braided
packing in the same groove (FPV-18b, rated to 260 C). Wool felt is out because the block runs at about 200 C (MK-27's
note in `ft_model.py`). The gland under the box uses two FKM O-rings, rated -29 to 204 C (FPV-17), like MK-07's two. The rod
is a thin-wall 304 tube like MK-06, so it is also the thermal break. It is held in two places: the gland (on the box,
fixed) and the stage. In the hot block's floor it passes through a loose PTFE bushing, so the block's growth doesn't
load it.

**Drive and the space under the box.** The dose rod is 45 mm from the bed's rod, but a second X-VSR20A can't stand
under it: its 64 mm base would overlap the bed stage's base (x -32..32), and its housing and M8 connector would hit
the bed stage's. It also can't go above or below the bed stage, because the bed's rod-end block, gland and stroke fill
the height between them. Three ways round it were looked at:

- **A second X-VSR20A 45 mm out to -x, with an arm (chosen).** It is the same stage, protocol and daisy chain ftctl
  already drives (M2). Its 20 mm cover the 10 mm coupon build at dose factor 2, which needs 19.6 mm. Its own guide
  takes the arm's moment: 20 N of seal drag (estimate) at 45 mm is 0.9 N·m of the stage's 3 N·m (parts.csv M2). Its
  base clears the bed stage's base by 26 mm (its riser is 5.2 mm from the bed X-VSR20A's knob and M8 receptacles). The bed stage's USB and 48 V cables leave toward +y
  (motion-powder's routing), so they stay clear of it.
- **A NEMA 11 actuator.** Zaber's NA11B30-T4A (30 mm, $599) with an X-MCA-S controller ($537) is listed as option
  FPV-01c. On the rod's axis its 28 mm body would overlap the bed stage's base and the bed's rod-end block (x -32)
  by about 1 mm, so it needs the same arm, plus its own guide, a second controller and a home routine. That saves about
  $1,500 to $2,000.
- **A lever off the bed piston** (one actuator, the dose tied to the bed's step at about 2:1). Rejected: it gives no
  separate control of the dose factor, the first-layer leveling or the refill.

Zaber's X-VSR40A (about $3,000, 40 mm, no encoder) would allow a 15 mm build, or dose factor 2.5, with the same pocket made
46 mm or more deep (FPV-01b, not counted).

**Purge path.** The purge runs from FT-1's argon supply, teed off the gas panel's manifold ahead of the solenoids
(G10) so it runs whenever the cylinder is open, to a Dwyer RMA-150-SSV rotameter with its own needle valve (10-100 cc/min of air, about 8.5-85 mL/min of argon). From
there a 1/8 in. PFA service loop runs to a 3/8 x 1/8 in. reducing union on the rod's lower end, outside the box. The
gas goes up inside the hollow rod and out of two Ø1.5 cross holes into the plenum under the head. It can leave the
plenum two ways: up through the rope and the powder, or down through the floor's PTFE bushing into the box. Either
way the plenum stays above the box's pressure, so gas through the seal flows up. The bleed needs no hole of its own
in the box and no fitting on the 200 C block. Numbers from `dose_chamber.py purge` (in `dims_*.json`):

| | Ø40 | T3 |
|---|---:|---:|
| Step per layer (mm, layout model) / step time (s) | 0.059 / 0.13 | 0.219 / 0.17 |
| Plenum growth per layer (mm³) | 74 | 341 |
| Dip at the first step if sealed (mbar, isothermal) | 26 | 64 |
| Bleed that keeps up with the step (mL/min) | 33 | 121 |
| Bleed with the step slowed to 0.5 s (mL/min) | 9 | 41 |
| Superficial velocity through the chamber at that bleed (mm/s) | 0.44 | 1.3 |
| Minimum fluidization velocity, Wen-Yu in argon, 20 / 40 µm (mm/s) | 0.28 / 1.1 | 0.28 / 1.1 |

The velocity line assumes all of the bleed goes up through the powder; some leaves through the bushing instead.

**Refill by hand** (box open between builds):

1. Run the dose stage to 0, which puts the head top at -25.
2. Fill the 25 mm with 31 cm³ of powder, about 44 g loose or 47 g tapped, from the spatula through the funnel
   (FPV-25). The build doses 35-37 g of it.
3. Run one recoat stroke to strike the fill flush; the cord carries the excess over the plate into the overflow.
   Whether one stroke leaves the surface flat is for the dose-and-spread DEM.
4. The 150 mm rule scrapes the block's top clean.
5. To take the head out: disconnect the PFA line, loosen the arm's clamp, turn the rod from below to unscrew it from
   the head's M5 tap, and lift the head out from above.

The plenum catches any powder that gets past the seal; clean it with the head out.

## T3 bed (secondary, coarse)

| Part | Key dimensions (mm) |
|---|---|
| Block FPV-05 (replaces MK-24 on the dose route) | 161 x 91 x 40, x -93..68, y -37..54. The bore, slot and pocket are cut by wire EDM (FPV-06) |
| Pocket | 30 x 52 R2 through the block at x -90..-60, y -17.5..34.5. The X-LSM150B's travel caps it at 31.4 along x. 3.9 mm of land to the bore |
| Sleeve FPV-14 | 304, 30 x 52 inside, 1.5 wall, z -40..-100. A 3-sided top flange (4 x M3 into the block's underside, graphite gasket). The bottom plate (z -106..-100) carries the rod's gland, down to -114 |
| Box floor and deck | 39 x 61 R5 cut-outs. A 304 floor flange (59 x 81, O-ring face seal, 8 x M5 into deck taps) and a silicone boot to the sleeve: the block's growth moves the sleeve, about 0.4 mm there (estimate) |
| Head | 29.7 x 51.7 x 12. Top runs from -85 to -5 (80 mm). Plenum 3 mm at the start (4.7 cm³) and 129 cm³ at the end |
| Rod | 3/8 in. tube at (-75, 8.5), 122 long. The argon enters at the clamp block's side port |
| Drive | about 90 mm of vertical travel. The clamp's underside runs z -217..-137. The CAD draws a 48 x 50 x 162 envelope at x -160..-112 |
| Cord | 57 mm, clamped 22 mm -x of the carriage's center (today's hopper has 17). The stroke runs x -91.5..59.5 (151 mm); the carriage runs -69.5..81.5 of -69.95..82.45, with 0.45 mm spare at -x and 0.95 at +x |
| Leads | the block's heater and TC leads move from x -95 to -103, since the block now ends at -93 |

**What the T3 costs:**

- a second wire-EDM job;
- a sleeve, flange and boot through the box floor;
- a 39 x 61 hole in the box;
- a drive that doesn't fit under the box: Zaber's X-LRQ150AL-E01 (about $3,500, 100 N continuous) is at least its
  150 mm travel plus its carriage long, more than the 168 mm between MK-15's bracket plate and the box's underside,
  so either it hangs beside the bench or the bracket plate drops. Its length wasn't read;
- a 121 mL/min bleed at the layout model's step time.

At 30 mm long the T3 pocket has to be 85 mm deep for DF 2. The layout model's 50 or 80 mm pockets (53 or 35 mm
deep) need the X-LSM200B.

## Fit checks

`dose_chamber.py fit` builds FT-1 with the bed (`ft_model.build("FT-1", bed=...)`) and takes out the parts the
variant replaces: the block, its heaters, TC and leads, the hopper, its vibration motor, and the cord and its clamp.
It cuts the variant's holes from the deck and the box, then intersects every new part with every FT-1 part at both
ends of the dose stroke and both ends of the bed piston's (pz +5 and -15). Moving pairs closer than 5 mm are listed.
The recoater's bracket, arm, clamp and cord are swept over the whole stroke. The full lists are in [`fit.md`](fit.md),
and the static gaps under the box are in `clear_d40.json` and `clear_t3.json` (written by `render`).

| | Ø40 | T3 |
|---|---|---|
| Interferences | none | none, after a 4.7 mm notch in the block's back -x corner (x -93..-73.5, y 42..54, behind the cord's path). Without it the grown block met the underside of the left exhaust union (SS-810-6-6, x -123..-74.5, z from -3.7) by 25 mm³ |
| Closest moving pairs | the dose arm is 3.0 mm from the bed's rod-end block and its X-VSR20A platform (bed at +5); the dose gland is 3.2 mm above the bed's rod-end block at the top of its stroke; the union is 4.3 mm away | the sleeve is 2.5 mm from the T3 heater plate at the bottom of the plate's stroke (pz -15, where the plate hangs under the block) |
| Static, under the box | the dose gland is 3.0 mm from MK-07; the dose riser is 5.2 mm from the bed X-VSR20A's knob and receptacles; the riser stands on MK-15's plate and the extension | the stage envelope is 12.6 mm from MK-15; the floor flange is 15.5 mm from MK-07 |
| Box floor and deck | the rod runs in Ø14 holes, 2.2 mm all round | the sleeve runs in 39 x 61 cut-outs, 3 mm all round |
| Plate and land | the block's bore keeps MK-03's 0.1 mm to the plate; the two ropes are 4.0 mm apart across the land | as MK-24 |
| Recoater | cord x -55.5..23.5 (79 mm); carriage -43.5..35.5 of -69.95..82.45, 26 mm spare at -x; sweep clear | cord x -91.5..59.5 (151 mm); carriage -69.5..81.5, 0.45 and 0.95 mm spare; sweep clear |

## What changes on FT-1's existing parts

- **Well block.** MK-03 (Ø40) or MK-24 (T3) is replaced by FPV-04 or FPV-05 on the dose route; the originals stay
  for the hopper route. The heaters move: on the Ø40 two come from +x and two from -x at y ±30, 38 deep; on the T3 the
  -x pair are drilled 46 deep. The TC hole moves to the front face. Each block keeps its own four heaters (FPV-21), as
  `parts.csv` H1 does.
- **Recoater.** The hopper (MK-08 or MK-28), its vibration motor and its 12 V supply are off. The cord is re-clamped
  on a 4 mm bar hung from the same carriage arm (FPV-13).
- **Box floor (E1) and deck (MK-01).** Ø40: one Ø14 hole and 2 x M4 at (-45, 0). T3: a 39 x 61 R5 cut-out and 8 x M5.
- **Under the box.** MK-15's bracket plate gets an extension to x -170 (FPV-12). The bed X-VSR20A's cables
  already leave toward +y, so they stay as they are.
- **Controls and gas.** A third Zaber axis goes on the chain (FPV-03). C5's PS14S-48V37 (3.75 A) needs checking with
  three axes. The gas panel gets the bleed (FPV-19, FPV-19b, FPV-20). ftctl gets the dose step after the return
  stroke, as the layout model orders it.
- **Leads (H3).** Ø40: the bundle stays at x -95 and the +x pair run round the block's back (y 46). T3: x -103.
  `ft_model.py` draws these leads in detail: the KT-CP0013 tails, the M16878/4 extensions on splices, the loop
  clamp and the KMTXL-062U-6 block TC. This concept draws the re-routed bundle as plain pipes, so that detail
  needs redoing on the new route.
- **Standoffs.** Two more Macor standoffs go under the block's new end (FPV-23, from H4b's spare rod).

## BOM totals

`bom.csv` lists the new and changed parts only. Rows are tagged by bed in `group`; the quantity is in `FT1`. A
bed's total is its own rows plus the "both" rows. Rows with FT1 = 0 are options. Prices were read on 2026-12-16
between 22:38 and 22:48 UTC (each row has its URL and time), or reused from `parts.csv` where the part is the same.
Made parts are estimates: BYU shop hours at $65/h plus stock, as in `parts.csv` F2.

| Bed | Low | High | of which bought, read live |
|---|---:|---:|---|
| Ø40 | about $4,500 | about $5,500 | X-VSR20A-E01, about $3,000; rotameter, fittings, PFA, O-rings, tools |
| T3 | about $6,000 | about $8,500 | X-LRQ150AL-E01, about $3,500; wire EDM is an estimate (about $500 to $1,500) |

Not read: McMaster's pages came back empty to the fetch tool, so the rod tube, PTFE bushing and PTFE packing are
estimates. Swagelok shows prices only after a login, so S-LOK equivalents are priced instead. The O-ring is listed as
discontinued at Digi-Key, with 300 in stock.

## Open questions

1. **Seal drag** of the rope on the pocket's walls at 200 C. It sets the arm's moment (0.9 N·m at the estimated
   20 N) and the stage's load. Measure it on the bench.
2. **Bleed against the powder.** Slow the step to about 0.5 s, which drops the bleed to 9 mL/min. Put a pressure tap
   in the plenum and watch the chamber's surface for craters. The 20 µm fines fluidize at 0.28 mm/s.
3. **The Ø40 pocket's R2 corners** at 36 deep need a Ø4 end mill at 9 x D. R3 would take a Ø6 end mill instead.
4. **The T3 drive.** None of the Zaber stages read gives 90 mm of travel in 160 mm of height. Ask Zaber about the
   X-LRQ150's vertical rating and brake, or drop the bracket plate.
5. **Rod alignment.** The hot block's growth moves the T3 sleeve and its gland; a floating joint at the clamp would
   take it. The Ø40 rod passes the hot block in a loose bushing, so it doesn't need one.
6. **Three Zaber axes** on C5's supply, and ftctl's dose axis.
7. **FT-1V** (the 12 in. cube) was not looked at.
