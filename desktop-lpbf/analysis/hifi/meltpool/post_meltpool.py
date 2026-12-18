"""Melt-pool results from the issue 503 laserbeamFoam runs (simulated), one row per case.

  - absorbed share A: the log's "Total Q deposited" (W, the ray tracer's Fresnel absorption summed over cells) over
    the power at the bed, averaged over the steady part of the track (from 40 % of the scan to its end);
  - fusion zone at the mid-track cross-section (xsec plane): every cell that was ever liquid (epsilon1 > 0.5 with
    metal), its width, its depth below the substrate's top (the bond) and its height above it;
  - pool length and the vapor depression (keyhole) depth on the track's mid plane, at every plane write while the
    beam is on: the depression is gas (alpha.metal < 0.5) inside the pool below the substrate's top;
  - track continuity at the end: the share of the scanned length (mid plane) with solid metal at least 10 um above
    the substrate's top, and pores: gas pockets (alpha < 0.5) enclosed in the fused metal in either plane.
The mesh was rotated as laserbeamFoam's LPBF tutorial does: x along the track, up is -y, z across. The substrate's top
is at y = -h_sub.

    python post_meltpool.py RUNDIR/cases/melt --out out/          # meltpool_summary.csv (+ json)
"""
from __future__ import annotations

import argparse
import base64
import json
import math
import pathlib
import re
import xml.etree.ElementTree as ET

import numpy as np

DT = {"Float32": np.float32, "Float64": np.float64, "Int32": np.int32, "Int64": np.int64, "UInt8": np.uint8,
      "UInt32": np.uint32, "UInt64": np.uint64}


def vtp(path):
    """Minimal reader for OpenFOAM's XML PolyData (binary, UInt64 headers, uncompressed): points, polygon
    centroids and cell data."""
    root = ET.parse(path).getroot()
    hdr_t = np.uint64 if root.get("header_type", "UInt32") == "UInt64" else np.uint32
    hb = np.dtype(hdr_t).itemsize

    def arr(da):
        raw = base64.b64decode("".join(da.text.split()))
        n = int(np.frombuffer(raw[:hb], hdr_t)[0])
        a = np.frombuffer(raw[hb:hb + n], DT[da.get("type")])
        nc = int(da.get("NumberOfComponents", "1"))
        return a.reshape(-1, nc) if nc > 1 else a
    piece = root.find(".//Piece")
    pts = arr(piece.find("Points/DataArray"))
    polys = {da.get("Name"): arr(da) for da in piece.find("Polys").findall("DataArray")}
    conn, offs = polys["connectivity"].astype(np.int64), polys["offsets"].astype(np.int64)
    starts = np.concatenate([[0], offs[:-1]])
    cnt = offs - starts
    cent = np.add.reduceat(pts[conn], starts, axis=0) / cnt[:, None]
    cd = {da.get("Name"): arr(da) for da in piece.find("CellData").findall("DataArray")} if piece.find("CellData") is not None else {}
    return cent, cd


def absorbed(log, P, t0, t1):
    """Mean and sd of the deposited power over P between t0 and t1, and the solver's last time step. The ray tracer
    prints "Total Q deposited" only while the beam is on, so the last time comes from the last "Time =" line (a
    finished case ends at t_end, after the beam is off; reading it from the deposit lines made every case look
    unfinished and pushed the cross-section off the mid plane)."""
    t, q, cur = [], [], None
    for ln in log.read_text(errors="ignore").splitlines():
        if ln.startswith("Time = "):
            cur = float(ln.split()[2])
        elif "Total Q deposited" in ln and cur is not None:
            t.append(cur); q.append(float(ln.split()[-1]))
    t_last = cur or 0.0
    t, q = np.array(t), np.array(q)
    if len(t) == 0:
        return None, None, t_last
    m = (t >= t0) & (t <= t1)
    if m.sum() < 10:
        return None, None, t_last
    return float(q[m].mean() / P), float(q[m].std() / P), t_last


