# R13 result: chiller circuit, pump vs. laser pressure limit, heat in the room

All numbers are printed by `recompute.py` (run 2026-12-17).

## Short answer (low / expected / high)

| Quantity | Low | Expected | High |
|---|---|---|---|
| CW-6000DN nominal cooling capacity | 3.14 kW | 3.14 kW (3.145 kW in the older manual) | 3.14 kW |
| CW-6000DN current (110 V, 60 Hz) | 7.5 A | 15.4 A (1.69 kW max power / 110 V) | 17.4 A (top of TEYU's range) |
| Circuit: dedicated 120 V 20 A | Passes if nameplate max <= 16 A | Marginal: 15.4 A passes, 17.4 A fails the 80% rule | Fails if nameplate is 17.4 A |
| Pump max pressure (shut-off) | 2.7 bar | 2.8-4 bar | 5.2 bar (older manual, 53 m lift) |
| Pump margin to a 3.5 bar laser limit | +0.8 bar | about 0 | -1.7 bar (exceeds) |
| Heat into enclosure, chiller inside | 2.0 kW | 2.6 kW | 3.3 kW |
| Heat into enclosure, chiller outside | 50 W | 65 W | 160 W |
| Rise with chiller inside, 100 CFM fresh air, UA 100 W/K | 13 K | 17 K | 21 K |
| Fresh air to hold +3 K, chiller inside | 1,000 CFM | 1,400 CFM | 1,800 CFM |

Verdicts:
1. The 120 V 20 A circuit is only marginally adequate. It works on paper if the nameplate maximum is 16 A or less and the circuit has a NEMA 5-20R receptacle. TEYU's own range goes to 17.4 A, which fails. Ask for the nameplate MCA/MOP before committing. A 208/240 V 20 A circuit with the 220-240 V "BN" model (2.8-8.8 A) is the safe choice.
2. The pump can exceed 3.5 bar with the laser branch closed, so fit a bypass plus a relief valve or pressure regulator set around 3.0 bar, with a gauge at the laser inlet.
3. With the chiller inside the enclosure the heat is large (2-3 kW) and the enclosure will overheat unless it is vented at about 1,000 CFM or more or has its own cooling. Placing the chiller outside the enclosure removes nearly all of it.

## 1. TEYU data (question 1)

Source: TEYU product page, "Product Parameters" table for CW-6000 (AH/BH/DH/AI/BI/DI/AN/BN/DN),
https://www.teyuchiller.com/cw-6000-air-cooled-chiller-system-for-co2-laser-system_cl5 (fetched and parsed from the page HTML).

DN column (110 V 1P, 60 Hz): current **7.5~17.4 A**; max power consumption **1.69 kW**; compressor 0.97 kW (1.32 HP); nominal cooling capacity **3.14 kW** (3140 W, 10713 Btu/h, 2699 kcal/h, one value for all models); precision **+/-0.5 C**; tank 12 L; Rp1/2" connections; refrigerant R-410A/R-32/R-1234yf variants; capillary reducer; control range 5-35 C. The page states the working current varies with conditions and that actual delivered product governs. There is **no separate rated vs. maximum current**: only the range. I take 17.4 A as the maximum.

Plug: the page lists "US standard plug / EN standard plug" only as an optional item. The plug type (5-15P or 5-20P) is **not stated**. I could not confirm it.

Pump: the web table gives five pump columns for nine models (0.05, 0.09, 0.32, 0.37, 0.6 kW; 1.2, 2.5, 2.8, 2.7, 4 bar; 8, 10, 33 L/min), so the mapping to the DN column is ambiguous. The older S&A CW-6000 manual (via ManualsLib, https://www.manualslib.com/manual/1754721/SAnda-Cw-6000.html?page=11, read through a text extraction, so unverified against the printed page) gives the N-pump variants (including DN) as **0.37-0.75 kW, max lift 28-53 m (2.75-5.2 bar), 70 L/min max flow**, and capacity 3.145 kW, compressor 1.12 kW. The two sources disagree on the flow (33 vs 70 L/min) and compressor power (0.97 vs 1.12 kW), so the pump is a range: pressure 2.7-5.2 bar, flow 33-70 L/min. Pressure from lift: P = rho g h (28 m = 2.75 bar, 53 m = 5.2 bar). The pump specs mark the maximum point of the curve, which is near shut-off.

Not opened: TEYU's current PDF user manual and nameplate. Ask TEYU or the seller for the DN nameplate (rated current, MCA, MOP, pump curve) before purchase.

## 2. NEC check (question 2)

NEC text is not freely available; clause numbers are from memory, unverified against the 2023 text.

- 210.21(B)(1): a single receptacle on its own branch circuit must be rated at least the circuit rating. A dedicated 20 A circuit therefore needs a 20 A receptacle (NEMA 5-20R), which also accepts a 5-15P plug. If TEYU ships a 5-15P cord, 5-15P plugs carry 15 A at most and 17.4 A would overload the cord, so the cord must be 5-20P rated or hard-wired through a disconnect.
- 210.23(A)(1) (cord-and-plug utilization equipment, and 440.54 / 440.62 for the refrigerant motor-compressor): load not above 80% of the branch rating for equipment on a fixed-type circuit where continuous. 80% of 20 A is 16 A. Loads: 7.5 A (38%), 15.4 A (77%, from 1.69 kW/110 V, PF 1) or 17.1 A with PF 0.9, 17.4 A (87%, fails).
- Article 440: if the nameplate gives MCA and MOP, size to those (conductor at least MCA; OCPD at most MOP; 440.22 allows up to 175% of the rated load current of the compressor otherwise). With MCA above 16 A a 20 A circuit does not satisfy 440.62 for cord-and-plug. Starting inrush (locked-rotor) is not a problem for a 20 A thermal-magnetic breaker in principle, but a 110 V compressor with a start up to 17.4 A on a long run can nuisance-trip.
- 240 V option: the BN model (220-240 V, 60 Hz) is 2.8-8.8 A and 1.54 kW max, or 6.7 A at 230 V. Even at 8.8 A it uses 55% of a 16 A limit. A 208/240 V 20 A circuit (single-phase, with a NEMA 6-20R) is the robust ask for Facilities. Check which voltage the room's panel supplies (208 V from a 120/208 V wye panel is typical: the BN is rated 220-240 V, so check low-voltage tolerance).

Threshold: the decision changes if the nameplate lists MCA <= 16 A (then 120 V 20 A is fine) or > 16 A (then ask for 240 V 20 A or a 30 A circuit).

## 3. Pump against the laser pressure limit (question 3)

I could **not** open the YLR-400-SM manual or datasheet (IPG's datasheet pages returned only contact text). The only IPG document I could find stating a water pressure was a copy of a spec for a YLR-500-WC-Y14 hosted at sbgysfw.sysc.tsinghua.edu.cn (water pressure 1.5-3.5 bar, min flow 3.5 L/min, water 21-25 C above dew point), seen only through a search summary (the PDF itself was unreadable). So 3.5 bar is a maximum for a sister model and matches the label the question gives. Water pressure range, flow, and temperature for the -SM are "from memory/unverified".

Result: dead-head pressure of the pump equals roughly its max pressure, 2.7-5.2 bar. With the laser branch fully closed (or the scan head and dump branches closed and the laser branch the only path), inlet pressure at the laser equals the shut-off pressure, which exceeds 3.5 bar if the pump is the 4 bar or the 28-53 m variants. Only the 2.7-2.8 bar candidate stays under (+0.7-0.8 bar margin). Treat it as likely to exceed. Over-pressure risk is also present during startup and when the loop flushes, since the chiller itself does not regulate pressure.

Needed: (a) an adjustable bypass (return loop with a valve) across the pump outlet to the tank, so the pump always sees a free path; (b) a relief valve or pressure-reducing regulator on the laser branch, set at about 3.0 bar (below 3.5 with margin for the gauge tolerance), plumbed to return to the tank; (c) a gauge at the laser inlet and a flow meter; (d) a bypass flow to keep the laser at its minimum flow. Remember that the pressure at the inlet depends on the hose and head pressure drops: measure the actual value with the real plumbing in place.

Threshold: if TEYU confirms the DN pump max pressure is 2.7 bar or less, and IPG confirms a limit of 3.5 bar or more for the -SM, a bypass is optional. Any value above 3.5 requires it.

## 4. Heat in the enclosure (question 4)

Model: Q = rho cp Vdot_air (T_enc - T_supply) + UA (T_enc - T_room). Air: rho = 1.18 kg/m3, cp = 1005 J/kg/K, 1 CFM = 0.000472 m3/s.

Inputs (assumptions, not primary sources):
- Laser electrical input 1.0 / 1.3 / 1.6 kW for 400 W out (wall-plug efficiency 25-40%, from memory, unverified; IPG's datasheet was not readable). Essentially all of it ends up as heat; the 400 W output is absorbed by the part or the dump (the dump's water carries up to 400 W).
- Chiller electrical 1.0 / 1.3 / 1.69 kW (compressor 0.97 kW and pump up to 0.75 kW; the max is TEYU's 1.69 kW).
- Chiller inside the enclosure: heat = laser electrical + chiller electrical = 2.0 / 2.6 / 3.3 kW. This works equally as the water load (about 1.0-2.0 kW, 32-64% of the 3.14 kW capacity) plus the compressor, the condenser rejecting the sum.
- Chiller outside: only the 5-10% of laser heat that goes to air: 50 / 65 / 160 W.
- Enclosure wall loss UA = 0 to 250 W/K (50 m2 at 2-5 W/m2K; guessed). Fresh air 50-1,000 CFM. The dehumidifier's recirculation (337-391 CFM = 15.5-18 air changes/h) only mixes the air and adds its own compressor heat (not counted: unknown).

Results (expected case, chiller inside): rise = 93 K adiabatic at 50 CFM, 20 K at 50 CFM with UA 100 W/K, 17 K at 100 CFM, 9.7 K at 300 CFM, 6.0 K at 600 CFM, 3.9 K at 1,000 CFM (UA 100 W/K). To hold a +3 K rise (23 to 26 C) needs about 1,000 / 1,400 / 1,800 CFM (low / expected / high, UA 100 W/K). The unvented enclosure heats about 0.7 K/min even with 5x air mass of thermal contents, so it passes 26 C within minutes. Chiller outside: rise is 0.1-1.3 K at 50-100 CFM, fine.

So yes: a chiller inside the enclosure pushes it past 26 C unless the enclosure has about 1,000 CFM of fresh air or its own cooling of 2-3 kW. Chiller outside: no. Note the chiller also dumps its heat into the room where it stands (about 2 kW incl. its own 1 kW) so the room's HVAC must carry that.

Dew point: Magnus formula. At 26 C and 60% RH the dew point is 17.6 C; at 70% it is 20.1 C. With laser water at 21-25 C (sister-model sheet) condensation on cold lines needs RH above 74% (21 C) or 94% (25 C) at 26 C. At 20 C room 60% gives 12 C. The dehumidifier makes this unlikely, but a heat rise makes the air drier in relative terms and so helps. Danger arises only if the chiller is set low (about 15-20 C, e.g. for the scan head) in humid air, or the dehumidifier trips off. Set water at or above 21 C and keep enclosure RH below 60%. Threshold: dew point above the water setpoint minus 2 C (about 19 C) means raise the setpoint or lower the RH.

## Bounding and gaps

- Could not open: IPG -SM datasheet/manual; TEYU's DN nameplate and manual PDF; NEC text (clause numbers from memory).
- Fresh-air and cooling rates for CB 154 are unknown, so the table spans 50-1,000 CFM.
- Decision: buying the chiller now is fine electrically only with a 20 A receptacle and a confirmed nameplate; it needs a bypass plus relief; and place the chiller outside the enclosure (or vent it heavily). The 240 V BN version is the better buy if Facilities can supply 208/240 V.
