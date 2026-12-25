"""FT-1 B: FT-1's argon cross-flow over a 112 x 34 mm plate for ASTM E8 sub-size tensile bars (issue #338).

Re-runs PR 294's cross-flow CFD (desktop-lpbf/fast-track/analysis/cfd on branch claude/desktop-lpbf-fast-track:
geom.py, make_case.py, run_case.sh, post.py) with the well block widened in x to hold a 112 x 34 mm rectangular
plate, long side along x (the recoat direction), centered where FT-1's Ø40 plate is, and the slot nozzle and the
exhaust collector widened to match. Nothing in those scripts or in cad/ft_model.py is edited: this wrapper changes the
model's parameters and the scripts' hard-coded numbers in memory, then calls their own functions.

What "FT-1 B" changes (each value is an option of the 'geom' command):
  ft_model.P (the CAD model)
    well         80 x 80 x 40  -> 132 x 80 x 40 mm: widened in x only. The plate's 112 mm plus 10 mm a side; the
                 depth stays 80 mm because the nozzle (y -46..-27) and the collector (y 27..40) sit on the block's top,
                 so the open bed between them is 132 x 54 mm (FT-1: 80 x 54)
    nozzle_slot  45 x 4        -> 120 x 4 mm (same height, 2 mm above the bed, exit at y = -27, 11 mm channel)
    ovf_x        (22, 29)      -> (58, 65): the overflow slot stays 2 mm past the plate's +x end and 7 mm wide
  hopper park    hx 37.5       -> 73.5: the hopper's right park stays 17.5 mm past the plate's +x end (at 37.5 the
                 hopper and its blade would stand on the long plate, across the jet)
  geom.cfd_solids (hard-coded there)
    collector opening 50 x 6   -> 125 x 6 mm (cfd_solids' own col_w; the same 2-8 mm above the bed, face at y = 27)
    collector port    10 x 6   -> 26.7 x 6 mm (10 x 120/45, so its mean speed stays 7.5 m/s at the scaled flow;
                 FT-1's single 3/8 in. hose bore would not carry 72 L/min at that speed)
  make_case (hard-coded there)
    mesh_files: the 'near' refinement box x (-50, 55)  -> (-bw/2 - 10, bw/2 + 15): the same margins round the block
    turb_files: the slot area 45 x 4 mm (k and omega's starting values) -> the slot's own w x h
  post (hard-coded there)
    near_axes: x (-45, 45) -> +-(bw/2 + 5); spill: planes |x| < 40 -> |x| < bw/2; trace: 'back over the jet'
    |x| < 30 -> |x| < bw/2 - 10; cfd.json goes to --post-out, not the source tree
  Every formula gives the original number for FT-1's 80 mm block, so FT-1 as drawn comes out unchanged.
  Flow: FT-1's 27 L/min x 120/45 = 72 L/min, the same per length of slot (0.6 L/min per mm, 2.5 m/s in the slot).
Left as drawn: the X-LSM100B with its shield, bracket and arm (at hx = 73.5 the carriage would be 17.7 mm past the
stage's +50.8 mm travel: the CFD draws it there, a real FT-1 B needs a longer stage), the hoses, the deck, the box and
the window stack, the standoffs (+-33, +-33: still under the block). Nothing collides with the wider block: the stage
is at y = 56-107 mm, the block at |y| <= 40. The widened nozzle body (|x| <= 65) sits on the block; the collector's body
(|x| <= 67.5, cfd_solids' own rule) overhangs the block's ends by 1.5 mm, and the parked hopper (x 63.5-83.5) by 17.5 mm
(FT-1's by 7.5 mm). The inlet is still a uniform-velocity face 11 mm behind the slot's exit: how a real 120 mm nozzle
spreads 72 L/min evenly along its slot (a manifold, a baffle) is assumed, not modeled.

Commands (the other variants use --slot-w, --col-w, --port-w and --nozzle-lpm). run_case.sh runs Docker with sudo -n;
the step times are from a 4-core runner, one case at a time on 2 MPI ranks. FT_SRC is a folder holding desktop-lpbf/ from
the fast-track branch (e.g. git archive origin/claude/desktop-lpbf-fast-track desktop-lpbf/fast-track/analysis/cfd
desktop-lpbf/fast-track/cad/ft_model.py desktop-lpbf/fast-track/cad/ft_vendor.py desktop-lpbf/cad/lpbf_model.py |
tar -x -C /tmp/ftsrc); PY needs cadquery 2.8.0, numpy, scipy, matplotlib and pyvista.

    export FT_SRC=/tmp/ftsrc FT_CFD_SCR=/tmp/ft1_cfd/post
    PY=/tmp/ft1_cfd/venv/bin/python; W=/tmp/ft1_cfd/ft1_long_plate.py; D=$FT_SRC/desktop-lpbf/fast-track/analysis/cfd
    # control: FT-1 as drawn, the study's own round-3 commands (k-omega SST, 600 iterations, default mesh)
    $PY $D/geom.py --state FT-1 --out /tmp/ft1_cfd/geom/ft1                                            # ~5 s
    $PY $D/make_case.py --geom /tmp/ft1_cfd/geom/ft1 --kind cross --model sst --iters 600 --out /tmp/ft1_cfd/ctrl
    bash $D/run_case.sh /tmp/ft1_cfd/ctrl mesh solve           # 63 s mesh (245,939 cells), 365 s solve on 2 cores
    # FT-1 B: 132 x 80 block, 120 x 4 slot, 125 x 6 collector, 72 L/min
    $PY $W geom --out /tmp/ft1_cfd/geom/ft1b                                                           # ~7 s
    $PY $W case --geom /tmp/ft1_cfd/geom/ft1b --nozzle-lpm 72 --out /tmp/ft1_cfd/ft1b
    bash $D/run_case.sh /tmp/ft1_cfd/ft1b mesh solve           # 88 s mesh (367,888 cells), 509 s solve
    # run 3: FT-1 B at 1.5 x the flow (108 L/min), on FT-1 B's mesh
    $PY $W case --geom /tmp/ft1_cfd/geom/ft1b --nozzle-lpm 108 --out /tmp/ft1_cfd/ft1b_q108
    bash $D/run_case.sh /tmp/ft1_cfd/ft1b_q108 copymesh /tmp/ft1_cfd/ft1b solve                  # 517 s
    # run 4 (diagnostic): FT-1 B with the collector's port as wide as its plenum (120 x 6 mm), i.e. an even draw
    $PY $W geom --out /tmp/ft1_cfd/geom/ft1b_port120 --port-w 120
    $PY $W case --geom /tmp/ft1_cfd/geom/ft1b_port120 --nozzle-lpm 72 --out /tmp/ft1_cfd/ft1b_port120
    bash $D/run_case.sh /tmp/ft1_cfd/ft1b_port120 mesh solve   # 90 s mesh (369,004 cells), 520 s solve
    # not run: slot 115 / collector 120 at FT-1's flow per mm (69 L/min)
    #   $PY $W geom --out /tmp/ft1_cfd/geom/ft1b115 --slot-w 115 --col-w 120
    #   $PY $W case --geom /tmp/ft1_cfd/geom/ft1b115 --nozzle-lpm 69 --out /tmp/ft1_cfd/ft1b115
    # post.py's own cross-flow numbers (Ø30 speed, bed shear, fume capture, pressure; ~20 s), then this study's regions
    # and the speed maps (~5-10 s a case)
    for c in ctrl ft1b ft1b_q108 ft1b_port120; do $PY $W post /tmp/ft1_cfd/$c --name $c; done
    $PY $W metrics --out /tmp/ft1_cfd --cases "FT-1 (control)=/tmp/ft1_cfd/ctrl=ctrl" "FT-1 B=/tmp/ft1_cfd/ft1b=ft1b" \
        "FT-1 B, 1.5 x flow=/tmp/ft1_cfd/ft1b_q108=ft1b_q108" "FT-1 B, 120 mm port=/tmp/ft1_cfd/ft1b_port120=ft1b_port120"

'metrics' writes results.json and speed_3mm_<name>.png: horizontal speed 1, 3 and 5 mm over the 112 x 34 rectangle,
two 104 x 13 bar blanks at y = +-7.5 and the central Ø30 (mean, min, max, share >= 2.5 m/s), the speed along the flow at
x = 0 and +-50, bed shear over the same regions, tracers from 0.5-3 mm over the rectangle, the pressure drop, the flow
per mm of slot, and the solver's clock times.
"""
from __future__ import annotations

