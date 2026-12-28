#!/usr/bin/env python3
"""Box pressure while lasing, for the exhaust the Jan 4 list actually buys (consistency audit, finding C-07).

Two calculations:
  A. the repo's own model (fast_track.exhaust_budget on PR 294's head), run for three part sets: as drawn, PR 506's
     "bigger bores", and the parts on shop/out/jan4.csv (1/2 x 0.035 in. branches, 3/4 x 0.065 in. main, 5169K72
     housing with 1/2 in. ports, CB75);
  B. an independent estimate that does not use the repo's code: the as-ordered topology (two 1/2 in. lines, each out
     through its own bulkhead union, joined at a 3/4 in. tee outside), textbook loss coefficients, and the same two
     maker's figures the repo takes (CB75: 0.1 psi cracking; H13 media 250 Pa at 5.3 cm/s).

Usage: python3 exhaust_pressure.py /path/to/pr294/desktop-lpbf/fast-track
"""
import json, math, sys, pathlib

FT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/ft/294/desktop-lpbf/fast-track")
sys.path.insert(0, str(FT))
out = {}

# ---------------------------------------------------------------- A. the repo's model
import fast_track as F   # noqa: E402  (PR 294's file; imported read-only, main() is not called)

ORDERED = dict(branch_id=10.9, main_id=15.75, out_id=15.75, hepa_port_d=12.7)   # jan4.csv rows B0297, B0298, B0288
sets = {
    "as drawn, CB75": F.EXH_VARIANTS["as drawn, CB75 check valve"],
    "bigger bores, CB75 (PR 506, PR 517 assume this)": F.EXH_VARIANTS["bigger bores, CB75"],
    "as ordered on the Jan 4 list, CB75": dict(exh=ORDERED, check=F.CB75, check_name="CB75"),
}
A = {}
for name, var in sets.items():
    A[name] = {}
    for q in (27.0, 86.0):
        rows = F.exhaust_budget(var, q)
        clean = sum(r["dp_Pa"] for r in rows) / 100.0
        hepa = sum(r["dp_Pa"] for r in rows if r["element"].startswith("HEPA element")) / 100.0
        A[name][f"{q:g} L/min"] = dict(lasing_new_mbar=round(clean, 1),
                                       lasing_loaded_hepa_mbar=round(clean + (F.HEPA_LOADED - 1) * hepa, 1))
out["A_repo_model"] = A

# ---------------------------------------------------------------- B. independent estimate
P = 86_000.0                      # Pa, Provo (about 1,400 m)
T = 298.15
RHO = P * 0.039948 / (8.314 * T)  # argon, kg/m3
MU = 2.26e-5                      # Pa s, argon at 25 C


def area(d_mm): return math.pi * (d_mm / 1000.0) ** 2 / 4


def qdyn(v): return 0.5 * RHO * v * v


def f_darcy(re):
    return 64 / re if re < 2300 else 0.316 * re ** -0.25      # Blasius, smooth drawn tube


def estimate(q_lpm, branch_bore=10.9, stub_bore=7.75, bulkhead_bore=10.3, main_bore=15.75, hepa_port=12.7,
             media_cm2=(300.0, 800.0), crack_mbar=6.9, cv=5.0):
    Q = q_lpm / 60000.0
    parts = {}
    # collector slot 125 x 6 and the 25 x D3 baffle, as a sharp orifice plate (Cd 0.62)
    a_holes = 25 * area(3.0)
    parts["baffle (25 x D3, Cd 0.62)"] = qdyn(Q / (0.62 * a_holes))
    # each half of the flow: a 3/8 in. tube stub (bore 7.75 for 0.035 wall), then 1/2 in. tube, a bulkhead union, 0.6 m
    # of 1/2 in. tube with two bends outside, and the reducer into the 3/4 in. tee
    q2 = Q / 2
    v_s = q2 / area(stub_bore)
    parts["3/8 in. stubs at the collector (entry 0.5, 50 mm, exit 0.3)"] = (0.5 + f_darcy(RHO * v_s * stub_bore / 1000 / MU) * 50 / stub_bore + 0.3) * qdyn(v_s)
    v_b = q2 / area(branch_bore)
    re_b = RHO * v_b * branch_bore / 1000 / MU
    parts["1/2 in. lines (0.85 m each, 3 bends)"] = (f_darcy(re_b) * 850 / branch_bore + 3 * 0.4) * qdyn(v_b)
    v_k = q2 / area(bulkhead_bore)
    parts["bulkhead unions (bore 10.3, K 0.5)"] = 0.5 * qdyn(v_k)
    v_m = Q / area(main_bore)
    re_m = RHO * v_m * main_bore / 1000 / MU
    parts["tee (K 1.5 on the main) and 1.5 m of 3/4 in. main with 2 bends"] = (1.5 + f_darcy(re_m) * 1500 / main_bore + 2 * 0.4) * qdyn(v_m)
    v_h = Q / area(hepa_port)
    parts["housing ports (in 1.5, out 1.5)"] = 3.0 * qdyn(v_h)
    lo, hi = [250.0 * (Q / (a * 1e-4) * 100) / 5.3 for a in (media_cm2[1], media_cm2[0])]
    parts["HEPA media, clean (mid of the range)"] = (lo + hi) / 2
    parts["check valve, cracking"] = crack_mbar * 100
    # flow term of a Cv valve at low drop, gas: q[scfh] = 962 Cv sqrt(dp[psi] p1[psia] / (SG T[R]))
    scfh = q_lpm * (P / 101325.0) * (288.7 / T) * 2.1189
    dp_psi = (scfh / (962 * cv)) ** 2 * 1.379 * (T * 1.8) / (P / 6894.76)
    parts["check valve, flow (Cv 5 assumed, as the repo does)"] = dp_psi * 6894.76
    parts["exit (one velocity head of the housing port)"] = qdyn(v_h)
    total = sum(parts.values())
    media = parts["HEPA media, clean (mid of the range)"]
    return dict(parts_mbar={k: round(v / 100, 2) for k, v in parts.items()}, lasing_new_mbar=round(total / 100, 1),
                lasing_loaded_hepa_mbar=round((total + media) / 100, 1))


out["B_independent"] = {f"{q:g} L/min": estimate(q) for q in (27.0, 86.0)}
out["B_independent_bigger"] = {"86 L/min": estimate(86.0, stub_bore=9.5, main_bore=16.6, hepa_port=19.0)}
out["limits"] = dict(relief_set_mbar_PR506=18.5, relief_must_open_below_mbar=F.RELIEF_MAX_MBAR,
                     door_corners_lift_mbar_saginaw_fea=F.DOOR_LIFT_MBAR, margin_under_relief_mbar=F.RELIEF_MARGIN_MBAR,
                     box_runs_at_mbar_as_stated_elsewhere="5-10")
print(json.dumps(out, indent=1))
