"""Collect h2_<variant>.json (from orcget into results/structure/h2/raw/) into h2/h2_rows.csv."""
import csv, glob, json, os, sys
R = sys.argv[1]; jobs = json.load(open(sys.argv[2]))   # jobs: {variant: job_id}
ORDER = ["baseline", "steel_standoffs", "al_standoffs", "al_standoffs_al_rope", "al_standoffs_al_rope_h200", "steel_standoffs_steel_rope"]
d = {}
for v in ORDER:
    p = f"{R}/raw/h2_{v}.json"
    if os.path.exists(p): d[v] = json.load(open(p))["steady"]
def metrics(s):
    h = s["heaters_W"]; st = s["stages"]
    return {"heater_power_plate_W": (h["plate"], "W"), "heater_power_block_W": (h["block"], "W"),
            "heater_power_total_W": (h["plate"] + h["block"], "W"),
            "piston_stage_temp_C": (st["platform"]["mean"], "C"), "piston_stage_temp_max_C": (st["platform"]["max"], "C"),
            "recoater_stage_temp_C": (st["recoater stage"]["mean"], "C"), "recoater_stage_temp_max_C": (st["recoater stage"]["max"], "C"),
            "box_air_C": (s["T_in"], "C")}
rows = []
for v in ORDER:
    if v not in d: continue
    for case, s in d[v].items():
        b = metrics(d["baseline"][case]) if "baseline" in d and case in d["baseline"] else None
        for k, (val, u) in metrics(s).items():
            bv = b[k][0] if b else ""
            rows.append(dict(ablation_id="H2", variant=v, metric=f"{k}[{case.replace('t3_pz0_','').replace('_asdrawn','')}]", value=round(float(val), 2), unit=u,
                 baseline_value=round(float(bv), 2) if b else "", delta=round(float(val) - float(bv), 2) if b else "", label="simulated",
                 source=f"ft_thermal.py --bed t3 steady ({case}, MK-27 as drawn, set point 200 C) via h2_run.py", job_id=jobs.get(v, ""),
                 notes="stages: platform = X-VSR20A platform (piston stage), recoater = X-LSM stage; means; stage body pinned at 25 C in model"))
cols = "ablation_id,variant,metric,value,unit,baseline_value,delta,label,source,job_id,notes".split(",")
with open(f"{R}/h2_rows.csv", "w", newline="") as f:
    w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
print(len(rows), "rows")
