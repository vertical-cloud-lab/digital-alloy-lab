# FT-1's recirculating loop: sizing (issue 426, step 2)

Written by `analysis/argon/loop.py`. Every number is a hand calculation or an estimate; nothing is measured.

## 1. The pressure round the loop

T3 at 110 L/min (PR 397's run point), one HEPA, clean, element by element:

| element | side | dp_Pa | basis |
|---|---|---|---|
| collector opening, entry | return | 2.5 | 125 x 6 mm, 2.44 m/s; K 0.5, an opening flush with a wall (Idelchik 3-1) |
| baffle | return | 174.9 | 25 holes Ø3, 0.24 open, 10.4 m/s in the holes; thin perforated plate, zeta 35 on the approach velocity (Idelchik 8-1; the 1.5 mm web lowers it a little) |
| rear manifold | return | 53.3 | 9.5 x 12 mm, 8.0 m/s at each port; a collecting header loses about one outlet velocity head (static drop ~2 q, half of it recovered) |
| end ports | return | 33.3 | Ø9.5, 12.9 m/s; contraction K 0.24 (Idelchik 3-7) |
| port-to-tube fittings | return | 39.8 | K 0.5 (estimate: a straight push-in or compression fitting) |
| branches, friction | return | 60.4 | 0.25 m of 10.9 mm bore, 9.8 m/s, Re 7,818, f 0.033 |
| branches, two bends | return | 63.7 | K 0.4 each (Crane TP-410: 90 deg bend, r/d 2) |
| tee | return | 85.0 | the branches open into the tee's bore (Borda, (1 - A1/A2)^2) and meet head-on: K ~1.0 on the main (Idelchik 7-4, Crane: through-branch 60 fT ~ 1.5 on a branch's own velocity); estimate |
| main in the box, friction | return | 16.4 | 0.15 m of 16.6 mm bore, 8.5 m/s, Re 10,266, f 0.031 |
| bulkhead and a bend | return | 53.3 | bulkhead union K 0.5 (estimate), bend K 0.4 (Crane) |
| outside to the HEPA, friction and two bends | return | 50.1 | 1.50 m of 25.4 mm bore, 3.6 m/s, Re 6,710, f 0.035; bends K 0.4 each; the step up from the main (Borda) |
| settling trap | return | 16.2 | a pot in the 1 in. line, 3.6 m/s: K 1.5 (Idelchik 4-1, 3-7) |
| HEPA housing ports | return | 75.7 | Ø19 connector bores, 6.5 m/s: in, contraction 0.5 + expansion into the housing 1.0; out, 0.5 + the expansion back to the tube (Idelchik 3-7, 4-1) |
| HEPA element, clean | return | 198.2 | media 300-800 cm2 at 2.3-6.1 cm/s, H13 media 250 Pa at 5.3 cm/s: 108-288 Pa (estimate, not published: measure it) |
| tee to the vent | vent point | 0.0 | the vent's check valve to the hood sets the pressure here |
| cooler | cooler | 39.3 | 1.5 m of 1 in. bore tube (Ø25.4), 3.6 m/s, Re 6,710, 4 bends K 0.4 (Crane) |
| blower | blower | 3219.5 | (the rise: the sum of the rest) |
| check valve after the blower | supply | 282.7 | 2 mbar cracking + Cv 10 at 93 std L/min (Swagelok MS-06-84) |
| supply line to the nozzle | supply | 264.7 | 1.5 m of 3/4 in. tube, 8.5 m/s, Re 10,266; 3 bends, a bulkhead union (K 0.5, estimate) |
| nozzle (feed, plenum, face, exit) | supply | 1710.0 | PR 397 options.csv supply_pressure_kPa (laser-cut stack, perforated face + cloth + 1.5 kPa feed and plenum) |

Every case (the vent's tee at +2 mbar with a low-crack check valve, or +7 with FT-1T3's CB75; 'box_ok': the box at or under 18 mbar, 2 under the relief; 'inlet_above_room': the blower's inlet over the room's pressure, so its seals leak argon out instead of drawing air in):

