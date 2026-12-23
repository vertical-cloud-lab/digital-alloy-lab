#!/usr/bin/env python3
"""Build the per-row verdict table for the released JLC BOM (issue 551 pre-build review, area "bom").
Usage: make_verdicts.py <bom.csv> <parts.json> <outdir>
parts.json: LCSC/JLC records parsed by parse_parts.py (fetched 2026-12-23 through the lab proxy).
Sources in the notes: [LCSC]/[JLC] part records read 2026-12-23; [DS] maker data sheet; [SEM] Samsung EM web-library
DC-bias/TCC curves; [meas] read from the released files; [est] estimate."""
import csv, json, sys
from pathlib import Path

bom = list(csv.DictReader(open(sys.argv[1], newline='')))
parts = json.load(open(sys.argv[2]))
out = Path(sys.argv[3])

# first designator of the row -> (circuit / voltage seen, rating check, verdict, notes)
N = {
 'A1': ('VSYS ~4.7 V via D3; LOGIC', 'module', 'OK', 'Pico 2 (RP2350). Stock 44 at LCSC and JLC (395 on 2026-12-17): re-order risk only.'),
 'C1': ('+24V: 24 V nom, 30 V max, 93.6 V TVS clamp', '100 V rated [LCSC]', 'OK', 'Al-electrolytic 33 uF +-20% 100 V, 10x10.2 mm, 2000 h at 105 C [LCSC]; ripple 136 mA at 120 Hz, x1.5 at >=10 kHz [DS HONOR RVT p2]; buck ripple share est. 20-50 mA.'),
 'C2': ('+24V (buck input)', '100 V X7R 1210 [LCSC]', 'OK', 'DC bias -21 % at 24 V, -30 % at 30 V [SEM CL32B225KCJSNN] -> 1.5-1.7 uF each [est].'),
 'C4': ('C4,C5 on +5V (4.99 V); C20 on +3V3_H', '25 V X5R 1206 [LCSC] (spec asked 16 V: stricter)', 'OK, note', 'DC bias -38 % at 5 V -> 13.6 uF each (C4,C5); -20.5 % at 3.3 V -> 17.5 uF (C20) [SEM CL31A226KAHNNN]. C20 is the AMS1117 output cap: data sheet asks 22 uF tantalum (spec already lists a bench check).'),
 'C6': ('BST-SW ~5 V', '50 V X7R, 2.2 nF +-10% [LCSC]', 'OK', 'LM5164 asks a 2.2 nF 50 V X7R BST cap, 1.5-2.5 nF [DS TI LM5164 p3, p4].'),
 'C7': ('BUCK_RR to +5V: ~0 V DC (<=30 V at start-up)', '50 V X7R [LCSC]', 'OK', 'Type-3 ripple network value matches schematic.'),
 'C8': ('+3V3, +3V3_H, +5V_L, +12V_L (C45,C50), BUCK_RR-FB (C8 ~3.8 V), WD_CLR, BTN_RC', '50 V X7R 0603 +-10% [LCSC]', 'OK', '33 pcs. At 12.5 V the 100 nF 50 V X7R 0603 loses ~8 % [SEM CL10B104KB8NNN, proxy].'),
 'C10': ('C10 VSYS 4.7 V; C18,C33 +5V; C19 +5V_H (5.0-5.5 V); C36 +5V_L', '25 V X5R 0805 [LCSC]', 'OK, note', 'DC bias -47..-53 % -> ~4.7-5.3 uF each [SEM CL21A106KAYNNN]. PS1/PS2 inputs (C18,C33): module data sheets recommend 4.7 uF: met. C19 (PS1 output): RLT recommends 10 uF on a 5 V output, effective ~4.8 uF [est].'),
 'C14': ('C14 U10 timing (<=3.3 V); C43 OPA_IN; C63 FAULT filter', 'NP0/C0G +-5 % 50 V [LCSC]', 'OK', 'No DC-bias effect. U10: 30.1 k x 1 nF; Nexperia K ~1.06 at 1000 pF, 3.3 V (typ, Fig. 14) -> tw ~32 us typ [est].'),
 'C32': ('GND_H to CHASSIS', '1 kV X7R 1206 [LCSC]', 'OK', 'FH 1206B472K102NT: 102 = 1000 V [DS FH How To Order p4].'),
 'C34': ('+12V_L: 12.3-13.5 V (PS2 unregulated)', '25 V X5R 0805 [LCSC]: meets the row\'s 25 V', 'OK, note', 'DC bias -82..-84 % -> 1.6-1.8 uF effective [SEM]. With C35,C46,C49 (~0.84 uF each at 12.5 V) the rail has ~4.3 uF >= EVISUN\'s recommended 2.2 uF Cout [DS EVISUN p4 Table 1].'),
 'C35': ('C35 +12V_L; C40 +5V_L; C41 VREF_2V5', '50 V X7R 0805 [LCSC]', 'OK', 'C35: -15.6 % at 12.5 V [SEM CL21B105KBFNNN]. C41: REF30xx allows low-ESR load capacitance (<=10 uF caution) [DS TI SBVS032F p8].'),
 'C44': ('OPA_OUT-OPA_FB, <=11 V', '50 V C0G [LCSC]', 'OK', ''),
 'C46': ('+12V_L', '50 V X7R [LCSC]: meets row\'s 25 V', 'OK', 'Shares C28323 with the "1uF" row; stricter row (25 V) met.'),
 'C52': ('U12 timing cap, <=3.3 V', 'X7R +-10 % 50 V [LCSC]: meets "X7R"', 'OK', 'U12 tw = 49.9 k x 100 nF x K: est. 3.9-5.8 ms (tol, TCC 0-70 C, aging, K 0.95-1.05) vs 2 ms heartbeat period. DC bias at 3.3 V ~+1 % [SEM proxy CL10B104KB8NNN].'),
 'C60': ('C60 U51, C61 U52 timing caps, <=3.3 V', '50 V X7R 1206 +-10 % [LCSC]', 'OK', 'DC bias +2.5 % at 3.3 V, TCC -2.1..+0.2 % over 0-70 C [SEM CL31B105KBHNNN]. U51 P2: est. 196-291 ms (need >100 ms). U52 T_max: est. 79-117 ms (need >50.2 ms).'),
 'C62': ('U52 timing with JP2 fitted, <=3.3 V', '50 V X7R 1206 +-10 % [LCSC]', 'OK, bench check', 'T_max(JP2) = 100 k x 4.3 uF x K: est. 334-503 ms vs 293 ms T3 contour: ~14 % margin at the low end [est]. TDK old-format number (T000E); stock 1705/1708.'),
 'D1': ('+24V_F to +24V series; -30 V reverse', '100 V, 2 A [LCSC]', 'OK', 'Vf 0.85 V at 2 A [LCSC].'),
 'D2': ('+24V to GND', 'VRWM 58 V, VC 93.6 V at 6.4 A, 600 W [LCSC]', 'OK', 'Clamp <= LM5164 VIN abs max 100 V [DS TI p4] and 100 V caps. LCSC lists VBR 74.6 V (spec 64.4-71.2 V): listing detail, clamp spec is what matters.'),
 'D3': ('+5V to VSYS', '40 V, 1 A [LCSC]', 'OK', ''),
 'D4': ('LED_PWR (R7 2.2k from 5 V), D7, D8, D41-43 (field, ~5 mA), D60-62 (3.3 V via 1k)', '0603 green, Vf 2.5-3.0 V at 5 mA [LCSC]', 'OK, note', 'Field LEDs D41-43 ~4-5.6 mA OK. D7, D60-62 at 3.3 V/1 k run <1 mA: dim (already in spec).'),
 'D5': ('LED_GATE (3.3 V via 1k), D9 LED_GATE_L (12.5 V via 4.7k, ~2.3 mA)', '0603 red, Vf 1.8-2.4 V [LCSC]', 'OK', ''),
 'D6': ('LED_ARM via 1k from 3.3 V', '0603 yellow, Vf 2.4 V [LCSC]', 'OK', ''),
 'D10': ('AOUT 0-10.03 V', 'VRWM 12 V, VBR 13.3-14.7 V, IR 1 uA [LCSC]', 'OK', 'Cathode on AOUT (pin 1 = K) per schematic.'),
 'D11': ('GATE_OUT high = +12V_L 12.3-13.5 V', 'VRWM 15 V [LCSC]', 'OK', 'Margin ~1.5 V to standoff at light load (EVISUN envelope +10 % at 10 % load [DS p3]) [est].'),
 'D20': ('RS-422 pairs, 0-5 V', '-7/+12 V TVS [LCSC PSM712-LF-T7]', 'OK', 'D24 (Z) not fitted: matches spec.'),
 'D51': ('Anti-parallel across field LED strings, reverse <=4.2 V', '75 V, 150 mA [LCSC]', 'OK', 'Maker ST(Semtech) SOD-123 (EasyEDA calls it SOD-123F).'),
 'F1': ('+24V_IN to +24V_F, 0.09-0.16 A run [est]', '1 A, 63 V DC, 50 A IR [LCSC]', 'OK', 'Hot-plug I2t est. ~0.008 A2s vs 0.0423 A2s melting [LCSC].'),
 'J1': ('24 V in', '300 V, 15 A, 5.08 mm, RA header [LCSC]', 'OK', 'Mating plug (KF2EDGK-5.08-2P) not in BOM: order separately.'),
 'J2': ('DB-25 to head', 'Female, right angle, 25P [LCSC]', 'OK', 'LCSC stock 5 (JLC 530).'),
 'J3': ('Laser terminal', '300 V, 8 A, 3.81 mm [LCSC]', 'OK', 'Mating plug not in BOM.'),
 'J4': ('Field inputs, <=30 V', '300 V, 8 A, 3.81 mm [LCSC]', 'OK', 'Mating plug not in BOM.'),
 'J9': ('BTN_RC/GND (panel RESET)', '1x2 2.54 mm straight header [LCSC]', 'OK', 'Shares C492401 with JP1/JP2: same part fits all three rows. Shunts and panel lead not in BOM.'),
 'JP1': ('SERVICE/GND', 'same header', 'OK', 'Fitted header, no shunt (=normal mode).'),
 'JP2': ('DW_JP/DW_RC', 'same header', 'OK', 'Fitted header, no shunt (=T_max ~100 ms).'),
 'L1': ('BUCK_SW to +5V; peak ~0.66 A run [est]', '33 uH +-20 %, Irated 1.45 A, Isat 1.65 A, DCR 137 mOhm [JLC]', 'OK, re-order risk', 'LM5164 peak limit 1.25-1.75 A [DS TI p6]: overload only can reach Isat. LCSC product page "Page Not Found" 2026-12-23 (delisted); JLC stock 1621.'),
 'PS1': ('+5V -> +5V_H (~95 mA, ~47 % load [est])', '1 W, 200 mA, 1000 VDC, Vin 4.5-5.5 V [DS RLT p1-2]', 'OK', 'RLT brand (not MORNSUN). Pins 1 -Vin, 2 +Vin, 3 0V, 4 +Vo [DS RLT p3]: matches schematic (1 GND, 2 +5V, 3 GND_H, 4 +5V_H).'),
 'PS2': ('+5V -> +12V_L (~32-44 mA, 40-52 % load [est])', '1 W, 84 mA, 1500 VDC/1 min, Cload max 560 uF [DS EVISUN p1-2]', 'OK', 'EVISUN brand. Pins 1 -Vin, 2 +Vin, 3 -Vout, 4 +Vout [DS EVISUN p4]: matches schematic.'),
 'Q1': ('NARM gate 0/5 V; OPA_IN, ARM_L drains <=5 V', '60 V, VGS(th) <=2.5 V, RDS(on) 5 Ohm at 10 V [LCSC]', 'OK', 'Clamp leaves ~<=20 mV at OPA_IN -> <=80 mV at AOUT [est].'),
 'R1': ('R1 +5V-FB; R3 RON pin (<=5.5 V)', '0603 1 % 100 mW 75 V [LCSC]', 'OK', '<1 mW.'),
 'R2': ('FB to GND (1.2 V)', '1 % [LCSC]', 'OK', 'Shares C25804 with "10k": 1 % met.'),
 'R4': ('R4 +24V-EN (<=26 V; ~82 V during a 93.6 V clamp); R61 U52 timing', '1 % 0603, 75 V working, 150 V overload [LCSC, DS UNI-ROYAL]', 'OK', 'Shares C25803 with "100k": 1 % met. Surge exceeds 75 V working briefly, within 150 V overload.'),
 'R5': ('EN to GND (<=3.6 V)', '1 % [LCSC FOJAN]', 'OK', 'FOJAN data sheet is image-only; parameters from LCSC.'),
 'R6': ('R6 SW-RR (<=1.3 mW; ~88 V peak in surge); R8,R9,R30 pull-downs', '0603 1 % [LCSC]', 'OK', ''),
 'R7': ('LED current (~1 mA)', '0603 1 % [LCSC]', 'OK', ''),
 'R10': ('U10 timing, +3V3', '1 % 100 ppm [LCSC YAGEO RC]', 'OK', ''),
 'R11': ('pull-ups/pull-downs at 3.3-5 V, R35 GATE_OUT pull-down (15.6 mW)', '0603 1 % [LCSC]', 'OK', ''),
 'R12': ('6N137 LED series, ~10-13 mA', '0603 100 mW [LCSC]', 'OK', '<=25 mW.'),
 'R14': ('LED/readback 1k; R18 +5V_H bleeder (25-30 mW); R31,R32 pull-ups (25 mW when low)', '0603 100 mW [LCSC]', 'OK', ''),
 'R16': ('AUX series (J7 not fitted)', '0603 [LCSC]', 'OK', 'LCSC stock 0; JLC basic stock 647467.'),
 'R20': ('STATUS termination 120 Ohm across ST_P/ST_N', '0603 100 mW [LCSC]', 'OK, next rev', 'Head driver VOD 2-3.5 V -> 33-102 mW [est] vs 100 mW at 70 C: use 0805/1206 in rev A1.'),
 'R21': ('Fail-safe bias, 2.2 mA', '0603 [LCSC]', 'OK', '3.4 mW idle; <=37 mW with the head driving.'),
 'R23': ('GND_H to CHASSIS bleeder', '0805 1 % 125 mW, 150 V working [LCSC]', 'OK, next rev', 'C32 is rated 1 kV but R23 only 150 V working/300 V overload [DS UNI-ROYAL]: a hipot or ESD event lands on R23. Fine for SELV.'),
 'R24': ('LED current', '0603 1 % [LCSC]', 'OK', ''),
 'R26': ('DAC_OUT-OPA_IN; <=6.3 mW when clamped', '0.1 % 25 ppm thin film [LCSC YAGEO RT]', 'OK', 'RT0603BRD071KL: B=0.1 %, D=25 ppm [DS YAGEO RT p2].'),
 'R27': ('Gain resistor', '0.1 % 25 ppm [LCSC]', 'OK', 'Gain 1+30.1/10.0 = 4.01 -> 10.03 V FS. LCSC stock 8700.'),
 'R28': ('Gain resistor', '0.1 % 25 ppm [LCSC]', 'OK', ''),
 'R29': ('OPA_OUT-AOUT, 1 mA load', '0603 100 mW [LCSC]', 'OK, next rev', 'AOUT shorted while armed: OPA197 65 mA [LCSC] -> 0.21 W in R29 (2x rating) [est].'),
 'R34': ('GATE_DRV_L-GATE_OUT, ~7 mA', '0603 100 mW [LCSC]', 'OK, next rev', 'GATE_OUT shorted while gate on: ~1.4-1.8 W [est]; R34 fails open (gate off: fail-safe). UCC27517 DC out 0.3 A max [DS TI p5].'),
 'R36': ('GATE LED from 12.5 V', '0603 100 mW [LCSC]', 'OK', '~24 mW.'),
 'R37': ('GND-CHASSIS_E tie', '0 Ohm 0805 [LCSC]', 'OK', ''),
 'R38': ('U12 timing', '1 % [LCSC]', 'OK', ''),
 'R41': ('FIN1-3 24-28.8 V (30 V max)', '1206 250 mW 200 V 1 % [LCSC]', 'OK', '0.13-0.15 W at 28.8-30 V (52-60 % of rating) [est].'),
 'R44': ('FIN4 3.3-5 V logic', '1206 250 mW 1 % [LCSC YAGEO RC]', 'OK', '31-39 mW at 5-5.5 V. A 24 V miswire would put 1.1 W in R44: label J4 pin 4 [est].'),
 'R60': ('U51 timing', '1 % [LCSC FOJAN]', 'OK', ''),
 'SW2': ('BTN_RC to GND, 0.33 mA', '12 V 50 mA [LCSC]', 'OK', ''),
 'U1': ('VIN = +24V', '6-100 V, 1 A; VIN abs max 100 V [DS TI p4]', 'OK', ''),
 'U10': ('3.3 V one-shots', '1.65-5.5 V [JLC]', 'OK', 'K: typ 1.0, max 1.05 at 0.1 uF; max 1.10 at 0.01 uF; no minimum given [DS Nexperia Rev 8 p8-9].'),
 'U11': ('3.3 V logic', '1.65-5.5 V [LCSC]', 'OK', ''),
 'U20': ('VCC +5V_L', '4.5-5.5 V, 5 kV/us CMTI [LCSC]', 'OK', 'CMTI note already in spec (rev A1).'),
 'U22': ('+12V_L in (12.3-13.5 V), 32-44 mA out [thermal model]', 'VI max 35 V, 100 mA; Pd 400 mW (SOT-89), TJ -20..120 C [DS UMW 78Lxx Jan 2025 p2]', 'OK, next rev', 'Model puts 0.31-0.41 W in it, at the UMW Pd rating; model TJ 79.5-95.6 C was checked against 125 C, UMW gives 120 C. Rev A1: dropping resistor (spec already suggests).'),
 'U23': ('3.3 V / 5 V sides', '3 fwd + 1 rev, default LOW, 2.375-5.5 V [LCSC]', 'OK', ''),
 'U24': ('+5V_L', '2.7-5.5 V, power-on reset to 0 V [DS TI p1, p17]', 'OK', ''),
 'U25': ('+5V_L in', '2.55-5.5 V in, 2.5 V +-0.2 % [LCSC]', 'OK', ''),
 'U26': ('+12V_L', '4.5-36 V RRIO [LCSC]', 'OK', ''),
 'U27': ('VDD +12V_L', 'VDD 4.5-18 V (abs max 20 V) [DS TI p5]', 'OK', ''),
 'U30': ('+5V_H in, 3.3 V/~95 mA out', '15 V max in, 1 A [LCSC]', 'OK', 'Output cap: see C20.'),
 'U31': ('+3V3 / +3V3_H', '4 fwd, default HIGH [LCSC]', 'OK', 'As spec.'),
 'U32': ('+3V3 / +3V3_H', '1 fwd + 1 rev, default HIGH, 3.75 kVrms [LCSC]', 'OK', 'Spec section 8 says "5 kVrms isolators": U32 is 3.75 kVrms (doc only).'),
 'U33': ('+3V3_H', '3.3 V transceiver [LCSC]', 'OK', 'U37 (Z) not fitted: matches spec.'),
 'U41': ('Field LED 3.4-5.6 mA', 'CTR rank A 80-160 % at 5 mA [DS Everlight DPC-0000014 Rev 10 p3]', 'OK', 'Spec asks >=50 %.'),
 'U50': ('3.3 V logic', '1.65-5.5 V [LCSC]', 'OK, re-order risk', 'LCSC stock 0, JLC stock 3 (217 on 2026-12-17).'),
 'U53': ('3.3 V logic', 'Schmitt, 1.65-5.5 V [LCSC]', 'OK', ''),
 'U55': ('3.3 V logic', '3-input AND [LCSC]', 'OK', ''),
 'U56': ('3.3 V logic', 'D flip-flop with clear [LCSC]', 'OK', ''),
}
rows = []
for i, r in enumerate(bom, 2):
    refs = [x.strip() for x in r['Designator'].split(',')]
    c = r['LCSC Part #']; p = parts[c]; L = p.get('lcsc') or {}; J = p.get('jlc') or {}
    prm = L.get('params') or J.get('attrs') or {}
    keys = ('Resistance', 'Capacitance', 'Tolerance', 'Voltage Rating', 'Temperature Coefficient', 'Power(Watts)')
    kp = '; '.join(f'{k}={prm[k]}' for k in keys if prm.get(k))
    n = N.get(refs[0])
    if n is None:
        raise SystemExit(f'no verdict for row {i} {refs[0]}')
    shared = [x[0] for x in p['rows'] if x[1] != r['Designator']]
    rows.append({'csv_line': i, 'designators': r['Designator'], 'qty': len(refs), 'comment': r['Comment'],
                 'footprint': r['Footprint'], 'lcsc': c, 'mpn': L.get('productModel') or J.get('componentModelEn'),
                 'maker': L.get('brandNameEn') or J.get('componentBrandEn'),
                 'lcsc_package': L.get('encapStandard') or J.get('componentSpecificationEn'),
                 'lcsc_params': kp, 'jlc_type': {'base': 'basic', 'expand': 'extended'}.get(J.get('componentLibraryType'), J.get('componentLibraryType')),
                 'stock_lcsc_2026-12-23': L.get('stockNumber'), 'stock_jlc_2026-12-23': J.get('stockCount'),
                 'shares_lcsc_with': ' / '.join(shared), 'circuit': n[0], 'rating': n[1], 'verdict': n[2], 'notes': n[3]})
out.mkdir(parents=True, exist_ok=True)
with open(out / 'bom_verdicts.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), 'rows;', Counter(x['verdict'] for x in rows))
