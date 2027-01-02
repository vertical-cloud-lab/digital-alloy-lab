"""Queue a time-step check: copies of finished calibration configs, re-run under the current
time-step rule (dt_scale 1) and at half that step (dt_scale 0.5), written to <test>_E<tag>_dtchk/.
calibrate.py keeps these rows out of the fits (flag "check"); compare them with the matching
design_id rows of the main directory.

usage: python code/dtcheck.py --src sims/cal/alsi10mg_ref/pack_E1M --sims s00 s01 s02 s03 \
           --scales 1 0.5 --tasks tasks.txt
"""
import argparse, json, os

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)
ap.add_argument("--sims", nargs="+", required=True)
ap.add_argument("--scales", nargs="+", type=float, default=[1.0, 0.5])
ap.add_argument("--tasks", default="tasks.txt")
a = ap.parse_args()
dst = a.src.rstrip("/") + "_dtchk"
os.makedirs(dst, exist_ok=True)
lines = []
for s in a.sims:
    cfg = json.load(open(os.path.join(a.src, s + ".json")))
    for sc in a.scales:
        c = dict(cfg)
        c["dt_scale"] = sc
        c["dt_check_of"] = os.path.join(a.src, s)
        tag = s if sc == 1.0 else f"{s}_h{int(round(1 / sc))}"
        fn = os.path.join(dst, tag + ".json")
        json.dump(c, open(fn, "w"), indent=1)
        lines.append(f"{fn} {fn[:-5]}")
with open(a.tasks, "a") as f:
    for l in lines:
        f.write(l + "\n")
print(f"appended {len(lines)} tasks: {[l.split()[1] for l in lines]}")
