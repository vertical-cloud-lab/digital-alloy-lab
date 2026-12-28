#!/usr/bin/env python3
"""Does PR 294's Jan 4 list (shop/out/jan4.csv) carry what the open PRs add to the budget's added lines?

For each PR: the adds.csv rows it adds or changes against its merge base with PR 294 (group now or soon = to order),
matched to a Jan 4 line by part number (normalized) or by the add id in the Jan 4 row name. Writes
out/jan4-coverage.csv and prints the count and the rounded dollars per PR. Standard library only.
"""
import csv, io, os, re, subprocess, collections
REPO = "/home/runner/work/digital-alloy-lab/digital-alloy-lab"
FT = "desktop-lpbf/fast-track/"
B294 = "499a3a404085bf0d3cb539993836958cab500517"
PRS = {"506": "2837a3a", "500": "7fdcf98", "556": "6b4855a", "510": "bda5bdc", "505": "59cf1d8", "504": "cf54bf0",
       "562": "85ab455", "517": "4395741", "498": "fe653cc", "508": "c7437d4", "511": "cc3a034"}

def show(c, p):
    r = subprocess.run(["git", "-C", REPO, "show", f"{c}:{FT}{p}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""

def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())

jan4 = list(csv.DictReader(io.StringIO(show(B294, "shop/out/jan4.csv"))))
jpn = {norm(r["part_number"]): r for r in jan4 if len(norm(r["part_number"])) >= 5}
jtxt = " ".join(r["row"] + " " + r["note"] + " " + r["item"] for r in jan4)
adds294 = {r["add_id"]: r for r in csv.DictReader(io.StringIO(show(B294, "budget-35k/adds.csv")))}
out = []
tot = collections.defaultdict(lambda: [0, 0.0, 0, 0.0])
for pr, h in PRS.items():
    head = subprocess.run(["git", "-C", REPO, "rev-parse", h], capture_output=True, text=True).stdout.strip()
    mb = subprocess.run(["git", "-C", REPO, "merge-base", B294, head], capture_output=True, text=True).stdout.strip()
    base = {r["add_id"]: r for r in csv.DictReader(io.StringIO(show(mb, "budget-35k/adds.csv")))}
    br = {r["add_id"]: r for r in csv.DictReader(io.StringIO(show(head, "budget-35k/adds.csv")))}
    for k, r in br.items():
        if k in base and base[k] == r:
            continue
        kind = "added" if k not in base else "changed"
        if kind == "changed" and all(base[k].get(f) == r.get(f) for f in ("part_number", "qty", "unit_usd", "ext_usd", "vendor", "group")):
            continue
        pn = norm(r["part_number"])
        hit = jpn.get(pn) if len(pn) >= 5 else None
        named = bool(re.search(rf"PR {pr} {re.escape(k)}\b", jtxt))
        on = "yes: part number" if hit else ("yes: named" if named else "no")
        try:
            ext = float(r["ext_usd"])
        except ValueError:
            ext = 0.0
        out.append([pr, k, kind, r["group"], r["vendor"], r["part_number"], r["qty"], r["unit_usd"], r["ext_usd"], on,
                    (hit or {}).get("row", ""), (hit or {}).get("priority", ""), r["item"][:160]])
        if r["group"] in ("now", "soon"):
            t = tot[pr]
            t[0] += 1; t[1] += ext
            if on == "no":
                t[2] += 1; t[3] += ext
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
with open(os.path.join(d, "jan4-coverage.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["pr", "add_id", "kind", "group", "vendor", "part_number", "qty", "unit_usd", "ext_usd", "on_jan4_list",
                "jan4_row", "jan4_priority", "item"])
    w.writerows(out)
print("PR: lines to order (now/soon), $ ; of which not on the Jan 4 list, $")
for pr, t in tot.items():
    print(f"  {pr}: {t[0]} lines ${t[1]:,.0f}; not on the list: {t[2]} lines ${t[3]:,.0f}")
print("all:", sum(t[0] for t in tot.values()), f"${sum(t[1] for t in tot.values()):,.0f}", "; missing:", sum(t[2] for t in tot.values()), f"${sum(t[3] for t in tot.values()):,.0f}")