| bed | q_Lpm | hepas | hepa | vent_mbar | blower_rise_kPa | fluid_W | electrical_W | return_mbar | box_mbar | blower_in_mbar | blower_out_mbar | box_ok | inlet_above_room |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T3 | 100.0 | 1 | clean | 2.0 | 2.98 | 5.0 | 12-33 | 7.81 | 9.81 | 1.67 | 31.52 | True | True |
| T3 | 100.0 | 1 | clean | 5.0 | 2.98 | 5.0 | 12-33 | 7.81 | 12.81 | 4.67 | 34.52 | True | True |
| T3 | 100.0 | 1 | clean | 7.0 | 2.98 | 5.0 | 12-33 | 7.81 | 14.81 | 6.67 | 36.52 | True | True |
| T3 | 100.0 | 1 | loaded | 2.0 | 3.17 | 5.3 | 13-35 | 9.61 | 11.61 | 1.67 | 33.32 | True | True |
| T3 | 100.0 | 1 | loaded | 5.0 | 3.17 | 5.3 | 13-35 | 9.61 | 14.61 | 4.67 | 36.32 | True | True |
| T3 | 100.0 | 1 | loaded | 7.0 | 3.17 | 5.3 | 13-35 | 9.61 | 16.61 | 6.67 | 38.32 | True | True |
| T3 | 100.0 | 2 | clean | 2.0 | 2.85 | 4.7 | 12-32 | 6.44 | 8.44 | 1.67 | 30.15 | True | True |
| T3 | 100.0 | 2 | clean | 5.0 | 2.85 | 4.7 | 12-32 | 6.44 | 11.44 | 4.67 | 33.15 | True | True |
| T3 | 100.0 | 2 | clean | 7.0 | 2.85 | 4.7 | 12-32 | 6.44 | 13.44 | 6.67 | 35.15 | True | True |
| T3 | 100.0 | 2 | loaded | 2.0 | 2.94 | 4.9 | 12-33 | 7.34 | 9.34 | 1.67 | 31.05 | True | True |
| T3 | 100.0 | 2 | loaded | 5.0 | 2.94 | 4.9 | 12-33 | 7.34 | 12.34 | 4.67 | 34.05 | True | True |
| T3 | 100.0 | 2 | loaded | 7.0 | 2.94 | 4.9 | 12-33 | 7.34 | 14.34 | 6.67 | 36.05 | True | True |
| T3 | 110.0 | 1 | clean | 2.0 | 3.22 | 5.9 | 15-39 | 9.23 | 11.23 | 1.61 | 33.8 | True | True |
| T3 | 110.0 | 1 | clean | 5.0 | 3.22 | 5.9 | 15-39 | 9.23 | 14.23 | 4.61 | 36.8 | True | True |
| T3 | 110.0 | 1 | clean | 7.0 | 3.22 | 5.9 | 15-39 | 9.23 | 16.23 | 6.61 | 38.8 | True | True |
| T3 | 110.0 | 1 | loaded | 2.0 | 3.42 | 6.3 | 16-42 | 11.21 | 13.21 | 1.61 | 35.78 | True | True |
| T3 | 110.0 | 1 | loaded | 5.0 | 3.42 | 6.3 | 16-42 | 11.21 | 16.21 | 4.61 | 38.78 | True | True |
| T3 | 110.0 | 1 | loaded | 7.0 | 3.42 | 6.3 | 16-42 | 11.21 | 18.21 | 6.61 | 40.78 | False | True |
| T3 | 110.0 | 2 | clean | 2.0 | 3.06 | 5.6 | 14-37 | 7.67 | 9.67 | 1.61 | 32.24 | True | True |
| T3 | 110.0 | 2 | clean | 5.0 | 3.06 | 5.6 | 14-37 | 7.67 | 12.67 | 4.61 | 35.24 | True | True |
| T3 | 110.0 | 2 | clean | 7.0 | 3.06 | 5.6 | 14-37 | 7.67 | 14.67 | 6.61 | 37.24 | True | True |
| T3 | 110.0 | 2 | loaded | 2.0 | 3.16 | 5.8 | 14-39 | 8.66 | 10.66 | 1.61 | 33.23 | True | True |
| T3 | 110.0 | 2 | loaded | 5.0 | 3.16 | 5.8 | 14-39 | 8.66 | 13.66 | 4.61 | 36.23 | True | True |
| T3 | 110.0 | 2 | loaded | 7.0 | 3.16 | 5.8 | 14-39 | 8.66 | 15.66 | 6.61 | 38.23 | True | True |
| T3 | 120.0 | 1 | clean | 2.0 | 3.77 | 7.5 | 19-50 | 10.76 | 12.76 | 1.54 | 39.2 | True | True |
| T3 | 120.0 | 1 | clean | 5.0 | 3.77 | 7.5 | 19-50 | 10.76 | 15.76 | 4.54 | 42.2 | True | True |
| T3 | 120.0 | 1 | clean | 7.0 | 3.77 | 7.5 | 19-50 | 10.76 | 17.76 | 6.54 | 44.2 | True | True |
| T3 | 120.0 | 1 | loaded | 2.0 | 3.98 | 8.0 | 20-53 | 12.92 | 14.92 | 1.54 | 41.36 | True | True |
| T3 | 120.0 | 1 | loaded | 5.0 | 3.98 | 8.0 | 20-53 | 12.92 | 17.92 | 4.54 | 44.36 | True | True |
| T3 | 120.0 | 1 | loaded | 7.0 | 3.98 | 8.0 | 20-53 | 12.92 | 19.92 | 6.54 | 46.36 | False | True |
| T3 | 120.0 | 2 | clean | 2.0 | 3.59 | 7.2 | 18-48 | 9.0 | 11.0 | 1.54 | 37.44 | True | True |
| T3 | 120.0 | 2 | clean | 5.0 | 3.59 | 7.2 | 18-48 | 9.0 | 14.0 | 4.54 | 40.44 | True | True |
| T3 | 120.0 | 2 | clean | 7.0 | 3.59 | 7.2 | 18-48 | 9.0 | 16.0 | 6.54 | 42.44 | True | True |
| T3 | 120.0 | 2 | loaded | 2.0 | 3.7 | 7.4 | 18-49 | 10.08 | 12.08 | 1.54 | 38.52 | True | True |
| T3 | 120.0 | 2 | loaded | 5.0 | 3.7 | 7.4 | 18-49 | 10.08 | 15.08 | 4.54 | 41.52 | True | True |
| T3 | 120.0 | 2 | loaded | 7.0 | 3.7 | 7.4 | 18-49 | 10.08 | 17.08 | 6.54 | 43.52 | True | True |
| D40 | 43.0 | 1 | clean | 2.0 | 2.14 | 1.5 | 4-10 | 1.93 | 3.93 | 1.93 | 23.34 | True | True |
| D40 | 43.0 | 1 | clean | 5.0 | 2.14 | 1.5 | 4-10 | 1.93 | 6.93 | 4.93 | 26.34 | True | True |
| D40 | 43.0 | 1 | clean | 7.0 | 2.14 | 1.5 | 4-10 | 1.93 | 8.93 | 6.93 | 28.34 | True | True |
| D40 | 43.0 | 1 | loaded | 2.0 | 2.22 | 1.6 | 4-11 | 2.71 | 4.71 | 1.93 | 24.12 | True | True |
| D40 | 43.0 | 1 | loaded | 5.0 | 2.22 | 1.6 | 4-11 | 2.71 | 7.71 | 4.93 | 27.12 | True | True |
| D40 | 43.0 | 1 | loaded | 7.0 | 2.22 | 1.6 | 4-11 | 2.71 | 9.71 | 6.93 | 29.12 | True | True |
| D40 | 43.0 | 2 | clean | 2.0 | 2.09 | 1.5 | 4-10 | 1.46 | 3.46 | 1.93 | 22.87 | True | True |
| D40 | 43.0 | 2 | clean | 5.0 | 2.09 | 1.5 | 4-10 | 1.46 | 6.46 | 4.93 | 25.87 | True | True |
| D40 | 43.0 | 2 | clean | 7.0 | 2.09 | 1.5 | 4-10 | 1.46 | 8.46 | 6.93 | 27.87 | True | True |
| D40 | 43.0 | 2 | loaded | 2.0 | 2.13 | 1.5 | 4-10 | 1.85 | 3.85 | 1.93 | 23.26 | True | True |
| D40 | 43.0 | 2 | loaded | 5.0 | 2.13 | 1.5 | 4-10 | 1.85 | 6.85 | 4.93 | 26.26 | True | True |
| D40 | 43.0 | 2 | loaded | 7.0 | 2.13 | 1.5 | 4-10 | 1.85 | 8.85 | 6.93 | 28.26 | True | True |
| D40 | 47.3 | 1 | clean | 2.0 | 2.22 | 1.7 | 4-12 | 2.25 | 4.25 | 1.92 | 24.07 | True | True |
| D40 | 47.3 | 1 | clean | 5.0 | 2.22 | 1.7 | 4-12 | 2.25 | 7.25 | 4.92 | 27.07 | True | True |
| D40 | 47.3 | 1 | clean | 7.0 | 2.22 | 1.7 | 4-12 | 2.25 | 9.25 | 6.92 | 29.07 | True | True |
| D40 | 47.3 | 1 | loaded | 2.0 | 2.3 | 1.8 | 5-12 | 3.1 | 5.1 | 1.92 | 24.93 | True | True |
| D40 | 47.3 | 1 | loaded | 5.0 | 2.3 | 1.8 | 5-12 | 3.1 | 8.1 | 4.92 | 27.93 | True | True |
| D40 | 47.3 | 1 | loaded | 7.0 | 2.3 | 1.8 | 5-12 | 3.1 | 10.1 | 6.92 | 29.93 | True | True |
| D40 | 47.3 | 2 | clean | 2.0 | 2.16 | 1.7 | 4-11 | 1.72 | 3.72 | 1.92 | 23.54 | True | True |
| D40 | 47.3 | 2 | clean | 5.0 | 2.16 | 1.7 | 4-11 | 1.72 | 6.72 | 4.92 | 26.54 | True | True |
| D40 | 47.3 | 2 | clean | 7.0 | 2.16 | 1.7 | 4-11 | 1.72 | 8.72 | 6.92 | 28.54 | True | True |
| D40 | 47.3 | 2 | loaded | 2.0 | 2.21 | 1.7 | 4-12 | 2.14 | 4.14 | 1.92 | 23.97 | True | True |
| D40 | 47.3 | 2 | loaded | 5.0 | 2.21 | 1.7 | 4-12 | 2.14 | 7.14 | 4.92 | 26.97 | True | True |
| D40 | 47.3 | 2 | loaded | 7.0 | 2.21 | 1.7 | 4-12 | 2.14 | 9.14 | 6.92 | 28.97 | True | True |

