#!/usr/bin/env python3
"""The data sheet numbers behind REPORT.md, typed in once here and written as two tables.

    python3 -I datasheet_tables.py <out dir>     # writes optocoupler_compare.csv and q2_candidates.csv

Every value was read from the document and page named beside it on 2026-12-25. Stock is in live_reads.csv.
"""
import csv
import os
import sys

L = "Lite-On 6N137-L series, DS70-2008-0035 Rev. D (2017-10-17)"      # printed page n/19 is PDF page n+1
E = "Everlight 6N137 EL26XX series, DPC-0000120 Rev. 8 (2018-07-20)"
L_URL = "https://datasheet.lcsc.com/datasheet/pdf/f541986eeb246b02868979a29d3adc38.pdf?productCode=C92651"
E_URL = "https://www.everlighteurope.com/custom/files/datasheets/DPC-0000120.pdf"

OPTO = [
    # quantity, Lite-On value, Lite-On page, Everlight value, Everlight page, on the board (calculated unless said)
    ("Common-mode immunity, output high, |CM_H| minimum", "10 kV/us min, 15 typ (V_CC 5 V, V_CM 1000 V, R_L 350 ohm, I_F 0 mA, 25 C; output stays above 2.0 V)", "9/19, note 7 on 10/19",
     "no value for the 6N137 (dashes; its row is at V_CM 10 V p-p); EL2601 5 kV/us at 50 V p-p; EL2611 10 kV/us at 400 V p-p", "4",
     "R_L is 1 kohm, not 350 ohm: 2.7 to 3.3 mA of pull-up at V_O = 2 V against 8.6 mA in the test, so the rated minimum is not carried over"),
    ("Common-mode immunity, output low, |CM_L| minimum", "10 kV/us min, 15 typ (same, I_F 10.0 mA; output stays below 0.8 V); Figure 3 says 7.5 mA", "9/19, note 8 on 10/19",
     "no value for the 6N137 (dashes; I_F 7.5 mA)", "4", "I_F 11.3 mA nominal, 7.4 mA at the low corner (6.7 mA with the 3.3 V rail at 3.0 V)"),
    ("Pinout", "1 NC, 2 anode, 3 cathode, 4 NC, 5 GND, 6 V_O, 7 V_E, 8 V_CC", "1/19", "the same", "1", "same pads, same nets"),
    ("Input threshold current (LED current that switches the output low), maximum", "1.35 typ, 5 mA max (V_CC 5.5 V, V_O 0.6 V, I_OL above 13 mA; -40 to 85 C)", "7/19",
     "2.5 typ, 5 mA max", "3", "I_F is 1.48 times the limit at the low corner, 2.3 times nominally"),
    ("Recommended LED current", "on: 5 to 15 mA; off: 0 to 250 uA", "5/19", "no recommended-conditions table; switching is tested at 7.5 mA", "4",
     "6.7 to 15.2 mA over the corners; 0 when off (gate output low, no leakage path)"),
    ("LED forward voltage at 10 mA", "1.38 typ, 1.70 V max; -1.5 mV/C", "7/19", "1.4 typ, 1.8 V max; -1.8 mV/C", "3", "R12/R13 150 ohm from a 3.3 V gate output"),
    ("LED absolute maximum current", "20 mA average (transients to 50 mA for 50 ns); reverse 5 V", "4/19", "50 mA", "2", "15.2 mA at the highest corner"),
    ("Output low voltage, maximum", "0.4 typ, 0.60 V max (V_CC 5.5 V, I_F 5 mA, I_OL 13 mA; -40 to 85 C)", "7/19", "0.35 typ, 0.6 V max at 13 mA", "3", "sinks 5.3 mA at most (5.4 mA at U20)"),
    ("Output high leakage, maximum", "0.9 typ, 100 uA max (V_O 5.5 V, I_F 250 uA)", "7/19", "2.1 typ, 100 uA max", "3", "0.10 V across 1 kohm: the high level is at least 4.65 V"),
    ("Supply voltage", "recommended 2.7 to 3.6 V and 4.5 to 5.5 V; absolute maximum 7 V", "5/19, 4/19", "absolute maximum 7.0 V; no recommended table", "2", "+5V_L 4.75 to 5.25 V"),
    ("Supply current", "output high 6.1 typ, 10 mA max; output low 8.3 typ, 13 mA max", "7/19", "7 typ, 10 max; 9 typ, 13 mA max", "3", "the same limits"),
    ("Enable (pin 7)", "high 2.0 V to V_CC, low 0 to 0.8 V; high or open: the output follows the LED; low: output high. Current -0.6 typ, -1.6 mA max (high), -0.9 typ, -1.6 mA max (low). Absolute maximum V_CC + 0.5 V, 5 mA", "1/19, 4/19, 5/19, 7/19",
     "high 2.0 V min, low 0.8 V max; -0.6 typ, -1.6 mA max (high), -0.8 typ, -1.6 mA max (low). Absolute maximum 5.5 V and no more than 0.5 V above V_CC", "2, 3",
     "pins 7 and 8 tied to +5V_L: inside both"),
    ("Load resistor", "recommended 330 ohm to 4 kohm; fan-out 5 TTL loads at 1 kohm", "5/19", "tested at 350 ohm", "4", "1 kohm"),
    ("Output absolute maximums", "V_O 7 V, I_O 50 mA, output power 85 mW", "4/19", "V_O 7.0 V, I_O 50 mA", "2", "5.25 V, 5.4 mA, 3 mW"),
    ("Propagation delay, LED on to output low (t_PHL)", "25 min, 32 typ, 75 ns max at 25 C; 100 ns max -40 to 85 C (R_L 350 ohm, C_L 15 pF, I_F 7.5 mA)", "8/19", "35 typ, 75 ns max at 25 C", "4",
     "Figure 9 draws the typical t_PHL for 350 ohm, 1 kohm and 4 kohm as one curve"),
    ("Propagation delay, LED off to output high (t_PLH)", "25 min, 40 typ, 75 ns max at 25 C; 100 ns max -40 to 85 C", "8/19", "40 typ, 75 ns max at 25 C", "4",
     "Figure 9 draws the typical t_PLH for 350 ohm and 1 kohm as one curve (4 kohm is slower)"),
    ("Pulse width distortion, rise, fall", "8 ns typ; rise 22 ns, fall 6.9 ns typ; skew 40 ns max", "8/19", "5 typ, 35 ns max; rise 40 ns, fall 10 ns typ", "4", ""),
    ("Operating temperature", "-40 to +85 C", "4/19", "", "", "0 to 70 C asked for"),
    ("Package, surface-mount lead form", "body 9.68 +/- 0.5 x 6.5 +/- 0.5 mm, lead span 10.16 +/- 0.3, foot 1.0 +/- 0.25, lead width 1.2 +/- 0.1, pitch 2.54 +/- 0.25, height 3.5 +/- 0.5, standoff 0.35 +/- 0.25", "2/19",
     "body 9.76 +/- 0.30 x 6.60 +/- 0.30 mm, lead span 10.3 max, foot 0.6 min, pitch 2.54", "11", "board pads 2.00 x 1.78 mm centered 4.765 mm from the center line, pitch 2.54"),
    ("Recommended pads", "1.3 mm (lead direction) x 1.5 mm, rows 9.0 mm apart center to center", "18/19", "1.83 x 1.71 mm, 11.07 mm over the outer edges", "12",
     "the board's pad reaches from 3.765 to 5.765 mm: it covers Lite-On's pad (3.85 to 5.15 mm) and the lead's foot (4.08 to 5.08 mm nominal)"),
]

