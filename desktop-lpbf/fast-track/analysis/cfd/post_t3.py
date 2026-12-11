"""FT-1T3 CFD (PR 294): the T3 bed (112 x 51 plate, three 104 x 13 tensile-bar blanks) under the MK-27 slot nozzle
and exhaust collector with their manifolds modeled (geom.py --bed t3, make_case.py --model sst), against PR 339's
result for the same 86 L/min with a uniform slot.

Per case ('metrics'):
  - horizontal gas speed 1, 3 and 5 mm over each blank and the whole plate (0.5 mm grid; mean, min, max, p5, share
    >= 2.5 m/s);
  - wall shear on the bed under the blanks and the plate against post.py's Shao & Lu band for 63 um powder
    (THR_HI = 0.118 Pa);
  - fume: tracers released 0.5, 1, 2 and 3 mm up on a 2 mm grid over the plate, followed by post.py's trace()
    (caught by the collector on the first pass, escaped into the box, stalled), as PR 339 did;
  - the slot exit along x: the flow speed 0.5 mm inside the exit, averaged over the slot's 4 mm height, on a 0.25 mm
    pitch across the 120 mm (raw, and in a 4 mm moving average, the old hole pitch);
  - the flow through each distributor hole and each baffle hole, the split between the two exhaust ports, and the
    pressures along the path (feed bore, plenum, slot channel, box, collector channel, rear manifold; the ports are
    at 0 Pa).
Every field is the fieldAverage mean over the case's last iterations (the 'avg' function object; its window is read
from system/controlDict), and the function-object series are averaged over the same window: the distributor's jets
keep the iterates from settling to a steady state.

'study': GCI (Celik et al. 2008, J. Fluids Eng. 130, 078001) on three meshes of the same geometry (make_case.py
--res coarse / medium / fine: background cells 1.6 / 1.0 / 0.8 x 8 x 12 x 4 mm with the same refinement levels, so
h scales with the factor: r21 = 1.25, r32 = 1.6), where the three values converge monotonically.

Run (/tmp/venv/bin/python, 2-6 min a case, < 3 GB):
    post_t3.py metrics /tmp/t3cfd/coarse --name coarse
    post_t3.py study --names coarse medium fine
    post_t3.py figures --map coarse fine fix1_coarse --profile coarse medium fine fix1_coarse --study coarse medium fine
Writes desktop-lpbf/fast-track/analysis/out/cfd/ft1t3.json (merged case by case) and the ft1t3_*.png figures.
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

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import post as PO                                   # noqa: E402
import make_case as MC                              # noqa: E402

PO.SCR = pathlib.Path(os.environ.get("FT_CFD_SCR", "/tmp/ft-cfd/post-t3"))     # resampled fields (not committed)
OUT = PO.OUT
JS = OUT / "ft1t3.json"
U_OK = 2.5                                          # m/s: PR 339's floor for the blanks
Z_MM = (1.0, 3.0, 5.0)
BLANKS = ("near_nozzle", "middle", "near_collector")
RES_H = {"coarse": 1.6, "medium": 1.0, "fine": 0.8, "xfine": 0.64}
# PR 339 (tensile-bars.md section 10.2), FT-1's T3 bed at 86 L/min with a uniform 120 x 4 slot, 3 mm up
PR339 = dict(plate=dict(mean=2.88, min=2.30, max=3.20, share_ge_2p5=0.96),
             near_nozzle=dict(mean=3.10, min=3.04, max=3.15, share_ge_2p5=1.0),
             middle=dict(mean=2.92, min=2.72, max=3.07, share_ge_2p5=1.0),
             near_collector=dict(mean=2.66, min=2.39, max=2.81, share_ge_2p5=0.99),
             shear_max_blanks_Pa=0.109, shear_max_plate_Pa=0.138, plate_frac_above_0p118=0.003,
             fume_caught=0.97, fume_escaped=0.003, dp_Pa=2.0)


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


# post.py's trace() counts an escaped tracer that comes back low over the Ø40's build area as re-entrained; on T3
# that region is the plate (10 mm in from its ends)
PO.trace = patch(PO.trace, [("nb = (np.abs(q[li, 0]) < 30) & (q[li, 1] > -27) & (q[li, 1] < 27)",
                             "nb = (np.abs(q[li, 0] - cs.g['plate_c'][0]) < cs.g['plate_rect'][0] / 2 - 10) & "
                             "(np.abs(q[li, 1] - cs.g['plate_c'][1]) < cs.g['plate_rect'][1] / 2)")])


def near_axes(cs):
    """The tracers' fine grid: the slot exit to 6 mm into the collector, |x| <= 66, the bed to 30 mm up."""
    zb, g = cs.zb, cs.g
    xs = np.arange(-66.0, 66.01, 0.5)
    ys = np.arange(g["slot"]["y_exit"] - 2.0, g["collector"]["y_face"] + 6.01, 0.5)
    zs = np.concatenate([np.arange(zb, zb + 12.0, 0.25), np.arange(zb + 12.0, zb + 30.01, 1.0)])
    return xs, ys, zs


def rect_pts(x0, x1, y0, y1, z, h=0.5):
    xs = np.arange(x0 + h / 2, x1, h)
    ys = np.arange(y0 + h / 2, y1, h)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    return np.stack([X.ravel(), Y.ravel(), np.full(X.size, z)], axis=1)


def stats(v):
    return dict(mean=float(v.mean()), min=float(v.min()), max=float(v.max()), p5=float(np.percentile(v, 5)),
                share_ge_2p5=float((v >= U_OK).mean()), n=int(len(v)))


