# HTR-100 pre-order check (design notes draft 3, parts list, Kestrel datasheets)

Checked 2026-12-31. The ratings and prices are Kestrel's; every number I computed from them is a design
estimate. Nothing has been built, measured or reviewed by EHS.

## Bottom line

**Don't send the PO as drafted.** As drafted, the reactor fails in normal use:

- The first 280 °C run fills the vessel with liquid and bursts the rupture disc. This happens at about
  250 °C without the liner and at about 155 °C with it.
- The first H2 run reaches the disc's burst range at about 190 °C.
- The standard FKM O-ring is not rated for either run.
- Nothing independent cuts the heater during an overnight run.

The steam table in your notes is correct; I checked it against IAPWS. The errors are in how the volume
and the H2 charge were handled, and in parts the datasheets require that were left off the list.

Three things can only be settled in this order, so they need your decisions before January 9:

1. **No chloride in this vessel, or a C-276 vessel.** 316L can't take the ZrOCl2/HCl runs, and the liner
   doesn't protect it. A C-276 vessel can, but the quoted order then comes to about $26k, before a chiller
   and C-276 head fittings.
2. **280 °C with the gasket head, or 265 °C with FFKM O-rings.** The gasket head is machined to order and
   can't be added later.
3. **The budget.** Once the parts Kestrel requires are added, the order exceeds $16,000. The overrun is
   about $0.6k with option B and the cheapest chiller, and up to about $7k with option A and a lab-grade
   chiller.

## What is wrong, most serious first

**1. The fill is too high: the vessel goes liquid-full below 280 °C.**

- You took 75 % of the nominal 100 mL. Kestrel says to use the free volume (94 mL with the standard
  internals, 82 mL with the liner) and the liquid density at the maximum temperature.
- 75 mL of water (74.9 g) takes up 99.8 mL at 280 °C, where its density is 750.3 kg/m3. There is no
  room for that:
  - without the liner, the vessel is liquid-full at 252-258 °C;
  - with the liner, it is liquid-full at 154 °C.
- From that point the pressure climbs roughly 15-20 bar per °C (estimate). The disc bursts within a few
  degrees, and every R1 run would end with hot acidic liquid and steam blown out of the vent line.
- The "+1 bar air" is also low. The air heats up and is squeezed as the liquid expands. Even at the
  corrected fill it adds 4.6 bar, not 1.
- **Fix (procedure, no cost):** charge at most 60 mL for 280 °C runs. That leaves 15-17 % vapor space at
  280 °C, and the vessel would not go liquid-full until about 331-335 °C, above any credible high-limit
  trip. The full fill table is under "Operating limits" below.

**2. The R2 pressure is about 95 bar(g), not 55.5 bar.**

- The H2 is charged at 20 °C. Two things raise its pressure at 200 °C:
  - heating, by a factor of 473/293 = 1.61;
  - the liquid expanding from 50 to 57.7 mL, which shrinks the headspace from 44 to 36.3 mL (another
    factor of 1.21).
- So 41 bar(a) of H2 becomes 80 bar. Adding 15.5 bar of steam gives 95.8 bar(a), or 94.8 bar(g).
- A second route gives 88.4 bar(g). It adds H2 non-ideality, H2 dissolving in the water and the vapor
  pressure lowering from the levulinic acid.
- Both assume no reaction. That is the worst case: an inactive catalyst, or the peak before the H2 is
  taken up.
- So **R2, not R1, sets the relief and gauge choice.**
- With the RD-18-1450 you ordered, the disc on a 135 °C head bursts at 88.9-98.3 bar(g). R2 reaches the
  bottom of that range at about 191 °C, so the first H2 run would likely burst the disc during heat-up
  and vent H2 and steam.
- **Fix:** charge at most 35 bar(g) of H2 at 20 °C into at most 50 mL of liquid. The peak is then
  85.0 bar(g) (79.3 by the second route).
  - That is 65 mmol of H2 for 43 mmol of levulinic acid (5 g), so 1.5 times what the reaction needs.

**3. The RD-18-1450 disc fails Kestrel's own selection rule, even at your 65 bar.**

- The rule: every run heats and cools, so this counts as cyclic service. The maximum operating pressure
  must then stay at or below 60 % of the burst pressure at the disc's temperature.
- The disc sits on the head, which reaches 185 °C in a 280 °C run without cooling. The burst pressure
  falls to 100 x 0.909 = 90.9 bar, and 60 % of that is 54.5 bar.
