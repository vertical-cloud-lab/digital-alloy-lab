"""Q4 two-way: the box's walls (box.py, heated by the scattered laser light) against the gas (cht/gas_case.py).

Fixed-point exchange, Dirichlet on the gas side: the box model gives each face's temperature for the gas-side film
(h, nearby gas temperature) of the last CFD run; the CFD runs with those walls fixed and returns the gas-side film for
the next. The first box solve uses the one-way CFD's films (walls at ~27 C, gas near them 35-37 C, h ~1.9 W/m2K).

    python box_cfd.py <A> <a_ss> <eps_out> [iterations]      e.g. 0.45 0.35 0.2 2
Writes out/q4/box_cfd_<tag>.json: each iteration's wall temperatures, the gas's box mean, the gas under the slide,
the outlet, and the bed's heat to the gas.
"""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
CPL = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(CPL / "cht"))
import box  # noqa: E402
import gas_case as GC  # noqa: E402
import post_heat as PH  # noqa: E402
import foam_io as fio  # noqa: E402

ROOT = pathlib.Path(os.environ.get("CPL_RUNS", "/tmp/cpl"))
FRUN = CPL / "cht/frun.sh"
ZT, XH, YH = 148.0, 200.0, 150.0


def walls_fn(Tw):
    def f(x, y, z):
        T = np.full(np.shape(x), Tw["x_side"] + 273.15)
        T = np.where(y < -YH + 0.5, Tw["y_noz"] + 273.15, T)
        T = np.where(y > YH - 0.5, Tw["y_col"] + 273.15, T)
        T = np.where(z > ZT - 0.5, Tw["lid"] + 273.15, T)
        return T
    return f


def main(A, a_ss, eps, iters=2, src="heat_xcoarse", tbed=200.0, h_fan=0.0, duty=1.0):
    """h_fan: the box fan's forced convection outside (box.H_FAN); duty: the share of the planned layer-mean light
    (ftctl's dwell stretches the cycle: box.DWELL_DUTY)."""
    res = os.environ.get("CPL_RES", "xcoarse")
    tag = (f"A{A}_a{a_ss}_e{eps}" + (f"_fan{h_fan:g}" if h_fan else "") + (f"_duty{duty:.2f}" if duty != 1.0 else "")
           + (f"_{res}" if res != "xcoarse" else ""))      # x-coarse keeps the names of the runner's first runs
    PL = box.P_DEL_LAYER_MEAN * duty
    o = ROOT / src
    g0 = PH.wall_groups(o, fio.latest_time(o))
    gas = {k: (v["h"] or 1.9, v["T_gas_near_C"]) for k, v in g0.items()}
    gas["floor"] = (1.0, 40.0)
    hist = [dict(iteration=0, gas_side=gas)]
    fb = box.first_bounce()
    prev = src
    for it in range(1, iters + 1):
        bw = box.walls(A, a_ss, eps, gas=gas, fb=fb, P_layer=PL, h_fan=h_fan)
        Tw = bw["T_C"]
        case = ROOT / f"box_{tag}_it{it}"
        GC.write(res, str(case), str(ROOT / prev), tbed=tbed, walls_T=walls_fn(Tw))
        for lg in ("log.checkMesh", "log.blockMesh"):
            if (ROOT / src / lg).exists():
                (case / lg).write_text((ROOT / src / lg).read_text())
        subprocess.run(["bash", str(FRUN), str(case), "solve", "buoyantSimpleFoam", "post"], check=True,
                       env=dict(os.environ, NP=os.environ.get("NP", "2")))
        s = PH.summarize(str(case))
        wg = s["wall_groups"]
        gas = {k: (max(v["h"] or 1.9, 0.5), v["T_gas_near_C"]) for k, v in wg.items()}
        gas["floor"] = (1.0, 40.0)
        hist.append(dict(iteration=it, walls_C=Tw, light_W=bw["light_W"], reflected_W=bw["reflected_W"],
                         gas_box_mean_C=s.get("gas_box_mean_C"), gas_under_slide_C=s.get("gas_under_slide_C"),
                         outlet_T_C=s.get("outlet_T_C"), bed_to_gas_W=s["plate"]["Q_W"] + s["block_top"]["Q_W"],
                         plate=s["plate"], wall_groups=wg))
        print(it, json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in Tw.items()}),
              s.get("gas_box_mean_C"), s.get("gas_under_slide_C"), s.get("outlet_T_C"), flush=True)
        prev = case.name
    bw = box.walls(A, a_ss, eps, gas=gas, fb=fb, P_layer=PL, h_fan=h_fan)
    hist.append(dict(iteration="final box solve", walls_C=bw["T_C"], h_fan=h_fan, duty=duty))
    out = CPL / "out/q4"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"box_cfd_{tag}.json").write_text(json.dumps(hist, indent=1, default=float))
    return hist


if __name__ == "__main__":
    a = sys.argv[1:]
    main(float(a[0]), float(a[1]), float(a[2]), int(a[3]) if len(a) > 3 else 2, src=a[4] if len(a) > 4 else "heat_xcoarse",
         h_fan=float(a[5]) if len(a) > 5 else 0.0, duty=float(a[6]) if len(a) > 6 else 1.0)
