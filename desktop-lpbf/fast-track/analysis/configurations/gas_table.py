"""Gas flow for the configuration comparison, step 1: the table that is already in the repo (PR 294, 2026-12-11).

Reads analysis/out/cfd/cfd.json (the Ø40 bed in the box and in FT-1V's cube, 27 L/min) and ft1t3.json (the T3 bed at
86 L/min: as drawn, and with the fix, three 100 mesh screens and a deflector pin, each on three meshes) and writes one
record per bed, metric and mesh to out/configurations/gas/results.json (status "from repo", source = file:key), plus
from_repo.csv. Nothing is computed here beyond unit changes (shares to percent).

    /tmp/venv/bin/python gas_table.py
"""
from __future__ import annotations

import csv
import json

import gas_results as R

CFD = R.FT / "analysis" / "out" / "cfd"
TAG = "from-repo"

FT0_NOTE = ("FT-0 is FT-1's first half (README): the same Saginaw box, slot nozzle, collector, Ø40 plate and 27 L/min, "
            "without the piston and recoater stages, the hopper and the blade (layers are spread by hand with a 48 mm "
            "bar parked at +x). It was never run on its own: these are FT-1-d40's numbers. The stage and hopper sit "
            "outside the jet, so the sheet over the plate should be the same; the box circulation is not.")


def d40_rows(cfg, key, c, what, headline=True):
    """Records for a Ø40 cross-flow case of cfd.json['cross'][key]."""
    src = f"analysis/out/cfd/cfd.json:cross.{key}"
    z3, sh, cap, pr = c["speed_over_build_area"]["z3"], c["bed_shear_Pa"], c["capture"], c["pressure"]
    kw = dict(variant=what, mesh="medium", cells=c["cells"], flow_L_min=c["nozzle_lpm"], headline=headline)
    note = f"{what}; k-omega SST, {c['cells']:,} cells, {int(c['time'])} iterations"
    ba = "over the Ø30 build area"
    rows = [
        R.rec(cfg, "argon_flow", c["nozzle_lpm"], "L/min", "from repo", src + ".nozzle_lpm", "2.5 m/s mean in the 45 x 4 mm slot", **kw),
        R.rec(cfg, "sheet_speed_3mm_mean", z3["mean"], "m/s", "from repo", src + ".speed_over_build_area.z3.mean", f"3 mm above the bed, {ba}; {note}", **kw),
        R.rec(cfg, "sheet_speed_3mm_min", z3["min"], "m/s", "from repo", src + ".speed_over_build_area.z3.min", f"3 mm above the bed, {ba}", **kw),
        R.rec(cfg, "sheet_speed_3mm_max", z3["max"], "m/s", "from repo", src + ".speed_over_build_area.z3.max", f"3 mm above the bed, {ba}", **kw),
        R.rec(cfg, "bed_shear_max", sh["build_area_d30"]["max"], "Pa", "from repo", src + ".bed_shear_Pa.build_area_d30.max",
              f"{ba}; the 63 um pick-up band is {R.PICKUP_LO:.3f}-{R.PICKUP_HI:.3f} Pa", **kw),
        R.rec(cfg, "bed_shear_max_plate", sh["plate_d40"]["max"], "Pa", "from repo", src + ".bed_shear_Pa.plate_d40.max", "over the whole Ø40 plate", **kw),
        R.rec(cfg, "bed_shear_mean", sh["build_area_d30"]["mean"], "Pa", "from repo", src + ".bed_shear_Pa.build_area_d30.mean", ba, **kw),
        R.rec(cfg, "bed_shear_share_above_pickup_low", 100 * sh["build_area_d30"]["frac_area_above_63um_low"], "%", "from repo",
              src + ".bed_shear_Pa.build_area_d30.frac_area_above_63um_low", f"share of the build area over {R.PICKUP_LO:.3f} Pa", **kw),
        R.rec(cfg, "bed_shear_share_above_pickup_high", 100 * sh["build_area_d30"]["frac_area_above_63um_high"], "%", "from repo",
              src + ".bed_shear_Pa.build_area_d30.frac_area_above_63um_high", f"share of the build area over {R.PICKUP_HI:.3f} Pa", **kw),
        R.rec(cfg, "fume_caught", 100 * cap["captured"], "%", "from repo", src + ".capture.captured",
              f"{cap['n']} tracers from 0.5-3 mm over the build area that enter the collector on the first pass", **kw),
        R.rec(cfg, "fume_escaped", 100 * cap["escaped"], "%", "from repo", src + ".capture.escaped", "tracers that leave the jet into the enclosure", **kw),
        R.rec(cfg, "fume_stalled", 100 * cap["stalled"], "%", "from repo", src + ".capture.stalled",
              "tracers that stop at the collector's lower lip (all of them released 0.5 mm up)", **kw),
        R.rec(cfg, "box_pressure", pr["box_under_slide_minus_outlet_Pa"], "Pa", "from repo", src + ".pressure.box_under_slide_minus_outlet_Pa",
              "enclosure over the collector's port (hose and filter not included)", **kw),
        R.rec(cfg, "nozzle_pressure", pr["inlet_minus_outlet_Pa"], "Pa", "from repo", src + ".pressure.inlet_minus_outlet_Pa",
              "slot channel's inlet over the collector's port", **kw),
    ]
    return rows


