"""What the back-reflection rule's exemption for contours lets through (finding F15).

control/ftctl/backref.py turns hatch vectors toward the lens axis and refuses hatch that still runs outward, but
exempts contours (kind 1): "a closed loop must point outward somewhere". The design's own return study
(desktop-lpbf/analysis/optics/back-reflection/out/pool_direction.json, 499a3a4) tabulates the worst return into the
fiber's core at 400 W against the angle between the scan direction and straight outward from the lens axis, by
radius band. This script reads that table (the design's numbers, not mine), walks every contour vector of the
committed T3 build in 1 mm pieces, and scales the table to the contour's power, to see how the exempt contours
compare with the turned hatch. The table is a worst case over pool shapes, so these are bounds, not predictions.
"""
import json
import pathlib

import numpy as np

import inward_seam as S

HERE = pathlib.Path(__file__).resolve()
BUILD = HERE.parents[2] / "process" / "out" / "build_t3_three_bars_11mm.npz"
STUDY = HERE.parents[3] / "analysis" / "optics" / "back-reflection" / "out" / "pool_direction.json"
P_CONT, V_CONT = 150.0, 800.0
P_HATCH, V_HATCH = 255.0, 1250.0

tab = json.loads(STUDY.read_text())
bands = np.array(tab["bands_mm"], float)
ang = np.array(tab["angle_from_outward_deg"], float)
worst = np.array(tab["worst_W"], float)                 # [band, angle], W into the core at 400 W


def lookup(r, a):
    """Worst core watts at 400 W for radius r (mm) and angle a (deg from outward); nearest band, linear in angle."""
    out = np.full(len(r), np.nan)
    for i, (lo, hi) in enumerate(bands):
        m = (r >= lo) & (r < hi)
        out[m] = np.interp(a[m], ang, worst[i])
    out[r >= bands[-1, 1]] = np.interp(a[r >= bands[-1, 1]], ang, worst[-1])
    return out                                             # NaN inside the keep-out (r < 16)


def pieces(segs, step=1.0):
    """Cut vectors into pieces of about `step` mm: midpoints, unit directions, lengths."""
    mids, dirs, lens = [], [], []
    for s in segs:
        p0, p1 = s[:2], s[2:]
        L = float(np.hypot(*(p1 - p0)))
        if L == 0:
            continue
        n = max(1, int(np.ceil(L / step)))
        t = (np.arange(n) + 0.5) / n
        mids.append(p0 + t[:, None] * (p1 - p0))
        dirs.append(np.repeat(((p1 - p0) / L)[None], n, 0))
        lens.append(np.full(n, L / n))
    return np.vstack(mids), np.vstack(dirs), np.concatenate(lens)


def angle_from_outward(mid, d):
    rad = mid - S.AXIS
    r = np.hypot(rad[:, 0], rad[:, 1])
    c = np.clip((rad * d).sum(1) / r, -1, 1)
    return r, np.degrees(np.arccos(c))


segs, kind, part, ptr, meta = S.load(BUILD)
n_layers = len(ptr) - 1
res = dict(contour=dict(max_W=0.0, s_over={}), hatch_turned=dict(max_W=0.0))
thr = (1.0, 2.6, 4.1)
t_over = {t: 0.0 for t in thr}
t_cont = 0.0
worst_layer = None
hist = np.zeros(7)                                         # seconds by angle class 0-15, 15-30, ... 75-90, >90
for i in range(0, n_layers):
    a, b = int(ptr[i]), int(ptr[i + 1])
    s, k = segs[a:b], kind[a:b]
    c = s[k == 1]
    if len(c):
        mid, d, L = pieces(c)
        r, ang_c = angle_from_outward(mid, d)
        w = lookup(r, ang_c) * P_CONT / 400.0
        dt = L / V_CONT
        t_cont += dt.sum()
        for t in thr:
            t_over[t] += float(dt[w > t].sum())
        idx = np.minimum((ang_c // 15).astype(int), 6)
        np.add.at(hist, idx, dt)
        if np.nanmax(w) > res["contour"]["max_W"]:
            res["contour"]["max_W"] = float(np.nanmax(w))
            j = int(np.nanargmax(w))
            worst_layer = dict(layer=i, at_mm=mid[j].round(2).tolist(), r_mm=round(float(r[j]), 1),
                               angle_deg=round(float(ang_c[j]), 1))
    if i % 10 == 0:                                        # the turned hatch, every tenth layer (it is uniform)
        t_, kt, src, feet, fsrc = S.turn(s, k)
        h = t_[kt == 0]
        mid, d, L = pieces(h, step=2.0)
        r, ang_h = angle_from_outward(mid, d)
        w = lookup(r, ang_h) * P_HATCH / 400.0
        res["hatch_turned"]["max_W"] = max(res["hatch_turned"]["max_W"], float(np.nanmax(w)))
        res["hatch_turned"]["min_angle_deg"] = min(res["hatch_turned"].get("min_angle_deg", 180.0), float(ang_h.min()))
res["contour"]["worst_at"] = worst_layer
res["contour"]["seconds_a_layer"] = t_cont / n_layers
res["contour"]["seconds_a_layer_over_W"] = {f"{t:g}": v / n_layers for t, v in t_over.items()}
res["contour"]["seconds_a_layer_by_angle_from_outward"] = {f"{15*j}-{15*j+15}" if j < 6 else "over 90": float(hist[j] / n_layers)
                                                           for j in range(7)}
res["scaled_table_W_at_contour_power"] = {f"{int(lo)}-{int(hi)} mm": [round(float(x) * P_CONT / 400.0, 2) for x in worst[i][:7]]
                                          for i, (lo, hi) in enumerate(bands)}
res["angles_deg"] = ang[:7].tolist()
res["hatch_floor_W_at_hatch_power"] = {f"{int(lo)}-{int(hi)} mm": round(float(worst[i][-1]) * P_HATCH / 400.0, 2)
                                       for i, (lo, hi) in enumerate(bands)}
HERE.with_name("out").joinpath("contour_return.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
