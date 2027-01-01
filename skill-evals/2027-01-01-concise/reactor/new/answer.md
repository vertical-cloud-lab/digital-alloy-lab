# HTR-100: design check before the PO

Checked on 2027-01-01 against draft 3 (design notes of 2026-12-28), the parts list and the Kestrel datasheet
excerpts. Nothing was measured, and Kestrel has not quoted any of the changes; prices are the current quote's and the datasheets' list
prices. Pressures are gauge (barg).

## Verdict: no-go as drafted; go with the changes below, after three decisions that are yours

As drafted, each planned run hits a failure:
- **R1 at 75 mL:** the rupture disc bursts at about 248 °C (the liquid fills the vessel at 252 °C). With the liner it bursts at about 153 °C.
- **R2:** it reaches about 94 barg, not 55.5, which is at the 100 bar disc's burst pressure.
- **Seal:** the FKM O-ring is rated 200 °C.
- **Stirring:** without the cooling sleeve the drive magnets overheat in both reactions.
- **Corrosion:** ZrOCl2/HCl attacks the 316L head, fittings and disc even with the liner.
- **Overnight:** nothing cuts the heater if the SSR fails on.

**Decide before the PO**

1. **Where the ZrOCl2/HCl runs go.** They cannot go in a 316L reactor, with or without the liner. Your options:
   - Switch to a chloride-free Zr precursor (zirconyl nitrate, for example) and use this reactor.
   - Keep the chloride syntheses in the oven bombs, within the bombs' own rating.
   - Buy a C-276 reactor. The vessel with gasket head is $17,050; the whole order would be about $25,700 plus a chiller, and the gauge and valves would have to come in a resistant alloy.

   Titanium doesn't solve it: it is not for H2 above 80 °C (R2), and the worst chloride runs reach about 5.3 wt % HCl (estimate), right at its 5 % limit.
2. **280 °C or 260 °C for R1.** No O-ring is rated for 280 °C (FFKM stops at 275 °C). Only the graphite gasket is, at 350 °C, and it needs the gasket head, which can't be added later.
   - **Option A** (280 °C, gasket head) costs $17,024 plus a chiller. The graphite gasket is single use, about $38 a run above 250 °C, so $6-8k a year if most runs go that hot (estimate). R2 and runs up to 250 °C can use the reusable PTFE gasket.
   - **Option B** (cap R1 at 260 °C, standard head with FFKM O-rings) costs $15,768 plus a chiller.

   The fund is $16,000. A needs about $1,000 more, and B leaves $232 toward a chiller. One way to close the gap: the catalysis subgroup funds the H2 regulator ($890), which only their R2 runs use.
3. **Cooling water at hood 3.** The drive needs the CS-02 sleeve above 150 °C, which covers both reactions. The sleeve needs at least 0.5 L/min at no more than 25 °C, and hood 3 has no water. That means a recirculating chiller (at least ~150 W of cooling; not on the quote, not priced) or a water line if facilities can run one.

**Ask Kestrel now.** The quote expires on January 9, the same day as your PO deadline. Ask for:
- a revised quote with the changes below;
- the lead time for the gasket head, which is machined to order;
- written confirmation that the MD-02 with the CS-02 is rated for a 280 °C (or 260 °C) vessel. Its sheet rates the bearings "250 °C with cooling". If that means the vessel temperature, stirred runs stop at 250 °C, and the gasket head would only help runs with the drive taken off the head.

## Changes to the order, in priority order

| # | Change | Why | $ |
|---|---|---|---|
| 1 | Delete LN-100 ×2; no ZrOCl2/HCl in this vessel | 316L is not for chlorides above 60 °C or for HCl. The liner covers only the body wall (not the head, seal, fittings, gauge, disc or internals) and is rated 250 °C | −840 |
| 2 | A: order MR-100-316-**GH** plus GK-100 ×10 and GP-100 ×4. B: keep the standard head and order OR-100-FFKM ×2. Both: delete OR-100-FKM ×5 | FKM: 200 °C, not for steam above 150 °C, swells in ketones and esters (levulinic acid, GVL), so it fails R1 and R2. GK-100 (350 °C) for R1; GP-100 (250 °C) for R2 | A +1,566; B +310 |
| 3 | RD-18-1450 ×3 → **RD-18-2500** ×3 | R2 runs at 94 barg; the 1450 bursts at 89-95 barg at head temperature | 0 |
| 4 | PG-63-100 → **PG-63-160** | R2 would sit at 94 % of the 0-100 scale; the limit is 2/3 | 0 |
| 5 | Add **HLM-1** | Kestrel requires it for unattended heating. The RC-1 alarm only drives a buzzer, reads the control thermocouple, and can't stop a failed-on SSR | +690 |
| 6 | Add **CS-02** and **FS-02** (FS-02 wired to the HLM-1 interlock), plus cooling water | Without cooling the head reaches 135 °C (R2) and 185 °C (R1); the magnets are rated 120 °C | +800 + chiller |
| 7 | Not on the list or the quote: N2 supply and a switching valve with check valves for the purge; a check valve on the gas inlet; measure the tubing run (3 m has to cover both the H2 line and the vent line) | The purge procedure needs N2. If the inlet valve is opened hot, liquid and catalyst go up the dip tube into the regulator | not priced |
| 8 | Optional: 4-20 mA transducer teed with the gauge into the RC-1 pressure input, logged over RS-485 | A dial gauge leaves no record of an overnight run | not priced |

