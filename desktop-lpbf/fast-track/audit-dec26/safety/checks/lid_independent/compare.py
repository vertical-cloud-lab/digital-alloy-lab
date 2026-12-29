"""Section 6 tables: my results against the audit's (read only after my own tables were written)."""
import os
import json
from report_parts import load, key, f

AUD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "")

def mine(name):
    return {key(r): r for r in load(name)}

def tcell(r, what="t_through_A"):
    if r is None:
        return "n/a"
    if r[what] is not None:
        return "%.3g s" % r[what]
    i300 = r["t_eval"].index(300.0)
    return "holds (back %.0f K)" % r["Tb"][i300]

def ratio(a, b):
    if a is None or b is None:
        return "-"
    return "%.2f" % (a / b)

def table_6a():
    a1 = json.load(open(AUD + "burnthrough-lid-long.json"))
    m = mine("base496"); m5 = mine("eps05_496"); m8 = mine("audit1like")
    o = ["| power (W) | sheet (mm) | absorptance | audit, axisymmetric model (emissivity 0.5): through | mine, emissivity = absorptance: through | ratio mine / audit | same verdict at 300 s? | mine re-run with the audit's emissivity 0.5 | ratio | mine with emissivity 0.5 and the audit's 80 mm disc | ratio |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(a1, key=lambda r: (-r["power_w"], r["thick_mm"], r["absorb"])):
        k = (int(r["power_w"]), r["absorb"], r["thick_mm"])
        x = m.get(k); x5 = m5.get(k); x8 = m8.get(k)
        aud = ("%.3g s" % r["t_through_s"]) if r["t_through_s"] is not None else "holds (back %.0f K)" % r["T_back_center_end_K"]
        same = "yes" if (r["t_through_s"] is None) == (x["t_through_A"] is None) else "**no**"
        o.append("| %d | %.2f | %.2f | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            k[0], k[2], k[1], aud, tcell(x), ratio(x["t_through_A"], r["t_through_s"]), same,
            tcell(x5), ratio(x5["t_through_A"], r["t_through_s"]) if x5 else "-",
            tcell(x8), ratio(x8["t_through_A"], r["t_through_s"]) if x8 else "-"))
    return "\n".join(o)

def table_6b():
    a1 = json.load(open(AUD + "burnthrough-lid-long.json"))
    m = mine("base496"); m5 = mine("eps05_496")
    o = ["| power (W) | sheet (mm) | absorptance | audit \"front melts\" (first cell fully liquid, emissivity 0.5) (s) | mine: heated face at solidus (s) | mine: heated face at liquidus (s) | mine: first cell fully liquid (s) | mine, emissivity 0.5: first cell fully liquid (s) | audit \"back starts to melt\" (s) | mine: back face at solidus (s) | mine, emissivity 0.5: back face at solidus (s) |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(a1, key=lambda r: (-r["power_w"], r["thick_mm"], r["absorb"])):
        k = (int(r["power_w"]), r["absorb"], r["thick_mm"])
        x = m.get(k); x5 = m5.get(k)
        g = lambda v: "-" if v is None else "%.3g" % v
        o.append("| %d | %.2f | %.2f | %s | %s | %s | %s | %s | %s | %s | %s |" % (k[0], k[2], k[1], g(r["t_front_melt_s"]), g(x["t_front_sol"]), g(x["t_front_liq"]), g(x["t_cell0"]),
                 g(x5["t_cell0"]) if x5 else "n/a", g(r["t_back_solidus_s"]), g(x["t_back_sol"]), g(x5["t_back_sol"]) if x5 else "n/a"))
    return "\n".join(o)

def table_6c():
    b = [r for r in json.load(open(AUD + "lid_lobe.json")) if r.get("part") == 1]
    c = json.load(open(AUD + "lid_cad_height.json"))
    th = {"14 ga": 1.90, "16 ga": 1.52}
    o = ["| spot (mm) | power (W) | sheet (mm) | absorptance | audit, thin-plate model (emissivity = absorptance): back molten | its \"mean molten\" time (s) | mine: through | ratio mine / audit | same verdict at 300 s? |",
         "|---|---|---|---|---|---|---|---|---|"]
    rows = []
    for r in b:
        rows.append((4.96, r["power_w"], th[r["sheet"]], r["absorb"], r))
    for kx, r in c.items():
        kind, sheet, p, a = kx.split("|")
        if kind == "mirror":
            rows.append((5.29, int(p), th[sheet], float(a), r))
    m496 = mine("base496"); m529 = mine("base529")
    for d, p, L, a, r in sorted(rows, key=lambda x: (x[0], -x[1], x[2], x[3])):
        x = (m496 if d == 4.96 else m529).get((p, a, L))
        aud = ("%.3g s" % r["t_back"]) if r["t_back"] is not None else ("not in 300 s (hottest mean %.0f K)" % r["peak"])
        same = "yes" if (r["t_back"] is None) == (x["t_through_A"] is None) else "**no**"
        o.append("| %.2f | %d | %.2f | %.2f | %s | %s | %s | %s | %s |" % (d, p, L, a, aud, "-" if r["t_mean"] is None else "%.3g" % r["t_mean"], tcell(x), ratio(x["t_through_A"], r["t_back"]), same))
    return "\n".join(o)

if __name__ == "__main__":
    print(table_6a()); print(); print(table_6b()); print(); print(table_6c())


def table_6d():
    """README F2 lid table against mine."""
    readme = {  # (gauge, power): cells for 0.35, 0.45, 0.60, 0.80
        ("16 ga", 360): ["holds for 300 s (within 80 K of melting through)", "24 s", "6.3 s", "2.7 s"],
        ("14 ga", 360): ["holds", "back starts to melt at 190 s", "19 s", "6.0 s"],
        ("16 ga", 225): ["holds", "holds", "back starts to melt at 80 s", "13 s"],
        ("14 ga", 225): ["holds", "holds", "holds", "73 s"]}
    tha = {"16 ga": 1.52, "14 ga": 1.90}
    thb = {"16 ga": 1.59, "14 ga": 1.98}
    m496 = mine("base496"); m529 = mine("base529")
    def a_cell(r):
        if r["t_through_A"] is not None:
            return "%.3g s" % r["t_through_A"]
        i300 = r["t_eval"].index(300.0)
        extra = ""
        if r["t_back_sol"] is not None:
            extra = ", back at solidus at %.0f s" % r["t_back_sol"]
        melt = "face melts at %.3g s" % r["t_front_sol"] if r["t_front_sol"] is not None else "nothing melts"
        return "holds (%s; back %.0f K%s)" % (melt, r["Tb"][i300], extra)
    def b_cell(r):
        if r.get("t_through_B") is not None:
            return "%.3g s" % r["t_through_B"]
        return "holds"
    o = ["| lid sheet, power at the lid | absorptance | README F2 table | mine at the audit's inputs (4.96 mm spot; 1.52 or 1.90 mm): A | same: B | mine at the CAD spot and stainless gauge (5.29 mm; 1.59 or 1.98 mm): A | same: B |",
         "|---|---|---|---|---|---|---|"]
    for (ga, p), cells in readme.items():
        for a, c in zip((0.35, 0.45, 0.60, 0.80), cells):
            x = m496[(p, a, tha[ga])]; y = m529[(p, a, thb[ga])]
            o.append("| %s, %d W | %.2f | %s | %s | %s | %s | %s |" % (ga, p, a, c, a_cell(x), b_cell(x), a_cell(y), b_cell(y)))
    return "\n".join(o)
