"""Analytic moving-source conduction models for DED melt pools (issue 469).

All functions return temperature rise PER WATT of net absorbed power (K/W), so a field for
any power is a multiplication; pool size for power P is where P * G = T_liquidus - T0.
Properties are the Kirchhoff (integral) averages over [T0, T_liquidus] (see materials.py).

Models
------
* ``et3d``: Eagar & Tsai (1983) Gaussian surface source on a semi-infinite body
  (Weld. J. 62, 346s). Thick substrate.
  dT = P / (pi rho c sqrt(4 pi a)) * int_0^inf t^-1/2 / (2 a t + s^2)
       * exp(-((x + v t)^2 + y^2) / (4 a t + 2 s^2) - z^2 / (4 a t)) dt
  with q(r) = P / (2 pi s^2) exp(-r^2 / 2 s^2) (1/e^2 radius = 2 s).
* ``ros3d``: Rosenthal (1946) point source on a semi-infinite body:
  dT = P / (2 pi k R) exp(-v (x + R) / 2a).
* ``wall2d``: Gaussian (in x) source on the top edge of a semi-infinite thin wall of
  thickness t (2D heat flow in the wall plane, adiabatic faces, image source):
  dT = 2 P / (t rho c) int_0^inf exp(-(x + v t)^2 / (2 (2 a t + s^2)) - z^2 / (4 a t))
       / (sqrt(2 pi (2 a t + s^2)) sqrt(4 pi a t)) dt
* ``ros2d``: Rosenthal line source on the edge of a half-plane (thin wall):
  dT = P / (pi k t) exp(-v x / 2a) K0(v r / 2a).
x is measured from the source center along the travel direction (positive ahead), z down.
"""
from __future__ import annotations

import numpy as np
from scipy.special import k0


def _tau_grid(v, sigma, alpha, x_back, n=420):
    """Log-spaced quadrature in tau = sqrt(t) (removes the t^-1/2 singularity)."""
    t_max = 4.0 * x_back / v + 200.0 * alpha / v**2 + 20.0 * sigma**2 / alpha
    tau = np.exp(np.linspace(np.log(1e-6), np.log(np.sqrt(t_max)), n))
    w = np.gradient(np.log(tau)) * tau  # d tau = tau d(ln tau), trapezoid-like weights
    return tau, w


def et3d(x, y, z, v, sigma, alpha, rho_c, x_back=None, chunk=4000):
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float))
    shp = x.shape
    x, y, z = x.ravel(), y.ravel(), z.ravel()
    xb = float(max(-x.min(), 0.0)) if x_back is None else x_back
    tau, w = _tau_grid(v, sigma, alpha, max(xb, 1e-4))
    t = tau**2
    out = np.empty(x.size)
    pref = 1.0 / (np.pi * rho_c * np.sqrt(4 * np.pi * alpha))
    for i in range(0, x.size, chunk):
        xs, ys, zs = x[i:i + chunk, None], y[i:i + chunk, None], z[i:i + chunk, None]
        den = 4 * alpha * t + 2 * sigma**2
        arg = -((xs + v * t) ** 2 + ys**2) / den - zs**2 / (4 * alpha * t)
        f = 2.0 / (2 * alpha * t + sigma**2) * np.exp(arg)
        out[i:i + chunk] = pref * (f * w).sum(axis=1)
    return out.reshape(shp)


def wall2d(x, z, v, sigma, alpha, rho_c, t_wall, x_back=None, chunk=4000):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    shp = x.shape
    x, z = x.ravel(), z.ravel()
    xb = float(max(-x.min(), 0)) if x_back is None else x_back
    tau, w = _tau_grid(v, sigma, alpha, max(xb, 1e-4))
    t = tau**2
    out = np.empty(x.size)
    pref = 2.0 / (t_wall * rho_c)
    for i in range(0, x.size, chunk):
        xs, zs = x[i:i + chunk, None], z[i:i + chunk, None]
        sx2 = 2 * alpha * t + sigma**2
        arg = -((xs + v * t) ** 2) / (2 * sx2) - zs**2 / (4 * alpha * t)
        # integrand in tau: 2 tau * f(t) with f ~ 1/sqrt(4 pi a t) -> 2/sqrt(4 pi a)
        f = 2.0 / (np.sqrt(2 * np.pi * sx2) * np.sqrt(4 * np.pi * alpha)) * np.exp(arg)
        out[i:i + chunk] = pref * (f * w).sum(axis=1)
    return out.reshape(shp)


