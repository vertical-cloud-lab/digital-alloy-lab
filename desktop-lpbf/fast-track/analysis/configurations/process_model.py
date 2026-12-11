"""Process window per laser for the configuration comparison (PR 294, 2026-12-11): the model.

It reuses process/meltpool.py unchanged (Eagar-Tsai with constant properties; King's normalized enthalpy, Gan's keyhole
number, Tang's lack-of-fusion sum, the L/W balling test) and adds 316L, the per-laser spot, a best-point search and
the build-time scaling of sourcing/power_120v_check.py.

Rules (the "margin rule"; they are the round-2 margins of process/README.md section 2.2 and of power_120v_check.py)
  keyhole bound        King's normalized enthalpy = 30 (King et al. 2014, measured on 316L)
  lack-of-fusion bound Tang's sum (H/W)^2 + (t/D)^2 = 1 (Tang, Pistorius and Beuth 2017)
  balling bound        L/W = pi (Yadroitsev et al. 2010), reported, see README for 316L
  usable window        King <= 22.5 (0.75 of the threshold) and a hatch of at least 0.05 mm that keeps Tang's sum
                       <= 0.45, at speeds from 0.30 m/s to the scan head's 1.25 m/s and powers up to the laser's rating
  best point           the fastest v x hatch in that window, with the hatch that puts Tang's sum at 0.45

Pool tables are cached under /tmp/cfg-process/cache (one pool takes 0.15 s; a rerun reads the cache).
Units: SI inside meltpool; here W, m/s, um, C.
"""
from __future__ import annotations

import hashlib
import math
import os
import pathlib
import pickle
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
sys.path.insert(0, str(FT / "process"))
import meltpool as mp  # noqa: E402

CACHE = pathlib.Path(os.environ.get("CFG_PROCESS_CACHE", "/tmp/cfg-process/cache"))

# ----------------------------------------------------------------------------------------------------------------
# Materials
# ----------------------------------------------------------------------------------------------------------------
# 316L: constant effective properties for Eagar-Tsai. Density 7.98 g/cm3 is the full density Kamath et al. 2014 use
# (section 3.1.1). The others are rounded handbook-level values for AISI 316/316L between the hot solid and the
# liquid (conductivity rises from about 15 W/m K at room temperature to about 30 near the solidus; specific heat
# from about 0.5 to 0.7-0.8 J/g K): ASSUMPTIONS, not re-read from a source in this run. The absorptivity is then
# fitted to Kamath's measured track widths with these values, so it absorbs part of their error.
SS316L = mp.Material("316L", 7980.0, 600.0, 25.0, 1385.0, 1450.0, 2800.0, 2.7e5,
                     "rho: Kamath 2014 full density; cp, k, solidus, liquidus: rounded handbook-level values (assumed)")
ALSI10MG = mp.ALSI10MG
MATS = {"AlSi10Mg": ALSI10MG, "316L": SS316L}

A_ALSI10MG = 0.20          # process/README.md 2.1: 0.199 fitted to 15 published tracks; power_120v_check.py uses 0.20
KING_TH = mp.KING_TH       # 30
KING_MARGIN = 0.75 * KING_TH   # 22.5
TANG_MARGIN = 0.45
H_MIN_UM = 50.0            # narrowest hatch counted as usable, mm 0.05 (power_120v_check.py's floor)
V_CAP = 1.25               # m/s: hurrySCAN 25 marks at 1.27 m/s with f = 254.4 mm; the repo's sets stop at 1.25
V_MIN = 0.30
T_PLATE = 200.0            # C, FT-1's plate set point
LAYER_UM = 30.0
H_REF_UM = 100.0           # the round-2 hatch
P_REF, V_REF = 255.0, 1.25

V_OPT = np.round(np.arange(V_MIN, V_CAP + 1e-9, 0.05), 3)                 # 20 speeds, the search grid
V_MAP = np.round(np.concatenate([np.arange(0.15, 1.2501, 0.05), np.arange(1.35, 2.5001, 0.10)]), 3)

# Kamath et al. 2014, Table 3 (doi:10.1007/s00170-014-5954-9; OSTI 1116929): 316L single tracks on a Concept Laser M2,
# D4sigma 54 um, one 30 um powder layer on a tilted plate. (P W, v m/s, width um, depth below the substrate um)
KAMATH_TRACKS = [(400, 1.8, 112, 105), (400, 1.5, 103, 119), (400, 1.2, 83, 182), (300, 1.8, 94, 65),
                 (300, 1.5, 83, 94), (300, 1.2, 111, 114), (300, 0.8, 118, 175), (200, 1.5, 84, 57),
                 (200, 1.2, 104, 68), (200, 0.8, 123, 116), (200, 0.5, 121, 195), (150, 1.2, 79, 30),
                 (150, 0.8, 109, 67), (150, 0.5, 115, 120)]
