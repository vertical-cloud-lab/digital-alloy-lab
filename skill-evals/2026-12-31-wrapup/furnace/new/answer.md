# Tube furnace v0.3: design check before ordering

Checked 2026-12-31 against `furnace/furnace_params_v0.3.yaml` (sha256 `645516a8182c…`), `bom_draft.csv` and the
tube datasheet. Every thermal number below is a design estimate from hand formulas and a 2D thermal model. Nothing
was built, measured or quoted.

## Verdict: no-go as drawn

v0.3 won't reach 1100 °C, and if it did it wouldn't be safe to run. The changes since v0.2 weren't small. Four of them
aren't in the changelog: the supply dropped from 230 V to 120 V, the water-cooled collars went, the double wall became
a single wall, and the end plugs got thinner. Two things that had to change didn't: the ramp rate and the heater wire.

1. **It stalls at about 440-560 °C.** The wire was sized for 230 V. At 120 V the same 25 m of 1.0 mm Kanthal A1 gives
   300 W, and v0.3 needs 1.06-1.37 kW to hold 1100 °C. The 70 mm bore lets about 3.5 times as much radiation escape
   from the hot zone toward the ends as the 42 mm bore did.
2. **The outer shell would run at 134-151 °C**, against your 60 °C touch limit.
3. **The O-rings would sit at about 200 °C**, which is the Viton limit with no margin. The hand-formula bounds are
   126-329 °C.
4. **The ramp is 15 °C/min.** The datasheet allows 8 °C/min for an 80 mm tube.
5. **Nothing independent of the controller cuts the power.** Once the heater is big enough to reach 1100 °C, a shorted
   SSR or a thermocouple that slips off the tube would drive the furnace past 1300 °C.

A corrected design that stays fairly slim passes every computed check with margin (option A below). It needs a new
heater winding, radiation shields in the bore, the collars back, a fan-cooled double wall, an 8 °C/min ramp, an
independent over-temperature cutout, a 15 A fuse and a heavier thermocouple.

## This week's order

| Item | Order as listed? | What to do |
|---|---|---|
| Kanthal A1, 25 m × 1.0 mm | **No**, not as one winding | Order **16 m of 1.6 mm** and wind it as one coil: 11.5 Ω cold, 12.0 Ω hot, 1.2 kW at 120 V, 10.0 A. Thicker wire also lasts longer at temperature. Alternatively, keep 25 m of 1.0 mm and wire it as two 12.5 m halves in parallel (also 11.5 Ω). That needs a center lead brought out through the insulation. Either way, order the former grooved to match: 51 turns at 5.9 mm pitch for the 1.6 mm wire, or 80 turns at 3.8 mm for the 1.0 mm wire. |
| Alumina tube 80 × 70 × 600 mm | **Yes** | 600 mm works if the bore gets radiation shields (change 2) and the ramp drops to 8 °C/min. The tube is rated 1700 °C. |
| Fiber board 50 mm, 2 sheets | **Hold** until you choose the body | Option A keeps 50 mm board inside a fan-cooled double wall (about 255 mm OD). Option B uses 100 mm board (about 355 mm OD). For either, specify a classification temperature of at least 1260 °C: the winding runs at about 1125-1160 °C. |

The flanges, the fuse, the thermocouple and an over-temperature cutout with its contactor need changing too (list below).

## What changed between v0.2 and v0.3

The changelog lists three items. The parameter files differ in eight design values:

| Value | v0.2 | v0.3 | In changelog | v0.2 result it invalidates |
|---|---|---|---|---|
| Tube OD / ID | 50 / 42 mm | 80 / 70 mm | yes | ramp limit, O-ring, heat loss, purge time |
| Former OD | 70 mm | 100 mm | no (follows from the tube) | heat loss, winding pitch |
| Supply | 230 V | 120 V | no (implied by "new bench") | heater power, current, fuse |
| Board thickness | 100 mm | 50 mm | "slimmer body" | heat loss, skin |
| End plugs | 75 mm | 50 mm | no | end losses, O-ring |
| Shell | double wall, 25 mm fan-cooled gap | single wall | no | skin |
| Flange cooling | water-cooled collars | none | no | O-ring |
| Ramp, wire, controls | 15 °C/min, 25 m × 1.0 mm, software alarm | unchanged | n/a | the ramp limit and the wire size both depend on changed values |

