"""Task 3: does ROSS 3.0 capture rotating (internal) shaft damping instability?

A. Built-in ShaftElement(beta=...) stiffness-proportional damping, 4340 rotor on the
   stiff bearings (the first forward mode stores ~57 % of its strain energy in the shaft).
   ROSS adds C = alpha*M + beta*K to the stationary-frame damping matrix and builds
   A = [[0, I], [-M^-1 K, -M^-1 (C + Omega G)]] (rotor_assembly.py, Rotor.A), so there is no
   speed-dependent circulatory stiffness. Expectation: the log dec of the forward modes does
   NOT fall above the first critical.
B. Workaround: Jeffcott-type rotor (rigid bearings) with the rotating damper written as a
   speed-tabulated BearingElement at the disk node: cxx = cyy = c_i, kxy = +c_i*Omega,
   kyx = -c_i*Omega (force = -c_i (zdot - i Omega z), z = x + iy, spin x -> y), plus an
   external damper c_e at the disk node. Theory: forward mode unstable above
   Omega_th = omega_n (1 + c_e / c_i).
Writes: internal_damping.json, internal_damping_logdec.csv
"""
import csv
import json
import os
import time

import numpy as np

import ross_common as C

t0 = time.time()
fsign = C.calibrate_whirl()[0]
MAT = C.MATERIALS["AISI 4340 Q&T"]
HERE = os.path.dirname(os.path.abspath(__file__))
out = {"forward_orbit_sign": fsign,
       "note_forward_orbit_sign": "sum(Im(conj(x) y)) sign of ROSS 'Forward' modes; -1 means forward = x->y (counter-clockwise), i.e. spin about +z"}
rows = []


def fwd_translational(rot, w, near=None):
    """Forward translational (symmetric) lateral mode; the one nearest `near` if given.

    Heavy stiffness-proportional damping makes high FE modes nearly overdamped, which can
    pull their damped frequency below 3000 rad/s, so the pick is by frequency proximity.
    """
    ms = [m for m in C.modes(rot, w, fmax=3000.0, num_modes=rot.ndof)
          if C.whirl(m) == "fwd" and m["sym"] > 0.5 and m["zeta"] < 0.5]  # drop near-overdamped FE modes
    if not ms:  # fall back: any forward lateral mode that is not near-overdamped
        ms = [m for m in C.modes(rot, w, fmax=3000.0, num_modes=rot.ndof)
              if C.whirl(m) == "fwd" and m["zeta"] < 0.5 and m["sym"] > 0]
    if near is None:
        return min(ms, key=lambda q: q["wd"])
    return min(ms, key=lambda q: abs(q["wd"] - near))


# ---- A. built-in stationary proportional damping --------------------------------------
b = C.BEARINGS["stiff"]
w1 = fwd_translational(C.build_rotor(MAT, b["k"], b["c"]), 1.0)["wd"]
speeds = np.linspace(1.0, 3.0 * w1, 49)
partA = {"omega_1_rad_s": w1}
for label, eta in (("beta=0", 0.0), ("eta=3e-4 (4340)", 3e-4), ("eta=0.03 (M2052-level)", 0.03)):
    beta = eta / w1  # hysteretic loss factor matched at the first mode: beta = eta / omega_1
    rot = C.build_rotor(MAT, b["k"], b["c"], beta=beta)
    ld = []
    for w in speeds:
        try:
            m = fwd_translational(rot, w, near=w1)
        except ValueError:  # no forward translational mode identified at this speed
            m = {"wd": np.nan, "log_dec": np.nan}
        ld.append(m["log_dec"])
        rows.append({"model": "A_builtin_beta_stiff_brg", "case": label, "speed_rad_s": w,
                     "speed_over_omega1": w / w1, "freq_rad_s": m["wd"], "log_dec": m["log_dec"]})
    ld = np.array(ld)
    partA[label] = {"beta_s": beta, "n_speeds_without_mode_id": int(np.isnan(ld).sum()), "log_dec_below_critical(0.5w1)": float(np.interp(0.5 * w1, speeds, ld)),
                    "log_dec_at_critical": float(np.interp(w1, speeds, ld)),
                    "log_dec_at_2w1": float(np.interp(2 * w1, speeds, ld)),
                    "log_dec_at_3w1": float(ld[-1]), "min_log_dec": float(np.nanmin(ld)),
                    "max_log_dec": float(np.nanmax(ld))}
