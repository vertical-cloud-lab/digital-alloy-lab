# Design check, tube furnace v0.2 (2026-11-21)

All numbers from furnace_params_v0.2.yaml.

| Check | Criterion | Result | Status |
|---|---|---|---|
| Heater resistance, hot | (for power) | 25 m of 1.0 mm Kanthal A1 = 46.2 ohm cold, x1.04 at 1100 C = 48 ohm | - |
| Heater power at 230 V | >= 1.25 x heat loss at 1100 C | 230^2 / 48 = 1.10 kW vs loss 640 W (margin 72 %) | PASS |
| Element surface load | <= 2.5 W/cm2 (wire in a grooved former, Kanthal handbook) | 1100 W / (pi x 0.1 cm x 2500 cm) = 1.4 W/cm2 | PASS |
| Wire current | <= SSR and fuse rating | 4.8 A | PASS |
| Outer skin temperature | <= 60 C (touch) | 48 C (double wall, fan on) | PASS |
| O-ring temperature | <= 200 C (Viton) | 95 C with water-cooled collars | PASS |
| Tube thermal shock | ramp <= datasheet limit for the tube OD | 15 C/min vs 15 C/min (OD <= 50 mm) | PASS |
| Over-temperature protection | alarm present | controller high alarm at 1150 C | PASS |
| Argon purge | >= 5 tube volumes before heating | 0.83 L tube, 0.5 L/min: 9 min for 5 volumes | PASS |

Heat loss: 1D radial conduction through the fiber board (k at mean temperature) plus convection and radiation from the
inner shell into the ventilated gap, plus end losses estimated as 30 % of radial.
