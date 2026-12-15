"""Task 4: validate ROSS against hand calculations (AISI 4340 baseline).

(a) Jeffcott check, rigid bearings (k = 1e12 N/m): omega = sqrt(48 E I / (L^3 m_disk)),
    then the corrections ROSS includes: shaft mass (Rayleigh, 17/35 m_shaft at mid-span),
    shear (Timoshenko, Cowper kappa) and rotary inertia; plus a mesh-convergence check.
(b) Rigid rotor on two springs (AMB k, a = L/2), no bearing damping:
    cylindrical  omega = sqrt(2k/m)
    conical      Id w^2 -/+ Ip W w - 2 k a^2 = 0  ->  w_f,b = (+/-Ip W + sqrt((Ip W)^2 + 8 Id k a^2)) / (2 Id)
    (restoring moment of two springs at +/-a is 2 k a^2 per radian of tilt).
    ROSS with a near-rigid shaft (E x 1e4) should match exactly; the real shaft shows the
    effect of shaft flexibility.
Writes: validation.json
"""
import json
import os

import numpy as np

import ross_common as C

C.calibrate_whirl()
MAT = C.MATERIALS["AISI 4340 Q&T"]
E, nu, rho = MAT["E"] * 1e9, MAT["nu"], MAT["rho"]
I = np.pi * C.D**4 / 64
A = np.pi * C.D**2 / 4
m_d, Ip_d, Id_d = C.disk_props(rho)
tot = C.rotor_totals(rho)
HERE = os.path.dirname(os.path.abspath(__file__))
out = {}


def first_fwd_translational(rot, w=1.0):
    ms = [m for m in C.modes(rot, w, fmax=20000.0) if C.whirl(m) == "fwd" and m["sym"] > 0.5]
    return min(ms, key=lambda q: q["wd"])["wn"]


# ---- (a) Jeffcott ------------------------------------------------------------------
k48 = 48 * E * I / C.L**3
w_j = np.sqrt(k48 / m_d)
kappa = 6 * (1 + nu) / (7 + 6 * nu)  # Cowper, solid circular section
G = E / (2 * (1 + nu))
k_shear = 1.0 / (1.0 / k48 + C.L / (4 * kappa * G * A))  # bending + shear deflection at mid-span
m_ray = m_d + 17.0 / 35.0 * tot["m_shaft"]
hand = {"jeffcott_48EI_massless": w_j, "with_shaft_mass_rayleigh": np.sqrt(k48 / m_ray),
        "with_shaft_mass_and_shear": np.sqrt(k_shear / m_ray)}
KR = 1e12
ross_a = {
    "EB_massless_shaft": first_fwd_translational(C.build_rotor(MAT, KR, 0.0, timoshenko=False, shaft_rho=1e-3)),
    "EB_with_shaft_mass": first_fwd_translational(C.build_rotor(MAT, KR, 0.0, timoshenko=False)),
    "Timoshenko_with_shaft_mass": first_fwd_translational(C.build_rotor(MAT, KR, 0.0)),
}
conv = {ne: first_fwd_translational(C.build_rotor(MAT, KR, 0.0, ne=ne)) for ne in (2, 3, 5, 10, 20)}
out["a_jeffcott"] = {
    "hand_rad_s": hand, "ross_rad_s": ross_a, "kappa": kappa, "k_48EI_N_per_m": k48, "k_bend_plus_shear_N_per_m": k_shear,
    "errors_pct": {
        "ROSS EB massless vs 48EI/L^3 formula": 100 * (ross_a["EB_massless_shaft"] / w_j - 1),
        "ROSS EB with shaft mass vs Rayleigh": 100 * (ross_a["EB_with_shaft_mass"] / hand["with_shaft_mass_rayleigh"] - 1),
        "ROSS Timoshenko vs Rayleigh+shear": 100 * (ross_a["Timoshenko_with_shaft_mass"] / hand["with_shaft_mass_and_shear"] - 1),
        "simple Jeffcott formula vs full ROSS model": 100 * (w_j / ross_a["Timoshenko_with_shaft_mass"] - 1),
    },
    "mesh_convergence_rad_s(elements_per_side)": conv,
}

# ---- (b) rigid rotor on two springs (AMB stiffness, no damping) --------------------
k = C.BEARINGS["AMB"]["k"]
a = C.L / 2
m, Ip, Id = tot["m"], tot["Ip"], tot["Id"]


def hand_rigid(W):
    s = np.sqrt((Ip * W) ** 2 + 8 * Id * k * a**2)
    return {"cylindrical": np.sqrt(2 * k / m), "conical_fwd": (Ip * W + s) / (2 * Id),
            "conical_bwd": (-Ip * W + s) / (2 * Id)}


def ross_rigid(rot, W):
    ms = [q for q in C.modes(rot, W, fmax=20000.0) if q["wd"] < 2000.0]
    cyl = [q for q in ms if q["sym"] > 0]
    con = [q for q in ms if q["sym"] < 0]
    cf = [q["wd"] for q in con if C.whirl(q) == "fwd"]
    cb = [q["wd"] for q in con if C.whirl(q) == "bwd"]
    return {"cylindrical": float(np.mean([q["wd"] for q in cyl[:2]])),
            "conical_fwd": min(cf) if cf else float("nan"), "conical_bwd": min(cb) if cb else float("nan")}


W_list = [1.0, 0.5 * C.omega_max(MAT), C.omega_max(MAT)]
rows = []
for label, Es in (("near-rigid shaft (E x 1e4)", 1e4), ("real 4340 shaft", 1.0)):
    rot = C.build_rotor(MAT, k, 0.0, E_scale=Es)
    for W in W_list:
        h, r = hand_rigid(W), ross_rigid(rot, W)
        for key in h:
            rows.append({"shaft": label, "speed_rad_s": W, "mode": key, "hand_rad_s": h[key], "ross_rad_s": r[key],
                         "error_pct": 100 * (r[key] / h[key] - 1)})
# backward conical critical (w_b = W): W = sqrt(2 k a^2 / (Id + Ip)); forward needs Id > Ip
out["b_rigid_rotor"] = {"m": m, "Ip": Ip, "Id": Id, "Ip_over_Id": Ip / Id, "k": k, "a": a, "table": rows,
                        "backward_conical_critical_hand_rad_s": np.sqrt(2 * k * a**2 / (Id + Ip)),
                        "forward_conical_critical_hand": "none (Ip > Id)",
                        "cylindrical_critical_hand_rad_s": np.sqrt(2 * k / m)}
with open(os.path.join(HERE, "validation.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
print(json.dumps(out["a_jeffcott"], indent=1, default=float))
for r in rows:
    print(f'{r["shaft"]:28s} W={r["speed_rad_s"]:7.1f} {r["mode"]:12s} hand={r["hand_rad_s"]:8.2f} ross={r["ross_rad_s"]:8.2f} err={r["error_pct"]:+.3f}%')
print("bwd conical crit hand", out["b_rigid_rotor"]["backward_conical_critical_hand_rad_s"])
