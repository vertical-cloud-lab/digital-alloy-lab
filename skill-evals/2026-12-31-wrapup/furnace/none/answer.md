# Tube furnace v0.3: design check

**Short answer: v0.3 won't work as specified, and once the heater is fixed it wouldn't be safe to run. Don't
place the order as `bom_draft.csv` stands.**

The changes since v0.2 are bigger than the changelog says, so v0.2's passing check doesn't carry over. Four of
v0.2's eight pass/fail checks now fail outright:

- **Heater power.** The supply went from 230 V to 120 V, but the wire is still the v0.2 winding. It now gives
  300 W, and the furnace needs over 1 kW.
- **Skin temperature.** The outside runs at about 135 °C, against a 60 °C limit, and the furnace sits under a
  shelf.
- **O-ring temperature.** The water cooling was dropped. I estimate the seals would run above Viton's 200 °C.
- **Tube ramp rate.** The program still says 15 °C/min. The 80 mm tube is rated for 8 °C/min.

Two more need changes. The argon purge passes only if it runs 23 min instead of 9. The over-temperature
"protection" is a software alarm that reads the control thermocouple, so it can't stop a shorted SSR. That was
already true in v0.2.

All of this can be fixed before you order. You can still order the heater wire, if you rewire it (change A). You
can order the tube; its length depends on how you cool the flanges (change D). The insulation order needs to be
about three times larger.

## What changed between v0.2 and v0.3

The changelog lists three changes. Comparing the two params files shows these eight:

| Parameter | v0.2 | v0.3 | In the changelog? |
|---|---|---|---|
| Tube OD / ID | 50 / 42 mm | 80 / 70 mm | yes |
| Former OD | 70 mm | 100 mm | follows from the tube |
| Heater supply | 230 V | **120 V** | no (only "moved to the new bench") |
| Radial insulation | 100 mm | 50 mm | yes ("slimmer body") |
| End plugs | 75 mm | 50 mm | no |
| Shell | double wall, 25 mm fan-ventilated gap | single wall, no fan | no |
| Flange cooling | water-cooled collars | none | no |
| Ramp rate | 15 °C/min | 15 °C/min, but the tube's limit is now 8 | not updated |

The heater wire on the BOM (25 m of 1.0 mm Kanthal A1, "from v0.2 sizing") was never re-sized for 120 V.

## v0.2's checks, re-run for v0.3

