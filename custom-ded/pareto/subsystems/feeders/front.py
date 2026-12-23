"""Pareto front for the feeders study (issue 522). Reads options.csv, writes out/front.csv and out/front.png.

Candidates: every F- row (powder feeder set). A five-channel set (channels == 5) gets X-CH5 added
(carrier MFCs, 5-inlet mixer, I/O); sets with other channel counts fail the five-channel gate.
Gates: five channels, box coverage >= 90 % (model), safety_pass starts with "yes", wall power <= 0.3 kW.
Objectives (all minimized): expected cost per channel (set + X-CH5, /5), weeks to five working channels,
heel as a share of a 0.5 kg lot, response time, risk.
Weeks = max(lead_expected, build_hours / 20 h per week) + 1 week commissioning (estimate).
Risk is a heuristic (estimate): 0.05 + 0.03 per lab-built channel + 0.03 if the first-wall feeder is lab-built
+ 0.04 if the set imports a disc feeder + 0.10 if the set is quote only.
"""
import csv, json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = os.path.dirname(os.path.abspath(__file__))
rows = {r["option_id"]: r for r in csv.DictReader(open(os.path.join(here, "options.csv")))}
ch5 = rows["X-CH5"]
OBJ = ["cost_per_channel", "weeks_to_five", "heel_frac", "response_s", "risk"]
out = []
for oid, r in rows.items():
    if not oid.startswith("F-"):
        continue
    m = json.loads(r["function_metrics"])
    n = m.get("channels", 0)
    add = ch5 if n == 5 else None
    cost = float(r["cost_expected"]) + (float(add["cost_expected"]) if add else 0)
    lead = float(r["lead_weeks_expected"])
    build = float(r["build_hours"]) + (float(add["build_hours"]) if add else 0)
    weeks = max(lead, build / 20.0) + 1.0
    kw = float(r["wall_kw"]) + (float(add["wall_kw"]) if add else 0)
    n_lab = m.get("n_lab", 5 if m.get("diy") and not m.get("first_wall_feeder", "").startswith("bought") else 0)
    risk = 0.05 + 0.03 * n_lab
    if "lab-built" in m.get("first_wall_feeder", ""):
        risk += 0.03
    if lead >= 10 and "quote" not in r["status"] and not m.get("used"):
        risk += 0.04
    if "quote only" in r["status"]:
        risk += 0.10
    gates = []
    if n != 5: gates.append("not five channels")
    if m.get("box_coverage_pct", 0) < 90: gates.append("box coverage %.1f %%" % m.get("box_coverage_pct", 0))
    if not r["safety_pass"].startswith("yes"): gates.append("safety")
    if kw > 0.3: gates.append("wall power %.2f kW" % kw)
    out.append(dict(option_id=oid, label=r["label"], cost_expected=cost, cost_per_channel=cost / 5 if n == 5 else np.nan,
                    weeks_to_five=weeks, heel_frac=m.get("heel_frac_lot", np.nan), response_s=m.get("response_s", np.nan),
                    risk=round(risk, 2), coverage_pct=m.get("box_coverage_pct", np.nan), gated_out="; ".join(gates)))
ok = [o for o in out if not o["gated_out"]]
M = np.array([[o[k] for k in OBJ] for o in ok], float)
for i, o in enumerate(ok):
    dom = any(np.all(M[j] <= M[i]) and np.any(M[j] < M[i]) for j in range(len(ok)) if j != i)
    o["on_front"] = not dom
for o in out:
    o.setdefault("on_front", False)
out.sort(key=lambda o: (o["gated_out"] != "", o["cost_expected"]))
os.makedirs(os.path.join(here, "out"), exist_ok=True)
cols = ["option_id", "label", "cost_expected", *OBJ, "coverage_pct", "on_front", "gated_out"]
with open(os.path.join(here, "out", "front.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, cols, extrasaction="ignore"); w.writeheader()
    for o in out:
        w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in o.items()})

fig, ax = plt.subplots(figsize=(7.5, 5))
for o in out:
    if o["gated_out"] or np.isnan(o["cost_per_channel"]):
        continue
    c = "#0072B2" if o["on_front"] else "#999999"
    ax.scatter(o["weeks_to_five"], o["cost_per_channel"], s=60 + 900 * o["heel_frac"], color=c, alpha=.85,
               edgecolor="black", marker="o" if o["on_front"] else "s")
    ax.annotate("%s (risk %.2f)" % (o["option_id"], o["risk"]), (o["weeks_to_five"], o["cost_per_channel"]),
                textcoords="offset points", xytext=(8, 6), fontsize=8)
ax.set_yscale("log")
ax.set_xlabel("Weeks to five working channels (estimate)")
ax.set_ylabel("Expected cost per channel, with X-CH5 (USD, log)")
ax.set_title("Feeder sets that reach 90 %+ of the box (marker area: heel share of a 0.5 kg lot)", fontsize=9)
ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(os.path.join(here, "out", "front.png"), dpi=130)
print(open(os.path.join(here, "out", "front.csv")).read())
