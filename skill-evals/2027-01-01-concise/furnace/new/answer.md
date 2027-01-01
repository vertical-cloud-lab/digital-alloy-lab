# Tube furnace v0.3: design check before ordering

**Verdict: v0.3 as drawn is a no-go. Don't order the BOM as it stands.** The BOM's heater wire (25 m of 1.0 mm Kanthal A1) was
sized for v0.2's 230 V supply. On the new bench's 120 V outlet it gives about 300 W, while the 80 mm furnace loses about
870-1040 W at 1100 C, so it would top out near 570 C. The only over-temperature protection is the controller's own software
alarm, which a shorted SSR or a loose thermocouple defeats. The O-rings and the outer skin would run far over their
limits, and no ISO-KF flange fits an 80 mm tube.

**With the changes below it's a go.** The revised design
(`check_v0.3/proposed/furnace_params_v0.4-candidate.yaml`) passes every check I ran but one: after a power cut at 1100 C,
the tube cools up to 7 % faster than its datasheet limit for about 5 min. Whether to accept that, and the body size under
the shelf, are yours to decide. Every temperature, power and rate here is a model estimate, not a measurement. Each comes
from a 2D heat-flow model and is cross-checked with hand calculations (numbers given as 2D / hand).

## What to order this week

1. **Heater wire: change it.** Order about 20 m of Kanthal A1, 1.63 mm (14 AWG). Wind 16.5 m of it: that is 11.5 ohm cold
   and 11.9 ohm at 1100 C, giving 1.2 kW at 120 V and 1.09 kW at the 114 V low line. Cut it to 11.5 ohm by measurement
   (11-12 ohm is fine). Other parts that follow from the new wire:
   - Current: it draws 11.0 A cold at 126 V. That is inside the 12 A continuous limit of a 15 A circuit, so the circuit
     has to be dedicated to the furnace.
   - Fuse: change it from 10 A to 15 A. A 10 A fuse would blow.
   - Former: grooves for 1.63 mm wire at about 5.7 mm pitch (52-53 turns over 300 mm), and an ID of at least 84 mm.
     The BOM's former is grooved for the old wire.
2. **Tube: 80 x 70 mm is right for 2-inch wafers, but order it 700 mm long, not 600.**
   - With uncooled flanges, the extra 50 mm at each end keeps the O-rings at 130 / 125 C (121-149 C across the uncertain
     inputs).
   - A 600 mm tube with no water puts them at about 196 C, right at Viton's 200 C.
   - If the bench has cooling water, water-cooled collars bring the O-rings to about 52 C. With the 700 mm tube the water
     is optional: if it stops, the O-rings go back to 130 C.
