"""Gas-flow headline columns that columns_areas.py does not already give (gas/results.json; imported by columns_areas).

  - the mesh check: the change between the two finest meshes in hand for the sheet speed and the peak bed shear, and
    a plain verdict (gas_post.py's 'convergence' list; for FT-1T3 the repo's three-mesh study of the fix);
  - spatter (gas_spatter.py): per alloy, the share of droplets carried off (collector or past the plate's downstream
    edge), back on the build area, on the cover slide, and the same launches' share back on the build area in still
    argon, each the plain mean over the five sizes 10, 30, 60, 100 and 150 um (equal weights); and the largest size
    cleared. Only the headline spatter run of a configuration is read.
"""
from __future__ import annotations

import json

import columns as C
import gas_results as GR

M = "machine"
SRC = "analysis/out/configurations/gas/results.json"
SIZES = (10, 30, 60, 100, 150)


def _recs():
    return C._RECS or []


def _conv():
    try:
        return json.loads(GR.F.read_text()).get("convergence", [])
    except Exception:
        return []


def _conv_row(cfg, metric):
    rows = [r for r in _conv() if r.get("config") == cfg and r.get("metric") == metric and r.get("tag") == "mesh-study"]
    return rows[0] if rows else None


def mesh_change(metric):
    """Change in percent between the two finest meshes (FT-1T3: today's CAD medium to fine once run, else the repo's study)."""
    def g(row):
        r = _conv_row(row["config_id"], metric)
        if r is None and row["config_id"] == "FT-1T3":           # no T3 case of today's in hand: the repo's study alone
            import gas_post as GP
            c = json.loads((GR.FT / "analysis" / "out" / "cfd" / "ft1t3.json").read_text())["cases"]
            fn = GP.KEYS_T3[metric][0]
            m, f = float(fn(c["fix2_medium"])), float(fn(c["fix2_fine"]))
            return float(f"{100 * (f - m) / f:.3g}"), "from repo", "analysis/out/cfd/ft1t3.json"
        if r is None:
            return None
        if "repo_fix2" in r and "fine" not in r:              # today's CAD not yet run on the fine mesh: the repo's study
            v = r["repo_fix2"].get("change_pct_medium_to_fine")
            return None if v is None else (v, "from repo", "analysis/out/cfd/ft1t3.json")
        v = r.get("change_pct")
        return None if v is None else (v, "simulated", SRC)
    return g


def mesh_verdict(metric):
    def g(row):
        r = _conv_row(row["config_id"], metric)
        if r is None or not r.get("verdict"):
            return None
        lv = [k for k in ("coarse", "mid", "medium", "fine", "xfine") if k in r]
        if len(lv) >= 2 and "repo_fix2" not in r:
            return f"{r['verdict']} ({lv[-2]} to {lv[-1]} mesh)".replace("xfine", "x 0.63"), "simulated", SRC
        return r["verdict"], "simulated", SRC
    return g


def spatter_mean(metric, alloy):
    def g(row):
        cfg = row["config_id"]
        vals = {}
        for r in _recs():
            if (r.get("area") == "gas" and r.get("config") == cfg and r.get("metric") == metric and r.get("headline")
                    and str(r.get("variant", "")).startswith(alloy + " ")):
                vals.setdefault(r["variant"], r["value"])
        want = [f"{alloy} {d} um" for d in SIZES]
        if not all(w in vals for w in want):
            return None
        return sum(vals[w] for w in want) / len(want), "simulated", SRC
    return g


def spatter_cleared(alloy):
    def g(row):
        for r in _recs():
            if (r.get("area") == "gas" and r.get("config") == row["config_id"] and r.get("metric") == "spatter_largest_diameter_cleared"
                    and r.get("headline") and r.get("variant") == alloy):
                return r["value"], "simulated", SRC
        return None
    return g


C.col("gas_mesh_change_speed_pct", "%", M, "mesh check: change in the mean sheet speed 3 mm over the build area between the two finest meshes run "
      "(FT-1T3: the repo's medium to fine mesh of the fix)", mesh_change("sheet_speed_3mm_mean"))
C.col("gas_mesh_change_shear_pct", "%", M, "mesh check: change in the peak bed shear between the same two meshes", mesh_change("bed_shear_max"))
C.col("gas_mesh_verdict_speed", "", M, "plain verdict of the mesh check on the sheet speed (settled within 2 %, 5 %, 10 %, or not settled)",
      mesh_verdict("sheet_speed_3mm_mean"))
C.col("gas_mesh_verdict_shear", "", M, "plain verdict of the mesh check on the peak bed shear", mesh_verdict("bed_shear_max"))
for _al, _pre in (("AlSi10Mg", "alsi10mg"), ("316L", "ss316l")):
    C.col(f"gas_spatter_{_pre}_carried_off_pct", "%", M,
          f"{_al} spatter droplets (10-150 um, 1-10 m/s, 30-90 deg, equal weights) carried into the collector or past the plate's downstream edge",
          spatter_mean("spatter_carried_off", _al))
    C.col(f"gas_spatter_{_pre}_back_on_build_pct", "%", M, f"{_al} droplets that land back on the build area with the gas on",
          spatter_mean("spatter_back_on_build_area", _al))
    C.col(f"gas_spatter_{_pre}_back_on_build_still_pct", "%", M, f"the same {_al} launches landing back on the build area in still argon",
          spatter_mean("spatter_back_on_build_area_still_argon", _al))
    C.col(f"gas_spatter_{_pre}_on_cover_slide_pct", "%", M, f"{_al} droplets that reach the cover slide under the window",
          spatter_mean("spatter_on_cover_slide", _al))
    C.col(f"gas_spatter_{_pre}_largest_cleared_um", "um", M,
          f"largest {_al} droplet size (of 10, 30, 60, 100, 150 um) such that it and every smaller size leave under 5 % on the build area",
          spatter_cleared(_al))


def peak_over(threshold):
    """The headline peak bed shear (columns_areas' gas getter) as a percentage of one edge of the pick-up band."""
    def g(row):
        import columns_areas as CA
        x = CA.gas("bed_shear_max")(row)
        if x is None:
            return None
        return 100.0 * float(x[0]) / threshold, x[1], x[2]
    return g


C.col("gas_peak_shear_over_band_bottom_pct", "%", M,
      f"peak bed shear over the BOTTOM of the 63 um pick-up band ({GR.PICKUP_LO:.4f} Pa, Shao & Lu with cohesion 1.65e-4 N/m): "
      "over 100 % means loose powder may lift at the peak", peak_over(GR.PICKUP_LO))
C.col("gas_peak_shear_over_band_top_pct", "%", M,
      f"peak bed shear over the TOP of the band ({GR.PICKUP_HI:.4f} Pa, cohesion 5e-4 N/m): over 100 % means even cohesive powder lifts",
      peak_over(GR.PICKUP_HI))
