"""Task 2: swap the shaft + disk alloy (fixed geometry) for both bearing sets.

(a) fixed geometry, judged against the 4340 baseline max speed;
(b) fixed geometry, judged against each alloy's own max speed (sigma_allow = 0.6 sigma_y).
The rotor is identical in (a) and (b); only the speed it must reach changes.
Writes: material_swap.json, material_swap.csv, critical_speeds.csv
Run:    /tmp/sci/bin/python task2_material_swap.py
"""
import csv
import json
import os
import time

import numpy as np

import ross_common as C

t0 = time.time()
C.calibrate_whirl()
W_REF = C.omega_max(C.MATERIALS["AISI 4340 Q&T"])
HERE = os.path.dirname(os.path.abspath(__file__))
rows, crit_rows, full = [], [], {}
for alloy in C.ALLOYS:
    mat = C.MATERIALS[alloy]
    wown = C.omega_max(mat)
    tot = C.rotor_totals(mat["rho"])
    full[alloy] = {"E_GPa": mat["E"], "rho": mat["rho"], "E_over_rho_MJ_per_kg": mat["E"] * 1e9 / mat["rho"] / 1e6,
                   "omega_max_rad_s": wown, "omega_max_rpm": float(C.rpm(wown)), "rotor_mass_kg": tot["m"]}
    for bname, b in C.BEARINGS.items():
        rot = C.build_rotor(mat, b["k"], b["c"], name=alloy.split()[0].replace("(", "").replace(")", ""))
        m0 = [m for m in C.modes(rot, 1.0, fmax=20000.0) if C.whirl(m) == "fwd"]
        whi = 1.25 * max(wown, W_REF)
        fwd = C.critical_speeds(rot, 6000.0, n_grid=90)
        bwd = C.critical_speeds(rot, whi, n_grid=50, direction="bwd")
        bend = next((c for c in fwd if c["shaft_frac"] >= 0.5), None)
        first_fwd = fwd[0] if fwd else None
        rec = {"zero_speed_forward_modes": [{k: m[k] for k in ("wd", "kind", "shaft_frac", "log_dec")} for m in m0[:4]],
               "forward_criticals": fwd, "backward_criticals": bwd, "first_bending_forward_critical": bend}
        for case, wref in (("fixed_geometry", W_REF), ("own_max_speed", wown)):
            in_band = [c for c in fwd if C.BAND[0] * wref <= c["speed"] <= wref]
            rec[case] = {"max_speed_rad_s": wref,
                         "bending_margin_frac": (bend["speed"] - wref) / wref if bend else None,
                         "forward_criticals_in_band": [(c["speed"], c["kind"]) for c in in_band]}
            for c in fwd:
                crit_rows.append({"bearing": bname, "alloy": alloy, "case": case,
                                  "mode_label": "forward " + c["kind"], "critical_rpm": round(c["rpm"], 1),
                                  "max_operating_rpm": round(float(C.rpm(wref)), 1)})
            for c in bwd:
                if c["speed"] <= 1.2 * wref:
                    crit_rows.append({"bearing": bname, "alloy": alloy, "case": case,
                                      "mode_label": "backward " + c["kind"], "critical_rpm": round(c["rpm"], 1),
                                      "max_operating_rpm": round(float(C.rpm(wref)), 1)})
            rows.append({"alloy": alloy, "bearing": bname, "case": case,
                         "E_over_rho_MJ_per_kg": round(full[alloy]["E_over_rho_MJ_per_kg"], 2),
                         "rotor_mass_kg": round(tot["m"], 1),
                         "max_speed_rpm": round(float(C.rpm(wref)), 0),
                         "f0_mode1_hz": round(m0[0]["wd"] / (2 * np.pi), 2), "f0_mode1_kind": m0[0]["kind"],
                         "f0_mode2_hz": round(m0[1]["wd"] / (2 * np.pi), 2), "f0_mode2_kind": m0[1]["kind"],
                         "first_fwd_critical_rpm": round(first_fwd["rpm"], 0) if first_fwd else None,
                         "first_fwd_critical_kind": first_fwd["kind"] if first_fwd else None,
                         "first_bending_critical_rpm": round(bend["rpm"], 0) if bend else None,
                         "first_bending_shaft_frac": round(bend["shaft_frac"], 3) if bend else None,
                         "bending_margin_pct": round(100 * rec[case]["bending_margin_frac"], 1) if bend else None,
                         "fwd_criticals_in_band": "; ".join(f"{C.rpm(s):.0f} rpm {k}" for s, k in rec[case]["forward_criticals_in_band"]) or "none"})
        full[alloy][bname] = rec
        print(alloy, bname, round(time.time() - t0, 1), "s", flush=True)

with open(os.path.join(HERE, "material_swap.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0]))
    wr.writeheader()
    wr.writerows(rows)
with open(os.path.join(HERE, "critical_speeds.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(crit_rows[0]))
    wr.writeheader()
    wr.writerows(crit_rows)
with open(os.path.join(HERE, "material_swap.json"), "w") as f:
    json.dump({"omega_ref_4340_rad_s": W_REF, "alloys": full, "runtime_s": time.time() - t0}, f, indent=1, default=float)
for r in rows:
    print(r)
