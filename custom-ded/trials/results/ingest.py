"""Read the trial's measurements, fit the effective absorptance and apply the decision map (issue 513).

    python custom-ded/trials/results/ingest.py                  # reads results/*.csv, writes results/out/
    python custom-ded/trials/results/ingest.py --make-example   # writes a synthetic trial to results/example/ and ingests it

What it does:
1. Finds each fusion threshold from the tracks (and one-bead walls): the midpoint between the highest power that did
   not fuse and the lowest that did. If nothing fused, the threshold is censored above the highest power tried.
2. Turns each threshold into an effective absorptance, eta = A_base x P_fusion,base / P*, with the PR 471 model run
   at that machine's spot, speed, layer and preheat (plan.thresholds).
3. Fits eta again from each fused track's measured depth and half-width (the model's depth and width against net
   absorbed power, plus the powder's melting enthalpy from the measured bead size).
4. Applies decision-map rows 1-3: the eta CuDED-1 needs for a 1 or 1.5 kW laser (../out/decision_thresholds.csv),
   the preheat ratio, and whether the X2 and the MX agree.
5. Reports relative density (Archimedes), catchment and the gradient's composition error.

The example is synthetic: it draws a "true" eta inside the published band (0.30 for NAB, 0.33 for CuNi 90/10), adds
3 % scatter to each track's threshold and 5 % to each depth and width, and is there only to test this script.
"""

import csv
import math
import os
import random
import statistics
import sys
from collections import OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
TRIALS = os.path.dirname(HERE)
sys.path.insert(0, TRIALS)
import plan  # noqa: E402  (also puts ../sim/meltpool on the path)
from plan import ALLOYS, MACHINES, an  # noqa: E402

MODEL_KEY = {"NAB": "NAB", "CuNi": "CuNi90", "C71500": "CuNi70"}
TEMPLATES = OrderedDict([
    ("tracks.csv", ["test_id", "machine", "feedstock", "power_W", "speed_mm_s", "feed_g_min", "layer_h_mm", "preheat_C",
                    "tilt_deg", "fused", "width_um", "height_um", "depth_um", "notes"]),
    ("walls.csv", ["test_id", "machine", "feedstock", "power_W", "speed_mm_s", "layer_h_mm", "layers", "fused",
                   "width_mm", "height_mm", "notes"]),
    ("density.csv", ["specimen_id", "test_id", "state", "mass_air_g", "mass_water_g", "water_T_C",
                     "ref_density_g_cm3", "ref_basis", "notes"]),
    ("hardness.csv", ["specimen_id", "test_id", "height_mm", "HV1", "notes"]),
    ("conductivity.csv", ["specimen_id", "test_id", "method", "frequency_kHz", "probe_mm", "height_mm", "iacs_pct",
                          "T_C", "notes"]),
    ("catchment.csv", ["test_id", "plate_before_g", "plate_after_g", "powder_fed_g", "fed_basis", "notes"]),
    ("gradient.csv", ["step", "set_ni_wt", "measured_ni_wt", "method", "height_mm", "HV1", "iacs_pct", "notes"]),
    ("powder_log.csv", ["jar_id", "feedstock", "lot", "cut_um", "mass_out_g", "date_out", "destination", "mass_back_g",
                        "date_back", "O_ppm_before", "O_ppm_after", "notes"]),
])


def read(d, name):
    p = os.path.join(d, name)
    if not os.path.exists(p):
        return []
    with open(p, newline="") as fh:
        return [r for r in csv.DictReader(fh) if any((v or "").strip() for v in r.values())]


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def geom(machine):
    m = MACHINES[machine]
    return m["spot"] / 4.0, m["w"]


def a_base(akey):
    return ALLOYS[akey].A["IR1070"][1][1]


# ---------------------------------------------------------------------------------------------------------------
# thresholds and absorptance
# ---------------------------------------------------------------------------------------------------------------
def bracket(points):
    """points: [(P, fused)]. Returns (P_lo, P_hi, n_inconsistent): fusion lies between P_lo and P_hi."""
    fused = sorted(P for P, f in points if f)
    unfused = sorted(P for P, f in points if not f)
    if not fused:
        return (max(unfused) if unfused else None, None, 0)
    p_hi = fused[0]
    below = [P for P in unfused if P < p_hi]
    return (max(below) if below else None, p_hi, sum(1 for P in unfused if P > p_hi))


