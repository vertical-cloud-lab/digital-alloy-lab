"""Q3, the gas over a hot bed: the heated half-chamber cases (cht/gas_case.py), run and summarized.

Every case is the Pareto study's T3 half chamber (`../../../pareto/gas-cfd/`) as a buoyantSimpleFoam case in the
OpenCFD v2406 image (cht/frun.sh, two ranks): argon by Sutherland's law, k-omega SST, the bed (the well block's top,
|x| <= 68, |y| <= 45.5 mm) at a fixed temperature, the deck at 40 C, the nozzle and collector at 46 and 79 C.

    python runs.py run <case> [<case> ...]     # write, solve, post (out/q3/<case>.json)
    python runs.py post <case>                 # post only
    python runs.py table                       # the summary table (out/q3/summary.json)
    python runs.py row <cases.csv> <case>      # one row of the ORC campaign (orc/cases.csv)

The numbers per case: post_heat.summarize (heat to the gas, h, shear in Pa on the plate and the bars, the gas under
the slide, the walls) and the Pareto study's gpost metrics (the sheet 3 mm up, the fume tracer, spatter). gpost's
shear and pressures assume the incompressible runs' kinematic fields, so they are dropped here (post_heat's shear is
the compressible solver's, in Pa); its spatter uses a constant gas density, 1.61 kg/m3, against 0.9-1.4 near a
200-255 C bed, which is a small error in drag next to the size spread.
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
CPL = HERE.parent
REPO = CPL.parents[3]
sys.path.insert(0, str(CPL / "cht"))
sys.path.insert(0, str(REPO / "desktop-lpbf/pareto/gas-cfd"))
import gas_case as GC  # noqa: E402
import post_heat as PH  # noqa: E402
import gpost  # noqa: E402

ROOT = pathlib.Path(os.environ.get("CPL_RUNS", "/tmp/cpl"))
OUT = CPL / "out/q3"
FRUN = CPL / "cht/frun.sh"
STUDIES = REPO / "desktop-lpbf/pareto/gas-cfd/out/studies"


def opt_spec(lpm=100.0):
    s = json.loads((STUDIES / "OPT_T3.json").read_text())["spec"]
    s["noz"]["lpm"] = float(lpm)
    return s


def ref_spec(lpm=86.0):
    s = json.loads((STUDIES / "REF_T3.json").read_text())["spec"]
    s["noz"]["lpm"] = float(lpm)
    return s


# name: (res, bed C, gravity, spec factory or None, start-from case or None, iterations)
CASES = {
    "h200_xc": dict(res="xcoarse", tbed=200.0, src="iso_xcoarse"),
    "nog200_xc": dict(res="xcoarse", tbed=200.0, gravity=False, src="heat_xcoarse"),
    "h255_xc": dict(res="xcoarse", tbed=255.0, src="heat_xcoarse"),
    "hold5_xc": dict(res="xcoarse", tbed=200.0, spec=lambda: ref_spec(5.0), src="heat_xcoarse", iters=1200),
    "h200_c": dict(res="coarse", tbed=200.0, iters=800),
    "h200_m": dict(res="medium", tbed=200.0, iters=800),
    "h200_f": dict(res="fine", tbed=200.0, iters=800),
    # the sweep (flow and nozzle; heated bed)
    "ref60_xc": dict(res="xcoarse", tbed=200.0, spec=lambda: ref_spec(60.0), src="heat_xcoarse"),
    "ref110_xc": dict(res="xcoarse", tbed=200.0, spec=lambda: ref_spec(110.0), src="heat_xcoarse"),
    "opt70_xc": dict(res="xcoarse", tbed=200.0, spec=lambda: opt_spec(70.0)),
    "opt100_xc": dict(res="xcoarse", tbed=200.0, spec=lambda: opt_spec(100.0), src="opt70_xc"),
    "opt130_xc": dict(res="xcoarse", tbed=200.0, spec=lambda: opt_spec(130.0), src="opt70_xc"),
    "opt100_255_xc": dict(res="xcoarse", tbed=255.0, spec=lambda: opt_spec(100.0), src="opt70_xc"),
    # the OPT nozzle's mesh check (the Pareto pick's numbers above are x-coarse)
    "opt100_c": dict(res="coarse", tbed=200.0, spec=lambda: opt_spec(100.0), iters=800),
    "opt100_m": dict(res="medium", tbed=200.0, spec=lambda: opt_spec(100.0), iters=800),
    # the flow sweep on the medium mesh (the response surface's other flows; 86 / 100 L/min are h200_m / opt100_m)
    "ref60_m": dict(res="medium", tbed=200.0, spec=lambda: ref_spec(60.0), iters=800),
    "ref110_m": dict(res="medium", tbed=200.0, spec=lambda: ref_spec(110.0), iters=800),
    "opt70_m": dict(res="medium", tbed=200.0, spec=lambda: opt_spec(70.0), iters=800),
    "opt130_m": dict(res="medium", tbed=200.0, spec=lambda: opt_spec(130.0), iters=800),
    # held out of the fits: they test the quadratics between their runs
    "ref75_m": dict(res="medium", tbed=200.0, spec=lambda: ref_spec(75.0), iters=800),
    "opt85_m": dict(res="medium", tbed=200.0, spec=lambda: opt_spec(85.0), iters=800),
    # Provo: 85.6 kPa absolute (the same 86 L/min in the box, so the same velocities and less dense argon)
    "h200_provo_xc": dict(res="xcoarse", tbed=200.0, src="heat_xcoarse", p0=85600.0),
    "h200_provo_m": dict(res="medium", tbed=200.0, p0=85600.0, iters=800),
    # the cross-flow off (5 L/min hold) with the walls the scattered light heats (Q4's two-way box, A 0.45, bare 304)
    "hold5_walls_xc": dict(res="xcoarse", tbed=200.0, spec=lambda: ref_spec(5.0), src="hold5_xc", iters=1200,
                           walls=dict(lid=61.0, x_side=50.5, y_noz=49.4, y_col=49.1)),
}


# Q4's two-way box (A 0.45, bare 304): the wall temperatures the scattered light gives with the coupled gas
BOX_WALLS = dict(lid=61.0, x_side=50.5, y_noz=49.4, y_col=49.1)


def from_row(csv_path, name):
    """Register one row of orc/cases.csv (size_jobs.py) as a case: groups A, B and C (the gas alone)."""
    import csv
    rows = {r["case"]: r for r in csv.DictReader(open(csv_path))}
    r = rows[name]
    if r["coupled"] not in ("none", "box_walls"):
        raise SystemExit(f"{name}: coupled={r['coupled']} runs from precice_bed.sbatch or box_cfd.py, not here")
    lpm = float(r["lpm"])
    fac = (lambda: ref_spec(lpm)) if r["nozzle"] == "REF" else (lambda: opt_spec(lpm))
    CASES[name] = dict(res=r["res"], tbed=float(r["tbed"]), spec=fac, iters=int(os.environ.get("ITERS_SMOKE", r["iters"])),
                       gravity=bool(int(r["gravity"])), p0=float(r["p0"]) if float(r["p0"]) != 101325 else None,
                       **(dict(walls=BOX_WALLS) if r["coupled"] == "box_walls" else {}))
    return CASES[name]


def run(name):
    c = CASES[name]
    case = ROOT / name
    src = c.get("src")
    src_path = None
    if src:
        src_path = ROOT / src
        if not (src_path / "constant/polyMesh/points").exists() and not (src_path / "constant/polyMesh/points.gz").exists():
            src_path = None
    spec = c["spec"]() if c.get("spec") else None
    t0 = time.time()
    walls_T = None
    if c.get("walls"):
        sys.path.insert(0, str(CPL / "q4_structure"))
        import box_cfd
        walls_T = box_cfd.walls_fn(c["walls"])
    GC.write(c["res"], str(case), str(src_path) if src_path else None, spec=spec, tbed=c["tbed"],
             iters=c.get("iters", 600), gravity=c.get("gravity", True), walls_T=walls_T, p0=c.get("p0"))
    if src_path:
        for lg in ("log.checkMesh", "log.blockMesh"):
            if (src_path / lg).exists() and not (case / lg).exists():
                shutil.copy(src_path / lg, case / lg)
    env = dict(os.environ, NP=os.environ.get("NP", "2"))
    subprocess.run(["bash", str(FRUN), str(case), "solve", "buoyantSimpleFoam", "post"], check=True, env=env)
    wall = time.time() - t0
    (case / "wall_s.txt").write_text(f"{wall:.0f}\n")
    return post(name)


def post(name):
    case = ROOT / name
    lg = case / "log.simpleFoam"
    if not lg.exists():
        lg.symlink_to("log.buoyantSimpleFoam")
    s = PH.summarize(str(case))
    try:
        m = gpost.metrics(str(case), spatter=True)
        for k in ("shear", "pressure"):
            m.pop(k, None)
        m.pop("spec", None)
    except Exception as e:  # noqa: BLE001
        m = dict(error=repr(e))
    w = (case / "wall_s.txt")
    res = dict(case=name, settings={k: (v if not callable(v) else "spec") for k, v in CASES[name].items()},
               wall_s=float(w.read_text()) if w.exists() else None, heat=s, gas=m)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(res, indent=1, default=float))
    return res


def table():
    rows = []
    for p in sorted(OUT.glob("*.json")):
        if p.name == "summary.json":
            continue
        d = json.loads(p.read_text())
        h, g = d["heat"], d["gas"]
        rows.append(dict(case=d["case"], cells=g.get("cells"), **{k: h.get(k) for k in ("Q_total_W",)}, raw=None))
    (OUT / "summary.json").write_text(json.dumps(rows, indent=1))
    return rows


if __name__ == "__main__":
    what, names = sys.argv[1], sys.argv[2:]
    if what == "run":
        for n in names:
            print(n, "start", time.strftime("%H:%M:%S"), flush=True)
            r = run(n)
            print(n, "done", time.strftime("%H:%M:%S"), json.dumps(r["heat"].get("regions", r["heat"]))[:600], flush=True)
    elif what == "post":
        for n in names:
            print(json.dumps(post(n), indent=1, default=float)[:3000])
    elif what == "row":                         # python runs.py row ../orc/cases.csv <case>   (ORC, cht_sweep.sbatch)
        from_row(names[0], names[1])
        r = run(names[1])
        print(names[1], "done", json.dumps(r["heat"].get("plate", {}))[:400], flush=True)
    elif what == "table":
        print(json.dumps(table(), indent=1))
