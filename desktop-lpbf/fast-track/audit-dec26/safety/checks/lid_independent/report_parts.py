import json, glob
import numpy as np

def f(v, nd=1):
    return "-" if v is None else ("%." + str(nd) + "f") % v

def load(name):
    out = []
    for fn in sorted(glob.glob("cases_*.json")):
        for r in json.load(open(fn)):
            if r.get("set") == name:
                out.append(r)
    return out

def key(r):
    return (r["P"], r["A"], r["L_mm"])

def order(d):
    return sorted(d, key=lambda k: (-k[0], k[1], k[2]))

def checks_md():
    c = json.load(open("checks_out.json"))
    o = []
    o.append("**(a) Steady state, exact solution.** Constant k = 25 W/mK, both faces losing 60 W/m2K (linear), 100 W absorbed, 1/e2 radius 2.645 mm, 1.52 mm sheet. The exact answer is a Hankel-transform integral (finite thickness, both faces lossy). Temperature rise at the spot center:\n")
    o.append("| mesh (cells through thickness, radial cells per 1/e2 radius) | heated face, model (K) | heated face, exact (K) | back face, model (K) | back face, exact (K) |")
    o.append("|---|---|---|---|---|")
    for r in c["steady"]:
        o.append("| %d, %d | %.1f | %.1f | %.1f | %.1f |" % (r["nz"], r["n_per_w"], r["Tf_num"], r["Tf_exact"], r["Tb_num"], r["Tb_exact"]))
    r = c["steady"][1]
    o.append("\nOff-axis, thickness-averaged rise, base mesh against exact: %.1f / %.1f K at 5 mm, %.1f / %.1f K at 20 mm, %.2f / %.2f K at 60 mm. The textbook thin-plate formula (no gradient through the thickness), P/(2 pi k L) [ln(2 sqrt2 l/w) - 0.289] with l = sqrt(kL/2h), gives %.0f K, between the two faces as it should.\n" % (
        r["r5mm_num"], r["r5mm_exact"], r["r20mm_num"], r["r20mm_exact"], r["r60mm_num"], r["r60mm_exact"], r["thin_plate_center"]))
    o.append("**(b) Heating transient, exact solution.** Same sheet and source, no losses; the exact answer is the Green's-function integral for a Gaussian source on an insulated slab. Rise at the spot center, base mesh:\n")
    o.append("| time (s) | heated face, model (K) | heated face, exact (K) | back face, model (K) | back face, exact (K) |")
    o.append("|---|---|---|---|---|")
    for r in c["transient"]:
        if r["nz"] == 12:
            o.append("| %g | %.1f | %.1f | %.1f | %.1f |" % (r["t"], r["Tf_num"], r["Tf_exact"], r["Tb_num"], r["Tb_exact"]))
    o.append("\n**(c) Mesh and time-step refinement** (304 properties, radiation and convection on, 5.29 mm spot):\n")
    o.append("| case | mesh | time integration | heated face at solidus (s) | heated face at liquidus (s) | back at solidus (s) | back at liquidus (s) | heated / back face at 300 s (K) |")
    o.append("|---|---|---|---|---|---|---|---|")
    names = {"through": "360 W x 0.60, 1.52 mm", "hold": "225 W x 0.35, 1.52 mm", "marginal": "360 W x 0.35, 1.90 mm"}
    rt = ["LSODA rtol 1e-6", "LSODA rtol 1e-6", "LSODA rtol 1e-6", "LSODA rtol 1e-8", "LSODA rtol 1e-4"]
    by = {}
    for r in c["refine"]:
        by.setdefault(r["case"], []).append(r)
    for cs in ("through", "hold", "marginal"):
        for i, r in enumerate(by[cs]):
            T300 = "%.1f / %.1f" % (r["Tf"][-1], r["Tb"][-1]) if (r["t_eval"] and r["t_eval"][-1] == 300.0) else "-"
            o.append("| %s | %d x %d per w | %s | %s | %s | %s | %s | %s |" % (names[cs], r["nz"], r["n_per_w"], rt[i], f(r["t_front_sol"], 2), f(r["t_front_liq"], 2), f(r["t_back_sol"], 2), f(r["t_back_liq"], 2), T300))
        for r in c["explicit"]:
            if r["case"] == cs:
                extra = "%.1f / %.1f at %.0f s" % (r["Tf_end"], r["Tb_end"], r["t_end"]) if r["t_back_liq"] is None else "-"
                o.append("| %s | %d x %d per w | explicit Euler, dt %.2f ms | %s | %s | %s | %s | %s |" % (names[cs], r["nz"], r["n_per_w"], r["dt_ms"], f(r["t_front_sol"], 2), f(r["t_front_liq"], 2), f(r["t_back_sol"], 2), f(r["t_back_liq"], 2), extra))
    e = c["explicit"][0]
    o.append("\nEnergy balance of the explicit run to burn-through: absorbed %.0f J = stored %.0f J + lost from the faces %.0f J (residual %.1e of the input)." % (e["E_in"], e["E_store"], e["E_loss"], abs(e["balance_rel"])))
    return "\n".join(o)