def threshold_rows(tracks, walls):
    groups = defaultdict(list)
    for r in tracks:
        if fnum(r.get("tilt_deg")) not in (None, 0.0):
            continue
        k = ("plate", r["machine"], r["feedstock"], fnum(r["speed_mm_s"]), fnum(r["layer_h_mm"]), fnum(r["preheat_C"]) or 25.0)
        groups[k].append((fnum(r["power_W"]), r["fused"].strip().lower() == "yes"))
    for r in walls:
        k = ("wall", r["machine"], r["feedstock"], fnum(r["speed_mm_s"]), fnum(r["layer_h_mm"]), 25.0)
        groups[k].append((fnum(r["power_W"]), r["fused"].strip().lower() == "yes"))
    out = []
    for (geo, mach, fk, v, h, T0), pts in sorted(groups.items(), key=lambda kv: str(kv[0])):
        akey = MODEL_KEY[fk]
        sigma, w = geom(mach)
        th = plan.thresholds(akey, sigma, w, h * 1e-3, T0, v)
        Pb = th[f"P_fusion_{geo}"]
        lo, hi, bad = bracket(pts)
        A0 = a_base(akey)
        if hi is None:
            Pstar, kind = lo, "censored: no fusion up to"
            eta_lo, eta_hi = None, A0 * Pb / lo if lo else None
        elif lo is None:
            Pstar, kind = hi, "below the lowest power tried:"
            eta_lo, eta_hi = A0 * Pb / hi, None
        else:
            Pstar, kind = 0.5 * (lo + hi), "bracketed"
            eta_lo, eta_hi = A0 * Pb / hi, A0 * Pb / lo
        eta = A0 * Pb / Pstar if kind == "bracketed" else None
        out.append(OrderedDict(case=f"{geo}, {T0:g} C", machine=mach, feedstock=fk, alloy=akey, v_mm_s=v, layer_mm=h,
                               P_lo=lo, P_hi=hi, kind=kind, P_star=Pstar, model_P_fusion_base=round(Pb),
                               eta=eta, eta_lo=eta_lo, eta_hi=eta_hi, inconsistent=bad, n=len(pts)))
    return out


def eta_from_size(r):
    """eta from one fused track's depth and half-width, with the powder melted in its measured bead."""
    akey = MODEL_KEY[r["feedstock"]]
    a = ALLOYS[akey]
    sigma, w0 = geom(r["machine"])
    v = fnum(r["speed_mm_s"])
    T0 = fnum(r["preheat_C"]) or 25.0
    P = fnum(r["power_W"])
    wd, hd, dd = (fnum(r.get(k)) for k in ("width_um", "height_um", "depth_um"))
    pe, _ = plan.profiles(akey, sigma, T0 + 273.15, v, w0)
    dT = a.Tl - (T0 + 273.15)
    out = {}
    if wd and hd:
        P_powder = a.rho * (2.0 / 3.0) * wd * 1e-6 * hd * 1e-6 * v * 1e-3 * a.melt_enthalpy(T0 + 273.15)
    else:
        P_powder = 0.0
    if dd and dd > 0:
        out["eta_depth"] = (an.power_for(pe, "g_depth", dd * 1e-6, dT) + P_powder) / P
    if wd:
        out["eta_width"] = (an.power_for(pe, "g_width", 0.5 * wd * 1e-6, dT) + P_powder) / P
    return out


# ---------------------------------------------------------------------------------------------------------------
# synthetic example
# ---------------------------------------------------------------------------------------------------------------
TRUE_ETA = {"NAB": 0.30, "CuNi90": 0.33}  # synthetic, inside the published band (0.24-0.41 and 0.26-0.46)