KAMATH_W0 = 27e-6          # m, 1/e2 radius for D4sigma = 54 um
KAMATH_T0 = 25.0           # C: no plate heating is reported; assumed
KAMATH_HATCH_UM = 105.0    # 0.70 x the 150 um track width (their A1), 30 um layers
# Kamath Table 4: Archimedes porosity (%) of pillars, LPW powder (P W, v m/s, porosity %)
KAMATH_PILLARS = [(200, 1.6, 2.22), (250, 1.5, 0.83), (250, 1.6, 0.87), (250, 1.8, 1.29), (300, 1.7, 0.80),
                  (300, 1.8, 0.59), (300, 1.9, 1.10), (400, 1.9, 0.78)]

# Builds, from process/README.md (the figures power_120v_check.py scales): list time and recoat a layer, the laser
# energy a layer at the 255 W set, layers of 30 um.
BUILDS = {
    "ft1_first_build": dict(label="FT-1 (Ø40) first build, 3 x 10 mm + 2 x 5 mm cubes, 10 mm tall", list_s=3.40,
                            recoat_s=3.07, E_J=746.0, layers=333, height_mm=10.0),
    "t3_three_bars": dict(label="FT-1T3 three tensile-bar blanks, 11 mm tall", list_s=34.3, recoat_s=5.6, E_J=8321.0,
                          layers=366, height_mm=11.0),
}
RATE_REF = V_REF * H_REF_UM          # 125 mm2/s


# ----------------------------------------------------------------------------------------------------------------
# Pools with a disk cache
# ----------------------------------------------------------------------------------------------------------------
_MEM: dict = {}
_DIRTY: set = set()


def _fkey(mat, w0):
    h = hashlib.md5(f"{mat.rho}|{mat.cp}|{mat.k}".encode()).hexdigest()[:8]
    return f"{mat.name}_{h}_{round(w0 * 1e9)}"


def _load(mat, w0):
    fk = _fkey(mat, w0)
    if fk not in _MEM:
        p = CACHE / f"{fk}.pkl"
        _MEM[fk] = pickle.loads(p.read_bytes()) if p.exists() else {}
    return _MEM[fk]


def flush():
    CACHE.mkdir(parents=True, exist_ok=True)
    for fk in list(_DIRTY):
        tmp = CACHE / f"{fk}.pkl.tmp"
        tmp.write_bytes(pickle.dumps(_MEM[fk]))
        tmp.replace(CACHE / f"{fk}.pkl")
    _DIRTY.clear()


_POOLS: dict = {}


def pool(mat, w0, v):
    key = (_fkey(mat, w0), round(v * 1e4))
    if key not in _POOLS:
        pl = mp.Pool(mat, w0, v)
        store = _load(mat, w0)
        if key[1] in store:
            pl._tab = store[key[1]]
        else:
            store[key[1]] = pl.tables()
            _DIRTY.add(key[0])
        _POOLS[key] = pl
    return _POOLS[key]


def dims(mat, w0, v, P, A, T0):
    """(W, D, L) in um."""
    W, D, L = pool(mat, w0, v).dims((mat.T_liq - T0) / (A * P))
    return W * 1e6, D * 1e6, L * 1e6


def king(mat, P, v, A, w0):
    return float(mp.king_enthalpy(mat, P, v, A, w0))


def p_at_king(mat, v, A, w0, nh):
    """Power (W) at which King's normalized enthalpy equals nh."""
    return nh / king(mat, 1.0, v, A, w0)


def ke(mat, P, v, A, T0, w0):
    return float(mp.keyhole_number(mat, P, v, A, T0, w0))


def tang(W, D, H, t):
    return (H / W) ** 2 + (t / D) ** 2 if W > 0 and D > 0 else float("inf")


def hatch_allowed(W, D, t_um, tang_max=TANG_MARGIN):
    """Widest hatch (um) that keeps Tang's sum at tang_max; 0 if the pool is too shallow for the layer."""
    if D <= 0 or W <= 0:
        return 0.0
    r = tang_max - (t_um / D) ** 2
    return W * math.sqrt(r) if r > 0 else 0.0


def _bisect(f, lo, hi, n=28):
    """Smallest P in [lo, hi] with f(P) true, f monotone (false below, true above). nan if f(hi) is false."""
    if not f(hi):
        return float("nan")
    if f(lo):
        return lo
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if f(mid):
            hi = mid
        else:
            lo = mid
    return hi