def t3_rows(key, c, what, headline):
    cfg = "FT-1T3"
    src = f"analysis/out/cfd/ft1t3.json:cases.{key}"
    hs, sh, fu, pr = c["horizontal_speed_m_s"], c["bed_shear_Pa"], c["fume_tracers_plate_0p5_3mm"], c["pressure_Pa"]
    kw = dict(variant=what, mesh=c["res"], cells=c["cells"], flow_L_min=c["lpm"], headline=headline)
    note = f"{what}; k-omega SST, {c['res']} mesh, {c['cells']:,} cells"
    b, p = hs["blanks_all"]["z3"], hs["plate"]["z3"]
    rows = [
        R.rec(cfg, "argon_flow", c["lpm"], "L/min", "from repo", src + ".lpm", "2.99 m/s mean in the 120 x 4 mm slot", **kw),
        R.rec(cfg, "sheet_speed_3mm_mean", b["mean"], "m/s", "from repo", src + ".horizontal_speed_m_s.blanks_all.z3.mean",
              f"horizontal speed 3 mm above the bed over the three 104 x 13 mm blanks; {note}", **kw),
        R.rec(cfg, "sheet_speed_3mm_min", b["min"], "m/s", "from repo", src + ".horizontal_speed_m_s.blanks_all.z3.min", "over the three blanks", **kw),
        R.rec(cfg, "sheet_speed_3mm_max", b["max"], "m/s", "from repo", src + ".horizontal_speed_m_s.blanks_all.z3.max", "over the three blanks", **kw),
        R.rec(cfg, "sheet_speed_3mm_share_ge_2p5", 100 * b["share_ge_2p5"], "%", "from repo", src + ".horizontal_speed_m_s.blanks_all.z3.share_ge_2p5",
              "share of the three blanks' area at 2.5 m/s or more, 3 mm up", **kw),
        R.rec(cfg, "sheet_speed_3mm_mean_plate", p["mean"], "m/s", "from repo", src + ".horizontal_speed_m_s.plate.z3.mean", "over the 112 x 51 mm plate", **kw),
        R.rec(cfg, "sheet_speed_3mm_min_plate", p["min"], "m/s", "from repo", src + ".horizontal_speed_m_s.plate.z3.min", "over the 112 x 51 mm plate", **kw),
        R.rec(cfg, "sheet_speed_3mm_share_ge_2p5_plate", 100 * p["share_ge_2p5"], "%", "from repo", src + ".horizontal_speed_m_s.plate.z3.share_ge_2p5",
              "share of the 112 x 51 mm plate at 2.5 m/s or more, 3 mm up", **kw),
        R.rec(cfg, "bed_shear_max", sh["blanks_all"]["max"], "Pa", "from repo", src + ".bed_shear_Pa.blanks_all.max",
              f"over the three blanks; the 63 um pick-up band is {R.PICKUP_LO:.3f}-{R.PICKUP_HI:.3f} Pa", **kw),
        R.rec(cfg, "bed_shear_max_plate", sh["plate"]["max"], "Pa", "from repo", src + ".bed_shear_Pa.plate.max", "over the 112 x 51 mm plate", **kw),
        R.rec(cfg, "bed_shear_mean", sh["blanks_all"]["mean"], "Pa", "from repo", src + ".bed_shear_Pa.blanks_all.mean", "over the three blanks", **kw),
        R.rec(cfg, "bed_shear_share_above_pickup_low", 100 * sh["blanks_all"]["frac_area_above_0p053"], "%", "from repo",
              src + ".bed_shear_Pa.blanks_all.frac_area_above_0p053", f"share of the blanks' area over {R.PICKUP_LO:.3f} Pa", **kw),
        R.rec(cfg, "bed_shear_share_above_pickup_high", 100 * sh["blanks_all"]["frac_area_above_0p118"], "%", "from repo",
              src + ".bed_shear_Pa.blanks_all.frac_area_above_0p118", f"share of the blanks' area over {R.PICKUP_HI:.3f} Pa", **kw),
        R.rec(cfg, "bed_shear_share_above_pickup_high_plate", 100 * sh["plate"]["frac_area_above_0p118"], "%", "from repo",
              src + ".bed_shear_Pa.plate.frac_area_above_0p118", f"share of the plate over {R.PICKUP_HI:.3f} Pa", **kw),
        R.rec(cfg, "fume_caught", 100 * fu["caught"], "%", "from repo", src + ".fume_tracers_plate_0p5_3mm.caught",
              f"{fu['n']} tracers from 0.5-3 mm over the plate that enter the collector on the first pass", **kw),
        R.rec(cfg, "fume_escaped", 100 * fu["escaped"], "%", "from repo", src + ".fume_tracers_plate_0p5_3mm.escaped", "tracers that leave the jet into the box", **kw),
        R.rec(cfg, "fume_stalled", 100 * fu["stalled"], "%", "from repo", src + ".fume_tracers_plate_0p5_3mm.stalled", "tracers that stop before the collector", **kw),
        R.rec(cfg, "box_pressure", pr["box"], "Pa", "from repo", src + ".pressure_Pa.box",
              "box over the collector's two port ends (branches, tee, main and filter not included)", **kw),
        R.rec(cfg, "nozzle_pressure", pr["inlet_static"], "Pa", "from repo", src + ".pressure_Pa.inlet_static",
              "static pressure in the feed bore at the fitting, over the port ends", **kw),
    ]
    return rows


