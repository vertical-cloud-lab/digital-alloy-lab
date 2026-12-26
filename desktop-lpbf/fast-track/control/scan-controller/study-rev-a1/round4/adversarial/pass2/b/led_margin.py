"""Calculated corners for U20/U21 LED current (Lite-On 6N137-L data sheet) and Q2 off-state, round 4.
Inputs (labeled): LVC VOH from TI SN74LVC1G08/1G11 tables (VCC 3.0 V: 2.4 V at -16 mA, 2.3 V at -24 mA; -40..85 C),
+3V3 3.2..3.4 V (assumed Pico 2 rail +/-3 %), R12/R13 150 ohm 1 %, Lite-On VF max 1.70 V at 10 mA 25 C, tempco -1.5 mV/C typ.
"""
r_out_worst = (3.0 - 2.4) / 16e-3          # ohm, from VOH table (data sheet, TI)
r_out_typ = 12.0                            # ohm, estimate for a typical LVC output at 3.3 V
def led(vcc, r_out, i_other, vf, r):
    # solve I = (vcc - (I + i_other) * r_out - vf) / r
    return (vcc - i_other * r_out - vf) / (r + r_out)
cases = {
  "U20 (GATE_FINAL also drives D5 via 1k: ~1.4 mA), worst: 3.2 V, VF 1.80 V (-40 C), 151.5 ohm":
      led(3.2, r_out_worst, 1.4e-3, 1.70 + 65 * 1.5e-3, 151.5),
  "U20 worst at 0 C (VF 1.74 V)": led(3.2, r_out_worst, 1.4e-3, 1.70 + 25 * 1.5e-3, 151.5),
  "U20 worst at 25 C (VF 1.70 V)": led(3.2, r_out_worst, 1.4e-3, 1.70, 151.5),
  "U21 (ARM also drives D6 via 1k ~1.3 mA + U13 + Pico input), worst at -40 C": led(3.2, r_out_worst, 1.3e-3, 1.80, 151.5),
  "highest: 3.4 V, typical output, VF 1.25 V (85 C, below typ 1.38 V), 148.5 ohm": led(3.4, r_out_typ, 1.4e-3, 1.25, 148.5),
}
for k, v in cases.items():
    print(f"{v*1e3:6.2f} mA  {k}")
print("data sheet: ITH max 5 mA (-40..85 C), IFH recommended 5..15 mA, IF abs max 20 mA (average)")
# U21 output low against Q2's threshold: VOL max 0.60 V at 13 mA (data sheet); board sinks (5.25-0.6)/990 A
print(f"U21 sink on board: {(5.25-0.6)/990*1e3:.2f} mA max (calculated); VOL spec 0.60 V max at 13 mA")