def make_example(d, seed=513):
    rnd = random.Random(seed)
    os.makedirs(d, exist_ok=True)
    matrix = read(TRIALS, "matrix.csv")
    tracks, walls = [], []

    def fuses(P, Pstar):
        return P > Pstar * (1 + 0.03 * rnd.gauss(0, 1))

    def track_row(r, P, T0):
        akey = MODEL_KEY[r["feedstock"]]
        a = ALLOYS[akey]
        sigma, w0 = geom(r["machine"])
        v, h = float(r["speed_mm_s"]), float(r["layer_h_mm"])
        th = plan.thresholds(akey, sigma, w0, h * 1e-3, T0, v)
        Pstar = a_base(akey) * th["P_fusion_plate"] / TRUE_ETA[akey]
        f = fuses(P, Pstar)
        row = OrderedDict((k, "") for k in TEMPLATES["tracks.csv"])
        row.update(test_id=r["test_id"], machine=r["machine"], feedstock=r["feedstock"], power_W=f"{P:.0f}",
                   speed_mm_s=r["speed_mm_s"], feed_g_min=r["feed_g_min"], layer_h_mm=r["layer_h_mm"],
                   preheat_C=f"{T0:g}", tilt_deg=r["tilt_deg"] or "0", fused="yes" if f else "no",
                   notes="synthetic (ingest.py --make-example)")
        if f:
            pe, _ = plan.profiles(akey, sigma, T0 + 273.15, v, w0)
            dT = a.Tl - (T0 + 273.15)
            wd = w0 * 1e6 * (1 + 0.05 * rnd.gauss(0, 1))
            hd = h * 1e3 * (1 + 0.05 * rnd.gauss(0, 1))
            P_powder = a.rho * (2 / 3) * wd * 1e-6 * hd * 1e-6 * v * 1e-3 * a.melt_enthalpy(T0 + 273.15)
            net = TRUE_ETA[akey] * P - P_powder
            dep = float(an.size_at(pe, "g_depth", net, dT)) * 1e6 * (1 + 0.05 * rnd.gauss(0, 1))
            hw = float(an.size_at(pe, "g_width", net, dT)) * 1e6 * (1 + 0.05 * rnd.gauss(0, 1))
            row.update(width_um=f"{2 * hw:.0f}", height_um=f"{hd:.0f}", depth_um=f"{max(dep, 0):.0f}")
        return row

    coarse = defaultdict(list)
    for r in matrix:
        if r["block"] in ("single tracks", "single tracks, 400 C plate", "single tracks, tilted"):
            T0 = float(r["preheat_C"] or 25)
            row = track_row(r, float(r["power_W"]), T0)
            tracks.append(row)
            if r["block"] != "single tracks, tilted":
                coarse[(r["machine"], r["feedstock"], r["speed_mm_s"], r["layer_h_mm"], T0)].append(row)
    for r in matrix:  # fine ladder: centered on the coarse bracket, on the 400 C plate if the cold one never fused
        if r["block"] != "single tracks, fine ladder" or r["power_W"].split()[0] == "":
            continue
        k = int(r["power_W"].split("coarse threshold ")[1].split(" x")[0])
        step = plan.FINE_STEP_W[r["machine"]]
        T0 = 25.0
        pts = [(float(x["power_W"]), x["fused"] == "yes") for x in coarse[(r["machine"], r["feedstock"], r["speed_mm_s"], r["layer_h_mm"], 25.0)]]
        lo, hi, _ = bracket(pts)
        if hi is None:
            T0 = 400.0
            pts = [(float(x["power_W"]), x["fused"] == "yes") for x in coarse[(r["machine"], r["feedstock"], r["speed_mm_s"], r["layer_h_mm"], 400.0)]]
            lo, hi, _ = bracket(pts)
        if hi is None or lo is None:
            continue
        center = plan.round_to(0.5 * (lo + hi), step)
        tracks.append(track_row(r, center + k * step, T0))
    for r in matrix:
        if r["block"] == "one-bead walls":
            akey = MODEL_KEY[r["feedstock"]]
            sigma, w0 = geom(r["machine"])
            v, h = float(r["speed_mm_s"]), float(r["layer_h_mm"])
            th = plan.thresholds(akey, sigma, w0, h * 1e-3, 25, v)
            Pstar = a_base(akey) * th["P_fusion_wall"] / TRUE_ETA[akey]
            row = OrderedDict((k, "") for k in TEMPLATES["walls.csv"])
            row.update(test_id=r["test_id"], machine=r["machine"], feedstock=r["feedstock"], power_W=r["power_W"],
                       speed_mm_s=r["speed_mm_s"], layer_h_mm=r["layer_h_mm"], layers=r["specimen"].split(",")[1].split()[0],
                       fused="yes" if fuses(float(r["power_W"]), Pstar) else "no", notes="synthetic")
            walls.append(row)
    dens, catch = [], []
    for r in matrix:
        if r["block"] in ("wall", "density cubes") and r["machine"] in MACHINES:
            rho_ref = plan.RHO[MODEL_KEY[r["feedstock"]]]
            rel = 0.990 + 0.006 * rnd.gauss(0, 1)
            m_air = float(r["deposit_g"]) * 0.8
            rho_w = water_density(21.0)
            m_w = m_air - m_air * rho_w / (rel * rho_ref)
            dens.append(OrderedDict(specimen_id=f"{r['test_id']}-{len(dens) + 1}", test_id=r["test_id"], state="machined",
                                    mass_air_g=f"{m_air:.4f}", mass_water_g=f"{m_w:.4f}", water_T_C="21.0",
                                    ref_density_g_cm3=f"{rho_ref:.3f}", ref_basis="synthetic", notes="synthetic"))
            fed = float(r["fed_g_ce50"])
            ce = min(0.9, max(0.1, 0.45 + 0.05 * rnd.gauss(0, 1)))
            catch.append(OrderedDict(test_id=r["test_id"], plate_before_g="250.00", plate_after_g=f"{250 + ce * fed:.2f}",
                                     powder_fed_g=f"{fed:.2f}", fed_basis="synthetic", notes="synthetic"))
    grad = []
    for r in matrix:
        if r["block"] == "two-feeder Cu-Ni gradient":
            ni = float(r["specimen"].split("wt% Ni")[0].split()[-1]) if "wt% Ni" in r["specimen"] else None
            if ni is None:
                continue
            grad.append(OrderedDict(step=len(grad) + 1, set_ni_wt=f"{ni:g}",
                                    measured_ni_wt=f"{max(0.0, ni + 0.7 * rnd.gauss(0, 1)):.1f}", method="synthetic",
                                    height_mm=f"{2 + 4 * len(grad):.0f}", HV1="", iacs_pct="", notes="synthetic"))
    for name, rows in (("tracks.csv", tracks), ("walls.csv", walls), ("density.csv", dens), ("catchment.csv", catch),
                       ("gradient.csv", grad)):
        write(os.path.join(d, name), rows, TEMPLATES[name])