def p_lof(mat, w0, v, A, T0, t_um, hatch_um, tang_max=1.0, lo=20.0, hi=1500.0):
    """Lowest power (W) at which Tang's sum for this hatch and layer is <= tang_max."""
    def ok(P):
        W, D, _ = dims(mat, w0, v, P, A, T0)
        return tang(W, D, hatch_um, t_um) <= tang_max
    return _bisect(ok, lo, hi)


def grid(mat, w0, A, T0, P_grid, v_grid):
    nP, nv = len(P_grid), len(v_grid)
    W, D, L = (np.zeros((nP, nv)) for _ in range(3))
    for j, v in enumerate(v_grid):
        pl = pool(mat, w0, float(v))
        for i, P in enumerate(P_grid):
            w, d, l = pl.dims((mat.T_liq - T0) / (A * P))
            W[i, j], D[i, j], L[i, j] = w * 1e6, d * 1e6, l * 1e6
    PP, VV = np.meshgrid(P_grid, v_grid, indexing="ij")
    NH = mp.king_enthalpy(mat, PP, VV, A, w0)
    return dict(P=np.asarray(P_grid, float), v=np.asarray(v_grid, float), W=W, D=D, L=L, NH=NH)


# ----------------------------------------------------------------------------------------------------------------
# Best point and window
# ----------------------------------------------------------------------------------------------------------------
def point(mat, w0, A, T0, P, v, t_um, tang_max=TANG_MARGIN, hatch_um=None):
    W, D, L = dims(mat, w0, v, P, A, T0)
    H = hatch_allowed(W, D, t_um, tang_max) if hatch_um is None else hatch_um
    return dict(P_W=float(P), v_m_s=float(v), hatch_um=float(H), layer_um=float(t_um), W_um=W, D_um=D, L_um=L,
                LW=(L / W if W > 0 else float("inf")), king=king(mat, P, v, A, w0), Ke=ke(mat, P, v, A, T0, w0),
                tang=tang(W, D, H, t_um) if H > 0 else float("inf"),
                area_rate_mm2_s=float(v * H), build_rate_mm3_s=float(v * H * t_um * 1e-3),
                build_rate_cm3_h=float(v * H * t_um * 1e-3 * 3.6),
                Ev_J_mm3=(P / (v * H * t_um * 1e-3) if H > 0 else float("inf")))


def best_point(mat, w0, A, T0, P_cap, t_um=LAYER_UM, king_max=KING_MARGIN, tang_max=TANG_MARGIN, h_min=H_MIN_UM,
               v_grid=V_OPT, balling=False):
    """Fastest v x hatch with King <= king_max, Tang = tang_max, hatch >= h_min, P <= P_cap. At each speed the
    highest allowed power gives the largest pool and so the widest hatch. None if nothing qualifies."""
    best = None
    for v in v_grid:
        v = float(v)
        Pk = p_at_king(mat, v, A, w0, king_max)
        P = min(P_cap, Pk)
        r = point(mat, w0, A, T0, P, v, t_um, tang_max)
        if r["hatch_um"] < h_min:
            continue
        if balling and r["LW"] > math.pi:
            continue
        if best is None or r["area_rate_mm2_s"] > best["area_rate_mm2_s"] * (1 + 1e-9):
            r["limited_by"] = ("laser power" if P_cap < Pk else "keyhole margin")
            r["P_king_margin_W"] = Pk
            best = r
    if best is not None and abs(best["v_m_s"] - float(v_grid[-1])) < 1e-9:
        best["limited_by"] += " and scan-head speed"
    return best


def window(mat, w0, A, T0, P_cap, t_um=LAYER_UM, king_max=KING_MARGIN, tang_max=TANG_MARGIN, h_min=H_MIN_UM,
           v_grid=V_OPT):
    """The usable window's edges against speed: P_lo (a hatch of h_min just keeps Tang's sum at tang_max) and
    P_hi = min(P_cap, King = king_max). Area in W m/s by the trapezoid rule."""
    lo, hi = [], []
    for v in v_grid:
        v = float(v)
        lo.append(p_lof(mat, w0, v, A, T0, t_um, h_min, tang_max))
        hi.append(min(P_cap, p_at_king(mat, v, A, w0, king_max)))
    lo, hi = np.array(lo), np.array(hi)
    width = np.where(np.isfinite(lo), np.maximum(hi - lo, 0.0), 0.0)
    area = float(np.trapezoid(width, v_grid))
    open_ = width > 0
    return dict(v=np.asarray(v_grid, float), P_lo=lo, P_hi=hi, width=width, area_W_m_s=area,
                v_open_min=float(v_grid[open_][0]) if open_.any() else float("nan"),
                v_open_max=float(v_grid[open_][-1]) if open_.any() else float("nan"))