import argparse
import inspect
import json
import math
import os
import pathlib
import re
import sys
import textwrap

HERE = pathlib.Path(__file__).resolve().parent


def _src_root():
    env = os.environ.get("FT_SRC")
    if env:
        return pathlib.Path(env)
    for p in [HERE, *HERE.parents]:
        if (p / "desktop-lpbf/fast-track/analysis/cfd/geom.py").exists():
            return p
    return pathlib.Path("/tmp/ftsrc")


CFD = _src_root() / "desktop-lpbf/fast-track/analysis/cfd"
sys.path.insert(0, str(CFD))


def patch(func, subs):
    """Re-define func in its own module with each (old, new) text substitution made exactly once."""
    src = textwrap.dedent(inspect.getsource(func))
    for old, new in subs:
        n = src.count(old)
        if n != 1:
            raise RuntimeError(f"{func.__name__}: expected one '{old}', found {n}")
        src = src.replace(old, new)
    exec(compile(src, inspect.getsourcefile(func), "exec"), func.__globals__)
    return func.__globals__[func.__name__]


# ------------------------------------------------------------------------------------------------ geometry
def cmd_geom(a):
    import geom as G
    M = G.M
    M.P["well"] = (a.block[0], a.block[1], M.P["well"][2])
    M.P["nozzle_slot"] = (a.slot_w, M.P["nozzle_slot"][1])
    plate_x = a.plate[0] / 2
    ovf = (plate_x + 2.0, plate_x + 9.0) if a.ovf is None else tuple(a.ovf)
    M.P["ovf_x"] = ovf
    hx = plate_x + 17.5 if a.hx is None else a.hx
    port_w = 10.0 * a.slot_w / 45.0 if a.port_w is None else a.port_w
    G._W_PORT_W = port_w
    patch(G.cfd_solids, [
        ("col = col.cut(box(-5.0, 5.0, 37.9, 39.5, pz0, pz0 + 6.0))",
         "col = col.cut(box(-_W_PORT_W / 2, _W_PORT_W / 2, 37.9, 39.5, pz0, pz0 + 6.0))"),
        ("port=(-5.0, 5.0, pz0, pz0 + 6.0)", "port=(-_W_PORT_W / 2, _W_PORT_W / 2, pz0, pz0 + 6.0)"),
    ])
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    S, meta = G.cfd_solids("FT-1", hx=hx, col_w=a.col_w)
    solid = G.fuse_all(S)
    info = G.write_stl(solid, S, meta, out / "ft.stl")
    e = meta["enclosure"]
    v_enc = (e[1] - e[0]) * (e[3] - e[2]) * (e[5] - e[4])
    v_sol = G.box(*e).intersect(solid).Volume()
    meta.update(regions=info, solid_volume_in_enclosure_L=round(v_sol / 1e6, 3), enclosure_L=round(v_enc / 1e6, 3),
                gas_L=round((v_enc - v_sol) / 1e6, 3), n_solids=len(solid.Solids()),
                variant=dict(name="FT-1 B", plate_rect=list(a.plate), well=list(M.P["well"]), nozzle_slot=list(M.P["nozzle_slot"]),
                             ovf_x=list(ovf), hx=hx, col_w=a.col_w, port_w=port_w,
                             model="ft_model.P and geom.cfd_solids patched in memory by ft1_long_plate.py"))
    (out / "geom.json").write_text(json.dumps(meta, indent=1, default=float))
    print(json.dumps({k: meta[k] for k in ("state", "gas_L", "enclosure_L", "n_solids")}),
          {k: v["triangles"] for k, v in info.items()}, "hx", hx, "ovf", ovf, "port_w", round(port_w, 3))