Four v0.2 passes no longer hold: heater power, skin, O-ring and ramp. Two checks fail for v0.2 as well:

- **Over-temperature protection.** v0.2's criterion was "alarm present". That isn't enough, because the alarm runs on the
  same controller and the same thermocouple as the control loop. I checked against a stricter criterion: a second
  sensor and a latching limit that opens its own contactor.
- **Thermocouple rating.** v0.2 didn't check it.

## Results

I wrote each criterion down before computing anything. Options A and B are the corrected designs (`checks/variants.yaml`).
Ranges come from the hand formulas and two runs of the 2D model (method at the end).

| Check | Pass if (source) | v0.3 as drawn | Option A: 50 mm board, fixed, 255 mm OD | Option B: 100 mm board, fixed, 355 mm OD |
|---|---|---|---|---|
| Heater power at 120 V vs loss at 1100 °C | ≥ 1.25 × loss (v0.2 report) | **FAIL**: 300 W vs 1.06-1.37 kW, ratio 0.22-0.28 | PASS: 1.2 kW vs 0.64-0.73 kW, 1.64-1.89; still reaches 1100 °C at 108 V (972 W) | PASS: 1.2 kW vs 0.50-0.66 kW, 1.82-2.4 |
| Surface load at 126 V | ≤ 2.5 W/cm² (v0.2 report, Kanthal handbook) | PASS: 0.42 | PASS: 1.64 | PASS: 1.64 |
| Current at 126 V, cold | ≤ 80 % of the fuse; ≤ 12 A on a 15 A circuit (NEC 210.23(A)(1)); ≤ 15 A cord | PASS: 2.7 A | 10.9 A. **The BOM's 10 A fuse fails**; a 15 A fuse and the circuit pass | as A |
| Outer skin, steady at 1100 °C | ≤ 60 °C (v0.2 report) | **FAIL**: 134-151 °C | PASS, rough: ~50 °C | PASS, rough: ~37 °C |
| End faces of the body | ≤ 60 °C or guarded | **FAIL**: 110-160 °C | **FAIL** unless the double wall also covers the ends: 92-160 °C | **FAIL**: 62-128 °C |
| Viton O-ring | ≤ 200 °C (params) | **FAIL**: ~203 °C, up to 242 °C | Set by the collar, which takes ~75 W. With shields and no water: ~111 °C (86-138 °C) | as A |
| Exposed tube between body and flange | ≤ 60 °C or guarded | 558 °C where it leaves the body | 347 °C | 265 °C |
| Ramp | ≤ 8 °C/min for 50 < OD ≤ 80 mm (datasheet) | **FAIL**: 15 | PASS: 8 | PASS: 8 |
| Uncontrolled cool-down from 1100 °C | ≤ 8 °C/min (datasheet) | n/a (never gets there) | **MARGINAL**: ~10 °C/min for the first minutes, ~7 after | **MARGINAL**: ~8, then ~4 |
| Over-temperature cutout | own sensor and latching limit, own contactor, independent of PID and SSR | **FAIL**: software alarm only | PASS (added) | PASS (added) |
| Control thermocouple | suggested limit ≥ 1100 °C (ASTM E608 table) | **FAIL**: 1.5 mm sheath, ~920 °C | PASS: 6 mm sheath, ~1150 °C | as A |
| Argon purge | ≥ 5 tube volumes before heating (v0.2 report) | 2.31 L tube: wait **23 min** at 0.5 L/min (v0.2: 9) | as drawn | as drawn |
| 2-inch wafer | lies flat with 2 mm each side | PASS on a boat holding it 13-57 mm above the tube bottom; zone within 5 K is 56 mm long, wafer is 51 mm | 81 mm zone | 84 mm zone |
| Tube rating | ≥ 1100 °C (datasheet) | PASS: 1700 °C | PASS | PASS |
| Gradient where the tube leaves the hot zone | "changing gradually" (datasheet, no number) | 7.5 K/mm (v0.2: 7.4) | 14.4 K/mm | 13.1 K/mm |

![Heater power against heat loss](checks/figures/heat_balance.png)

*Heat loss against hot-zone temperature. Lines are the hand formulas and circles the 2D model; dashed lines are heater
power. v0.3 as drawn stops heating at 440-560 °C. Both corrected options reach 1100 °C with margin, and 1.2 kW is
close to the most a 15 A, 120 V outlet can feed. For v0.3 the hand line assumes the bore walls lose no heat, so the
circles are the better estimate. All values are estimates.*