**The design point:** the T3 at 110 L/min, 2 HEPA housings in parallel, the vent at +5 mbar. The box sits at +12.7 mbar with clean elements and +13.7 loaded (the relief opens below +20), the blower's inlet at +4.6 mbar, and the blower lifts 3.1-3.2 kPa: about 6 W into the gas. **The blower's spec:** 120 L/min of argon at 4.6 kPa (7.2 m3/h at 46 mbar; 25 % over the loaded HEPA's 3.7 kPa at 120 L/min), and 47.3 L/min at 2.3 kPa for the Ø40, by speed control or a bypass.

The blower's outlet (+30 to +45 mbar, about 0.5 psig) can also feed the trace O2 analyzer's sample (Alpha Omega asks 0.1-1.5 psig, which the box's +5-15 mbar can't give: control/io-list.csv G-05), with the sample's outlet returned to the blower's inlet, so the analyzer costs no argon and needs no sample pump (G8).

The T3 nozzle's present Ø7 feed (0.3 m in the box, two bends, the exit into its plenum) would add 5.3 kPa at 110 L/min (47.6 m/s): the loop's nozzle needs a 1/2 in. or larger feed, as PR 397's new stacks can take.

## 2. The gas's temperature, and the cooler

The bare 1 in. return line (2 m and the housings, 7 W/m2 K outside) cools the gas to the HEPA's outlet; then 1.5 m of 1 in. bore tube under a 120 mm fan (3 m/s over the coil) takes it to the blower:

| bed | q_Lpm | collector_C | m_g_s | t_hepa | t_blower_in | heat_line_W | heat_cooler_W | h_in | h_out | UA | mcp |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T3 | 110.0 | 63.0 | 2.56 | 35.8 | 29.2 | 36.2 | 8.7 | 14.3 | 30.6 | 1.25 | 1.33 |
| T3 | 110.0 | 97.0 | 2.56 | 45.4 | 33.0 | 68.7 | 16.5 | 14.3 | 30.6 | 1.25 | 1.33 |
| D40 | 47.3 | 63.0 | 1.1 | 27.0 | 25.6 | 20.6 | 0.8 | 7.3 | 30.6 | 0.73 | 0.57 |
| D40 | 47.3 | 97.0 | 1.1 | 28.8 | 26.1 | 39.0 | 1.6 | 7.3 | 30.6 | 0.73 | 0.57 |

## 3. The make-up that holds the O2

In a loop the O2 that leaks in stays until the vented make-up carries it out, so at steady state x = x_argon + O2 in / make-up (argon 5.0, 2 ppm O2). The box's sources are o2_budget.py's at +5 mbar (the loop holds the box at +9 to +16 mbar, which only lowers the gaps' back-diffusion); the loop's 12 FKM joints add 1.85e-05 mL/min by permeation. The blower's helium leak rate is read two ways: as if the spec's 1 bar were across it (an upper bound), and at the 10 mbar the loop can put across it (viscous flow scales with the pressure difference). An unsealed shaft is a slit (o2_budget.slit) at the blower's inlet pressure.

Make-up flow (L/min) for each O2 target:

| box | blower | blower_leak_basis | O2_in_mL_min | 10_ppm_Lpm | 20_ppm_Lpm | 50_ppm_Lpm | 100_ppm_Lpm | 500_ppm_Lpm |
|---|---|---|---|---|---|---|---|---|
| tight: sponge gasket and FKM permeation | none | - | 0.0138 | 1.73 | 0.768 | 0.288 | 0.141 | 0.0278 |
| tight: sponge gasket and FKM permeation | hermetic (canned, magnetic drive, or a blower sealed in a can) | at 1 bar (the spec's own test) | 0.0138 | 1.73 | 0.769 | 0.288 | 0.141 | 0.0278 |
| tight: sponge gasket and FKM permeation | hermetic (canned, magnetic drive, or a blower sealed in a can) | at 10 mbar across | 0.0138 | 1.73 | 0.768 | 0.288 | 0.141 | 0.0278 |
| tight: sponge gasket and FKM permeation | gas-tight side-channel (helium leak rate 1e-3 mbar L/s) | at 1 bar (the spec's own test) | 0.0262 | 3.28 | 1.46 | 0.546 | 0.268 | 0.0527 |
| tight: sponge gasket and FKM permeation | gas-tight side-channel (helium leak rate 1e-3 mbar L/s) | at 10 mbar across | 0.0139 | 1.74 | 0.775 | 0.291 | 0.142 | 0.028 |
| tight: sponge gasket and FKM permeation | 'sealed' (1e-1 mbar L/s) | at 1 bar (the spec's own test) | 1.25 | 157 | 69.7 | 26.1 | 12.8 | 2.52 |
| tight: sponge gasket and FKM permeation | 'sealed' (1e-1 mbar L/s) | at 10 mbar across | 0.0261 | 3.26 | 1.45 | 0.543 | 0.266 | 0.0523 |
| 1 µm gap along the whole seam, +5 mbar | none | - | 0.0523 | 6.54 | 2.9 | 1.09 | 0.533 | 0.105 |
| 1 µm gap along the whole seam, +5 mbar | hermetic (canned, magnetic drive, or a blower sealed in a can) | at 1 bar (the spec's own test) | 0.0523 | 6.54 | 2.91 | 1.09 | 0.534 | 0.105 |
| 1 µm gap along the whole seam, +5 mbar | hermetic (canned, magnetic drive, or a blower sealed in a can) | at 10 mbar across | 0.0523 | 6.54 | 2.9 | 1.09 | 0.533 | 0.105 |
| 1 µm gap along the whole seam, +5 mbar | gas-tight side-channel (helium leak rate 1e-3 mbar L/s) | at 1 bar (the spec's own test) | 0.0647 | 8.09 | 3.59 | 1.35 | 0.66 | 0.13 |
| 1 µm gap along the whole seam, +5 mbar | gas-tight side-channel (helium leak rate 1e-3 mbar L/s) | at 10 mbar across | 0.0524 | 6.55 | 2.91 | 1.09 | 0.535 | 0.105 |
| 1 µm gap along the whole seam, +5 mbar | 'sealed' (1e-1 mbar L/s) | at 1 bar (the spec's own test) | 1.29 | 162 | 71.8 | 26.9 | 13.2 | 2.6 |
| 1 µm gap along the whole seam, +5 mbar | 'sealed' (1e-1 mbar L/s) | at 10 mbar across | 0.0645 | 8.07 | 3.58 | 1.34 | 0.658 | 0.13 |
| 3 µm gap along the whole seam, +5 mbar (the worst size) | none | - | 0.0914 | 11.4 | 5.08 | 1.9 | 0.933 | 0.184 |
| 3 µm gap along the whole seam, +5 mbar (the worst size) | hermetic (canned, magnetic drive, or a blower sealed in a can) | at 1 bar (the spec's own test) | 0.0914 | 11.4 | 5.08 | 1.9 | 0.933 | 0.184 |
| 3 µm gap along the whole seam, +5 mbar (the worst size) | hermetic (canned, magnetic drive, or a blower sealed in a can) | at 10 mbar across | 0.0914 | 11.4 | 5.08 | 1.9 | 0.933 | 0.184 |
| 3 µm gap along the whole seam, +5 mbar (the worst size) | gas-tight side-channel (helium leak rate 1e-3 mbar L/s) | at 1 bar (the spec's own test) | 0.104 | 13 | 5.77 | 2.16 | 1.06 | 0.208 |
| 3 µm gap along the whole seam, +5 mbar (the worst size) | gas-tight side-channel (helium leak rate 1e-3 mbar L/s) | at 10 mbar across | 0.0915 | 11.4 | 5.08 | 1.91 | 0.934 | 0.184 |
| 3 µm gap along the whole seam, +5 mbar (the worst size) | 'sealed' (1e-1 mbar L/s) | at 1 bar (the spec's own test) | 1.33 | 166 | 74 | 27.7 | 13.6 | 2.67 |
| 3 µm gap along the whole seam, +5 mbar (the worst size) | 'sealed' (1e-1 mbar L/s) | at 10 mbar across | 0.104 | 13 | 5.76 | 2.16 | 1.06 | 0.208 |
| the stage's body, 40 cm3, tau 60 min, at 1 h | none | - | 0.0652 | 8.15 | 3.62 | 1.36 | 0.665 | 0.131 |
| the stage's body, 40 cm3, tau 60 min, at 1 h | hermetic (canned, magnetic drive, or a blower sealed in a can) | at 1 bar (the spec's own test) | 0.0652 | 8.15 | 3.62 | 1.36 | 0.665 | 0.131 |
| the stage's body, 40 cm3, tau 60 min, at 1 h | hermetic (canned, magnetic drive, or a blower sealed in a can) | at 10 mbar across | 0.0652 | 8.15 | 3.62 | 1.36 | 0.665 | 0.131 |
| the stage's body, 40 cm3, tau 60 min, at 1 h | gas-tight side-channel (helium leak rate 1e-3 mbar L/s) | at 1 bar (the spec's own test) | 0.0776 | 9.7 | 4.31 | 1.62 | 0.792 | 0.156 |
| the stage's body, 40 cm3, tau 60 min, at 1 h | gas-tight side-channel (helium leak rate 1e-3 mbar L/s) | at 10 mbar across | 0.0653 | 8.17 | 3.63 | 1.36 | 0.667 | 0.131 |
| the stage's body, 40 cm3, tau 60 min, at 1 h | 'sealed' (1e-1 mbar L/s) | at 1 bar (the spec's own test) | 1.31 | 163 | 72.5 | 27.2 | 13.3 | 2.62 |
| the stage's body, 40 cm3, tau 60 min, at 1 h | 'sealed' (1e-1 mbar L/s) | at 10 mbar across | 0.0774 | 9.68 | 4.3 | 1.61 | 0.79 | 0.156 |
| tight: sponge gasket and FKM permeation | unsealed shaft, 20 µm gap | blower inlet -5 mbar (air in 14.7 mL/min) | 3.1 | 388 | 172 | 64.7 | 31.7 | 6.23 |
| tight: sponge gasket and FKM permeation | unsealed shaft, 20 µm gap | blower inlet -1 mbar (air in 2.95 mL/min) | 0.632 | 79 | 35.1 | 13.2 | 6.45 | 1.27 |
| tight: sponge gasket and FKM permeation | unsealed shaft, 20 µm gap | blower inlet +2 mbar (argon out 5.9 mL/min) | 0.0138 | 1.73 | 0.768 | 0.288 | 0.141 | 0.0278 |
| tight: sponge gasket and FKM permeation | unsealed shaft, 100 µm gap | blower inlet -5 mbar (air in 1.84e+03 mL/min) | 386 | 4.83e+04 | 2.15e+04 | 8.05e+03 | 3.94e+03 | 776 |
| tight: sponge gasket and FKM permeation | unsealed shaft, 100 µm gap | blower inlet -1 mbar (air in 369 mL/min) | 77.3 | 9.66e+03 | 4.29e+03 | 1.61e+03 | 788 | 155 |
| tight: sponge gasket and FKM permeation | unsealed shaft, 100 µm gap | blower inlet +2 mbar (argon out 737 mL/min) | 0.0138 | 1.73 | 0.768 | 0.288 | 0.141 | 0.0278 |

## 4. Water: what the loop keeps that once-through flushes

150 g of powder in the box (vacuum-and-purge.md) giving up its water evenly over a 4.1 h T3 build, plus the gasket's permeation and the walls and the HEPA element ({'gasket': (0.0109, 0.0545), 'walls_and_hepa': (0.005, 0.05)}), mL/min. Once-through at 110 L/min would hold the same sources to 4-5 ppm (dried powder to powder as received).

| makeup_Lpm | powder_ppm_by_mass | H2O_ppm | frost_point_C |
|---|---|---|---|
| 0.5 | 50.0 | 118-295 | -42.0 to -33.8 |
| 0.5 | 150.0 | 283-460 | -34.1 to -29.5 |
| 0.5 | 300.0 | 532-709 | -28.1 to -25.3 |
| 1.0 | 50.0 | 60-149 | -47.7 to -40.0 |
| 1.0 | 150.0 | 143-232 | -40.3 to -36.0 |
| 1.0 | 300.0 | 267-356 | -34.7 to -32.0 |
| 2.0 | 50.0 | 32-76 | -52.9 to -45.8 |
| 2.0 | 150.0 | 73-117 | -46.1 to -42.1 |
| 2.0 | 300.0 | 135-179 | -40.8 to -38.3 |
| 5.0 | 50.0 | 14-32 | -58.9 to -52.8 |
| 5.0 | 150.0 | 31-49 | -53.1 to -49.4 |
| 5.0 | 300.0 | 56-74 | -48.3 to -46.0 |

The powder sets the water, as vacuum-and-purge.md found. A bleed of 2 L/min with dried powder (50 ppm by mass) holds about -50 °C; powder as received about -45 to -40 °C. That is 6-23 times the 5 ppm that Al LPBF has been run at (humid powder, 300 ppm: up to 36), and AlSi10Mg is the alloy most prone to hydrogen porosity (Edison's review, desktop-lpbf/edison/ft-argon-loop-review/answer.md §2). So the loop gets a dryer:

### The dryer

A column of 3A molecular sieve on the blower's outlet, after its check valve, then a guard filter that keeps sieve dust off the bed. On the pressure side, it leaves §1's box and blower-inlet pressures as they are. 3A's pores take water and turn away argon and O2. Box H2O with the dryer taking the whole loop flow and the 2 L/min bleed carrying the rest out, for the review's dryer outlets of 0.1, 1 and 2 ppm (Pack 1969: under 0.1 ppm at best, 1-2 ppm in service):

| bed | dryer_Lpm | powder_ppm_by_mass | H2O_ppm_dryer_out_0.1 | H2O_ppm_dryer_out_1 | H2O_ppm_dryer_out_2 | frost_point_C |
|---|---|---|---|---|---|---|
| T3 | 110.0 | 50.0 | 0.6-1.4 | 1.5-2.3 | 2.5-3.3 | -80.1 to -69.4 |
| T3 | 110.0 | 150.0 | 1.4-2.2 | 2.3-3.1 | 3.3-4.1 | -75.2 to -68.0 |
| T3 | 110.0 | 300.0 | 2.5-3.3 | 3.4-4.2 | 4.4-5.2 | -71.3 to -66.3 |
| D40 | 47.3 | 50.0 | 1.3-3.2 | 2.2-4.1 | 3.2-5.1 | -75.5 to -66.4 |
| D40 | 47.3 | 150.0 | 3.1-4.9 | 4.0-5.8 | 5.0-6.8 | -69.9 to -64.4 |
| D40 | 47.3 | 300.0 | 5.7-7.6 | 6.6-8.5 | 7.6-9.5 | -65.7 to -62.0 |

Once-through at 110 L/min holds 3.5-6.2 ppm for the same sources. A side stream at a 1 ppm outlet would need 13-87 L/min to hold 5 ppm (dried powder to humid powder), so the dryer takes the whole flow.

Columns (Ergun, argon at fast_track's density, random-packed beads; the gas volume counts the voids, the beads' macropores at 30% of their volume, and 60 mm of free bore):

| column | bead_mm | sieve_kg | speed_m_s_at_110 | contact_s_at_110 | dp_Pa_at_110 | dp_Pa_at_120 | gas_L |
|---|---|---|---|---|---|---|---|
| DN100 (4 in.), 300 mm bed | 2.0 | 1.55 | 0.248 | 1.2 | 743 | 841 | 1.7 |
| DN100 (4 in.), 300 mm bed | 3.2 | 1.55 | 0.248 | 1.2 | 361 | 412 | 1.7 |
| DN160 (6 in.), 200 mm bed | 2.0 | 2.47 | 0.104 | 1.9 | 158 | 176 | 3.06 |
| DN160 (6 in.), 200 mm bed | 3.2 | 2.47 | 0.104 | 1.9 | 70 | 79 | 3.06 |

**The pick: DN160 (6 in.), 200 mm bed of 8x12 mesh beads**, 2.47 kg of sieve, 1.9 s of contact at 110 L/min. It adds 3.06 L to the loop (LOOP_EXTRA_L, so the purge in §5 counts it).
- Water a build: 0.01-0.06 g from the powder and the box during the build, and up to 0.29 g from the room air the purge displaces, if the blower runs through the purge. At a 5% working capacity the column holds 124 g: 347 builds between regenerations with the purge's water, 1932 without. Regenerate by baking the column at 200-250 °C under a slow argon flow, or pour in fresh beads.
- The blower: the column and the guard filter (0.2-0.5 kPa) add 0.4-0.7 kPa, so the lift becomes 3.4-3.8 kPa at 110 L/min, and the spec (25 % over the loaded case at 120 L/min) 5.5 kPa instead of 4.6. Both candidates have far more: Becker's two-stage VASF reaches +510 mbar, the Micronel about 85-90 hPa at 110 L/min in air (blowers.csv SC-C2, SM-S13).
- The gas reaches the column at about 30-50 °C behind the Becker: §2's 29-33 °C at its inlet, plus the rise its chart shows for air at 0-100 mbar (an outlet of about 20-40 °C, blowers.csv SC-C2). The canned blower puts its motor's whole input into the gas: 16-47 W at that lift (fluid power over BLOWER_EFF's 0.15-0.4), so the gas leaves the can at 41-68 °C. A second G11e coil after the can, its after-cooler, takes that to 31-42 °C, inside the Becker's range, for 39 Pa more lift. Option L counts it.
- A dew-point transmitter tells whether it works. 5 ppm is a frost point of -66.6 °C at the box's pressure, and 1 ppm -77.2 °C, so it has to read to about -80 °C. It goes on the trace O2 analyzer's sample line (§1: from the blower's outlet, before the column, back to the blower's inlet), so it reads the box's water and costs no argon.

## 5. Argon a build

The 4.1 h build of PR 339 §10.2 on both beds (the Ø40's real builds are shorter: scale the build column), box m3 at +10 mbar and 25 C, and the total in standard m3 at Provo (x0.844). The loop's gas is the box's 23.5 L plus 6.7 L of loop, purged once-through to 100 ppm at the repo's 2-5x mixing penalty. The bleed runs through the build and the cool-down, and the boost on top of it when O2 runs high (ftctl runs the blower and the make-up until the vent).

| bed | mode | purge_m3 | build_m3 | cool_m3 | total_std_m3_Provo |
|---|---|---|---|---|---|
| T3 | once-through at 110 L/min | 0.36-0.90 | 21.75 | 0.24 | 18.85-19.30 |
| T3 | loop, 1 L/min bleed | 0.46-1.15 | 0.25 | 0.05 | 0.64-1.22 |
| T3 | loop, 1 L/min bleed, and the 20 L/min boost 5% of the time | 0.46-1.15 | 0.49 | 0.10 | 0.88-1.47 |
| T3 | loop, 2 L/min bleed | 0.46-1.15 | 0.49 | 0.10 | 0.88-1.47 |
| T3 | loop, 2 L/min bleed, and the 20 L/min boost 5% of the time | 0.46-1.15 | 0.74 | 0.14 | 1.13-1.72 |
| T3 | loop, 5 L/min bleed | 0.46-1.15 | 1.23 | 0.24 | 1.63-2.21 |
| T3 | loop, 5 L/min bleed, and the 20 L/min boost 5% of the time | 0.46-1.15 | 1.48 | 0.29 | 1.88-2.46 |
| D40 | once-through at 47.3 L/min | 0.36-0.90 | 9.41 | 0.24 | 8.44-8.89 |
| D40 | loop, 1 L/min bleed | 0.46-1.15 | 0.25 | 0.05 | 0.64-1.22 |
| D40 | loop, 1 L/min bleed, and the 20 L/min boost 5% of the time | 0.46-1.15 | 0.49 | 0.10 | 0.88-1.47 |
| D40 | loop, 2 L/min bleed | 0.46-1.15 | 0.49 | 0.10 | 0.88-1.47 |
| D40 | loop, 2 L/min bleed, and the 20 L/min boost 5% of the time | 0.46-1.15 | 0.74 | 0.14 | 1.13-1.72 |
| D40 | loop, 5 L/min bleed | 0.46-1.15 | 1.23 | 0.24 | 1.63-2.21 |
| D40 | loop, 5 L/min bleed, and the 20 L/min boost 5% of the time | 0.46-1.15 | 1.48 | 0.29 | 1.88-2.46 |

## 6. What fails safe

The laser's hard-wired chain, the O2 interlock (O2_HIGH), the passive relief (E6) and the room O2 monitor (S4 and K4) stay as they are. The loop adds two inputs (LOOP_FLOW_OK, BOX_P_OK) and one output (BLOWER).

| Failure | What happens | Detected by | Safe state |
|---|---|---|---|
| The blower stops (power, its own thermal cut-out, a fault) | The sheet over the bed stops within a second; the box holds its pressure on the bleed; nothing vents into the room | a differential-pressure switch across the nozzle (LOOP_FLOW_OK) -> GAS_FLOW_LOST: the scan stops at once (in the purge too: the blower feeds the trace O2 sample, so the purge can't end without it); the window's 55/65 °C software limits and its 75 °C switches stay the backstop for a fouled window | laser off, blower off, the boost shut and the bleed on, the box static at the vent's pressure |
| A hose comes off on the supply side (blower to nozzle) | The blower blows the loop's gas into the room until it stops: the loop holds about 30 L, and the bleed is 2 L/min (once-through sends 110 L/min into the hood all build); the box falls to the room's pressure and air diffuses in | LOOP_FLOW_OK drops, and BOX_P_OK opens as the box falls under +2 mbar, which also stops the blower in hardware (it is in the blower relay's coil) -> GAS_FLOW_LOST; O2_HIGH if O2 rises first | as above; the room O2 monitor (S4) and K4 stay as they are |
| A hose comes off on the return side (box to blower) | The blower draws room air into the nozzle: O2 climbs at the box's turnover, 30 L at 110 L/min, about 16 s | before the HEPA, the box falls under +2 mbar and BOX_P_OK stops the blower in hardware. Between the HEPA and the blower, the box stays at about +8-11 mbar (§1's return drop) and the nozzle's flow holds, so neither switch sees it: the trace O2 cell does (O2_HIGH over 1500 ppm with the blower on after the purge, scanning or not; ftctl) | laser off and the blower off; the HEPA's two valves closed by hand before anyone opens the loop (its condensate meets air only through the loose end) |
| The supply is blocked (a valve shut, the nozzle's face clogged) | The blower pulls the box down through the return: a hinged lid can't hold a vacuum, so air comes in at the gasket | a box pressure switch (BOX_P_OK, opens below +2 mbar) in series with the blower's relay, so it stops even if the software hangs; GAS_FLOW_LOST | blower off by hardware; the bleed refills the box |
| The return is blocked (the HEPA clogs, a valve shut) | The flow over the bed stops; the blower pulls its inlet below the room's pressure and pumps the bleed into the box, which can no longer vent (the vent is past the blockage): the box rises at the bleed's rate | LOOP_FLOW_OK; a gauge across the HEPA housings (G11m, read by eye) shows the loading: change the element at twice its clean drop | the relief (E6) passes anything over +20 mbar, as now |
| The make-up valve fails open | Argon at the bleed's needle valve, or at the purge flow if the boost sticks, leaves through the vent's check valve into the hood | the vent's own flow (a rotameter on it) or the cylinder's pressure | harmless: the box stays at the vent's pressure; the relief takes a blocked vent |
| The make-up valve fails shut, or the cylinder runs out | The box loses pressure slowly to its leaks, and O2 and water climb at the leak rate (hours at a tight box) | O2_HIGH; the cylinder's pressure | as the once-through design today |
| The dryer is spent, or the column is left out | Water climbs over hours toward the 32-117 ppm of a loop without one (§4); nothing unsafe, but AlSi10Mg's hydrogen porosity can rise | the dew-point transmitter on the sample line: a warning, not an interlock, until A/B builds set the limit | the build goes on; the next one waits for a fresh or baked column |
| The vent sticks shut | The bleed raises the box about 0.9 mbar/s at 2 L/min | the box gauge (G11m), by eye: FT-1 has no box pressure transmitter, so nothing trips | the passive relief (E6) opens below +20 mbar; it is sized for 120 L/min, far over any bleed |