- Your 65 bar is already 72 % of 90.9. The "1.5x" in the notes was worked out at room temperature.
- **Fix:** RD-18-2500 (172 bar marked), at the same $95 each.
  - Its 60 % limit is 93.8 bar for R1 (185 °C head) and 96.6 bar for R2 (135 °C head).
  - R1 at 67.7 bar(g) has 28 % margin; R2 at 85.0 bar(g) has 12 %.
  - Its highest possible burst is 172 x 1.05 = 180.6 bar, under the 207 bar MAWP (13 % margin).
- The other discs don't work:
  - RD-18-3000 can burst at up to 217 bar, above the MAWP.
  - RD-18-2000 would only work if R2 were cut to about 25 bar cold.

**4. The FKM O-ring is not rated for either run.**

- FKM is rated to 200 °C continuous and "not for steam above 150 °C for long periods". It also swells in
  ketones and esters: levulinic acid is a keto acid and GVL is a lactone, which is an ester.
- Kestrel's 207 bar MAWP only holds while the seal is within its rating. As drawn, the assembled reactor
  is good only to 200 °C.
- Two ways to fix it:
  - **A: gasket head (MR-100-316-GH, +$1,150) with GK-100 graphite gaskets.** Rated to 350 °C. Dilute
    HNO3 is fine; Kestrel only excludes more than 30 %, and yours is at most 0.5 M, about 3 wt %. The
    gaskets are single-use at $38 each, about $5.7-7.6k a year at 3-4 runs a week. PTFE gaskets (GP-100,
    $24, 250 °C) would also fit this head for the R2 runs.
  - **B: standard head with FFKM O-rings (OR-100-FFKM, $185, reusable).** Rated to 275 °C, so R1 would
    be capped at 265 °C.
- Decide now: the gasket head can't be retrofitted.

**5. 316L is the wrong alloy for the ZrOCl2/HCl runs, and the liner doesn't change that.**

- Kestrel's materials guide does not recommend 316L with chlorides above 60 °C, or with HCl at any
  temperature. The risks are pitting, crevice corrosion and stress-corrosion cracking, which cracks parts
  through without visible general corrosion. ZrOCl2 counts as chloride service because it releases HCl
  as it hydrolyzes.
- The LN-100 liner doesn't seal to the head:
  - Vapor and condensate, where the chloride concentrates, reach the head, the seal, the ports, the
    gauge, the valves and the disc.
  - The thermowell, dip tube, impeller and shaft stand in the liquid. The thermowell is part of the
    pressure boundary. Kestrel's guide names chloride stress-corrosion cracking as the most common cause
    of cracked thermowells and head fittings in hydrothermal service.
  - The 316 SS disc foil pits and then bursts early.
- The liner is also rated 250 °C. At 280 °C it creeps, cracks at the rim and can lock into the bore. The
  bombs reaching 260-280 °C is not evidence for this liner.
- **Your options:**
  - **Keep 316L and keep chloride out of it** (my recommendation). Use a chloride-free Zr precursor, such
    as zirconyl nitrate with a low-chloride certificate, or keep the ZrOCl2 runs in the bombs.
  - **Buy C-276** ($15,900 for the vessel). With everything else the quoted order is $25,649, before a
    chiller. On top of that come C-276 versions of the gauge, valves, safety head and tubing, which the
    sheets offer only in 316 SS.
  - **Titanium won't work.** Kestrel doesn't recommend it for H2 above 80 °C. Its 138 bar MAWP also
    makes the RD-18-1450 the largest disc allowed, and that disc's 54.5 bar limit is below R1's 68 bar.
- **Order change:** delete both LN-100 liners (−$840).

**6. Nothing independent cuts the heater during an overnight run.**

- The RC-1 alarm reads the control thermocouple and drives a buzzer that nobody hears at night.
- I checked the heater cut-off logic against each single fault. As drawn, two faults leave the 400 W
  mantle on with nothing to stop it:
  - the control thermocouple slips out of the well or reads low;
  - the SSR fails closed, which is its most common failure.
- The mantle surface can reach 450 °C. The contents would go liquid-full, the disc would burst, and the
  vessel and seal ratings would be exceeded.
- Kestrel requires the HLM-1 for any unattended heating. With the HLM-1, and the FS-02 wired into it,
  every single fault I modeled still cuts the heat.
- Faults in the protection itself would go unnoticed: a welded HLM-1 contactor, a displaced HLM-1
  thermocouple or a stuck FS-02. So prove the trips before each unattended run.
- **Add HLM-1 ($690).**

