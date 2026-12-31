# HTR-100 design check

I checked draft 3 of the design notes, the parts list and the Kestrel datasheet excerpts in `htr100_design/`. Pressures are gauge unless marked "abs". Liquid volumes come from the steam table in your notes, with water standing in for the dilute solutions.

## Bottom line

**Don't send the PO as drafted.** Built this way, both kinds of run would most likely end with a burst rupture disc:

- **R1:** 75 mL fills the vessel with liquid at about 250 °C (about 155 °C in the liner).
- **R2:** the real pressure is about 94 bar, not 55.5 bar, and once the head is hot the 100 bar disc bursts at about 94-95 bar.

There are five more problems:

1. **316L with the PTFE liner can't take the ZrOCl2/HCl runs.** The liner is rated to 250 °C. It also leaves the head, seal, port fittings, disc, thermowell, dip tube and impeller exposed to the chloride.
2. **The FKM O-ring limits the whole reactor to 200 °C,** and to 150 °C for long runs in steam.
3. **The stirrer will be wrecked on the first run** without the CS-02 cooling sleeve, which both run types need. Hood 3 has no water to feed the sleeve.
4. **R1 runs overnight with no independent over-temperature cutoff.** Kestrel requires the HLM-1 for unattended heating.
5. **The 0-100 bar gauge is too small** for the corrected pressures and for the disc you need.

The fixes cost money, so you need to make two decisions before Jan 9:

- **Will chloride (ZrOCl2, HCl) go into this reactor?**
  - If yes, the vessel has to be Alloy C-276 (MR-100-HC). The order then comes to $24,400-25,700, about $8,400-9,700 over budget.
  - If no, 316L is fine for the nitrate (CeO2) runs and for the hydrogenation.
- **Do you need 280 °C, or is 270 °C enough?** Above 275 °C the only seal is a graphite flat gasket. That gasket needs the gasket head (-GH), which can't be retrofitted, so it has to be on this PO.

**The one correct build that fits $16,000:**

- 316L vessel, standard head, FFKM O-ring
- R1 capped at 270 °C
- no chloride in the vessel

It comes to **$15,768 with shipping**, and fits only if you can get cooling water to the stirrer without buying a chiller.

## 1. Corrected pressures and fill (also for the EHS form)

### Fill

The 70-80 % habit was applied to the nominal 100 mL. Kestrel says to work from two things:

- the free volume: 94 mL bare, 82 mL with the liner;
- the liquid density at the top temperature.

75 mL of water (74.9 g) takes up 99.8 mL at 280 °C. It fills the bare vessel at about 252 °C and the lined one at about 154 °C. The trapped air pushes the pressure past the disc a degree or two before that. Once the vessel is full of liquid, the pressure climbs roughly 10-20 bar per °C.

The fill limits below leave at least 15 % vapor space at the top temperature. Kestrel says to leave vapor space but gives no number; 15 % is my margin.

| Top temperature | Bare vessel (94 mL free) | With LN-100 liner (82 mL free) |
|---|---|---|
| 200 °C | 69 mL | 60 mL |
| 250 °C | 64 mL | 55 mL |
| 270 °C | 61 mL | liner not allowed |
| 280 °C | **60 mL** | liner not allowed |

R2's 50 mL is fine: about 61 % of the free volume at 200 °C.

### R2 pressure: about 94 bar, not 55.5

Your estimate adds the 40 bar of H2 charged at 20 °C without heating it.

- Heating the H2 to 200 °C multiplies its pressure by 473/293, or 1.61.
- The liquid expands from 50 to about 57 mL, which squeezes the gas space from 44 to about 37 mL. That is another factor of 1.20.
- H2 ≈ 41 bar abs × 1.61 × 1.20 ≈ 80 bar abs. Adding 15.5 bar of steam gives 95 bar abs, or 94 bar.
- H2 dissolving in the water takes off a few bar.

**Use 95 bar as the design maximum. R2 governs, not R1.**

### R1 pressure at 60 mL and 280 °C: about 68 bar

The air is heated (×1.89) and squeezed into the roughly 15 mL of gas space left, so it adds about 4 bar, not 1. At 270 °C, R1 is about 58 bar.

### Not in either estimate: gas made by the chemistry

Ce(III) has to be oxidized to make CeO2. If nitrate does the oxidizing and is reduced to NO:

