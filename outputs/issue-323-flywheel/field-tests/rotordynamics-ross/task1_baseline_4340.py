"""Task 1: baseline AISI 4340 flywheel in ROSS 3.0 for both bearing sets.

Campbell diagram (0 to 1.2 x max speed), forward/backward critical speeds with mode
classes, log decrement over the operating band, and ISO 21940-11 G2.5 / G1 unbalance
response (disk amplitude, bearing force).
Writes: campbell_baseline_4340.csv, baseline_4340.json, unbalance_baseline_4340.csv
Run:    /tmp/sci/bin/python task1_baseline_4340.py
"""
import csv
import json
import os
import time

import numpy as np

import ross_common as C

t_start = time.time()
C.calibrate_whirl()
MAT = C.MATERIALS["AISI 4340 Q&T"]
WMAX = C.omega_max(MAT)
TOT = C.rotor_totals(MAT["rho"])
out = {"ross_version": C.rs.__version__, "alloy": "AISI 4340 Q&T", "omega_max_rad_s": WMAX,
       "omega_max_rpm": float(C.rpm(WMAX)), "rotor": TOT,
       "disk": dict(zip(["m", "Ip", "Id"], C.disk_props(MAT["rho"]))), "bearings": C.BEARINGS,
       "elements_per_side": C.NE, "cases": {}}
out["disk"]["Ip_over_Id"] = out["disk"]["Ip"] / out["disk"]["Id"]

