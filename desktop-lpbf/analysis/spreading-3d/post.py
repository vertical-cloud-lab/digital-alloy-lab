"""Per-layer numbers from s3d.py's outputs (CPU; numpy and scipy). Issue 502.

    python post.py CASE_DIR [CASE_DIR ...]      # writes CASE_DIR/post.json and prints a one-line summary each
    python post.py --table out/cases.json DIR...  # also collects every case's summary into one JSON

For each layer k (the snapshot layer_<k>.npz taken after the stroke, before the plate steps down), on the measured
zone of the plate (1 mm in from each end, 15 % of the plate on plates under 6.7 mm):
  - solid_um: solid laid in layer k, per area (the bed's solid after layer k minus after layer k-1);
  - packing_top: solid fraction of the nominal layer, the slab between the land (z = 0, the tool's edge) and one
    layer below it (bumps' caps taken out on layer 0); packing_bed: the whole bed from the plate up to z = 0;
  - coverage: share of the plate area that fresh powder (dose k) covers, seen from above; holes_D50: share of the area
    farther than D50/2 from any fresh powder (holes wider than D50), as #346's post did;
  - Sa_um: arithmetic mean roughness of the bed's top surface (all powder);
  - D10/D50/D90 (volume) of the fresh powder laid in the zone against the dose's; fines (< 25 um) and coarse (> 53 um)
    volume shares; the same for the first and last third of the plate (segregation along the stroke);
  - dose: share of dose k's solid that ended on the plate; overflow and gap counts from layers.tsv;
  - tool force: mean and 99th-percentile Fx and Fz while the tool's edge is over the measured zone (force.tsv);
  - thrown: the most particles above 3 mm at once during the stroke (layers.tsv).
"""
import argparse
import json
import math
import os
import sys

import numpy as np

PX = 2.5e-6
D50 = 37e-6


def cap_volume(r, zc, zlo, zhi):
    def below(h):
        h = np.clip(h, -r, r)
        return np.pi * (r + h) ** 2 * (3 * r - (r + h)) / 3.0
    return below(zhi - zc) - below(zlo - zc)


def mass_dx(d, q=(0.1, 0.5, 0.9)):
    if len(d) == 0:
        return [float("nan")] * len(q)
    v = d ** 3
    o = np.argsort(d)
    c = np.cumsum(v[o]) / np.sum(v)
    return [float(np.interp(qq, c, d[o])) for qq in q]


def height_map(x, y, z, r, x0, x1, W, px=PX):
    """Top surface over [x0, x1] x [0, W] on a px grid: -inf where no sphere covers the pixel."""
    nx, ny = int(round((x1 - x0) / px)), int(round(W / px))
    hm = np.full((ny, nx), -np.inf, np.float32)
    sel = (x + r > x0) & (x - r < x1)
    xs = x0 + (np.arange(nx) + 0.5) * px
    ys = (np.arange(ny) + 0.5) * px
    for xi, yi, zi, ri in zip(x[sel], y[sel], z[sel], r[sel]):
        ix0, ix1 = max(0, int((xi - ri - x0) / px)), min(nx, int((xi + ri - x0) / px) + 2)
        iy0, iy1 = max(0, int((yi - ri) / px)), min(ny, int((yi + ri) / px) + 2)
        if ix1 <= ix0 or iy1 <= iy0:
            continue
        dx = xs[ix0:ix1][None, :] - xi
        dy = ys[iy0:iy1][:, None] - yi
        h2 = ri * ri - dx * dx - dy * dy
        top = np.where(h2 > 0, zi + np.sqrt(np.maximum(h2, 0)), -np.inf)
        blk = hm[iy0:iy1, ix0:ix1]
        np.maximum(blk, top, out=blk)
    return hm


def holes(covered, d=D50):
    from scipy import ndimage
    big = np.vstack([~covered] * 3)                  # mirror planes: no wrap, but don't let the edge count as powder
    dist = ndimage.distance_transform_edt(big)[covered.shape[0]:2 * covered.shape[0]] * PX
    return float((dist > 0.5 * d).mean())


def read_tsv(path):
    rows = [ln.rstrip("\n").split("\t") for ln in open(path)]
    head = rows[0]
    out = {h: [] for h in head}
    for r in rows[1:]:
        if len(r) != len(head):
            continue
        for h, v in zip(head, r):
            try:
                out[h].append(float(v))
            except ValueError:
                out[h].append(v)
    return {h: np.array(v) for h, v in out.items()}