- 0.5 M Ce in 60 mL can make up to 0.01 mol of NO;
- in the 15 mL of gas space at 280 °C, that is up to about 30 bar more.

I don't know how much actually forms. Start the Ce runs dilute and read the gauge after cooling to room temperature. Anything above the starting pressure is gas the run made.

## 2. What's wrong with the hardware

### 2.1 Rupture disc: wrong rating, wrong material

Kestrel's rules:

1. Maximum operating pressure must stay at or below 60 % of the burst pressure at the disc temperature, because every run here cycles.
2. Marked burst plus 5 % must not exceed the MAWP.
3. 316 foil discs pit in chloride and burst early.

The disc sits on the head. The head runs at 185 °C when the vessel is at 280 °C (150 °C with the sleeve), and at 135 °C when the vessel is at 200 °C (100 °C with the sleeve).

Each percentage is operating pressure ÷ burst pressure at the head temperature, without and with the sleeve:

| Disc (marked burst) | R1: 68 bar at 280 °C | R2: 94 bar at 200 °C | Highest burst (MAWP 207 bar) |
|---|---|---|---|
| RD-18-1450 (100 bar), as drafted | 73-74 %, fails | 99-101 %, bursts | 105 bar, ok |
| RD-18-2000 (138 bar) | 53-54 %, ok | 72-73 %, fails | 145 bar, ok |
| **RD-18-2500 (172 bar)** | 42-43 %, ok | 58 %, ok | 181 bar, ok |
| RD-18-3000 (207 bar) | 35-36 %, ok | 48-49 %, ok | 217 bar, fails |

Even at your own 65 bar, the RD-18-1450 is at 70-72 % of its hot burst pressure. "1.5× the design maximum" isn't Kestrel's rule. With the 60 % rule and the temperature factor, the marked burst has to be about 1.8× the maximum operating pressure.

**Order RD-18-2500 discs in Alloy C-276 (RD-18-2500-HC)** for any vessel that will see chloride. Nickel (-NI) doesn't hold up to the nitric acid runs. The 316 disc is acceptable only if chloride never goes in.

R2 at 40 bar H2, 50 mL and 200 °C sits just inside the 60 % limit (58 %), so treat that as the ceiling. A 35 bar charge gives about 84 bar.

### 2.2 Vessel material: the liner doesn't make 316L OK for chloride

**316L can't be used for chloride.**

- ZrOCl2 counts as chloride service (materials guide, note 2), and some runs add HCl.
- Kestrel lists 316L as not recommended for chlorides above 60 °C, or for HCl at any temperature.
- The failure is chloride stress-corrosion cracking. It can crack a stressed part through with no visible corrosion. It is the most common cause of cracked head fittings and thermowells in hydrothermal service.

**The LN-100 liner doesn't fix that.**

- It is rated to 250 °C, and you plan 280 °C. Your bombs surviving 260-280 °C isn't a rating: above 250 °C PTFE creeps, the rim cracks, and liners lock in the bore.
- It doesn't seal to the head. HCl-bearing vapor and condensate still reach the head, the seal, the port fittings, the gauge, the valves and the disc.
- The 316L thermowell, dip tube, impeller and shaft still sit in the solution.
- It cuts the free volume to 82 mL.

**Titanium isn't a cheaper way out.**

- It's not for H2 above 80 °C, which rules out R2.
- It's not recommended in hot HCl above 5 %. 0.5 M ZrOCl2 hydrolyzing in 0.5 M HCl ends up at about 1.5 M HCl, roughly 5 %.
- Its 138 bar MAWP caps the disc at RD-18-1450, which can't meet the 60 % rule at 280 °C.

**Alloy C-276 covers everything you listed:** chloride to 350 °C, dilute HCl, dilute nitric acid and H2. Two checks before you pay about $8,450 extra:

- The materials guide calls itself general guidance. Have Kestrel or a corrosion specialist confirm C-276 in about 1.5 M HCl at 280 °C.
- The gauge, needle valves and disc holder are all 316 and see the same vapor. Ask whether they come in C-276, or use a diaphragm-seal gauge.

### 2.3 Head seal

