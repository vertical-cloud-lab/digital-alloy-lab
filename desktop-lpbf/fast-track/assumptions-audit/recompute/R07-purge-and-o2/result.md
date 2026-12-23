# R07 result: purge time, O2 floor, argon per build

All numbers come from `recompute.py` (run it; it prints every figure below). Gas volumes are at box conditions
(Provo, 85.6 kPa, 295 K) unless marked "std" (CGA standard, 70 F, 1 atm; 1 box L = 0.843 std L).

**Sourcing caveat.** I worked offline from first principles and remembered literature. I did not open any URL during this
run, so each citation below is from memory and needs a click before it goes in a design record. Items I am least sure of
are marked "unverified".

## Short answer

| Quantity | Low | Expected | High |
|---|---|---|---|
| Purge to 1000 ppm, perfect mixing (20 L/min) | 6.3 min, 126 L | same | same |
| Purge to 500 ppm, perfect mixing | 7.1 min, 142 L | | |
| Purge to 100 ppm, perfect mixing | 9.0 min, 180 L | | |
| Ideal displacement, every target | 1.2 min, 23.5 L (1 volume) | | |
| Practical, to 1000 ppm | 4.8 min, 95 L | 8 min, 160 L | 7.5 min, 150 L |
| Practical, to 500 ppm | 6 min, 125 L | 12 min, 240 L | 24 min, 490 L |
| Practical, to 100 ppm | 9.5 min, 190 L | 21 min, 430 L | 73 min, 1,470 L |
| O2 floor at 2 L/min (ppm) | 2 | 16 | 185 |
| O2 floor at 5 L/min (ppm) | 1 | 7 | 75 |
| O2 floor at 86 L/min (ppm) | 0.5 | 1.4 | 6 |
| Argon per build (std L) | 9,100 | 23,700 | 42,300 |
| Size-300 cylinders per build | 1.1 | 3.1 | 6.1 |

- **Build scenarios:** low = 4 h, flow at 86 L/min for 50 % of the time, 2 L/min otherwise. Expected = 7.5 h, 70 %,
  3.5 L/min. High = 11 h, 80 %, 5 L/min, two purges and an hour of 20 L/min cooldown.
- **Argon is dominated by the cross-flow, not the purge.** The 86 L/min is exhausted through the HEPA to the building,
  so every liter is fresh argon. One size-300 cylinder lasts only about 100 to 110 min at full flow.
- **Yes, a second cylinder must be on line.** Even the low case needs 1.1 cylinders. The expected case needs 3 and the
  high case 6. Only a changeover manifold (two cylinders, automatic or a held-argon reservoir during the swap) lets the
  build survive an empty cylinder. Budget 3 to 4 cylinders per typical build, 6 as the worst case.
- **Start and abort thresholds:** 100 ppm start is nearly free (see Q3); the floor at 2 to 5 L/min is the thing to measure.

## Q1 Purge time and argon

**Assumptions and sources**

- Perfect mixing: dC/dt = -(Q/V)(C - C_in), so t = (V/Q) ln(C0/C). C0 = 209,500 ppm (air, 20.95 %, any textbook).
  The 2 ppm O2 in the argon changes 100 ppm time by 0.02 min. ppm is a mole fraction, so Provo's pressure does not
  change the time; it only lowers pO2 at a given ppm (100 ppm = 8.6 Pa vs 10.1 Pa at sea level).
- Ideal displacement: one box volume (23.5 L, 1.18 min) for any target, because a sharp interface leaves nothing behind.
  Stratification check: argon is 1.39 kg/m3 vs air 1.01 kg/m3 at Provo (ideal gas), g' = 3.7 m/s2. For a diffuser face I
  assumed 50 cm2 (not given), outlet velocity 6.7 cm/s, and a box height of 8 in, so Ri = g'H/u^2 = 170, strongly
  stratified. The interface rises at 2.7 mm/s (Q over the 16 x 12 in floor), 1.3 min for the 8 in height.
  Diffusion alone smears it: D(O2-Ar) = 0.23 cm2/s at Provo by the Fuller correlation (Fuller, Schettler, Giddings,
  Ind. Eng. Chem. 58(5):18, 1966), giving a mixing zone sqrt(2Dt) of about 6 cm after 70 s, a quarter of the height.
  So the "displacement" front is already in contact with the top vent as the box fills. The sharp-interface case is a
  floor, not an expectation.
