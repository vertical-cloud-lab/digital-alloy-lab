"""G3 no_check_valve (issue 558): steady O2 floor of FT-1's box against its gauge pressure, 0-D (label=model).
Uses the repo's own slit and permeation functions (analysis/cfd/o2_budget.py) and its gap assumptions (the lid
gasket's 8 mm land, 1.282 m seam; whole-seam gaps of 1, 3 (worst size at +5 mbar), 30 um; a 20 mm, 30 um defect).
dP > 0: outflow through the gap, O2 diffuses back against it (Peclet). dP = 0: diffusion only. dP < 0: the gap
inhales room air (plane Poiseuille), O2 in = x_air * q_in, which dilutes into Q_argon + q_in.
Usage: g3_floor.py <path to analysis/cfd> <out.csv>
"""
import sys, csv, math
sys.path.insert(0, sys.argv[1])
import o2_budget as ob
G = ob.GEOM; X = ob.X_AIR
base_perm = (ob.perm_gasket(ob.PERM["pdms_O2"], X * ob.P_ATM) * 60 * ob.PERM["sponge_factor"]       # mL/min
             + 60 * sum(ob.parker(ob.PERM["fkm_O2_F"], d, X * 1.01325) for d in ob.BOX_ORINGS.values()))
gaps = [("none", None, None), ("1 um whole seam", 1.0, G["seam_m"]), ("3 um whole seam", 3.0, G["seam_m"]),
        ("30 um whole seam", 30.0, G["seam_m"]), ("30 um x 20 mm defect", 30.0, 0.020)]
rows = []
for Q in (27.0, 2.0):                                    # L/min of argon: build cross-flow, dwell bleed
    for dp_mbar, lab in ((5.0, "+5 (with check valve)"), (0.0, "0 (vented to room)"), (-0.5, "-0.5 (exhaust suction)"),
                         (-1.0, "-1"), (-2.0, "-2")):
        for gname, h, w in gaps:
            o2_in, q_in = 0.0, 0.0
            if h:
                dp = dp_mbar * 100.0
                if dp >= 0:
                    _, pe, o2 = ob.slit(h, w, dp); o2_in = o2 * 6e7
                else:
                    q_in = w * (h * 1e-6) ** 3 * (-dp) / (12 * ob.MU_AR * G["gasket_w_mm"] * 1e-3) * 6e7   # mL/min
                    o2_in = X * q_in
            Qm = Q * 1000.0
            ppm = (ob.ARGON["5.0"]["O2"] * 1e-6 * Qm + (o2_in + base_perm) * 1.0 ) / (Qm + q_in) * 1e6
            rows.append(dict(Q_lpm=Q, dp_mbar=dp_mbar, label=lab, gap=gname, inflow_mL_min=q_in, O2_in_mL_min=o2_in,
                             box_O2_ppm=ppm))
w = csv.DictWriter(open(sys.argv[2], "w", newline=""), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    if r["Q_lpm"] == 27: print(f"{r['dp_mbar']:5} {r['gap']:22} q_in {r['inflow_mL_min']:9.2f} mL/min  box {r['box_O2_ppm']:9.1f} ppm")
