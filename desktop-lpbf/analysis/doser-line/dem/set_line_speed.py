"""Set a primed line case's bridge speed from the line tube's steady free discharge (M3, 8 turns), so the line lays
the target mg/mm: v = (mg/rev x rpm / 60) / target. Used by plan_runner.json before L3.

    /tmp/venv/bin/python set_line_speed.py cases/L3_micro_primed.json ../out/dem/M3_micro2s_long.json 13.1
"""
import json
import sys

case, ref, target = sys.argv[1], sys.argv[2], float(sys.argv[3])
c = json.load(open(case))
r = json.load(open(ref))
q = sum(r["per_rev_mg"][-3:]) / 3.0                 # the last three turns: past the funnel's filling
c["v_mm_s"] = round(q * c["rpm"] / 60.0 / target, 2)
c["note"] = f"v from {r['name']}: {q:.1f} mg/rev over its last 3 turns, for {target} mg/mm"
json.dump(c, open(case, "w"))
print(c["note"], "->", c["v_mm_s"], "mm/s")
