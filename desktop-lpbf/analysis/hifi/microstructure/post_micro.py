"""Grain statistics from the issue 503 Finch + ExaCA runs (simulated), one row per case.

Reads each case's ExaCA output, `micro.vtk` (legacy VTK, binary big-endian STRUCTURED_POINTS: GrainID int, LayerID
short, UndercoolingStart float) and `micro_Misorientations.vtk` (Angle_z short: the angle in degrees between the
grain's nearest <100> and the build direction z; ExaCA adds 100 for nucleated grains and writes 200 for cells that
never melted). ExaCA marks nucleated (equiaxed) grains with a negative GrainID and cells that never melted with
LayerID = -1.

Only cells that melted and re-solidified are counted (LayerID >= 0). Statistics are for the bulk of the build, away
from its edges: x 0.25-0.75 mm along the 1 mm tracks, y within +-0.15 mm (the middle three of the five tracks, 0.1 mm
hatch), z 30-240 um (layers 2-9 of 10; layer 1 sits on the substrate and layer 10's top is never remelted).

  - grains: distinct GrainIDs in the bulk, and the share of them that nucleated;
  - nucleated_vol_frac: volume share of nucleated grains in the bulk (ExaCA's own whole-domain number, from
    micro.json, is VolFractionNucleated);
  - 3D extents: each grain's bounding box (x along the track, y across it, z the build direction) in the bulk;
    volume-weighted means of the z extent, of z / y (the aspect ratio across the track) and of the number of layers the
    grain was last re-solidified in (LayerID span + 1: how many layers it grew through);
  - sections: five transverse (YZ) planes (x = 0.3-0.7 mm) and three longitudinal (XZ) planes through the middle
    three tracks' centers, pooled; each grain's connected pieces in a plane, their equivalent circle diameters
    (number mean and area-weighted mean) and the nucleated share of the planes' melted area;
  - texture: the volume share whose <100> lies within 15 deg of z (a random texture gives 3 (1 - cos 15 deg) = 0.10);
  - cooling rates from Finch's solidification data (sol/data_0.csv: x, y, z, melt time, liquidus time, cooling rate
    in K/s, one row per melt event of one layer) over the same x-y window: median and 10th/90th percentiles of every
    event and of each cell's last event (the one that leaves the microstructure). Cell spacing scales as
    cooling rate^(-1/3) (model), so the ratio of two cases' medians gives their cell-size ratio.

    python post_micro.py RUNDIR/cases/micro --out out/micro --jobs 8      # micro_summary.csv (+ json), sections/*.npz
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib

import numpy as np

VTK_T = {"int": ">i4", "short": ">i2", "float": ">f4", "double": ">f8", "unsigned_char": "u1", "char": "i1",
         "unsigned_short": ">u2", "unsigned_int": ">u4", "long": ">i8"}
BULK = dict(x=(0.25e-3, 0.75e-3), y=(-0.15e-3, 0.15e-3), z=(30e-6, 240e-6))
TEX_DEG = 15.0


def read_vtk(path):
    """Legacy binary STRUCTURED_POINTS: (dims, origin, spacing, {name: array[z, y, x]})."""
    data = pathlib.Path(path).read_bytes()
    i = data.index(b"POINT_DATA")
    head = data[:data.index(b"\n", i)].decode()
    dims = origin = spacing = None
    for ln in head.splitlines():
        f = ln.split()
        if f and f[0] == "DIMENSIONS":
            dims = tuple(int(v) for v in f[1:4])
        elif f and f[0] == "ORIGIN":
            origin = tuple(float(v) for v in f[1:4])
        elif f and f[0] == "SPACING":
            spacing = tuple(float(v) for v in f[1:4])
        elif f and f[0] == "POINT_DATA":
            n = int(f[1])
    nx, ny, nz = dims
    fields, pos = {}, i
    while True:
        j = data.find(b"SCALARS", pos)
        if j < 0:
            break
        le = data.index(b"\n", j)
        _, name, typ = data[j:le].decode().split()[:3]
        lt = data.index(b"LOOKUP_TABLE", le)
        start = data.index(b"\n", lt) + 1
        dt = np.dtype(VTK_T[typ])
        fields[name] = np.frombuffer(data, dtype=dt, count=n, offset=start).reshape(nz, ny, nx).astype(dt.newbyteorder("="))
        pos = start + n * dt.itemsize
    return dims, origin, spacing, fields


def section_pieces(g, melted):
    """Connected pieces of equal GrainID (4-neighbor) in a 2D section: (piece sizes in cells, piece grain IDs)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    h, w = g.shape
    idx = np.arange(h * w).reshape(h, w)
    rows, cols = [], []
    for a, b in ((np.s_[:, :-1], np.s_[:, 1:]), (np.s_[:-1, :], np.s_[1:, :])):
        same = (g[a] == g[b]) & melted[a] & melted[b]
        rows.append(idx[a][same]); cols.append(idx[b][same])
    r, c = np.concatenate(rows), np.concatenate(cols)
    adj = coo_matrix((np.ones(len(r), np.int8), (r, c)), shape=(h * w, h * w))
    _, lab = connected_components(adj, directed=False)
    lab = lab.reshape(h, w)[melted]
    gid = g[melted]
    u, inv, cnt = np.unique(lab, return_inverse=True, return_counts=True)
    first = np.zeros(len(u), np.int64); first[inv] = np.arange(len(inv))
    return cnt, gid[first]