# ------------------------------------------------------------------------------------------------ case
def patch_make_case():
    import make_case as MC
    patch(MC.mesh_files, [("near = (-50 * m, -55 * m, (zb - 2) * m, 55 * m, 50 * m, (zb + 30) * m)",
                           "near = ((-g['block'][0] / 2 - 10) * m, -55 * m, (zb - 2) * m, (g['block'][0] / 2 + 15) * m, "
                           "50 * m, (zb + 30) * m)")])
    patch(MC.turb_files, [("a_in = 45e-3 * 4e-3", "a_in = _W_SLOT_AREA")])
    return MC


def cmd_case(a):
    MC = patch_make_case()
    g = json.loads((pathlib.Path(a.geom) / "geom.json").read_text())
    MC._W_SLOT_AREA = g["slot"]["w"] * g["slot"]["h"] * 1e-6
    ns = argparse.Namespace(geom=a.geom, out=a.out, kind="cross", t_hot=200.0, model=a.model, res=a.res,
                            nozzle_lpm=a.nozzle_lpm, purge_lpm=15.0, inlet="none", outlet="outlet", iters=a.iters,
                            t_end=2700.0, t_write=300.0, dt=0.5, max_co=4.0, profile="cross", transient=False, avg_from=0.1)
    MC.build(ns)