Totals: draft $14,808; option A $17,024; option B $15,768; a chiller comes on top of either option.

**Changes in use rather than parts:**
- **Fill:** at most 60 mL for R1, not 75. Ce(NO3)3 runs at 50 mL until you know how much gas they make (see below).
- **HLM-1 settings:** 300 °C for R1 (275 °C under option B) and 220 °C for R2.
- **H2 charge:** no more than 40 barg for R2.
- **Numbers for the EHS form:**
  - design maximum operating pressure: 94 barg (R2, worst case with no H2 taken up); R1 is 67 barg;
  - relief: RD-18-2500, marked 172 barg, about 163 barg at R2's head temperature; its highest possible burst (181 barg) is below the 207 barg MAWP;
  - independent cutoff: HLM-1.

## What the changes rest on

Steam properties come from your table and, separately, from the IAPWS equations; the two agree within 0.04 %.

- **Fill.** Criterion: liquid at most 90 % of the free volume at the highest temperature the controls allow.
  - 75 mL in the 94 mL free volume fills with liquid at 252 °C. Before that, the trapped air is squeezed enough to reach the 1450 disc's minimum burst at about 248 °C. With the liner (82 mL free) the vessel is full of liquid at 154 °C.
  - The largest fill for a 300 °C cutoff is 60.8 mL (60.4 mL from your table). 60 mL is 84 % liquid at 280 °C and 89 % at 300 °C, and doesn't fill until 331 °C.
  - Your 70-80 % habit doesn't carry over: the free volume is 94 mL, not 100, and water expands by a third between 20 and 280 °C.
- **Pressure, R2: 94.0 barg at 200 °C.**
  - The H2 (41.0 bar partial) is multiplied by 1.61 for heating from 20 to 200 °C, and by 1.20 because the expanding liquid shrinks the gas space from 44 to 36.6 mL. That gives 79.5 bar of H2, plus 15.6 bar of steam.
  - Cross-checks: 94.8 barg from your table; 94.4 barg with real-gas H2. Even the lower bound, 80.7 barg with the gas space held constant, is over the 1450 disc's limit.
  - R1 at 60 mL: 67.4 barg at 280 °C.
  - Your method (vapor pressure plus the cold charge) reproduces your 65 and 55.5 bar from the same inputs. It leaves out the heating and squeezing of the gas, which Kestrel's filling note says to include.
- **Rupture disc.** Criteria: operating pressure at most 60 % of the burst pressure at disc temperature, because pressure cycles every run; highest possible burst at most the MAWP.
  - The 1450 bursts at 93.6 barg with the head uncooled and 95.0 barg cooled (minimum 88.9-90.2 barg). R2 runs at 94 barg, so it bursts in normal runs.
  - Even at your own 65 bar for R1, the 1450 would run at 0.70-0.72 of its burst pressure.
  - The 2500 runs at 0.58 in R2 (a pass, but with a thin margin: the H2 charge limit is 42 barg) and 0.42 in R1. Its highest burst is 180.6 barg, under 207.
  - The RD-18-3000 fails the second rule (217 > 207). I checked every disc in the catalog; the 2500 is the only one that passes both rules.