def regions(g):
    """{name: (x0, x1, y0, y1)} mm: the plate and the three blanks."""
    (cx, cy), (pw, pd) = g["plate_c"], g["plate_rect"]
    reg = {"plate": (cx - pw / 2, cx + pw / 2, cy - pd / 2, cy + pd / 2)}
    for k, b in zip(BLANKS, g["blanks"]):
        reg[k] = tuple(b)
    return reg


def avg_start(case):
    m = re.search(r"avg\s*\{[^}]*timeStart\s+([0-9.eE+-]+)", (pathlib.Path(case) / "system" / "controlDict").read_text())
    return float(m.group(1)) if m else 0.0


def fo_rows(case, fo, name):
    d = pathlib.Path(case) / "postProcessing" / fo
    if not d.exists():
        return None
    rows = []
    for t in sorted(d.iterdir(), key=lambda p: float(p.name)):
        f = t / name
        if f.exists():
            for ln in f.read_text().splitlines():
                if ln.strip() and not ln.startswith("#"):
                    rows.append([float(v.strip("()")) for v in ln.split()])
    return np.array(rows) if rows else None


def fo_mean(case, fo, name, t0):
    a = fo_rows(case, fo, name)
    if a is None:
        return None
    sel = a[a[:, 0] >= t0]
    return (sel if len(sel) else a[-1:]).mean(axis=0)[1:]


def disc_flows(cs, holes, y):
    """Flow (L/min) through each round hole of a row: the y velocity averaged over the hole's section at y."""
    rr = holes["r"]
    out = []
    for x in holes["x"]:
        gx, gz = np.meshgrid(np.linspace(x - rr, x + rr, 31), np.linspace(holes["z"] - rr, holes["z"] + rr, 31),
                             indexing="ij")
        m = (gx - x) ** 2 + (gz - holes["z"]) ** 2 <= rr ** 2
        s = cs.sample(np.stack([gx[m], np.full(m.sum(), y), gz[m] + cs.zb], axis=1))
        out.append(float(s["U"][:, 1].mean() * math.pi * rr ** 2 * 1e-6 * 60000.0))
    return np.array(out)


def spread(f):
    return dict(mean=float(f.mean()), min=float(f.min()), max=float(f.max()), cov=float(f.std() / f.mean()),
                min_over_mean=float(f.min() / f.mean()), max_over_mean=float(f.max() / f.mean()))


def slot_exit(cs, dy=0.5):
    """The slot's flow along x, dy inside its exit: Uy averaged over the slot height at each x (0.25 mm pitch)."""
    sl, zb = cs.g["slot"], cs.zb
    xs = np.arange(sl["x"][0] + 0.125, sl["x"][1], 0.25)
    zs = np.arange(sl["z0"] + 0.125, sl["z0"] + sl["h"], 0.25)
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    s = cs.sample(np.stack([X.ravel(), np.full(X.size, sl["y_exit"] - dy), Z.ravel() + zb], axis=1))
    q = s["U"][:, 1].reshape(X.shape).mean(axis=1)
    k = 16                                                  # 4 mm
    q4 = np.convolve(q, np.ones(k) / k, mode="valid")
    flow = float(q.mean() * sl["w"] * sl["h"] * 1e-6 * 60000.0)
    d = dict(y_mm=sl["y_exit"] - dy, flow_L_min=flow, raw_0p25mm=spread(q), avg_4mm=spread(q4))
    xb = np.arange(sl["x"][0], sl["x"][1] + 0.01, 1.0)
    d["profile_1mm"] = dict(x_mm=((xb[:-1] + xb[1:]) / 2).tolist(),
                            uy=[round(float(q[(xs >= a) & (xs < b)].mean()), 4) for a, b in zip(xb[:-1], xb[1:])])
    return d, (xs, q)


def speed_map(cs, z=3.0, h=0.5):
    """Horizontal speed on a grid z mm over the bed from the slot exit to the collector face (cached)."""
    g = cs.g
    xs = np.arange(-66.0 + h / 2, 66.0, h)
    ys = np.arange(g["slot"]["y_exit"] + h / 2, g["collector"]["y_face"], h)
    PO.SCR.mkdir(parents=True, exist_ok=True)
    f = PO.SCR / f"{cs.path.name}_t{cs.time:g}_map_z{z:g}.npz"
    if f.exists():
        d = np.load(f)
        return d["x"], d["y"], d["s"]
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    s = cs.sample(np.stack([X.ravel(), Y.ravel(), np.full(X.size, cs.zb + z)], axis=1))
    sp = np.where(s["valid"], np.hypot(s["U"][:, 0], s["U"][:, 1]), np.nan).reshape(X.shape)
    np.savez_compressed(f, x=xs, y=ys, s=sp)
    return xs, ys, sp


