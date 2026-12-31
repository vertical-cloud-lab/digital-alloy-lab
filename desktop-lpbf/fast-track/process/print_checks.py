"""Do FT-1's re-laid scan programs still print well? The Dec 31 request's checks as a print, not only against the
controller's rules (audit 7 C-03).

    python desktop-lpbf/fast-track/process/print_checks.py      # about 3 min; out/print_checks.json, img/print-checks.png

1. Heat between lines. Re-laying the lines changes when each line passes its neighbors: every hatch line now runs
   toward the lens axis (one way, with a jump back) where the stored programs went back and forth, coupon B's and
   T3's lines are cut at the foot of the perpendicular from the axis into two pieces that end there head to head,
   and the contours are cut into runs. For each run of the gate (a hatch line, a piece, a contour run) the
   temperature rise its start, middle and end see from everything the layer marked before it is summed from the
   controller's own timeline (xy2.render: the commanded position and the gate every 10 us, with the program's
   sky-writing): each 30 us of gate-on time is an instantaneous Gaussian surface source on a semi-infinite body
   (the Eagar-Tsai kernel with the beam's w0, the plate at its preheat, no latent heat), A from meltpool.py's
   calibration. The run's own heat is left out: the moving pool below already has it.
2. The melt and the spacing at that heat. Each run's pool comes from meltpool.py (Eagar-Tsai) at T0 = the plate's
   preheat plus that rise: width, depth, Tang's overlap (H/W)^2 + (t/D)^2 <= 1 for its hatch and the 30 um layer,
   Gan's keyhole number Ke (conduction < 12, transition 12-20, keyhole > 20; it rises with T0) and King's NH (< 30;
   independent of T0). The same for the programs before Dec 31, as the supervisor would have handed them over.
3. The ends (sky-writing): in sky_ends_check, from process/sky_ends.py's galvo model when out/sky_ends.json is
   there.
4. Gas flow and powder for the coupons that moved: the cross-flow CFD's numbers over the Ø30 build area
   (analysis/out/cfd/cfd.json, v2 k-omega SST), whether any coupon sits downstream of another in the gas (+y) or
   in the recoat (+x), and each layer's melted area.
"""
from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_programs as CP  # noqa: E402  (puts ../control on the path)
import meltpool as MP  # noqa: E402
import scan_program as SPG  # noqa: E402
from keepout import KEEPOUT_MM  # noqa: E402
from ftctl import backref  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import load_npz  # noqa: E402

OUT, IMG = HERE / "out", HERE / "img"
FT = HERE.parent
BASE = "cea0178b"
REPO_PATH = "desktop-lpbf/fast-track/process/out/"
K15 = OUT / "at-keepout-15"
T_PLATE = 200.0                 # C: the coupons' and T3's process window (meltpool.py "cubes, 200 C, 30 um")
LAYER_UM = 30.0
BLOCK = 3                       # frames (30 us) a source
W0 = MP.W0[5.0]                 # the beam's 1/e2 radius at the 5 mm collimator, m

# (key, label, bed, material, plate C, before file at BASE, after at 30 mm, after at 15 mm)
CASES = [
    ("coupons", "Coupons, layer 1", "d40", MP.ALSI10MG, T_PLATE, "build_first_coupons_15mm.npz",
     OUT / "build_first_coupons_15mm.npz", K15 / "build_first_coupons_15mm.npz"),
    ("rung1", "Rung 1 (bare 6061 plate, 25 C)", "d40", MP.AL6061, 25.0, "rung1_bare_plate.npz",
     OUT / "rung1_bare_plate.npz", None),
    ("rung2", "Rung 2 (single tracks, 25 C)", "d40", MP.AL6061, 25.0, "rung2_single_tracks.npz",
     OUT / "rung2_single_tracks.npz", None),
    ("t3", "T3, layer 1", "t3", MP.ALSI10MG, T_PLATE, "build_t3_three_bars_11mm.npz",
     OUT / "build_t3_two_bars_11mm.npz", K15 / "build_t3_three_bars_11mm.npz"),
]


def absorptivity() -> float:
    return float(json.loads((OUT / "process_window.json").read_text())["calibration"]["A"])


def before_file(name: str, tmp: pathlib.Path) -> pathlib.Path:
    blob = subprocess.run(["git", "show", f"{BASE}:{REPO_PATH}{name}"], cwd=HERE, check=True,
                          capture_output=True).stdout
    p = tmp / name
    p.write_bytes(blob)
    return p