# ---------------------------------------------------------------------------------------------------------------
# other measurements
# ---------------------------------------------------------------------------------------------------------------
def water_density(T):
    """g/cm3, pure air-free water, 0-40 C (Kell 1975 polynomial, as used in ASTM-style Archimedes worksheets)."""
    num = 999.83952 + 16.945176 * T - 7.9870401e-3 * T**2 - 46.170461e-6 * T**3 + 105.56302e-9 * T**4 - 280.54253e-12 * T**5
    return num / (1 + 16.879850e-3 * T) / 1000.0


def write(path, rows, header):
    with open(path, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=header, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(rows)


def fmt(x, nd=3):
    return "" if x is None else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))


def ingest(d):
    tracks, walls = read(d, "tracks.csv"), read(d, "walls.csv")
    thr = threshold_rows(tracks, walls)
    L = [f"# Trial results ({'synthetic example' if d.endswith('example') else 'measured'})", "",
         "Written by `ingest.py`. Thresholds: midpoint between the highest power that did not fuse and the lowest that "
         "did. eta = A_base x P_fusion,base / P* (PR 471 model at each machine's geometry).", "",
         "## 1. Fusion thresholds and effective absorptance", "",
         "| Case | Machine | Feedstock | v (mm/s) | layer (mm) | Bracket (W) | P* (W) | eta | eta range | out-of-order tracks |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for t in thr:
        br = f"{fmt(t['P_lo'], 0)}-{fmt(t['P_hi'], 0)}" if t["kind"] == "bracketed" else f"{t['kind']} {fmt(t['P_star'], 0)}"
        rng = (f"{fmt(t['eta_lo'])}-{fmt(t['eta_hi'])}" if t["eta_lo"] is not None and t["eta_hi"] is not None
               else f"below {fmt(t['eta_hi'])}" if t["eta_hi"] is not None else f"above {fmt(t['eta_lo'])}")
        L.append(f"| {t['case']} | {t['machine']} | {t['feedstock']} | {t['v_mm_s']:g} | {t['layer_mm']:g} | {br} | "
                 f"{fmt(t['P_star'], 0) if t['kind'] == 'bracketed' else ''} | {fmt(t['eta'])} | {rng} | {t['inconsistent']} |")
    # eta from sizes
    by = defaultdict(lambda: defaultdict(list))
    for r in tracks:
        if r["fused"].strip().lower() == "yes" and fnum(r.get("tilt_deg")) in (None, 0.0):
            e = eta_from_size(r)
            for k, v in e.items():
                by[(r["machine"], r["feedstock"])][k].append(v)
    L += ["", "## 2. eta from each fused track's depth and width (median, with the number of tracks)", "",
          "| Machine | Feedstock | eta from depth | eta from half-width |", "|---|---|---|---|"]
    eta_best = {}
    for (mach, fk), e in sorted(by.items()):
        dep = e.get("eta_depth", [])
        wid = e.get("eta_width", [])
        L.append(f"| {mach} | {fk} | {statistics.median(dep):.3f} (n={len(dep)}) | "
                 f"{statistics.median(wid):.3f} (n={len(wid)}) |" if dep and wid else f"| {mach} | {fk} | | |")
    # best eta per machine and alloy: median of bracketed plate thresholds
    for t in thr:
        if t["eta"] is not None and t["case"].startswith("plate"):
            eta_best.setdefault((t["machine"], t["alloy"]), []).append(t["eta"])
    L += ["", "## 3. Do the X2 and the MX agree? (decision map row 3: within about 15 %)", "",
          "| Alloy | eta, X2 (median of bracketed plate thresholds) | eta, MX | MX / X2 | Spot scaling holds? |",
          "|---|---|---|---|---|"]
    eta_alloy = {}
    for akey in ("NAB", "CuNi90"):
        x2, mx = eta_best.get(("X2", akey)), eta_best.get(("MX", akey))
        ex2 = statistics.median(x2) if x2 else None
        emx = statistics.median(mx) if mx else None
        ratio = emx / ex2 if ex2 and emx else None
        eta_alloy[akey] = ex2 if ex2 else emx
        L.append(f"| {akey} | {fmt(ex2)} | {fmt(emx)} | {fmt(ratio, 2)} | "
                 f"{'' if ratio is None else ('yes' if abs(ratio - 1) <= 0.15 else 'no: use the X2 alone')} |")
    # decision rule 1
    dec = read(os.path.join(TRIALS, "out"), "decision_thresholds.csv")
    L += ["", "## 4. Laser power (decision map row 1): measured eta against the eta CuDED-1 needs", "",
          "eta is the X2's where it has one (the smaller extrapolation), else the MX's.", "",
          "| Alloy | v (mm/s) | Case | eta measured | needed for 1 kW | needed for 1.5 kW | Verdict |", "|---|---|---|---|---|---|---|"]
    for r in dec:
        if r["laser"] != "1 kW":
            continue
        akey = r["alloy"]
        e = eta_alloy.get(akey)
        n15 = next(float(x["eta_needed"]) for x in dec if (x["alloy"], x["v_mm_s"], x["case"], x["laser"]) ==
                   (akey, r["v_mm_s"], r["case"], "1.5 kW"))
        n10 = float(r["eta_needed"])
        if e is None:
            verdict = ""
        elif abs(e / n10 - 1) <= 0.05:
            verdict = "borderline for 1 kW (within 5 %): run the fine ladder at this speed, or plan 1.5 kW"
        else:
            verdict = "1 kW suffices" if e >= n10 else "1.5 kW suffices" if e >= n15 else "more than 1.5 kW"
        L.append(f"| {akey} | {r['v_mm_s']} | {r['case']} | {fmt(e)} | {n10:.3f} | {n15:.3f} | {verdict} |")
    # preheat ratio
    L += ["", "## 5. Preheat ratio (decision map row 2): P*(400 C) / P*(25 C), same machine, speed and layer", "",
          "| Machine | Feedstock | v (mm/s) | ratio | note |", "|---|---|---|---|---|"]
    pl = {(t["machine"], t["feedstock"], t["v_mm_s"], t["layer_mm"], t["case"]): t for t in thr if t["case"].startswith("plate")}
    for (mach, fk, v, h, case), t in sorted(pl.items(), key=lambda kv: str(kv[0])):
        if case != "plate, 400 C":
            continue
        c = pl.get((mach, fk, v, h, "plate, 25 C"))
        if not c:
            continue
        if c["kind"] == "bracketed" and t["kind"] == "bracketed":
            L.append(f"| {mach} | {fk} | {v:g} | {t['P_star'] / c['P_star']:.2f} | |")
        elif t["kind"] == "bracketed" and c["kind"].startswith("censored"):
            L.append(f"| {mach} | {fk} | {v:g} | below {t['P_star'] / c['P_star']:.2f} | cold threshold above {c['P_star']:.0f} W |")
    # density and catchment
    dens = read(d, "density.csv")
    if dens:
        L += ["", "## 6. Archimedes density", "", "| Specimen | State | Density (g/cm3) | Relative |", "|---|---|---|---|"]
        for r in dens:
            ma, mw, T = fnum(r["mass_air_g"]), fnum(r["mass_water_g"]), fnum(r["water_T_C"]) or 20.0
            rho = ma * water_density(T) / (ma - mw)
            L.append(f"| {r['specimen_id']} | {r['state']} | {rho:.3f} | {rho / fnum(r['ref_density_g_cm3']):.2%} |")
    catch = read(d, "catchment.csv")
    if catch:
        ces = [(fnum(r["plate_after_g"]) - fnum(r["plate_before_g"])) / fnum(r["powder_fed_g"]) for r in catch]
        L += ["", "## 7. Catchment (decision map row 5)", "",
              f"{len(ces)} walls and cubes: median {statistics.median(ces):.0%}, range {min(ces):.0%}-{max(ces):.0%}. "
              "Replace the 30 / 50 / 70 % cases in ../lab-fit/feedstock_use.csv with the median."]
    grad = read(d, "gradient.csv")
    if grad:
        err = [fnum(r["measured_ni_wt"]) - fnum(r["set_ni_wt"]) for r in grad if fnum(r["measured_ni_wt"]) is not None]
        L += ["", "## 8. Gradient composition (decision map row 7)", "",
              f"{len(err)} steps: largest error {max(abs(e) for e in err):.1f} wt% Ni, mean {statistics.mean(err):+.1f}. "
              f"Rule: within about +-1.5 wt% -> blending in the head works: "
              f"{'yes' if max(abs(e) for e in err) <= 1.5 else 'no'}."]
    os.makedirs(os.path.join(d, "out"), exist_ok=True)
    with open(os.path.join(d, "out", "ingest_summary.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    return thr, eta_alloy


def main():
    if "--make-example" in sys.argv:
        d = os.path.join(HERE, "example")
        make_example(d)
    elif "--example" in sys.argv:
        d = os.path.join(HERE, "example")
    else:
        d = HERE
    if d == HERE and not read(d, "tracks.csv"):
        print("results/tracks.csv has no data yet; try --make-example")
        return 0
    thr, eta = ingest(d)
    print(f"{len(thr)} thresholds; eta by alloy: " + ", ".join(f"{k} {v:.3f}" for k, v in eta.items() if v))
    if d.endswith("example"):
        errs = {k: abs(eta[k] / TRUE_ETA[k] - 1) for k in TRUE_ETA if eta.get(k)}
        print("recovered vs synthetic truth: " + ", ".join(f"{k} {e:.1%}" for k, e in errs.items()))
        return 0 if errs and max(errs.values()) <= 0.05 else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
