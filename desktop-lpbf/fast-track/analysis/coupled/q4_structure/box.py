"""Q4: where the scattered laser light goes in FT-1T3's box, and the lid's, walls' and gas's temperatures it sets.

The bed absorbs A of the delivered beam; the rest, (1 - A) x 210.7 W layer-mean at the 300 W AlSi10Mg set (8,329 J a
layer, 39.5 s layers, no dwell), leaves the bed as light. The bed is taken as Lambertian (diffuse powder; a melt pool's
specular share would put more of it on the slide and the lid, so the lid's number is the low side). First bounce:
Monte Carlo rays from the three bars against the box's inside (gcfd's frame, mm: the powder plane z = 0, the lid's
underside z = 148, the walls x = +-201.3, y = +-150.5; the nozzle and collector bodies as boxes; the cover slide
Ø101.6 at z = 130 and the window's Ø100 opening at z = 147). Rays through the slide and window leave (to the beam tube,
the f-theta and the head's water-cooled aperture). After the first hit the reflected light is a diffuse pool that every
surface absorbs in proportion to (absorptance x area), with the window's opening as a hole: the integrating-cavity
result. Absorptance at 1,070 nm: 304 stainless 0.35 (0.25-0.5: clean to sooted), 6061 0.15, the bed A.

Walls: each face of the box (lid, nozzle side y-, collector side y+, the two x sides, the floor) is one node. Heat in:
the light it absorbs, and the gas's convection (from the CFD, gas_case's walls). Heat out: natural convection and
radiation to the 25 C room outside (vertical faces 1.42 (dT/L)^0.25, the lid 1.32 (dT/L)^0.25 (hot face up),
emissivity 0.2 for brushed 304, 0.9 painted), the floor to the frame's base through its standoffs (5 W/m2K, estimate).
The 1.9 mm walls carry little heat sideways (k t = 0.03 W/K), so the nodes are not joined.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import params as P  # noqa: E402

SIGMA = 5.670374e-8
BOX = dict(x=201.3, y=150.5, zt=148.0, zf=-62.8)          # mm; zf: the box's floor below the powder plane (210.8 deep)
SLIDE = dict(z=130.0, r=50.8)
WINDOW = dict(z=147.0, r=50.0)
NOZ = dict(x=(-67.5, 67.5), y=(-60.5, -32.5), z=(0.0, 16.0))
COL = dict(x=(-67.5, 67.5), y=(32.5, 52.5), z=(0.0, 17.0))
BARS = ((-52.0, 52.0, -22.5, -9.5), (-52.0, 52.0, -6.5, 6.5), (-52.0, 52.0, 9.5, 22.5))
P_DEL_LAYER_MEAN = 8329.0 / (4.03 * 3600 / 367)            # W delivered to the bed, layer mean (no dwell)
T_ROOM = 25.0


def _ray_box(o, d, lo, hi):
    """Slab test: entry distance of rays o + t d into the box [lo, hi] (inf where missed)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        t1 = (np.array(lo) - o) / d
        t2 = (np.array(hi) - o) / d
    tmin = np.nanmax(np.minimum(t1, t2), axis=1)
    tmax = np.nanmin(np.maximum(t1, t2), axis=1)
    hit = (tmax >= np.maximum(tmin, 0.0)) & (tmin > 1e-9)
    return np.where(hit, tmin, np.inf)