def main_table(name):
    rows = load(name)
    rows.sort(key=lambda r: (-r["P"], r["A"], r["L_mm"]))
    lg = {key(r): r for r in load("long" + name[-3:])}
    o = []
    o.append("| power at sheet (W) | absorptance | absorbed (W) | sheet (mm) | heated face starts to melt, solidus (s) | heated face fully liquid (s) | back face at solidus (s) | **A: through** (back face at liquidus) (s) | B: through (melt removed) (s) | if A holds: heated / back face at 300 s (K) | A run on to 3,600 s |")
    o.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        hold = ""
        lon = ""
        if r["t_through_A"] is None:
            i300 = r["t_eval"].index(300.0)
            hold = "%.0f / %.0f" % (r["Tf"][i300], r["Tb"][i300])
            l = lg.get(key(r))
            if l is not None:
                if l["t_through_A"] is not None:
                    lon = "through at %.0f s" % l["t_through_A"]
                else:
                    lon = "steady at %.0f / %.0f K" % (l["Tf_last"], l["Tb_last"])
        tb = r.get("t_through_B")
        if tb is None:
            d = r.get("B_depth_frac", 0)
            bs = "holds" if d == 0 else ("holds (crater %.0f %% of thickness)" % (100 * d))
        else:
            bs = f(tb)
        o.append("| %d | %.2f | %.0f | %.2f | %s | %s | %s | %s | %s | %s | %s |" % (
            r["P"], r["A"], r["P"] * r["A"], r["L_mm"], f(r["t_front_sol"]), f(r["t_front_liq"]), f(r["t_back_sol"]),
            ("**%s**" % f(r["t_through_A"])) if r["t_through_A"] is not None else "**holds**", bs, hold, lon))
    return "\n".join(o)

def cell(r):
    if r is None:
        return "n/a"
    if r["t_through_A"] is not None:
        return "%.1f s" % r["t_through_A"]
    i300 = r["t_eval"].index(300.0)
    return "holds, %.0f / %.0f K" % (r["Tf"][i300], r["Tb"][i300])

def sens_table(names, labels, basename="base529", baselabel="base"):
    base = {key(r): r for r in load(basename)}
    alt = [{key(r): r for r in load(n)} for n in names]
    o = ["| power (W) | absorptance | sheet (mm) | " + baselabel + " | " + " | ".join(labels) + " |", "|---|---|---|---|" + "---|" * len(names)]
    for k in order(base):
        if all(a.get(k) is None for a in alt):
            continue
        o.append("| %d | %.2f | %.2f | %s | " % (k[0], k[1], k[2], cell(base[k])) + " | ".join(cell(a.get(k)) for a in alt) + " |")
    return "\n".join(o)

def validation_md():
    v = json.load(open("validate_out.json"))
    fits = {}
    for r in v["fit"]:
        fits[(r["L_mm"], r["P"], r["z"], r["d_mm"], r["profile"], r["model"])] = r
    pred = {(r["L_mm"], r["P"], r["z"]): r for r in v["predict"]}
    DIAM = {380: (16.8, 18.9), 590: (26.1, 29.3), 800: (35.3, 39.7)}
    o = ["| sheet (mm) | power (kW) | beam diameter, two estimates (mm) | measured mean (s) | absorptance needed, model A, Gaussian, smaller diameter | same, larger diameter | same, top-hat of the smaller diameter | model B, Gaussian, smaller diameter | at the fitted A (smaller diameter): heated face at solidus (s), peak face temperature (K) | model A time with absorptance fixed at 0.50 (s) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    seen = []
    for r in v["fit"]:
        k = (r["L_mm"], r["P"], r["z"])
        if k in seen:
            continue
        seen.append(k)
        dlo, dhi = DIAM[k[2]]
        def g(d, prof, mod):
            x = fits.get((k[0], k[1], k[2], d, prof, mod))
            if x is None:
                return "not run"
            if x["A_fit"] is None:
                return "no match: %.1f s even at absorptance 1" % float(x.get("note", "A=1 gives nan").split()[-1])
            return "%.2f" % x["A_fit"]
        a = fits[(k[0], k[1], k[2], dlo, "gauss", "A")]
        det = "%s, %.0f" % (f(a.get("t_front_sol"), 2), a["Tf_last"]) if a.get("A_fit") is not None else "-"
        p = pred.get(k)
        ps = "-" if p is None else (f(p["t_through_A"], 1) if p["t_through_A"] is not None else "holds to 300 s")
        o.append("| %d | %.1f | %.1f to %.1f | %.2f | %s | %s | %s | %s | %s | %s |" % (k[0], k[1] / 1e3, dlo, dhi, r["t_meas"], g(dlo, "gauss", "A"), g(dhi, "gauss", "A"), g(dlo, "tophat", "A"), g(dlo, "gauss", "B"), det, ps))
    return "\n".join(o)

if __name__ == "__main__":
    import sys
    print(checks_md())
