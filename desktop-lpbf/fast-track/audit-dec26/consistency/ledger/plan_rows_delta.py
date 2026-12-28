#!/usr/bin/env python3
"""What each open PR adds to (or takes out of) the `now` plan, from its own budget-35k/out/plan-rows.csv against
its merge base with PR 294, and whether PR 294's Jan 4 list has a line for it (matched by part number).
Writes out/plan-rows-delta.csv. Standard library only."""
import csv, io, os, re, subprocess, collections
REPO = "/home/runner/work/digital-alloy-lab/digital-alloy-lab"
FT = "desktop-lpbf/fast-track/"
B294 = "499a3a404085bf0d3cb539993836958cab500517"
PRS = {"506": "2837a3a", "500": "7fdcf98", "556": "6b4855a", "510": "bda5bdc", "505": "59cf1d8", "504": "cf54bf0",
       "562": "85ab455", "517": "4395741", "498": "fe653cc", "508": "c7437d4", "511": "cc3a034"}
def show(c, p):
    r = subprocess.run(["git", "-C", REPO, "show", f"{c}:{FT}{p}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""
def norm(s): return re.sub(r"[^a-z0-9]", "", (s or "").lower())
def f(v):
    try: return float(v)
    except Exception: return 0.0
def key(r): return (norm(r.get("vendor")), norm(r.get("part_number")) or norm(r.get("description"))[:60])
jan4 = list(csv.DictReader(io.StringIO(show(B294, "shop/out/jan4.csv"))))
jpn = {norm(r["part_number"]) for r in jan4 if len(norm(r["part_number"])) >= 5}
cur = {key(r): r for r in csv.DictReader(io.StringIO(show(B294, "budget-35k/out/plan-rows.csv")))}
out = []; tot = collections.defaultdict(lambda: [0, 0.0, 0, 0.0, 0, 0.0])
for pr, h in PRS.items():
    head = subprocess.run(["git", "-C", REPO, "rev-parse", h], capture_output=True, text=True).stdout.strip()
    mb = subprocess.run(["git", "-C", REPO, "merge-base", B294, head], capture_output=True, text=True).stdout.strip()
    bt, ht = show(mb, "budget-35k/out/plan-rows.csv"), show(head, "budget-35k/out/plan-rows.csv")
    if not ht or bt == ht: continue
    base = {key(r): r for r in csv.DictReader(io.StringIO(bt))}
    br = {key(r): r for r in csv.DictReader(io.StringIO(ht))}
    for k, r in br.items():
        b = base.get(k)
        was = f(b["cost_now"]) if b else 0.0
        now = f(r["cost_now"])
        if abs(now - was) < 0.005: continue
        pn = norm(r.get("part_number"))
        on = "yes" if len(pn) >= 5 and pn in jpn else "no"
        in294 = k in cur
        out.append([pr, "new row" if not b else "cost_now changed", r.get("order_id", r.get("id", "")), r.get("vendor", ""), r.get("part_number", ""),
                    r.get("qty", ""), f"{was:.2f}", f"{now:.2f}", f"{now-was:.2f}", on, "yes" if in294 else "no", (r.get("description") or "")[:150]])
        t = tot[pr]
        if now > was:
            t[0] += 1; t[1] += now - was
            if on == "no": t[2] += 1; t[3] += now - was
        else:
            t[4] += 1; t[5] += now - was
    for k, b in base.items():
        if k not in br and f(b["cost_now"]) > 0:
            out.append([pr, "row removed", b.get("order_id", ""), b.get("vendor", ""), b.get("part_number", ""), b.get("qty", ""),
                        b["cost_now"], "0.00", f"{-f(b['cost_now']):.2f}", "yes" if norm(b.get("part_number")) in jpn else "no", "yes" if k in cur else "no", (b.get("description") or "")[:150]])
            tot[pr][4] += 1; tot[pr][5] -= f(b["cost_now"])
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
with open(os.path.join(d, "plan-rows-delta.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["pr", "what", "order_id", "vendor", "part_number", "qty", "cost_now_base", "cost_now_branch", "delta", "part_number_on_jan4_list", "row_in_294_plan", "description"])
    w.writerows([[re.sub(r"\b\d{12}\b", "[listing no.]", re.sub(r"\bQ\d\d-\d{4}-\d{4}\b", "[quote no.]", str(c))) for c in r] for r in out])
for pr, t in tot.items():
    print(f"PR {pr}: +{t[0]} lines +${t[1]:,.0f} now (not on Jan 4 list by part number: {t[2]} lines ${t[3]:,.0f}); {t[4]} lines ${t[5]:,.0f} taken out of now")
