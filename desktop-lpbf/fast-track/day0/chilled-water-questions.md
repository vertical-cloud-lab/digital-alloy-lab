# CB 154: questions for Facilities about chilled water for the fast-track laser

The fast-track machine's water-cooled laser options need 1.1–1.8 kW of cooling, or about 2.5 kW for short power
checks. CB 154's building chilled water already feeds the atomizer's heat exchanger, so the plan
([`../cooling/README.md`](../cooling/README.md)) is to take a small branch from it instead of buying a chiller. The
branch would feed a closed loop of our own through a brazed-plate heat exchanger, so building water never enters the
laser. A chiller would need a dedicated 120 V 20 A circuit and would put 2–2.5 kW more heat into the room.

The answers set the loop's valve and heat exchanger, and decide between the loop and a chiller. Questions 1–7 decide
it. Questions 8–12 shape the details.

## What we'd connect

- A **3/4 in. tee with two ball valves on the supply and two on the return**, upstream of the atomizer's own
  chilled-water valves. Closing the atomizer's valves after a run would then leave the laser's water on, and the
  atomizer's hand-set valves would be left alone.
- **About 9 m each way of insulated 3/4 in. line** to a skid beside the laser's bench. That's PEX in 13 mm
  elastomeric foam unless you require copper. The skid sits on a 24 × 36 in. drip tray with a leak sensor.
- On the skid, building water passes a strainer and a **normally closed 24 V solenoid valve**. The valve shuts when
  the machine is off or the leak sensor trips. Next come a globe valve set once to **cap the draw at 8 L/min**, a
  modulating control valve, the heat exchanger (304 stainless plates, copper braze), a rotameter and a check valve on
  the return.
- **Typical draw: about 3 L/min at full load** (2.5 kW at a 7 °C supply), returning at about 20–23 °C. That is about
  1.4 L/min over a normal build, and none when the machine is off.

## The questions (citing work order R4939)

1. **Spare capacity.** Can the branch that feeds the atomizer's heat exchanger in CB 154 supply another **3–8 L/min
   (up to 2.5 kW) continuously**, while the atomizer draws its own 15 L/min and 10 kW? If not that branch, which?
2. **Supply temperature.** What is the chilled-water supply temperature at CB 154, design and actual, in summer and
   winter? Is there a reset schedule, and what are the warmest and coldest it reaches? The loop holds 22 °C with a
   supply up to about 10 °C at 4 L/min, or 15 °C at 8 L/min.
3. **Return.** Do you require a minimum return temperature or a minimum ΔT? Ours would come back at about 20–23 °C,
   10–17 K above the supply. Do you limit how warm the return may be?
4. **Pressure.** What are the static pressure and the **supply-to-return differential** at the atomizer's branch? The
   atomizer's sheet says 4–5 bar. Our control valve needs at least 0.1 bar of differential, and 0.6 bar to be safe.
5. **Availability.** Does the chilled-water plant run 24/7 all year? How often is it shut down for maintenance, for
   how long, and with how much notice? Does the supply warm up in winter (free cooling or economizer operation)?
   A shutdown stops the laser within about 2–3 minutes (a safe stop), so we would schedule builds around it.
6. **The tap point.** Where does the atomizer's branch come off, and what size is it? Can the tee go upstream of
   the atomizer's chilled-water valves, as above? Is there another chilled-water point closer to the laser's bench?
   The renovation notes list chilled water "close by".
7. **Who, how long, and cost.** Would Facilities make the tie-in (the tee, the valves and the run to the skid), or
   may the lab run the line from your valves? Is it a revision to R4939 or a new work order? How long would approval
   and the work take, and what would it cost?
8. **Materials and codes.** Is PEX acceptable on a chilled-water branch, or must it be copper? Do you require a
   backflow preventer or a particular check valve? What insulation do you require? Do you pressure-test our side,
   or set the test we should run? We planned 5 bar for 30 min on the skid's building side, passing with no fall on
   the gauge and no wet joint.
9. **Water treatment.** What is in the building loop (glycol, an inhibitor)? Are there limits on what it may touch?
   Ours: 304 stainless and copper braze in the heat exchanger, lead-free brass valves, PEX or copper line. If you
   require 316, the same maker's 316 units are nickel-brazed.
10. **Metering.** Is chilled water metered or charged back to the lab?
11. **The room, if we buy a chiller instead.** Can CB 154's HVAC take 2–2.5 kW more heat, around the clock during
    builds? What temperature and humidity is the room designed for? The atomizer's maker asks for 70 % RH or less,
    and the laser's water must stay above the room's dew point.
12. **A circuit, if we buy a chiller instead.** Is there a spare space in panel 1PA for a dedicated 120 V 20 A
    circuit for a chiller (17.4 A maximum), alongside the laser's two-pole circuit already asked about in
    [`cb154-facility.md`](cb154-facility.md)?

## A message to send

> **Subject:** CB 154 (work order R4939): a small branch off the chilled water for a laser
>
> We're planning a small laser powder-bed machine in CB 154, next to the atomizer. Its laser needs 1.1–1.8 kW of
> cooling, about 2.5 kW at most. Rather than buy a chiller (which needs a new 20 A circuit and adds 2–2.5 kW of heat
> to the room), we'd like to take a small branch from the chilled water that feeds the atomizer's heat exchanger.
> The branch would feed our own closed loop through a brazed-plate heat exchanger, so building water never enters
> the laser. The skid has a normally closed solenoid valve that shuts on a leak or when the machine is off, a drip
> tray with a leak sensor, a check valve, and a globe valve capping the draw at 8 L/min. The typical draw is about
> 3 L/min, returning at about 20 °C.
>
> Could you tell us:
> 1. whether the atomizer's branch can supply another 3–8 L/min (up to 2.5 kW) continuously while the atomizer
>    runs (15 L/min, 10 kW);
> 2. the supply temperature, summer and winter, and any reset schedule;
> 3. any minimum return temperature or ΔT you require;
> 4. the static pressure and the supply-to-return differential at that branch;
> 5. whether the plant runs 24/7 all year, and how often it's shut down and with what notice;
> 6. where the branch comes off and its size, and whether a 3/4 in. tee with valves can go upstream of the
>    atomizer's own valves;
> 7. who would make the tie-in and run the line about 9 m to the bench, whether it's a revision to R4939 or a new
>    work order, how long it would take and what it would cost;
> 8. whether PEX is acceptable or it must be copper, and any backflow, insulation or pressure-test requirements;
> 9. what treatment is in the loop and any material limits (ours: 304 stainless, copper braze, lead-free brass);
> 10. whether chilled water is metered or charged back.
>
> If the branch isn't possible, we'd instead need a dedicated 120 V 20 A circuit for a chiller, and to know
> whether the room's HVAC can take about 2.5 kW more heat.
