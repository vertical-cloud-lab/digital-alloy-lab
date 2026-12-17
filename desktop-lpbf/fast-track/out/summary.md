# fast_track.py output

Box 16 x 12 x 8 in: 25.2 L, gas volume ~23.5 L; purge at 20 L/min.

| target_ppm | volume_changes | ideal_min | real_min_low | real_min_high | argon_L_low | argon_L_high |
|---|---|---|---|---|---|---|
| 1000 | 5.34 | 6.3 | 3.1 | 6.3 | 62 | 125 |
| 500 | 6.04 | 7.1 | 3.6 | 7.1 | 73 | 142 |
| 100 | 7.64 | 9.0 | 4.9 | 9.0 | 98 | 179 |

Build time, argon and powder:

| build_mm | layers | scan_s_per_layer | hours_low | hours_high | nozzle_L_min | argon_m3_low | argon_m3_high | builds_per_cylinder | argon_usd | powder_g |
|---|---|---|---|---|---|---|---|---|---|---|
| 10.0 | 333 | 4.9 | 1.19 | 1.84 | 27.0 | 2.11 | 3.16 | 3.0-4.5 | 21-96 | 33 |
| 15.0 | 500 | 4.9 | 1.79 | 2.76 | 27.0 | 3.08 | 4.66 | 2.0-3.1 | 31-141 | 50 |

Heat budget at 200 °C (well block + plate on Macor standoffs):

| surface_W | standoffs_W | heater_load_W | heaters_W | margin | laser_avg_W | box_area_m2 | box_rise_still_K | box_rise_fan_K | box_air_C_still_vs_stage_max | box_air_C_fan | reflected_in_box_W | with_reflected_rise_still_K | with_reflected_rise_fan_K | with_reflected_air_C_fan_vs_ftctl_hold |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 51.6 | 4.5 | 56.0 | 300.0 | 5.36 | 46-91 | 0.537 | 32-46 | 9-14 | 71 vs 50 | 39 | 54-95 | 61-63 | 18-19 | 44 vs 45 |

Optics (f = 254 mm, M2 1.1):

| beam_mm | spot_um | rayleigh_mm | spot_growth_at_5mm_defocus | beam_at_window_mm | window_kW_per_cm2_at_400W |
|---|---|---|---|---|---|
| 5.0 | 76 | 3.87 | 1.63 | 2.77 | 6.7 |
| 7.5 | 51 | 1.72 | 3.08 | 4.15 | 3.0 |

FT-1T3's argon line at 86 L/min (2026-12-09; hand calculations, gas_line()):