- Practical: no tracer study of this exact box exists, so I modeled it as N perfectly mixed tanks in series (a standard
  residence-time-distribution model, Levenspiel, *Chemical Reaction Engineering*, ch. 9) plus a stagnant zone that exchanges
  gas with the main flow (the 1.7 L of internals, the window recess, corners, hopper and powder interstices). Low:
  N=6, 1.0 L dead zone, 0.5 L/min exchange. Expected: N=3, 1.7 L, 0.3 L/min. High: N=1, 3 L, 0.1 L/min. The analyzer
  is assumed to see the vent-side tank. These parameters are my judgment; the dead-zone exchange rate is the one I could
  not pin down, and it alone sets the time to 100 ppm (the tail is a dead-zone decay with time constant Vd/qx, 5 min in
  the expected case). I bounded it by the three cases.
- The 1000 ppm time (5 to 8 min) is not very sensitive to the dead zone; the 100 ppm time is (9 to 73 min).
- Published analogues I recall (unverified): commercial LPBF chambers with a few-tens-of-liters volume report purge to
  about 0.1 % O2 in a few minutes and to a few hundred ppm in tens of minutes with continued flow, consistent with the
  expected row. Powder beds and any open powder hopper release interstitial and adsorbed gas for hours and are not in
  the model; if the powder is in the box at purge time, add to the high case.

**Threshold that would change the decision.** If the schedule treats purge as "5 to 10 min", the 100 ppm start is wrong
by a factor of 2 to 7. Set the schedule to the analyzer reading with a 30 min cap at 20 L/min, not a fixed time. If the
analyzer shows 1000 ppm within 10 min and then stalls above 100 ppm for over 30 min, the dead zone or a leak is the
cause (see Q2).

## Q2 O2 floor after purge

The floor is the sum of independent sources, each expressed as O2 inflow over argon flow (ppm).