**7. The magnetic drive needs cooling water, and hood 3 has none.**

- The MD-02 sheet requires the CS-02 cooling sleeve whenever the vessel is above 150 °C, which covers
  both runs.
- Without it the head reaches 185 °C (R1) or 135 °C (R2). The NdFeB magnets are limited to 120 °C, so
  they demagnetize permanently and the stirring stops, and stirring is the reason you are buying this
  reactor.
- The CS-02 needs at least 0.5 L/min of water at or below 25 °C and removes about 150 W at 280 °C.
  Hood 3 has no water, so it needs a recirculating chiller. I suggest at least 300 W at 20 °C, twice the
  load, kept outside the hood.
- The FS-02 flow switch, wired to the HLM-1, cuts the heater if the water stops.
- **Add CS-02 ($540), FS-02 ($260) and a chiller** (not quoted; roughly $0.5k for a laser-cutter type to
  $5k for a lab unit).

**8. The 0-100 bar gauge is too small.**

- For a cycling pressure, the gauge sheet says to stay below 2/3 of full scale, which is 66.7 bar on the
  0-100.
  - R2 would read 85-95 % of full scale.
  - Even R1 at 67.7 bar is just over the limit.
- Its overrange is 130 bar, so with the new disc the gauge would be damaged before the disc bursts at up
  to 181 bar.
- **Fix:** PG-63-160, at the same $160.
  - Its limit is 106.7 bar, and R2 reads 53 % of full scale.
  - Its overrange is 208 bar, above the disc's highest burst.
  - Its accuracy is ±2.6 bar.

**9. Smaller items:**

- **Check valve.** Add one on the H2 line ahead of the inlet valve. Port A's dip tube sits in the liquid,
  so opening that valve while the vessel is above line pressure pushes hot liquid back into the line and
  the regulator.
- **N2 supply.** The purge (3x N2) and a leak test need N2 at pressure. Nothing in the order supplies N2
  or switches between N2 and H2 at the inlet. That takes a tee, a valve and a check valve on each gas.
- **Vent lines:**
  - Pipe the gas-release valve (port B) into the hood exhaust, as you planned for the disc.
  - Restrain the disc line; 1/8 in. is Kestrel's minimum size.
  - Route both lines away from the 450 °C mantle and the drive motor.
  - Keep the controllers and the chiller outside the hood.
- **Tubing.** 3 m for the H2 line plus the vent lines is probably short. Measure the run from the gas
  cabinet.
- **Pressure record.** A dial gauge records nothing during an overnight run, but you said you want to know
  what happened. The RC-1 accepts a 4-20 mA transducer and logs over RS-485, so a transducer on a tee at
  port C would give you that record. It is optional and not quoted.
- **Heater margin (estimate):**
  - The CS-02 takes about 150 W at 280 °C, so holding 280 °C needs about 210-350 W of the 400 W.
  - The top of a 5 °C/min ramp needs about 380-520 W. If the losses are at the high end, the ramp lags
    above about 200-250 °C.
  - Your 40 min heat-up is also shorter than the 52 min the 5 °C/min ramp itself takes.
  - This is not an order change; measure it at the first heat.

## What to change in the order

The revised list for each option. A keeps 280 °C; B caps R1 at 265 °C. Both keep chloride out of this
vessel.