def ecd_stats(cnt, gid, dx):
    if len(cnt) == 0:
        return {}
    area = cnt * dx * dx
    d = 2.0 * np.sqrt(area / math.pi)
    nuc_area = float(area[gid < 0].sum() / area.sum())
    return dict(pieces=int(len(cnt)), ecd_mean_um=float(d.mean() * 1e6),
                ecd_areaw_um=float((d * area).sum() / area.sum() * 1e6), nucleated_area_frac=nuc_area)


def case_row(c, out_dir):
    meta = json.loads((c / "case_meta.json").read_text())
    dims, origin, sp, f = read_vtk(c / "micro.vtk")
    _, _, _, fm = read_vtk(c / "micro_Misorientations.vtk")
    gid, lay, ang = f["GrainID"], f["LayerID"], fm["Angle_z"]
    nx, ny, nz = dims
    dx = sp[0]
    x = origin[0] + dx * np.arange(nx); y = origin[1] + dx * np.arange(ny); z = origin[2] + dx * np.arange(nz)
    melted = lay >= 0
    row = dict(case=c.name, alloy=meta["alloy"], T_plate_C=round(meta["T0_K"] - 273.15, 1), power_W=meta["power_W"],
               speed_m_s=meta["speed_m_s"], absorption=meta["absorption"], source_depth_um=meta["source_depth_m"] * 1e6,
               dx_um=dx * 1e6, dims=list(dims), melted_cells=int(melted.sum()),
               layerid_range=[int(lay.min()), int(lay.max())], angle_range=[int(ang.min()), int(ang.max())],
               melted_z_um=[float(z[np.any(melted, axis=(1, 2))].min() * 1e6), float(z[np.any(melted, axis=(1, 2))].max() * 1e6)])
    try:
        mj = json.loads((c / "micro.json").read_text())
        row["exaca_vol_frac_nucleated"] = mj["Nucleation"].get("VolFractionNucleated")
        row["exaca_runtime_s"] = mj.get("Timing", {}).get("Runtime")
    except (OSError, ValueError, KeyError):
        pass
    # bulk window
    bx = (x >= BULK["x"][0]) & (x <= BULK["x"][1]); by = (y >= BULK["y"][0]) & (y <= BULK["y"][1])
    bz = (z >= BULK["z"][0]) & (z <= BULK["z"][1])
    win = melted & bz[:, None, None] & by[None, :, None] & bx[None, None, :]
    kk, jj, ii = np.nonzero(win)
    ids = gid[win]; L = lay[win].astype(np.int64); A = ang[win].astype(np.int64)
    order = np.argsort(ids, kind="stable")
    ids_s = ids[order]
    st = np.flatnonzero(np.r_[True, ids_s[1:] != ids_s[:-1]])
    cnt = np.diff(np.r_[st, len(ids_s)])
    ext = {}
    for name, v in (("x", ii), ("y", jj), ("z", kk), ("L", L)):
        vs = v[order]
        ext[name] = (np.maximum.reduceat(vs, st) - np.minimum.reduceat(vs, st) + 1)
    gids = ids_s[st]
    vol = cnt.astype(float)
    wz = ext["z"] * dx; wy = ext["y"] * dx; wx = ext["x"] * dx
    nuc = gids < 0
    row.update(
        bulk_cells=int(win.sum()), grains=int(len(gids)), nucleated_grain_frac=float(nuc.mean()),
        nucleated_vol_frac=float(vol[nuc].sum() / vol.sum()),
        mean_grain_vol_um3=float(vol.mean() * (dx * 1e6) ** 3),
        esd_um=float((6 * vol.mean() * dx ** 3 / math.pi) ** (1 / 3) * 1e6),
        z_extent_volw_um=float((wz * vol).sum() / vol.sum() * 1e6),
        y_extent_volw_um=float((wy * vol).sum() / vol.sum() * 1e6),
        x_extent_volw_um=float((wx * vol).sum() / vol.sum() * 1e6),
        aspect_zy_volw=float(((wz / wy) * vol).sum() / vol.sum()),
        layers_spanned_volw=float((ext["L"] * vol).sum() / vol.sum()),
        epitaxial_layers_spanned_volw=float((ext["L"][~nuc] * vol[~nuc]).sum() / max(vol[~nuc].sum(), 1.0)),
    )
    a = np.where(A >= 100, A - 100, A)
    row["tex_frac_001_within15"] = float((a <= TEX_DEG).mean())
    row["tex_frac_001_within15_epitaxial"] = float((a[A < 100] <= TEX_DEG).mean()) if (A < 100).any() else None
    row["tex_random_reference"] = 3.0 * (1.0 - math.cos(math.radians(TEX_DEG)))
    # sections: transverse (YZ) planes at x = 0.3-0.7 mm and longitudinal (XZ) planes through the middle three tracks'
    # centers, their pieces pooled (one plane is noisy: a few wide columnar grains carry most of its area). The mid
    # planes (x = 0.5 mm, y = 0) are saved for the figure.
    pool = {"yz": ([], []), "xz": ([], [])}
    planes = [("yz", float(xp)) for xp in (0.3e-3, 0.4e-3, 0.5e-3, 0.6e-3, 0.7e-3)] + \
             [("xz", float(yp)) for yp in (-0.1e-3, 0.0, 0.1e-3)]
    out_sec = pathlib.Path(out_dir) / "sections"
    out_sec.mkdir(parents=True, exist_ok=True)
    for tag, pos in planes:
        if tag == "yz":
            k = int(np.argmin(np.abs(x - pos)))
            g2, m2, a2, l2 = gid[:, :, k], melted[:, :, k], ang[:, :, k], lay[:, :, k]
            mb = m2 & bz[:, None] & by[None, :]
            ax0 = y
        else:
            k = int(np.argmin(np.abs(y - pos)))
            g2, m2, a2, l2 = gid[:, k, :], melted[:, k, :], ang[:, k, :], lay[:, k, :]
            mb = m2 & bz[:, None] & bx[None, :]
            ax0 = x
        pc, pg = section_pieces(g2, mb)
        pool[tag][0].append(pc); pool[tag][1].append(pg)
        if (tag == "yz" and abs(pos - 0.5e-3) < 1e-9) or (tag == "xz" and abs(pos) < 1e-9):
            np.savez_compressed(out_sec / f"{c.name}_{tag}.npz", grain=g2, layer=l2, angle=a2, axis=ax0, z=z)
    for tag, (pcs, pgs) in pool.items():
        row[f"{tag}_planes"] = len(pcs)
        for kk_, v in ecd_stats(np.concatenate(pcs), np.concatenate(pgs), dx).items():
            row[f"{tag}_{kk_}"] = v
    row.update(cooling_rates(c))
    return row