def case_metrics(path, name, tracers=True):
    cs = PO.Case(path)
    g, zb, G = cs.g, cs.zb, cs.g["gas"]
    t0 = avg_start(path)
    res = dict(name=name, case=str(path), res=cs.meta["res"], h_factor=RES_H.get(cs.meta["res"]),
               cells=int(cs.mesh.n_cells), iterations=float(cs.time), averaged_from_iteration=t0, lpm=g["lpm"],
               model=g["model"])
    n, c = G["noz"], G["col"]
    res["geometry"] = dict(noz_body=dict(x=n["x"], y=n["y"], z=n["z"]), plenum=n["plenum"],
                           holes=dict(n=len(n["holes"]["x"]), pitch=n["holes"]["x"][1] - n["holes"]["x"][0],
                                      d=2 * n["holes"]["r"]),
                           col_body=dict(x=c["x"], y=c["y"], z=c["z"]), manifold=c["manifold"],
                           baffle_holes=dict(n=len(c["holes"]["x"]), pitch=c["holes"]["x"][1] - c["holes"]["x"][0],
                                             d=2 * c["holes"]["r"]))
    # speeds over the blanks and the plate
    reg = regions(g)
    sp = {}
    for k, b in list(reg.items()) + [("blanks_all", None)]:
        sp[k] = {}
        for z in Z_MM:
            pts = (np.concatenate([rect_pts(*reg[bk], zb + z) for bk in BLANKS]) if b is None
                   else rect_pts(*b, zb + z))
            s = cs.sample(pts)
            u = s["U"][s["valid"]]
            hsp = np.hypot(u[:, 0], u[:, 1])
            d = stats(hsp)
            d.update(valid_frac=float(s["valid"].mean()), uy_mean=float(u[:, 1].mean()))
            sp[k][f"z{z:g}"] = d
    res["horizontal_speed_m_s"] = sp
    # speed along x over each blank's center line, 3 mm up (1 mm bins)
    xs = np.arange(-51.5, 52.0, 1.0)
    alongx = {}
    for k in BLANKS:
        x0, x1, y0, y1 = reg[k]
        s = cs.sample(np.stack([xs, np.full(len(xs), 0.5 * (y0 + y1)), np.full(len(xs), zb + 3.0)], axis=1))
        alongx[k] = [round(float(v), 4) for v in np.hypot(s["U"][:, 0], s["U"][:, 1])]
    res["speed_along_x_3mm"] = dict(x_mm=xs.tolist(), **alongx)
    # bed shear: every face at the powder plane under the plate and the blanks
    cc, tau, area = [], [], []
    for pn in cs.bnd.keys():
        b = cs.bnd[pn]
        if b is None or b.n_cells == 0 or cs.wf not in b.cell_data:
            continue
        ctr = np.asarray(b.cell_centers().points) * 1000.0
        m = np.abs(ctr[:, 2] - zb) < 1e-3
        if not m.any():
            continue
        cc.append(ctr[m])
        tau.append(np.linalg.norm(np.asarray(b.cell_data[cs.wf])[m], axis=1) * PO.RHO)
        area.append(np.asarray(b.compute_cell_sizes(length=False, volume=False).cell_data["Area"])[m] * 1e6)
    cc, tau, area = np.concatenate(cc), np.concatenate(tau), np.concatenate(area)
    sh = {}
    zones = {k: (cc[:, 0] >= b[0]) & (cc[:, 0] <= b[1]) & (cc[:, 1] >= b[2]) & (cc[:, 1] <= b[3]) for k, b in reg.items()}
    zones["blanks_all"] = zones[BLANKS[0]] | zones[BLANKS[1]] | zones[BLANKS[2]]
    for k, m in zones.items():
        if not m.any():
            continue
        t, a = tau[m], area[m]
        sh[k] = dict(mean=float((t * a).sum() / a.sum()), max=float(t.max()), p99=float(np.percentile(t, 99)),
                     area_mm2=float(a.sum()), frac_area_above_0p053=float(a[t > PO.THR_LO].sum() / a.sum()),
                     frac_area_above_0p118=float(a[t > PO.THR_HI].sum() / a.sum()))
    res["bed_shear_Pa"] = sh
    res["shear_thresholds_Pa"] = dict(lo_63um=PO.THR_LO, hi_63um=PO.THR_HI)
    # the slot exit, the distributor, the baffle
    res["slot_exit"], _ = slot_exit(cs)
    res["slot_exit_4mm_in"], _ = slot_exit(cs, dy=4.0)
    hf = disc_flows(cs, n["holes"], 0.5 * (n["web"][0] + n["web"][1]))
    res["distributor_holes_L_min"] = dict(spread(hf), sum=float(hf.sum()), each=[round(float(v), 3) for v in hf])
    bf = disc_flows(cs, c["holes"], 0.5 * (c["baffle"][0] + c["baffle"][1]))
    res["baffle_holes_L_min"] = dict(spread(bf), sum=float(bf.sum()), each=[round(float(v), 3) for v in bf])
    if n.get("strip"):     # MK-27e: 0.5 mm before and after it, over the channel's section (|x| <= 58, 0.25 mm grid):
        st = n["strip"]    # the static pressure's mean and the total pressure weighted by the flow (the jets' head too)
        gx, gz = np.meshgrid(np.arange(-58.0, 58.01, 0.25), np.arange(st["z"][0] + 0.125, st["z"][1], 0.25), indexing="ij")
        pr_ = []
        for y_ in (st["y"][0] - 0.5, st["y"][1] + 0.5):
            s = cs.sample(np.stack([gx.ravel(), np.full(gx.size, y_), zb + gz.ravel()], axis=1))
            u_, p_ = s["U"][s["valid"]], s["p"][s["valid"]] * PO.RHO
            pt_ = p_ + 0.5 * PO.RHO * (u_ ** 2).sum(axis=1)
            pr_.append((float(p_.mean()), float((pt_ * u_[:, 1]).sum() / u_[:, 1].sum())))
        res["strip"] = dict(cs.meta.get("strip", {}), p_before_Pa=pr_[0][0], p_after_Pa=pr_[1][0],
                            dp_Pa=pr_[0][0] - pr_[1][0], p_total_before_Pa=pr_[0][1], p_total_after_Pa=pr_[1][1],
                            dp_total_Pa=pr_[0][1] - pr_[1][1])
    # ports and pressures (function-object series averaged over the averaging window; ports at p = 0)
    ql = fo_mean(path, "qOut_l", "surfaceFieldValue.dat", t0)
    qr = fo_mean(path, "qOut_r", "surfaceFieldValue.dat", t0)
    pin = fo_mean(path, "pIn", "surfaceFieldValue.dat", t0)
    ports = {}
    if ql is not None and qr is not None:
        a, b = ql[0] * 60000.0, qr[0] * 60000.0
        ports = dict(left_L_min=float(a), right_L_min=float(b), left_share=float(a / (a + b)), total_L_min=float(a + b))
    res["ports"] = ports
    pr = fo_mean(path, "probes", "p", t0)
    labels = [lab for _, lab in MC.t3_probes(g)]
    probes = {lab: float(v * PO.RHO) for lab, v in zip(labels, pr)} if pr is not None else {}
    pu = fo_mean(path, "probes", "U", t0)
    if pu is not None:
        uu = pu.reshape(-1, 3)
        res["probe_speed_m_s"] = {lab: float(np.linalg.norm(v)) for lab, v in zip(labels, uu)}
    res["probe_p_Pa"] = probes
    p_in = float(pin[0] * PO.RHO) if pin is not None else None
    box = [probes[k] for k in ("box back left", "box front right") if k in probes]
    p_box = float(np.mean(box)) if box else None
    a_in = math.pi * g["inlet"]["r"] ** 2 * 1e-6
    v_in = g["lpm"] / 60000.0 / a_in
    plen = [v for k, v in probes.items() if k.startswith("plenum")]
    man = [v for k, v in probes.items() if k.startswith("manifold")]
    res["pressure_Pa"] = dict(
        inlet_static=p_in, inlet_bore_speed_m_s=v_in, inlet_dynamic=0.5 * PO.RHO * v_in ** 2,
        inlet_total=(p_in + 0.5 * PO.RHO * v_in ** 2) if p_in is not None else None,
        plenum_mean=float(np.mean(plen)) if plen else None, plenum_min=float(min(plen)) if plen else None,
        plenum_max=float(max(plen)) if plen else None,
        slot_channel_x0=probes.get("slot channel x+0"), box=p_box,
        collector_channel_x0=probes.get("collector channel x+0"),
        manifold_x0=probes.get("manifold x+0"), manifold_ends=float(np.mean([probes.get("manifold x-64"),
                                                                             probes.get("manifold x+64")])) if man else None,
        feed_to_box=(p_in - p_box) if (p_in is not None and p_box is not None) else None,
        box_to_ports=p_box, ports=0.0)
    res["convergence"] = PO.convergence(cs)
    res["convergence"].pop("probe_speed_last20pct", None)          # post.py's Ø40 probe labels; see probe_speed_m_s
    # fume tracers over the plate (post.py's trace(), PR 339's release grid)
    if tracers:
        near = PO.Field(cs.grid(f"t3near_t{cs.time:g}", *near_axes(cs)))
        boxf = PO.Field(cs.grid(f"t3box_t{cs.time:g}", *PO.box_axes(cs)))
        rng = np.random.default_rng(1)
        x0, x1, y0, y1 = reg["plate"]
        p0 = np.concatenate([rect_pts(x0, x1, y0, y1, zb + z, h=2.0) for z in (0.5, 1.0, 2.0, 3.0)])
        p0[:, :2] += rng.uniform(-0.05, 0.05, size=(len(p0), 2))
        fate, tt, dmin, t_win, back, paths = PO.trace(near, boxf, p0, cs)
        cap = dict(n=len(p0), caught=float((fate == 1).mean()), escaped=float((fate == 2).mean()),
                   stalled=float((fate == 3).mean()))
        for z in (0.5, 1.0, 2.0, 3.0):
            m = np.isclose(p0[:, 2], zb + z)
            cap[f"caught_from_z{z:g}"] = float((fate[m] == 1).mean())
        for k in BLANKS:
            bx0, bx1, by0, by1 = reg[k]
            m = (p0[:, 0] >= bx0) & (p0[:, 0] <= bx1) & (p0[:, 1] >= by0) & (p0[:, 1] <= by1)
            cap[f"caught_over_{k}"] = float((fate[m] == 1).mean())
        e = fate == 2
        if e.any():
            cap["escaped_back_over_plate"] = float(back[e].mean())
            cap["frac_all_within_30mm_of_slide"] = float((dmin[e] < 30).sum() / len(p0))
        cap["transit_s_median_caught"] = float(np.median(tt[fate == 1])) if (fate == 1).any() else None
        res["fume_tracers_plate_0p5_3mm"] = cap
    res["clock_s"] = {}
    for k in ("snappyHexMesh", "simpleFoam"):
        f = pathlib.Path(path) / f"log.{k}"
        if f.exists():
            mm = re.findall(r"ClockTime = ([0-9.]+) s", f.read_text(errors="replace"))
            res["clock_s"][k] = float(mm[-1]) if mm else None
    return cs, res