# ---------------------------------------------------------------------------------------------------- timeline
def timeline(prog, bed: str, k: int = 0):
    """The layer as handed over, rendered by the driver with the program's sky-writing: frames (x, y mm; gate-on
    fraction; W), and the runs of the gate with their power, speed, kind and hatch spacing."""
    cfg = Config().for_bed(bed)
    lim = xy2.default_limits(cfg)
    b = [x["name"] for x in lim.beds].index(bed)
    sky = prog.meta.get("skywriting") or CP.SKY_DEFAULT
    card = xy2.Xy2Scan(cfg, prog.timing(), link=None, bed=b, heartbeat_hz=0, skywriting=sky)
    card.limits = lim
    turned, _n = backref.inward_program(prog, backref.axis_xy(cfg.scan), cfg.backref.min_angle_deg)
    layer = turned.layer(k)
    blob, _info = card.build_records(layer)
    R = xy2.render(blob, start=card.park())
    sc = cfg.scan
    x, y = np.asarray(R["x"], float) / card.K, np.asarray(R["y"], float) / card.K
    if sc.flip_y:
        y = -y
    if sc.flip_x:
        x = -x
    if sc.swap_xy:
        x, y = y, x
    x, y = x + sc.x_offset_mm, y + sc.y_offset_mm
    g = np.asarray(R["gate"]).astype(np.int64)
    frac = np.array([bin(int(v)).count("1") for v in g], float) / 20.0 if g.max() > 1 else (g > 0).astype(float)
    code_W = {card.da(P): float(P) for P in np.unique(layer.power_W)}
    pw = np.array([code_W.get(int(c), 0.0) for c in np.asarray(R["power"])])
    # runs of the gate, matched in order to the driver's polylines (one run each)
    on = frac > 0
    edges = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(int), [0]])))
    starts, ends = edges[0::2], edges[1::2]
    meta = prog.meta
    parts = meta["parts"]
    psets = meta["psets"]
    runs = []
    vi = 0
    polys = list(xy2.polylines(layer))
    for (p0, run), s, e in zip(polys, starts, ends):
        P, v = float(run[0][1]), float(run[0][2])
        kind = int(layer.kind[vi])
        part = parts[int(layer.part[vi])]
        ps = psets[part["pset"]]
        L = sum(math.dist(a, b_) for a, b_ in zip([p0] + [q[0] for q in run[:-1]], [q[0] for q in run]))
        runs.append(dict(s=int(s), e=int(e), P=P, v_mm_s=v, kind=kind, part=part["name"], hatch_mm=ps.get("hatch"),
                         length_mm=float(L)))
        vi += len(run)
    return dict(x=x, y=y, frac=frac, P=pw, runs=runs, n_polys=len(polys), n_runs_gate=int(len(starts)),
                ticks=int(R["ticks"]), sky=sky)


def rise(mat, A: float, src: dict, t: float, x_mm: float, y_mm: float, before_frame: int, frames_of_src: np.ndarray,
         window_s: float = 2.0) -> float:
    """Temperature rise (K) at (x, y) at time t from the sources before frame `before_frame` (the run's start),
    within window_s: instantaneous Gaussian surface sources on a semi-infinite body (adiabatic surface: x2)."""
    i1 = int(np.searchsorted(frames_of_src, before_frame, side="left"))
    i0 = int(np.searchsorted(src["t"], t - window_s, side="left"))
    if i1 <= i0:
        return 0.0
    a = mat.alpha
    dt = t - src["t"][i0:i1]
    dt = np.maximum(dt, 1e-7)
    r2 = (src["x"][i0:i1] - x_mm * 1e-3) ** 2 + (src["y"][i0:i1] - y_mm * 1e-3) ** 2
    s2 = (W0 / 2) ** 2
    d2 = 4 * a * dt + 2 * s2
    k = 2.0 * A * src["E"][i0:i1] / (mat.rho * mat.cp * math.pi ** 1.5 * d2 * np.sqrt(4 * a * dt))
    return float(np.sum(k * np.exp(-r2 / d2)))


