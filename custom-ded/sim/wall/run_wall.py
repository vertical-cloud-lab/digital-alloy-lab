"""Run the wall distortion cases (issue 469): thermal (thermal.py) then mechanics (mech.py).

    python run_wall.py main            # 3 alloys x 3 preheats, free and clamped plate
    python run_wall.py extra           # dwell sweep, contact sensitivity, yield, remelt, convergence
    python run_wall.py one NAB 25      # a single case, verbose
    python run_wall.py summary         # tables from out/cases/*.json -> out/summary.md, out/summary.csv

Each case writes out/cases/<id>.json (interlayer history, bow, stress profile, run times).
Set WALL_PROCS (default 2) for parallel cases.
"""
from __future__ import annotations

import json
import os
import sys
import time
from multiprocessing import Pool

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np  # noqa: E402

from mech import run_mech  # noqa: E402
from thermal import WallCase, WallThermal  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "cases")

# Absorbed power (W) at 10 mm/s for a 2 mm bead: estimates consistent with ../meltpool (1 kW IR at about 0.3
# effective coupling for CuNi/NAB; about 1 kW blue at 0.6-0.7, or 2 kW IR at 0.35, for pure Cu).
Q_ABS = {"NAB": 300.0, "CuNi70": 300.0, "Cu": 700.0}


def case_id(mat, T, tag=""):
    return f"{mat}_T{int(T)}" + (f"_{tag}" if tag else "")


def run_case(spec):
    mat, T, tag, kw, mech_opts = spec
    cid = case_id(mat, T, tag)
    path = os.path.join(OUT, cid + ".json")
    t0 = time.time()
    c = WallCase(mat=mat, T_pre_C=T, q_abs=kw.pop("q_abs", Q_ABS[mat]), label=cid, **kw)
    th = WallThermal(c).run()
    res = dict(id=cid, mat=mat, T_pre_C=T, tag=tag, q_abs=c.q_abs, v=c.v, dwell=c.dwell, h_contact=c.h_contact,
               dx_wall=c.dx_wall, seg_len=c.seg_len, sub_per_seg=c.sub_per_seg, n_cells=th.N,
               thermal_runtime_s=th.runtime, energy=th.energy, interlayer=th.interlayer)
    last_snap = [s for s in th.snaps if s["tag"] == "cooled"][0]
    res["T_after_cool"] = dict(t=last_snap["t"], wall_max=float(np.nanmax(last_snap["wall"])),
                               plate_mean=float(np.mean(last_snap["plate"])))
    res["mech"] = {}
    for name, opts in mech_opts.items():
        mm, r = run_mech(th, mat, **opts)
        res["mech"][name] = dict(opts={k: v for k, v in opts.items() if k != "every"}, bow_mm=r["bow"] * 1e3,
                                 bow_before_release_mm=r["bow_before_release"] * 1e3,
                                 center_defl_mm=float(r["defl"][np.argmin(np.abs(r["x"]))] * 1e3),
                                 x_mm=(r["x"] * 1e3).round(2).tolist(), defl_um=(r["defl"] * 1e6).round(3).tolist(),
                                 sxx_layer=r["layer"].tolist(), sxx_MPa=(r["sxx"] / 1e6).round(1).tolist(),
                                 sxx_max_MPa=float(r["sxx"].max() / 1e6), runtime_s=r["runtime"],
                                 max_iters=r["max_iters"],
                                 max_resid=float(max(x["resid"] for x in mm.log)),
                                 n_incr=len(mm.log),
                                 n_unconv=int(sum(x["resid"] > 1e-3 for x in mm.log)),
                                 resid_p95=float(np.percentile([x["resid"] for x in mm.log], 95)),
                                 resid_final=float(mm.log[-1]["resid"]),
                                 iters_mean=float(np.mean([x["iters"] for x in mm.log])))
    res["total_runtime_s"] = time.time() - t0
    os.makedirs(OUT, exist_ok=True)
    with open(path, "w") as f:
        json.dump(res, f)
    il = th.interlayer
    print(f"{cid}: interlayer L10 {il[min(9, len(il) - 1)]['T_mean']:.0f} L{len(il)} {il[-1]['T_mean']:.0f} C; "
          + ", ".join(f"{k} bow {v['bow_mm']:.3f} mm" for k, v in res["mech"].items())
          + f" ({res['total_runtime_s']:.0f} s)", flush=True)
    return cid


FREE_CLAMP = {"free": dict(support="free"), "clamped": dict(support="clamped")}
FREE = {"free": dict(support="free")}


def main_specs():
    return [(m, T, "", {}, FREE_CLAMP) for m in ("NAB", "CuNi70", "Cu") for T in (25.0, 200.0, 400.0)]


