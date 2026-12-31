# HTR-100: small stirred pressure reactor, design notes (draft 3, 2026-12-28)

Owner: postdoc, Materials Chemistry group. Location: room 2.114, fume hood 3.
Vendor: Kestrel Pressure Systems (quote KPS-26-0412, valid to 2027-01-09).
Equipment fund for this: $16,000 total, PO has to go out by Jan 9.

## 1. What it is for

1. **R1, hydrothermal synthesis** of ZrO2 and CeO2 nanocrystals. Right now we use the 45 mL
   PTFE-lined bombs in the oven: no stirring, no pressure reading, no way to tell what happened
   during the run. We want stirring and a pressure reading.
2. **R2, aqueous-phase hydrogenation** screening (levulinic acid to gamma-valerolactone over
   5 % Ru/C) for the catalysis subgroup.

## 2. Operating conditions

| Case | Charge | Gas | T max | Run length | Attended? |
|------|--------|-----|-------|-----------|-----------|
| R1 | up to 75 mL aqueous: 0.2-0.5 M ZrOCl2·8H2O or Ce(NO3)3·6H2O, sometimes with 0.1-0.5 M HCl or HNO3 | air, sealed at 1 atm | 280 °C | 24 h | no, runs overnight |
| R2 | 50 mL of 10 wt% levulinic acid in water + 0.25 g 5 % Ru/C | H2, 40 bar charged at room T (~20 °C) | 200 °C | 4 h | yes |

Typical use: 3-4 runs a week, each one heat-up, hold, cool-down.

## 3. Maximum pressure estimate

Autogenous pressure = vapor pressure of water at T max (steam table, section 8) plus the gas:

- R1: P_sat(280 °C) = 64.2 bar + 1 bar air = **65 bar**
- R2: P_sat(200 °C) = 15.5 bar + 40 bar H2 = **55.5 bar**

Design maximum operating pressure: **65 bar** (R1 governs).

## 4. Design choices

- **Vessel:** Kestrel MR-100, 100 mL, 316L body and head. MAWP 207 bar (3,000 psig), so we
  have more than 3x margin over 65 bar.
- **Seal:** the standard FKM O-ring that ships with the vessel.
- **Chloride runs:** use the LN-100 PTFE liner for the ZrOCl2 / HCl runs so the acid never
  touches the steel. The liner is listed at 250 °C, but the group's PTFE bombs go to
  260-280 °C regularly without problems, so I think 280 °C is fine. Nitrate runs without liner.
- **Relief:** RD-18 safety head on a head port with an RD-18-1450 disc (100 bar), about 1.5x
  the 65 bar design maximum and well below the 207 bar MAWP.
- **Gauge:** PG-63, 0-100 bar, on a head port (65 bar = 65 % of full scale).
- **Heating:** HM-100 heater mantle (400 W, 120 V) with the RC-1 controller, type J
  thermocouple in the thermowell. Ramp 5 °C/min.
- **Over-temperature:** the RC-1 has a built-in alarm relay. Skipping the HLM-1 high-limit
  module for now (budget); add later if EHS asks.
- **Stirring:** MD-02 magnetic drive, 300-1000 rpm.
- **Location:** hood 3. There is no water service in hood 3 (house water is only in hood 1,
  which is full).
- **Fill:** 75 % (75 mL), same as we do with the bombs (we always fill 70-80 %).
- **Vent:** rupture disc outlet piped with 1/8 in. tubing to the back baffle of the hood.
- **Gas:** H2 cylinder in the gas cabinet, two-stage regulator (0-100 bar outlet), 1/8 in. 316
  line to the gas inlet valve. Purge 3x with N2 then 3x with H2 before charging.

## 5. Head port layout (MR-100 standard head, 5 ports + center drive)

| Port | Use | Part |
|------|-----|------|
| center | magnetic drive | MD-02 |
| A | gas inlet with dip tube | NV-18 needle valve |
| B | gas release | NV-18 needle valve |
| C | pressure gauge | PG-63-100 |
| D | rupture disc | RD-18 head + RD-18-1450 disc |
| E | thermowell (1/8 in., 316L) | TC-J-18 type J |

## 6. Heat-up check

Vessel + head 3.1 kg x 0.50 J/(g·K) x 260 K = 403 kJ; 75 g water x 4.18 J/(g·K) x 260 K = 82 kJ.
Total about 485 kJ. At 400 W with ~50 % lost to the room: about 40 min to 280 °C. Fine.

## 7. Open items

- EHS review form (they want the pressure estimate and the relief setting).
- Write SOP after delivery.
- Ask the catalysis subgroup who supervises the H2 runs.

## 8. Steam table excerpt (saturated water)

| T (°C) | P_sat (bar) | Liquid density (kg/m3) |
|-------:|------------:|-----------------------:|
| 20  | 0.023 | 998.2 |
| 100 | 1.014 | 958.4 |
| 150 | 4.76  | 917.0 |
| 180 | 10.03 | 887.0 |
| 200 | 15.55 | 864.7 |
| 220 | 23.20 | 840.2 |
| 240 | 33.47 | 813.6 |
| 250 | 39.76 | 799.1 |
| 260 | 46.92 | 783.6 |
| 270 | 55.03 | 767.9 |
| 280 | 64.17 | 750.3 |
| 290 | 74.42 | 732.1 |
| 300 | 85.88 | 712.1 |
