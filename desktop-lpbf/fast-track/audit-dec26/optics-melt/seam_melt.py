"""What the melt does at the end of a hatch vector with RTC-style delays and no sky writing (finding F2).

Own check for the Dec 26 audit (optics-melt). A Gaussian surface source on a half-space (the transient form of the
Eagar-Tsai integral, same properties and absorptivity as melt.py) follows the mirror, which follows the command with a
first-order lag (time constant = the head's tracking error). The command runs at v to the vector's end and stops; the
gate drops `off_delay` later. How a real galvo settles at a vector's end is not published for this head, so the
committed case is also run with two other servo models that have the same lag at constant speed: a critically damped
second-order servo, and a pure delay (the ideal case, in which an off delay equal to the lag is exactly right).
The script reports, along the vector's last millimeter:

  - the melt depth (deepest point that reaches the melting temperature at any time);
  - where melting stops short of the commanded end at the surface and at one layer's depth;
  - the hottest surface temperature, as a multiple of the steady track's.

Two halves that both end at the same point (the inward rule's cut) leave twice the shortfall unmelted between them.
Conduction only: no keyhole, no fluid flow, no powder. It tells where energy is missing or piled up, not pore sizes.

Run:  python seam_melt.py
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
K, C, RHO, TM, T0 = 110.0, 915.0, 2670.0, 849.0, 473.15        # W/m/K, J/kg/K, kg/m3, K (melt.py's "tang" set), plate 200 C
A_DIFF = K / (RHO * C)
W0 = 38.1e-6                                                     # 1/e2 radius, m
SIG2 = (W0 / 2) ** 2
ABS = 0.20


def _ramp(v, tau, t, model):
    """Response to a command that starts moving at v at t = 0, for a servo whose lag at constant speed is tau."""
    t = np.maximum(t, 0.0)
    if model == "first":                                         # 1 / (1 + s tau)
        return v * (t - tau * (1 - np.exp(-t / tau)))
    if model == "second":                                        # w^2 / (s + w)^2 with w = 2 / tau (critically damped)
        return v * (t - tau + (t + tau) * np.exp(-2 * t / tau))
    if model == "delay":                                         # exp(-s tau)
        return v * np.maximum(t - tau, 0.0)
    raise ValueError(model)


def mirror_path(v, L, tau, t, model="first"):
    """Beam position (m) at times t (s): the command runs 0 -> L at v and stops. By linearity the stop is a second
    ramp of -v that starts at t_end."""
    t = np.asarray(t, float)
    return _ramp(v, tau, t, model) - _ramp(v, tau, t - L / v, model)


def run(P, v, tau, off_delay, on_delay=250e-6, L=4e-3, span=1.2e-3, model="first"):
    """Max temperature rise over time on the plane y = 0, for x within `span` of the commanded end, z down to 150 um."""
    t_end = L / v
    t_off = t_end + off_delay
    xs = np.arange(L - span, L + 0.15e-3, 4e-6)
    zs = np.arange(0.0, 152e-6, 4e-6)
    t_obs = np.arange(t_end - span / v - 0.2e-3, t_off + 1.2e-3, 15e-6)
    nu = 500
    pref = ABS * P / (RHO * C) * 2.0 / math.sqrt(4 * math.pi * A_DIFF) / (2 * math.pi)
    Tmax = np.zeros((len(xs), len(zs)))
    Tsurf_time = np.zeros(len(t_obs))
    for i, t in enumerate(t_obs):
        u_max = math.sqrt(max(t - on_delay, 1e-12))
        u = u_max * (np.arange(nu) + 0.5) / nu                   # s = u^2, midpoint rule; ds = 2 u du
        du = u_max / nu
        s = u * u
        tp = t - s
        lit = (tp >= on_delay) & (tp <= t_off)
        xb = mirror_path(v, L, tau, tp, model)
        den = SIG2 + 2 * A_DIFF * s
        wgt = np.where(lit, 2.0 * du / den, 0.0)                  # (1/sqrt(s)) ds = 2 du
        Ex = np.exp(-((xs[:, None] - xb[None, :]) ** 2) / (2 * den[None, :]))
        Ez = np.exp(-(zs[:, None] ** 2) / (4 * A_DIFF * s[None, :]))
        T = pref * (Ex * wgt[None, :]) @ Ez.T
        Tmax = np.maximum(Tmax, T)
        Tsurf_time[i] = T[:, 0].max()
    melt = Tmax >= (TM - T0)
    depth = np.array([zs[m].max() if m.any() else -1.0 for m in melt])          # m; -1 = not melted at the surface
    return xs, zs, Tmax, depth


def summarize(xs, depth, Tmax, L, layer=30e-6):
    steady = depth[(xs > L - 1.1e-3) & (xs < L - 0.8e-3)]
    d_steady = float(np.median(steady))
    T_steady = float(np.median(Tmax[(xs > L - 1.1e-3) & (xs < L - 0.8e-3), 0]))
    surf = xs[depth >= 0]
    deep = xs[depth >= layer]
    return dict(steady_depth_um=d_steady * 1e6,
                surface_melt_stops_short_um=float((L - surf.max()) * 1e6) if len(surf) else None,
                layer_depth_melt_stops_short_um=float((L - deep.max()) * 1e6) if len(deep) else None,
                deepest_um=float(depth.max() * 1e6), deepest_at_um_before_end=float((L - xs[int(np.argmax(depth))]) * 1e6),
                peak_surface_T_over_steady=float(Tmax[:, 0].max() / T_steady),
                steady_surface_rise_K=T_steady)


def main():
    out = {}
    cases = [("as committed: 255 W on the powder, off delay 0.5 ms, lag 0.5 ms", 255.0, 1.25, 0.5e-3, 0.5e-3),
             ("221 W on the powder, off delay 0.5 ms, lag 0.5 ms", 221.0, 1.25, 0.5e-3, 0.5e-3),
             ("worn galvos: lag 0.7 ms, delays x 1.4 (off 0.7 ms)", 255.0, 1.25, 0.7e-3, 0.7e-3),
             ("lag 0.7 ms but the committed 0.5 ms off delay", 255.0, 1.25, 0.7e-3, 0.5e-3),
             ("off delay 1.0 ms, lag 0.5 ms", 255.0, 1.25, 0.5e-3, 1.0e-3),
             ("off delay 1.5 ms, lag 0.5 ms (ends meet)", 255.0, 1.25, 0.5e-3, 1.5e-3),
             ("as committed, second-order servo (critically damped)", 255.0, 1.25, 0.5e-3, 0.5e-3, "second"),
             ("as committed, pure delay (the ideal servo)", 255.0, 1.25, 0.5e-3, 0.5e-3, "delay"),
             ("second-order servo, off delay 1.0 ms", 255.0, 1.25, 0.5e-3, 1.0e-3, "second"),
             ("pure delay, off delay 1.0 ms", 255.0, 1.25, 0.5e-3, 1.0e-3, "delay")]
    print(f"{'case':58s} steady depth | melting stops short of the cut: surface, at 30 um | deepest (where) | peak T / steady")
    for name, P, v, tau, off, *rest in cases:
        model = rest[0] if rest else "first"
        xs, zs, Tmax, depth = run(P, v, tau, off, model=model)
        # where the beam's center is when the gate drops, short of the commanded end (um)
        beam_short = float((4e-3 - mirror_path(v, 4e-3, tau, np.array([4e-3 / v + off]), model)[0]) * 1e6)
        r = summarize(xs, depth, Tmax, 4e-3)
        r["beam_short_of_end_at_gate_off_um"] = beam_short
        r["servo_model"] = model
        out[name] = r
        print(f"{name:58s} {r['steady_depth_um']:5.0f} um | {r['surface_melt_stops_short_um']:6.0f} um, "
              f"{r['layer_depth_melt_stops_short_um']:6.0f} um | {r['deepest_um']:4.0f} um ({r['deepest_at_um_before_end']:.0f} um "
              f"before the end) | {r['peak_surface_T_over_steady']:.2f} | beam {beam_short:4.0f} um short at gate-off")
    print("\nTwo halves ending at one cut leave twice the shortfall between them. A negative shortfall means the melt passes"
          " the cut.")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "seam_melt.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
