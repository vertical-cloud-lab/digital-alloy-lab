"""Where a heap push with a gap left the powder (issue #347): the layer behind the cord, from a heap_push.py run's final
positions. Mass per mm² in x-y cells, its profile along the travel and across the plate, what went past the cord's
ends, and how two powders laid side by side (split at y = 0 by where each parcel landed) share the layer.

    /tmp/venv/bin/python layer_map.py H5_gap
    /tmp/venv/bin/python layer_map.py H7_rig_gap 17.6     # also the line's surges (17.6 mm apart) in the layer

At coarse grain 11 the parcels are 0.29-0.57 mm, so a 0.3 mm gap lays a layer about one parcel thick: this is where the
heap's mass goes along the travel and across the plate, not the real layer's packing (that is the strip's, §2.3).
Writes ../out/dem/<name>_layer.json and ../out/dem_layer_<name>.png.
"""
import json
import os
import sys

import numpy as np

import heap_push as hp
import doser_dem as dd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "out"))


def main(name, lam=None):
    wd = os.path.join(hp.WORK, name)
    meta = json.load(open(os.path.join(wd, "meta.json")))
    I = hp.initial(wd)
    D = dd.read_dump(os.path.join(wd, "final.txt"))
    ids = D["id"].astype(int)
    k = np.searchsorted(I["id"], ids)
    x0, y0 = I["x"][k], I["y"][k]
    m = hp.MG_PER_MM3 * 4 / 3 * np.pi * I["r"][k] ** 3
    x, y = D["x"] * 1e3, D["y"] * 1e3
    x_line = float(np.average(I["x"], weights=I["r"] ** 3))       # the line's center as laid
    xr = x - x_line                                                # travel from the line
    half = hp.CORD_L / 2
    tot = float(m.sum())
    out = dict(name=name, gap_mm=meta["gap"], mass_mg=tot, lost_mg=float(hp.MG_PER_MM3 * 4 / 3 * np.pi
                                                                        * (I["r"] ** 3).sum() - tot),
               past_cord_ends_mg=float(m[np.abs(y) > half].sum()), beyond_line_ends_mg=float(m[np.abs(y) > 26].sum()))
    # along the travel: mg per mm of travel over the blanks' width (|y| <= 22.5)
    over = np.abs(y) <= 22.5
    xe = np.arange(0, 125, 5.0)
    mx, _ = np.histogram(xr[over], bins=xe, weights=m[over])
    out["x_edges_mm"] = xe.tolist()
    out["mg_per_mm2_along_x"] = (mx / (5.0 * 45.0)).tolist()
    # across the plate where the heap still fed it (the first 50 mm of travel)
    feed = (xr > 2) & (xr < 50)
    ye = np.arange(-30, 31, 2.0)
    my, _ = np.histogram(y[feed], bins=ye, weights=m[feed])
    out["y_edges_mm"] = ye.tolist()
    out["mg_per_mm2_across_y"] = (my / (2.0 * 48.0)).tolist()
    core = np.abs(0.5 * (ye[1:] + ye[:-1])) <= 22.5
    out["cv_across_y_2mm_over_blanks"] = float(np.std(my[core]) / np.mean(my[core]))
    # 5 x 5 mm cells over the blanks while the heap fed them
    cx, cy = np.arange(5, 51, 5.0), np.arange(-22.5, 22.6, 5.0)
    H, _, _ = np.histogram2d(xr[over & feed], y[over & feed], bins=[cx, cy], weights=m[over & feed])
    H = H / 25.0
    out["cells_5mm_mg_per_mm2"] = H.tolist()
    out["cv_cells_5mm"] = float(H.std() / H.mean())
    # counting noise of a 5 mm cell: the parcels in it
    n_cell, _, _ = np.histogram2d(xr[over & feed], y[over & feed], bins=[cx, cy])
    out["parcels_per_cell_mean"] = float(n_cell.mean())
    w = m ** 2
    neff = m[over & feed].sum() ** 2 / w[over & feed].sum() / n_cell.size
    out["cv_counting_noise_cells"] = float(1 / np.sqrt(neff))
    # two powders split at y = 0 by where each parcel landed: the other side's share 1, 2 and 4 mm from the split
    def share(d):
        r = []
        for s in (1, -1):
            sel = feed & (np.abs(y - s * d) < 0.5)
            r.append(m[sel & (np.sign(y0) != s)].sum() / max(m[sel].sum(), 1e-12))
        return float(np.mean(r))
    out["other_at_1_2_4mm_in_layer"] = [share(d) for d in (1.0, 2.0, 4.0)]
    # how far each parcel moved sideways from where it landed, in the layer over the blanks
    dy = y - y0
    sel = feed & (np.abs(y0) < 20)
    out["sd_dy_layer_mm"] = float(np.sqrt(np.average((dy[sel] - np.average(dy[sel], weights=m[sel])) ** 2,
                                                     weights=m[sel])))
    if lam:
        # the line's surges in the layer: amplitude at the surge spacing over whole periods within |y| <= 20, by travel
        # window, against the same estimator on the window's parcels placed at random (the counting noise)
        W = lam * np.floor(20.0 / lam)
        def amp(yy, mm):
            sel = np.abs(yy) <= W
            kk = 2 * np.pi / lam
            return float(2 * np.hypot(np.sum(mm[sel] * np.cos(kk * yy[sel])), np.sum(mm[sel] * np.sin(kk * yy[sel])))
                         / mm[sel].sum())
        rng = np.random.default_rng(0)
        out["surge_lambda_mm"] = lam
        out["surge_amp_line_as_laid"] = amp(I["y"], hp.MG_PER_MM3 * 4 / 3 * np.pi * I["r"] ** 3)
        rows = []
        for lo, hi in [(0, 10), (10, 20), (20, 35), (35, 50)]:
            sel = (xr > lo) & (xr < hi)
            ms = m[sel][np.abs(y[sel]) <= W]
            noise = float(np.median([amp(rng.uniform(-W, W, ms.size), ms) for _ in range(200)]))
            rows.append(dict(travel_mm=[lo, hi], amp=amp(y[sel], m[sel]), noise=noise))
        out["surge_amp_in_layer"] = rows
    json.dump(out, open(os.path.join(OUT, "dem", f"{name}_layer.json"), "w"), indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2), gridspec_kw=dict(width_ratios=[1.6, 1, 1]))
    a = ax[0]
    sc = a.scatter(xr, y, s=1.2, c=np.where(y0 < 0, "#2b6cd2", "#e07b39"), lw=0)
    a.axhline(half, color="0.4", lw=0.8, ls="--"); a.axhline(-half, color="0.4", lw=0.8, ls="--")
    for b in (-22.5, -9.5, -6.5, 6.5, 9.5, 22.5):
        a.axhline(b, color="0.75", lw=0.6)
    a.set_xlabel("travel from the line (mm)"); a.set_ylabel("y (mm)")
    a.set_title(f"{name}: where the heap went (gap {meta['gap']} mm); blue/orange = landed at y < 0 / > 0", fontsize=9)
    a.set_xlim(-5, 120); a.set_ylim(-34, 34)
    a = ax[1]
    a.step(xe[:-1], out["mg_per_mm2_along_x"], where="post", color="#2b6cd2")
    a.set_xlabel("travel from the line (mm)"); a.set_ylabel("mg/mm² over |y| ≤ 22.5")
    a.set_title("along the travel, 5 mm bins", fontsize=9)
    a = ax[2]
    a.step(ye[:-1], out["mg_per_mm2_across_y"], where="post", color="#2b6cd2")
    a.axvspan(-22.5, 22.5, color="0.92", zorder=0)
    a.set_xlabel("y (mm)"); a.set_ylabel("mg/mm², first 50 mm of travel")
    a.set_title(f"across the plate, 2 mm bins (CV {out['cv_across_y_2mm_over_blanks']:.0%} over the blanks)",
                fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, f"dem_layer_{name}.png"), dpi=130)
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in out.items() if not isinstance(v, list)})
    print("along x", np.round(out["mg_per_mm2_along_x"], 3).tolist())
    print("across y", np.round(out["mg_per_mm2_across_y"], 3).tolist())
    print("split", np.round(out["other_at_1_2_4mm_in_layer"], 3).tolist())
    if lam:
        print("surges: line", round(out["surge_amp_line_as_laid"], 3), "layer",
              [(r["travel_mm"], round(r["amp"], 3), round(r["noise"], 3)) for r in out["surge_amp_in_layer"]])


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else None)