def first_bounce(n=400_000, seed=1):
    """Fractions of the bed's Lambertian light that first meet each surface (window/slide = leaves the box)."""
    rng = np.random.default_rng(seed)
    areas = np.array([(x1 - x0) * (y1 - y0) for x0, x1, y0, y1 in BARS])
    k = rng.choice(len(BARS), size=n, p=areas / areas.sum())
    b = np.array(BARS)[k]
    o = np.c_[rng.uniform(b[:, 0], b[:, 1]), rng.uniform(b[:, 2], b[:, 3]), np.full(n, 1e-6)]
    u1, u2 = rng.random(n), rng.random(n)
    r, ph = np.sqrt(u1), 2 * np.pi * u2
    d = np.c_[r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - u1)]
    t = {}
    # the slide's plane (z = 130) inside its radius: the light goes up through slide and window and leaves
    ts = (SLIDE["z"] - o[:, 2]) / d[:, 2]
    ps = o + ts[:, None] * d
    t["window"] = np.where(np.hypot(ps[:, 0], ps[:, 1]) <= SLIDE["r"], ts, np.inf)
    tl = (BOX["zt"] - o[:, 2]) / d[:, 2]
    t["lid"] = tl
    with np.errstate(divide="ignore"):
        t["x_side"] = np.where(d[:, 0] != 0, (np.sign(d[:, 0]) * BOX["x"] - o[:, 0]) / d[:, 0], np.inf)
        t["y_noz"] = np.where(d[:, 1] < 0, (-BOX["y"] - o[:, 1]) / d[:, 1], np.inf)
        t["y_col"] = np.where(d[:, 1] > 0, (BOX["y"] - o[:, 1]) / d[:, 1], np.inf)
    t["nozzle"] = _ray_box(o, d, (NOZ["x"][0], NOZ["y"][0], NOZ["z"][0]), (NOZ["x"][1], NOZ["y"][1], NOZ["z"][1]))
    t["collector"] = _ray_box(o, d, (COL["x"][0], COL["y"][0], COL["z"][0]), (COL["x"][1], COL["y"][1], COL["z"][1]))
    names = list(t)
    T = np.vstack([t[k] for k in names]).T
    T[T <= 0] = np.inf
    first = np.argmin(T, axis=1)
    frac = {k: float(np.mean(first == i)) for i, k in enumerate(names)}
    return frac


def cavity(A_bed=0.45, a_ss=0.35, a_al=0.15, fb=None, t_optics=0.95):
    """Fractions of the bed's reflected light absorbed by each surface (and leaving through the window)."""
    fb = fb or first_bounce()
    X, Y, H, F = 2 * BOX["x"] * 1e-3, 2 * BOX["y"] * 1e-3, BOX["zt"] * 1e-3, -BOX["zf"] * 1e-3
    S = {"lid": (X * Y - math.pi * (WINDOW["r"] * 1e-3) ** 2, a_ss),
         "x_side": (2 * Y * (H + F), a_ss), "y_noz": (X * (H + F), a_ss), "y_col": (X * (H + F), a_ss),
         "floor": (X * Y - 0.136 * 0.091, a_ss),
         "nozzle": (2 * 0.135 * 0.016 + 0.135 * 0.028, a_al), "collector": (2 * 0.135 * 0.017 + 0.135 * 0.020, a_al),
         "bed": (0.136 * 0.091, A_bed)}
    hole = math.pi * (WINDOW["r"] * 1e-3) ** 2
    absorbed = {k: 0.0 for k in S}
    absorbed["window"] = fb.get("window", 0.0) * t_optics   # first pass through slide and window leaves
    pool = fb.get("window", 0.0) * (1 - t_optics)           # the slide's and window's reflections fall back
    for k, f in fb.items():
        if k == "window":
            continue
        a = S[k][1]
        absorbed[k] += f * a
        pool += f * (1 - a)
    den = sum(A * a for A, a in S.values()) + hole
    for k, (A, a) in S.items():
        absorbed[k] += pool * A * a / den
    absorbed["window"] += pool * hole / den
    return absorbed, {k: v[0] for k, v in S.items()}


def h_out(dT, face, eps=0.2, T=T_ROOM, h_fan=0.0):
    """Outside film coefficient (W/m2K): natural convection (laminar plates), combined with the box fan's forced
    convection h_fan as (h_nat^3 + h_fan^3)^(1/3) (Churchill's mixed-convection rule), plus linearized radiation."""
    dT = max(dT, 0.1)
    if face == "lid":
        hc = 1.32 * (dT / 0.086) ** 0.25
    elif face == "floor":
        return 5.0
    else:
        hc = 1.42 * (dT / 0.211) ** 0.25
    hc = (hc ** 3 + h_fan ** 3) ** (1.0 / 3.0)
    Tm = T + 273.15 + dT / 2
    return hc + 4 * eps * SIGMA * Tm ** 3