Q2 = [
    # part, LCSC, document, link, page, min, typ, max, at, drift, I_DSS, V_GS max, limit a, limit b, note
    ("Nexperia BSS138P,215", "C75547", "Nexperia BSS138P product data sheet Rev. 1 (2010-11-02)",
     "https://datasheet.lcsc.com/datasheet/pdf/71c74064decd5164b463a019eca112b4.pdf?productCode=C75547 (LCSC's copy; https://assets.nexperia.com/documents/data-sheet/BSS138P.pdf refused the runner)",
     "Table 7 p. 6; Fig. 7 p. 7; Fig. 12 p. 8", "0.9", "1.2", "1.5", "250 uA, V_DS = V_GS, 25 C", "Fig. 12 minimum curve: 0.97 V at 0 C, 0.90 at 25 C, 0.76 at 70 C, 0.71 at 85 C; maximum 1.57 V at 0 C",
     "1 uA at 60 V, 25 C; 10 uA at 150 C", "+/-20 V", "yes", "yes: 47 uA at 0.60 V and 70 C against a limit of 222 uA", "THE PICK. Limit curves for the sub-threshold current are printed (Fig. 7)"),
    ("onsemi BSS138LT1G", "C82045", "onsemi BSS138LT1/D Rev. 15 (September 2026)", "https://www.onsemi.com/pdf/datasheet/bss138lt1-d.pdf", "p. 2", "0.85", "", "1.5", "1.0 mA",
     "not given as a limit", "0.1 uA at 25 V, 0.5 uA at 50 V, 5 uA at 150 C", "+/-20 V", "yes", "no margin hot: about 206 uA at 0.60 V and 70 C",
     "LCSC's copy for C82045 is Rev. 8 (July 2013), which gives 0.5 V minimum: https://datasheet.lcsc.com/datasheet/pdf/7f2d773fd4284d558538ebc799c27c6e.pdf?productCode=C82045"),
    ("Diodes BSS138-7-F", "C40912", "Diodes Incorporated BSS138, DS30144 Rev. 25-2 (June 2024)", "https://www.diodes.com/assets/Datasheets/BSS138.pdf", "p. 2", "0.5", "1.2", "1.5", "250 uA",
     "not given as a limit", "0.5 uA at 50 V", "+/-20 V", "yes", "no: the minimum threshold (0.5 V) is below the optocoupler's 0.60 V", ""),
    ("onsemi BSS138", "C52895", "onsemi BSS138/D Rev. 7 (April 2024)", "https://www.onsemi.com/pdf/datasheet/bss138-d.pdf", "p. 2", "0.8", "1.3", "1.5", "1 mA",
     "-2 mV/C typical", "0.5 uA at 50 V, 5 uA at 125 C, 100 nA at 30 V", "+/-20 V", "yes", "no margin hot: about 200 to 425 uA at 0.60 V and 70 C", ""),
    ("onsemi BSS138K", "C255592", "onsemi BSS138K/D Rev. 2 (March 2022)", "https://www.onsemi.com/pdf/datasheet/bss138k-d.pdf", "p. 2", "0.6", "", "1.2", "250 uA",
     "", "", "+/-12 V", "yes", "no: 250 uA at 0.60 V already at 25 C", "gate protected by a Zener pair"),
    ("Infineon BSS138N H6327", "C94638", "Infineon BSS138N Rev. 2.86", "https://www.infineon.com/dgdl/Infineon-BSS138N-DS-v02_86-en.pdf?fileId=db3a304330f68606013104ea15af2bb3", "p. 2", "0.6", "1.0", "1.4", "26 uA",
     "", "0.1 uA at 60 V", "+/-20 V", "yes", "no margin hot: about 200 uA at 0.60 V and 70 C", "its JLC footprint is the 2N7002's"),
    ("Nexperia BSS138BK,215; BSS138AKA; BSS138AK-Q; ROHM BSS138BKT116; onsemi BSS138LT3G", "C282529; C549756; C28355062; C3289984; C83790", "not read", "", "", "", "", "", "", "", "", "", "", "",
     "1,435, 2,077, 4,972, 8,780 and 24,653 in stock; not needed for the pick"),
]


def main():
    out = sys.argv[1]
    with open(os.path.join(out, "optocoupler_compare.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["quantity", "lite_on_6N137S_L (data sheet)", "lite_on_page", "everlight_6N137S (data sheet)", "everlight_page", "on_the_board (calculated)"])
        w.writerows(OPTO)
        w.writerow(["documents", L + ", LCSC's copy " + L_URL + " ; Lite-On's own site serves Rev. C (2016-04-19): "
                    "https://optoelectronics.liteon.com/upload/download/DS70-2008-0035/6N137-L%20series.PDF", "", E + ", " + E_URL, "", ""])
    with open(os.path.join(out, "q2_candidates.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["part", "lcsc", "document", "link", "page", "vgs_th_min_V", "vgs_th_typ_V", "vgs_th_max_V", "threshold_test_current", "threshold_drift",
                    "i_dss", "v_gs_max", "limit_a_max_1.5V", "limit_b_off_at_0.60V_hot (calculated)", "note"])
        w.writerows(Q2)
    print("wrote optocoupler_compare.csv (%d rows) and q2_candidates.csv (%d rows)" % (len(OPTO) + 1, len(Q2)))


if __name__ == "__main__":
    main()
