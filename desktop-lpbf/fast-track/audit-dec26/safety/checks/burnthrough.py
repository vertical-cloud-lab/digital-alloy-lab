"""FT-1 safety audit (Dec 26), check 2: how long a stationary beam takes to melt through a 304 stainless sheet.

An independent transient model, not the repo's screening (pareto/safety/nhz.py and safety_calcs.py use a 1-D lower
bound and a steady-state test). Axisymmetric (r, z) finite volumes, explicit in time, enthalpy method for the melting
range, temperature-dependent conductivity and specific heat, radiation and natural convection off both faces, and a cap
at the boiling point (anything above it is taken away as vapor).

Metal that has taken its heat of vaporization on top of boiling is removed, and the beam then lands on the cell
below it. Without that step a small, intense spot just sits at the boiling point and the model throws the surplus
power away, which no real sheet does (the first version of this script did exactly that and said a 1 mm spot never
gets through; that was wrong).

What it does NOT model: melt flow, sagging or expulsion by vapor recoil, keyholes (which raise absorptance to 0.6-0.9),
and the rise of absorptance as the surface oxidizes. Liquid stays where it melted until it boils away. So for an
intense spot the "through" time here is an UPPER bound (vaporization is the slowest way through; recoil throws melt out
long before it all boils), and the last column, which assumes every bit of melt leaves as soon as it is liquid and no
heat conducts sideways, is the LOWER bound. For a wide, gentle spot the two meet and conduction decides.
  - "back face at solidus" is when the back of the sheet starts to melt: light is not yet through;
  - "through" is when nothing solid is left under the beam's center: from here only surface tension holds the metal,
    and for a beam on the underside of a lid gravity is already pulling it out. I take this as the time the sheet
    stops being a guard.
The bracket on absorptance is 0.35 (bright cold-rolled 304 at about 1 um, room temperature) to 0.60 (hot, oxidized).

    python burnthrough.py            # the full table on 4 cores, about 10 minutes; writes out/burnthrough.json and .md
    python burnthrough.py --quick    # three cases
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

SIGMA = 5.670374e-8
T0 = 298.0            # K, start and surroundings
T_SOL = 1673.0        # K, 304 solidus (1400 C)
T_LIQ = 1727.0        # K, 304 liquidus (1454 C)
T_BOIL = 3090.0       # K, about iron's boiling point at 1 atm
L_F = 2.7e5           # J/kg, latent heat of fusion (handbook range 2.6-2.9e5)
L_V = 6.1e6           # J/kg, latent heat of vaporization (iron: 340 kJ/mol)
RHO = 7900.0          # kg/m3 (taken constant so the grid stays fixed; liquid 304 is about 12 % less dense)
EPS = 0.5             # emissivity, hot oxidized stainless (0.3-0.8)
H_CONV = 10.0         # W/m2K, natural convection, each face
ALPHA_MAX = 33.0 / (RHO * 480.0)      # m2/s, an upper bound on k/(rho cp) for the time step (validate_burnthrough.py overrides it)


def cp(T):
    """J/kgK. 304: about 480 at 300 K, 560 at 700 K, 630 at 1100 K, 690 at 1600 K (handbook values, linear fit); liquid 800."""
    return np.where(T < T_SOL, 480.0 + 0.16 * (np.clip(T, T0, T_SOL) - 300.0), 800.0)


def k(T):
    """W/mK. 304: 14.9 at 300 K rising about linearly to 33 near the solidus; liquid about 28."""
    return np.where(T < T_SOL, 14.9 + 0.0132 * (np.clip(T, T0, T_SOL) - 300.0), 28.0)


# Enthalpy per kg as a function of T, tabulated once, so T(H) is an interpolation.
_T = np.linspace(T0, T_BOIL, 6000)
_cp_eff = cp(_T) + np.where((_T >= T_SOL) & (_T <= T_LIQ), L_F / (T_LIQ - T_SOL), 0.0)
_H = np.concatenate([[0.0], np.cumsum(0.5 * (_cp_eff[1:] + _cp_eff[:-1]) * np.diff(_T))])
H_BOIL = float(_H[-1])
H_LIQ = float(np.interp(T_LIQ, _T, _H))
H_SOL = float(np.interp(T_SOL, _T, _H))


def T_of_H(H):
    return np.interp(H, _H, _T)


def run(power_w: float, w_mm: float, thick_mm: float, absorb: float, t_max: float = 30.0, nz: int = 10,
        profile: str = "gauss", dr0_mm: float | None = None) -> dict:
    """Stationary beam on a sheet: Gaussian with 1/e2 radius w, or (profile="tophat") uniform out to radius w.
    Returns the times in seconds (None if not reached by t_max)."""
    w = w_mm * 1e-3
    th = thick_mm * 1e-3
    dz = th / nz
    # radial grid: fine under the beam, then stretched out to 80 mm
    dr0 = min(w / 6.0, 0.25e-3) if dr0_mm is None else dr0_mm * 1e-3
    edges = [0.0]
    dr = dr0
    while edges[-1] < 0.08:
        edges.append(edges[-1] + dr)
        if edges[-1] > 3.0 * w:
            dr *= 1.07
    re = np.array(edges)
    rc = 0.5 * (re[1:] + re[:-1])
    nr = len(rc)
    area_z = math.pi * (re[1:] ** 2 - re[:-1] ** 2)            # face area of each ring
    vol = area_z * dz
    mass = RHO * vol
    area_r = 2.0 * math.pi * re[1:-1] * dz                      # between ring i and i+1
    dist_r = rc[1:] - rc[:-1]
    # beam power into each ring, exactly integrated: P (exp(-2 r1^2/w^2) - exp(-2 r2^2/w^2))
    if profile == "tophat":
        q_ring = absorb * power_w * (np.minimum(re[1:], w) ** 2 - np.minimum(re[:-1], w) ** 2) / w ** 2
    else:
        q_ring = absorb * power_w * (np.exp(-2 * re[:-1] ** 2 / w ** 2) - np.exp(-2 * re[1:] ** 2 / w ** 2))
    H = np.zeros((nr, nz))                                      # J/kg above T0
    T = np.full((nr, nz), T0)
    solid = np.ones((nr, nz), dtype=bool)                       # False once a cell has boiled away
    surf = np.zeros(nr, dtype=int)                              # index of the first cell still there, per ring
    rings = np.arange(nr)
    alpha_max = ALPHA_MAX
    dt = 0.42 / (alpha_max * (1.0 / dr0 ** 2 + 1.0 / dz ** 2))  # the 2-D explicit limit is 0.5
    t = 0.0
    out = dict(power_w=power_w, w_mm=w_mm, d_1e2_mm=2 * w_mm, thick_mm=thick_mm, absorb=absorb,
               peak_kw_cm2=round(2 * power_w / (math.pi * w ** 2) / 1e7, 2),
               t_front_melt_s=None, t_back_solidus_s=None, t_through_s=None)
    lost_vapor = 0.0
    through_power = 0.0
    while t < t_max:
        kk = k(T) * solid
        # radial conduction (harmonic mean; zero through a removed cell)
        den = kk[1:, :] + kk[:-1, :]
        kr = np.where(den > 0, 2.0 * kk[1:, :] * kk[:-1, :] / np.where(den > 0, den, 1.0), 0.0)
        fr = kr * (T[1:, :] - T[:-1, :]) / dist_r[:, None] * area_r[:, None]      # W, into ring i from i+1
        den = kk[:, 1:] + kk[:, :-1]
        kz = np.where(den > 0, 2.0 * kk[:, 1:] * kk[:, :-1] / np.where(den > 0, den, 1.0), 0.0)
        fz = kz * (T[:, 1:] - T[:, :-1]) / dz * area_z[:, None]                   # W, into layer j from j+1
        dE = np.zeros_like(H)
        dE[:-1, :] += fr
        dE[1:, :] -= fr
        dE[:, :-1] += fz
        dE[:, 1:] -= fz
        open_ring = surf >= nz                                   # rings already holed: the beam passes
        sidx = np.minimum(surf, nz - 1)
        # losses off the current front surface and off the back face
        Ts = T[rings, sidx]
        loss_f = (EPS * SIGMA * (Ts ** 4 - T0 ** 4) + H_CONV * (Ts - T0)) * area_z
        Tb = T[:, -1]
        loss_b = (EPS * SIGMA * (Tb ** 4 - T0 ** 4) + H_CONV * (Tb - T0)) * area_z
        add = np.where(open_ring, 0.0, q_ring - loss_f)
        dE[rings, sidx] += add
        dE[:, -1] -= np.where(open_ring, 0.0, loss_b)
        through_power = float(q_ring[open_ring].sum()) / absorb if open_ring.any() else 0.0
        H += dE * dt / mass[:, None]
        # remove what has boiled away, front cell by front cell; the surplus goes to the next cell down
        gone = (~open_ring) & (H[rings, sidx] >= H_BOIL + L_V)
        while gone.any():
            idx = rings[gone]
            j = surf[idx]
            surplus = (H[idx, j] - (H_BOIL + L_V)) * mass[idx]
            lost_vapor += float(((H_BOIL + L_V) * mass[idx]).sum())
            solid[idx, j] = False
            H[idx, j] = 0.0
            surf[idx] = j + 1
            nxt = idx[surf[idx] < nz]
            if len(nxt):
                H[nxt, surf[nxt]] += surplus[surf[idx] < nz] / mass[nxt]
            open_ring = surf >= nz
            sidx = np.minimum(surf, nz - 1)
            gone = (~open_ring) & (H[rings, sidx] >= H_BOIL + L_V)
        T = np.where(solid, T_of_H(H), T0)
        t += dt
        col_H = np.where(solid[0, :], H[0, :], np.inf)
        if out["t_front_melt_s"] is None and (H[0, 0] >= H_LIQ or not solid[0, 0]):
            out["t_front_melt_s"] = t
        if out["t_back_solidus_s"] is None and (not solid[0, -1] or H[0, -1] >= H_SOL):
            out["t_back_solidus_s"] = t
        if col_H.min() >= H_LIQ:
            out["t_through_s"] = t
            col = np.where(solid, H, np.inf).min(axis=1) >= H_LIQ
            out["melted_through_radius_mm"] = round(float(re[1:][col].max()) * 1e3, 3) if col.any() else 0.0
            out["boiled_depth_at_center_mm"] = round(float(surf[0]) * dz * 1e3, 3)
            break
    out["t_end_s"] = round(t, 3)
    out["vaporized_j"] = round(lost_vapor, 1)
    out["boiled_depth_at_center_end_mm"] = round(float(min(surf[0], nz)) * dz * 1e3, 3)
    out["T_back_center_end_K"] = round(float(T[0, -1]), 0)
    for kx in ("t_front_melt_s", "t_back_solidus_s", "t_through_s"):
        if out[kx] is not None:
            out[kx] = float(f"{out[kx]:.3g}")
    return out


def lumped(power_w: float, w_mm: float, thick_mm: float, absorb: float) -> float:
    """Second, independent estimate, and the LOWER bound on the time: the energy to heat and melt the cylinder under
    the 1/e2 disc with the 86.5 % of the power inside that disc, no conduction sideways, and the melt gone the moment
    it is liquid (recoil or gravity). Conduction and melt that stays make the real time longer."""
    vol = math.pi * (w_mm * 1e-3) ** 2 * thick_mm * 1e-3
    e = RHO * vol * (H_LIQ)
    return e / (absorb * power_w * 0.865)


CASES_FULL = [
    # (label, power, 1/e2 radius mm)
    ("direct 400 W on the floor, 52.7 mm past the focus", 400.0, 0.518),
    ("0.9 x 400 W off a flat aluminum surface, 106 mm of path (front wall)", 360.0, 1.04),
    ("0.9 x 400 W off a flat plate at the powder plane, 150 mm up (lid)", 360.0, 1.475),
    ("0.9 x 400 W off the deck, 253 mm of path (lid)", 360.0, 2.48),
    ("direct 400 W, 0.3 m past the focus", 400.0, 2.95),
    ("direct 400 W, 0.6 m past the focus", 400.0, 5.90),
    ("0.65 x 400 W off steel, 150 mm up (lid)", 260.0, 1.475),
    ("direct 250 W (hatch power) on the floor, 52.7 mm past the focus", 250.0, 0.518),
    ("direct 40 W (10 % floor) on the floor, 52.7 mm past the focus", 40.0, 0.518),
]
THICK = [(1.21, "18 ga"), (1.52, "16 ga"), (1.90, "14 ga, 0.075 in"), (3.0, "3 mm")]
ABS = [0.35, 0.60]


def _one(args):
    label, pw, wmm, th, ga, ab = args
    r = run(pw, wmm, th, ab, t_max=T_MAX)
    r["case"] = label
    r["gauge"] = ga
    r["t_melt_ejection_lower_bound_s"] = float(f"{lumped(pw, wmm, th, ab):.3g}")
    return r


T_MAX = 30.0


def main() -> None:
    import multiprocessing as mp
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    cases = CASES_FULL[:1] + CASES_FULL[3:4] if a.quick else CASES_FULL
    thick = THICK[1:3] if a.quick else THICK
    jobs = [(label, pw, wmm, th, ga, ab) for label, pw, wmm in cases for th, ga in thick for ab in ABS]
    t00 = time.time()
    rows = []
    with mp.Pool(4) as pool:
        for r in pool.imap(_one, jobs):
            rows.append(r)
            print(f"{r['case'][:58]:<58s} {r['gauge']:<16s} A {r['absorb']:.2f}  front melt {r['t_front_melt_s']}  back solidus {r['t_back_solidus_s']}  "
                  f"through {r['t_through_s']}  (melt-ejection bound {r['t_melt_ejection_lower_bound_s']})  [{time.time() - t00:.0f} s]", flush=True)
    out = Path(__file__).with_name("out")
    out.mkdir(exist_ok=True)
    name = "burnthrough-quick" if a.quick else "burnthrough"
    (out / f"{name}.json").write_text(json.dumps(rows, indent=1) + "\n")
    md = ["| Case | Beam Ø (1/e²), mm | Peak, kW/cm² | Sheet | Absorptance | Front melts, s | Back starts to melt, s | **Through, upper bound (melt stays until it boils), s** | **Through, lower bound (melt leaves at once, no conduction), s** |",
          "|---|---:|---:|---|---:|---:|---:|---:|---:|"]
    f = lambda v: f"not in {T_MAX:g} s" if v is None else f"{v:g}"
    for r in rows:
        md.append(f"| {r['case']} | {r['d_1e2_mm']:.2f} | {r['peak_kw_cm2']:g} | {r['thick_mm']} mm ({r['gauge']}) | {r['absorb']:.2f} | "
                  f"{f(r['t_front_melt_s'])} | {f(r['t_back_solidus_s'])} | **{f(r['t_through_s'])}** | **{r['t_melt_ejection_lower_bound_s']:g}** |")
    (out / f"{name}.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