def walls(A_bed=0.45, a_ss=0.35, eps_out=0.2, gas=None, P_layer=None, fb=None, h_fan=0.0):
    """Steady wall temperatures. gas: {face: (h_in W/m2K, T_gas C)} on the inside (default: the CFD's 45 C box, 3)."""
    Pd = P_DEL_LAYER_MEAN if P_layer is None else P_layer
    Qr = (1 - A_bed) * Pd
    ab, area = cavity(A_bed, a_ss, fb=fb)
    gas = gas or {}
    out = dict(A=A_bed, a_ss=a_ss, eps_out=eps_out, reflected_W=Qr, light_W={k: Qr * v for k, v in ab.items()})
    Tw = {}
    for face in ("lid", "x_side", "y_noz", "y_col", "floor"):
        Q = Qr * ab[face]
        A = area[face]
        hi, Tg = gas.get(face, (3.0, 45.0))
        T = T_ROOM + 10.0
        for _ in range(50):
            ho = h_out(T - T_ROOM, face, eps_out, h_fan=h_fan)
            T_new = (Q + hi * A * Tg + ho * A * T_ROOM) / (hi * A + ho * A)
            if abs(T_new - T) < 1e-4:
                break
            T = T_new
        Tw[face] = T
        out[f"{face}_h_out"] = ho
    out["T_C"] = Tw
    return out


# The design's 120 mm box fan (fast-track README, "Put a fan on the box"): about 2 m/s across a 0.3-0.4 m face gives a
# laminar flat-plate h of about 9 W/m2K. ftctl's dwell stretches the build (Q1: 4.0 -> 8.3 / 10.5 h at A 0.45 / 0.6),
# which cuts the time-mean light by the same factor (the walls' time constant, about 10 min, is many layers).
H_FAN = 9.0
DWELL_DUTY = {0.3: 4.03 / 5.75, 0.45: 4.03 / 8.14, 0.6: 4.03 / 10.31}     # Q1 two-way build hours with the 5 K dwell


def fan_dwell(gas=None):
    """Wall temperatures with and without the fan, at the planned duty and at ftctl's dwell duty."""
    fb = first_bounce()
    rows = []
    for A in (0.3, 0.45, 0.6):
        for eps in (0.2, 0.9):
            for fan in (0.0, H_FAN):
                for duty, lab in ((1.0, "planned duty"), (DWELL_DUTY[A], "ftctl's dwell")):
                    r = walls(A, 0.35, eps, gas=gas, P_layer=P_DEL_LAYER_MEAN * duty, fb=fb, h_fan=fan)
                    rows.append(dict(A=A, eps_out=eps, h_fan=fan, duty=duty, duty_label=lab,
                                     T_C={k: round(v, 2) for k, v in r["T_C"].items()}))
    return rows


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "fan":
    import json as _j
    g2 = None
    pth = HERE.parent / "out/q4" / "box_cfd_A0.45_a0.35_e0.2.json"
    if pth.exists():
        last = [h for h in _j.loads(pth.read_text()) if h.get("wall_groups")][-1]["wall_groups"]
        g2 = {k: (max(v["h"] or 1.9, 0.5), v["T_gas_near_C"]) for k, v in last.items()}
        g2["floor"] = (1.0, 40.0)
    rows = fan_dwell(g2)
    (HERE.parent / "out/q4" / "box_fan_dwell.json").write_text(_j.dumps(dict(rows=rows, h_fan=H_FAN, dwell_duty=DWELL_DUTY,
        gas_side="two-way (box_cfd pass 2)" if g2 else "default"), indent=1))
    for r in rows:
        print(r["A"], r["eps_out"], r["h_fan"], r["duty_label"], r["T_C"])
elif __name__ == "__main__":
    fb = first_bounce()
    print("first bounce", json.dumps({k: round(v, 4) for k, v in fb.items()}))
    rows = []
    for A in (0.3, 0.45, 0.6):
        for a_ss in (0.25, 0.35, 0.5):
            for eps in (0.2, 0.9):
                r = walls(A, a_ss, eps, fb=fb)
                rows.append(r)
                print(A, a_ss, eps, round(r["reflected_W"], 1), {k: round(v, 1) for k, v in r["light_W"].items()},
                      {k: round(v, 1) for k, v in r["T_C"].items()})
    o = HERE.parent / "out/q4"
    o.mkdir(parents=True, exist_ok=True)
    (o / "box_oneway.json").write_text(json.dumps(dict(first_bounce=fb, rows=rows), indent=1))
