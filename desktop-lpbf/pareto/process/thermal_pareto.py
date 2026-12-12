#!/usr/bin/env python
"""Thermal FE for the plates the configurations run did not sweep (issue 390, 2026-12-12).

The plate's cooling sets the build time at 300 W (analysis/out/configurations/README.md section 2), so each plate
size needs the laser heat it can absorb with its substrate within 10 K of 200 C (Q10). The configurations run swept
the Ø40 (14.5 W) and the three-bar plate (45.5 W). This script runs the same steady sweep, with the same code, for:

  d25   the Ø25 sleeve in the Ø40 well (ft_thermal.py's bed 'd25'), the laser on two 8 mm cubes' footprints
        (x -9.5..-1.5 and 1.5..9.5, y -4..4 mm from the plate's centre); reading: the mean of those two areas' top
  bar1  the 112 x 51 plate (bed 't3', MK-27 as drawn) with the laser on its middle bar only (ft_thermal.T3_BARS[1],
        104 x 13 mm); reading: the mean of that bar's area on the substrate top
  cool  each of the two with the block held 20 K below the plate and the plate heater off (the configurations
        "lever"), which roughly doubles the heat a plate can shed

It imports analysis/configurations/thermal_fe.py (which imports analysis/fea/ft_thermal.py) and edits neither:
make(), the Model's steady() with the plate and block loops, rect_vector() and the mesh are theirs. The heaters run
under their control loops (the plate loop on its thermocouple, at the reading that puts the substrate top at 200 C
with no laser; the block loop at 200 C), gas on, box air with the fan (39 C).

Run (needs cadquery and gmsh; a Python 3.12 venv works):
  OMP_NUM_THREADS=2 /tmp/venv312/bin/python desktop-lpbf/pareto/process/thermal_pareto.py run d25 bar1 [--scale 1.3]
  ... thermal_pareto.py run conv_d25        # mesh check: d25 at scale 1.0 on the powers that bracket +10 K
Writes desktop-lpbf/pareto/process/out/thermal_fe.json (raw rows) and thermal_results.json (Q10 per plate, curves).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time

os.environ.setdefault("FT_THERMAL_OUT", "/tmp/pareto-thermal/out")
os.environ.setdefault("FT_THERMAL_RUN", "/tmp/pareto-thermal/run")
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "2")

import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
FT = REPO / "desktop-lpbf" / "fast-track"
OUT = HERE / "out"
sys.path.insert(0, str(FT / "analysis" / "configurations"))
import thermal_fe as TF  # noqa: E402

ft, M = TF.ft, TF.M
SET, BAND = 200.0, 10.0
CUBES_D25 = ((-9.5, -1.5, -4.0, 4.0), (1.5, 9.5, -4.0, 4.0))
SWEEP = {"d25": (2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0, 30.0, 40.0),
         "bar1": (10.0, 20.0, 30.0, 38.0, 46.0, 55.0, 65.0, 80.0, 100.0)}
LEVER = {"d25": (6.0, 10.0, 15.0, 20.0, 25.0, 30.0), "bar1": (40.0, 60.0, 75.0, 90.0, 110.0)}


def area_weights(m, rects, cx=0.0, cy=0.0):
    """Node weights for the mean temperature of the substrate top inside the rectangles (plate-local mm)."""
    ids = ft.body_nodes(m, "substrate")
    q = m.X[ids] * 1e3
    sel = np.zeros(len(ids), bool)
    for (x0, x1, y0, y1) in rects:
        sel |= ((np.abs(q[:, 2] - m.geo["zt"]) < 1e-3) & (q[:, 0] >= cx + x0 - 1e-6) & (q[:, 0] <= cx + x1 + 1e-6)
                & (q[:, 1] >= cy + y0 - 1e-6) & (q[:, 1] <= cy + y1 + 1e-6))
    w = np.zeros(m.N)
    w[ids[sel]] = 1.0
    if w.sum() == 0:
        raise RuntimeError("no substrate-top nodes in the reading area")
    return w / w.sum(), int(sel.sum())


def model(which, scale):
    if which == "d25":
        m = TF.make("d25", "FT-1", 0.0, "fan", scale, gas=True)
        zt = m.geo["zt"]
        m.lvec = sum(ft.rect_vector(m, zt, ["substrate"], r) for r in CUBES_D25) / len(CUBES_D25)
        m._read, n = area_weights(m, CUBES_D25)
    else:
        m = TF.make("t3", "FT-1", 0.0, "fan", scale, gas=True)
        zt = m.geo["zt"]
        cx, cy = M.T3["c"]
        b = ft.T3_BARS[1]
        m.lvec = ft.rect_vector(m, zt, ["substrate"], (cx + b[0], cx + b[1], cy + b[2], cy + b[3]))
        m._read, n = area_weights(m, [b], cx, cy)
    m._pr = ft.probes(m)
    m._nread = n
    return m


def row(m, T, Q, Pm):
    pr = m._pr
    return dict(P_abs_W=Pm, Q_plate=round(float(Q["plate"]), 3), Q_block=round(float(Q["block"]), 3),
                read_mean=round(float(m._read @ T), 3), sub_top=round(float(m.at(T, "sub_top")), 3),
                tc_plate=round(float(m.at(T, "tc_plate")), 3), tc_block=round(float(m.at(T, "tc_block")), 3),
                plate_mean=round(float(pr["plate_mean"] @ T), 3), block_mean=round(float(pr["block_mean"] @ T), 3),
                recoater=round(float(pr["recoater"] @ T), 3))


def sweep(which, scale=1.3, powers=None, lever=True):
    t0 = time.time()
    m = model(which, scale)
    T0, Q0 = m.steady()
    tc0 = m.at(T0, "tc_plate")
    out = dict(case=which, bed="d25" if which == "d25" else "t3", mesh_scale=scale, nodes=int(m.N), read_nodes=m._nread,
               tc_plate0=round(float(tc0), 3), base=row(m, T0, Q0, 0.0), rows=[], lever_rows=[])
    T = T0
    for Pm in (powers or SWEEP[which]):
        T, Q = m.steady(setp=(tc0, ft.SET_TC), laser_W=Pm, laser_vec=m.lvec, T0=T, sensor_plate="tc_plate")
        r = row(m, T, Q, Pm)
        out["rows"].append(r)
        print(f"  {which} x{scale:g} {Pm:6.1f} W: read {r['read_mean']:.2f}, top centre {r['sub_top']:.2f}, Q plate "
              f"{r['Q_plate']:.1f} block {r['Q_block']:.1f} ({time.time() - t0:.0f} s)", flush=True)
    if lever:
        T = T0
        for Pm in LEVER[which]:
            T, Q = m.steady(setp=(tc0, ft.SET_TC - 20.0), fixed=dict(plate=0.0), laser_W=Pm, laser_vec=m.lvec, T0=T)
            r = row(m, T, Q, Pm)
            out["lever_rows"].append(r)
            print(f"  {which} lever {Pm:6.1f} W: read {r['read_mean']:.2f} ({time.time() - t0:.0f} s)", flush=True)
    out["seconds"] = round(time.time() - t0, 1)
    return out


def curve(rows, base=None, key="read_mean"):
    rr = ([dict(base, P_abs_W=0.0)] if base else []) + list(rows)
    P = np.array([r["P_abs_W"] for r in rr], float)
    T = np.array([r[key] for r in rr], float) - SET
    o = np.argsort(P)
    return P[o], np.maximum.accumulate(T[o])


def p_at(P, T, band=BAND):
    if T[-1] < band:
        return None
    i = int(np.argmax(T >= band))
    if i == 0:
        return float(P[0])
    return float(P[i - 1] + (band - T[i - 1]) * (P[i] - P[i - 1]) / (T[i] - T[i - 1]))


def results(fe):
    """Q10 and the rise curves for every plate: the two new sweeps, and the configurations' Ø40 and T3 sweeps."""
    cfg = json.loads((FT / "analysis" / "out" / "configurations" / "thermal" / "fe_cases.json").read_text())
    res = dict(q10={}, curves={}, source={})
    for plate, case, key in (("d40", "laser_d40", "sub_top"), ("t3", "laser_t3", "blanks_mean")):
        c = cfg[case]
        P, T = curve(c["rows"], c["base"], key)
        res["curves"][plate] = dict(P=P.tolist(), rise_K=T.tolist(), reading=key)
        res["source"][plate] = f"desktop-lpbf/fast-track/analysis/out/configurations/thermal/fe_cases.json:{case}"
        lever = cfg.get(f"lever_{plate}", {}).get("lever_rows") or []
        q = dict(Q10=p_at(P, T))
        if lever:
            Pl, Tl = curve(lever, None, key)
            q["Q10_cool"] = p_at(Pl, Tl)
        res["q10"][plate] = q
    for which, plate in (("d25", "d25"), ("bar1", "bar1")):
        c = fe.get(which)
        if not c:
            continue
        P, T = curve(c["rows"], c["base"])
        res["curves"][plate] = dict(P=P.tolist(), rise_K=T.tolist(), reading="read_mean")
        res["source"][plate] = f"desktop-lpbf/pareto/process/out/thermal_fe.json:{which}"
        q = dict(Q10=p_at(P, T), nodes=c["nodes"], mesh_scale=c["mesh_scale"])
        if c.get("lever_rows"):
            Pl, Tl = curve(c["lever_rows"])
            q["Q10_cool"] = p_at(Pl, Tl)
        conv = fe.get(f"conv_{which}")
        if conv:
            Pc, Tc = curve(conv["rows"], conv["base"])
            q["Q10_fine"] = p_at(Pc, Tc) if Tc[-1] >= BAND else None
            q["fine_nodes"] = conv["nodes"]
        res["q10"][plate] = q
    return res


def main(argv):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "thermal_fe.json"
    fe = json.loads(path.read_text()) if path.exists() else {}
    if argv and argv[0] == "run":
        scale = 1.3
        if "--scale" in argv:
            i = argv.index("--scale")
            scale = float(argv[i + 1])
            argv = argv[:i] + argv[i + 2:]
        for which in argv[1:]:
            if which.startswith("conv_"):
                base = which[5:]
                q = results(fe)["q10"].get(base, {}).get("Q10") or 10.0
                pw = sorted({round(q * f, 1) for f in (0.6, 0.85, 1.15, 1.5)})
                fe[which] = sweep(base, scale=1.0, powers=pw, lever=False)
            else:
                fe[which] = sweep(which, scale=scale)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(fe, indent=1))
            os.replace(tmp, path)
    res = results(fe)
    (OUT / "thermal_results.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res["q10"], indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
