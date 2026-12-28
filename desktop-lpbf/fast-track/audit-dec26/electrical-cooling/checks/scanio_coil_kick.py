"""Audit check (scan-controller connections): what the scan controller's IN2 sees when G-04's coil is switched off.

IN2 (J4 pin 2) is wired to X3:22, the switched + side of the trace-cell valve's coil (PR 506, wire 524-2). No diode
is drawn across that coil. When relay KA4's contact opens, the coil's current has two places to go: the opening
contact (it breaks over and arcs), and backward through the board's input (D52, then R42 = 4.7 kohm, a 1206 part).

Two bounds and one transient:
- lower bound on the peak: the contact gap can't break over under about 300 V (Paschen's minimum in air), so the
  node swings at least that far every time the valve is switched off;
- upper bound: if the contact held, all of the coil's current would go through R42: I x 4.7 kohm;
- transient for the "contact holds" case: coil L and R, stray C at the node, D52 + R42. Implicit Euler on the node
  voltage (the diode makes it stiff), with and without a diode across the coil.
Usage: python3 scanio_coil_kick.py <out json>
"""
import json, sys

V = 24.0
R42 = 4700.0            # round 6 design.py: R42, 4.7k, 1206
R42_V_WORK = 200.0      # 1206 thick film: maximum working voltage (typical data sheet value; overload 400 V)
C = 300e-12             # estimate: about 3 m of SJOOW 16/3 at 100 pF/m
PASCHEN_MIN = 300.0     # V, air, published minimum breakdown voltage of a small gap (about 330 V)

def transient(P_coil, L, diode, t_end=3e-3, dt=1e-8):
    R = V * V / P_coil
    i, v = V / R, V                # coil current, node voltage at the moment the contact opens
    g_in, g_d = 1.0 / R42, (1.0 / 0.05 if diode else 0.0)
    vmin, e42, t_over, t = v, 0.0, 0.0, 0.0
    while t < t_end:
        # implicit step for v: C dv/dt = g(v) - i, g(v) = (g_in + g_d) * (-0.7 - v) for v < -0.7, else 0
        g = g_in + g_d
        v_try = v - i / C * dt                           # no conduction
        if v_try < -0.7:                                 # conduction: solve C (vn - v)/dt = g (-0.7 - vn) - i
            v_new = (C / dt * v - 0.7 * g - i) / (C / dt + g)
            if v_new > -0.7:
                v_new = -0.7
        else:
            v_new = v_try
        v = v_new
        i = max(0.0, i + (v - i * R) / L * dt)
        i42 = max(0.0, (-0.7 - v) * g_in)
        e42 += i42 * i42 * R42 * dt
        if i42 * R42 > R42_V_WORK:
            t_over += dt
        vmin = min(vmin, v)
        t += dt
    return dict(coil_W=P_coil, L_H=L, diode_across_coil=diode, coil_current_A=round(V / R, 3),
                coil_energy_mJ=round(0.5 * L * (V / R) ** 2 * 1e3, 1), node_min_V=round(vmin, 1),
                peak_V_across_R42=round(max(0.0, -0.7 - vmin), 1), peak_W_in_R42=round(max(0.0, -0.7 - vmin) ** 2 / R42, 1),
                energy_in_R42_mJ=round(e42 * 1e3, 2), time_R42_over_200V_us=round(t_over * 1e6, 1))

# Coil power: 10 W, from AutomationDirect's cut sheet for S301YH16V8BD7 (GC Valves; "Power Rating 10W", 24 VDC,
# 18 mm DIN plug), the part the Jan 4 list buys for G-02, G-03 and G-04. The io-list says "about 10 W".
P_COIL = 10.0
rows = []
for L in (0.3, 1.0):                      # the coil's inductance is an estimate; both ends of a plausible range
    rows.append(transient(P_COIL, L, False))
    rows.append(transient(P_COIL, L, True))
rows.append(transient(24 * 0.009, 2.0, False))   # a 9 mA interface relay coil, for comparison
I = P_COIL / V
bounds = dict(coil_current_A=round(I, 3), upper_bound_V_if_the_contact_holds=round(I * R42 + 0.7, 0),
              upper_bound_peak_W_in_R42=round(I * I * R42, 0), lower_bound_V_contact_breaks_over=PASCHEN_MIN - V,
              R42_max_working_V=R42_V_WORK, slew_kV_per_us=round(I / C / 1e9, 2),
              time_to_200V_ns=round((200 + V) * C / I * 1e9, 0))
glow = []
import math
for L in (0.3, 1.0):      # the gap holds about 300 V (a glow discharge near Paschen's minimum), so the node sits at
    Rc = V * V / P_COIL   # 24 - 300 = -276 V until the coil's current is gone: L di/dt = v_node - i R
    v_node = -(PASCHEN_MIN - V)
    t = L / Rc * math.log(1.0 + V / -v_node)
    v42 = -v_node - 0.7
    glow.append(dict(L_H=L, node_V=v_node, time_ms=round(t * 1e3, 2), V_across_R42=round(v42, 1),
                     W_in_R42=round(v42 ** 2 / R42, 1), energy_in_R42_mJ=round(v42 ** 2 / R42 * t * 1e3, 1),
                     times_R42_working_V=round(v42 / R42_V_WORK, 2)))
json.dump(dict(transient_contact_holds=rows, contact_breaks_over_and_glows=glow, bounds=bounds),
          open(sys.argv[1], "w"), indent=1)
for g in glow:
    print(g)
for r in rows:
    print(r)
print(bounds)