def load():
    return json.loads(JS.read_text()) if JS.exists() else {}


def save(d):
    OUT.mkdir(parents=True, exist_ok=True)
    JS.write_text(json.dumps(d, indent=1) + "\n")


def cmd_metrics(a):
    cs, res = case_metrics(a.case, a.name, tracers=not a.no_tracers)
    _, (xs, q) = slot_exit(cs)
    PO.SCR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(PO.SCR / f"{a.name}_slot.npz", x=xs, q=q)
    np.savez_compressed(PO.SCR / f"{a.name}_map.npz", *speed_map(cs))
    d = load()
    d.setdefault("cases", {})[a.name] = res
    d["pr339_uniform_slot"] = PR339
    save(d)
    hs = res["horizontal_speed_m_s"]
    print(a.name, res["cells"], "cells; 3 mm:",
          {k: (round(hs[k]["z3"]["mean"], 2), round(hs[k]["z3"]["min"], 2), round(hs[k]["z3"]["share_ge_2p5"], 3))
           for k in hs})
    print(" slot exit cov", round(res["slot_exit"]["raw_0p25mm"]["cov"], 3), "4 mm", round(res["slot_exit"]["avg_4mm"]["cov"], 3),
          "holes cov", round(res["distributor_holes_L_min"]["cov"], 3), "baffle cov", round(res["baffle_holes_L_min"]["cov"], 3))
    print(" ports", res["ports"], "\n pressure", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in res["pressure_Pa"].items()})
    print(" shear", {k: (round(v["max"], 3), round(v["frac_area_above_0p118"], 4), round(v["area_mm2"])) for k, v in res["bed_shear_Pa"].items()})
    if "fume_tracers_plate_0p5_3mm" in res:
        print(" fume", res["fume_tracers_plate_0p5_3mm"])