def post(cdir, maps=False):
    meta = json.load(open(os.path.join(cdir, "meta.json")))
    g = meta["geometry"]
    W, dz, Lp, lift = meta["W"], meta["dz"], meta["Lp"], meta.get("lift", 0.0)
    edge = min(1.0e-3, 0.15 * Lp)                 # 1 mm in from each end (less on the canaries' 2 mm plates)
    x0, x1 = edge, Lp - edge
    area = (x1 - x0) * W
    layers = []
    lt = read_tsv(os.path.join(cdir, "layers.tsv")) if os.path.exists(os.path.join(cdir, "layers.tsv")) else None
    fz = read_tsv(os.path.join(cdir, "force.tsv")) if os.path.exists(os.path.join(cdir, "force.tsv")) else None
    prev_solid = 0.0
    k = 0
    while os.path.exists(os.path.join(cdir, f"layer_{k:02d}.npz")):
        s = np.load(os.path.join(cdir, f"layer_{k:02d}.npz"))
        x, y, z, r, fam = s["x"].astype(float), s["y"].astype(float), s["z"].astype(float), s["r"].astype(float), \
            s["family"].astype(int)
        zp = float(s["z_plate"][0]) if "z_plate" in s.files else -(k + 1) * dz
        vol = 4 / 3 * np.pi * r ** 3
        bump = (fam == 60) & (np.abs(2 * r - 30e-6) < 1e-7) & (z < zp + 1e-6)
        powder = ~bump
        fresh = fam == k
        if g.get("chamber"):
            # the chamber's whole live content carries layer k's tag; the layer's dose is what left the chamber
            fresh &= ~((x > g["chamber"][0]) & (x < g["chamber"][1]))
        zone = (x >= x0) & (x < x1)
        on_plate = (x >= 0) & (x <= Lp) & (z > zp - 1e-6)
        solid_bed = float(np.sum(vol[powder & zone & (z > zp)]) / area)
        v_slab = float(np.sum(cap_volume(r[powder & zone], z[powder & zone], lift - dz, lift)))
        v_bslab = float(np.sum(cap_volume(r[bump & zone], z[bump & zone], lift - dz, lift)))
        packing_top = v_slab / (area * dz - v_bslab)
        v_bed = float(np.sum(cap_volume(r[powder & zone], z[powder & zone], zp, lift)))
        v_bb = float(np.sum(cap_volume(r[bump & zone], z[bump & zone], zp, lift)))
        packing_bed = v_bed / (area * (lift - zp) - v_bb)
        hm_f = height_map(x[fresh], y[fresh], z[fresh], r[fresh], x0, x1, W)
        cov = np.isfinite(hm_f)
        hm_all = height_map(x[powder], y[powder], z[powder], r[powder], x0, x1, W)
        surf = np.where(np.isfinite(hm_all), hm_all, zp)
        sa = float(np.mean(np.abs(surf - surf.mean())))
        d_f = 2 * r[fresh & zone]
        d_dose = 2 * r[fresh]
        third = (x1 - x0) / 3
        first = fresh & (x >= x0) & (x < x0 + third)
        last = fresh & (x >= x1 - third) & (x < x1)

        def share(dd, lo=None, hi=None):
            v = dd ** 3
            m = np.ones(len(dd), bool)
            if lo is not None:
                m &= dd < lo
            if hi is not None:
                m &= dd > hi
            return float(np.sum(v[m]) / max(np.sum(v), 1e-30))
        rec = dict(layer=k, z_plate_um=zp * 1e6, solid_bed_um=solid_bed * 1e6,
                   solid_um=(solid_bed - prev_solid) * 1e6, packing_top=packing_top, packing_bed=packing_bed,
                   coverage=float(cov.mean()), holes_D50=holes(cov), Sa_um=sa * 1e6,
                   D_laid_um=[v * 1e6 for v in mass_dx(d_f)], D_dose_um=[v * 1e6 for v in mass_dx(d_dose)],
                   D50_first_um=mass_dx(2 * r[first])[1] * 1e6, D50_last_um=mass_dx(2 * r[last])[1] * 1e6,
                   fines_laid=share(d_f, lo=25e-6), fines_dose=share(d_dose, lo=25e-6),
                   coarse_laid=share(d_f, hi=53e-6), coarse_dose=share(d_dose, hi=53e-6),
                   dose_on_plate=float(np.sum(vol[fresh & on_plate]) / max(np.sum(vol[fresh]), 1e-30)),
                   n_fresh=int(fresh.sum()), n_fresh_zone=int((fresh & zone).sum()),
                   high_now=int(np.sum((z > 3.0e-3) & ~bump)))
        # solid per mm along x, for dose depletion along the stroke
        edges = np.arange(0.0, Lp + 1e-9, 1.0e-3)
        prof = [float(np.sum(vol[fresh & (x >= a) & (x < b) & (z > zp)]) / ((b - a) * W) * 1e6)
                for a, b in zip(edges[:-1], edges[1:])]
        rec["fresh_profile_um_per_mm"] = prof
        if lt is not None and k < len(lt["layer"]):
            for key in ("n_added", "n_purged_ovf", "n_purged_gap", "n_thrown_max"):
                rec[key] = int(lt[key][k])
        if fz is not None:
            m = (fz["layer"] == k) & (fz["x_tool"] >= x0) & (fz["x_tool"] < x1)
            if m.any():
                rec["Fx_mean_N_per_m"] = float(np.mean(fz["Fx"][m]) / W)
                rec["Fz_mean_N_per_m"] = float(np.mean(fz["Fz"][m]) / W)
                rec["Fx_p99_N_per_m"] = float(np.percentile(np.abs(fz["Fx"][m]), 99) / W)
                rec["Fz_p99_N_per_m"] = float(np.percentile(np.abs(fz["Fz"][m]), 99) / W)
        layers.append(rec)
        if maps:
            np.save(os.path.join(cdir, f"hm_{k:02d}.npy"), surf.astype(np.float32))
        prev_solid = solid_bed
        k += 1
    if not layers:
        return None
    steady = [L for L in layers if L["layer"] >= 2] or layers
    keys = ("solid_um", "packing_top", "packing_bed", "coverage", "holes_D50", "Sa_um", "dose_on_plate",
            "Fx_mean_N_per_m", "Fz_mean_N_per_m")
    summ = {f"{kk}_L0": layers[0].get(kk) for kk in keys}
    summ.update({f"{kk}_steady": float(np.mean([L[kk] for L in steady if L.get(kk) is not None]))
                 if any(L.get(kk) is not None for L in steady) else None for kk in keys})
    summ["D50_laid_steady_um"] = float(np.nanmean([L["D_laid_um"][1] for L in steady]))
    summ["D50_dose_um"] = float(np.nanmean([L["D_dose_um"][1] for L in layers]))
    summ["coarse_laid_steady"] = float(np.mean([L["coarse_laid"] for L in steady]))
    summ["coarse_dose"] = float(np.mean([L["coarse_dose"] for L in layers]))
    summ["n_layers"] = len(layers)
    summ["overflow_total"] = int(sum(L.get("n_purged_ovf", 0) for L in layers))
    summ["thrown_max"] = int(max(L.get("n_thrown_max", 0) for L in layers))
    wall = json.load(open(os.path.join(cdir, "wall.json"))) if os.path.exists(os.path.join(cdir, "wall.json")) else {}
    cfg = {k: meta[k] for k in ("name", "bed", "Lp", "W", "dz", "layers", "lift", "tool", "feed", "v", "dose_factor",
                                "psd", "gamma_w", "mu_pp", "mu_r", "E", "ret", "roller_ratio", "dt_fac") if k in meta}
    out = dict(config=cfg, summary=summ, layers=layers, wall_s=wall.get("wall_s"), sim_t=wall.get("sim_t"),
               complete=bool(wall))
    json.dump(out, open(os.path.join(cdir, "post.json"), "w"), indent=1, default=float)
    return out