def cooling_rates(c):
    """Median and 10th/90th percentile cooling rates (K/s) in the bulk x-y window, all events and last events."""
    p = c / "sol" / "data_0.csv"
    if not p.exists():
        return {}
    try:
        import pandas as pd
        d = pd.read_csv(p, usecols=["x", "y", "z", "tl", "cr"], dtype="float64")
        x, y, z, tl, cr = (d[k].to_numpy() for k in ("x", "y", "z", "tl", "cr"))
    except ImportError:
        a = np.loadtxt(p, delimiter=",", skiprows=1, usecols=(0, 1, 2, 4, 5))
        x, y, z, tl, cr = a.T
    m = (x >= BULK["x"][0]) & (x <= BULK["x"][1]) & (y >= BULK["y"][0]) & (y <= BULK["y"][1]) & (cr > 0)
    x, y, z, tl, cr = x[m], y[m], z[m], tl[m], cr[m]
    out = dict(cr_events=int(len(cr)))
    if len(cr) == 0:
        return out
    q = np.percentile(cr, [10, 50, 90])
    out.update(cr_p10_K_s=float(q[0]), cr_median_K_s=float(q[1]), cr_p90_K_s=float(q[2]))
    # each cell's last solidification event
    key = np.round(np.c_[x, y, z] / 1.25e-6).astype(np.int64)
    k1 = (key[:, 0] * 4_000_003 + key[:, 1]) * 4_000_037 + key[:, 2]
    o = np.lexsort((tl, k1))
    k1s = k1[o]
    last = np.r_[k1s[1:] != k1s[:-1], True]
    crl = cr[o][last]
    ql = np.percentile(crl, [10, 50, 90])
    out.update(cr_last_cells=int(len(crl)), cr_last_p10_K_s=float(ql[0]), cr_last_median_K_s=float(ql[1]),
               cr_last_p90_K_s=float(ql[2]))
    return out