![Tube temperature from center to flange](checks/figures/tube_temperature.png)

*Tube wall temperature at 1100 °C from the 2D model. Left: the zone within 5 K of the center, with the edge of a
2-inch wafer marked. Right: center to flange, with the O-ring limit. Without shields or collars the flange (red square)
sits at the 200 °C limit. Shields alone bring it to about 110 °C and lengthen the uniform zone from 56 to 81 mm.*

![Skin temperature against insulation](checks/figures/skin_vs_insulation.png)

*Outer skin against board thickness for a single painted wall. Meeting 60 °C that way takes about 167 mm of board
(437 mm OD), more than v0.2. The diamonds are the fan-cooled double-wall options, from a rough model; the fan is not
specified in either version.*

## Changes, in priority order

1. **Rewind the heater for 120 V.** This is the wire order. Use 16 m of 1.6 mm Kanthal A1 as one coil, or the 25 m of
   1.0 mm as two parallel halves: 11.5 Ω cold, 1.2 kW at 120 V, 10.0 A, 10.9 A at 126 V. That is close to the most
   the outlet can feed: 12 A continuous, about 1.3 kW. With option A the margin is 1.64-1.89. It is still 1.41 if the
   installed board conducts 30 % worse than its datasheet.
2. **Put radiation shields in the bore at each end of the heated zone.** Stacked alumina discs or fiber plugs both
   work. Without them:
   - No heater on this outlet meets the margin: v0.3 with the new wire gets 0.88-1.13.
   - The O-rings sit near 200 °C.
   - The uniform zone is only 56 mm.

   With them the loss falls by about 40 % (1.06 → 0.64 kW), and the O-rings stay near 110 °C even without water. Keep
   the shields at the edge of the heated zone: moving them 50 mm outward costs about 200 W and shortens the uniform
   zone (sweep in `checks/results/extra.json`). They have to come out to load a sample, and the purge has to get past
   them.
3. **Add an over-temperature cutout that doesn't depend on the controller.** It needs its own thermocouple at the
   winding, a latching limit controller with manual reset, and a contactor in series with the SSR. SSRs usually fail
   shorted. With the 1.2 kW heater, a shorted SSR at 126 V would push the furnace past 1300 °C: above the board's
   1260 °C class and toward the element's 1400 °C limit. Set the trip from first-heat readings, a little above the
   highest normal winding temperature (about 1125-1160 °C in the model), and test it at a low setting first.
4. **Set the ramp to 8 °C/min or less, both heating and cooling.** Program the cool-down rather than switching off.
   Heating to 1100 °C takes about 2.2-2.4 h, because the ramp slows near the top. After a trip or a power cut at
   1100 °C the tube cools at roughly 7-10 °C/min at first, a little over the limit. There's no cheap fix for that, so
   measure it at first heat.
5. **Make the outside safe to touch.** A single wall can't meet 60 °C at a slim size, so this means a fan-cooled
   double wall:
   - **Option A** keeps 50 mm board with a 25 mm gap (255 mm OD). The inner shell needs a bare stainless, aluminized
     or foil-faced outer surface: painted, as in v0.2, it gives about 70 °C even at 10 L/s. The fan should push
     10-20 L/s (20-40 CFM) through the gap. The model gives about 50 °C in a 25 °C room, 60 °C in a 35 °C corner at
     10 L/s, and 43-53 °C at 20 L/s. The model is rough.
   - **Option B** uses 100 mm board with the same double wall (355 mm OD): about 37 °C and less loss.

   For either option:
   - Carry the double wall, or a ventilated cover, over the end faces. They reach 62-160 °C otherwise, which v0.2 also
     missed.
   - Put perforated guards and hot-surface labels over the exposed tube ends (265-560 °C) and the flanges.
6. **Bring the water-cooled collars back if the new bench has water.** With shields they are margin rather than a
   necessity: the O-ring stays near 111 °C without water (86-138 °C across the uncertain inputs), so a water failure
   isn't a hazard. Each collar takes about 75 W, so a few tenths of a L/min per collar is plenty. Without shields the
   collars are essential.