def quantized_set(mat, w0, A, T0, P_cap, t_um=LAYER_UM, king_max=KING_MARGIN, tang_max=TANG_MARGIN, h_cap=0.12):
    """power_120v_check.py's search, unchanged: power in 5 W steps up to the cap, speed 0.30-1.25 m/s in 0.05 steps,
    the widest hatch in 0.01 mm steps (0.05-0.12 mm) with Tang <= 0.45, King <= 22.5; the fastest v x hatch."""
    best = None
    for P in [float(x) for x in range(100, int(P_cap) + 1, 5)]:
        for v in V_OPT:
            v = float(v)
            kg = king(mat, P, v, A, w0)
            if kg > king_max:
                continue
            W, D, L = dims(mat, w0, v, P, A, T0)
            if D <= t_um / math.sqrt(tang_max):
                continue
            h = math.floor(W * math.sqrt(tang_max - (t_um / D) ** 2) / 10 + 1e-9) / 100.0
            h = min(h, h_cap)
            if h < 0.05:
                continue
            rate = v * h
            if best is None or rate > best["rate"] + 1e-12:
                best = dict(P_W=P, v_m_s=round(v, 2), hatch_mm=h, W_um=W, D_um=D, king=kg, rate=rate,
                            tang=tang(W, D, h * 1e3, t_um), Ev_J_mm3=P / (v * 1e3 * h * t_um * 1e-3),
                            area_rate_vs_ref=rate / (V_REF * H_REF_UM * 1e-3))
    return best


def build_times(area_rate_mm2_s, layer_um=LAYER_UM):
    """Scale each build's laser-on time by the area rate (power_120v_check.py's method) and the layer count by the
    layer thickness; jumps, delays and the recoat a layer stay as the repo has them."""
    out = {}
    for key, b in BUILDS.items():
        on_ref = b["E_J"] / P_REF                    # s of laser-on a layer at the 255 W set (125 mm2/s)
        overhead = b["list_s"] - on_ref
        layers = int(math.ceil(b["layers"] * LAYER_UM / layer_um - 1e-9))
        lst = on_ref * RATE_REF / area_rate_mm2_s + overhead
        out[key] = dict(list_s_layer=lst, layers=layers, scan_h=lst * layers / 3600.0, recoat_s_layer=b["recoat_s"],
                        recoat_h=b["recoat_s"] * layers / 3600.0, build_no_dwell_h=(lst + b["recoat_s"]) * layers / 3600.0)
    return out


# ----------------------------------------------------------------------------------------------------------------
# 316L calibration against Kamath et al. 2014
# ----------------------------------------------------------------------------------------------------------------
def calibrate_316l(mat=SS316L):
    from scipy.optimize import minimize_scalar

    def cost(A, rows):
        return sum(math.log(dims(mat, KAMATH_W0, v, P, A, KAMATH_T0)[0] / W) ** 2 for (P, v, W, d) in rows)
    out = {}
    cond = [r for r in KAMATH_TRACKS if r[3] / r[2] < 0.8]          # depth/width < 0.8: conduction or transition
    for name, rows in (("all 14 tracks", KAMATH_TRACKS), ("the 5 tracks with depth/width < 0.8", cond)):
        r = minimize_scalar(lambda A: cost(A, rows), bounds=(0.1, 0.95), method="bounded", options=dict(xatol=1e-4))
        out[name] = dict(A=float(r.x), rms_log_width=math.sqrt(r.fun / len(rows)), n=len(rows))
    return out


def kamath_table(A, mat=SS316L):
    rows = []
    for (P, v, W, d) in KAMATH_TRACKS:
        w, dm, l = dims(mat, KAMATH_W0, v, P, A, KAMATH_T0)
        rows.append(dict(P_W=P, v_m_s=v, W_meas_um=W, D_meas_um=d, W_model_um=w, D_model_um=dm,
                         aspect_meas=d / W, king=king(mat, P, v, A, KAMATH_W0), Ke=ke(mat, P, v, A, KAMATH_T0, KAMATH_W0)))
    return rows


def kamath_pillars(A, mat=SS316L):
    rows = []
    for (P, v, por) in KAMATH_PILLARS:
        w, dm, l = dims(mat, KAMATH_W0, v, P, A, KAMATH_T0)
        rows.append(dict(P_W=P, v_m_s=v, porosity_pct=por, W_model_um=w, D_model_um=dm,
                         tang_model=tang(w, dm, KAMATH_HATCH_UM, 30.0), king=king(mat, P, v, A, KAMATH_W0)))
    return rows