| Draft line | Draft | Option A (280 °C) | Option B (265 °C) | Unit price | Why |
|---|---|---|---|---|---|
| 1 | MR-100-316, standard head | **MR-100-316-GH** (+$1,150, includes 1 GK-100) | MR-100-316 (no change) | $7,450 | seal rating (item 4) |
| 2 | LN-100 liner x2 | **delete** | **delete** | $420 | 250 °C rating; doesn't protect from chloride (item 5) |
| 3 | MD-02 | 1 | 1 | $1,980 | |
| new | CS-02 cooling sleeve | **add 1** | **add 1** | $540 | required above 150 °C (item 7) |
| new | FS-02 flow switch | **add 1** | **add 1** | $260 | cuts heat if cooling stops (item 7) |
| 4 | HM-100 mantle | 1 | 1 | $520 | |
| 5 | RC-1 controller | 1 | 1 | $1,350 | |
| new | HLM-1 high-limit module | **add 1** | **add 1** | $690 | required for unattended heating (item 6) |
| 6 | TC-J-18 | 1 | 1 | $65 | |
| 7 | RD-18 safety head | 1 | 1 | $310 | |
| 8 | RD-18-1450 discs x3 | **RD-18-2500 x3** | **RD-18-2500 x3** | $95 | 60 % rule (items 2, 3) |
| 9 | PG-63-100 gauge | **PG-63-160** | **PG-63-160** | $160 | range and overrange (item 8) |
| 10 | NV-18 x2 | 2 | 2 | $145 | |
| 11 | TUBE-18-316, 3 m | 3 m (measure the H2 run first) | 3 m (measure) | $16/m | |
| 12 | FK-MR fittings kit | 1 | 1 | $210 | |
| 13 | OR-100-FKM x5 | **delete; add GK-100 x12** | **delete; add OR-100-FFKM x3** | $38 / $185 | seal (item 4) |
| 14 | REG-H2-2S (gas supplier) | 1 | 1 | $890 | |
| | Shipping (Kestrel's estimate) | $350 | $350 | | |
| | **Quoted total** (draft: $14,808) | **$17,004** | **$15,953** | | |
| new | Recirculating chiller, ≥300 W at 20 °C, ≥0.5 L/min | add | add | not quoted, about $0.5-5k | no water in hood 3 |
| new | 1/8 in. 316 check valve, H2 inlet | add | add | not quoted, about $100-250 | backflow up the dip tube |
| new | N2 regulator, tee and valves | add if the lab has none | same | not quoted, about $0-900 | purge and leak test |
| optional | 4-20 mA transducer on a tee at port C | optional | optional | not quoted, about $300-800 | the pressure record you wanted |
| | **Total with estimates** | **about $17.6-23.2k** | **about $16.6-22.1k** | | budget $16,000 |

The prices not in the quote are my rough estimates.

Ways to close the gap. Which to take is your call:

- ask for about $0.6-7k more, depending on the chiller and on A or B;
- have the catalysis subgroup supply the H2 regulator ($890), since R2 is their work;
- borrow or reuse a chiller;
- choose B, which costs $1,051 less to buy and has no $38-a-run gasket;
- trim the GK-100 spares in A.

Ask Kestrel for a revised quote now: KPS-26-0412 expires on January 9, the same day as your PO
deadline.

## Operating limits that go with the new order (for the SOP and the EHS form)

- **Maximum charge, measured at 20 °C, that leaves at least 10 % vapor space at the maximum temperature.**
  These are the lower of my two calculations. The liner column applies only at 250 °C or below.

  | Maximum temperature | No liner (94 mL free) | With LN-100 (82 mL free) |
  |---|---|---|
  | 150 °C | 77 mL | 67 mL |
  | 200 °C | 73 mL | 63 mL |
  | 250 °C | 67 mL | 59 mL |
  | 265 °C | 65 mL | not allowed |
  | 280 °C | 63 mL (**use 60**) | not allowed |
  | 300 °C | 60 mL | not allowed |

- **R2:** at most 35 bar(g) of H2 at 20 °C, at most 50 mL of liquid, at most 200 °C.
  - These limits leave little slack. Over 190-210 °C and 45-55 mL the peak ranges from 77 to 97 bar(g),
    and 97 bar is the disc's 60 % line. So hold the fill and the set point.
  - In a runaway the HLM-1 cuts the heat. Even at 240 °C the vessel would be at 117 bar(g), below the
    disc's lowest burst of about 150 bar.
- **Relief setting for the EHS form:**
  - RD-18-2500, 316 SS, 172 bar marked (±5 % at 22 °C).
  - It bursts at about 148-164 bar(g) on a 185 °C head.
  - The vessel MAWP is 207 bar.
  - Design maximum operating pressures: 85 bar(g) for R2, and 68 bar(g) for R1 plus any gas the chemistry
    makes (see the cerium note below).
- **HLM-1 set point:** set it from the first heat so the contents stay at or below about 300 °C.
  - At a 60 mL charge, R1 is at 92 bar(g) at 300 °C. That is still under the disc's 60 % line (93 bar)
    and far below its burst (147 bar).
  - Liquid-full comes only at about 330 °C.
- **Replacement:**
  - The disc after any burst or over-temperature, and at least every 12 months.
  - The graphite gasket every run (option A).

## How each check came out

I wrote each criterion down before computing it. Where the criterion is my own rule rather than a
vendor rule, it says "mine" in the table. "Estimate" marks checks resting on assumed inputs.

| Check | Criterion | As drawn | Option A | Verdict |
|---|---|---|---|---|
| Vapor space at the maximum temperature | ≥10 % of free volume (Kestrel requires vapor space; 10 % is mine) | 75 mL: liquid-full at 252-258 °C; at 154 °C with the liner | 60 mL: 15-17 % vapor at 280 °C; liquid-full at 331-335 °C | FAIL → PASS |
| Disc operating ratio | P max ≤ 60 % of burst at the uncooled head temperature (RD-18 rule 1) | R1 unbounded; R2 94.8 vs 56.2 bar | R1 67.7 vs 93.8 (+28 %); R2 85.0 vs 96.6 (+12 %) | FAIL → PASS |
| Disc intact in a normal run | P max below the lowest burst at temperature | R2 hits 88.9 bar at about 191 °C | R2 85.0 vs 152.9 bar | FAIL → PASS |
| Disc protects the vessel | Highest burst ≤ 207 bar MAWP (rule 2) | 105 bar | 180.6 bar (+13 %) | PASS → PASS |
| Gauge range | P max ≤ 2/3 of full scale (gauge sheet) | R2 at 95 % of full scale | R2 at 53 % | FAIL → PASS |
| Gauge overrange | 1.3x full scale ≥ highest disc burst (mine) | 130 ≥ 105 bar | 208 ≥ 181 bar | PASS → PASS |
| Gauge socket and valve packing temperature | Head ≤ 200 °C and ≤ 232 °C | 185 °C (+15 / +47 °C) | 150 °C (+50 / +82 °C) | PASS → PASS |
| Head seal | Maximum temperature ≤ rating; media allowed | FKM: 200 vs 280 °C; steam; ketone and ester | GK-100: 350 °C (+70 °C) | FAIL → PASS |
| Liner | ≤ 250 °C | 280 °C (−30 °C) | not used | FAIL → n/a |
| Wetted materials, liquid and vapor | Materials guide | Chloride on 316L and 316 SS | No chloride in this vessel | FAIL → PASS (by procedure) |
| Drive cooling | CS-02 with water whenever above 150 °C | None; no water in hood 3 | CS-02 and chiller | FAIL → PASS |
| Over-temperature cutoff | Any single fault still cuts the heat (Kestrel: HLM-1 for unattended runs) | 2 faults leave it on | None | FAIL → PASS |
| Heater power (estimate) | Hold ≤ 80 % of 400 W (mine) | 60-200 W | 210-350 W | PASS → MARGINAL |
| Stirrer torque (estimate) | Coupling ≥ 3x the impeller torque at 1000 rpm | 22x | 22x | PASS |
| Relief capacity (estimate) | ≥ 3x the steam a 400 W runaway makes | 14x | 25x | PASS |
| Budget | ≤ $16,000 | $14,808 | $17,004 + $0.6-6.2k | PASS → FAIL |

Option B gives the same results, except: R1 tops out at 53.7 bar(g) at 265 °C, the seal margin is
10 °C, and the quoted total is $15,953.

**Second routes behind the numbers the decisions rest on:**

- **Steam table.** Your table agrees with IAPWS to within 0.004 bar and 0.3 kg/m3.
- **Liquid-full temperature and maximum fill.** I compared table interpolation in a rigid vessel with IAPWS
  densities plus the vapor mass and the steel's thermal growth. They agree: 252 vs 258 °C for 75 mL, and
  63.6 vs 64.7 mL for 280 °C.
- **R2 peak pressure.** I compared ideal gas with steam against H2 non-ideality plus solubility in water
  plus vapor-pressure lowering: 94.8 vs 88.4 bar(g) at a 40 bar charge, and 85.0 vs 79.3 at 35 bar. I
  designed on the higher of each pair.
- **R1 peak pressure.** 67.7 vs 67.1 bar(g) at 60 mL.
- **Disc temperature.** I used the uncooled head temperature, which is the worse case. With the CS-02
  running, the 60 % limits rise by 1.5-2.5 %.

![Liquid volume vs free volume](checks/fig_fill.svg)

![Peak pressure vs rupture-disc limits](checks/fig_pressure.svg)

## Uncertain inputs and how far they move the answer

- **Fill accuracy.** At 280 °C, 55/60/63/65 mL give 66.7/67.7/69.0/70.5 bar(g). Going from 60 to 65 mL
  pulls liquid-full down from about 330 °C to about 310-315 °C. So measure the charge; don't eyeball it.
- **Solutions treated as water.** The 0.2-0.5 M salts and the 10 wt % levulinic acid shift the liquid
  volume by a few percent (estimate). The 10 % vapor space is there to absorb that. Solutes also lower
  the vapor pressure slightly, which I left out, so the pressure estimates err high.
- **Gas made by the cerium nitrate chemistry (not in any estimate above).** Turning Ce(III) into CeO2
  needs an oxidant. The air in the headspace covers only about 4 % of it (1.4 mmol of air for 30 mmol of
  Ce at 0.5 M and 60 mL), so nitrate does most of it. If all of that nitrate became NO, the gas would add
  up to 27 bar at 280 °C (0.5 M) or 10 bar (0.2 M). That is an upper bound; nitrite, N2O or N2 give less
  or no gas. Start at 0.2 M and measure (see below).
- **Head temperature.** Kestrel measured it bare, in a 22 °C room. Hood airflow will change it. A 10 °C
  change on the head moves the disc limits by under 1 %.
- **Heat lost to the room at 280 °C.** Between 60 W (my surface estimate) and 200 W (your notes) gives a
  hold duty of 53-88 %.
- **Chiller and small gas parts.** Not quoted: $0.6-6.2k.

## Ask Kestrel before the PO

1. A revised quote with the lines above, the lead time on the machined gasket head, and whether the quote
   can be extended past January 9.
2. Whether the MD-02 with the CS-02 is rated for a 280 °C vessel. Its bearings are listed "250 °C with
   cooling".
3. Whether the HLM-1 stays latched off after a power cut and trips on an open thermocouple, and whether
   the RC-1 restarts a program by itself after a power cut.
4. The free volume with the gasket head (I assumed 94 mL).
5. The vessel's hydrotest certificate, and whether a mantle above 400 W exists (the RC-1 can drive
   1,000 W).