def main():
    cfd = json.loads((CFD / "cfd.json").read_text())
    t3 = json.loads((CFD / "ft1t3.json").read_text())
    rows = []
    box = cfd["cross"]["v2-sst"]
    rows += d40_rows("FT-1-d40", "v2-sst", box, "Ø40 bed in the Saginaw box, CAD v2 (round 3)")
    for r in d40_rows("FT-0", "v2-sst", box, "Ø40 bed in the Saginaw box, CAD v2 (round 3): FT-1-d40's case"):
        r["note"] = (r["note"] + ". " if r["note"] else "") + FT0_NOTE
        rows.append(r)
    rows += d40_rows("FT-1V", "ft1v-sst", cfd["cross"]["ft1v-sst"],
                     "Ø40 bed in the 12 in. cube, CAD v1 (round 2; the cube's cross-flow was not re-run on v2)")
    for key, what, head in (("coarse", "as drawn", False), ("medium", "as drawn", False), ("fine", "as drawn", True),
                            ("fix2_coarse", "fix: 3 screens + pin", False), ("fix2_medium", "fix: 3 screens + pin", False),
                            ("fix2_fine", "fix: 3 screens + pin", True)):
        rows += t3_rows(key, t3["cases"][key], what, head)
    thr = cfd["threshold_shao_lu_Pa"]
    rows += [R.rec("all", "pickup_shear_63um_low", thr["63um_g0.000165"], "Pa", "from repo", "analysis/out/cfd/cfd.json:threshold_shao_lu_Pa.63um_g0.000165",
                   "Shao & Lu (2000) threshold for loose 63 um AlSi10Mg in argon, cohesion 1.65e-4 N/m"),
             R.rec("all", "pickup_shear_63um_high", thr["63um_g0.0005"], "Pa", "from repo", "analysis/out/cfd/cfd.json:threshold_shao_lu_Pa.63um_g0.0005",
                   "the same with cohesion 5e-4 N/m")]
    R.put(TAG, records=rows, meta={"from_repo": {"cfd.json": "analysis/out/cfd/cfd.json", "ft1t3.json": "analysis/out/cfd/ft1t3.json",
                                                 "note": "status 'from repo' rows are copied, not re-run"}})
    cols = ["config", "variant", "mesh", "cells", "flow_L_min", "metric", "value", "unit", "status", "headline", "source", "note"]
    with open(R.OUT / "from_repo.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    # a compact view
    pick = ("argon_flow", "sheet_speed_3mm_mean", "sheet_speed_3mm_min", "sheet_speed_3mm_share_ge_2p5", "bed_shear_max",
            "bed_shear_max_plate", "fume_caught", "fume_escaped", "box_pressure")
    seen = {}
    for r in rows:
        if r["config"] == "all":
            continue
        seen.setdefault((r["config"], r.get("variant"), r.get("mesh"), r.get("cells")), {})[r["metric"]] = r["value"]
    print("| config | case | mesh (cells) | " + " | ".join(pick) + " |")
    print("|---|---|---|" + "---:|" * len(pick))
    for (cfg, var, mesh, cells), m in seen.items():
        print(f"| {cfg} | {var} | {mesh} ({cells:,}) | " + " | ".join(("%.4g" % m[k]) if k in m else "n/a" for k in pick) + " |")
    print(len(rows), "records ->", R.F)


if __name__ == "__main__":
    main()
