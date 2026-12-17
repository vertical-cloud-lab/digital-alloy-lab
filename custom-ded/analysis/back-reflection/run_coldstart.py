#!/usr/bin/env python3
"""The starting moment on a cold plate: how long the bare plate's return lasts before a pool forms, and what a power
ramp and the start pad change (issue 514).

Until the surface melts the beam sees solid metal, and the flat-plate trace (run_flat.py, out/flat.json) says where
its return goes. How long that lasts is a heat-conduction question. Model (an estimate): a stationary Gaussian spot
(1/e2 radius w = 0.75 mm, CuDED-1's 1.5 mm spot) on a semi-infinite plate, absorbing A x P, with the conductivity's
rise with temperature handled by the Kirchhoff transform (the melt-pool model's k(T) tables,
custom-ded/sim/meltpool/materials.py) and a constant mean diffusivity. Center temperature in the Kirchhoff variable:

    theta(t) = A P / (sqrt(2 pi) k0 w) * (2 / pi) * arctan(sqrt(8 alpha t) / w)      (Lax 1977 for the steady value,
                                                                                    doi:10.1063/1.323909)
The surface melts when the Kirchhoff integral of k from T0 to the solidus is reached. The steady value is the most it
can ever reach, so if that is short of the solidus the plate never melts at this power. A moving head doesn't change
this much: at 5-15 mm/s the Peclet number v w / (2 alpha) is 0.01-0.5 for these alloys (estimate).

Absorptances of the solid: materials.py (the melt-pool model's IR row); they rise as the plate heats, so the times
here are upper bounds for a given surface (estimate). Ramps are handled by superposing the step response (Duhamel).

    python run_coldstart.py      # under 10 s; needs out/flat.json
Writes out/coldstart.json and out/coldstart.md (`--head A`: out/coldstart_headA.*).
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import head as H  # noqa: E402
import materials as M  # noqa: E402

WHICH = H.head_arg()

_spec = importlib.util.spec_from_file_location("meltpool_materials",
                                               HERE.parent.parent / "sim" / "meltpool" / "materials.py")
MM = importlib.util.module_from_spec(_spec)
sys.modules["meltpool_materials"] = MM
_spec.loader.exec_module(MM)

P = 1000.0
W = 0.75e-3          # 1/e2 spot radius, m (CuDED-1's 1.5 mm spot)
T0S = [293.0, 673.0]  # cold plate; plate on the 400 C heater (design/architecture.md section 7)


class Steel316:
    """316 stainless start pad (the BOM's first-month substrate, line P0x): typical handbook values (estimates):
    k 16 W/m K at room temperature rising to about 26 at 1,200 K, rho 7,990, c 500-650, solidus 1,648 K."""
    name, Ts = "316 stainless", 1648.0
    rho = 7990.0

    def k_avg(self, T0, T1):
        Ts = np.linspace(T0, T1, 200)
        return float(np.mean(16.0 + (Ts - 293.0) * (26.0 - 16.0) / (1200.0 - 293.0)))

    def c_avg(self, T0, T1):
        return 575.0


def props(alloy):
    if alloy == "steel":
        return Steel316()
    return MM.ALLOYS[alloy]


# start surfaces: (label, alloy for the thermal model, key into the flat or powder results, absorptance, source)
def surfaces():
    out = []
    for al in M.ALLOYS:
        a = M.ABSORPTANCE[al]["start"]
        out += [(f"{M.LABEL[al]} polished", al, (al, "polished"), a[0], "flat"),
                (f"{M.LABEL[al]} oxidized, smooth", al, (al, "oxidized"), a[1], "flat"),
                (f"{M.LABEL[al]} grit-blasted", al, (al, "blasted"), a[1], "flat")]
    out += [("316 stainless polished", "steel", ("steel", "polished"), M.STEEL["polished"], "flat"),
            ("316 stainless grit-blasted", "steel", ("steel", "blasted"), M.STEEL["oxidized"], "flat")]
    # powder first: a powder layer on the plate. Its absorptance is the traced share the work keeps (all bounces in
    # the bed), at a 10° tilt; the heat-up uses the plate's properties (a powder layer heats faster: estimate)
    pw = powder_rows()
    for al in ("Cu", "NAB", "CuNi90"):
        for cover in ("monolayer 0.6", "2 layers"):
            sub = [r for r in pw if (r["alloy"], r["cover"], r["plate"], r["tilt"]) == (al, cover, "polished", 10)]
            if sub:
                # the share the work keeps of what reaches it: absorbed / (absorbed + reflected off it); the powder
                # scan doesn't record the incident power itself (the same for every row, the beam at the tip)
                A = sum(r["work_abs"] / (r["work_abs"] + r["reflected"]) for r in sub) / len(sub)
                out.append((f"{M.LABEL[al]} powder first ({cover}) on polished plate", al, (al, cover, "polished"),
                            round(A, 3), "powder"))
    return out


def powder_rows():
    f = HERE / "out" / H.out_name("powder", WHICH)
    return json.loads(f.read_text())["rows"] if f.exists() else []


def melt_time(A, alloy, T0, ramp_s=0.0, P_full=P, t_max=60.0):
    """Seconds from first light until the spot's center reaches the solidus; inf if it never does. Linear ramp from 0
    to P_full over ramp_s, then flat."""
    m = props(alloy)
    Ts = m.Ts
    kbar = m.k_avg(T0, Ts)
    k0 = kbar
    need = kbar * (Ts - T0) / k0                     # Kirchhoff temperature rise to reach the solidus, K
    alpha = kbar / (m.rho * m.c_avg(T0, Ts))
    per_w = 1.0 / (math.sqrt(2 * math.pi) * k0 * W)  # steady K per absorbed W
    if A * P_full * per_w < need:
        return math.inf, A * P_full * per_w, need, alpha
    t = np.concatenate([np.linspace(1e-5, 0.2, 4000), np.linspace(0.2, t_max, 4000)[1:]])

    def g(s):
        return per_w * (2 / math.pi) * np.arctan(np.sqrt(8 * alpha * np.maximum(s, 0.0)) / W)

    if ramp_s <= 0:
        th = A * P_full * g(t)
    else:
        # dP/dt = P_full / ramp_s on [0, ramp_s]: theta(t) = A * int_0^min(t, ramp) (P_full / ramp) g(t - tau) dtau
        th = np.empty_like(t)
        for i, ti in enumerate(t):
            tau = np.linspace(0.0, min(ti, ramp_s), 200)
            th[i] = A * (P_full / ramp_s) * np.trapezoid(g(ti - tau), tau)
    idx = np.nonzero(th >= need)[0]
    return (float(t[idx[0]]) if len(idx) else math.inf), A * P_full * per_w, need, alpha


def flat_rows():
    f = HERE / "out" / H.out_name("flat", WHICH)
    if not f.exists():
        raise SystemExit(f"run run_flat.py first ({f.name})")
    return json.loads(f.read_text())["rows"]


def groups(r):
    fiber = r["core"] + r["cladding"] + r["fiber_unguided"] + r["ferrule"] + r["qbh_face"]
    walls = (r["collimator_housing"] + r["collimator_mount"] + r["upper_tube"] + r["focus_mount"] + r["lower_tube"] +
             r["window_mount"] + r["drawer"])
    return dict(core=r["core"], cladding=r["cladding"], fiber_end=fiber, head_walls=walls, window=r["window_abs"],
                nozzle=r["bore"] + r["tip_face"] + r["outer_cone"], chamber=r["chamber"])


def main():
    rows = flat_rows()
    prow = powder_rows()
    res = []
    for label, alloy, key, A, src in surfaces():
        for T0 in T0S:
            t_step, dT_ss, need, alpha = melt_time(A, alloy, T0)
            ramps = {}
            for rs in (0.05, 0.2, 1.0):
                ramps[str(rs)] = melt_time(A, alloy, T0, ramp_s=rs)[0]
            ret = {}
            for dz in (19.0, -19.0):
                for tilt in (0, 3, 6, 10, 15):
                    if src == "flat":
                        m = [r for r in rows if r["lens"] == H.REAL_LENS[WHICH] and r["defocus"] == dz
                             and r["tilt"] == tilt and (r["alloy"], r["finish"]) == key]
                    else:                       # powder runs: focus +19 only; the mean of the random beds
                        m = [r for r in prow if dz == 19.0 and r["tilt"] == tilt
                             and (r["alloy"], r["cover"], r["plate"]) == key]
                        if m:
                            m = [{k: sum(x.get(k, 0.0) for x in m) / len(m) for k in m[0]
                                  if isinstance(m[0][k], (int, float))}]
                    if m:
                        ret[f"{dz:+.0f}/{tilt}"] = {k: round(v, 3) for k, v in groups(m[0]).items()}
            res.append(dict(surface=label, alloy=alloy, A=A, T0_K=T0, melts=math.isfinite(t_step),
                            t_melt_s=None if not math.isfinite(t_step) else round(t_step, 4),
                            t_melt_ramp_s={k: (None if not math.isfinite(v) else round(v, 4)) for k, v in ramps.items()},
                            steady_rise_K=round(dT_ss, 1), rise_needed_K=round(need, 1), alpha_m2s=alpha,
                            returns_1kW=ret))
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / H.out_name("coldstart", WHICH)).write_text(json.dumps(dict(note=__doc__.split("\n\n")[0], P=P, w_m=W, rows=res),
                                                            indent=1))
    L = ["# Cold start: time to the first pool, and the return until then (generated by run_coldstart.py)\n",
         f"1 kW, 1.5 mm spot, stationary; head {WHICH} ({H.REAL_LENS[WHICH]} lenses), focus 19 mm above the surface. "
         f"Returns at 1 kW from out/{H.out_name('flat', WHICH)}; 'fiber end' is core + cladding + the end cap's holder and the QBH face. Times are estimates.\n",
         "| Start surface | Plate | Absorptance | Pool after (step to 1 kW) | Pool after (50 ms ramp) | (1 s ramp) | "
         "Fiber end, level head (W) | at 3° | at 6° | at 10° | Head walls, 3° (W) |",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]

    def ft(t):
        if t is None:
            return "never"
        return f"{t * 1e3:.0f} ms" if t < 1 else f"{t:.1f} s"

    for r in res:
        g = r["returns_1kW"]
        fe = [g.get(f"+19/{t}", {}).get("fiber_end", float("nan")) for t in (0, 3, 6, 10)]
        L.append(f"| {r['surface']} | {'cold' if r['T0_K'] < 300 else '400 °C'} | {r['A']:.3f} | {ft(r['t_melt_s'])} | "
                 f"{ft(r['t_melt_ramp_s']['0.05'])} | {ft(r['t_melt_ramp_s']['1.0'])} | "
                 + " | ".join(f"{x:.0f}" for x in fe) + f" | {g.get('+19/3', {}).get('head_walls', float('nan')):.0f} |")
    (HERE / "out" / H.out_name("coldstart", WHICH, ext=".md")).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