def line(o):
    c, s = o["config"], o["summary"]
    f = lambda v, n=3: "nan" if v is None else f"{v:.{n}f}"  # noqa: E731
    return (f"{c['name']}: {s['n_layers']} layers; L0 packing {f(s['packing_top_L0'])} cov {f(s['coverage_L0'], 2)} "
            f"holes {f(s['holes_D50_L0'], 2)}; steady packing {f(s['packing_top_steady'])} bed {f(s['packing_bed_steady'])}"
            f" cov {f(s['coverage_steady'], 2)} holes {f(s['holes_D50_steady'], 2)} Sa {f(s['Sa_um_steady'], 1)} um "
            f"solid {f(s['solid_um_steady'], 1)} um, D50 laid/dose {f(s['D50_laid_steady_um'], 1)}/"
            f"{f(s['D50_dose_um'], 1)}, Fx {f(s['Fx_mean_N_per_m_steady'], 3)} N/m")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--table", default=None)
    ap.add_argument("--maps", action="store_true")
    a = ap.parse_args()
    allr = []
    for d in a.dirs:
        try:
            o = post(d, a.maps)
        except Exception as e:  # keep going: one broken case shouldn't stop the table
            print(f"{d}: post failed: {type(e).__name__}: {e}", file=sys.stderr)
            continue
        if o:
            print(line(o), flush=True)
            allr.append(dict(config=o["config"], summary=o["summary"], wall_s=o["wall_s"], complete=o["complete"]))
    if a.table:
        os.makedirs(os.path.dirname(os.path.abspath(a.table)), exist_ok=True)
        json.dump(allr, open(a.table, "w"), indent=1, default=float)