speeds = np.linspace(0.0, 1.2 * WMAX, 61)
camp_rows = []
unb_rows = []
for bname, b in C.BEARINGS.items():
    rot = C.build_rotor(MAT, b["k"], b["c"], name="AISI4340")
    res = {}
    # Campbell (own whirl labels; 'mixed' at zero speed where fwd/bwd are degenerate)
    for w in speeds:
        ml = [m for m in C.modes(rot, max(w, 1e-3), fmax=6000.0) if m["wd"] <= 6000.0]
        for i, m in enumerate(sorted(ml, key=lambda q: q["wd"])):
            wh = "mixed" if w == 0 else ("forward" if C.whirl(m) == "fwd" else "backward")
            camp_rows.append({"bearing": bname, "speed_rpm": round(float(C.rpm(w)), 3), "mode": i,
                              "freq_hz": round(m["wd"] / (2 * np.pi), 4), "whirl": wh,
                              "log_dec": round(m["log_dec"], 6), "kind": m["kind"],
                              "shaft_strain_energy_frac": round(m["shaft_frac"], 4)})
    # zero-speed modes
    res["modes_at_1rad_s"] = [{k: m[k] for k in ("wd", "log_dec", "kind", "shaft_frac")}
                              for m in C.modes(rot, 1.0, fmax=20000.0) if C.whirl(m) == "fwd"]
    # critical speeds 0..1.2 wmax, plus the first shaft-bending forward critical (wider scan)
    res["forward_criticals"] = C.critical_speeds(rot, 1.2 * WMAX, n_grid=60)
    res["backward_criticals"] = C.critical_speeds(rot, 1.2 * WMAX, n_grid=60, direction="bwd")
    wide = C.critical_speeds(rot, 6000.0, n_grid=80)
    bend = [c for c in wide if c["shaft_frac"] >= 0.5]
    res["first_bending_forward_critical"] = bend[0] if bend else None
    res["forward_criticals_to_6000_rad_s"] = wide
    # ROSS's own Newton-based critical speed solver, for comparison
    try:
        cs = rot.run_critical_speed(num_modes=12)
        res["ross_run_critical_speed"] = {"wn": [float(v) for v in cs.wn()],
                                          "whirl": [str(v) for v in cs.whirl_direction]}
    except Exception as e:  # report, don't hide
        res["ross_run_critical_speed"] = {"error": repr(e)}
    # forward conical check: forward tilt frequency / speed at 1.0 and 1.2 wmax
    fc = {}
    for f in (0.5, 1.0, 1.2):
        tilt = [m for m in C.modes(rot, f * WMAX, fmax=20000.0)
                if C.whirl(m) == "fwd" and m["sym"] < 0]
        fc[str(f)] = min(tilt, key=lambda q: q["wd"])["wd"] / (f * WMAX)
    res["forward_tilt_freq_over_speed"] = fc
    # log decrement over the operating band
    band = []
    for f in (0.5, 0.625, 0.75, 0.875, 1.0):
        for m in C.modes(rot, f * WMAX, fmax=6000.0):
            if m["wd"] <= 6000.0:
                band.append({"speed_frac": f, "speed_rpm": float(C.rpm(f * WMAX)), "wd": m["wd"],
                             "freq_hz": m["wd"] / (2 * np.pi), "whirl": C.whirl(m), "kind": m["kind"],
                             "log_dec": m["log_dec"]})
    res["log_dec_band"] = band
    res["min_log_dec_band"] = min(r["log_dec"] for r in band)
    # unbalance response: ISO 21940-11 e_per = G / Omega_max, static unbalance at the disk
    crit = [c["speed"] for c in res["forward_criticals"]]
    sp = np.unique(np.concatenate([np.linspace(1.0, 1.2 * WMAX, 600), crit]))
    k, c = b["k"], b["c"]
    for G in (2.5, 1.0):
        e = G * 1e-3 / WMAX
        U = TOT["m"] * e
        fr = rot.run_unbalance_response(node=C.NE, unbalance_magnitude=U, unbalance_phase=0.0,
                                        speed_range=sp)
        resp = np.asarray(fr.forced_resp)
        xd = np.abs(resp[C.DOF * C.NE + 0])
        yd = np.abs(resp[C.DOF * C.NE + 1])
        xa = np.abs(resp[0])
        xb = np.abs(resp[C.DOF * 2 * C.NE])
        fa = np.abs(k + 1j * sp * c) * xa
        fb = np.abs(k + 1j * sp * c) * xb
        for i, w in enumerate(sp):
            unb_rows.append({"bearing": bname, "grade": f"G{G:g}", "speed_rad_s": float(w),
                             "speed_rpm": float(C.rpm(w)), "disk_amp_um": float(xd[i] * 1e6),
                             "brg_A_force_N": float(fa[i]), "brg_B_force_N": float(fb[i])})
        ib = (sp >= C.BAND[0] * WMAX) & (sp <= WMAX)
        res[f"unbalance_G{G:g}"] = {
            "e_per_um": e * 1e6, "U_kg_m": U, "U_g_mm": U * 1e6,
            "orbit_circular_check_max_abs_x_minus_y_um": float(np.max(np.abs(xd - yd)) * 1e6),
            "peak_disk_amp_um": float(xd.max()), "peak_at_rpm": float(C.rpm(sp[xd.argmax()])),
            "peak_brg_force_N": float(max(fa.max(), fb.max())),
            "peak_brg_force_at_rpm": float(C.rpm(sp[np.argmax(np.maximum(fa, fb))])),
            "band_max_disk_amp_um": float(xd[ib].max() * 1e6),
            "band_max_brg_force_N": float(np.maximum(fa, fb)[ib].max()),
            "at_wmax_disk_amp_um": float(np.interp(WMAX, sp, xd) * 1e6),
            "at_wmax_brg_force_N": float(np.interp(WMAX, sp, np.maximum(fa, fb))),
            "unbalance_force_at_wmax_N": U * WMAX**2,
        }
        res[f"unbalance_G{G:g}"]["peak_disk_amp_um"] *= 1e6
    out["cases"][bname] = res
    print(bname, "done", round(time.time() - t_start, 1), "s", flush=True)

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "campbell_baseline_4340.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(camp_rows[0]))
    wr.writeheader()
    wr.writerows(camp_rows)
with open(os.path.join(HERE, "unbalance_baseline_4340.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(unb_rows[0]))
    wr.writeheader()
    for r in unb_rows:
        wr.writerow({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()})
out["runtime_s"] = time.time() - t_start
with open(os.path.join(HERE, "baseline_4340.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
print(json.dumps({b: {"fwd": [(round(c["speed"], 1), round(c["rpm"]), c["kind"]) for c in r["forward_criticals"]],
                      "bwd": [(round(c["speed"], 1), round(c["rpm"]), c["kind"]) for c in r["backward_criticals"]],
                      "bend": r["first_bending_forward_critical"], "min_ld": r["min_log_dec_band"],
                      "tilt_ratio": r["forward_tilt_freq_over_speed"], "ross_cs": r["ross_run_critical_speed"],
                      "G2.5": r["unbalance_G2.5"], "G1": r["unbalance_G1"]}
                  for b, r in out["cases"].items()}, indent=1, default=float))