def case_row(c):
    meta = json.loads((c / "case_meta.json").read_text())
    P, v, hs = meta["power_W_at_bed"], meta["speed_m_s"], meta["h_sub_m"]
    x0, x1 = meta["track_m"]
    t_scan = meta["t_scan_s"]
    ysub = -hs
    A, Asd, t_now = absorbed(c / "log.laserbeamFoam", P, 0.4 * t_scan, t_scan)
    row = dict(case=c.name, alloy=meta["alloy"], P_bed_W=P, v_m_s=v, spot_um=round(meta["spot_1e2_m"] * 1e6),
               dx_um=meta["dx_m"] * 1e6, t_sim_ms=t_now * 1e3, t_end_ms=meta["t_end_s"] * 1e3, done=t_now >= meta["t_end_s"] * 0.999,
               A_sim=A, A_sd=Asd)
    pdir = c / "postProcessing" / "planes"
    if not pdir.exists():
        return row
    times = sorted((float(d.name), d) for d in pdir.iterdir() if d.is_dir())
    ever, coords, Lmax, kh, cdep, ever_mid = {}, {}, 0.0, 0.0, [], None
    for t, d in times:
        for pl in ("xsec1", "xsec", "xsec2"):
            if (d / f"{pl}.vtp").exists():
                cx, f = vtp(d / f"{pl}.vtp")
                liq = (f.get("epsilon1", np.zeros(len(cx))) > 0.5) & (f["alpha.metal"] > 0.5)
                if pl in ever and len(ever[pl]) == len(liq):
                    ever[pl] |= liq
                else:
                    ever[pl], coords[pl] = liq.copy(), cx
        if (d / "mid.vtp").exists():
            cm_e, g_e = vtp(d / "mid.vtp")
            liq_e = (g_e.get("epsilon1", np.zeros(len(cm_e))) > 0.5) & (g_e["alpha.metal"] > 0.5)
            ever_mid = liq_e.copy() if ever_mid is None or len(ever_mid) != len(liq_e) else (ever_mid | liq_e)
        if (d / "mid.vtp").exists() and t <= t_scan:
            cm, g = vtp(d / "mid.vtp")
            liq = (g.get("epsilon1", np.zeros(len(cm))) > 0.5) & (g["alpha.metal"] > 0.5)
            if liq.any():
                Lmax = max(Lmax, float(np.ptp(cm[liq, 0])))
                if t >= 0.4 * t_scan:
                    cdep.append(max(0.0, float(cm[liq, 1].max() - ysub)))
                # vapor depression: gas below the substrate top within the pool's x-span
                xa, xb = cm[liq, 0].min(), cm[liq, 0].max()
                gas = (g["alpha.metal"] < 0.5) & (cm[:, 1] > ysub) & (cm[:, 0] >= xa) & (cm[:, 0] <= xb)
                if gas.any():
                    kh = max(kh, float(cm[gas, 1].max() - ysub))
    xbeam = {"xsec1": x0 + 0.2e-3, "xsec": 0.5 * (x0 + x1), "xsec2": x1 - 0.2e-3}
    done = row["done"]
    for pl, tag in (("xsec1", "x1"), ("xsec", "mid"), ("xsec2", "x2")):
        passed = t_now > (xbeam[pl] - x0) / v + 1.5 * Lmax / v + 20e-6     # the pool's tail has gone by
        # a finished case: the beam ran on past the plane by at least half the pool's length, so the pool's widest
        # part (a third to a half of its length behind the beam) went through the plane before the beam stopped
        passed = passed or (done and (x1 - xbeam[pl]) >= 0.5 * Lmax)
        e = ever.get(pl)
        if e is not None and e.any() and passed:
            y, z = coords[pl][e, 1], coords[pl][e, 2]
            row[f"width_{tag}_um"] = float(np.ptp(z)) * 1e6
            row[f"depth_{tag}_um"] = max(0.0, float(y.max() - ysub)) * 1e6
            row[f"top_{tag}_um"] = max(0.0, float(ysub - y.min())) * 1e6
        elif passed:
            row[f"width_{tag}_um"] = row[f"depth_{tag}_um"] = row[f"top_{tag}_um"] = 0.0
    best = "mid" if f"width_mid_um" in row else ("x1" if "width_x1_um" in row else None)
    row["width_um"] = row.get(f"width_{best}_um") if best else None
    row["depth_below_sub_um"] = row.get(f"depth_{best}_um") if best else None
    row["xsec_used"] = best
    row["D_over_W"] = row["depth_below_sub_um"] / row["width_um"] if best and row["width_um"] else None
    row.update(pool_length_um=Lmax * 1e6, keyhole_depth_um=kh * 1e6,
               centerline_depth_um=float(np.mean(cdep)) * 1e6 if cdep else None,
               # the pool reached a quasi-steady length only if it is well short of the 0.9 mm track
               steady=bool(Lmax < 0.5 * (x1 - x0)))
    # end state (latest plane): continuity along the mid plane and enclosed gas. Cells are binned into columns on the
    # mesh spacing (the cut's polygon centroids jitter by far less than a cell, so exact-x matching split each column)
    t_last, d_last = times[-1]
    if (d_last / "mid.vtp").exists() and t_last > t_scan:
        cm, g = vtp(d_last / "mid.vtp")
        dx = meta["dx_m"]
        sel = (cm[:, 0] > x0 + 50e-6) & (cm[:, 0] < x1 - 50e-6)
        ix = np.round((cm[:, 0] - x0) / dx).astype(int)
        cols = np.unique(ix[sel])
        metal = g["alpha.metal"] > 0.5
        liq_end = (g.get("epsilon1", np.zeros(len(cm))) > 0.5) & metal
        # fused metal: metal at the end that was liquid at some plane write. Loose powder that never melted is metal
        # but not track, so it does not count toward continuity (the first version counted it, which gave a 1100
        # track with no fused metal above the substrate a continuity of 0.47)
        fused = metal & (ever_mid if ever_mid is not None and len(ever_mid) == len(metal) else metal)
        metal_top, fused_top, por = [], [], 0
        for k in cols:
            col = sel & (ix == k)
            mc = col & metal
            top = ysub - cm[mc, 1].min() if mc.any() else 0.0
            metal_top.append(top)
            fc = col & fused & (cm[:, 1] < ysub)
            fused_top.append(ysub - cm[fc, 1].min() if fc.any() else 0.0)
            # pores: gas cells below the local metal top and above the fused depth, inside the track
            yy, al_ = cm[col, 1], g["alpha.metal"][col]
            inside = (yy > ysub - top + 5e-6) & (yy < ysub + (row["depth_below_sub_um"] or 0.0) * 1e-6)
            por += int(((al_ < 0.5) & inside).sum())
        metal_top, fused_top = np.array(metal_top), np.array(fused_top)
        if len(metal_top):
            # a column is on the track when it holds fused metal at least 5 um (one 5 um cell) above the substrate's top;
            # a 10 um threshold broke visibly continuous 5 um tracks at single thin columns
            on = fused_top >= 5e-6 - 1e-9
            row["continuity"] = float(on.mean())        # share of the scanned length with fused metal on top
            row["continuity_10um"] = float((fused_top > 10e-6).mean())
            # balled droplets also count as fused metal, so also report how the fused columns are connected: the
            # longest unbroken run as a share of the scanned length, and the number of separate runs (1 = one track)
            # bridge gaps of up to 3 columns (15 um at 5 um cells): at 5 um the mid plane lies on cell faces, and the cut
            # leaves single empty columns inside visibly continuous tracks; a real break (balling) is a wider gap
            br = on.copy()
            idx = np.flatnonzero(on)
            for a_, b_ in zip(idx[:-1], idx[1:]):
                if 1 < b_ - a_ <= 4:
                    br[a_:b_] = True
            runs, cur = [], 0
            for o in br:
                if o:
                    cur += 1
                elif cur:
                    runs.append(cur); cur = 0
            if cur:
                runs.append(cur)
            row["longest_run_frac"] = float(max(runs) / len(on)) if runs else 0.0
            row["segments"] = int(sum(1 for r in runs if r >= 2))
            row["track_height_mean_um"] = float(fused_top.mean() * 1e6)
            row["track_height_sd_um"] = float(fused_top.std() * 1e6)
            row["track_height_max_um"] = float(fused_top.max() * 1e6)
            row["metal_top_mean_um"] = float(metal_top.mean() * 1e6)       # fused track or loose powder
        row["pore_cells_mid"] = por
        row["liquid_at_end"] = bool((liq_end & sel).any())
        row["t_last_plane_ms"] = t_last * 1e3
    return row