- **FKM O-ring (as drafted):** 200 °C maximum, and not for steam above 150 °C for long periods. R1 is 24 h of steam at 280 °C, and R2 is steam at 200 °C. The 207 bar MAWP only applies while the seal is within its rating. So the drafted reactor is a 150-200 °C reactor, and the "3× margin" on MAWP doesn't hold above that.
- **FFKM O-ring (OR-100-FFKM, $185):** 275 °C, and fine in steam, acids and H2. It covers R2, and R1 up to about 270 °C, on the standard head.
- **Above 275 °C:** the only option is the GK-100 graphite gasket (350 °C).
  - It needs the gasket head (-GH, +$1,150). The gasket head is machined to order and can't be added later.
  - The gasket is single use, at $38 a run. At 3-4 runs a week above 250 °C, that is $5,700-7,600 a year.
  - With the gasket head you can't use O-rings. Use GP-100 PTFE gaskets (250 °C) for R2 and cooler runs.

### 2.4 Stirrer cooling: CS-02, FS-02 and a water supply

- Kestrel requires the CS-02 sleeve whenever the vessel runs above 150 °C, which both R1 and R2 do.
  - Without it, the head reaches 135 °C in R2 and 185 °C in R1.
  - The NdFeB magnets are rated to 120 °C. Above that they lose strength and are permanently demagnetized, so the coupling slips and stirring stops, probably on the first run.
- The sleeve needs at least 0.5 L/min of water at no more than 25 °C. Hood 3 has no water, so you need one of two things:
  - a small recirculating chiller. The load is about 150 W at 280 °C, so pick one with a few hundred watts of capacity at 20 °C. Kestrel doesn't sell one. My rough estimate is from under $1,000 for an industrial unit to several thousand for a lab unit.
  - a water line from facilities.
- Wire the FS-02 flow switch into the HLM-1 interlock, so that losing cooling water cuts the heater.

### 2.5 Over-temperature cutoff: HLM-1

- R1 runs overnight with no one there. Kestrel's operating instructions call for the HLM-1 on any MR reactor heated unattended. Most institutions also require an independent cutoff, and EHS will ask.
- The RC-1 alarm can't stand in for it:
  - It reads the control thermocouple, so it does nothing if that thermocouple fails or slips out of the well.
  - It does nothing if the SSR fails on, which is how SSRs most often fail.
  - The HM-100 has no thermocouple of its own.
  - A buzzer at night alerts no one.
- With a failed-on SSR, the 400 W mantle (up to 450 °C at the surface) keeps heating. Steam alone is about 85 bar at 300 °C, and the seal fails well before that.

### 2.6 Gauge

Kestrel wants the working pressure below 2/3 of full scale for cycling service.

- On the 0-100 bar gauge, R2 is 94 % of full scale and R1 is 68 %.
- Its 130 bar overrange limit is below the burst pressure of the disc you need (up to 181 bar), so the gauge would be overpressured before the disc went.
- **PG-63-160**, at the same price, puts R2 at 59 % and R1 at 42 %, with a 208 bar overrange.

### 2.7 Smaller things

- **Gas purge.** The list has nothing for the N2 purge: no N2 supply or regulator, and no tee and valve to switch between N2 and H2.
  - Add a check valve between the regulator and the inlet valve.
  - The inlet has a dip tube, so opening it while the vessel is above line pressure pushes hot liquid back into the line and the regulator.
- **Logging.** A dial gauge won't tell you what happened overnight, which was one of your reasons for buying this.
  - The RC-1 takes a 4-20 mA pressure transducer (not included) and logs over RS-485.
  - Tee the transducer onto the gauge port, with C-276 wetted parts if chloride goes in.
  - For R2 it also gives you H2 uptake. The 40 bar charge is about 0.074 mol of H2, and full conversion of the 0.044 mol of levulinic acid uses about 60 % of it.
- **Tubing.** 3 m has to cover both the H2 line from the gas cabinet and the vent line, so measure it. Clamp the vent line: Kestrel requires it to be restrained.
- **Fine as drafted:**
  - the needle valves: packing rated to 232 °C against at most 185 °C at the head, and 413 bar;
  - the tubing;
  - the gauge socket: at most 185 °C against its 200 °C limit;
  - the RC-1: the 400 W mantle draws 3.3 A;
  - the stirrer speed range and the 1/8 in. vent size;
  - the steam-table values.
- **Heat-up estimate.** It is about right, but with the sleeve removing about 150 W, heat-up will take longer than 40 min. Kestrel's head-temperature table was measured with the sleeve running at 280 °C in the HM-100, so the mantle does get there.

## 3. What to change in the order

### Whatever you decide