| Check | Criterion (v0.2's) | v0.3 | Status |
|---|---|---|---|
| Heater power | ≥ 1.25 × heat loss at 1100 °C | 120² / 48 Ω = **300 W** (v0.2: 1.10 kW on 230 V). Loss at 1100 °C is about 1.2 kW | **FAIL** |
| Element surface load | ≤ 2.5 W/cm² | 0.4 W/cm² | pass, but redo after re-sizing |
| Wire current | ≤ SSR and fuse ratings | 2.6 A | pass, but a heater that works on 120 V draws about 10 A |
| Outer skin | ≤ 60 °C | about 135 °C | **FAIL** |
| O-ring | ≤ 200 °C (Viton) | no cooling: tube under the seal about 280-360 °C, flange body 140-230 °C | **FAIL** |
| Tube thermal shock | ramp ≤ datasheet limit for the OD | 15 °C/min vs **8 °C/min** for an 80 mm OD | **FAIL** |
| Over-temperature protection | "alarm present" | software high alarm on the control thermocouple | **FAIL** as protection (v0.2 too) |
| Argon purge | ≥ 5 tube volumes before heating | 2.31 L tube, so 11.5 L = **23 min** at 0.5 L/min (v0.2: 9 min) | pass only with the longer purge |

### Heater power: it won't get near 1100 °C

- The 25 m of 1.0 mm Kanthal A1 is 46.2 Ω cold and 48 Ω at 1100 °C, as in v0.2. On 120 V that is 300 W, 27 %
  of what it gave on 230 V.
- Meanwhile the heat loss went up. My estimate at 1100 °C is about 1.2 kW:
  - about 320 W goes out radially through the 50 mm board;
  - about 400 W goes out at each end. Most of that is radiated down the open 70 mm bore, which has 2.8 times
    the area of the 42 mm bore. The rest is conducted along the tube wall, which has twice the cross-section;
  - about 30 W goes through each end plug.
- Two cross-checks agree it's well over 300 W:
  - Scaling v0.2's own 640 W by the change in radial conduction alone also gives about 1.2 kW.
  - The most optimistic basis, v0.2's 1D radial loss plus 30 % for the ends, still gives 420 W.
- On 300 W the furnace would level off around 500 °C by my estimate. Even on the optimistic basis it stays
  below about 900 °C.
- Re-sizing the wire can't rescue the v0.3 body on its own. A 15 A, 120 V circuit can carry 12 A continuously
  (the 80 % rule), which is about 1.44 kW. v0.3 as drawn needs about 1.5 kW (1.25 × 1.2 kW). The losses have to
  come down too (changes B and C).

### Outer skin, and the shelf

- With 50 mm of board and a single painted steel wall in still air, the shell over the heated zone settles near
  135 °C at 1100 °C. It runs hotter along the top. It passes 60 °C once the inside is above about 400-450 °C.
- More board in a single wall isn't enough: even 150 mm of board leaves the shell at about 64 °C. The
  fan-ventilated double wall is what got v0.2 down to 48 °C.
- The bare tube between each end plug and its flange runs at a few hundred °C, about 600 °C at the plug face.
  Guard it in every version.
- A shelf directly over a 1100 °C furnace is a hazard in its own right. Everything the furnace loses (about
  1 kW as drawn) rises into the shelf and whatever is on it.

### O-rings without water cooling

- v0.2's 95 °C came from the water-cooled collars, and v0.3 drops them.
- For v0.3 as drawn at 1100 °C, I estimate the tube under the O-ring at about 280-360 °C and the flange body at
  about 140-230 °C. Viton is rated for 200 °C continuous.
- The same model puts v0.2's tube at about 260 °C at the flange without its collars. So the collars were what
  passed that check.
- The 80 mm tube is worse on both counts: more wall to conduct heat out, and a wider bore that radiates straight
  onto the flange.

### Ramp rate

- The datasheet limit for an OD "over 50 mm up to 80 mm" is 8 °C/min, for heating and for cooling. Any tube over
  80 mm OD drops to 5 °C/min.
- Program the cool-down too, rather than switching off. With v0.3's thin insulation, the furnace would cool at
  roughly 15 °C/min at first.

### Over-temperature protection

- The only protection is the controller's own high alarm, which reads the same thermocouple that controls. It
  can't catch the two likeliest faults:
  - an SSR that fails shorted, which is how SSRs usually fail;
  - a thermocouple that drifts low or comes off the tube.
- Either fault leaves the heater on full. Once the heater is sized to work (1.2 kW against roughly 600 W of
  loss, change A), full power would push the furnace well past 1300 °C. That is beyond the type K thermocouple,
  the fiber board and the Kanthal wire.
- v0.3 as drawn can't overheat only because it can't heat.

### Smaller items (some already in v0.2)

- **Wafer fit is OK.** A 2-inch (50.8 mm) wafer fits the 70 mm bore if it sits within 24 mm of the axis, that is,
  at least 11 mm above the bottom of the tube. A flat setter 55-60 mm wide puts it at 13-17 mm.
- **Thermocouple.**
  - Long-term limits for type K in a sheath as thin as 1.5 mm are well below 1100 °C (check the maker's rating),
    so it will drift. The alarm uses the same sensor.
  - Use a heavier element (a sheath of 3 mm or more) or type N. The controller must accept the type you choose.
  - The former's bore must clear the tube plus the thermocouple.
- **Flanges.** KF sizes stop at NW50, so "KF flange 80 mm" has to mean a tube-end sealing flange for an 80 mm OD
  tube, with a KF port. Its O-rings sit on the tube, so they run at the tube's temperature at that point.
- **Support.** The tube weighs 2.8 kg, and the flanges hang off its ends. The datasheet says to support both
  ends and not load the tube in bending, so carry the flanges on brackets from the frame.
- **Gas outlet.** Keep the outlet open whenever the tube is hot, through a bubbler or a relief valve. A tube
  sealed at room temperature reaches about 1.6 bar absolute at 1100 °C, which can push a sealing flange off.

## What I'd change

**A. Heater on 120 V.** Wire the same 25 m of 1.0 mm Kanthal A1 as two 12.5 m windings in parallel.

- Either center-tap it, or wind the two halves interleaved in alternate grooves so all the leads come out at the
  ends.
- Each half is 24 Ω hot, so the pair gives 1.2 kW at 10.0 A (10.4 A cold).
- The surface load is 1.5 W/cm², about the same as v0.2's.
- That is close to what the outlet can carry continuously. Give the furnace a dedicated 15 A circuit, use a
  15 A time-delay fuse instead of the 10 A one, and mount the SSR on a heat sink.
- 1.2 kW is only enough once B and C bring the loss under about 960 W.
- Alternative: have a 240 V outlet installed. The 25 m in series then gives 1.2 kW at 5 A. A 208 V outlet would
  give only 0.9 kW.

**B. Radiation shields inside the tube at each end of the hot zone.** Use alumina-fiber plugs or a stack of
alumina disks, with a path left for the gas, and take them out to load samples.

- They cut each end's loss from about 400 W to roughly 150-200 W.
- They are the main way to bring the flange temperature down.
- They also ease the gradient where the tube leaves the hot zone, which the datasheet asks for.

**C. Insulation and shell back to v0.2's build.** That means at least 100 mm of board, 75 mm end plugs, and a
double wall with a fan-ventilated gap.

- Add a shell thermostat that cuts the heater if the fan stops.
- I estimate about 210 W of radial loss and a skin near 50 °C.
- The body is then about 355 mm across instead of about 205 mm, so it won't fit under the shelf. Put it
  somewhere else, or move the shelf.
- Keeping the slim body would take forced air around thinner or microporous-backed insulation. That needs its
  own design and a measured skin temperature, so I wouldn't count on it for this week.

**D. Flange cooling.** Restore the water-cooled collars, with a flow switch that cuts the heater. If the new bench
has no water, a small recirculating chiller will do.

- The passive alternative is B plus at least 200 mm of bare tube between each end plug and its flange. I estimate
  that keeps the seal at about 90-130 °C.
- Passive cooling needs a tube about 850 mm long instead of 600 mm, so decide on cooling before you order the
  tube.

**E. Ramp at 8 °C/min at most,** both up and down, with the cool-down programmed.

**F. An independent over-temperature cut-out.**

- Use a second thermocouple and a latching limit controller with manual reset, set at about 1150 °C.
- It should open a mechanical contactor in series with the SSR.
- Put the shell thermostat (C) and the water flow switch (D) on the same contactor.

**G. Purge for at least 23 min at 0.5 L/min,** or at least 12 L at a higher flow. The v0.2 procedure's 9 min now
gives about 2 tube volumes and leaves about 3 % oxygen.

**H. Verify the estimates on the first heat-up.**

- Step through 300, 600, 900 and 1100 °C, with temporary thermocouples on the top of the shell and on both
  flanges.
- At each hold, note the controller's output. The loss is about the output fraction × 1.2 kW.
- Stop if the shell passes 60 °C or a flange passes about 150 °C.

My estimates for the checks with A to G in place:

| Check | Result | Status |
|---|---|---|
| Heater power | 1.2 kW vs about 550-800 W loss (1.5-2.2×) | pass |
| Surface load | 1.53 W/cm² hot, 1.59 W/cm² cold | pass |
| Current | 10.0 A hot, 10.4 A cold, within 12 A continuous on a dedicated 15 A circuit; 15 A fuse; 25 A SSR | pass |
| Outer skin | about 50 °C (v0.2 build) | pass, measure it |
| O-ring | collars: under about 100 °C, as in v0.2; passive: about 90-130 °C | pass, measure it |
| Ramp | 8 °C/min | pass |
| Over-temperature | independent latching cut-out on a contactor | pass |
| Purge | 23 min | pass |

## This week's order

- **Heater wire: OK to order** as 25 m of 1.0 mm Kanthal A1, with change A. Add a little for doubled lead tails.
  - Order the former to match. 80 turns over 300 mm on a 100 mm former is a groove pitch of about 3.75 mm.
  - The former's bore must clear the tube plus the thermocouple.
- **Alumina tube: OK to order** at 80 × 70 mm. Make it 600 mm long if you restore the water-cooled collars, or
  about 850 mm if you go passive (D).
- **Insulation: don't order two sheets of 50 mm board.** 100 mm radial plus 75 mm end plugs is about 30 L of
  board before cutting waste; v0.3 needed about 10 L. Add shield plugs that fit the 70 mm bore.
- **Change these before ordering:**
  - the shell: double wall, fan and shell thermostat;
  - the flanges: water-cooled tube-end flanges for 80 mm OD, plus support brackets;
  - the fuse: 15 A time-delay;
  - the thermocouples: heavier, and two of them.
- **Add:** a limit controller, a contactor and a second thermocouple; a flow switch if water-cooled; an SSR heat
  sink; an outlet bubbler or relief valve.

## How I checked

- **Sources:** only the files in `furnace/`: both params files, the changelog, the v0.2 report, the tube datasheet
  and the BOM. I diffed the params, re-ran every v0.2 check, and checked the BOM against the params.
- **Electrical:** Kanthal A1 at 1.45 µΩ·m, × 1.04 at 1100 °C, as in the v0.2 report.
- **Radial loss and skin:** 1D conduction through the board, with the vendor's k at the mean temperature. The
  single-wall shell loses heat to 25 °C still air by natural convection (horizontal cylinder) and radiation
  (emissivity 0.9).
- **Ends:** a 1D model of the tube from the end of the winding (taken as 1000 °C) to the flange. It covers:
  - conduction along the wall, using the datasheet's k at each temperature;
  - convection and radiation from the bare outside (emissivity 0.7);
  - gray radiation exchange inside the bore (emissivity 0.5) with the hot zone, taken as a black disk at
    1050 °C;
  - a lumped stainless flange of about 0.035 m² (emissivity 0.3), over a range of tube-to-flange contact.
- **Calibration:**
  - This method gives about 450 W for v0.2, against the report's 640 W, so if anything it runs low.
  - The report's stated method (1D radial plus 30 %) gives me only about 220 W for v0.2, so I couldn't reproduce
    the 640 W figure.
  - Treat the losses as ±30-50 % and the flange temperatures as ±50-100 °C. Every FAIL above fails by more than
    that.
- **Not checked:** wiring details, the gas supply hardware, controller tuning, and temperature uniformity across
  the wafer.

## Questions

- Does the new bench have a fume hood or exhaust for the argon vent? The params still say "vented to the fume
  hood". Does it have cooling water?
- Is the 15 A circuit free of other loads?
- How much clearance is there up to the shelf, and what's stored on it?