out["A_builtin_beta"] = partA
print("A done", round(time.time() - t0, 1), flush=True)

# ---- B. Jeffcott-type rotating damper via speed-tabulated cross-coupled stiffness -----
KR = 1e12  # 'rigid' bearings
rot0 = C.build_rotor(MAT, KR, 0.0)
wn = fwd_translational(rot0, 1.0)["wd"]
m_eff = C.disk_props(MAT["rho"])[0] + 0.486 * C.rotor_totals(MAT["rho"])["m_shaft"]
c_i = 2 * 0.01 * wn * m_eff  # ~1 % internal damping ratio at the first mode
axis = np.linspace(0.0, 3.0 * wn, 31)
partB = {"omega_n_rad_s": wn, "m_eff_kg(approx)": m_eff, "c_i_Ns_per_m": c_i, "cases": []}
for ratio in (0.25, 0.5, 1.0):
    c_e = ratio * c_i
    for sgn in (+1, -1):
        ext = C.rs.BearingElement(n=C.NE, kxx=0.0, cxx=c_e, tag="ext_damper")
        idamp = C.rs.BearingElement(n=C.NE, kxx=np.zeros_like(axis), cxx=np.full_like(axis, c_i),
                                    kxy=sgn * c_i * axis, kyx=-sgn * c_i * axis, speed=axis,
                                    interpolation="linear", tag="internal_damper")
        rot = C.build_rotor(MAT, KR, 0.0, extra_bearings=[ext, idamp])
        sp = np.linspace(1.0, 2.9 * wn, 59)
        ldf, ldb = [], []
        for w in sp:
            ms = [m for m in C.modes(rot, w, fmax=3000.0, num_modes=rot.ndof) if m["sym"] > 0 and m["wd"] < 2 * wn]
            f = [m for m in ms if C.whirl(m) == "fwd"]
            bk = [m for m in ms if C.whirl(m) == "bwd"]
            ldf.append(min(f, key=lambda q: q["wd"])["log_dec"] if f else np.nan)
            ldb.append(min(bk, key=lambda q: q["wd"])["log_dec"] if bk else np.nan)
            rows.append({"model": f"B_jeffcott_sign{sgn:+d}", "case": f"c_e/c_i={ratio}",
                         "speed_rad_s": w, "speed_over_omega1": w / wn,
                         "freq_rad_s": min(f, key=lambda q: q["wd"])["wd"] if f else np.nan,
                         "log_dec": ldf[-1], "log_dec_backward": ldb[-1]})
        ldf, ldb = np.array(ldf), np.array(ldb)

        def zero_cross(ld):
            j = np.where((ld[:-1] > 0) & (ld[1:] <= 0))[0]
            if len(j) == 0:
                return None
            j = j[0]
            return float(sp[j] + (sp[j + 1] - sp[j]) * ld[j] / (ld[j] - ld[j + 1]))

        th_ross = zero_cross(ldf)
        th_theory = wn * (1 + c_e / c_i)
        partB["cases"].append({"c_e_over_c_i": ratio, "sign": sgn, "threshold_theory_rad_s": th_theory,
                               "threshold_ross_forward_rad_s": th_ross,
                               "threshold_ross_backward_rad_s": zero_cross(ldb),
                               "error_pct": None if th_ross is None else 100 * (th_ross - th_theory) / th_theory,
                               "min_forward_log_dec": float(np.nanmin(ldf)),
                               "min_backward_log_dec": float(np.nanmin(ldb))})
        print("B", ratio, sgn, partB["cases"][-1], round(time.time() - t0, 1), flush=True)
out["B_rotating_damper_emulation"] = partB
out["runtime_s"] = time.time() - t0
with open(os.path.join(HERE, "internal_damping.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
keys = ["model", "case", "speed_rad_s", "speed_over_omega1", "freq_rad_s", "log_dec", "log_dec_backward"]
with open(os.path.join(HERE, "internal_damping_logdec.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=keys)
    wr.writeheader()
    for r in rows:
        wr.writerow({k: (round(r[k], 6) if isinstance(r.get(k), float) else r.get(k, "")) for k in keys})
print(json.dumps(out["A_builtin_beta"], indent=1, default=float))