| Line | Draft | Change to | Cost change |
|---|---|---|---|
| new | not ordered | add **CS-02** cooling sleeve | +$540 |
| new | not ordered | add **FS-02** flow switch | +$260 |
| new | not ordered | add **HLM-1** high-limit module | +$690 |
| 2 | LN-100 ×2 | delete | −$840 |
| 8 | RD-18-1450 ×3 | **RD-18-2500-HC** ×3 (or 316 RD-18-2500 ×3 if chloride never goes in) | +$195 (or $0) |
| 9 | PG-63-100 | **PG-63-160** | $0 |
| 13 | OR-100-FKM ×5 | delete (replaced by the seals below) | −$60 |
| 11 | tubing, 3 m | measure the runs; probably more | small |
| new | not ordered | check valve on the gas line; N2 supply and switching valve, if you don't have them | small, other vendor |
| new | not ordered | cooling water for the CS-02: a recirculating chiller, unless you can borrow one or get water piped to hood 3 | get quotes, other vendor |

### Depending on the two decisions

|  | Standard head + OR-100-FFKM ×2 (R1 ≤ 270 °C) | Gasket head (-GH) + GK-100 ×10 + GP-100 ×5 (280 °C) |
|---|---|---|
| **MR-100-316**: no chloride, 316 discs | **$15,768** ($232 under) | $17,048 ($1,048 over) |
| **MR-100-HC**: chloride OK, -HC discs | $24,413 ($8,413 over) | $25,693 ($9,693 over) |

The totals include the quote prices, the H2 regulator and $350 shipping. They leave out:

- the chiller;
- any extra for the stirrer's C-276 pressure housing, which has to match the vessel;
- any extra for C-276 head fittings.

### What I'd do

- **If the ZrOCl2 work is a main reason for buying the reactor,** C-276 is the only option that works. Don't buy the 316L-plus-liner version hoping it holds up. Ask Kestrel to extend quote KPS-26-0412 while you find the extra money.
- **If the PO has to go out on Jan 9 within $16,000,** order the 316L standard-head build with FFKM.
  - Keep it chloride-free and label the vessel "no chlorides". Make ZrO2 from a chloride-free precursor such as zirconyl nitrate, or keep the ZrOCl2 runs in the bombs within their rating.
  - If you buy a C-276 vessel later, the mantle, controller, HLM-1, FS-02, chiller and gauge carry over. The stirrer housing and the wetted fittings don't.
- **If you will ever want this reactor above 270 °C,** the gasket head is the one thing you can't add later.
- **If the catalysis subgroup pays for the H2 regulator** ($890), since it serves only their runs, the 280 °C 316L build comes to about $16,160.

### Ask Kestrel before Jan 9

- a quote extension, if you need one;
- the MD-02 price with a C-276 pressure housing, and the -GH adder on the HC vessel;
- a C-276 gauge, valves and disc holder, or a diaphragm-seal gauge;
- confirmation of C-276 in about 1.5 M HCl at 280 °C;
- whether the RC-1's pressure input and RS-485 logging are included in its price.

## 4. Numbers for the EHS form and the SOP

- **Design maximum operating pressure: 95 bar,** set by R2 (40 bar H2 at 20 °C, 50 mL, 200 °C). R1 is about 68 bar at 280 °C with 60 mL, plus any gas the reaction makes, which you still need to measure.
- **Relief:** RD-18-2500 (-HC), marked 172 bar at 22 °C, ±5 %.
  - At the head temperature it bursts at about 156-163 bar.
  - Cold, it bursts at no more than 181 bar, against a vessel MAWP of 207 bar.
- **Limits:**
  - fill from the table in section 1;
  - H2 charge at most 40 bar at 20 °C, with at most 50 mL, at no more than 200 °C;
  - maximum temperature set by the seal: 270 °C with FFKM, 280 °C with GK-100;
  - no chloride in a 316L vessel.
- **Cutoffs and disc care:**
  - The HLM-1 latches, with the FS-02 on its interlock input.
  - Replace the disc after any burst or over-temperature trip, and at least every 12 months.

## 5. Separately: the PTFE bombs you use now

The same arithmetic applies to them:

- 75 % of a 45 mL cup is 34 mL of water, which takes up about 45 mL at 280 °C. The cup is full of liquid.
- At 80 % fill, the cup is past full by 260 °C.
- PTFE cups are generally rated to 250 °C.

"No problems so far" isn't a margin. Until someone checks the bombs' rating, I'd keep them at or below 250 °C and no more than about two-thirds full.