# ------------------------------------------------------------------------------------------------ post
def patch_post(out_dir=None):
    import post as PO
    patch(PO.near_axes, [("xs = np.arange(-45.0, 45.01, 0.5)",
                          "xs = np.arange(-(cs.g['block'][0] / 2 + 5), cs.g['block'][0] / 2 + 5 + 0.01, 0.5)")])
    patch(PO.spill, [("xs = np.arange(-40.0, 40.01, 0.25)",
                      "xs = np.arange(-cs.g['block'][0] / 2, cs.g['block'][0] / 2 + 0.01, 0.25)")])
    patch(PO.trace, [("nb = (np.abs(q[li, 0]) < 30)", "nb = (np.abs(q[li, 0]) < cs.g['block'][0] / 2 - 10)")])
    if out_dir:
        PO.OUT = pathlib.Path(out_dir)
    return PO


def cmd_post(a):
    PO = patch_post(a.post_out)
    PO.SCR.mkdir(parents=True, exist_ok=True)
    PO.OUT.mkdir(parents=True, exist_ok=True)
    PO.do_cross(argparse.Namespace(case=a.case, name=a.name, figs=False))


# ------------------------------------------------------------------------------------------------ metrics
PLATE = (112.0, 34.0)
BARS = {"bar_y+7.5": (-52.0, 52.0, 1.0, 14.0), "bar_y-7.5": (-52.0, 52.0, -14.0, -1.0)}
Z_MM = (1.0, 3.0, 5.0)
U_OK = 2.5
XLIM = (-80.0, 90.0)                                    # figure frame, mm


def rect_pts(x0, x1, y0, y1, z, h=0.5):
    import numpy as np
    xs = np.arange(x0 + h / 2, x1, h)
    ys = np.arange(y0 + h / 2, y1, h)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    return np.stack([X.ravel(), Y.ravel(), np.full(X.size, z)], axis=1)


def regions(PO):
    """{name: callable(z_abs) -> points (mm)} for the speed samples."""
    px, py = PLATE[0] / 2, PLATE[1] / 2
    reg = {"rect_112x34": lambda z: rect_pts(-px, px, -py, py, z)}
    for k, (x0, x1, y0, y1) in BARS.items():
        reg[k] = (lambda b: (lambda z: rect_pts(*b, z)))((x0, x1, y0, y1))
    reg["bars_both"] = lambda z: __import__("numpy").concatenate([rect_pts(*b, z) for b in BARS.values()])
    reg["d30"] = lambda z: PO.disc(15.0, z)
    return reg


def stats(v):
    import numpy as np
    return dict(mean=float(v.mean()), min=float(v.min()), max=float(v.max()), p5=float(np.percentile(v, 5)),
                share_ge_2p5=float((v >= U_OK).mean()), n=int(len(v)))