def safe_row(c, out_dir="out/micro"):
    try:
        return case_row(c, out_dir)
    except Exception as e:  # noqa: BLE001
        return dict(case=c.name, error=f"{type(e).__name__}: {e}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases")
    ap.add_argument("--out", default="out/micro")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--only", nargs="*", default=None, help="case names to run (default all with micro.vtk)")
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cases = [c for c in sorted(pathlib.Path(a.cases).iterdir())
             if (c / "micro.vtk").exists() and (c / "micro_Misorientations.vtk").exists() and (c / "case_meta.json").exists()]
    if a.only:
        cases = [c for c in cases if c.name in a.only]
    if a.jobs > 1:
        from functools import partial
        from multiprocessing import Pool
        with Pool(min(a.jobs, len(cases))) as pool:
            rows = pool.map(partial(safe_row, out_dir=out), cases, chunksize=1)
    else:
        rows = [safe_row(c, out) for c in cases]
    keys = list(dict.fromkeys(k for r in rows for k in r))
    fmt = lambda v: "" if v is None else (f"{v:.4g}" if isinstance(v, float) else (" ".join(map(str, v)) if isinstance(v, list) else str(v)))
    (out / "micro_summary.csv").write_text(",".join(keys) + "\n" + "\n".join(",".join(fmt(r.get(k)) for k in keys) for r in rows) + "\n")
    (out / "micro_summary.json").write_text(json.dumps(rows, indent=1) + "\n")
    for r in rows:
        print(" ".join(f"{k}={fmt(v)}" for k, v in r.items()))


if __name__ == "__main__":
    main()
