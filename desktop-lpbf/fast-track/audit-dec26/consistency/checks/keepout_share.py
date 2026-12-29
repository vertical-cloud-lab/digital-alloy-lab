"""C-22, my own recount: share of each committed program's lit length nearer than 30 mm to the lens axis.

    python -I keepout_share.py <PR 294's process/out/> <out.json>

Each lit vector is cut into 0.01 mm steps and each step's midpoint is tested against the circle (no closed-form
clipping, so it shares no code or formula with the helper's recount in reviews/recheck-at-source.csv).
The lens axis is at (0, -30) mm in the program's frame (control/ftctl/config.py y_offset_mm = -30.0).
"""
import json, sys
import numpy as np

AX = np.array([0.0, -30.0]); R = 30.0; STEP = 0.01
out = {}
for name in ("rung1_bare_plate", "rung2_single_tracks", "build_first_coupons_15mm", "build_t3_three_bars_11mm"):
    z = np.load(sys.argv[1] + "/" + name + ".npz", allow_pickle=False)
    xy = np.cumsum(z["seg_delta_um"].astype(np.int64), axis=0) / 1000.0
    p0, p1 = xy[:, :2], xy[:, 2:]
    L = np.hypot(*(p1 - p0).T)
    inside = np.zeros(len(L)); whole = 0.0; nearest = 1e9
    # work in chunks to bound memory
    for i0 in range(0, len(L), 20000):
        a, b, l = p0[i0:i0 + 20000], p1[i0:i0 + 20000], L[i0:i0 + 20000]
        n = np.maximum(np.ceil(l / STEP).astype(int), 1)
        for j in range(len(l)):
            if l[j] == 0:
                continue
            t = (np.arange(n[j]) + 0.5) / n[j]
            pts = a[j] + (b[j] - a[j]) * t[:, None]
            d = np.hypot(pts[:, 0] - AX[0], pts[:, 1] - AX[1])
            k = int((d < R).sum())
            inside[i0 + j] = l[j] * k / n[j]
            nearest = min(nearest, float(d.min()))
            if k:
                whole += l[j]
    out[name] = dict(vectors=int(len(L)), lit_mm=round(float(L.sum()), 1), inside_30_mm_pct=round(100 * inside.sum() / L.sum(), 1),
                     in_vectors_that_cross_pct=round(100 * whole / L.sum(), 1), nearest_mm=round(nearest, 2))
    print(name, out[name], flush=True)
json.dump(out, open(sys.argv[2], "w"), indent=1)