# ------------------------------------------------------------------------------------------------ mesh study
def gci(f1, f2, f3, r21, r32):
    """Celik et al. (2008): f1 fine, f2 medium, f3 coarse. Monotone: observed order p, extrapolated value, the fine
    grid's GCI. Oscillatory (or divergent): no GCI, the three values' spread instead."""
    e21, e32 = f2 - f1, f3 - f2
    out = dict(fine=f1, medium=f2, coarse=f3)
    if e21 == 0 or e32 == 0:
        return dict(out, kind="converged")
    R = e21 / e32
    if R < 0:
        return dict(out, kind="oscillatory", spread=max(f1, f2, f3) - min(f1, f2, f3))
    if R >= 1:
        return dict(out, kind="divergent", spread=max(f1, f2, f3) - min(f1, f2, f3))
    s = math.copysign(1.0, e32 / e21)
    p = abs(math.log(abs(e32 / e21))) / math.log(r21)
    ok = False
    for _ in range(200):
        try:
            p_new = abs(math.log(abs(e32 / e21)) + math.log((r21 ** p - s) / (r32 ** p - s))) / math.log(r21)
        except (OverflowError, ValueError, ZeroDivisionError):
            break
        if p_new > 20:
            break
        if abs(p_new - p) < 1e-8:
            ok, p = True, p_new
            break
        p = p_new
    if not ok:
        return dict(out, kind="monotone, no order found", spread=max(f1, f2, f3) - min(f1, f2, f3))
    ext = (r21 ** p * f1 - f2) / (r21 ** p - 1)
    ea = abs((f1 - f2) / f1) if f1 else float("nan")
    return dict(out, kind="monotone", p=p, extrapolated=ext, ea21=ea, gci_fine=1.25 * ea / (r21 ** p - 1),
                gci_fine_abs=abs(1.25 * (f1 - f2) / (r21 ** p - 1)))


STUDY = {
    "near_nozzle mean 3 mm (m/s)": lambda r: r["horizontal_speed_m_s"]["near_nozzle"]["z3"]["mean"],
    "middle mean 3 mm (m/s)": lambda r: r["horizontal_speed_m_s"]["middle"]["z3"]["mean"],
    "near_collector mean 3 mm (m/s)": lambda r: r["horizontal_speed_m_s"]["near_collector"]["z3"]["mean"],
    "plate mean 3 mm (m/s)": lambda r: r["horizontal_speed_m_s"]["plate"]["z3"]["mean"],
    "blanks share >= 2.5 m/s, 3 mm": lambda r: r["horizontal_speed_m_s"]["blanks_all"]["z3"]["share_ge_2p5"],
    "plate share >= 2.5 m/s, 3 mm": lambda r: r["horizontal_speed_m_s"]["plate"]["z3"]["share_ge_2p5"],
    "slot exit CoV (0.25 mm)": lambda r: r["slot_exit"]["raw_0p25mm"]["cov"],
    "slot exit CoV (4 mm average)": lambda r: r["slot_exit"]["avg_4mm"]["cov"],
    "distributor hole flow CoV": lambda r: r["distributor_holes_L_min"]["cov"],
    "baffle hole flow CoV": lambda r: r["baffle_holes_L_min"]["cov"],
    "max bed shear, blanks (Pa)": lambda r: r["bed_shear_Pa"]["blanks_all"]["max"],
    "max bed shear, plate (Pa)": lambda r: r["bed_shear_Pa"]["plate"]["max"],
    "feed to box (Pa)": lambda r: r["pressure_Pa"]["feed_to_box"],
    "box to ports (Pa)": lambda r: r["pressure_Pa"]["box_to_ports"],
    "left port share": lambda r: r["ports"]["left_share"],
    "fume caught": lambda r: r["fume_tracers_plate_0p5_3mm"]["caught"],
}