def ros3d(x, y, z, v, k, alpha):
    R = np.sqrt(x**2 + y**2 + z**2)
    R = np.maximum(R, 1e-7)
    return np.exp(-v * (x + R) / (2 * alpha)) / (2 * np.pi * k * R)


def ros2d(x, z, v, k, alpha, t_wall):
    r = np.maximum(np.sqrt(x**2 + z**2), 1e-7)
    return np.exp(-v * x / (2 * alpha)) * k0(v * r / (2 * alpha)) / (np.pi * k * t_wall)


# ---------------------------------------------------------------------------
# Pool-size profiles: g(z) = max_x G(x, 0, z) and g(y) = max_x G(x, y, 0)
# ---------------------------------------------------------------------------
def _x_grid(sigma, x_back, n=160):
    s = np.linspace(0, 1, n)
    xb = -x_back * s[::-1] ** 2
    xf = np.linspace(0, 3 * sigma, 25)[1:]
    return np.concatenate([xb, xf])


def profiles(model, v, sigma, k, alpha, rho_c, d_max, t_wall=1.0, x_back=None, n_d=110):
    """Return dict with d (m), g_depth (K/W), g_width (K/W, same d grid as half-width), g_peak."""
    x_back = x_back if x_back is not None else max(8 * d_max, 6e-3)
    xg = _x_grid(sigma, x_back)
    d = d_max * np.linspace(0, 1, n_d) ** 1.4
    d[0] = 0.0
    X, D = np.meshgrid(xg, d, indexing="ij")
    if model == "et3d":
        Gd = et3d(X, 0.0, D, v, sigma, alpha, rho_c, x_back=x_back)
        Gw = et3d(X, D, 0.0, v, sigma, alpha, rho_c, x_back=x_back)
    elif model == "ros3d":
        Gd = ros3d(X, 0.0, D, v, k, alpha)
        Gw = Gd
    elif model == "wall2d":
        Gd = wall2d(X, D, v, sigma, alpha, rho_c, t_wall, x_back=x_back)
        Gw = None
    elif model == "ros2d":
        Gd = ros2d(X, D, v, k, alpha, t_wall)
        Gw = None
    else:
        raise ValueError(model)
    gd = Gd.max(axis=0)
    out = {"d": d, "g_depth": np.minimum.accumulate(gd), "g_peak": gd[0] if model in ("et3d", "wall2d") else np.inf}
    if Gw is not None:
        out["g_width"] = np.minimum.accumulate(Gw.max(axis=0))
    return out


def size_at(prof, key, P_net, dT):
    """Pool depth (key='g_depth') or half-width (key='g_width') for net absorbed power P_net."""
    g = prof[key]
    need = dT / np.maximum(np.asarray(P_net, float), 1e-12)
    d = prof["d"]
    # g is non-increasing in d; interpolate in log g
    lg = np.log(np.maximum(g, 1e-300))
    res = np.interp(-np.log(need), -lg, d, left=0.0, right=np.nan)
    res = np.where(np.asarray(P_net) <= 0, 0.0, res)
    if np.isfinite(prof["g_peak"]):
        res = np.where(need > prof["g_peak"], 0.0, res)
    return res


def power_for(prof, key, size, dT):
    """Net absorbed power (W) that gives depth or half-width = size."""
    g = np.interp(size, prof["d"], prof[key])
    return dT / g
