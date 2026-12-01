"""1-D regenerative-cooling march for the printed chamber, for several wall alloys.

    python analysis/regen.py      # writes out/regen.json, img/regen_wall_temps.png, img/regen_channels.png

Hot gas: Bartz (1957) with the sigma property correction (omega = 0.6), properties of the equilibrium chamber
gas from Cantera (GRI-Mech 3.0 transport), isentropic Mach number from the area ratio with frozen gamma,
recovery factor Pr^(1/3). Optional fuel film cooling lowers the adiabatic wall temperature with a simple
film-effectiveness decay. Coolant: the 75 % ethanol-water fuel, counter-flow from the exit manifold to the
injector, Gnielinski Nusselt number with Petukhov/Haaland friction (roughness ks), rib fin efficiency.
Wall: 1-D conduction through the hot wall with k(T). Each station solves q_gas = q_wall = q_coolant.
This is a design-screening model: Bartz is known to over-predict small-engine throat flux, so the
conclusions are comparative (which alloy, which channel layout), not a substitute for a test.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import cantera as ct
import numpy as np
from scipy.optimize import brentq

import itertools

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P  # noqa: E402

# wall alloys: k(T) [W/m K] as linear fits, allowable hot-wall temperature [K]
WALLS = {
    "GRCop-42 (LPBF+HIP)": dict(k=lambda T: 330.0 - 0.03 * (T - 300.0), t_max=1000.0, color=P.SERIES[1]),
    "CuCrZr (LPBF, aged)": dict(k=lambda T: 320.0 - 0.03 * (T - 300.0), t_max=800.0, color=P.SERIES[2]),
    "Inconel 718 (LPBF+HIP)": dict(k=lambda T: 11.4 + 0.0137 * (T - 293.0), t_max=1000.0, color=P.SERIES[0]),
    "AlSi10Mg (LPBF)": dict(k=lambda T: 140.0, t_max=500.0, color=P.SERIES[6]),
}
T_SAT_COOLANT = 490.0     # K, estimated bubble point of 75 % ethanol-water near 3.6 MPa (Lee-Kesler for
                          # ethanol gives 485 K; water raises it a little). Guard against film boiling.
DP_MAX = 1.0e6            # Pa, coolant pressure-drop budget (tank 3.8 MPa -> Pc 2.5 MPa + injector + lines)


def coolant_props(T):
    """75 % w/w ethanol-water, liquid. Simple fits around 290-450 K."""
    rho = 856.0 - 0.85 * (T - 293.0)
    cp = 2950.0 + 4.0 * (T - 293.0)
    mu = 2.2e-3 * math.exp(1700.0 * (1.0 / T - 1.0 / 293.0))
    k = 0.23 - 1.5e-4 * (T - 293.0)
    return rho, cp, mu, k


def gas_props(E):
    gas = ct.Solution("gri30.yaml")
    ch = E["shifting"]
    # recompute the chamber composition with the NASA species set, then map onto GRI species for transport
    sys.path.insert(0, str(P.ROOT / "engine"))
    import design as D  # noqa: E402
    D.chamber(E["of"], P.ENGINE["pc"], P.ENGINE["fuel_etoh_mass_frac"])
    x = {n: D.GAS.X[i] for i, n in enumerate(D.GAS.species_names) if n in gas.species_names and D.GAS.X[i] > 1e-6}
    gas.TPX = ch["tc"], P.ENGINE["pc"], x
    return dict(mu=gas.viscosity, cp=gas.cp_mass, k=gas.thermal_conductivity,
                pr=gas.viscosity * gas.cp_mass / gas.thermal_conductivity, gamma=gas.cp / gas.cv, T0=ch["tc"])


def mach_from_area(ar, g, supersonic):
    f = lambda M: (1 / M) * ((2 / (g + 1)) * (1 + (g - 1) / 2 * M * M)) ** ((g + 1) / (2 * (g - 1))) - ar  # noqa
    if abs(ar - 1) < 1e-9:
        return 1.0
    return brentq(f, 1.0 + 1e-9, 10.0) if supersonic else brentq(f, 1e-4, 1.0 - 1e-9)


def friction(Re, rel_rough):
    if Re < 2300:
        return 64.0 / Re
    return (-1.8 * math.log10((rel_rough / 3.7) ** 1.11 + 6.9 / Re)) ** -2       # Haaland


def march(E, gp, wall, R, t_wall_gas=None, ks=20e-6, p_in=3.6e6, n=160):
    x = np.array(E["contour_x_mm"]) * 1e-3
    r = np.array(E["contour_r_mm"]) * 1e-3
    g = E["geometry"]
    xt = g["x_throat"] * 1e-3
    rt = g["rt"] * 1e-3
    dt = 2 * rt
    at = math.pi * rt ** 2
    rc_curv = 1.5 * rt * 0.5 + 0.382 * rt * 0.5       # mean throat radius of curvature
    cstar = E["delivered"]["cstar"]
    pc = P.ENGINE["pc"]
    mdot_c = E["delivered"]["mdot_f"]
    gam, T0, pr = gp["gamma"], gp["T0"], gp["pr"]
    rec = pr ** (1 / 3)
    L = x[-1]
    xs = np.linspace(x[-1], x[0], n)                    # coolant flows exit -> injector
    rs = np.interp(xs, x, r)
    h_ch = np.interp(xs, [0, xt, L], np.array([R["h_chamber"], R["h_throat"], R["h_exit"]]) * 1e-3)
    tw = R["hot_wall"] * 1e-3
    N = R["n_channels"]
    frac = 1 - R["rib_frac"]
    Tc, p = 293.0, p_in
    out = []
    for i, (xi, ri, hi) in enumerate(zip(xs, rs, h_ch)):
        A = math.pi * ri ** 2
        M = mach_from_area(A / at, gam, supersonic=xi > xt)
        fac = 1 + (gam - 1) / 2 * M * M
        Taw = T0 * (1 + rec * (gam - 1) / 2 * M * M) / fac
        if t_wall_gas:                                   # barrier cooling: fuel-rich outer row sets the
            Taw = t_wall_gas * (1 + rec * (gam - 1) / 2 * M * M) / fac   # near-wall stagnation temperature
        rm = ri + tw + hi / 2
        pitch = 2 * math.pi * rm / N
        w = pitch * frac
        rib = pitch - w
        Ac = w * hi
        Dh = 4 * Ac / (2 * (w + hi))
        rho, cp, mu, kc = coolant_props(Tc)
        mdot_ch = mdot_c / N
        v = mdot_ch / (rho * Ac)
        Re = rho * v * Dh / mu
        Prc = mu * cp / kc
        f = friction(Re, ks / Dh)
        Nu = (f / 8) * (Re - 1000) * Prc / (1 + 12.7 * math.sqrt(f / 8) * (Prc ** (2 / 3) - 1))   # Gnielinski
        hc = Nu * kc / Dh
        k_wall = lambda T, _k=wall["k"]: max(_k(min(max(T, 250.0), 2000.0)), 1.0)  # noqa: E731

        def resid(Twg):
            sig = 1 / ((0.5 * Twg / T0 * fac + 0.5) ** 0.68 * fac ** 0.12)
            hg = (0.026 / dt ** 0.2 * (gp["mu"] ** 0.2 * gp["cp"] / pr ** 0.6) * (pc / cstar) ** 0.8 *
                  (dt / rc_curv) ** 0.1 * (at / A) ** 0.9 * sig)
            q = hg * (Taw - Twg)
            Twc = Twg - q * tw / k_wall(0.5 * (Twg + Tc + 50))
            m_f = math.sqrt(2 * hc / (k_wall(Twc) * rib)) if rib > 0 else 0
            eta_f = math.tanh(m_f * hi) / (m_f * hi) if m_f * hi > 1e-9 else 1.0
            hce = hc * (w + 2 * eta_f * hi) / pitch
            return q - hce * (Twc - Tc), q, Twc, hg
        Twg = brentq(lambda T: resid(T)[0], Tc + 1e-3, Taw - 1e-3)
        _, q, Twc, hg = resid(Twg)
        out.append(dict(x_mm=xi * 1e3, r_mm=ri * 1e3, mach=M, Taw=Taw, hg=hg, q=q, Twg=Twg, Twc=Twc, Tcool=Tc,
                        v=v, Re=Re, hc=hc, w_mm=w * 1e3, h_mm=hi * 1e3, p=p))
        if i + 1 < len(xs):
            ds = math.hypot(xs[i + 1] - xi, rs[i + 1] - ri)
            Q = q * 2 * math.pi * ri * ds
            Tc += Q / (mdot_c * cp)
            p -= f * ds / Dh * rho * v * v / 2
    return out


def wall_gas_temperature(of_wall):
    sys.path.insert(0, str(P.ROOT / "engine"))
    import design as D  # noqa: E402
    return D.chamber(of_wall, P.ENGINE["pc"], P.ENGINE["fuel_etoh_mass_frac"])[2]


def search(E, gp, alloy="GRCop-42 (LPBF+HIP)"):
    """Smallest coolant pressure drop that keeps a GRCop-42 wall under its limit and the coolant-side wall below
    the coolant bubble point. Barrier O/F None = no barrier cooling."""
    g = WALLS[alloy]
    best, table = None, []
    for of_w, ht, hc, he, rib in itertools.product([None, 0.9, 0.8, 0.7, 0.6, 0.5], [0.7, 0.9, 1.1],
                                                   [0.8, 1.0, 1.4], [0.7, 0.9, 1.2], [0.55, 0.65, 0.72]):
        R = dict(P.REGEN, h_throat=ht, h_chamber=hc, h_exit=he, rib_frac=rib)
        tw = wall_gas_temperature(of_w) if of_w else None
        try:
            rows = march(E, gp, g, R, t_wall_gas=tw, n=90)
        except ValueError:
            continue
        twg, twc = max(r["Twg"] for r in rows), max(r["Twc"] for r in rows)
        dp = rows[0]["p"] - rows[-1]["p"]
        ok = twg <= g["t_max"] and twc <= T_SAT_COOLANT and dp <= DP_MAX
        table.append(dict(of_wall=of_w, h_throat=ht, h_chamber=hc, h_exit=he, rib_frac=rib, max_Twg=twg,
                          max_Twc=twc, dp_MPa=dp / 1e6, ok=ok))
        # prefer no barrier cooling, then the leanest barrier (highest near-wall O/F), then the lowest drop
        key = (of_w is not None, -(of_w or 9.9), dp)
        if ok and (best is None or key < best[0]):
            best = (key, R, of_w, tw)
    return best, table


def main():
    E = P.engine_result()
    gp = gas_props(E)
    base = march(E, gp, WALLS["GRCop-42 (LPBF+HIP)"], P.REGEN)
    per_alloy = {}
    for name in WALLS:
        b, t = search(E, gp, name)
        per_alloy[name] = None if b is None else dict(barrier_of_wall=b[2], layout={k: b[1][k] for k in (
            "h_throat", "h_chamber", "h_exit", "rib_frac")}, dp_MPa=b[0][2] / 1e6)
        if name.startswith("GRCop"):
            best, table = b, t
    if best is None:
        raise SystemExit("no channel layout in the grid cools the wall")
    _, R, of_w, tw = best
    res = {}
    for name, wall in WALLS.items():
        res[name] = march(E, gp, wall, R, t_wall_gas=tw)
    smooth = march(E, gp, WALLS["GRCop-42 (LPBF+HIP)"], R, t_wall_gas=tw, ks=1e-6)
    summ = {}
    for name, rows in res.items():
        tmax = max(r["Twg"] for r in rows)
        twc = max(r["Twc"] for r in rows)
        summ[name] = dict(max_hot_wall_K=tmax, max_coolant_wall_K=twc, allowable_K=WALLS[name]["t_max"],
                          ok=bool(tmax <= WALLS[name]["t_max"] and twc <= T_SAT_COOLANT),
                          coolant_out_K=rows[-1]["Tcool"], dp_MPa=(rows[0]["p"] - rows[-1]["p"]) / 1e6,
                          peak_flux_MW_m2=max(r["q"] for r in rows) / 1e6)
    summ["GRCop-42 smooth channels (machined, ks 1 um)"] = dict(
        dp_MPa=(smooth[0]["p"] - smooth[-1]["p"]) / 1e6, max_hot_wall_K=max(r["Twg"] for r in smooth))
    summ["baseline layout, no barrier cooling (params.REGEN)"] = dict(
        max_hot_wall_K=max(r["Twg"] for r in base), max_coolant_wall_K=max(r["Twc"] for r in base),
        dp_MPa=(base[0]["p"] - base[-1]["p"]) / 1e6)
    (P.OUT / "regen.json").write_text(json.dumps(dict(
        gas=gp, summary=summ, chosen_layout=R, barrier_of_wall=of_w, barrier_wall_gas_T_K=tw,
        per_alloy_leanest_barrier=per_alloy,
        t_sat_coolant_K=T_SAT_COOLANT, search=table, stations={k: v[::4] for k, v in res.items()}),
        indent=1, default=float))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    P.mpl_style()
    fig, ax = plt.subplots(figsize=(9.5, 4.4))
    xt = E["geometry"]["x_throat"]
    for name, rows in res.items():
        xx = [r["x_mm"] for r in rows]
        ax.plot(xx, [r["Twg"] for r in rows], color=WALLS[name]["color"], label=name.split(" (")[0])
    peaks = {n: max(r["Twg"] for r in rows) for n, rows in res.items()}
    ax.annotate(f"Inconel 718: {peaks['Inconel 718 (LPBF+HIP)']:.0f} K", (xt, peaks["Inconel 718 (LPBF+HIP)"]),
                xytext=(10, 6), textcoords="offset points", fontsize=8.5, color=P.INK)
    ax.annotate(f"AlSi10Mg: {peaks['AlSi10Mg (LPBF)']:.0f} K (over its ~500 K limit)", (xt, peaks["AlSi10Mg (LPBF)"]),
                xytext=(14, 22), textcoords="offset points", fontsize=8.5, color=P.INK,
                arrowprops=dict(arrowstyle="-", color=P.INK2, lw=0.7))
    ax.annotate(f"GRCop-42 and CuCrZr: {peaks['GRCop-42 (LPBF+HIP)']:.0f} K", (xt, peaks["GRCop-42 (LPBF+HIP)"]),
                xytext=(14, -26), textcoords="offset points", fontsize=8.5, color=P.INK,
                arrowprops=dict(arrowstyle="-", color=P.INK2, lw=0.7))
    rows = res["GRCop-42 (LPBF+HIP)"]
    ax.plot([r["x_mm"] for r in rows], [r["Tcool"] for r in rows], color=P.INK2, lw=1.4, ls=":",
            label="coolant bulk")
    for lim, txt in ((1000, "GRCop-42 / IN718 limit"), (800, "CuCrZr limit"), (500, "AlSi10Mg limit")):
        ax.axhline(lim, color=P.AXIS, lw=0.9, ls=(0, (3, 3)))
        ax.text(2, lim + 6, txt, color=P.INK2, fontsize=8, va="bottom")
    ax.axvline(xt, color=P.AXIS, lw=1, ls="--")
    ax.text(xt + 2, 262, "throat", color=P.INK2, fontsize=8.5, va="bottom")
    ax.set_ylim(250, 1080)
    ax.set_xlabel("distance from injector face (mm)")
    ax.set_ylabel("temperature (K)")
    ax.set_title("Gas-side wall temperature by wall alloy (same channels, 1 mm hot wall, barrier O/F 0.5)",
                 loc="left")
    ax.legend(fontsize=8.5, loc="upper right", ncol=1)
    fig.savefig(P.IMG / "regen_wall_temps.png")
    plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    axs[0].plot([r["x_mm"] for r in rows], [r["q"] / 1e6 for r in rows], color=P.SERIES[1])
    axs[0].set_title("Heat flux into the wall (Bartz)", loc="left")
    axs[0].set_ylabel("MW/m²")
    axs[1].plot([r["x_mm"] for r in rows], [r["v"] for r in rows], color=P.SERIES[0])
    axs[1].set_title("Coolant velocity in the channels", loc="left")
    axs[1].set_ylabel("m/s")
    for a in axs:
        a.set_xlabel("distance from injector face (mm)")
        a.axvline(xt, color=P.AXIS, lw=1, ls="--")
    fig.savefig(P.IMG / "regen_flux_velocity.png")
    plt.close(fig)
    for k, v in per_alloy.items():
        print("leanest barrier", k, v)
    print("chosen", {k: R[k] for k in ("h_throat", "h_chamber", "h_exit", "rib_frac")}, "barrier O/F", of_w,
          "T_wall_gas", tw)
    for k, v in summ.items():
        print(k, {a: (round(float(b), 2) if isinstance(b, (float, np.floating)) else b) for a, b in v.items()})


if __name__ == "__main__":
    main()
