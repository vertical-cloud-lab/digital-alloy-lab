"""Core-hour estimate for every row of cases.csv (issue 469). Writes sizing.md and updates core_h/wall_h.

core-seconds = cells x (sim_time / dt) x cost per cell-step, x 1.2 for meshing, decomposition and output.
Cells come from the case generators (stream_dpm/make_case.py, o2_species/make_case.py, meltpool_lbf/make_case.py).
The cost per cell-step is an estimate scaled from the desktop LPBF's measured OpenFOAM cost, 3.6e-6 to 8e-6
core-s per cell-iteration for steady RANS (desktop-lpbf/fast-track/analysis/coupled/orc/sizing.md, via the LPBF
process notes): 1.5e-5 for a transient PIMPLE step with particles (DPMFoam), 2e-5 for the compressible
multi-species step (rhoReactingBuoyantFoam), 2e-5 for laserbeamFoam's VOF + ray-tracing step (all estimates).
The time steps are the Courant-limited values the generators' settings give (maxCo 0.5; laserbeamFoam capped
at 5e-6 s). CalculiX rows carry a direct estimate (161 heat steps and 162 static steps on 21k or 53k C3D8
elements, 8 threads; estimate). Wall time assumes 75 % parallel efficiency.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    rows = list(csv.DictReader(open(os.path.join(HERE, "cases.csv"))))
    for r in rows:
        if r["dt_s"]:
            steps = float(r["sim_time_s"]) / float(r["dt_s"])
            core_s = float(r["cells"]) * steps * float(r["cost_core_s_per_cell_step"])
            r["core_h"] = f"{core_s / 3600 * 1.2:.0f}"
        n = int(r["ntasks"])
        r["wall_h"] = f"{max(1.0, float(r['core_h']) / n / 0.75):.0f}"
    with open(os.path.join(HERE, "cases.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    jobs = {}
    for r in rows:
        j = jobs.setdefault(r["job"], dict(n=0, core_h=0.0, p1=0.0))
        j["n"] += 1
        j["core_h"] += float(r["core_h"])
        if r["priority"] == "1":
            j["p1"] += float(r["core_h"])
    lines = ["| Job | Runs | Core-hours, all | Core-hours, priority 1 only |", "|---|---|---|---|"]
    tot = tp = 0.0
    for k, v in jobs.items():
        lines.append(f"| `{k}` | {v['n']} | {v['core_h']:.0f} | {v['p1']:.0f} |")
        tot += v["core_h"]; tp += v["p1"]
    lines.append(f"| **Total** | {len(rows)} | **{tot:.0f}** | **{tp:.0f}** |")
    lines.append("")
    lines.append("| id | job | variant | cells | core-h | tasks | wall h | priority |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for r in rows:
        lines.append(f"| {r['id']} | {r['job']} | {r['variant']} {r['param1']} {r['param2']} {r['param3']} | "
                     f"{int(float(r['cells'])):,} | {r['core_h']} | {r['ntasks']} | {r['wall_h']} | {r['priority']} |")
    open(os.path.join(HERE, "sizing.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