def cmd_study(a):
    d = load()
    cs = [d["cases"][n] for n in a.names]           # coarse, medium, fine
    h = [c["h_factor"] for c in cs]
    r32, r21 = h[0] / h[1], h[1] / h[2]
    rows = {}
    for k, fn in STUDY.items():
        try:
            f3, f2, f1 = (float(fn(c)) for c in cs)
        except (KeyError, TypeError):
            continue
        rows[k] = gci(f1, f2, f3, r21, r32)
    d[a.key] = dict(cases=a.names, cells=[c["cells"] for c in cs], h_factor=h, r21=r21, r32=r32,
                           iterations=[c["iterations"] for c in cs],
                           averaged_from=[c["averaged_from_iteration"] for c in cs], metrics=rows)
    save(d)
    for k, v in rows.items():
        extra = (f"p {v['p']:.2f} ext {v['extrapolated']:.4g} GCI {100 * v['gci_fine']:.1f}%" if v["kind"] == "monotone"
                 else v["kind"])
        print(f"{k:36s} {v['coarse']:.4g} {v['medium']:.4g} {v['fine']:.4g}  {extra}")


# ------------------------------------------------------------------------------------------------ figures
def cmd_figures(a):
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.patches import Rectangle
    # sequential: the dataviz reference's single blue ramp, light (slow) to dark (fast); categorical slots in order
    seq = LinearSegmentedColormap.from_list("blue", ["#f3f8fe", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd",
                                                     "#1757ac", "#0e3d7e"])
    cat = [PO.C1, PO.C2, PO.C3, PO.C4]
    d = load()
    lab = {k: v for k, v in (s.split("=", 1) if "=" in s else (s, s) for s in a.labels)} if a.labels else {}
    if a.map:
        ims = [np.load(PO.SCR / f"{n}_map.npz") for n in a.map]
        fig, axs = plt.subplots(1, len(ims), figsize=(3.7 * len(ims) + 1.0, 3.6), sharey=True, squeeze=False)
        g = None
        for ax, n, im in zip(axs[0], a.map, ims):
            x, y, s = im["arr_0"], im["arr_1"], im["arr_2"]
            pc = ax.pcolormesh(x, y, s.T, cmap=seq, vmin=0.0, vmax=a.vmax, shading="nearest", rasterized=True)
            ax.contour(x, y, s.T, levels=[U_OK], colors=PO.C2, linewidths=0.9)
            r = d["cases"][n]
            g = json.loads((pathlib.Path(r["case"]) / "case_meta.json").read_text())["geom"]
            (cx, cy), (pw, pd) = g["plate_c"], g["plate_rect"]
            ax.add_patch(Rectangle((cx - pw / 2, cy - pd / 2), pw, pd, fill=False, ec=PO.INK2, lw=0.8, ls="--"))
            for b in g["blanks"]:
                ax.add_patch(Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fill=False, ec=PO.INK, lw=1.0))
            hs = r["horizontal_speed_m_s"]
            ax.set_title(f"{lab.get(n, n)}\nblanks {hs['blanks_all']['z3']['share_ge_2p5']:.0%} at 2.5 m/s or more\n"
                         f"plate mean {hs['plate']['z3']['mean']:.2f} m/s", fontsize=8.5)
            ax.set_aspect("equal")
            ax.set_xlabel("x (mm)")
        axs[0][0].set_ylabel("y (mm), flow +y")
        cb = fig.colorbar(pc, ax=axs[0].tolist(), shrink=0.85, pad=0.02)
        cb.set_label("horizontal speed 3 mm up (m/s); orange line: 2.5 m/s")
        cb.ax.axhline(U_OK, color=PO.C2, lw=1.5)
        fig.savefig(OUT / "ft1t3_speed_3mm.png", dpi=150, bbox_inches="tight")
        plt.close(fig)
    if a.profile:
        fig, ax = plt.subplots(figsize=(7.2, 3.0))
        for n, col in zip(a.profile, cat):
            pr = np.load(PO.SCR / f"{n}_slot.npz")
            cv = d["cases"][n]["slot_exit"]["raw_0p25mm"]["cov"]
            ax.plot(pr["x"], pr["q"], color=col, lw=0.9, label=f"{lab.get(n, n)} (CoV {cv:.0%})")
        r = d["cases"][a.profile[0]]
        g = json.loads((pathlib.Path(r["case"]) / "case_meta.json").read_text())["geom"]
        um = g["lpm"] / 60000.0 / (g["slot"]["w"] * g["slot"]["h"] * 1e-6)
        ax.axhline(um, color=PO.INK2, lw=0.8, ls="--")
        ax.text(g["slot"]["x"][1], um, f" uniform {um:.2f} m/s", va="center", fontsize=8, color=PO.INK2)
        ax.set_xlabel("x along the slot (mm)")
        ax.set_ylabel("flow speed 0.5 mm inside the exit,\naveraged over the 4 mm height (m/s)")
        ax.set_xlim(g["slot"]["x"][0], g["slot"]["x"][1] + 18)
        ax.legend(loc="upper left", fontsize=7.5, ncol=2)
        fig.savefig(OUT / "ft1t3_slot_exit.png", dpi=150, bbox_inches="tight")
        plt.close(fig)
    if a.study:
        rs = [d["cases"][n] for n in a.study]
        cells = np.array([r["cells"] for r in rs]) / 1e6
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 2.9))
        for k, col, nm in zip(BLANKS + ("plate",), cat,
                              ("near-nozzle blank", "middle blank", "near-collector blank", "plate")):
            v = [r["horizontal_speed_m_s"][k]["z3"]["mean"] for r in rs]
            a1.plot(cells, v, "o-", color=col, lw=1.2, ms=4, label=nm)
            if k in PR339:
                a1.plot([cells[-1] + 0.12], [PR339[k]["mean"]], marker="D", color=col, ms=4, mfc="none")
        a1.axhline(U_OK, color=PO.INK2, lw=0.8, ls="--")
        a1.set_xticks(cells, [f"{c:.2f}" for c in cells])
        a1.set_xlabel("cells (millions)")
        a1.set_ylabel("mean horizontal speed 3 mm up (m/s)")
        a1.set_title("speeds (open diamonds: PR 339, uniform slot)")
        a1.legend(fontsize=7)
        for (k, nm), col in zip((("slot exit CoV (0.25 mm)", "slot exit CoV"),
                                  ("slot exit CoV (4 mm average)", "slot exit CoV, 4 mm average"),
                                  ("distributor hole flow CoV", "distributor hole flows CoV"),
                                  ("blanks share >= 2.5 m/s, 3 mm", "blanks' share >= 2.5 m/s")), cat):
            v = [STUDY[k](r) for r in rs]
            a2.plot(cells, v, "o-", color=col, lw=1.2, ms=4, label=nm)
        a2.set_xticks(cells, [f"{c:.2f}" for c in cells])
        a2.set_xlabel("cells (millions)")
        a2.set_ylim(0, 1.0)
        a2.set_title("evenness")
        a2.legend(fontsize=7)
        fig.tight_layout()
        fig.savefig(OUT / "ft1t3_mesh_study.png", dpi=150, bbox_inches="tight")
        plt.close(fig)


