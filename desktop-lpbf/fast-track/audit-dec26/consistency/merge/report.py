#!/usr/bin/env python3
"""Write out/chain-final.md (the per-step conflict table) and out/orders-compared.csv from the chain_merge.py runs."""
import csv, glob, json, os
here = os.path.dirname(os.path.abspath(__file__))
FT = "desktop-lpbf/fast-track/"
TITLE = {"649": "scan controller assembly checks", "653": "scan controller rev A1 (round 6)", "504": "shop programs",
         "508": "commissioning marks", "511": "hopper capacity", "498": "fasteners", "505": "procedures",
         "510": "ftctl features", "556": "XY2-100 controller, ftctl", "562": "build modules", "506": "wiring and gas",
         "500": "installation, power, safety", "517": "gas monitoring, powder, ordering"}
d = json.load(open(f"{here}/out/chain-final.json"))
L = ["| Step | PR | Head | Conflicted files | Regenerate | Resolve by hand | Hand hunks | Files to resolve by hand (hunks) |",
     "|---|---|---|---|---|---|---|---|"]
allrows = []
for i, s in enumerate(d["steps"], 1):
    g = [f for f in s["conflicted"] if f["class"] == "generated"]
    h = [f for f in s["conflicted"] if f["class"] != "generated"]
    L.append(f"| {i} | {s['pr']} ({TITLE[s['pr']]}) | `{s['head']}` | {len(s['conflicted'])} | {len(g)} | {len(h)} | "
             f"{sum(f['hunks'] for f in h)} | " + (", ".join(f"`{f['path'][len(FT):]}` ({f['hunks']})" for f in h) or "none") + " |")
    for f in s["conflicted"]:
        allrows.append([i, s["pr"], s["head"], f["path"], f["class"], f["generator"], f["hunks"], f["resolved"]])
t = d["totals"]
L += ["", f"Totals: {sum(v[0] for v in t.values())} conflicted file instances; {t['generated'][0]} are generated files to rerun; "
      f"{t['hand'][0] + t['hand+generated'][0] + t['code'][0]} need a person "
      f"({t['hand'][0]} hand-kept ledgers and text, {t['hand+generated'][0]} part-generated README, {t['code'][0]} scripts), "
      f"{t['hand'][1] + t['hand+generated'][1] + t['code'][1]} hunks."]
open(f"{here}/out/chain-final.md", "w").write("\n".join(L) + "\n")
with open(f"{here}/out/chain-final-files.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["step", "pr", "head", "path", "class", "generator", "hunks", "trial_resolution"]); w.writerows(allrows)
rows = []
for f in sorted(glob.glob(f"{here}/out/chain-*.json")):
    x = json.load(open(f)); t = x["totals"]
    rows.append([os.path.basename(f)[6:-5], " ".join(x["order"]), t["generated"][0], t["hand"][0] + t["hand+generated"][0] + t["code"][0],
                 t["hand"][1] + t["hand+generated"][1] + t["code"][1], t["code"][0], t["code"][1], x["final_commit"][:10]])
with open(f"{here}/out/orders-compared.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["run", "order", "generated_files", "hand_files", "hand_hunks", "code_files", "code_hunks", "scratch_commit"]); w.writerows(rows)
print("\n".join(L)); print(); [print(r) for r in rows]
