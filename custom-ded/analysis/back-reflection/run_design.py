#!/usr/bin/env python3
"""Heat in the window, nozzle, head and QBH, and what a return monitor would see, for the cases that matter (issue 514).

For each case (the cold plate, the worst smooth pool cap, the worst realistic bead in the good and the bad scan
direction, powder) at each head tilt, this re-runs the trace with more rays and records:
  - the loads: the fiber end (core, cladding, the end cap's holder and the QBH face), the head's walls, the nozzle
    (absorbed, at the nozzle's reflectance 0.90), the window;
  - the window's heating: absorbed power from the forward beam and the return, each with its own footprint, and the
    center-to-edge temperature rise of an edge-cooled fused-silica disk with a Gaussian absorbed profile,
        dT = P / (4 pi k t) * (ln(2 b^2 / w^2) + 0.5772)       (radial conduction only; an upper bound, gas cooling
                                                                  of the faces is left out)
    with k 1.38 W/m K (fused silica), t the window's thickness (2 mm in the sourced head, 5 mm in the estimated one),
    b its held edge (clear aperture / 2 + 2 mm: 19 and 15 mm) and w the 1/e2 radius of each footprint
    (sqrt(2) x its rms radius); for a clean (1e-4 per pass), fumed (3e-3, the model's default) and dirty (2e-2) window;
  - the monitor signals, as watts of returned light at each place a photodiode could look: the tap above the focus lens
    (what leaves the focus lens upward, mon_tap), the light through the window (all the return entering the head) and
    the head's walls below the focus lens.

    python run_design.py      # about 2 min; needs out/pool_scan.json and out/bead.json
Writes out/design.json and out/design.md (`--head A`: out/design_headA.*).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import head as H  # noqa: E402
import materials as M  # noqa: E402
import surfaces as S  # noqa: E402
from powder import PowderLayer  # noqa: E402
from run_bead import SHAPES  # noqa: E402

N = 200_000
TILTS = [0, 3, 6, 10, 15]
K_FS = 1.38
WHICH = H.head_arg()
# the scans that pick the worst caps and beads: this head's own, or the sourced head's when this one has none
SEL = WHICH if (HERE / "out" / H.out_name("pool_scan", WHICH)).exists() and \
    (HERE / "out" / H.out_name("bead", WHICH)).exists() else "B"
WIN_ABS = {"clean": 1e-4, "fumed": 3e-3, "dirty": 2e-2}


def dT_disk(P, w_m, h):
    """Center-to-edge rise of the window (thickness h.win_t, held at radius b = clear aperture / 2 + 2 mm)."""
    t_m, b_m = h.win_t * 1e-3, (h.win_ca / 2 + 2.0) * 1e-3
    if P <= 0 or not np.isfinite(w_m) or w_m <= 0:
        return 0.0
    w_m = min(w_m, b_m * 0.9)
    return P / (4 * math.pi * K_FS * t_m) * (math.log(2 * b_m ** 2 / w_m ** 2) + 0.5772)


def rms_radius(rays):
    if rays is None or len(rays) == 0 or rays.w.sum() <= 0:
        return float("nan")
    r2 = rays.p[:, 0] ** 2 + rays.p[:, 1] ** 2
    return float(math.sqrt(np.average(r2, weights=rays.w)))


def forward_radius(h, n=60_000, seed=3):
    rng = np.random.default_rng(seed)
    down, _ = H.forward(h, n, rng, H.Tally())
    t = (h.z["win_b"] - down.p[:, 2]) / down.d[:, 2]
    q = down.p + t[:, None] * down.d
    r2 = q[:, 0] ** 2 + q[:, 1] ** 2
    return float(math.sqrt(np.average(r2, weights=down.w)))


def escape_stats(esc, work):
    """Where the light that leaves the nozzle region goes, in the machine frame (the work level, x the scan
    direction, the head's top leaning toward -x for push): power, polar angle from straight up (5, 50 and 95 %) and
    the weighted mean azimuth (0 = +x, 90 = +y)."""
    if esc is None or len(esc) == 0 or esc.w.sum() <= 0:
        return dict(W=0.0)
    d = work.to_s(esc.d)
    up = d[:, 2] > 0
    w, d = esc.w[up], d[up]
    if w.sum() <= 0:
        return dict(W=0.0)
    th = np.degrees(np.arccos(np.clip(d[:, 2], -1, 1)))
    o = np.argsort(th)
    cw = np.cumsum(w[o]) / w.sum()
    q = [float(th[o][min(np.searchsorted(cw, f), len(o) - 1)]) for f in (0.05, 0.5, 0.95)]
    m = np.average(d, axis=0, weights=w)
    return dict(W=round(float(esc.w.sum()), 2), W_up=round(float(w.sum()), 2),
                polar_deg_p5_p50_p95=[round(x, 1) for x in q],
                mean_azimuth_deg=round(float(np.degrees(np.arctan2(m[1], m[0]))) % 360, 1),
                mean_dir=[round(float(x), 3) for x in m / np.linalg.norm(m)])


def groups(t):
    g = lambda *k: sum(t.get(x, 0.0) for x in k)  # noqa: E731
    return dict(core=g("core"), cladding=g("cladding"),
                fiber_end=g("core", "cladding", "fiber_unguided", "ferrule", "qbh_face"),
                holder_qbh=g("fiber_unguided", "ferrule", "qbh_face"),
                collimator=g("collimator_housing", "collimator_mount"),
                walls_below_focus=g("focus_mount", "lower_tube", "window_mount", "drawer"),
                walls_all=g("collimator_housing", "collimator_mount", "upper_tube", "focus_mount", "lower_tube",
                            "window_mount", "drawer"),
                nozzle=g("bore", "tip_face", "outer_cone"), window_return_abs=g("window_abs"),
                tap=g("mon_tap"), through_window=g("through_window"), chamber=g("chamber"),
                on_work=g("on_work"), reflected=g("reflected"))


def cases():
    cu, nab = M.states("Cu"), M.states("NAB")
    st = M.steel_states()
    out = []
    for tilt in TILTS:
        out.append(("cold plate: polished Cu", 19.0, S.Plane(cu["polished"], tilt_deg=tilt), tilt))
        out.append(("cold plate: grit-blasted Cu", 19.0, S.Plane(cu["oxidized"], sigma=0.4, tilt_deg=tilt), tilt))
        out.append(("cold plate: grit-blasted 316 pad", 19.0, S.Plane(st["oxidized"], sigma=0.4, tilt_deg=tilt), tilt))
    pool = json.loads((HERE / "out" / H.out_name("pool_scan", SEL)).read_text())
    # per tilt, three smooth caps from the scan (pool centers within 1.5 mm of the beam): the one with the most core
    # power, the one with the most on the fiber end (also in NAB and CuNi 90/10), and the one that leaves the most
    # inside the head (what the scan didn't put on the fiber end, the nozzle or the chamber: the head's walls and
    # window), which a photodiode above the focus lens may not see
    def fe(r):
        return r["core"] + r["cladding"] + r["ferrule"] + r["qbh_face"]

    def in_head(r):
        return r["reflected"] - fe(r) - r["chamber"] - r["tip_face"] - r["bore"]

    for tilt in TILTS:
        sub = [r for r in pool["rows"] if r["tilt"] == tilt and abs(r["y0"]) <= 1.5]
        picks = [("core", max(sub, key=lambda r: r["core"])),
                 ("fiber end", max(sub, key=fe)),
                 ("head's walls", max(sub, key=in_head))]
        for what, w in picks:
            Rc = w["Rc"] if w["Rc"] is not None else math.inf
            alloys = ("Cu", "NAB", "CuNi90") if what == "fiber end" else ("Cu",)
            for al in alloys:
                st = M.states(al)
                out.append((f"smooth cap worst for the {what}, {al} (Rc {Rc:g} mm, {w['w']:g} mm wide, offset "
                             f"{w['y0']:g})", w["defocus"],
                             S.Cap(Rc, w["w"], st["liquid_hi"], st["polished"], y0=w["y0"], tilt_deg=tilt), tilt))
    bead = json.loads((HERE / "out" / H.out_name("bead", SEL)).read_text())

    def sector(az):        # as run_monitor.py, run_ripple.py and summarize.py (fix of 2026-12-18: single azimuths
        az = az % 360      # here understated the across sector's loads up to 3.4x; second code review)
        return "push" if 225 <= az <= 315 else "drag" if 45 <= az <= 135 else "across"

    for tilt in TILTS:
        for label, sec in (("bead, beam pointing back at the bead (drag)", "drag"),
                           ("bead, beam pointing along the travel (push)", "push"),
                           ("bead, head leaning across the track", "across")):
            sub = [r for r in bead["rows"] if r["tilt"] == tilt and r.get("alloy", "Cu") == "Cu"
                   and (tilt == 0 or sector(r["azim"]) == sec)]
            r = max(sub, key=lambda r: r["core"] + r["cladding"] + r["ferrule"] + r["qbh_face"] + r["fiber_unguided"])
            out.append((f"{label}: {r['mode']}, {r['shape']}", r["defocus"],
                        S.Bead(mat_pool=cu["liquid_hi"], mat_solid=cu["hot"], mat_sub=cu["oxidized"], mode=r["mode"],
                               hatch=1.2, tilt_deg=tilt, azim_deg=r["azim"], **SHAPES[r["shape"]]), tilt))
    for tilt in (0, 10):
        out.append(("powder, 2 layers of Cu on polished Cu", 19.0,
                    PowderLayer(cu["polished"], cu["polished"], mean_layers=2.0, cell=1.2, seed=11, tilt_deg=tilt),
                    tilt))
    return out


def main():
    heads, fwd_r = {}, {}
    rows = []
    for i, (label, dz, work, tilt) in enumerate(cases()):
        if dz not in heads:
            heads[dz] = H.trim_focus(H.make(WHICH, defocus=dz))
            fwd_r[dz] = forward_radius(heads[dz])
        h = heads[dz]
        n = N // 4 if isinstance(work, PowderLayer) else N
        tal, ex = H.run(h, work, n=n, seed=900 + i, record=True)
        g = groups(tal)
        r_ret = rms_radius(ex["leaving"]) * 1e-3
        r_fwd = fwd_r[dz] * 1e-3
        P_fwd_win = h.P * (1 - h.ar_R) ** (6 + 2 * (h.ucg_t > 0))   # the forward beam at the window (AR losses)
        win = {}
        for k, a in WIN_ABS.items():
            pf, pr = a * P_fwd_win, a * g["through_window"]
            win[k] = dict(P_abs_fwd=round(pf, 2), P_abs_return=round(pr, 2),
                          dT_fwd_K=round(dT_disk(pf, math.sqrt(2) * r_fwd, h), 1),
                          dT_total_K=round(dT_disk(pf, math.sqrt(2) * r_fwd, h) + dT_disk(pr, math.sqrt(2) * r_ret, h),
                                           1))
        rows.append(dict(case=label, tilt=tilt, defocus=dz, **{k: round(v, 3) for k, v in g.items()},
                         return_rms_radius_at_window_mm=round(r_ret * 1e3, 2),
                         forward_rms_radius_at_window_mm=round(r_fwd * 1e3, 2), window=win,
                         nozzle_water_dT_K_at_1p5_Lmin=round(g["nozzle"] / (1.5 / 60 * 4186), 2),
                         escape=escape_stats(ex.get("escape"), work)))
        print(f"{label[:60]:60s} tilt {tilt:2d}: fiber end {g['fiber_end']:6.1f} (core {g['core']:6.2f} clad "
              f"{g['cladding']:6.1f}) walls {g['walls_all']:6.1f} nozzle {g['nozzle']:5.1f} tap {g['tap']:6.1f} "
              f"window {g['through_window']:6.1f} | window dT fumed {win['fumed']['dT_total_K']:6.1f} K "
              f"(fwd alone {win['fumed']['dT_fwd_K']:.1f})", flush=True)
    out = dict(note=__doc__.split("\n\n")[0], n_rays=N, head=WHICH, cases_picked_from_head=SEL, rows=rows)
    (HERE / "out" / H.out_name("design", WHICH)).write_text(json.dumps(out, indent=1))
    L = ["# Loads and monitor signals for the cases that matter (generated by run_design.py)\n",
         f"1 kW, head {WHICH} ({H.REAL_LENS[WHICH]} lenses; worst cases picked from head {SEL}'s scans). Watts. 'Fiber end' = core + cladding + the end cap's "
         "holder and the QBH face; "
         "'tap' = the return leaving the focus lens upward (what a tap in the collimated space sees); 'window' = all "
         "the return entering the head. Window temperature rise: fumed window (0.3 % absorbed per pass), center to "
         "edge, conduction only (an upper bound; estimate).\n",
         "| Case | Tilt | Fiber end | Core | Cladding | Head walls | Nozzle (absorbed) | Tap | Window | Window ΔT, "
         "forward only → with the return (K) |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for r in rows:
        w = r["window"]["fumed"]
        L.append(f"| {r['case']} | {r['tilt']}° | {r['fiber_end']:.1f} | {r['core']:.2f} | {r['cladding']:.1f} | "
                 f"{r['walls_all']:.1f} | {r['nozzle']:.1f} | {r['tap']:.1f} | {r['through_window']:.1f} | "
                 f"{w['dT_fwd_K']:.0f} → {w['dT_total_K']:.0f} |")
    (HERE / "out" / H.out_name("design", WHICH, ext=".md")).write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
