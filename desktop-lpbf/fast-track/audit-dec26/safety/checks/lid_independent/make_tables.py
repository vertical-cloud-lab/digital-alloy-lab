import json, sys, glob
import numpy as np

def f(v, nd=1):
    if v is None:
        return "-"
    return ("%." + str(nd) + "f") % v

def load(name):
    out = []
    for fn in glob.glob("cases_*.json"):
        for r in json.load(open(fn)):
            if r.get("set") == name:
                out.append(r)
    return out

def key(r):
    return (r["P"], r["A"], r["L_mm"])

def main_table(name):
    rows = load(name)
    rows.sort(key=lambda r: (-r["P"], r["A"], r["L_mm"]))
    print("| P (W) | absorptance | absorbed (W) | sheet (mm) | heated face at solidus (s) | heated face at liquidus (s) | back face at solidus (s) | A: through, back at liquidus (s) | B: through, melt removed (s) | if A holds: heated / back face at 300 s (K), rise over last 50 s (K) |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        if r["t_through_A"] is None:
            i300 = r["t_eval"].index(300.0); i250 = r["t_eval"].index(250.0)
            hold = "%.0f / %.0f, +%.0f" % (r["Tf"][i300], r["Tb"][i300], r["Tf"][i300] - r["Tf"][i250])
        else:
            hold = ""
        tb = r.get("t_through_B")
        if tb is None:
            bs = "holds" if r.get("B_note", "").startswith("never") else ("holds (crater %.0f %% deep)" % (100 * r.get("B_depth_frac", 0)))
        else:
            bs = f(tb)
        print("| %d | %.2f | %.0f | %.2f | %s | %s | %s | %s | %s | %s |" % (
            r["P"], r["A"], r["P"] * r["A"], r["L_mm"], f(r["t_front_sol"]), f(r["t_front_liq"]), f(r["t_back_sol"]),
            f(r["t_through_A"]) if r["t_through_A"] is not None else "holds", bs, hold))

def sens_table(names, labels):
    base = {key(r): r for r in load("base529")}
    alt = [{key(r): r for r in load(n)} for n in names]
    print("| P (W) | absorptance | sheet (mm) | base | " + " | ".join(labels) + " |")
    print("|---|---|---|---|" + "---|" * len(names))
    def cell(r):
        if r is None:
            return "n/a"
        if r["t_through_A"] is not None:
            return "%.1f s" % r["t_through_A"]
        i300 = r["t_eval"].index(300.0)
        return "holds, %.0f / %.0f K" % (r["Tf"][i300], r["Tb"][i300])
    for k in sorted(base, key=lambda k: (-k[0], k[1], k[2])):
        print("| %d | %.2f | %.2f | %s | " % (k[0], k[1], k[2], cell(base[k])) + " | ".join(cell(a.get(k)) for a in alt) + " |")

if __name__ == "__main__":
    what = sys.argv[1]
    if what == "main":
        main_table(sys.argv[2])
    elif what == "sens":
        n = sys.argv[2].split(",")
        sens_table(n, sys.argv[3].split(","))