6. If you go with C-276: C-276 versions of the gauge, valves, safety head and tubing, and their prices.

## What to measure at first use, before trusting these numbers

1. **N2 leak test** at room temperature, at the highest pressure you will run (about 85 bar(g)), on every
   fitting.
2. **Prove the shutdowns.**
   - During the first heat, lower the HLM-1 set point below its reading. The contactor should open and stay
     open until you reset it.
   - Stop the chiller. The FS-02 should cut the heater.
   - Repeat both before every unattended run, since a welded contactor, a displaced HLM-1 thermocouple or
     a stuck flow switch shows no other sign.
3. **First heat with 60 mL of water and air, to 280 °C.**
   - Log the pressure against temperature. It should follow about 58 bar(g) at 270 °C and 68 at 280 °C,
     within the gauge's ±2.6 bar. A clearly higher reading means less free volume than assumed: stop and
     find out why.
   - Also record:
     - the heater duty at the hold (estimate 53-88 %);
     - the offset between the wall thermocouple (HLM-1) and the internal one through the ramp and hold,
       which you need to set the HLM-1;
     - the temperature of the drive housing (well below 120 °C) and of the chiller water.
4. **An inert run before the first H2 run.** Heat 50 mL of water with 35 bar(g) of N2 to 200 °C; expect
   about 85 bar(g). Then do the first H2 run attended, with leak checks.