7. **Electrical.**
   - Use a 15 A time-delay fuse instead of the 10 A one.
   - Confirm nothing else significant is on the bench's 15 A circuit: the furnace alone takes 10-11 A of the 12 A
     allowed.
   - Heat-sink the SSR (about 12 W at 10 A) and keep it away from the shell.
8. **Control thermocouple.** For long life a 1.5 mm Type K sheath is good to about 920 °C. Use a 4.5-6 mm sheathed
   Type N (steadier than K above 1000 °C) or Type K, rated about 1150 °C. A 6 mm sheath won't fit between tube and
   former, so bring it in through a radial hole in the board and former to the tube wall. Specify the former's inside
   diameter: I assumed 86 mm, a 3 mm radial gap.
9. **Flanges.** ISO-KF stops at DN50, so "KF flange 80 mm" isn't a standard part. Order compression end flanges for an
   80 mm OD tube with KF ports. Support the flanges and gas lines separately so nothing bends the tube; the datasheet
   asks for that.
10. **Gas.**
    - Nothing in the design limits tube pressure. Add a bubbler or relief valve (a few psi) on the outlet, so a blocked
      exhaust can't pressurize the tube or blow off an end cap.
    - Confirm the new bench has the fume hood the design vents to.
    - Purge for 23 min before heating. Five volumes leaves about 0.14 % oxygen if the tube mixes well; if your films
      are sensitive to that, purge longer or pump and backfill.

## Requirements that conflict

- **Slim, single wall and ≤ 60 °C can't all hold.** A single wall needs about 167 mm of board, 437 mm OD. Staying slim
  means the double wall: option A is 255 mm against 202 mm as drawn. If 255 mm doesn't fit under the shelf, the choices
  are to move the furnace, raise the shelf, or accept a hot shell behind a guard. That's your decision. The shelf
  clearance isn't in the files.
- **The 15 A, 120 V outlet caps the heater at about 1.3 kW.** Without shields the loss (1.06-1.37 kW) is more than any
  heater on this outlet can supply with margin. A 20 A or 208/240 V circuit would raise the cap, but it wouldn't fix
  the skin or the O-rings.

## How the numbers were computed, and how far to trust them

- **One script, one source.** `checks/furnace_checks.py` reads design values only from
  `furnace/furnace_params_v0.*.yaml`. It reads the other inputs and the pass criteria, each with its source, from
  `checks/check_inputs.yaml`. The options are overrides on v0.3 in `checks/variants.yaml`. It computes every verdict
  from the result and the criterion, and writes `checks/results/*.json`. Each result file is stamped with the
  parameter file's hash (v0.3 `645516a8182c`, v0.2 `a5cd54494636`) and the hashes of the inputs and the script. It runs
  in about a minute: `python checks/furnace_checks.py` (needs numpy, scipy, matplotlib and pyyaml).
- **Hand formulas.** The script uses:
  - 1D radial conduction through the board, with conductivity at the mean temperature as the vendor data are given;
  - natural convection and radiation from the shell;
  - 1D end plugs;
  - a fin model of each tube end with the flange as a lumped tip;
  - bore radiation bounded between the direct view to the end cap and an adiabatic-wall transmission;
  - a gap-flow model for the double wall.
- **2D model.** It is axisymmetric: conduction through the board, former, air gap and tube with temperature-dependent
  conductivity, and gray-body radiation along the bore from view factors. I ran it two ways:
  - With the heated zone held at 1100 °C, the hand formulas' assumption. That gives a like-for-like comparison.
  - With a uniform winding whose power is adjusted until the center thermocouple reads 1100 °C. This is closer to the
    real furnace, because the ends of the hot zone droop. It also gives the uniform zone and the winding temperature.
- **Agreement between the methods.**
  - With the bore shielded, the hand formulas and the fixed-temperature 2D run agree within 4 %: 727 vs 699 W for v0.3,
    730 vs 700 W for option A.
  - The hand end-plug formula overstates the thick body's loss (659 vs 545 W).
  - Without shields the hand formulas can only bound the bore radiation, at 0.76-1.32 kW for v0.3.
  - Coarse and fine 2D meshes agree within 0.2 % on loss.