def clock(case, log):
    f = pathlib.Path(case) / log
    if not f.exists():
        return None
    m = re.findall(r"ClockTime = ([0-9.]+) s", f.read_text(errors="replace"))
    if not m:
        m = re.findall(r"Finished meshing in = ([0-9.]+) s", f.read_text(errors="replace"))
    return float(m[-1]) if m else None


def case_metrics(PO, label, path, post_name, post_out, tracers=True):
    import numpy as np
    cs = PO.Case(path)
    g, zb = cs.g, cs.zb
    res = dict(label=label, case=str(path), cells=int(cs.mesh.n_cells), iterations=float(cs.time),
               nozzle_lpm=cs.meta["nozzle_lpm"], slot=g["slot"], collector=g["collector"], block=g["block"],
               hopper_x=g["hx"], variant=g.get("variant"))
    w = g["slot"]["w"]
    q = cs.meta["nozzle_lpm"]
    res["flow_per_mm_slot_L_min"] = q / w
    res["flow_per_m_slot_m2_s"] = q / 60000.0 / (w / 1000.0)
    res["slot_mean_speed_m_s"] = q / 60000.0 / (w * g["slot"]["h"] * 1e-6)
    port = g["collector"]["port"]
    res["port_mm"] = [port[1] - port[0], port[3] - port[2]]
    res["port_mean_speed_m_s"] = q / 60000.0 / ((port[1] - port[0]) * (port[3] - port[2]) * 1e-6)
    # speeds over the regions
    sp = {}
    for name, fn in regions(PO).items():
        sp[name] = {}
        for z in Z_MM:
            s = cs.sample(fn(zb + z))
            ok = s["valid"]
            u = s["U"][ok]
            h = np.hypot(u[:, 0], u[:, 1])
            d = stats(h)
            d["valid_frac"] = float(ok.mean())
            d["full_speed_mean"] = float(np.linalg.norm(u, axis=1).mean())
            d["uy_mean"] = float(u[:, 1].mean())
            sp[name][f"z{z:g}"] = d
    res["horizontal_speed_m_s"] = sp
    # speed along the flow (y) at x = 0 and +-50
    ys = np.arange(-27.0, 27.01, 1.0)
    prof = {}
    for x in (-50.0, 0.0, 50.0):
        prof[f"x{x:+g}"] = {}
        for z in Z_MM:
            pts = np.stack([np.full(len(ys), x), ys, np.full(len(ys), zb + z)], axis=1)
            s = cs.sample(pts)
            u = np.where(s["valid"][:, None], s["U"], np.nan)
            h = np.hypot(u[:, 0], u[:, 1])
            on = np.abs(ys) <= PLATE[1] / 2
            prof[f"x{x:+g}"][f"z{z:g}"] = dict(y_mm=ys.tolist(), speed=[None if not np.isfinite(v) else round(float(v), 4) for v in h],
                                               mean_over_plate_y=float(np.nanmean(h[on])), min_over_plate_y=float(np.nanmin(h[on])),
                                               max_over_plate_y=float(np.nanmax(h[on])))
    res["profile_along_flow"] = prof
    # bed shear over the regions
    b = cs.bnd["bed"]
    c = np.asarray(b.cell_centers().points) * 1000.0
    tau = np.linalg.norm(np.asarray(b.cell_data[cs.wf]), axis=1) * PO.RHO
    area = np.asarray(b.compute_cell_sizes(length=False, volume=False).cell_data["Area"]) * 1e6
    px, py = PLATE[0] / 2, PLATE[1] / 2
    zones = {"rect_112x34": (np.abs(c[:, 0]) <= px) & (np.abs(c[:, 1]) <= py), "d30": np.hypot(c[:, 0], c[:, 1]) < 15.0}
    for k, (x0, x1, y0, y1) in BARS.items():
        zones[k] = (c[:, 0] >= x0) & (c[:, 0] <= x1) & (c[:, 1] >= y0) & (c[:, 1] <= y1)
    zones["bars_both"] = zones["bar_y+7.5"] | zones["bar_y-7.5"]
    sh = {}
    for k, m in zones.items():
        if not m.any():
            continue
        t, aa = tau[m], area[m]
        sh[k] = dict(mean=float((t * aa).sum() / aa.sum()), max=float(t.max()), min=float(t.min()),
                     area_mm2=float(aa.sum()), frac_area_above_0p053=float(aa[t > PO.THR_LO].sum() / aa.sum()),
                     frac_area_above_0p118=float(aa[t > PO.THR_HI].sum() / aa.sum()))
    res["bed_shear_Pa"] = sh
    res["shear_thresholds_Pa"] = dict(lo_63um=PO.THR_LO, hi_63um=PO.THR_HI)
    res["pressure"] = PO.pressure(cs)
    res["convergence"] = PO.convergence(cs)
    # tracers from 0.5-3 mm over the rectangle (post.py's own trace(); its Ø30 numbers are in post_cfd)
    if tracers:
        near = PO.Field(cs.grid("near", *PO.near_axes(cs)))          # cached by 'post' (post.py's own grid)
        boxf = PO.Field(cs.grid("box", *PO.box_axes(cs)))
        rng = np.random.default_rng(1)
        p0 = np.concatenate([rect_pts(-px, px, -py, py, zb + z, h=2.0) for z in (0.5, 1.0, 2.0, 3.0)])
        p0[:, :2] += rng.uniform(-0.05, 0.05, size=(len(p0), 2))
        fate, tt, dmin, t_win, back, paths = PO.trace(near, boxf, p0, cs)
        cap = dict(n=len(p0), captured=float((fate == 1).mean()), escaped=float((fate == 2).mean()),
                   stalled=float((fate == 3).mean()))
        st = np.where(fate == 3)[0]
        if len(st):
            pe = np.array([paths[i][-1] if len(paths[i]) else p0[i] for i in st])
            lip = (pe[:, 1] > g["collector"]["y_face"] - 8) & (pe[:, 2] < zb + g["collector"]["z0"] + 1.0)
            cap["stalled_at_collector_lower_lip"] = float(lip.sum() / len(p0))
        for z in (0.5, 1.0, 2.0, 3.0):
            m = np.isclose(p0[:, 2], zb + z)
            cap[f"captured_from_z{z:g}"] = float((fate[m] == 1).mean())
        for k, (x0, x1, y0, y1) in BARS.items():
            m = (p0[:, 0] >= x0) & (p0[:, 0] <= x1) & (p0[:, 1] >= y0) & (p0[:, 1] <= y1)
            cap[f"captured_{k}"] = float((fate[m] == 1).mean())
        inn = np.abs(p0[:, 0]) <= 15
        cap["captured_|x|<=15"] = float((fate[inn] == 1).mean())
        cap["captured_|x|>40"] = float((fate[np.abs(p0[:, 0]) > 40] == 1).mean())
        res["tracers_rect_0p5_3mm"] = cap
    # post.py's own cross-flow numbers (do_cross), if 'post' was run
    pj = pathlib.Path(post_out) / "cfd.json"
    if pj.exists():
        d = json.loads(pj.read_text()).get("cross", {}).get(post_name)
        if d:
            res["post_cfd"] = {k: d[k] for k in ("speed_over_build_area", "bed_shear_Pa", "pressure", "jet_flow", "capture",
                                                 "speed_2mm_under_slide") if k in d}
    res["clock_s"] = {k: clock(path, f"log.{k}") for k in ("blockMesh", "snappyHexMesh", "simpleFoam")}
    return cs, res