- **The flow:** 86 L/min in the box is 72.5 std L/min (154 SCFH) at Provo's 85.6 kPa, or 85.7 std L/min (182 SCFH) at sea level (1 atm, 70 F). The CFD's argon is sea level's: at Provo the same velocity takes a sixth less argon and puts a sixth less shear on the bed.
- **The flowmeter:** the CGA-580 flowmeter-regulators stop at 70 SCFH of argon (about 39 L/min in the box), so G1 (78595A5) stays on FT-0 and FT-1V and FT-1 takes a regulator and a separate Dwyer RMC-104 (G1b, 40-400 SCFH of air). It reads **184 SCFH** at 86 L/min, 45 at the 20 L/min purge and 244 at the cap; its scale covers 17.7-233 L/min in the box, and its 2% of full scale is ±3.7 L/min. The 2 L/min dwell stays on G7's needle valve.
- **The regulator:** a seat of Cv 0.042 passes the 100 std L/min cap (choked) from a cylinder at 200 psig; Victor's SR450D (Cv 0.27) passes 643. G1b's Harris 25GX doesn't publish a Cv or a capacity: check it with Harris, or buy the SR450D.
- **The feed** (3/8 in. tube, Ø7 bore, 2.3 m, at about the box's pressure after the needle valve): 35.1 m/s, Re 16,100; 8.2 kPa in friction and 2.5 kPa in the fittings, so the flowmeter's outlet sits about 11 kPa over the box: fine for a regulator at 30 psig. But the jet entering the nozzle's Ø10 plenum carries 912 Pa of dynamic pressure, about the 765-1377 Pa the 30 Ø1.5 distributor holes drop (27.0 m/s): the holes facing the feed will pass more than their share.
- **The main solenoid** (8077K237, Cv 0.58, max 55 psi): 0.67 psi at 30 psig ahead of the flowmeter, but 163 mbar if it sits after the meter at the line's pressure. So it goes between the regulator and the flowmeter.
- **A blocked exhaust** raises the box 52 mbar/s at 86 L/min: from +10 mbar to the door's +22 in 0.23 s, too fast for software. The relief (E6) has to be passive and pass the most the feed can send: with a 2.59 mm orifice choked at 30 psig after the flowmeter, 100 std L/min (about 119 L/min in the box) under +20 mbar, and it has to stay shut while lasing: set it at least 2 mbar over the box's lasing pressure with a loaded HEPA (the table below).
- **The HEPA element is the term no one publishes.** 9179K14's drop at 86 L/min is estimated from H13 media below; the one capsule HEPA found with a published curve (Whatman HEPA-CAP 75) drops about 35 mbar for air and 43 for argon at this flow, which would open the relief. Measure the element on the bench at 86 L/min before the first T3 build (regulator, RMC-104, element, a manometer); over ~3 mbar, put two in parallel or use a bigger housing.

The box's pressure over the room (door lifts at +22 mbar, relief below +20); 'bigger bores': thin-wall tube (1/2 in. x 0.035 in.: Ø10.9; 3/4 in. x 0.049 in.: Ø16.6; both Speedy Metals, read 2026-12-09), a 1 in. bore (Ø25.4) from the bulkhead to the HEPA, and a HEPA housing with 3/4 NPT ports or larger:

| exhaust | lasing_mbar | loaded_HEPA_mbar | dwell_mbar | flow_only_mbar | relief_setting_mbar |
|---|---|---|---|---|---|
| as drawn, CB75 check valve | 19.6 | 21.2 | 6.9 | 12.7 | none |
| bigger bores, CB75 | 14.9 | 16.5 | 6.9 | 8.0 | +18.5-20 |
| bigger bores, low-crack check valve | 8.5 | 10.0 | 2.0 | 6.5 | +12.0-20 |


Exhaust, as drawn, CB75 check valve, element by element at 86 L/min:

| element | dp_Pa | basis |
|---|---|---|
| collector opening, entry | 1.5 | 125 x 6 mm, 1.91 m/s; K 0.5, an opening flush with a wall (Idelchik 3-1) |
| baffle | 106.9 | 25 holes Ø3, 0.24 open, 8.1 m/s in the holes; thin perforated plate, zeta 35 on the approach velocity (Idelchik 8-1; the 1.5 mm web lowers it a little) |
| rear manifold | 32.6 | 9.5 x 12 mm, 6.3 m/s at each port; a collecting header loses about one outlet velocity head (static drop ~2 q, half of it recovered) |
| end ports | 20.3 | Ø9.5, 10.1 m/s; contraction K 0.24 (Idelchik 3-7) |
| port-to-tube fittings | 42.2 | K 0.5 (estimate: a straight push-in or compression fitting) |
| branches, friction | 75.8 | 0.25 m of 9.5 mm bore, 10.1 m/s, Re 7,013, f 0.034 |
| branches, two bends | 67.5 | K 0.4 each (Crane TP-410: 90 deg bend, r/d 2) |
| tee | 77.9 | the branches open into the tee's bore (Borda, (1 - A1/A2)^2) and meet head-on: K ~1.0 on the main (Idelchik 7-4, Crane: through-branch 60 fT ~ 1.5 on a branch's own velocity); estimate |
| main in the box, friction | 13.2 | 0.15 m of 15.9 mm bore, 7.2 m/s, Re 8,380, f 0.032 |
| bulkhead and a bend | 38.7 | bulkhead union K 0.5 (estimate), bend K 0.4 (Crane) |
| outside to the HEPA, friction and two bends | 166.0 | 1.50 m of 15.9 mm bore, 7.2 m/s, Re 8,380, f 0.032; bends K 0.4 each |
| HEPA housing ports | 225.1 | Ø12.7 connector bores, 11.3 m/s: in, contraction 0.5 + expansion into the housing 1.0; out, 0.5 + the expansion back to the tube (Idelchik 3-7, 4-1) |
| HEPA element, clean | 154.9 | media 300-800 cm2 at 1.8-4.8 cm/s, H13 media 250 Pa at 5.3 cm/s: 85-225 Pa (estimate, not published: measure it) |
| check valve, cracking | 690.0 | 6.9 mbar (0.10 psi): Control Devices CB75 (G3b), Cv 5 assumed |
| check valve, flow | 204.8 | Cv 5 at 73 std L/min (Swagelok MS-06-84 gas equation) |
| exit into the hood | 43.0 | K 1.0, the outside tube's velocity head (Idelchik 4-1) |