def extra_specs():
    """Sensitivities sized to run in about 25 min on 2 cores (the full-height 80-layer wall unless noted)."""
    s = []
    for m in ("NAB", "Cu"):
        for d in (0.0, 20.0):
            s.append((m, 25.0, f"dwell{int(d)}", dict(dwell=d), FREE))
    # contact conductance to the heater: thermal only (interlayer temperature)
    s.append(("NAB", 25.0, "hc100", dict(h_contact=100.0), {}))
    s.append(("NAB", 25.0, "hc1000", dict(h_contact=1000.0), {}))
    s.append(("Cu", 400.0, "hc100", dict(h_contact=100.0), {}))
    s.append(("NAB", 25.0, "variants", {}, {
        "free_sy450": dict(support="free", sy_scale=450 / 262),
        "free_born_at_snapshot": dict(support="free", born_at_solidus=False),
        "free_remelt": dict(support="free", remelt_below=True),
    }))
    # resolution checks on a 20-layer (10 mm) wall: base, half the time step, half the wall cell, twice the increments
    for tag, kw in (("conv_base", {}), ("conv_fine_time", dict(seg_len=5e-3, sub_per_seg=4)),
                    ("conv_fine_mesh", dict(dx_wall=0.5e-3)), ("conv_mid_incr", dict(snap_mid=True))):
        s.append(("NAB", 25.0, tag, dict(n_layers=20, **kw), FREE))
    return s


def summary():
    rows = []
    for fn in sorted(os.listdir(OUT)):
        if fn.endswith(".json"):
            rows.append(json.load(open(os.path.join(OUT, fn))))
    lines = ["| Case | Alloy | Preheat C | Interlayer C at layer 1 / 10 / 40 / 80 | Wall foot C at end | "
             "Bow free (mm) | Bow clamped, released (mm) | Max wall sxx (MPa) | Energy err |",
             "|---|---|---|---|---|---|---|---|---|"]
    csv = ["id,mat,T_pre_C,tag,q_abs_W,dwell_s,il1_C,il10_C,il40_C,il80_C,il_max_C,foot_end_C,bow_free_mm,"
           "bow_clamped_mm,bow_clamped_before_release_mm,sxx_max_free_MPa,energy_rel_err,thermal_s,total_s"]
    for r in rows:
        il = r["interlayer"]
        g = lambda n: il[min(n, len(il)) - 1]["T_mean"]  # noqa: E731
        nan = dict(bow_mm=float("nan"), sxx_max_MPa=float("nan"))
        mf = r["mech"].get("free", next(iter(r["mech"].values()), nan))
        mc = r["mech"].get("clamped")
        lines.append(f"| {r['id']} | {r['mat']} | {r['T_pre_C']:.0f} | {g(1):.0f} / {g(10):.0f} / {g(40):.0f} / "
                     f"{g(80):.0f} | {il[-1]['T_wall_foot']:.0f} | {mf['bow_mm']:.3f} | "
                     f"{(mc['bow_mm'] if mc else float('nan')):.3f} | {mf['sxx_max_MPa']:.0f} | "
                     f"{r['energy']['rel_err']:.1e} |")
        csv.append(",".join(str(x) for x in [
            r["id"], r["mat"], r["T_pre_C"], r["tag"], r["q_abs"], r["dwell"], round(g(1), 1), round(g(10), 1),
            round(g(40), 1), round(g(80), 1), round(max(x["T_mean"] for x in il), 1), round(il[-1]["T_wall_foot"], 1),
            round(mf["bow_mm"], 4) if r["mech"] else "", round(mc["bow_mm"], 4) if mc else "", round(mc["bow_before_release_mm"], 4) if mc else "",
            round(mf["sxx_max_MPa"], 1) if r["mech"] else "", f"{r['energy']['rel_err']:.2e}", round(r["thermal_runtime_s"], 1),
            round(r["total_runtime_s"], 1)]))
        for k, v in r["mech"].items():
            if k not in ("free", "clamped"):
                lines.append(f"|  {r['id']} / {k} | | | | | {v['bow_mm']:.3f} | | {v['sxx_max_MPa']:.0f} | |")
                csv.append(f"{r['id']}/{k},{r['mat']},{r['T_pre_C']},{k},,,,,,,,,{v['bow_mm']:.4f},,,{v['sxx_max_MPa']:.1f},,,")
    open(os.path.join(HERE, "out", "summary.md"), "w").write("\n".join(lines) + "\n")
    open(os.path.join(HERE, "out", "summary.csv"), "w").write("\n".join(csv) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "main"
    procs = int(os.environ.get("WALL_PROCS", "2"))
    if what == "one":
        m, T = sys.argv[2], float(sys.argv[3])
        run_case((m, T, "", {}, FREE_CLAMP))
    elif what == "summary":
        summary()
    else:
        specs = main_specs() if what == "main" else extra_specs() if what == "extra" else main_specs() + extra_specs()
        if len(sys.argv) > 2:
            specs = [s for s in specs if case_id(s[0], s[1], s[2]) in sys.argv[2:]]
        with Pool(procs) as p:
            for cid in p.imap_unordered(run_case, specs):
                pass
        summary()