5. **First cerium nitrate run at 0.2 M.** Read the gauge after cooling to 20 °C. Anything above zero is
   gas the chemistry made; use it to scale up before going to 0.5 M. Vent the vessel in the hood, because
   NOx is likely.

## What I did not check

- **Vessel and closure stress.** I relied on Kestrel's MAWP.
- **Corrosion rates** in nitrate and HNO3 at 280 °C, beyond the vendor guide. Also iron, chromium and
  nickel pickup into the nanocrystals, which is a purity question, not a safety one.
- **Base mineralizers.** If you later add NaOH or NH3, which is common for shaped CeO2, the guide lists
  316L only below 1 M and 200 °C.
- **The H2 supply.** That covers the gas cabinet, a flow-restricting orifice or excess-flow shutoff, H2
  detection, and what happens if the regulator fails open with the inlet valve open: H2 then flows out
  through the burst disc until someone closes the cylinder. Close the cylinder and the inlet valve before
  heating, and take all of this to EHS.
- **Electrical wiring and grounding.**
- **Disc fatigue life** beyond Kestrel's 60 % rule.
- **The bombs at 260-280 °C.** That practice is above the usual 250 °C PTFE limit and deserves its own
  look.

## Files

- `checks/params.json` is the single parameter source: every input with its source, the criteria, and
  the five options I compared.
- `checks/run_checks.py` (Python 3, standard library only) runs every check from it and writes
  `checks/results.json`, stamped with parameter hash `3273ab309081`, plus the two figures. Re-run it after
  any change to the design.
