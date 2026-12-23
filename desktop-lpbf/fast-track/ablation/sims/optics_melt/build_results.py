#!/usr/bin/env python3
"""Build results/optics_melt/optics_melt_results.csv and the figures from the factorial, the Eagar-Tsai maps, the window
cone check and (when present) the laserbeamFoam 25/100 C tracks (issue 558).

  python build_results.py --factorial br_factorial.csv --et et_results.json --cone window_cone.json
         [--lbf lbf_tracks.json] --out ../../results/optics_melt
"""
import argparse
import csv
import json
import math
import pathlib

import numpy as np

CORE_LIM = 1.0
BR_SRC = "desktop-lpbf/analysis/optics/back-reflection/sim (issue 451 tracer), sims/optics_melt/br_cell.py"
ROWS = []


def add(aid, variant, metric, value, unit, base, label, source, job, notes=""):
    d = None if (base is None or value is None) else value - base
    ROWS.append([aid, variant, metric, "" if value is None else f"{value:.6g}", unit,
                 "" if base is None else f"{base:.6g}", "" if d is None else f"{d:.6g}", label, source, job, notes])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--factorial", required=True)
    ap.add_argument("--et", required=True)
    ap.add_argument("--cone", required=True)
    ap.add_argument("--lbf")
    ap.add_argument("--job-br", default="16498783")
    ap.add_argument("--job-et", default="16498859")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    fac = list(csv.DictReader(open(a.factorial)))

    def g(tilt, slide, wedge, ring, ko, scan, surf):
        for r in fac:
            if (int(r["tilt_deg"]), int(r["slide"]), int(r["wedge_deg"]), int(r["ring"]), int(r["keepout"]), r["scan"],
                    r["surface"]) == (tilt, slide, wedge, ring, ko, scan, surf):
                return r
        raise KeyError((tilt, slide, wedge, ring, ko, scan, surf))

    # ---- back-reflection: variants against the BOM design (no tilt, uncoated slide, level window, no ring, keep-out on)
    base = (0, 1, 0, 0, 1)
    variants = {
        "O1": [("no_cover_slide", (0, 0, 0, 0, 1))],
        "O2": [("add_head_tilt_1deg (BOM has none: baseline = no_head_tilt)", (1, 1, 0, 0, 1))],
        "O4": [("add_return_ring_O12", (0, 1, 0, 1, 1)), ("add_ring_and_tilt_1deg", (1, 1, 0, 1, 1))],
        "O5": [("add_window_wedge_2deg", (0, 1, 2, 0, 1))],
        "O6_keepout": [("no_keepout_16mm", (0, 1, 0, 0, 0))],
        "O2_combo": [("tilt_1deg+ring", (1, 1, 0, 1, 1)), ("tilt_1deg+wedge_2deg+ring", (1, 1, 2, 1, 1)),
                     ("tilt_1deg+wedge_2deg+ring, no_cover_slide", (1, 0, 2, 1, 1))],
        "O2_sign": [("head_tilt_1deg_WRONG_way", None), ("window_wedge_2deg_WRONG_way", None)],
    }
    metrics = [("core_W_rule", "W into fiber core, worst point, hatch rule"), ("cladding_W_rule", "W into cladding, worst point, hatch rule"),
               ("housing_W_rule", "W on collimator housing, worst point, hatch rule"), ("mirrors_W_rule", "W on first scan mirror, worst point")]
    for surf in ("polished", "blasted", "pool", "powder"):
        for aid, vs in variants.items():
            if aid == "O2_sign":
                continue
            for name, cell in vs:
                for mkey, mdesc in metrics:
                    if surf != "pool" and mkey == "housing_W_rule":
                        pass
                    b = g(*base, "t3", surf)
                    v = g(*cell, "t3", surf)
                    add({"O6_keepout": "O6", "O2_combo": "O2+O4+O5"}.get(aid, aid), name, f"{surf}: {mdesc}", float(v[mkey]), "W", float(b[mkey]),
                        "model", BR_SRC, a.job_br, "400 W, FT-1T3 plate, k 0.58-0.86, worst over scan points r >= 16 mm; "
                        "uncoated slide (BOM); 'model' = physical-optics ray trace, not a measurement")
    # sign errors (setup errors), pool only
    for surf in ("pool",):
        for name, cell in (("head_tilt_1deg_WRONG_way", (-1, 1, 0, 0, 1)), ("window_wedge_2deg_WRONG_way", (0, 1, -2, 0, 1))):
            for mkey, mdesc in metrics:
                b = g(*base, "t3", surf)
                v = g(*cell, "t3", surf)
                add("O2" if "tilt" in name else "O5", name, f"{surf}: {mdesc}", float(v[mkey]), "W", float(b[mkey]), "model", BR_SRC,
                    a.job_br, "setup error: sign wrong")
    # any-direction bound for the pool (if ftctl's hatch rule failed)
    for aid, name, cell in (("O1", "no_cover_slide", (0, 0, 0, 0, 1)), ("O2", "add_head_tilt_1deg", (1, 1, 0, 0, 1)),
                            ("O5", "add_window_wedge_2deg", (0, 1, 2, 0, 1))):
        b, v = g(*base, "t3", "pool"), g(*cell, "t3", "pool")
        for mkey, mdesc in (("core_W_any", "core"), ("cladding_W_any", "cladding")):
            add(aid, name, f"pool: W into {mdesc}, worst point, ANY scan direction (no hatch rule)",
                float(v[mkey]), "W", float(b[mkey]), "model", BR_SRC, a.job_br, "bound if ftctl's hatch rule failed")
    # all-surface core worst and the limit
    for name, cell in (("baseline", base), ("no_cover_slide", (0, 0, 0, 0, 1)), ("add_head_tilt_1deg", (1, 1, 0, 0, 1)),
                       ("tilt_1deg+wedge_2deg+ring", (1, 1, 2, 1, 1))):
        worst = max(float(g(*cell, "t3", s)["core_W_rule"]) for s in ("polished", "blasted", "pool", "powder"))
        add("O1-O5", name, "core W, worst over the four surfaces (limit 1 W)", worst, "W", None, "model", BR_SRC, a.job_br,
            f"limit: {CORE_LIM} W core (fiber-fuse ~1 W; back-reflection README, Thresholds D); {'PASS' if worst <= CORE_LIM else 'FAIL'}")
    # keep-out: Ø40 bed too
    for surf in ("polished", "pool"):
        for ko in (1, 0):
            for mkey, mdesc in (("core_W_rule", "core"), ("mirrors_W_rule", "first scan mirror"), ("housing_W_rule", "housing")):
                v = g(0, 1, 0, 0, ko, "bed", surf)
                b = g(0, 1, 0, 0, 1, "bed", surf)
                add("O6", f"O40 bed, keep-out {'on (r>=16)' if ko else 'off (r>=10)'}", f"{surf}: W {mdesc}, worst point", float(v[mkey]), "W",
                    float(b[mkey]), "model", BR_SRC, a.job_br, "O40 bed centered (0,0), lens axis (0,-30)")

    # return ring: the forward beam's clip (Gaussian 1/e2 radius 2.5 mm through a bore of radius 6 mm, run_ring.clip)
    for dec in (0.0, 0.5, 1.0, 1.5):
        n = 1201
        w = 2.5
        x = np.linspace(-4 * w - dec, 4 * w + dec, n)
        X, Y = np.meshgrid(x, x)
        I = np.exp(-2 * (X ** 2 + Y ** 2) / w ** 2)
        share = float(I[np.hypot(X - dec, Y) > 6.0].sum() / I.sum())
        add("O4", "add_return_ring_O12", f"forward beam clipped by the ring, bore centered {dec:g} mm off", 400 * share, "W", 0.0, "model",
            "desktop-lpbf/analysis/optics/back-reflection/sim/run_ring.py clip()", "local", "Gaussian 1/e2 radius 2.5 mm at 400 W")
    # ---- window cone (O3)
    cone = json.load(open(a.cone))
    for key, v in cone.items():
        if not key.startswith(("T3", "O40")):
            continue
        r152 = [r for r in v["rows"] if abs(r["z_mm"] - 152.025) < 1e-6][0]
        add("O3", "small_window_O50.8", f"{key}: aperture needed at z 152 (chief rays + 2w beam)", r152["needed_diameter_mm"], "mm",
            None, "model", "sims/optics_melt/window_cone.py (beamline.chief_angles)", "local",
            f"clear aperture {cone['O50.8_aperture_mm']} mm: {'passes' if r152['passes_O50_8'] else 'FAILS'}; chief rays alone {r152['diameter_chief_only_mm']:.1f} mm")
    for key, v in cone["window_fluence"].items():
        add("O3", "window fluence", f"{key}: peak irradiance on the window / fluence per pass", v["pass_fluence_J_cm2"], "J/cm2", None, "model",
            "sims/optics_melt/window_cone.py", "local", f"static peak {v['peak_W_cm2']:.0f} W/cm2, w {v['w_mm']:.2f} mm; CW, no published CW LIDT")

    # ---- Eagar-Tsai
    et = json.load(open(a.et))
    src_et = "desktop-lpbf/fast-track/process/meltpool.py pv_map; sims/optics_melt/et_maps.py"
    for A in (0.14, 0.199):
        for T0 in (25, 200):
            k = f"A{A}_T{T0}"
            m = et["maps"][k]
            base_k = f"A{A}_T200"
            for var, T in (("T0=200C (baseline)" if T0 == 200 else "no_bed_heater_T0=25C", None),):
                add("H1", var, f"A={A}: window area (no LOF, King<30)", m["window_area_Wms"], "W*m/s", et["maps"][base_k]["window_area_Wms"],
                    "model", src_et, a.job_et, f"P 100-400 W x v 0.1-3 m/s box = {m['box_area_Wms']:.0f} W*m/s; 110 um spot, 0.10 mm hatch, 30 um layer")
                add("H1", var, f"A={A}: window area, depth/width calibrated to laserbeamFoam", m["calibrated"]["window_area_Wms"], "W*m/s",
                    et["maps"][base_k]["calibrated"]["window_area_Wms"], "model", src_et, a.job_et,
                    f"W x {m['calibrated']['W_scale']:.2f}, D x {m['calibrated']['D_scale']:.2f} (median laserbeamFoam / E-T, 200 C tracks)")
                pt = et["point"][k]
                bp = et["point"][base_k]
                for f_, u, nm in (("tang", "", "Tang sum at 255 W, 1.25 m/s (<=1 ok)"), ("NH", "", "King NH at 255 W, 1.25 m/s (<30 ok)"),
                                  ("W_um", "um", "width at 255 W, 1.25 m/s"), ("D_um", "um", "depth at 255 W, 1.25 m/s")):
                    add("H1", var, f"A={A}: {nm}", pt[f_], u, bp[f_], "model", src_et, a.job_et)
                for tag, sW, sD in (("E-T", 1.0, 1.0), ("calibrated", m["calibrated"]["W_scale"], m["calibrated"]["D_scale"])):
                    Wc, Dc = sW * pt["W_um"], sD * pt["D_um"]
                    hmax = Wc * math.sqrt(max(1 - (30.0 / Dc) ** 2, 0.0)) / 1000.0
                    Wb, Db = sW * bp["W_um"], sD * bp["D_um"]
                    hb = Wb * math.sqrt(max(1 - (30.0 / Db) ** 2, 0.0)) / 1000.0
                    add("H1", var, f"A={A}: widest hatch with Tang <= 1 at 255 W, 1.25 m/s ({tag})", hmax, "mm", hb, "model", src_et, a.job_et,
                        "30 um layer; the fast-track hatch is 0.10 mm")
                add("H1", var, f"A={A}: Tang sum at 255 W, calibrated depth", m["calibrated"]["tang_at_ft_point"], "", et["maps"][base_k]["calibrated"]["tang_at_ft_point"],
                    "model", src_et, a.job_et, "calibrated to laserbeamFoam (503)")
                add("H1", var, f"A={A}: lowest power without lack of fusion at 1.25 m/s", et["margins"][k]["P_min_no_lof"], "W",
                    et["margins"][base_k]["P_min_no_lof"], "model", src_et, a.job_et, f"margin at 255 W = {255 - et['margins'][k]['P_min_no_lof']:.0f} W")
                add("H1", var, f"A={A}: highest power below keyhole (King<30) at 1.25 m/s", et["margins"][k]["P_max_no_keyhole"], "W",
                    et["margins"][base_k]["P_max_no_keyhole"], "model", src_et, a.job_et, "capped by the 600 W search limit")
            # O1 transmission
            for lab, nm in (("slides_removed_uncoated", "no_cover_slide (BOM uncoated slide, +7.1 % at the plate)"),
                            ("slides_removed_vcoat", "no_cover_slide (V-coated slide case, +0.5 %)")):
                p = et["point"][f"{k}_{lab}"]
                add("O1", nm, f"T0={T0}C A={A}: Tang sum at the same laser setting", p["tang"], "", et["point"][k]["tang"], "model", src_et, a.job_et,
                    f"bed power {p['P']:.0f} W for the laser setting that gave 255 W through the slide")
                add("O1", nm, f"T0={T0}C A={A}: King NH at the same laser setting", p["NH"], "", et["point"][k]["NH"], "model", src_et, a.job_et)
    cs = et["calibration_summary"]
    for kk in ("Asim", "0.14", "0.199"):
        add("H1", "calibration", f"median laserbeamFoam / E-T depth at A={kk}", cs["D_ratio_median"][kk], "", None, "model", src_et, a.job_et,
            f"{cs['n']} AlSi10Mg tracks, 200 C plate (503)")
        add("H1", "calibration", f"median laserbeamFoam / E-T width at A={kk}", cs["W_ratio_median"][kk], "", None, "model", src_et, a.job_et, "")
    if a.lbf and pathlib.Path(a.lbf).exists():
        ser = list(csv.DictReader(open(a.lbf)))
        last = {}
        for r in ser:
            last[r["case"]] = r                     # rows are in time order
        refs = [c for c in last if "T25" not in c and "T100" not in c][0]
        job = {"T25": "16497984", "T100": "16497985"}
        for case, r in last.items():
            T0 = round(float(r["T0_K"]) - 273.15)
            tag = "T25" if case.endswith("T25") else "T100" if case.endswith("T100") else "200C ref (503)"
            done = float(r["t_ms"]) >= 0.82 - 1e-6
            for pl, nm in (("xsec1", "x1 section (0.35 mm)"), ("xsec", "mid section (0.60 mm)")):
                if r.get(f"width_{pl}_um") in (None, "") or float(r[f"beam_past_{pl}_um"]) < 110.0:
                    continue          # the pool's widest part has not gone past yet
                # Tang sum as 503 forms it: hatch 0.10 mm over the width, 30 um layer over (depth below the substrate + layer)
                tang = lambda rr: (100.0 / float(rr[f"width_{pl}_um"])) ** 2 + (30.0 / (float(rr[f"depth_{pl}_um"]) + 30.0)) ** 2
                add("H1", f"laserbeamFoam T0={T0}C" + ("" if done else " (partial run)"),
                    f"ref track 255 W, 1.25 m/s, 110 um, 5 um cells: Tang sum at {nm}", tang(r), "", tang(last[refs]),
                    "simulated", "ORC abl558-melt (503's case, only T0 changed); sims/optics_melt/lbf_xsec_series.py",
                    job.get(tag[:4], "503: 16496944-63"), "(0.10 mm / width)^2 + (30 um / (depth + 30 um))^2; <= 1 fuses; "
                    f"run at t = {float(r['t_ms']):.3f} ms of 0.82; baseline = 503's 200 C track at the same section")
                for f_, u in (("width", "um"), ("depth", "um")):
                    v = float(r[f"{f_}_{pl}_um"])
                    b = lasts = last[refs].get(f"{f_}_{pl}_um")
                    add("H1", f"laserbeamFoam T0={T0}C" + ("" if done else " (partial run)"),
                        f"ref track 255 W, 1.25 m/s, 110 um, 5 um cells: fusion-zone {f_} at {nm}", v, u, float(b) if b else None,
                        "simulated", "ORC abl558-melt (503's case, only T0 changed); sims/optics_melt/lbf_xsec_series.py",
                        job.get(tag[:4], "503: 16496944-63"), f"run at t = {float(r['t_ms']):.3f} ms of 0.82; beam {float(r['beam_past_'+pl+'_um']):.0f} um past the plane; "
                        "depth below the substrate top; the x1 section sits in the start-up transient")
    # ---- rows the system model picks directly (fixed names)
    for A in (0.14, 0.199):
        k25, k200 = f"A{A}_T25", f"A{A}_T200"
        for key, name in (("tang_at_ft_point", f"tang_ft_point_A{A}_cal"), ("P_min_no_lof_at_1.25", f"p_min_no_lof_W_A{A}_cal")):
            v25, v200 = et["maps"][k25]["calibrated"][key], et["maps"][k200]["calibrated"][key]
            add("H1", "T25", name, v25, "" if "tang" in key else "W", v200, "model", src_et, a.job_et,
                "Eagar-Tsai calibrated to laserbeamFoam (503, 200 C tracks: W x %.2f, D(+30 um layer) x %.2f), 110 um spot, 0.10 mm hatch, 30 um; baseline = T200; "
                "Tang <= 1 is fusion-safe%s" % (et["maps"][k25]["calibrated"]["W_scale"], et["maps"][k25]["calibrated"]["D_scale"],
                                               "; None/blank = no power up to 400 W works" if v25 is None else ""))
    cs_ = et["maps"]["A0.14_T25"]["calibrated"]
    pt0 = et["point"]["A0.14_T25"]; pt1 = et["point"]["A0.14_T25_slides_removed_uncoated"]
    cal_t = lambda p_: (100.0 / (cs_["W_scale"] * p_["W_um"])) ** 2 + (30.0 / (cs_["D_scale"] * p_["D_um"])) ** 2
    add("O1", "no_cover_slide", "tang_ft_point_A0.14_T25_slides_removed", cal_t(pt1), "", cal_t(pt0), "model", src_et, a.job_et,
        "calibrated Tang, A 0.14, 25 C plate; same laser setting, bed power 255 -> %.0f W (BOM uncoated slide, transmission 0.915 -> 0.980); baseline = 255 W with slide. "
        "With a V-coated slide the gain is only +0.5 %%" % pt1["P"])
    for key, nm in (("window_needed_t3_mm", "T3 plate 112 x 51"), ("window_needed_d40_mm", "O40 bed")):
        worst = max(cone[f"{nm}, k {k}"]["rows"][3]["needed_diameter_mm"] for k in (0.58, 0.72, 0.86))
        add("O3", "small_window_O50.8", key, worst, "mm", 90.0, "model", "sims/optics_melt/window_cone.py", "local",
            "aperture needed at the window's lower face (z 152.0): smallest circle holding every chief ray plus 2 w (beam radius), worst over k 0.58-0.86; "
            "baseline = the O100 window's 90 mm clear aperture as drawn (beamline.py WIN_Z note, Edmund #29-606); the small window offers 50.8 mm. "
            + ("FAILS for T3" if worst > 50.8 else "passes"))
    for name, cell in (("as_drawn_baseline", base), ("no_cover_slide", (0, 0, 0, 0, 1)), ("add_head_tilt_1deg", (1, 1, 0, 0, 1))):
        aid = {"as_drawn_baseline": "baseline", "no_cover_slide": "O1", "add_head_tilt_1deg": "O2"}[name]
        for key, mname in (("core_W_rule", "fiber_core_W_worst"), ("cladding_W_rule", "fiber_cladding_W_worst")):
            w_ = max(float(g(*cell, "t3", sf)[key]) for sf in ("polished", "blasted", "pool", "powder"))
            b_ = max(float(g(*base, "t3", sf)[key]) for sf in ("polished", "blasted", "pool", "powder"))
            add(aid, name, mname, w_, "W", b_, "model", BR_SRC, a.job_br,
                "400 W, T3 plate, 16 mm keep-out on, ftctl hatch rule on, worst over polished/blasted/melt pool/powder (pool dominates). "
                + ("Core limit 1 W = fiber-fuse threshold, back-reflection README sec. 1 'Thresholds (D)' and the fiber-fuse paragraph (~1 W); no maker publishes a limit. "
                   + ("PASS" if w_ <= 1.0 else "FAIL") if "core" in mname else "No published cladding limit (data gap); compare with the baseline only."))
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "optics_melt_results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("ablation_id,variant,metric,value,unit,baseline_value,delta,label,source,job_id,notes".split(","))
        w.writerows(ROWS)
    print(len(ROWS), "rows")


if __name__ == "__main__":
    main()