1. **Cylinder O2.** UHP (5.0) argon is specified at 2 ppm O2 or less by the common suppliers (unverified; use the
   cylinder's certificate of analysis). I used 0.5 / 1 / 2 ppm. This is a hard lower bound at every flow rate.
2. **Back-diffusion through the open vent and exhaust line.** Net inward O2 flux against an outward flow u over a path
   L is u C/(exp(uL/D) - 1) (stagnant-film/Peclet result, Bird, Stewart & Lightfoot, *Transport Phenomena*, ch. 17-18).
   With a 12.7 to 25 mm vent and 10 to 50 mm of valve body, Pe is 30 at 2 L/min in the worst geometry, giving
   below 1e-7 ppm; at 20 L/min or more it is zero. Back-diffusion through the vent and the exhaust line is not a
   contributor while flow is outward. It becomes everything if the vent flow reverses (next item).
3. **Pressure sign.** This is the real exposure. The cross-flow exhausts to a building exhaust. If the draw through the
   collector and HEPA exceeds the argon feed, the box goes below ambient and air enters through the open vent and
   every gasket. Each 0.01 L/min of net air inflow is 1,040 ppm at 2 L/min, 420 ppm at 5 L/min and 24 ppm at 86 L/min.
   At low flow the exhaust path must be flow-matched, pressure-controlled or switched to a back-pressure valve.
4. **Gasket and fitting leaks at positive pressure.** Two bounds. (a) Equivalent air inflow of 0.01 / 0.1 / 1 mL/min
   (0.003 / 0.026 / 0.26 % of the box per hour) gives 1 / 10 / 105 ppm at 2 L/min, 0.4 / 4 / 42 at 5, 0.02 / 0.24 / 2.4
   at 86. (b) A slot model (laminar leak flow out, diffusion in, Pe-suppressed) over gaps of 5 to 50 um, 8 mm seal width,
   3.15 m of perimeter and 20 to 500 Pa overpressure gives anywhere from 0 to 540 ppm at 2 L/min. The range is wide
   because overpressure turns leaks into outflow. A gasketed NEMA 4X box is rated for water, not gas tightness, so I
   could not pin this down from a datasheet. It must be measured (pressure-decay test, or O2 rate-of-rise with
   flow stopped). The 0.1 mL/min expected value is a judgment that a freshly compressed gasket with a
   door latch holds about 0.03 %/h; a worn or twisted one will not.
5. **Elastomer permeation.** Steady state Q = P A dp / l, with P in Barrer (1e-10 cm3(STP) cm cm-2 s-1 cmHg-1), pO2 =
   18 kPa (135 cmHg), gasket path 6 to 12 mm, height 2 to 4 mm, perimeter 3.15 m (door, lid, Ø100 window). Permeabilities
   from Massey, *Permeability Properties of Plastics and Elastomers*, 2nd ed. (2003), and Polymer Handbook tables
   (unverified numbers): FKM about 5, EPDM about 25, silicone about 600 Barrer. Result at 2 / 5 / 86 L/min: FKM 0.3 / 0.1 /
   0.01 ppm, EPDM 1.4 / 0.6 / 0.03, silicone 34 / 14 / 0.8 (range 15 to 60 at 2 L/min). The gasket material
   is not given, so I bracket: low FKM, expected EPDM, high silicone.
   Also: a gasket saturated with air holds about 2.5 cm3(STP) of O2 (EPDM) to 30 (silicone), which is 130 to 1,500 ppm
   of the box volume if released at once. It bleeds out over hours (time lag l^2/6D = 1.5 to 3 h, D 1e-5 to 2e-5 cm2/s,
   assumed), so it slows the approach to the floor during the first hours at 2 L/min. At 20 to 86 L/min it is diluted.
6. **Supply line.** The design gives no tubing. A 3 m, 6 x 1 mm polymer tube adds 4 to 18 ppm at 2 L/min (PTFE, LDPE,
   polyurethane); stainless adds none. Use stainless or copper for the argon line.

**Totals (low / expected / high):** 2 L/min 1.7 / 16 / 185 ppm; 5 L/min 1.0 / 7 / 75 ppm; 86 L/min 0.5 / 1.4 / 6 ppm.
Pressure sign (item 3) is excluded from the totals; it is a control fault, not a floor.

**Threshold that changes the decision.** If the expected floor at 2 L/min (16 ppm) holds, a 100 ppm abort limit has margin
and the dwell flow can be 2 L/min. If the high case holds (185 ppm: silicone gasket plus leaks), 2 L/min does not hold
100 ppm and 5 L/min only gives 75. Measure with a 30 min hold at 2 L/min before the first build; if the reading settles
above 50 ppm, raise the dwell flow to 5 to 10 L/min or fix the seal, because the floor falls as 1/Q.

## Q3 What O2 level does LPBF need?

- **Commercial machines (from recall, unverified; check each datasheet):** EOS M290 and similar mainstream
  machines start jobs at around 0.1 % (1,000 ppm) or lower and typically report 0.05 to 0.1 % during the build; some
  newer systems and reactive-alloy options quote 100 to 500 ppm. I could not confirm numbers from the vendors' pages.
  Treat "about 1,000 ppm to start, hundreds of ppm running" as the commercial norm, not a verified figure.
- **Literature (recalled, unverified in this run):**
  - Ferrar, Mullen, Jones, Stamp, Sutcliffe, J. Mater. Process. Technol. 212:355 (2012), doi:10.1016/j.jmatprotec.2011.09.020:
    gas-flow and chamber conditions change density and spatter.
  - Simonelli et al., Metall. Mater. Trans. A 46:3842 (2015), doi:10.1007/s11661-015-2882-8: spatter in 316L, AlSi10Mg and
    Ti-6Al-4V carries thick oxide, and oxidation reactions are stronger for the reactive alloys, with Al worst.
  - Weingarten et al., J. Mater. Process. Technol. 221:112 (2015), doi:10.1016/j.jmatprotec.2015.02.013: hydrogen porosity in
    AlSi10Mg is mainly from powder moisture, so atmosphere O2 is not the only lever; dry the powder.
  - Reijonen et al., Addit. Manuf. 32:101030 (2020), doi:10.1016/j.addma.2019.101030: shielding-gas flow and composition effects on porosity.
  - Pauzon et al., Mater. Des. 179:107873 (2019), doi:10.1016/j.matdes.2019.107873: Ar vs N2 for 316L.
  - Aboulkhair et al., Addit. Manuf. 1-4:77 (2014), doi:10.1016/j.addma.2014.08.001: AlSi10Mg porosity.
  I did not find in memory a clean study that varies O2 at exactly 100 / 1000 / 5000 ppm for AlSi10Mg and reports porosity.
  I will not invent numbers for it. The consistent qualitative picture: 316L tolerates several hundred to a few
  thousand ppm with small changes in oxide inclusions and spatter; AlSi10Mg is far less tolerant, with more oxide
  films, spatter and lack-of-fusion at higher O2.
- **A mass-balance bound from first principles.** Cross-flow at 86 L/min carries O2 past the melt. At 1,000 ppm that is
  0.096 g/min, 11 to 22 % of the metal mass melted per minute at 10 to 20 cm3/h build rate (my assumption for a small
  machine). If 1 % of it is captured, the part gains 0.1 to 0.2 wt% O, as much as the powder itself carries. At 100 ppm
  it is 0.01 to 0.02 wt%. At 5,000 ppm it is 0.5 to 1 wt%, which is an oxide-dominated build. The capture fraction is
  unknown (spatter and condensate take much of it), but the comparison explains why Al needs the lower number.
- **Cost of the lower target is small.** Taking the perfectly mixed purge from 1,000 to 100 ppm costs 54 L and 2.7 min; in
  the practical model it costs 5 to 60 min depending on dead zones. The real cost is that holding 100 ppm needs the
  floor in Q2 to be below it.

**Recommendation.** Start and run targets of 100 to 200 ppm for AlSi10Mg and 316L alike, with these gates: do not start
the laser above 500 ppm; warn above 1,000 ppm; abort above 2,000 ppm held 60 s for AlSi10Mg, above 5,000 ppm for 316L
(where oxidation is less critical). Using 1,000 ppm only as the first-print start gate is defensible for 316L; for
AlSi10Mg use 500 ppm or lower. These are my judgments from the physics and the recalled literature, not from a
validated standard. The exact gate values should come from the first few test coupons (density and oxide on cross sections).

**Threshold that changes the decision.** If the measured floor at 86 L/min is above 100 ppm, the 100 ppm target is not
attainable and the gate moves to 500 ppm. If an AlSi10Mg coupon at 500 ppm shows density within 0.2 % of the 100 ppm
coupon, the 500 ppm start gate is fine.

## Q4 Argon per build and cylinders

- **Cylinder contents.** A size-300 argon cylinder is rated about 300 ft3 (8.5 m3 std) at 70 F, 1 atm; some suppliers
  list 291 ft3 (8.24 m3), at 2,200 to 2,640 psig (unverified; read the tag and the supplier's table). I used usable
  gas of 95 / 90 / 85 % of 8.5 / 8.5 / 8.2 m3 (low / expected / high), because the regulator and the 100 to 200 psi
  residue make the last 5 to 15 % unusable: 8,075 / 7,650 / 6,970 std L.
- **Run gas:** time at the full 86 L/min plus the rest of the build at 2 to 5 L/min. Add the purge (190 / 430 / 2,900 L,
  the last being two purges at the high practical case) and cooldown (0 / 105 / 1,200 L).
- **Results:** 10,750 / 28,100 / 50,200 L box, which is 9,060 / 23,700 / 42,300 std L, which is 1.1 / 3.1 / 6.1 cylinders.
  The cross-flow is 96 % of the use in both the low and expected cases.
- **One cylinder lasts about 96 to 111 min at full cross-flow** (8,075 usable std L over 72.5 std L/min). A build with
  only 2 h of full flow ends the first cylinder before the build ends.
- **If "86 L/min" is std rather than box flow**, the box flow is 102 L/min and every number above grows by 19 %.
- **If the loop recirculated** (not the stated design), make-up would be 3 L/min and a 7.5 h build would use 1,140 std L
  (0.15 cylinder). Check this: it is the cheapest lever. A recirculating loop with a filter and an oxygen trap cuts argon
  by about 20 times.
- **Analyzer sample draw** (assume 0.5 to 1 L/min, vented outside, unverified for the Series 3000) adds 225 to 450 L
  over 7.5 h and is not in the totals above.

**Is a second cylinder on line needed?** Yes. Every case needs more than one cylinder, and a one-cylinder run ends in the
middle of a build at 96 to 111 min of full flow. Install a two-cylinder changeover manifold (or a dual-bank with a
low-pressure alarm at the first cylinder) before the first build longer than 2 h. At 3 cylinders per build, plan a
3 to 4 cylinder delivery per build, or at least a 6-pack rack; the changeover must not let air in or interrupt flow. The
decision to buy is not sensitive to the assumptions: the low case already needs it. EHS approval is needed whichever
way it goes, since asphyxiation risk scales with stored argon, so ask for approval of a two-cylinder arrangement
(and the room's O2 monitor) rather than a single one.

**Threshold that changes the decision.** The second cylinder is unnecessary only if the exhaust loop is recirculated
(make-up 3 L/min, 0.15 cylinder per build), or builds are cut to under about 100 min of full flow. Neither is in the
design as stated.