def heat_and_pools(prog, bed: str, mat, T0_plate: float, A: float, k: int = 0, spacing: bool = True) -> dict:
    """Each run's rise, pool and criteria. spacing=False for single tracks (the rungs): no Tang overlap."""
    tl = timeline(prog, bed, k)
    on = np.flatnonzero(tl["frac"] > 0)
    blk = on // BLOCK
    uniq, inv = np.unique(blk, return_inverse=True)
    wts = tl["P"][on] * tl["frac"][on]
    E = np.bincount(inv, weights=wts * xy2.TICK)
    wsum = np.maximum(np.bincount(inv, weights=wts), 1e-12)
    src = dict(t=np.bincount(inv, weights=on * xy2.TICK) / np.bincount(inv),
               x=np.bincount(inv, weights=tl["x"][on] * wts) / wsum * 1e-3,
               y=np.bincount(inv, weights=tl["y"][on] * wts) / wsum * 1e-3, E=E)
    first_frame = on[np.searchsorted(inv, np.arange(len(uniq)))]      # each source's first frame
    rows = []
    for r in tl["runs"]:
        pts = {"start": r["s"], "middle": (r["s"] + r["e"] - 1) // 2, "end": r["e"] - 1}
        d = {}
        for name, f in pts.items():
            d[name] = rise(mat, A, src, f * xy2.TICK, tl["x"][f], tl["y"][f], r["s"], first_frame)
        dT = max(d.values())
        T0 = T0_plate + dT
        trk = MP.track(mat, r["P"], r["v_mm_s"] / 1000.0, A, T0, W0)
        Ke = float(MP.keyhole_number(mat, r["P"], r["v_mm_s"] / 1000.0, A, T0, W0))
        NH = float(MP.king_enthalpy(mat, r["P"], r["v_mm_s"] / 1000.0, A, W0))
        tang = (MP.tang_value(trk["W_um"], trk["D_um"], r["hatch_mm"] * 1000.0, LAYER_UM)
                if spacing and r["kind"] == 0 and r["hatch_mm"] and trk["D_um"] > 0 else None)
        rows.append(dict(r, dT_start=d["start"], dT_middle=d["middle"], dT_end=d["end"], dT_max=dT, T0=T0,
                         W_um=trk["W_um"], D_um=trk["D_um"], Ke=Ke, NH=NH, tang=tang))
    return dict(rows=rows, list_s=tl["ticks"] * xy2.TICK, runs=len(rows), polylines=tl["n_polys"],
                gate_runs=tl["n_runs_gate"], skywriting=tl["sky"])


def summarize(res: dict, T0_plate: float) -> dict:
    rows = res["rows"]
    out = dict(runs=len(rows), list_s=round(res["list_s"], 3), polylines=res["polylines"],
               gate_runs=res["gate_runs"])
    for kind, name in ((0, "hatch"), (1, "contour")):
        rr = [r for r in rows if r["kind"] == kind]
        if not rr:
            continue
        dT = np.array([r["dT_max"] for r in rr])
        Ke = np.array([r["Ke"] for r in rr])
        tg = np.array([r["tang"] for r in rr if r["tang"] is not None])
        W = np.array([r["W_um"] for r in rr])
        D = np.array([r["D_um"] for r in rr])
        worst = max(rr, key=lambda r: r["dT_max"])
        out[name] = dict(n=len(rr), dT_median=round(float(np.median(dT)), 1), dT_p95=round(float(np.percentile(dT, 95)), 1),
                         dT_max=round(float(dT.max()), 1), Ke_min=round(float(Ke.min()), 2),
                         Ke_max=round(float(Ke.max()), 2), runs_Ke_over_12=int((Ke > MP.KE_COND).sum()),
                         runs_Ke_over_20=int((Ke > MP.KE_TH).sum()), NH_max=round(max(r["NH"] for r in rr), 1),
                         W_um=[round(float(W.min()), 1), round(float(W.max()), 1)],
                         D_um=[round(float(D.min()), 1), round(float(D.max()), 1)],
                         tang_max=(round(float(tg.max()), 3) if len(tg) else None),
                         runs_tang_over_1=(int((tg > 1.0).sum()) if len(tg) else None),
                         hottest=dict(part=worst["part"], P=worst["P"], v_mm_s=worst["v_mm_s"],
                                      length_mm=round(worst["length_mm"], 2), dT_start=round(worst["dT_start"], 1),
                                      dT_middle=round(worst["dT_middle"], 1), dT_end=round(worst["dT_end"], 1)))
    return out


# ---------------------------------------------------------------------------------------------------- gas, powder
def _tau(v) -> float:
    return round(float(v["tau_Pa"] if isinstance(v, dict) else v), 3)


def gas_and_powder() -> dict:
    cfd = json.loads((FT / "analysis" / "out" / "cfd" / "cfd.json").read_text())["cross"]["v2-sst"]
    sp = cfd["speed_over_build_area"]["z3"]
    sh = cfd["bed_shear_Pa"]["build_area_d30"]
    cap = cfd["capture"]
    thr = json.loads((FT / "analysis" / "out" / "cfd" / "cfd.json").read_text())["threshold_shao_lu_Pa"]

    def parts_of(p: pathlib.Path):
        m = load_npz(p).meta
        return [(q["name"], q["cx"], q["cy"], q["sx"], q["sy"]) for q in m["parts"]]

    def shadows(parts, axis):
        """Pairs (upstream, downstream) whose extents overlap across the flow (axis 1: gas +y) or across the
        recoat (axis 0: +x)."""
        out = []
        for a in parts:
            for b in parts:
                if a is b:
                    continue
                if axis == 1:
                    lo = max(a[1] - a[3] / 2, b[1] - b[3] / 2)
                    hi = min(a[1] + a[3] / 2, b[1] + b[3] / 2)
                    if hi - lo > 0 and b[2] > a[2]:
                        out.append(dict(upstream=a[0], downstream=b[0], overlap_mm=round(hi - lo, 2),
                                        gap_mm=round((b[2] - b[4] / 2) - (a[2] + a[4] / 2), 2)))
                else:
                    lo = max(a[2] - a[4] / 2, b[2] - b[4] / 2)
                    hi = min(a[2] + a[4] / 2, b[2] + b[4] / 2)
                    if hi - lo > 0 and b[1] > a[1]:
                        out.append(dict(first=a[0], then=b[0], overlap_mm=round(hi - lo, 2)))
        return out

    with tempfile.TemporaryDirectory() as td:
        before = parts_of(before_file("build_first_coupons_15mm.npz", pathlib.Path(td)))
    lay = {"before": before, "after30": parts_of(OUT / "build_first_coupons_15mm.npz"),
           "after15": parts_of(K15 / "build_first_coupons_15mm.npz")}
    res = {}
    for k, parts in lay.items():
        r_max = max(math.hypot(abs(c[1]) + c[3] / 2, abs(c[2]) + c[4] / 2) for c in parts)
        res[k] = dict(parts=[dict(name=c[0], cx=c[1], cy=c[2], size=c[3]) for c in parts],
                      farthest_corner_mm=round(r_max, 2), inside_d30=bool(r_max <= SPG.USABLE_R + 1e-9),
                      melted_mm2_a_layer=round(sum(c[3] * c[4] for c in parts), 1),
                      x_extent_mm=[round(min(c[1] - c[3] / 2 for c in parts), 2),
                                   round(max(c[1] + c[3] / 2 for c in parts), 2)],
                      y_extent_mm=[round(min(c[2] - c[4] / 2 for c in parts), 2),
                                   round(max(c[2] + c[4] / 2 for c in parts), 2)],
                      downstream_in_the_gas=shadows(parts, 1), after_in_the_recoat=shadows(parts, 0))
    return dict(cfd=dict(source="analysis/out/cfd/cfd.json, cross / v2-sst (k-omega SST, 27 L/min)",
                         speed_3mm_d30_m_s=dict(mean=round(sp["mean"], 2), min=round(sp["min"], 2),
                                                max=round(sp["max"], 2)),
                         bed_shear_d30_Pa=dict(mean=round(sh["mean"], 3), max=round(sh["max"], 3),
                                               p95=round(sh["p95"], 3)),
                         pickup_threshold_63um_Pa=_tau(thr["63um_g0.000165"]),
                         fume_captured=round(float(cap["captured"]), 3),
                         fume_captured_from_1_3mm=[float(cap["captured_from_z1"]), float(cap["captured_from_z3"])],
                         fume_transit_median_s=round(float(cap["transit_s_median_captured"]), 3)),
                layouts=res)


# ---------------------------------------------------------------------------------------------------- ends
def pool_extent(mat, P: float, v_m_s: float, A: float, T0: float) -> dict:
    """The pool's reach along the track, ahead of and behind the beam's center (um), from meltpool.Pool's
    centerline table: where the melt ends when the gate goes off (ahead) and how far back it reaches."""
    pl = MP.pool(mat, W0, v_m_s)
    t = pl.tables()
    F_th = (mat.T_liq - T0) / (A * P)
    xc, Fc = t["xc"], t["Fc"]
    inside = np.flatnonzero(Fc >= F_th)
    if len(inside) == 0:
        return dict(ahead_um=0.0, behind_um=0.0)
    i0, i1 = inside[0], inside[-1]

    def cross(ia, ib):
        return float(xc[ia] + (F_th - Fc[ia]) * (xc[ib] - xc[ia]) / (Fc[ib] - Fc[ia]))
    x0 = cross(i0 - 1, i0) if i0 > 0 else float(xc[0])
    x1 = cross(i1, i1 + 1) if i1 < len(xc) - 1 else float(xc[-1])
    # Eagar-Tsai's source moves toward +x: x1 > 0 is ahead of the beam's center
    return dict(ahead_um=round(x1 * 1e6, 1), behind_um=round(-x0 * 1e6, 1))


def junctions(path: pathlib.Path, bed: str, k: int = 0) -> dict:
    """Where marks meet end to end in layer k as handed over: (a) the two pieces of a hatch line cut at the foot
    of the perpendicular from the lens axis, which both end there; (b) contour runs, each starting where the one
    before it ends, on the same contour. Gaps (+) or overlaps (-) between the commanded ends, um."""
    prog = load_npz(path)
    cfg = Config().for_bed(bed)
    axis = np.asarray(backref.axis_xy(cfg.scan), float)
    turned, _n = backref.inward_program(prog, tuple(axis), cfg.backref.min_angle_deg)
    L = turned.layer(k)
    segs = L.segs
    hat = np.flatnonzero(L.kind == 0)
    foot_gaps = []
    ends = {}
    for i in hat:
        p0, p1 = segs[i, :2], segs[i, 2:]
        d = p1 - p0
        n = np.linalg.norm(d)
        if n < 1e-9:
            continue
        u = d / n
        foot = p0 + np.dot(axis - p0, u) * u
        if np.linalg.norm(p1 - foot) < 0.012:                   # this piece ends at its line's foot
            key = (round(float(foot[0]), 2), round(float(foot[1]), 2))
            ends.setdefault(key, []).append((i, p1, u))
    for key, lst in ends.items():
        if len(lst) == 2:
            (i, a, ua), (j, b, ub) = lst
            if np.dot(ua, ub) < -0.999:                         # head to head on one line
                foot_gaps.append(float(np.linalg.norm(a - b) * 1e3))
    seams = []
    con = np.flatnonzero(L.kind == 1)
    # contour runs: polylines of contour segments; a seam is a run whose start lies on the run before's last segment
    runs, cur = [], []
    for i in con:
        if cur and np.linalg.norm(segs[cur[-1], 2:] - segs[i, :2]) < 1e-6 and L.part[cur[-1]] == L.part[i]:
            cur.append(i)
        else:
            if cur:
                runs.append(cur)
            cur = [i]
    if cur:
        runs.append(cur)
    pairs = list(zip(runs[:-1], runs[1:]))
    by_part = {}
    for r in runs:
        by_part.setdefault(int(L.part[r[0]]), []).append(r)
    pairs += [(rs[-1], rs[0]) for rs in by_part.values() if len(rs) > 1]     # the seam that closes each contour
    for r0, r1 in pairs:
        if L.part[r0[0]] != L.part[r1[0]]:
            continue
        a, b = segs[r0[-1], :2], segs[r0[-1], 2:]
        q = segs[r1[0], :2]
        ab = b - a
        t = float(np.dot(q - a, ab) / max(np.dot(ab, ab), 1e-18))
        off = float(np.linalg.norm(a + t * ab - q))
        if 0.0 <= t <= 1.0 + 1e-6 and off < 0.003:
            seams.append(-float((1.0 - t) * np.linalg.norm(ab) * 1e3))   # overlap: negative gap
    return dict(foot_pairs=len(foot_gaps), foot_gap_um=([round(min(foot_gaps), 1), round(max(foot_gaps), 1)]
                                                         if foot_gaps else None),
                contour_runs=len(runs), seams=len(seams),
                seam_gap_um=([round(min(seams), 1), round(max(seams), 1)] if seams else None))


def seg_point_dist(pts: np.ndarray, segs: np.ndarray) -> np.ndarray:
    """For each point (n, 2), the distance to the nearest segment (m, 4)."""
    p0, d = segs[None, :, :2], segs[None, :, 2:] - segs[None, :, :2]
    L2 = np.maximum((d ** 2).sum(-1), 1e-18)
    t = np.clip(((pts[:, None, :] - p0) * d).sum(-1) / L2, 0.0, 1.0)
    q = p0 + t[..., None] * d
    return np.sqrt(((pts[:, None, :] - q) ** 2).sum(-1)).min(1)


def melted(pts: np.ndarray, segs: np.ndarray, kinds: np.ndarray, hw_um: dict, ahead_um: dict) -> np.ndarray:
    """Whether each point (n, 2 mm) lies in the melt the marks (m, 4 mm; each running p0 -> p1) leave: within the
    pool's half-width beside a mark; past a mark's end (where the gate goes off) inside the pool's front, an
    ellipse reaching ahead_um along the line and the half-width across; behind a hatch mark's start, nothing (the
    pool starts there). Contour segments join end to end (their ends are joints, not starts or stops)."""
    p0, d = segs[None, :, :2], segs[None, :, 2:] - segs[None, :, :2]
    L = np.sqrt(np.maximum((d ** 2).sum(-1), 1e-18))
    u = d / L[..., None]
    rel = pts[:, None, :] - p0
    along = (rel * u).sum(-1)                                   # mm from p0 along the mark
    side = np.abs(rel[..., 0] * u[..., 1] - rel[..., 1] * u[..., 0])
    hw = np.where(kinds[None, :] == 1, hw_um[1], hw_um[0]) / 1e3
    ah = np.where(kinds[None, :] == 1, ahead_um[1], ahead_um[0]) / 1e3
    beside = (along >= 0) & (along <= L) & (side <= hw)
    past = along - L
    front = (past > 0) & ((past / ah) ** 2 + (side / hw) ** 2 <= 1.0)
    joint = (kinds[None, :] == 1) & (np.hypot(np.minimum(along, 0) + np.maximum(past, 0), side) <= hw)
    return (beside | front | joint).any(1)


def dropped_cover(path: pathlib.Path, hw_um: dict, ahead_um: dict) -> dict:
    """The pieces scan_rules.turn_inward dropped under the floor (regenerated layer by layer from the program's own
    parts), and the share of their length that lies in the melt of the marks the layer kept (melted())."""
    prog = load_npz(path)
    meta = prog.meta
    parts = [SPG.Part(**q) for q in meta["parts"]]
    psets = {k: SPG.ParamSet(**v) for k, v in meta["psets"].items()}
    n_mm, cov_mm, count, worst_share = 0.0, 0.0, 0, 1.0
    for k in range(prog.n_layers):
        st = {}
        SPG.layer_vectors(parts, psets, k, controller=True, stats=st)
        dp = st.get("dropped_pieces", [])
        if not dp:
            continue
        lay = prog.layer(k)
        for (_k, x0, y0, x1, y1, _pi) in dp:
            Lp = math.hypot(x1 - x0, y1 - y0)
            n = max(2, int(math.ceil(Lp / 0.002)) + 1)
            t = np.linspace(0, 1, n)
            pts = np.c_[x0 + t * (x1 - x0), y0 + t * (y1 - y0)]
            m = melted(pts, lay.segs, lay.kind, hw_um, ahead_um)
            cov_mm += Lp * float(m.mean())
            worst_share = min(worst_share, float(m.mean()))
            n_mm += Lp
            count += 1
    return dict(pieces=count, length_mm=round(n_mm, 3), covered_share=(round(cov_mm / n_mm, 4) if n_mm else None),
                least_covered_piece_share=round(worst_share, 3))


def sky_ends_check(A: float, heat: dict) -> dict:
    """The ends with sky-writing: sky_ends.py's galvo model (out/sky_ends.json) gives how far each melt end lands
    from where it is commanded at the programs' setting; the pool's reach then says whether the two ends that meet
    at a foot, a contour seam or a hatch end at the contour leave a gap or melt twice, and the heat check above how
    much warmer the second pass is."""
    p = OUT / "sky_ends.json"
    sk = json.loads(p.read_text()) if p.exists() else None
    prog_sky = load_npz(OUT / "build_first_coupons_15mm.npz").meta.get("skywriting")
    end_err = 10.0                                              # um: sky_ends.py's criterion for every end
    rec = (sk or {}).get("recommended", {})
    if sk is not None and rec:
        end_err = float(rec.get("worst_abs_end_um", end_err)) if isinstance(rec.get("worst_abs_end_um"),
                                                                            (int, float)) else end_err
    hatch = pool_extent(MP.ALSI10MG, 255.0, 1.25, A, T_PLATE)
    contour = pool_extent(MP.ALSI10MG, 150.0, 0.8, A, T_PLATE)
    hW = MP.track(MP.ALSI10MG, 255.0, 1.25, A, T_PLATE, W0)["W_um"] / 2
    cW = MP.track(MP.ALSI10MG, 150.0, 0.8, A, T_PLATE, W0)["W_um"] / 2
    js = {k: junctions(f, b) for k, f, b in (("coupons, 30 mm", OUT / "build_first_coupons_15mm.npz", "d40"),
                                              ("coupons, 15 mm", K15 / "build_first_coupons_15mm.npz", "d40"),
                                              ("T3, 30 mm", OUT / "build_t3_two_bars_11mm.npz", "t3"),
                                              ("T3, 15 mm", K15 / "build_t3_three_bars_11mm.npz", "t3"))}
    out = dict(skywriting_in_the_programs=prog_sky, sky_ends_recommended=rec or None,
               end_error_um=end_err, pool_reach_um=dict(hatch=hatch, contour=contour),
               pool_half_width_um=dict(hatch=round(hW, 1), contour=round(cW, 1)), junctions=js)
    # (a) the foot: each piece's melt reaches `ahead` past its end; the two meet with the commanded gap g
    g = [j["foot_gap_um"] for j in js.values() if j["foot_gap_um"]]
    if g:
        gmax = max(x[1] for x in g) + 2 * end_err
        gmin = min(x[0] for x in g) - 2 * end_err
        out["foot"] = dict(commanded_gap_um=[min(x[0] for x in g), max(x[1] for x in g)],
                           melted_overlap_um=[round(2 * hatch["ahead_um"] - gmax, 1),
                                              round(2 * hatch["ahead_um"] - gmin, 1)],
                           gap=bool(2 * hatch["ahead_um"] - gmax <= 0))
    s_ = [j["seam_gap_um"] for j in js.values() if j["seam_gap_um"]]
    if s_:
        smax = max(x[1] for x in s_) + 2 * end_err
        smin = min(x[0] for x in s_) - 2 * end_err
        # run k's melt reaches `ahead` past its end; run k+1's starts at its start (no reach back at a start)
        out["contour_seam"] = dict(commanded_gap_um=[min(x[0] for x in s_), max(x[1] for x in s_)],
                                   melted_overlap_um=[round(contour["ahead_um"] - smax, 1),
                                                      round(contour["ahead_um"] - smin, 1)],
                                   gap=bool(contour["ahead_um"] - smax <= 0))
    # (c) a hatch line's ends against the contour's pool: the hatch stops contour_offset + hatch_offset in from the
    # outline (0.14 mm), the contour's line is contour_offset in (0.08 mm) and its pool +-cW about it. At a line's
    # start the hatch melt begins where the gate goes on (no reach back); at its end it reaches `ahead` past it.
    ps = SPG.PSETS["nominal"]
    lo, hi = ps.contour_offset - cW / 1e3, ps.contour_offset + cW / 1e3
    h_end = ps.contour_offset + ps.hatch_offset
    start_overlap = [round((hi - (h_end + end_err / 1e3)) * 1e3, 1), round((hi - (h_end - end_err / 1e3)) * 1e3, 1)]
    end_overlap = [round(x + hatch["ahead_um"], 1) for x in start_overlap]
    out["hatch_end_at_the_contour"] = dict(hatch_end_from_outline_mm=[round(h_end - end_err / 1e3, 3),
                                                                      round(h_end + end_err / 1e3, 3)],
                                           contour_pool_from_outline_mm=[round(lo, 3), round(hi, 3)],
                                           overlap_at_a_start_um=start_overlap, overlap_at_an_end_um=end_overlap,
                                           gap=bool(start_overlap[0] <= 0))
    # the pieces dropped under the floor: inside the melt of what the layer kept?
    out["dropped_pieces"] = {k: dropped_cover(f, {0: hW, 1: cW}, {0: hatch["ahead_um"], 1: contour["ahead_um"]})
                             for k, f in
                             (("coupons, 30 mm", OUT / "build_first_coupons_15mm.npz"),
                              ("coupons, 15 mm", K15 / "build_first_coupons_15mm.npz"))}
    # the second pass's heat (from the heat check): the coupons' hottest hatch end, T3's contour-run starts
    hc = heat.get("coupons", {}).get("after30", {}).get("hatch", {})
    ct = heat.get("t3", {}).get("after30", {}).get("contour", {})
    out["second_pass_heat"] = dict(coupons_hatch_hottest=hc.get("hottest"), coupons_hatch_Ke_max=hc.get("Ke_max"),
                                   t3_contour_dT_max=ct.get("dT_max"), t3_contour_Ke_max=ct.get("Ke_max"))
    return out


# ---------------------------------------------------------------------------------------------------- figure
def figure(heat: dict):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    COL = {"before": "#9c9c9c", "after30": "#257de0", "after15": "#00b894"}
    LAB = {"before": f"before ({BASE}), as handed over", "after30": f"after, {KEEPOUT_MM:g} mm keep-out",
           "after15": "after, 15 mm keep-out"}
    keys = [c[0] for c in CASES]
    fig, axs = plt.subplots(1, len(keys), figsize=(15.0, 4.6))
    fig.subplots_adjust(left=0.05, right=0.99, top=0.80, bottom=0.2, wspace=0.25)
    for ax, key in zip(axs, keys):
        label = [c[1] for c in CASES if c[0] == key][0]
        # before last and dashed: handed over, the old coupons and T3 are the same lines as the 15 mm programs
        for which in ("after30", "after15", "before"):
            if which not in heat[key]:
                continue
            dT = np.sort([r["dT_max"] for r in heat[key][which]["rows"] if r["kind"] == 0])
            if len(dT) == 0:
                continue
            ax.step(dT, np.arange(1, len(dT) + 1) / len(dT), where="post", color=COL[which], lw=2,
                    ls=(0, (3, 2)) if which == "before" else "-", label=LAB[which])
        mat = MP.ALSI10MG if key in ("coupons", "t3") else MP.AL6061
        T0p = T_PLATE if key in ("coupons", "t3") else 25.0
        ax.set_title(label, fontsize=9, loc="left", color="#191919")
        ax.set_xlabel("rise from the lines before it, hottest of start / middle / end (K)", fontsize=7.5,
                      color="#666666")
        ax.tick_params(labelsize=7, colors="#666666")
        ax.grid(color="#e6e6e6", lw=0.6)
        ax.set_ylim(0, 1.02)
        for s in ax.spines.values():
            s.set_color("#c8c8c8")
        if key in ("coupons", "t3"):
            # the rise at which Gan's Ke reaches the transition (12): for the 1.25 m/s hatch, and for coupon C's
            # 1.0 m/s set, which starts nearer it
            sets = [(1.25, "1.25 m/s")] + ([(1.0, "C's 1.0 m/s")] if key == "coupons" else [])
            for v_m_s, name in sets:
                Ke0 = float(MP.keyhole_number(mat, 255.0, v_m_s, absorptivity(), T0p, W0))
                dT12 = (mat.T_liq - T0p) * (1 - Ke0 / MP.KE_COND)
                ax.axvline(dT12, color="#191919", lw=0.8, ls=(0, (4, 3)))
                ax.text(dT12, 0.04, f" Ke 12 at +{dT12:.0f} K ({name})", fontsize=7, color="#191919", rotation=90,
                        va="bottom")
    axs[0].set_ylabel("share of hatch lines", fontsize=8, color="#666666")
    h, l_ = axs[0].get_legend_handles_labels()
    fig.legend(h, l_, loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.suptitle("Heat between lines: how much warmer each hatch line starts, runs and ends than the plate",
                 fontsize=11, x=0.01, ha="left", color="#191919")
    fig.savefig(IMG / "print-checks.png", dpi=150)
    plt.close(fig)


def main() -> int:
    t0 = time.time()
    A = absorptivity()
    heat, summary = {}, {}
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        for key, label, bed, mat, T0p, bf, a30, a15 in CASES:
            heat[key], summary[key] = {}, {}
            for which, p in (("before", before_file(bf, tmp)), ("after30", a30), ("after15", a15)):
                if p is None:
                    continue
                prog = load_npz(p)
                res = heat_and_pools(prog, bed, mat, T0p, A, spacing=not key.startswith("rung"))
                heat[key][which] = res
                summary[key][which] = summarize(res, T0p)
                h = summary[key][which].get("hatch", {})
                print(f"{label} {which}: {summary[key][which]['runs']} runs; hatch rise median "
                      f"{h.get('dT_median')} K, p95 {h.get('dT_p95')} K, max {h.get('dT_max')} K; Ke "
                      f"{h.get('Ke_min')}-{h.get('Ke_max')}; Tang max {h.get('tang_max')} "
                      f"({time.time() - t0:.0f} s)", flush=True)
    gp = gas_and_powder()
    ends = sky_ends_check(A, summary)
    out = dict(A=A, w0_um=W0 * 1e6, plate_C=dict(coupons=T_PLATE, t3=T_PLATE, rungs=25.0), layer_um=LAYER_UM,
               criteria=dict(KE_COND=MP.KE_COND, KE_TH=MP.KE_TH, KING_TH=MP.KING_TH, tang="<= 1"),
               heat_between_lines=summary, gas_and_powder=gp, ends=ends)
    (OUT / "print_checks.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    figure(heat)
    print(json.dumps(dict(gas_and_powder=gp), indent=1)[:3000])
    print(f"done in {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