def fig_speed(cs, res, fname, vmax):
    """Horizontal speed 3 mm over the bed, top view."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.patches import Circle, Rectangle
    ramp = ["#ffffff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
    cmap = LinearSegmentedColormap.from_list("blue_seq", ramp)
    INK, INK2, ORANGE = "#191919", "#666666", "#f47230"
    g, zb = cs.g, cs.zb
    bw, bd = g["block"][0], g["block"][1]
    xs = np.arange(XLIM[0], XLIM[1] + 0.01, 0.5)                  # the same frame for every run
    ys = np.arange(-30.0, 30.01, 0.5)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    s = cs.sample(np.stack([X.ravel(), Y.ravel(), np.full(X.size, zb + 3.0)], axis=1))
    u = np.where(s["valid"][:, None], s["U"], np.nan)
    h = np.hypot(u[:, 0], u[:, 1]).reshape(X.shape)
    fig, ax = plt.subplots(figsize=(10.0, 4.0), dpi=150)
    pm = ax.pcolormesh(xs, ys, h.T, cmap=cmap, vmin=0, vmax=vmax, shading="nearest", rasterized=True)
    cl = ax.contour(xs, ys, h.T, levels=[U_OK], colors=[ORANGE], linewidths=1.6)
    px, py = PLATE[0] / 2, PLATE[1] / 2
    ax.add_patch(Rectangle((-px, -py), 2 * px, 2 * py, fill=False, ec=INK, lw=1.2))
    for (x0, x1, y0, y1) in BARS.values():
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=INK, lw=0.8, ls="--"))
    ax.add_patch(Circle((0, 0), 15.0, fill=False, ec=INK2, lw=0.9, ls=":"))
    sw, cw = g["slot"]["w"], g["collector"]["w"]
    ax.plot([-sw / 2, sw / 2], [-27.6, -27.6], color=INK, lw=3, solid_capstyle="butt")
    ax.plot([-cw / 2, cw / 2], [27.6, 27.6], color=INK, lw=3, solid_capstyle="butt")
    ax.text(0, -30.6, f"slot {sw:g} x {g['slot']['h']:g} mm, {cs.meta['nozzle_lpm']:g} L/min", ha="center", va="top", fontsize=8, color=INK)
    ax.text(0, 29.4, f"collector {cw:g} x {g['collector']['z1'] - g['collector']['z0']:g} mm", ha="center", va="bottom", fontsize=8, color=INK)
    hx = g["hx"]                                        # blade (bed to 12 mm) solid; hopper (6 mm up) outlined
    ax.add_patch(Rectangle((hx - 14, -23), 4, 46, fill=True, fc="#bdbdbd", ec=INK2, lw=0.6))
    ax.add_patch(Rectangle((hx - 10, -23), 20, 46, fill=False, ec=INK2, lw=0.6, ls="--"))
    ax.text(hx, 20.0, "hopper, 6 mm up", ha="center", va="center", fontsize=6.5, color=INK)
    ax.text(hx - 12, 24.5, "blade", ha="center", va="bottom", fontsize=6.5, color=INK)
    ax.text(-PLATE[0] / 2 + 1, PLATE[1] / 2 + 0.8, "112 x 34 plate", ha="left", va="bottom", fontsize=7, color=INK)
    ax.set_aspect("equal")
    ax.set_xlim(xs[0], xs[-1])
    ax.set_ylim(-36, 33)
    ax.set_xlabel("x, mm (recoat direction)")
    ax.set_ylabel("y, mm (gas flow)")
    rq = res["horizontal_speed_m_s"]
    ax.set_title(f"{res['label']}: horizontal gas speed 3 mm above the bed (orange line: 2.5 m/s)\n"
                 f"112 x 34 plate: mean {rq['rect_112x34']['z3']['mean']:.2f} m/s, {rq['rect_112x34']['z3']['share_ge_2p5'] * 100:.0f} % "
                 f"of it at >= 2.5 m/s; bars (dashed): {rq['bars_both']['z3']['mean']:.2f} m/s, "
                 f"{rq['bars_both']['z3']['share_ge_2p5'] * 100:.0f} %; central Ø30 (dotted): {rq['d30']['z3']['mean']:.2f} m/s",
                 fontsize=8.5, loc="left")
    cb = fig.colorbar(pm, ax=ax, fraction=0.025, pad=0.01)
    cb.set_label("m/s")
    for sp_ in ("top", "right"):
        ax.spines[sp_].set_visible(False)
    fig.tight_layout()
    fig.savefig(fname)
    plt.close(fig)


def cmd_metrics(a):
    PO = patch_post(a.post_out)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    resf = out / "results.json"
    allres = json.loads(resf.read_text()) if resf.exists() else {}
    runs = allres.setdefault("runs", {})
    for spec in a.cases:
        label, path, name = spec.split("=")
        cs, res = case_metrics(PO, label, path, name, a.post_out, not a.no_tracers)
        old = runs.get(name, {})
        if "wall_s" in old:
            res["wall_s"] = old["wall_s"]
        runs[name] = res
        fig_speed(cs, res, out / f"speed_3mm_{name}.png", a.vmax)
        r = res["horizontal_speed_m_s"]
        print(f"{name}: Ø30 z3 {r['d30']['z3']['mean']:.3f} (|U| {r['d30']['z3']['full_speed_mean']:.3f}); rect z1/3/5 "
              f"{r['rect_112x34']['z1']['mean']:.3f}/{r['rect_112x34']['z3']['mean']:.3f}/{r['rect_112x34']['z5']['mean']:.3f}; "
              f"share>=2.5 rect {r['rect_112x34']['z3']['share_ge_2p5']:.3f}; dp {res['pressure'].get('inlet_minus_outlet_Pa')}")
    allres["notes"] = dict(speed="horizontal speed sqrt(Ux^2 + Uy^2) sampled on 0.5 mm grids (Ø30: post.disc's equal-area points); "
                                 "share_ge_2p5 is the area share at >= 2.5 m/s",
                           regions=dict(rect_112x34="|x| <= 56, |y| <= 17", bars="104 x 13 mm, x +-52, y 1..14 and -14..-1",
                                        d30="r < 15 mm, the study's build area"),
                           shear="wall shear on the bed patch (rho = 1.65 kg/m3), area-weighted over faces whose centers are in the region",
                           pressure="inlet patch area-average p minus the outlet's (0), x rho",
                           tracers="post.py's trace(): steady-flow tracers released 0.5, 1, 2, 3 mm up on a 2 mm grid over the rectangle")
    resf.write_text(json.dumps(allres, indent=1, default=float))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("geom")
    p.add_argument("--out", required=True)
    p.add_argument("--plate", type=float, nargs=2, default=list(PLATE), help="rectangular plate, x y (mm)")
    p.add_argument("--block", type=float, nargs=2, default=[132.0, 80.0], help="well block, x y (mm)")
    p.add_argument("--slot-w", type=float, default=120.0)
    p.add_argument("--col-w", type=float, default=125.0)
    p.add_argument("--port-w", type=float, default=None, help="collector port width (default 10 x slot_w/45)")
    p.add_argument("--hx", type=float, default=None, help="hopper park (default plate_x/2 + 17.5)")
    p.add_argument("--ovf", type=float, nargs=2, default=None, help="overflow slot x range (default plate_x/2 + 2..9)")
    p = sub.add_parser("case")
    p.add_argument("--geom", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--nozzle-lpm", type=float, default=72.0)
    p.add_argument("--model", default="sst", choices=("laminar", "sst"))
    p.add_argument("--res", default="medium", choices=("coarse", "medium", "fine"))
    p.add_argument("--iters", type=int, default=600)
    p = sub.add_parser("post")
    p.add_argument("case")
    p.add_argument("--name", required=True)
    p.add_argument("--post-out", default=os.environ.get("FT_POST_OUT", "/tmp/ft1_cfd/post-out"))
    p = sub.add_parser("metrics")
    p.add_argument("--cases", nargs="+", required=True, help="label=case_path=post_name ...")
    p.add_argument("--out", default="/tmp/ft1_cfd")
    p.add_argument("--vmax", type=float, default=4.0, help="color scale top, m/s (the same for every run)")
    p.add_argument("--no-tracers", action="store_true", help="skip the tracers over the rectangle")
    p.add_argument("--post-out", default=os.environ.get("FT_POST_OUT", "/tmp/ft1_cfd/post-out"))
    a = ap.parse_args()
    {"geom": cmd_geom, "case": cmd_case, "post": cmd_post, "metrics": cmd_metrics}[a.cmd](a)


if __name__ == "__main__":
    main()