- **Regression on v0.2.**
  - The script reproduces the v0.2 report's electrical and purge numbers: 46.2 Ω, 1.10 kW, 4.8 A, 1.4 W/cm², 0.83 L.
  - Its heat loss for v0.2 is 412-619 W against the report's 640 W.
  - Its double-wall skin is 45 °C against the report's 48 °C, with an assumed 10 L/s fan.
- **Sensitivity**, one input at a time:
  - Board 30 % more conductive: loss +10-18 %, single-wall skin +22 K.
  - Hot face 50 K hotter: loss +6-11 %.
  - Flange area halved or doubled: O-ring 152-256 °C without shields, 86-138 °C with them.
  - Tube and flange emissivity: O-ring ±5-15 K.
  - Room at 35 °C: skin +6-10 K.
  - Former conductivity from 1 to 4 W/m K: negligible.
- **Estimates and assumptions.**
  - Every thermal number here is an estimate.
  - Inputs with no data, all labeled in `check_inputs.yaml`: flange size and emissivity, former material and inside
    diameter, board density, alumina emissivity, double-wall fan flow, room temperature.
  - Two values I quoted from memory should be confirmed with the supplier or the standard: the thermocouple sheath
    limits (ASTM E608) and the 108 V low line.

## Not checked

- **The shelf.** Its clearance and material are unknown, and so is how hot its underside gets with 0.5-0.7 kW rising
  off the furnace.
- **Room 114.**
  - Whether the bench has the hood the design vents to, and what else is on the 15 A circuit.
  - Oxygen depletion if a cylinder emptied into the room. A typical ~9.5 m³ argon cylinder needs about 140 m³ of room
    to stay above 19.5 % oxygen with no ventilation. Check your real cylinder and room.
- **The gas train:** regulator, flowmeter, relief and leak test.
- **The collars:** their design, and whether the new bench has water.
- **Thermal stress at the hot-zone edge.** With shields the temperature drop there is about twice as steep as in v0.2
  (14 vs 7.4 K/mm), on a larger tube. The datasheet asks for gradual change but gives no number. Ask the tube vendor
  for an axial-gradient limit. Commercial tube furnaces do use shields this way.
- **Transients**, other than the first minutes of a cool-down.
- **The wire.** Its temperature above the former, about 20-40 K from the surface load, and element life.
- **The electrical build:** shell grounding, insulation leakage at temperature (matters if the outlet is GFCI
  protected), terminal temperatures and SSR heat-sink sizing.
- **The board.** Whether two sheets are enough material, since the sheet size isn't given, and the board grade. Cut
  and handle it with dust control and a respirator: alumina-silica fiber is classed as a possible carcinogen, and fiber
  that has run above about 1000 °C can contain cristobalite.

## At first heat, measure before trusting the model

- **Ventilate the first heat.** New board burns off its binder.
- **Test the over-temperature cutout** at a low setting before anything else.
- **Step up and hold** at 400, 600, 800, 1000 and 1100 °C.
  - At each hold, record:
    - the controller output: output × heater power gives the hold power;
    - the temperatures of the skin, end faces, exposed tube, and flange (a thermocouple beside the O-ring);
    - the shelf underside;
    - the collar water's temperature rise.
  - Option A's 2D model predicts hold powers of 187, 292, 416, 559 and 636 W at those steps; the hand formulas give
    more.
  - Stop and re-check if the hold power runs more than about 25 % above these, or the flange heads past 150 °C.
- **Measure the free cooling rate.** From 600 °C, turn the heater off for 10 minutes and log the rate. Scale it to
  1100 °C to test the 7-10 °C/min estimate.
- **Profile the tube at 1100 °C** with a second thermocouple to find the real uniform zone, with a boat in place.

## Files

- `checks/furnace_checks.py`: the check script: both thermal methods, every check, and the figures.
- `checks/check_inputs.yaml`: inputs not in the design and the pass criteria, each with its source.
- `checks/variants.yaml`: the corrected options and the single-change cases, written as overrides on v0.3.
- `checks/results/*.json`: every number, per case: `v0.2`, `v0.3`, `v0.3_heater_1.6mm`, `v0.3_heater_2x12.5m`,
  `v0.3_shields`, `v0.3_collars`, `fix_slim` (option A) and `fix_thick` (option B). `verdicts.json` has the verdict
  table and `extra.json` the sweeps and sensitivity.
- `checks/figures/`: `heat_balance.png`, `tube_temperature.png` and `skin_vs_insulation.png`.
