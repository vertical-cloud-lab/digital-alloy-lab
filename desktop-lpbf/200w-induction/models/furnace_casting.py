"""Can the lab's induction furnace melt and cast small aluminum charges? Heat balance, cooling and evaporation (issue 450).

The furnace (vertical-cloud-lab/custom-induction-furnace; arXiv 2609.22118): CEIA Power Cube 90/50 (6 kW, 30-60 kHz),
a water-cooled coil of about 6.5 turns, 2.5 in ID and 3 in tall, around a 35 mm-ID fused-quartz tube on a turbo pump
(1e-6 to 1e-8 Torr) with argon backfill (about 20 sccm in its anneals) and a 0.5 psi relief valve; a two-piece graphite
crucible on an alumina rod; a dual-wavelength pyrometer that reads only above about 700 C.

What this script settles (lumped models; every input is listed in the JSON with its basis)
  1. Energy and time to melt 10-30 g of aluminum in a graphite crucible, and the steady power to hold it at 750 C.
  2. Solidification time and cooling rate of the charge left to freeze in the crucible (power off), on a water-cooled
     copper chill under the crucible, and dropped into water, with the secondary dendrite arm spacing each gives.
  3. How fast Zn and Mg leave the melt under vacuum and under argon at 1 atm.
  4. Whether the 200 W laser's beam fits down the tube to a sample at coil height (the laser-through-the-window option).

Run: /tmp/venv/bin/python desktop-lpbf/200w-induction/models/furnace_casting.py
Writes desktop-lpbf/200w-induction/out/furnace_casting.json
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"
sys.path.insert(0, str(HERE.parents[1]))           # desktop-lpbf/ for preheat_500.p_vap
import preheat_500 as PV  # noqa: E402

SIG = 5.670374e-8
R_GAS = 8.314

# Aluminum: cp(T) J/g K, latent heat, liquid cp (handbook-level values for pure Al; alloys within ~10 %)
L_AL = 397.0
CP_LIQ = 1.18


def cp_al(T):
    """Solid aluminum, 25-660 C: 0.90 J/g K at 25 C rising to about 1.17 near the melting point (handbook trend)."""
    return 0.90 + 0.27 * (T - 25.0) / 635.0


def cp_graphite(T):
    """Graphite: about 0.71 J/g K at 25 C, 1.6 at 700 C (handbook trend; linear fit)."""
    return 0.71 + 0.89 * (T - 25.0) / 675.0


def h_al(T, T_m=660.0):
    """Enthalpy (J/g) of aluminum from 25 C."""
    if T <= T_m:
        n = 50
        return sum(cp_al(25.0 + (T - 25.0) * (i + 0.5) / n) for i in range(n)) * (T - 25.0) / n
    return h_al(T_m) + L_AL + CP_LIQ * (T - T_m)


def h_gr(T):
    n = 50
    return sum(cp_graphite(25.0 + (T - 25.0) * (i + 0.5) / n) for i in range(n)) * (T - 25.0) / n


# Crucible: graphite cup OD 30, ID 22, height 32 with a 4 mm base (fits the 35 mm tube); charge 20 mm x 20 mm
CRU = dict(od=30e-3, id=22e-3, h=32e-3, base=4e-3, rho_g=1.80)
EPS_GR = 0.85                      # graphite (estimate; 0.8-0.9 typical)
H_AR = 10.0                        # W/m2 K, argon natural convection in the tube (estimate)
G_ROD = 15.0 * math.pi * 0.005 ** 2 / 0.10    # W/K: alumina rod 10 mm x 100 mm, k ~ 15 W/m K (estimate)
T_SINK = 30.0


def crucible_mass_g():
    c = CRU
    v = math.pi / 4 * (c["od"] ** 2 - c["id"] ** 2) * (c["h"] - c["base"]) + math.pi / 4 * c["od"] ** 2 * c["base"]
    return v * 1e6 * c["rho_g"]


def crucible_area():
    c = CRU
    return math.pi * c["od"] * c["h"] + 2 * math.pi / 4 * c["od"] ** 2


def losses(T, extra_G=0.0, T_extra=T_SINK):
    A = crucible_area()
    q_rad = EPS_GR * SIG * A * ((T + 273.15) ** 4 - (T_SINK + 273.15) ** 4)
    q_conv = H_AR * A * (T - T_SINK)
    q_rod = G_ROD * (T - T_SINK)
    return q_rad + q_conv + q_rod + extra_G * (T - T_extra)


def heat_up(m_al, P_abs, T_target=750.0, T_m=660.0, dt=0.05):
    """Integrate enthalpy H(t) of charge + crucible with absorbed power P_abs; returns times to melt and to T_target."""
    m_gr = crucible_mass_g()
    H, t, T = 0.0, 0.0, 25.0
    t_melt_start = t_melt_end = t_target = None
    H_m0 = m_al * h_al(T_m) + m_gr * h_gr(T_m)
    H_m1 = H_m0 + m_al * L_AL
    while t < 3600:
        H += (P_abs - losses(T)) * dt
        t += dt
        if H < H_m0:
            # invert sensible enthalpy by bisection
            lo, hi = 25.0, T_m
            for _ in range(40):
                mid = 0.5 * (lo + hi)
                if m_al * h_al(mid) + m_gr * h_gr(mid) < H:
                    lo = mid
                else:
                    hi = mid
            T = lo
        elif H < H_m1:
            T = T_m
            t_melt_start = t_melt_start or t
        else:
            t_melt_end = t_melt_end or t
            lo, hi = T_m, 1500.0
            for _ in range(40):
                mid = 0.5 * (lo + hi)
                if H_m1 + (m_al * CP_LIQ + m_gr * cp_graphite(mid)) * (mid - T_m) < H:
                    lo = mid
                else:
                    hi = mid
            T = lo
            if T >= T_target:
                t_target = t
                break
    return dict(m_al_g=m_al, m_crucible_g=m_gr, P_abs_W=P_abs, t_melt_start_s=t_melt_start, t_melt_end_s=t_melt_end,
                t_to_750C_s=t_target, E_charge_kJ=m_al * h_al(T_target) / 1e3, E_crucible_kJ=m_gr * h_gr(T_target) / 1e3,
                hold_power_750C_W=losses(T_target))


def freeze(m_al, mode, T0=750.0, T_m=660.0, freeze_range=50.0):
    """Power off; time for the charge to give up its superheat and latent heat. The latent heat is released over a
    freezing range taken as 50 C below T_m (a typical alloy's), so the average cooling rate in the mushy zone is
    freeze_range / t_f. Modes: 'in crucible' (radiation, argon, rod), 'Cu chill' (crucible base on a water-cooled
    copper block, contact conductance 2000 W/m2 K: estimate), 'water drop' (crucible dropped into water, effective
    2000 W/m2 K over the whole crucible: estimate)."""
    m_gr = crucible_mass_g()
    A_base = math.pi / 4 * CRU["od"] ** 2
    extra = 0.0
    if mode == "Cu chill":
        extra = 2000.0 * A_base
    elif mode == "water drop":
        extra = 2000.0 * crucible_area()
    dt = 0.01
    t, T = 0.0, T0
    # superheat
    while T > T_m:
        C = m_al * CP_LIQ + m_gr * cp_graphite(T)
        T -= losses(T, extra) / C * dt
        t += dt
    t_start = t
    Lrem = m_al * L_AL
    while Lrem > 0:
        Tm = T_m - freeze_range * (1 - Lrem / (m_al * L_AL))
        q = losses(Tm, extra)
        C = m_gr * cp_graphite(Tm) + m_al * cp_al(Tm)
        # latent release plus the sensible drop through the range, shared in proportion
        dE = q * dt
        Lrem -= dE * (m_al * L_AL) / (m_al * L_AL + C * freeze_range)
        t += dt
    t_f = t - t_start
    lam2 = 10.0 * t_f ** (1.0 / 3.0)    # um: lambda2 ~ 10 t_f^(1/3) for Al alloys (order of magnitude, estimate)
    return dict(mode=mode, t_superheat_s=t_start, t_freeze_s=t_f, mushy_cooling_K_s=freeze_range / t_f,
                sdas_um_estimate=lam2)


def evaporation(T_c=750.0, area=math.pi * 0.010 ** 2):
    """Zn (7075: 5.6 wt%, about 2.4 at%) and Mg (2.5 wt%, about 2.8 at%, activity coefficient 0.3: estimate) leaving a
    20 mm melt surface. Vacuum: Hertz-Knudsen, J = p sqrt(M / (2 pi R T)). Argon at 1 atm: diffusion through a 5 mm
    gas boundary layer, D = 1e-4 m2/s (estimate), J = D (p / R T) M / delta."""
    T = T_c + 273.15
    res = {}
    for el, M, x, gamma, wt in (("Zn", 0.06538, 0.024, 1.0, 0.056), ("Mg", 0.024305, 0.028, 0.3, 0.025)):
        p_pure = PV.p_vap(el, T_c)
        p = x * gamma * p_pure
        J_vac = p * math.sqrt(M / (2 * math.pi * R_GAS * T))
        J_ar = 1e-4 * (p / (R_GAS * T)) * M / 5e-3
        m_el_g = wt * 17.0
        res[el] = dict(p_pure_Pa=p_pure, p_partial_Pa=p, flux_vacuum_g_s=J_vac * area * 1e3,
                       flux_argon_g_s=J_ar * area * 1e3, charge_content_g=m_el_g,
                       time_to_lose_10pct_vacuum_s=0.1 * m_el_g / (J_vac * area * 1e3),
                       loss_10min_argon_pct=100 * J_ar * area * 1e3 * 600 / m_el_g)
    res["note"] = ("pure-element vapor pressures from Alcock et al. 1984 via desktop-lpbf/preheat_500.py (Mg's solid-range "
                   "equation and Zn's liquid one, both extrapolated to 750 C); the vacuum figures ignore liquid-side "
                   "diffusion, so they are upper bounds")
    return res


def window_geometry(tube_id=35e-3, f=254.4e-3, pivot_above_focus=0.30, beam_d=5e-3, field_half=12.5e-3,
                    h_window=0.26):
    """Non-telecentric f-theta: the chief ray to a point x of the field leaves the scan mirrors' pivot (taken 0.30 m
    above the focal plane) at angle x / f; the cone converges from the 5 mm beam at the lens. At height h above the
    sample the ray bundle spans x (1 - h / H) +- (d/2) h / f. Check that it stays inside the tube at every height up to
    the window (taken 0.26 m above the sample: an estimate of the tube length above the coil)."""
    H = pivot_above_focus
    worst = 0.0
    n = 200
    for i in range(n + 1):
        h = h_window * i / n
        edge = field_half * (1 - h / H) + 0.5 * beam_d * h / f
        worst = max(worst, edge)
    return dict(tube_radius_mm=tube_id / 2 * 1e3, field_half_mm=field_half * 1e3, max_bundle_radius_mm=worst * 1e3,
                clearance_mm=(tube_id / 2 - worst) * 1e3, h_window_m=h_window, pivot_above_focus_m=H,
                bundle_radius_at_window_mm=(field_half * (1 - h_window / H) + 0.5 * beam_d * h_window / f) * 1e3)


if __name__ == "__main__":
    res = dict(source="desktop-lpbf/200w-induction/models/furnace_casting.py",
               crucible=dict(CRU, mass_g=crucible_mass_g(), outer_area_cm2=crucible_area() * 1e4, eps=EPS_GR),
               losses_W={f"{T:.0f} C": losses(T) for T in (400.0, 600.0, 660.0, 750.0, 850.0)})
    res["heat_up"] = [heat_up(m, P) for m in (10.0, 17.0, 30.0) for P in (300.0, 600.0, 1200.0)]
    res["freeze"] = {m: freeze(17.0, m) for m in ("in crucible", "Cu chill", "water drop")}
    res["evaporation_750C"] = evaporation()
    res["laser_down_the_tube"] = window_geometry()
    (OUT / "furnace_casting.json").write_text(json.dumps(res, indent=1))
    for k, v in res.items():
        if k in ("heat_up",):
            for r in v:
                print({kk: (round(vv, 1) if isinstance(vv, float) else vv) for kk, vv in r.items()})
        elif k != "source":
            print(k, json.dumps(v, default=str)[:900])
