"""FT-1 safety audit (Dec 26), check 9: the lid under the deck's reflection, a second model, and the deck's finish.

Two questions.

1. Do the lid numbers of burnthrough_lid_long.py (axisymmetric, finite volume, through the thickness) hold up in a
   different model? This one is a thin plate in x and y: the temperature is taken as uniform through the sheet (fair
   once the exposure is longer than t^2/alpha, about 0.5 s for 2 mm of stainless), with an enthalpy method for melting
   and with radiation and convection from both faces. Two times are reported:
     - "mean molten": the sheet's thickness-averaged temperature at the spot's center reaches the liquidus;
     - "back molten": the same, less the drop from the mean to the back face, q0 t / (6 k) for a peak absorbed flux
       q0 that is turned sideways evenly through the thickness (a parabolic profile). For the mirror-like Ø5 mm spot
       that drop is about 240 K, so the first time is about half the axisymmetric model's; for a wide lobe the two
       times meet. "Back molten" is the one to compare with the axisymmetric model's "nothing solid left".

2. How mirror-like does the deck have to be? burnthrough_lid_long.py assumes a perfect mirror: the whole reflected
   beam lands in a Ø5 mm spot. A faced (face-milled) deck is not a mirror at 1070 nm. Its feed marks spread the
   reflection across the lay into a streak; a bead-blasted face spreads it in every direction. The spread is given
   here as a 1/e2 half-angle of the reflected lobe:
     streak:  a_x = sqrt(w^2 + (L tan(delta))^2), a_y = w    (spread across the lay only)
     round:   a_x = a_y = sqrt(w^2 + (L tan(delta))^2)       (bead-blast and the like)
   with w = 2.48 mm (the beam's own 1/e2 radius on the lid) and L = 200.8 mm (deck to lid along the ray).

    python lid_lobe.py            # writes out/lid_lobe.md and out/lid_lobe.json (about 5 minutes on 4 cores)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

# 304 stainless, as in burnthrough.py
RHO = 7900.0
T_SOL, T_LIQ = 1673.0, 1727.0
L_FUS = 2.7e5
T0 = 300.0
SIGMA = 5.670e-8
W_LID = 2.48e-3          # beam 1/e2 radius on the lid after the deck (beam.py)
L_PATH = 0.2008          # deck top (z -52.7) to the lid's underside (z 148.12)


def k_of(t):
    """W/m/K, 304: 14.9 at 300 K rising to 33 near melting (linear), 28 in the melt."""
    return np.where(t < T_SOL, 14.9 + (33.0 - 14.9) * (np.clip(t, 300.0, T_SOL) - 300.0) / (T_SOL - 300.0), 28.0)


def cp_of(t):
    """J/kg/K, 304: 480 at 300 K to 700 near melting."""
    return 480.0 + (700.0 - 480.0) * (np.clip(t, 300.0, T_SOL) - 300.0) / (T_SOL - 300.0)


def enthalpy_tables():
    ts = np.linspace(300.0, 3200.0, 5801)
    cp = cp_of(ts)
    h = np.concatenate([[0.0], np.cumsum(0.5 * (cp[1:] + cp[:-1]) * np.diff(ts))])
    # add the latent heat across the mushy range
    frac = np.clip((ts - T_SOL) / (T_LIQ - T_SOL), 0.0, 1.0)
    return ts, h + L_FUS * frac


TS, HS = enthalpy_tables()
H_LIQ = float(np.interp(T_LIQ, TS, HS))


def run(power_w, absorb, thick_m, ax_m, ay_m, t_end=300.0, emis=None, h_conv=10.0, half=0.12, n=121):
    """Quarter plate, x and y from 0 to `half` m, graded grid; elliptical Gaussian source centered at the origin.

    Returns the two times (None if not reached by t_end) and the hottest thickness-averaged temperature."""
    emis = absorb if emis is None else emis          # a gray face: emissivity equal to the absorptance
    # graded grid: fine near the spot
    s = np.linspace(0.0, 1.0, n + 1)
    dx_min = min(ax_m, ay_m) / 4.0
    g = 1.0
    for _ in range(200):                             # find the stretch that gives dx_min at the origin
        edges = half * (np.expm1(g * s) / math.expm1(g))
        if edges[1] <= dx_min:
            break
        g += 0.1
    xe = edges
    xc = 0.5 * (xe[1:] + xe[:-1])
    dx = np.diff(xe)
    X, Y = np.meshgrid(xc, xc, indexing="ij")
    DX, DY = np.meshgrid(dx, dx, indexing="ij")
    area = DX * DY
    # absorbed flux, W/m2 (the quarter model carries a quarter of the power by symmetry)
    q = absorb * power_w * 2.0 / (math.pi * ax_m * ay_m) * np.exp(-2.0 * X ** 2 / ax_m ** 2 - 2.0 * Y ** 2 / ay_m ** 2)
    H = np.zeros_like(X)                             # J/kg above T0
    T = np.full_like(X, T0)
    alpha_max = 33.0 / (RHO * 480.0)
    dt = 0.2 * dx.min() ** 2 / alpha_max
    dxc = np.diff(xc)
    q0 = float(q[0, 0])                              # peak absorbed flux, W/m2
    t = 0.0
    peak = T0
    t_mean = None
    nsteps = int(t_end / dt) + 1
    for i in range(nsteps):
        k = k_of(T)
        # conduction, face-centered harmonic means
        kx = 2.0 * k[1:, :] * k[:-1, :] / (k[1:, :] + k[:-1, :])
        ky = 2.0 * k[:, 1:] * k[:, :-1] / (k[:, 1:] + k[:, :-1])
        fx = kx * (T[1:, :] - T[:-1, :]) / dxc[:, None]          # W/m2 across x faces
        fy = ky * (T[:, 1:] - T[:, :-1]) / dxc[None, :]
        div = np.zeros_like(T)
        div[:-1, :] += fx / DX[:-1, :]
        div[1:, :] -= fx / DX[1:, :]
        div[:, :-1] += fy / DY[:, :-1]
        div[:, 1:] -= fy / DY[:, 1:]
        loss = 2.0 * (emis * SIGMA * (T ** 4 - T0 ** 4) + h_conv * (T - T0))   # both faces
        H += dt * (div + (q - loss) / thick_m) / RHO
        T = np.interp(H, HS, TS)
        t += dt
        if i % 20 == 0:
            tp = float(T[0, 0])
            peak = max(peak, tp)
            if t_mean is None and H[0, 0] >= H_LIQ:
                t_mean = t
            if t_mean is not None and tp - q0 * thick_m / (6.0 * float(k_of(np.array(tp)))) >= T_LIQ:
                return dict(t_mean=t_mean, t_back=t, peak=peak)
    return dict(t_mean=t_mean, t_back=None, peak=max(peak, float(T[0, 0])))


def _job(args):
    key, (p, a, th, ax, ay) = args
    return key, run(p, a, th, ax, ay)


def _cell(r):
    f = lambda v: f"{v:.0f} s" if v >= 10 else f"{v:.1f} s"
    if r["t_back"] is not None:
        return f"{f(r['t_back'])} (mean molten at {f(r['t_mean'])})"
    if r["t_mean"] is not None:
        return f"mean molten at {f(r['t_mean'])}, back not in 300 s"
    return f"holds ({r['peak']:.0f} K)"


def main() -> None:
    from multiprocessing import Pool
    out = Path(__file__).with_name("out")
    out.mkdir(exist_ok=True)
    gauges = {"16 ga": 1.52e-3, "14 ga": 1.90e-3}
    ref = {("14 ga", 360, 0.35): "holds", ("14 ga", 360, 0.45): "back starts to melt at 193 s", ("14 ga", 360, 0.60): "through at 19 s",
           ("14 ga", 360, 0.80): "through at 6.0 s", ("16 ga", 360, 0.35): "holds", ("16 ga", 360, 0.45): "through at 24 s",
           ("16 ga", 360, 0.60): "through at 6.3 s", ("16 ga", 360, 0.80): "through at 2.7 s",
           ("14 ga", 225, 0.60): "holds", ("14 ga", 225, 0.80): "through at 73 s", ("16 ga", 225, 0.60): "back starts to melt at 79 s",
           ("16 ga", 225, 0.80): "through at 13 s"}
    cases = [("mirror", 0.0, "round")]
    for d in (0.5, 1.0, 2.0, 4.0):
        cases.append((f"streak ±{d:g}°", d, "streak"))
    for d in (1.0, 2.0, 4.0, 8.0):
        cases.append((f"round ±{d:g}°", d, "round"))
    jobs = {}
    for (ga, p, a) in ref:
        jobs[("1", ga, p, a)] = (p, a, gauges[ga], W_LID, W_LID)
    geo = {}
    for label, deg, kind in cases:
        big = math.hypot(W_LID, L_PATH * math.tan(math.radians(deg)))
        geo[label] = (big, W_LID) if kind == "streak" else (big, big)
        for ga, th in gauges.items():
            for p in (360, 225):
                for a in (0.45, 0.60, 0.80):
                    jobs[("2", label, ga, p, a)] = (p, a, th, *geo[label])
    with Pool(4) as pool:
        res = dict(pool.imap_unordered(_job, list(jobs.items()), chunksize=1))
    rows = []
    md = ["## 1. Against burnthrough_lid_long.py (mirror-like deck, round Ø5 mm spot, 300 s)", "",
          "| Sheet | Power on the lid, W | Absorptance | This model: back molten (thin plate, x-y) | The axisymmetric model |", "|---|---:|---:|---|---|"]
    for (ga, p, a), other in ref.items():
        r = res[("1", ga, p, a)]
        rows.append(dict(part=1, sheet=ga, power_w=p, absorb=a, axisym=other, **r))
        md.append(f"| {ga} | {p} | {a:.2f} | {_cell(r)} | {other} |")
    md += ["", "## 2. The deck's finish: how wide the reflected lobe has to be (300 s)", "",
           "| Lobe (1/e² half-angle) | Spot on the lid, mm (1/e² radii) | Sheet | Power, W | Absorptance 0.45 | 0.60 | 0.80 |", "|---|---|---|---:|---|---|---|"]
    for label, deg, kind in cases:
        ax, ay = geo[label]
        for ga in gauges:
            for p in (360, 225):
                cells = []
                for a in (0.45, 0.60, 0.80):
                    r = res[("2", label, ga, p, a)]
                    rows.append(dict(part=2, lobe=label, deg=deg, kind=kind, ax_mm=round(ax * 1e3, 2), ay_mm=round(ay * 1e3, 2),
                                     sheet=ga, power_w=p, absorb=a, **r))
                    cells.append(_cell(r))
                md.append(f"| {label} | {ax * 1e3:.1f} × {ay * 1e3:.1f} | {ga} | {p} | " + " | ".join(cells) + " |")
    md += ["", "\"Holds\" is 300 s without the thickness-averaged temperature reaching the liquidus; the figure in brackets is "
               "the hottest it got (304 melts at 1,673-1,727 K). Faces lose heat by radiation (emissivity equal to the "
               "absorptance) and by convection at 10 W/m²K."]
    (out / "lid_lobe.md").write_text("\n".join(md) + "\n")
    (out / "lid_lobe.json").write_text(json.dumps(rows, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
