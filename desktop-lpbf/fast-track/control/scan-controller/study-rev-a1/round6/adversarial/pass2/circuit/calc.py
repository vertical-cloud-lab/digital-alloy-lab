"""Pass 2 (circuit): hand calculations behind REPORT.md. Every number printed is calculated from data sheet values
(TI UCC5304 SLUSDV5B, UCC27517 SLUSAY4D) and the design's resistor values; none is measured.
python3 calc.py > calc_out.txt"""
import itertools


def par(*r):
    return 1.0 / sum(1.0 / x for x in r)


def corners(nom, tol):
    return (nom * (1 - tol), nom * (1 + tol))


R12, R39, R31, R33 = 2200.0, 10000.0, 10000.0, 4700.0
RIN20 = (140e3, 200e3, 1e12)      # U20 IN pull-down, 200k typical; 0.7x to open
RIN27 = (161e3, 230e3, 1e12)      # U27 IN+ pull-down, 230k typical

# 1. dividers (re-derived, 1 % resistors)
gi = [par(b, c) / (a + par(b, c)) for a in corners(R12, .01) for b in corners(R39, .01) for c in RIN20]
gl = [par(b, c) / (a + par(b, c)) for a in corners(R31, .01) for b in corners(R33, .01) for c in RIN27]
print(f"GATE_IN/GATE_FINAL {min(gi):.4f} to {max(gi):.4f}; GATE_L/U20 OUT {min(gl):.4f} to {max(gl):.4f}")
print(f"  window 0.74-0.88: {0.74*3.10:.2f} V for a request from U57 at 3.135 V (needs > 2.0); "
      f"{0.88*1.65:.2f} V from a 1.65 V rail (needs < 1.6)")
print(f"  window 0.27-0.36: {0.27*11.0:.2f} V at 11.0 V (needs > 2.4); {0.36*2.1:.3f} V from the 2.1 V clamp (needs < 1.0)")

# 2. step 7b: GATE_IN with the 470 ohm from +3V3, U57 low
for v in (3.135, 3.3):
    vals = []
    for r470, a, b, c in itertools.product(corners(470, .01), corners(R12, .01), corners(R39, .01), RIN20):
        p = par(a, b, c)
        vals.append(v * p / (r470 + p))
    print(f"step 7b GATE_IN at +3V3 = {v} V: {min(vals):.3f} to {max(vals):.3f} V (text: '2.5 V or more ... down to 3.135 V')")

# 3. step 4 preset loads: +5V_L reached against U22's current limit (78L05 short-circuit current varies by maker)
board = 0.020   # A, the board's own +5V_L load (round 4's text: 20 to 40 mA)
for ilim in (0.10, 0.14, 0.20, 0.25):
    out = []
    for r in (30.0, 18.0, 10.0):
        v_reg = 5.0
        if v_reg / r + board <= ilim:
            out.append(f"{r:.0f} ohm -> 5.0 V (U22 still regulating)")
        else:
            out.append(f"{r:.0f} ohm -> {(ilim - board) * r:.1f} V")
    print(f"step 4, U22 limit {ilim*1000:.0f} mA: " + "; ".join(out))

# 4. pass-rule margins against a scope's DC gain accuracy (typical bench scopes: +-3 % of full scale, 8 divisions)
for what, edge, dsmin, vdiv in (("step 2 lockout run, +12V_L", 4.7, 4.7, 2.0),
                                 ("step 3b lockout run, +3V3", 2.35, 2.35, 0.5),
                                 ("NARM rule band edge, +5V_L", 3.5, 3.6, 1.0),
                                 ("NARM rule band edge, +5V_L", 4.6, 4.5, 1.0)):
    err = 0.03 * 8 * vdiv
    print(f"{what}: rule edge {edge} V, data sheet edge {dsmin} V, margin {abs(edge-dsmin):.2f} V; "
          f"scope error at {vdiv} V/div up to +-{err:.2f} V")

# 5. latent count in ROUNDS.md "What got worse"
new_parts, margins_listed, from_dangerous, q2_gone, r33_short = 8, 8, 1, 4, 1
print(f"latent: 88 + {new_parts} + {margins_listed} + {from_dangerous} - {q2_gone} - {r33_short} = "
      f"{88 + new_parts + margins_listed + from_dangerous - q2_gone - r33_short} (text says 'Seven': 88+8+7+1-4-1 = 99)")

# 6. U20 pins 5 and 6 both open (a double fault; estimate): the output die's supply current returns through
#    OUT -> R31 -> R33 (14.7 kohm). If the die settles near its own lockout (4.7-5.6 V across it) drawing I:
for i_die in (0.3e-3, 0.5e-3, 0.8e-3):
    vss = min(12.0 - 4.7, i_die * 14.7e3 + 0.6)
    print(f"U20 VSS open, die current {i_die*1e3:.1f} mA: OUT about {vss-0.6:.1f} V, GATE_L about {(vss-0.6)*0.315:.2f} V "
          f"(U27 reads high above 2.2 V typ, 2.4 V max; bench rule 0.8 V)")