FT-1T3's argon a build (PR 339 §10.2, re-derived; 'box' = volume at the box's pressure and 25 C, 'std' = 1 atm and 70 F, what cylinder contents are quoted in):

| item | box_m3 | std_m3_Provo | basis |
|---|---|---|---|
| lasing | 16.92 | 14.28 | 80% of 4.1 h at 86 L/min |
| between scans | 0.10 | 0.08 | 20% of 4.1 h at 2 L/min |
| build (PR 339's 'about 17 m3') | 17.02 | 14.36 | the two above |
| purge to 100 ppm | 0.36-0.90 | 0.30-0.76 | 7.64 volume changes x 23.5 L x 2-5: the T3 bed has no purge CFD, so it keeps the pre-CFD allowance (the Ø40's CFD: 0.10-0.18) |
| cool-down | 0.24 | 0.20 | 0.8 h at 5 L/min |
| a build, start to safe-to-open | 17.62-18.16 | 14.86-15.32 | the sum |

So a build takes about 1.6 size-300 cylinders (9.5 std m3 each): two on a manifold a build (parts.csv G2b), or a 180 L liquid cylinder (140 std m3 of gas, 350 SCFH continuous against the 154 needed, 1.3 %/day boil-off, about 1.8 std m3 a day standing) for about 9 builds; a liquid cylinder in the lab needs an O2-deficiency check with EHS. At 10-30.2 $/std m3 (sourced, issue 426: University of Utah's Airgas price to E&I's contract, rental and delivery in) a build's argon is $149-463: about $241 industrial and $368 UHP on a university Airgas contract (analysis/argon/options.md).

The count above runs 86 L/min and drops to 2 L/min whenever the laser is off. Issue 426's option table (analysis/out/argon/options.md) puts the same build at 18.4-18.8 std m3 as ftctl runs it today (the full flow through the recoats), 18.8-19.3 at PR 397's 110 L/min, and 1.1-1.7 with the recirculating loop (an option for steady use after the first print: a gas-tight blower, a dryer, a 2 L/min bleed and O2-controlled make-up; parts.csv G11-G11m at qty 0, ftctl Gas.loop).

Cost by alternative (parts.csv), rounded to the nearest $500 (each line on its own, so the groups need not add up to the total; exact sums in out/costs.csv):

- **FT0**: $37,500-60,500 (without the monitoring group: $31,000-53,000); vendors at or over $3,500 (PO, exact): McMaster ($6,590); on cards (every other vendor, high prices): $45,500, 4.5x one card's $10,000 monthly limit (2.3x a department custodian card's $20,000)
  - Laser and optics (used): $9,000-12,500
  - Scan control and computing: $2,500-5,000
  - Motion: $0-0
  - Enclosure and chamber: $2,000-2,500
  - Heated plate: $500-1,500
  - Gas and O2: $3,500-5,500
  - Safety: $7,500-11,500
  - Stock and fabrication: $4,500-9,000
  - Powder handling: $0-2,500
  - Monitoring: $6,000-7,500
  - Bench and fixturing: $1,500-2,000
- **FT1**: $51,000-81,000 (without the monitoring group: $44,000-72,000); vendors at or over $3,500 (PO, exact): Zaber ($6,029), McMaster ($5,800); on cards (every other vendor, high prices): $52,500, 5.2x one card's $10,000 monthly limit (2.6x a department custodian card's $20,000)
  - Laser and optics (used): $9,000-12,500
  - Scan control and computing: $2,500-5,000
  - Motion: $6,000-6,500
  - Enclosure and chamber: $2,000-3,000
  - Heated plate: $1,500-2,000
  - Gas and O2: $4,500-7,500
  - Safety: $7,500-11,500
  - Stock and fabrication: $9,500-19,000
  - Powder handling: $0-2,500
  - Monitoring: $7,000-9,000
  - Bench and fixturing: $1,500-2,000