3. **Insulation: 50 mm board still works, with these changes.**
   - **Grade.** The BOM gives none. The hot face runs at about 1125 C. A standard 1260 C board passes, but I'd buy a
     1400 C grade, at least for the inner layer.
   - **End insulation 75 mm (v0.2's value), not v0.3's 50 mm.** This cuts the loss by about 60 W and keeps the cooling
     after a power cut close to the tube's limit (the "Decisions" section below). It makes the body 50 mm longer, not
     taller.
   - **Two in-tube plugs**, cut from the same fiber to fit the 70 mm bore, 50 mm long. Put their faces 25 mm outside each
     end of the heated zone. Without them the loss is about 980 W, which is too close to what the heater gives on a low line.
   - **Body.** 50 mm board in v0.3's single-wall body leaves the skin at about 140 C. The proposed body adds a 25 mm
     fan-cooled gap and an outer wall, with the gap faces left unpainted: skin 42 / 43 C, 52 C in a 35 C room. The body
     becomes 255 mm across instead of 202 mm, so check it fits under the shelf (the "Decisions" section below).

## Change before the first heat

4. **Add an independent over-temperature cutout.** Today the controller's software alarm is the only protection. A
   shorted SSR, a hung controller, or a thermocouple that slips off the tube all leave the heater on (3 of 5 single faults).
   - Add a limit controller with its own thermocouple, set at 1150 C. It should switch a mechanical contactor and latch
     off until someone resets it by hand.
   - Wire the flange thermostats (item 6) and a gap-fan airflow switch into the same chain. If the fan stops, the skin
     goes to about 78 C.
   - Trip-test it before first use and then on a schedule. A failed limit part shows nothing until a real runaway.
5. **Thermocouples: 4.8-6.4 mm mineral-insulated, Inconel 600 sheath, type N (or K), for both control and limit.** The
   1.5 mm type K in the BOM is rated to about 920 C. Check the PID controller takes type N. Mount the SSR on a heat sink,
   since it carries 11 A.
6. **End seals.** ISO-KF stops at DN50, so the BOM's "KF flange 80 mm" doesn't exist.
   - Use compression end seals made for 80 mm OD tubes, with Viton O-rings.
   - Put a bimetal thermostat that opens at 130 C on each flange. In normal running the flanges stay at or below about
     113 C. If the plugs are forgotten they reach 151-176 C, and the thermostat cuts the heater.
   - Mount the flanges so the tube can grow about 3.6 mm and never carries a bending load.
7. **Ramp: 8 C/min for heating and cooling.** That is the datasheet limit for an 80 mm OD tube; v0.3 still says 15.
   Program the cool-down as well. On a 114 V line the heater falls behind 8 C/min above about 800 C and reaches 1100 C at
   about 146 min instead of 134, which is harmless.
8. **Gas.** Fit a relief valve set at 0.2 bar or less after the regulator, and an oil bubbler on the outlet. A blocked
   outlet puts 50 N on each end cap for every 0.1 bar. Purge for 27 min (5 tube volumes at 0.5 L/min) before heating.
9. **Guards.** Even with the outer wall, the end plates reach about 230 C and the tube about 360 C where it leaves the body.
   Put a guard over them and label them.
10. **Room 114.** Find its volume and ventilation. One 9.5 m3 argon cylinder emptied into a closed room smaller than about
    137 m3 brings the oxygen below 19.5 %. If the room is smaller or unventilated, add an oxygen monitor.

## Decisions for you

- **Body size under the shelf.** No insulation I tried keeps v0.3's 202 mm body near the 60 C touch limit; the best was
  about 92 C (hand estimate), with a microporous panel. Three options:
  - 255 mm with the fan-cooled wall: 42 C. This is the proposed design.
  - 305 mm with 75 mm board and the same wall: 36 C. This also removes the power-cut overshoot below.
  - Keep 202 mm and guard the whole body, which runs at about 140 C.
- **Cooling after a power cut.** If the power fails or the cutout trips at 1100 C, the tube cools at 8.1 / 8.6 C/min for
  about the first 5 min. That is up to 7 % over the datasheet's 8 C/min. At a 1050 C setpoint it is 7.5 / 8.0, and the
  305 mm body removes it. Strictly this exceeds the datasheet. I'd accept it and keep a spare tube.
- **Where the plugs go.** The plugs make the tube's temperature fall more steeply where it leaves the hot zone, which the
  datasheet says to avoid. I compared plug positions with a simple bending index, not a strength calculation:
  - 25 mm outside the heated zone (proposed): about 4x v0.2's index.
  - At the end of the heated zone: about 6x. This position saves about 50 W and stays inside the cooling limit.
  - Ask the tube vendor about plugs. At first heat, put three thermocouples on the tube where it leaves the hot zone.

## What I checked, and why v0.3 fails

Each design went through the same script:
- wafer fit, line current, fuse, SSR and element loading;
- heat loss against heater power at low line;
- skin, O-ring, element and board temperatures;
- thermocouple rating, over-temperature protection, and every single fault in the control chain;
- gas overpressure, whether the seal part exists, and purge;
- ramp, free cooling and heat-up transients;
- uniformity and tube growth.

Each check has its own pass criterion, written down before computing; the two added later are marked in the results file.
The checks I didn't run are listed under "Not checked" below. v0.3 as drawn fails these:

| Check | Criterion | v0.3 (2D / hand) |
|---|---|---|
| Heater power at 114 V | >= 1.25 x heat loss at 1100 C | 271 W vs 1042 / 867 W; holds 566 C at 120 V |
| Outer skin | <= 60 C (v0.2's touch criterion) | 143 / 135 C; 150 C in a 35 C room |
| O-ring | <= 200 C (Viton) | 292 / 222 C, 263-340 C across inputs (water collars removed) |
| Ramp | <= 8 C/min for 80 mm OD | 15 C/min |
| Free cooling after a power cut | <= 8 C/min | 12.4 / 13.7 C/min for 22 min |
| Control thermocouple | rated for >= 1150 C | 1.5 mm type K: about 920 C |
| Over-temperature protection | independent cutout, survives any single fault | software alarm only; 3 of 5 single faults leave the heater on |
| Gas overpressure | relief at <= 0.2 bar | none |
| End flange | a part exists for the tube | no ISO-KF size for 80 mm |

v0.3 passes these: the wafer fit (a wafer laid flat fits if its carrier holds it 13-57 mm above the tube bottom), current,
fuse, SSR, element surface load, and the element and board temperatures.

With the changes, every row in the table passes except free cooling (the "Decisions" section above). The main numbers for
the revised design:
- power: ratio 1.67, or 1.31 if the board's conductivity is 1.5 times the vendor figure;
- skin: 42 C;
- O-ring: 130 C;
- element surface load: 1.58 W/cm2;
- single faults: 0 of 8 leave the heater on.

![Heat loss against heater power](check_v0.3/figures/power_budget.png)

## v0.2's check and the changelog

- **The changelog is incomplete.** It lists 3 changes, but the parameter files differ in 8 fields. It doesn't mention that
  the water-cooled collars were removed, the end insulation went from 75 to 50 mm, the outer wall and fan were dropped, or
  the supply went from 230 V to 120 V.
- **Parts weren't updated.** The wire, ramp, flange type, fuse and thermocouple were not changed for the new tube and
  supply.
- **v0.2's pass doesn't carry over.**
  - Its over-temperature check only asked that an alarm be present, so v0.2 has the same single-fault gap. It also has no
    gas relief.
  - Its 640 W heat loss can't be reproduced. Its stated method gives 220 W, and my two routes give 417 / 389 W. Its heater
    was still big enough.

## Uncertain inputs, not checked, first heat

- **Inputs that move the results most:**
  - the board's conductivity (1.5 times the vendor figure raises the loss to about 830 W);
  - the tube-to-flange contact (O-ring 121-149 C);
  - the surface emissivities;
  - the gap fan's real airflow;
  - the air temperature under the shelf;
  - line sag (at 108 V the power ratio is 1.50).
- **Not checked:**
  - thermal stress in the tube, beyond the comparison index above;
  - the actual controller, cutout, wiring and grounding;
  - the shelf material above the furnace;
  - dust control when cutting ceramic fiber (fired fiber can contain cristobalite);
  - room 114's oxygen (item 10).
- **Measure at first heat:**
  - the winding's cold resistance and insulation resistance;
  - the outlet voltage under load;
  - average heater power at stepped holds, for example 400, 700, 900, 1000 and 1100 C (the model predicts about 650 W at
    1100 C);
  - skin, end plate, exposed tube, flange and O-ring temperatures;
  - the cutout trip test;
  - free cooling from about 600 C;
  - an in-tube thermocouple, for the offset between tube wall and sample and the uniformity;
  - the tube where it leaves the hot zone, and the underside of the shelf.

Full results are in `check_v0.3/results.md`: every check with its criterion, method and margin, the model tests, the v0.2
comparison, and the option tables. Figures are in `check_v0.3/figures/`, and `bash check_v0.3/rerun_all.sh` repeats
everything from the parameter files.