def cmd_tables(a):
    """Markdown tables for ft1t3.md: the cases against PR 339, the gas path, the mesh study."""
    d = load()
    names = a.names
    rs = [d["cases"][n] for n in names]
    lab = dict(s.split("=", 1) for s in a.labels) if a.labels else {}
    head = "| 3 mm above the bed | PR 339, uniform slot | " + " | ".join(lab.get(n, n) for n in names) + " |"
    print(head)
    print("|---" * (2 + len(names)) + "|")

    def sp(r, k):
        v = r["horizontal_speed_m_s"][k]["z3"]
        return f"{v['mean']:.2f} ({v['min']:.2f}–{v['max']:.2f}), {100 * v['share_ge_2p5']:.0f} %"

    def p339(k):
        v = PR339[k]
        return f"{v['mean']:.2f} ({v['min']:.2f}–{v['max']:.2f}), {100 * v['share_ge_2p5']:.0f} %"

    for k, nm in (("plate", "the plate: mean (min–max), share ≥ 2.5 m/s"), ("near_nozzle", "the blank nearest the nozzle"),
                  ("middle", "the middle blank"), ("near_collector", "the blank nearest the collector")):
        print(f"| {nm} | {p339(k)} | " + " | ".join(sp(r, k) for r in rs) + " |")
    print("| all three blanks: share ≥ 2.5 m/s | ≥ 99 % each | " + " | ".join(
        f"{100 * r['horizontal_speed_m_s']['blanks_all']['z3']['share_ge_2p5']:.0f} %" for r in rs) + " |")
    print(f"| bed shear, max over the blanks / the plate | {PR339['shear_max_blanks_Pa']:.3f} / {PR339['shear_max_plate_Pa']:.3f} Pa | "
          + " | ".join(f"{r['bed_shear_Pa']['blanks_all']['max']:.3f} / {r['bed_shear_Pa']['plate']['max']:.3f} Pa" for r in rs) + " |")
    print("| plate area over the band's 0.118 Pa top | 0.3 % | " + " | ".join(
        f"{100 * r['bed_shear_Pa']['plate']['frac_area_above_0p118']:.1f} %" for r in rs) + " |")
    print("| fume caught / escaped / stalled | 97 % / 0.3 % / – | " + " | ".join(
        (f"{100 * r['fume_tracers_plate_0p5_3mm']['caught']:.0f} % / {100 * r['fume_tracers_plate_0p5_3mm']['escaped']:.1f} % / "
         f"{100 * r['fume_tracers_plate_0p5_3mm']['stalled']:.0f} %") if "fume_tracers_plate_0p5_3mm" in r else "–" for r in rs) + " |")
    print()
    print("| the gas path | " + " | ".join(lab.get(n, n) for n in names) + " |")
    print("|---" * (1 + len(names)) + "|")
    rows = [
        ("slot exit along x, 0.25 mm: min–max (m/s), CoV",
         lambda r: f"{r['slot_exit']['raw_0p25mm']['min']:.1f}–{r['slot_exit']['raw_0p25mm']['max']:.1f}, {100 * r['slot_exit']['raw_0p25mm']['cov']:.0f} %"),
        ("the same in a 4 mm average: min–max, CoV",
         lambda r: f"{r['slot_exit']['avg_4mm']['min']:.1f}–{r['slot_exit']['avg_4mm']['max']:.1f}, {100 * r['slot_exit']['avg_4mm']['cov']:.0f} %"),
        ("distributor holes: flow min–max (L/min), CoV",
         lambda r: f"{r['distributor_holes_L_min']['min']:.2f}–{r['distributor_holes_L_min']['max']:.2f}, {100 * r['distributor_holes_L_min']['cov']:.0f} %"),
        ("baffle holes: flow min–max (L/min), CoV",
         lambda r: f"{r['baffle_holes_L_min']['min']:.2f}–{r['baffle_holes_L_min']['max']:.2f}, {100 * r['baffle_holes_L_min']['cov']:.0f} %"),
        ("ports: left / right (L/min)", lambda r: f"{r['ports']['left_L_min']:.1f} / {r['ports']['right_L_min']:.1f}"),
        ("feed bore at the boss (static / total, Pa)",
         lambda r: f"{r['pressure_Pa']['inlet_static']:.0f} / {r['pressure_Pa']['inlet_total']:.0f}"),
        ("plenum (Pa, 5 probes)", lambda r: f"{r['pressure_Pa']['plenum_min']:.0f}–{r['pressure_Pa']['plenum_max']:.0f}"),
        ("box, over the ports (Pa)", lambda r: f"{r['pressure_Pa']['box']:.0f}"),
        ("rear manifold, center / ends (Pa)", lambda r: f"{r['pressure_Pa']['manifold_x0']:.0f} / {r['pressure_Pa']['manifold_ends']:.0f}"),
        ("feed bore (static) to the box (Pa)", lambda r: f"{r['pressure_Pa']['feed_to_box']:.0f}"),
        ("the screen strip (MK-27e): drop across it, total (flow-weighted) / static (Pa)",
         lambda r: f"{r['strip']['dp_total_Pa']:.0f} / {r['strip']['dp_Pa']:.0f}" if "dp_total_Pa" in r.get("strip", {}) else "–"),
    ]
    for nm, fn in rows:
        print(f"| {nm} | " + " | ".join(fn(r) for r in rs) + " |")
    if "mesh_study" in d and a.study:
        ms = d["mesh_study"]
        print()
        print(f"| mesh ({', '.join(f'{c / 1e6:.2f}M' for c in ms['cells'])} cells) | coarse | medium | fine | "
              "observed order p | extrapolated | GCI (fine) |")
        print("|---|---|---|---|---|---|---|")
        for k, v in ms["metrics"].items():
            if v["kind"] == "monotone":
                tail = f"{v['p']:.2f} | {v['extrapolated']:.3g} | {100 * v['gci_fine']:.1f} %"
            else:
                tail = f"{v['kind']} | – | –"
            print(f"| {k} | {v['coarse']:.3g} | {v['medium']:.3g} | {v['fine']:.3g} | {tail} |")