- **FT1V**: $57,000-85,000 (without the monitoring group: $50,500-76,500); vendors at or over $3,500 (PO, exact): Zaber ($5,896), Ideal Vacuum ($9,500), McMaster ($6,120); on cards (every other vendor, high prices): $48,500, 4.9x one card's $10,000 monthly limit (2.4x a department custodian card's $20,000)
  - Laser and optics (used): $8,500-11,500
  - Scan control and computing: $2,500-5,000
  - Motion: $6,000-6,000
  - Enclosure and chamber: $12,000-14,500
  - Heated plate: $1,000-1,500
  - Gas and O2: $3,500-5,500
  - Safety: $7,500-11,500
  - Stock and fabrication: $7,500-15,500
  - Powder handling: $0-2,500
  - Monitoring: $6,500-8,500
  - Bench and fixturing: $1,500-2,000

Milestones (working days -> weeks):

- FT-0 single-track bench: FIRST TRACKS at 13-36 working days = 2.6-7.1 weeks
- FT-1 purge-box LPBF (stages on one PO): FIRST TRACKS at 17-46 working days = 3.4-9.3 weeks
- FT-1 purge-box LPBF (stages on one PO): FIRST COUPONS at 22-56 working days = 4.4-11.3 weeks
- FT-1 purge-box LPBF (stages on one PO): FIRST BARS at 24-61 working days = 4.8-12.3 weeks
- FT-1 purge-box LPBF (stages on PCards): FIRST TRACKS at 17-46 working days = 3.4-9.3 weeks
- FT-1 purge-box LPBF (stages on PCards): FIRST COUPONS at 22-56 working days = 4.4-11.3 weeks
- FT-1 purge-box LPBF (stages on PCards): FIRST BARS at 24-61 working days = 4.8-12.3 weeks
- FT-1V same, in a stock vacuum chamber: FIRST TRACKS at 22-61 working days = 4.4-12.2 weeks
- FT-1V same, in a stock vacuum chamber: FIRST COUPONS at 27-71 working days = 5.4-14.2 weeks

Shop throughput against FT-1 purge-box LPBF (stages on PCards): FIRST COUPONS and FIRST BARS (early with the low hours, late with the full hours):

- 5 shop h a working day: coupons 5.7-11.3 weeks, bars 6.1-12.3 weeks
- 8 shop h a working day: coupons 4.4-8.7 weeks, bars 4.8-9.7 weeks
- 12 shop h a working day: coupons 3.6-7.3 weeks, bars 4.0-8.3 weeks

Layout sketch: bed 63 mm above the box floor, 140 mm below the window; lens 363 mm above the floor; overall ~768 mm with the stage below.