def safe_row(c):
    try:
        return case_row(c)
    except Exception as e:  # noqa: BLE001
        return dict(case=c.name, error=f"{type(e).__name__}: {e}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases")
    ap.add_argument("--out", default="out")
    ap.add_argument("--jobs", type=int, default=1, help="cases read in parallel")
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cases = [c for c in sorted(pathlib.Path(a.cases).iterdir())
             if (c / "case_meta.json").exists() and (c / "log.laserbeamFoam").exists()]
    if a.jobs > 1:
        from multiprocessing import Pool
        with Pool(a.jobs) as pool:
            rows = pool.map(safe_row, cases, chunksize=1)
    else:
        rows = [safe_row(c) for c in cases]
    keys = list(dict.fromkeys(k for r in rows for k in r))
    fmt = lambda v: "" if v is None else (f"{v:.4g}" if isinstance(v, float) else str(v))
    (out / "meltpool_summary.csv").write_text(",".join(keys) + "\n" + "\n".join(",".join(fmt(r.get(k)) for k in keys) for r in rows) + "\n")
    (out / "meltpool_summary.json").write_text(json.dumps(rows, indent=1) + "\n")
    for r in rows:
        print(" ".join(f"{k}={fmt(v)}" for k, v in r.items()))


if __name__ == "__main__":
    main()