def cmd_stripfit(a):
    """MK-27e on a meshed case, before the solve: topoSet's boxToCell takes the cells whose centers lie in the strip,
    so the porous zone is a whole number of cells deep, not the strip's 3 mm. Scale fvOptions' d and f by the strip's
    depth over the zone's (from the cells' volumes), so the zone gives the screens' pressure drop on every mesh."""
    path = pathlib.Path(a.case)
    mp = path / "case_meta.json"
    meta = json.loads(mp.read_text())
    st, zb, sm = meta["geom"]["gas"]["noz"]["strip"], meta["geom"]["zb"], meta["strip"]
    r = PO.pv.OpenFOAMReader(str(path / "case.foam"))           # this VTK keeps polyhedra whole
    r.set_active_time_value(r.time_values[0])
    m = r.read()["internalMesh"]
    c = np.asarray(m.cell_centers().points) * 1000.0
    v = np.asarray(m.compute_cell_sizes(length=False, area=False)["Volume"]) * 1e9
    (x0, x1), (y0, y1), (z0, z1) = st["x"], st["y"], st["z"]
    sel = ((c[:, 0] >= x0 - 0.5) & (c[:, 0] <= x1 + 0.5) & (c[:, 1] >= y0) & (c[:, 1] <= y1)
           & (c[:, 2] >= zb + z0 - 0.5) & (c[:, 2] <= zb + z1 + 0.5))
    vol = float(v[sel].sum())
    depth = vol / ((x1 - x0) * (z1 - z0))
    s = (y1 - y0) / depth
    d_, f_ = sm["d"] * s, sm["f"] * s
    fp = path / "constant" / "fvOptions"
    txt = re.sub(r"(\n\s*d\s+)\([^)]*\);", lambda mm: f"{mm.group(1)}({d_:.6g} {d_:.6g} {d_:.6g});", fp.read_text(), count=1)
    txt = re.sub(r"(\n\s*f\s+)\([^)]*\);", lambda mm: f"{mm.group(1)}({f_:.6g} {f_:.6g} {f_:.6g});", txt, count=1)
    fp.write_text(txt)
    sm.update(mesh_zone_cells=int(sel.sum()), mesh_zone_volume_mm3=vol, mesh_zone_depth_mm=depth, mesh_scale=s,
              d_mesh=d_, f_mesh=f_)
    mp.write_text(json.dumps(meta, indent=1))
    print(f"{path.name}: zone {int(sel.sum())} cells, {vol:.0f} mm3, {depth:.2f} mm deep (strip {y1 - y0:g}): "
          f"d, f x {s:.3f} -> {d_:.4g}, {f_:.4g}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sf = sub.add_parser("stripfit")
    sf.add_argument("case")
    m = sub.add_parser("metrics")
    m.add_argument("case")
    m.add_argument("--name", required=True)
    m.add_argument("--no-tracers", action="store_true")
    s = sub.add_parser("study")
    s.add_argument("--names", nargs=3, required=True, help="coarse medium fine")
    s.add_argument("--key", default="mesh_study", help="where in ft1t3.json: mesh_study (as drawn) or mesh_study_fix2")
    f = sub.add_parser("figures")
    f.add_argument("--map", nargs="*")
    f.add_argument("--profile", nargs="*")
    f.add_argument("--study", nargs="*")
    f.add_argument("--labels", nargs="*", help="name=label")
    f.add_argument("--vmax", type=float, default=4.0)
    t = sub.add_parser("tables")
    t.add_argument("--names", nargs="+", required=True)
    t.add_argument("--labels", nargs="*", help="name=label")
    t.add_argument("--study", action="store_true")
    a = ap.parse_args()
    {"metrics": cmd_metrics, "study": cmd_study, "figures": cmd_figures, "tables": cmd_tables,
     "stripfit": cmd_stripfit}[a.cmd](a)


if __name__ == "__main__":
    main()