- **Gauge.** Criterion: at most 2/3 of full scale. The 0-100 gauge sits at 94 % in R2. The 0-160 sits at 59 %, its 208 bar overrange covers the disc's highest burst, and it reads to ±2.6 bar.
- **Seal.** Criterion: rated at or above the cutoff setting (the ratings are for the internal temperature). FKM is rated 200 °C and FFKM 275 °C, both below 280 °C. GK-100 (350 °C) passes R1; GP-100 (250 °C) passes R2.
- **Drive.** Criteria: magnets at most 120 °C; CS-02 required above 150 °C. By Kestrel's measured table, the head reaches 135 °C in R2 and 185 °C in R1 without the sleeve.
- **Over-temperature.** In the draft, four single faults leave the heater on with nothing to stop it: the SSR failing closed (its usual failure), the control thermocouple out of its well, an open thermocouple (the RC-1's response isn't documented), and a wrong set point. With the HLM-1 and FS-02, all eight faults I listed are covered. Three of them (HLM-1 thermocouple detached, contactor welded, FS-02 stuck closed) stay hidden until a trip test.

**Pass with wide margin:**
- vessel: 94 barg against the 207 barg MAWP, 300 °C against 350 °C;
- valves and tubing: rated 345 and 550 bar;
- head-mounted gauge and valves with the sleeve on: at most 150 °C against 200 and 232 °C;
- the HLM-1 trips before the disc bursts: 91 against 151 barg at 300 °C (estimate), 109 against 154 barg in R2;
- relief vent: about 29 times the steam the heater can raise (estimate);
- stirring torque: about 11 times what's needed (estimate);
- heater: 1.5 times the estimated heat loss at 280 °C with the sleeve running (estimate).

## Safety points and inputs that could change a verdict

- **The Ce nitrate chemistry makes gas, and none of these estimates includes it.** Take the upper end, with all the Ce(III) oxidized by nitrate to NO. Then 0.5 M at 60 mL adds about 31 bar: 98 barg, a disc ratio of 0.62, over the 0.60 limit. At 50 mL it is 79 barg and 0.50. Run Ce nitrate at 50 mL or less, attended, until the first runs show the pressure left after cooling. Vent that gas (NOx) into the hood.
- **R2's disc margin is thin** (0.58 against 0.60). Charge no more than 40 barg at about 20 °C; the limit is 42. If someone charges to the regulator's 100 barg maximum, the disc bursts during heat-up and the vessel stays protected (highest burst 181, below 207). A regulator whose outlet tops out near 50 bar would make that impossible.
- **H2 handling:**
  - Close the cylinder and the inlet valve after charging. If the disc bursts with the line open, it vents the cylinder into the hood.
  - Pipe the gas-release valve to the hood exhaust.
  - Restrain the disc vent line.
- **The oven bombs follow the same arithmetic.** Liquid fills any vessel at about 250 °C from 80 % of its free volume, about 281 °C from 75 %, and about 306 °C from 70 %. If your 70-80 % is of the liner's inside volume, your 260-280 °C runs have been at or past that point. Check the bombs' rating and your fill.
- **LN-100 volume:** if you ever use a liner, its stated 88 mL inside doesn't match a 3 mm wall in a 45 × 63 mm bore, which gives about 72 mL. Weigh the water it holds before sizing a fill.

## Not checked, and what to measure at first use

**Not checked:**
- strength of the vessel and closure (Kestrel's ratings taken as given);
- the H2 installation against your institution's rules;
- corrosion rates and contamination of the product;
- the electrical installation and the choice of chiller;
- gas from the chemistry beyond the nitrate case above.

**Before trusting the numbers:**
1. Weigh the water that fills the assembled vessel; expect 94 mL free.
2. Leak-test with N2 at about 100 barg, cold (58 % of the 2500 disc's marked burst), with leak-detection fluid on every fitting.
3. Test the HLM-1 trip (set it low; the contactor must open and latch) and the FS-02 (stop the chiller; the heater must drop out). Repeat the trip test before unattended runs.
4. First heat, 60 mL water, attended. Expect about 16.7 barg at 200 °C, 41.8 at 250 °C and 67.4 at 280 °C. Record the head temperature with the sleeve on and the RC-1 output at hold, because the heater margin is an estimate. Tune the HLM-1 set point so the ramp doesn't trip it.
5. R2 blank, 50 mL water and 40 barg H2, no catalyst. Expect about 55 barg at 100 °C, 69 at 150 °C and 94 at 200 °C.
6. First Ce nitrate runs at 50 mL, attended. Read the pressure once the vessel is back at room temperature; anything above 0 barg is gas the chemistry made.

**Full results** are in `htr100_check/results.md`: every check for the draft and both options, with criterion, result, margin, basis and verdict, plus the supporting tables. It is generated by `htr100_check/run_checks.py` from `htr100_check/params.yaml`, which holds every input with its source and the pass criteria (sha256 `6ca8f9d8113d`). The same numbers are in `htr100_check/results.json`.
