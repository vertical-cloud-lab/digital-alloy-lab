"""Forced response of the spring-joint model (frame_beam_model.py), modal superposition, damping ratio zeta on every
mode (default 2 %: bolted T-slot frames ring at roughly 1-3 %, an assumption). Also the bench's own sway (portal
estimate) and the joint loads at 1 g. Usage: python forced_response.py  -> results_forced.json"""
import json
import math
import numpy as np
import scipy.linalg as sla
import frame_beam_model as F

ZETA, NM = 0.02, 40
SEC = F.sections()
out = {}
for label, kw in (("as drawn (g3), spring joints 3 kN m/rad", dict(case="spring")),
                  ("soft end (1 kN m/rad, 10 kN/mm, pivots 5 kN/mm)", dict(case="spring", kb=1e6, kt_b=1e4, kt_piv=5e3))):
    m, N = F.build(**kw)
    K, M, T = m.assemble(SEC)
    Kr, Mr = T.T @ K @ T, T.T @ M @ T
    w2, V = sla.eigh(Kr, Mr, subset_by_index=[0, NM - 1])
    wn = np.sqrt(w2)
    U = T @ V
    hn, bn = N["head"], N["box"]
    rel = np.array([(F.body_at(U[:, k], m, hn, F.FOCUS) - F.body_at(U[:, k], m, bn, F.FOCUS)) for k in range(NM)])   # NM x 3
    n = K.shape[0]

    def frf(Ffull, freqs):
        g = U.T @ Ffull                                   # modal forces (mass-normalized modes)
        res = []
        for f in freqs:
            w = 2 * np.pi * f
            q = g / (wn ** 2 - w ** 2 + 2j * ZETA * wn * w)
            r = (rel * q[:, None]).sum(axis=0)
            res.append(float(np.linalg.norm(np.abs(r[:2]))))
        return res

    freqs = [5, 10, 15, 20, 25, float(wn[0] / 2 / np.pi), float(wn[1] / 2 / np.pi), 33.3, 40, float(wn[2] / 2 / np.pi), 58, 100]
    d = dict(modes=[round(float(x) / 2 / np.pi, 1) for x in wn[:8]], freqs=[round(f, 1) for f in freqs])
    print(f"\n== {label}: modes {d['modes']}")
    print("   f (Hz):            " + " ".join(f"{f:7.1f}" for f in freqs))
    # base acceleration 1 mm/s2 in x, y, z -> spot-against-bed, micrometers
    for ax, name in enumerate("xyz"):
        r = np.zeros(n)
        r[ax::6] = 1.0
        h = frf(-(M @ r) * 1.0, freqs)                    # N per (mm/s2) in t-mm-s units
        d[f"base_acc_{name}_um_per_mm_s2"] = [round(v * 1e3, 4) for v in h]
        print(f"   base acc {name}, um per mm/s2: " + " ".join(f"{v * 1e3:7.4f}" for v in h))
    # 1 N on the box (fan on its back wall, recoater reaction), 1 N m on the head (galvo reaction)
    for node, nm_ in ((bn, "box"), (hn, "head")):
        for ax, name in enumerate("xyz"):
            Ff = np.zeros(n)
            Ff[6 * node + ax] = 1.0
            h = frf(Ff, freqs)
            d[f"force_{nm_}_{name}_um_per_N"] = [round(v * 1e3, 4) for v in h]
            print(f"   1 N on the {nm_} in {name}, um:  " + " ".join(f"{v * 1e3:7.4f}" for v in h))
    for ax, name in enumerate("xyz"):
        Ff = np.zeros(n)
        Ff[6 * hn + 3 + ax] = 1000.0                      # 1 N m
        h = frf(Ff, freqs)
        d[f"moment_head_{name}_um_per_Nm"] = [round(v * 1e3, 4) for v in h]
        print(f"   1 N m on the head about {name}, um: " + " ".join(f"{v * 1e3:7.4f}" for v in h))
    # impulse on the box in x (recoater stop): peak spot-against-bed per N s, sum of modal amplitudes (upper bound)
    Ff = np.zeros(n)
    Ff[6 * bn + 0] = 1.0
    g = U.T @ Ff
    amp = np.abs(rel[:, 0] * g / wn)                       # mm per N s, each mode
    d["impulse_box_x_um_per_Ns"] = dict(first_mode=round(float(amp[0]) * 1e3, 2), sum=round(float(amp.sum()) * 1e3, 2),
                                         decay_s_to_1e=round(float(1 / (ZETA * wn[0])), 3))
    print(f"   impulse on the box in x: {amp[0] * 1e3:.2f} um per N s in mode 1, {amp.sum() * 1e3:.2f} summed; 1/e in {1 / (ZETA * wn[0]):.2f} s")
    # static stiffness at the head
    Kinv = np.linalg.solve(Kr, T.T)
    for ax, name in enumerate("xyz"):
        Ff = np.zeros(n); Ff[6 * hn + ax] = 1.0
        u = T @ (Kinv @ Ff)
        d[f"k_head_{name}_N_per_um"] = round(float(1e-3 / u[6 * hn + ax]), 3)
    print("   static stiffness at the head (N/um): ", {k: v for k, v in d.items() if k.startswith("k_head")})
    out[label] = d

# ---- the bench's own sway: four 2 in. square 14 ga legs as a portal ----
b, t, E = 50.8, 1.905, 200e3
I = (b ** 4 - (b - 2 * t) ** 4) / 12
Lleg = 36 * 25.4 - 44.45 - 25.4 - 6.35 - 50.8              # floor to the apron's underside, less leveler and foot plate
kff, kpf = 4 * 12 * E * I / Lleg ** 3, 4 * 3 * E * I / Lleg ** 3
top = 1828.8 * 914.4 * 44.45 * 705e-9                      # kg, maple at 705 kg/m3
bench = dict(I_leg_mm4=round(I), L_leg_mm=round(Lleg, 1), k_fixed_fixed_N_mm=round(kff), k_pinned_base_N_mm=round(kpf), top_kg=round(top, 1))
for load in (60, 80, 190):
    mtot = top + 12.0 + load                               # + aprons and half the legs (est. 12 kg)
    bench[f"sway_Hz_with_{load}kg"] = [round(math.sqrt(kpf * 1e3 / mtot) / 2 / math.pi, 1), round(math.sqrt(kff * 1e3 / mtot) / 2 / math.pi, 1)]
# the top as a beam between the leg lines (1702 mm), top + two 2 x 1 in. aprons, a load at mid-length
EI = 12600 * 914.4 * 44.45 ** 3 / 12 + 2 * E * (25.4 * 50.8 ** 3 - (25.4 - 2 * t) * (50.8 - 2 * t) ** 3) / 12
kmid = 48 * EI / 1702.0 ** 3
bench["top_mid_span_k_N_mm"] = round(kmid)
bench["top_bounce_Hz_70kg"] = round(math.sqrt(kmid * 1e3 / (70 + 0.5 * top)) / 2 / math.pi, 1)
bench["D_along_grain_Nmm"] = round(12600 * 44.45 ** 3 / 12)
bench["D_across_grain_Nmm"] = round(1200 * 44.45 ** 3 / 12)
print("\nbench:", json.dumps(bench))
out["bench"] = bench
json.dump(out, open("results_forced.json", "w"), indent=1)
