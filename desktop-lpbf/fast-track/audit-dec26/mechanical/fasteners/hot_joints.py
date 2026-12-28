"""FT-1 fastener audit (Dec 26-28): heated joints. My own spring model, not schedule.py.

A screw clamped cold with preload F0 is heated with its joint. The clamped stack and the screw grow by different
amounts; the mismatch d = sum(alpha_i * L_i * dT_i) - alpha_s * L_grip * dT_s is shared by the screw and the stack as
two springs in series: dF = d / (1/k_s + 1/k_c).  k_s = E_s * A_s / (L_grip + 0.4 d + 0.4 d);  k_c: Shigley's
30 degree pressure-cone frusta for a plate stack, or E * A / L for a sleeve (the Macor standoff).
Cold preload from T = F * [P/(2 pi) + 0.577 * mu * d2 + mu * Dkm / 2]  (VDI 2230 short form, ISO 68-1 thread).
Numbers: 316 E 193 GPa cold, about 180 GPa at 200 C, alpha 16.5e-6 /K; 6061 E 69 GPa cold, about 62 GPa at 200 C,
alpha 23.6e-6 /K; Macor E 66.9 GPa, alpha 9.3e-6 /K (Corning); A4-70 Rp0.2 450 MPa cold, about 0.8 x at 200 C;
6061-T6 shear ultimate 207 MPa cold, taken as 115 MPa at 200 C (long exposure).
"""
import csv, math

def thread(d, P):
    d2 = d - 0.6495 * P; d3 = d - 1.2269 * P
    return d2, d3, math.pi / 4 * ((d2 + d3) / 2) ** 2

def preload(T_Nm, d, P, dkm, mu, cone=False):
    d2, _, _ = thread(d, P)
    head = mu * dkm / 2 / (math.sin(math.radians(45)) if cone else 1.0)
    return T_Nm * 1e3 / (P / (2 * math.pi) + 0.5774 * mu * d2 + head)          # N

def k_frusta(E, dh, dw, L):
    t = math.tan(math.radians(30))
    return math.pi * E * dh * t / (2 * math.log(((L * t + dw - dh) * (dw + dh)) / ((L * t + dw + dh) * (dw - dh))))

def strip_internal(d, P, Le, tau):
    D2 = d - 0.6495 * P
    return tau * math.pi * d * max(Le - P, 0) * (0.5 + 0.57735 * (d - D2) / P)   # one pitch taken off for run-in

J = [  # id, screw, d, P, dkm, cone, torque, stack [(alpha, L, dT)], dT_screw, k_c spec, engagement, note
    dict(id="SUB40 / SUB25", screw="M2 x 8 flat head 316", d=2.0, P=0.4, dkm=3.0, cone=True, T=0.15,
         stack=[(23.6e-6, 6.0, 180)], dTs=180, kc=("frusta", 62e3, 2.4, 3.6, 6.0), Le=2.0,
         note="6.0 mm 6061 disc; 2.0 mm of thread in the heater plate"),
    dict(id="T3-SUB", screw="M3 x 25 SHCS 316", d=3.0, P=0.5, dkm=4.45, cone=False, T=0.45,
         stack=[(23.6e-6, 20.6, 180)], dTs=180, kc=("frusta", 62e3, 3.4, 5.5, 20.6), Le=4.0,
         note="20.6 mm of the 6061 heater plate under the head; MK-26 tapped M3 x 4"),
    dict(id="MK11A", screw="M3 x 14 SHCS 316", d=3.0, P=0.5, dkm=4.45, cone=False, T=0.45,
         stack=[(23.6e-6, 8.6, 180)], dTs=180, kc=("frusta", 62e3, 3.4, 5.5, 8.6), Le=5.4,
         note="nozzle 12.0 less a 3.4 c'bore = 8.6 mm of 6061; 5.4 mm in the well block"),
    dict(id="MK03-STANDOFF (with the right M3 x 25)", screw="M3 x 25 SHCS 316", d=3.0, P=0.5, dkm=4.45, cone=False, T=0.35,
         stack=[(23.6e-6, 6.6, 30), (9.3e-6, 12.7, 100)], dTs=90, kc=("series", [(62e3, 3.4, 5.5, 6.6)], (66.9e3, 7.94, 3.4, 12.7)), Le=5.7,
         note="deck about 50 C, Macor 50-200 C (mean +100 K), screw mean +90 K: an assumption; with the screw at +60 K the loss halves"),
]
rows = []
for j in J:
    d2, d3, As = thread(j["d"], j["P"])
    Lg = sum(L for _, L, _ in j["stack"])
    ks = 180e3 * As / (Lg + 0.8 * j["d"])
    if j["kc"][0] == "frusta":
        _, E, dh, dw, L = j["kc"]; kc = k_frusta(E, dh, dw, L)
    else:
        (E1, dh1, dw1, L1), (E2, od, idd, L2) = j["kc"][1][0], j["kc"][2]
        kc = 1 / (1 / k_frusta(E1, dh1, dw1, 2 * L1) + L2 / (E2 * math.pi / 4 * (od ** 2 - idd ** 2)))
    delta = sum(a * L * dT for a, L, dT in j["stack"]) - 16.5e-6 * Lg * j["dTs"]
    dF = delta / (1 / ks + 1 / kc)
    for mu, cond in ((0.12, "schedule's mu 0.12"), (0.08, "anti-seize, mu 0.08"), (0.25, "dry stainless, mu 0.25")):
        F0 = preload(j["T"], j["d"], j["P"], j["dkm"], mu, j["cone"])
        Fh = max(F0 + dF, 0.0)
        hot_proof = 0.8 * 450 * As
        strip = strip_internal(j["d"], j["P"], j["Le"], 115.0)
        rows.append(dict(joint=j["id"], screw=j["screw"], torque_Nm=j["T"], thread_condition=cond,
                         cold_preload_kN=round(F0 / 1e3, 2), mismatch_um=round(delta * 1e3, 1),
                         thermal_change_kN=round(dF / 1e3, 2), hot_preload_kN=round(Fh / 1e3, 2),
                         hot_stress_over_hot_proof=round(Fh / hot_proof, 2),
                         hot_thread_strip_factor=round(strip / Fh, 2) if Fh > 0 else "",
                         note=j["note"]))
with open("hot-joints.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    print(f"{r['joint'][:38]:38s} {r['thread_condition'][:22]:22s} cold {r['cold_preload_kN']:5.2f} kN  mismatch {r['mismatch_um']:6.1f} um  "
          f"dF {r['thermal_change_kN']:+5.2f}  hot {r['hot_preload_kN']:5.2f} kN  /proof {r['hot_stress_over_hot_proof']:4.2f}  strip x{r['hot_thread_strip_factor']}")
