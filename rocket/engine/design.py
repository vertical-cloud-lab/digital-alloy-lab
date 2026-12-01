"""Engine sizing from chemical equilibrium (Cantera), then a Rao-bell chamber/nozzle contour.

    python engine/design.py        # writes out/engine.json, img/engine_of_sweep.png, img/engine_contour.png

Thermochemistry follows NASA CEA's approach: reactants enter at their formation enthalpies (ethanol and water
as liquids at 298 K, oxygen as liquid at 90.17 K), the chamber is equilibrated at constant (h, p), and the
nozzle is an isentropic expansion with shifting equilibrium (and, for comparison, frozen composition).
The gas is every C/H/O species in Cantera's `nasa_gas.yaml` (NASA 9-coefficient polynomials, the same data as
CEA, valid to 6000 K). No condensed carbon forms at these O/F.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import cantera as ct
import numpy as np
from scipy.optimize import brentq, minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P  # noqa: E402

H_ETOH_L = -277.6e3    # J/mol, C2H5OH(l), NIST WebBook
H_H2O_L = -285.83e3    # J/mol, H2O(l)
H_O2_L = -12.979e3     # J/mol, O2(l) at 90.17 K relative to the 298.15 K reference (CEA thermo.inp)
MW = dict(etoh=46.069e-3, h2o=18.015e-3, o2=31.999e-3)

_SPECIES = [sp for sp in ct.Species.list_from_file("nasa_gas.yaml")
            if set(sp.composition) <= {"C", "H", "O"} and sp.charge == 0]
GAS = ct.Solution(thermo="ideal-gas", species=_SPECIES)


def chamber(of: float, pc: float, w_etoh: float):
    """Equilibrium chamber state for 1 kg of propellant at mixture ratio `of`."""
    m_ox, m_f = of / (1 + of), 1 / (1 + of)
    n_e, n_w, n_o = w_etoh * m_f / MW["etoh"], (1 - w_etoh) * m_f / MW["h2o"], m_ox / MW["o2"]
    h = n_e * H_ETOH_L + n_w * H_H2O_L + n_o * H_O2_L          # J per kg of mixture
    # same element totals: C2H5OH == CO + CH4 + H2
    x = {"CO": n_e, "CH4": n_e, "H2": n_e, "H2O": n_w, "O2": n_o}
    GAS.TPX = 3000.0, pc, x
    GAS.equilibrate("TP")
    GAS.HP = h, pc
    GAS.equilibrate("HP")
    return GAS.s, GAS.h, GAS.T, GAS.mean_molecular_weight, GAS.cp / GAS.cv, GAS.X.copy()


def expand(s0, h0, x0, p, shifting=True):
    """Isentropic expansion to pressure p. Returns (velocity, density, T, mass flux)."""
    GAS.TPX = 2500.0, p, x0
    GAS.SP = s0, p
    if shifting:
        GAS.equilibrate("SP")
    v = math.sqrt(max(2.0 * (h0 - GAS.h), 0.0))
    return v, GAS.density, GAS.T, GAS.density * v


def performance(of, pc, pe, w_etoh, shifting=True, pa=101325.0):
    s0, h0, tc, mw, gam, x0 = chamber(of, pc, w_etoh)
    res = minimize_scalar(lambda lp: -expand(s0, h0, x0, math.exp(lp), shifting)[3],
                          bounds=(math.log(0.40 * pc), math.log(0.75 * pc)), method="bounded",
                          options={"xatol": 1e-6})
    pt = math.exp(res.x)
    vt, rt, tt, gt = expand(s0, h0, x0, pt, shifting)
    ve, re, te, ge = expand(s0, h0, x0, pe, shifting)
    cstar = pc / gt
    eps = gt / ge
    isp_vac = (ve + pe / ge) / P.G0
    isp_sl = (ve + (pe - pa) / ge) / P.G0
    return dict(of=of, tc=tc, mw=mw, gamma=gam, pt=pt, tt=tt, cstar=cstar, eps=eps, ve=ve, te=te,
                isp_vac=isp_vac, isp_sl=isp_sl, cf_sl=isp_sl * P.G0 / cstar)


# ------------------------------------------------------------------------------------------- contour
def rao_angles(eps):
    """Approximate initial/exit wall angles of an 80 % Rao bell (read off Rao's chart; conceptual use only)."""
    tab_e = [2, 4, 5, 10, 20, 30]
    thn = [17.5, 21.0, 22.0, 25.5, 28.0, 29.5]
    the = [16.0, 14.0, 13.0, 10.5, 8.5, 8.0]
    return float(np.interp(eps, tab_e, thn)), float(np.interp(eps, tab_e, the))


def contour(rt, rc, eps, conv_deg, l_star_vol, bell=0.8, n=400):
    """Gas-side wall r(x) with x = 0 at the injector face, increasing toward the exit (mm)."""
    re = rt * math.sqrt(eps)
    thn, the = rao_angles(eps)
    tc = math.radians(conv_deg)
    r_up, r_dn, r_cc = 1.5 * rt, 0.382 * rt, 1.0 * rc     # throat up/downstream radii, chamber-to-cone radius

    # convergent: cylinder -> arc r_cc (turn by tc) -> cone at tc -> arc r_up -> throat. Build backward from throat.
    # throat at x_t (unknown yet); work in local coords with throat at x = 0.
    a_up_start = (-math.sin(tc) * r_up, rt + r_up * (1 - math.cos(tc)))       # cone/arc tangent point
    # chamber arc: centre below the chamber wall, tangent to the wall (horizontal) and to the cone
    r_cone_end = rc - r_cc * (1 - math.cos(tc))                                # radius where arc meets cone
    x_cone_len = (r_cone_end - a_up_start[1]) / math.tan(tc)
    x_arc_end = a_up_start[0] - x_cone_len                                     # x where cone meets chamber arc
    x_cyl_end = x_arc_end - r_cc * math.sin(tc)

    pts = []
    # chamber arc (from cylinder end to cone)
    for t in np.linspace(0, tc, 25):
        pts.append((x_cyl_end + r_cc * math.sin(t), rc - r_cc * (1 - math.cos(t))))
    pts.append((a_up_start[0], a_up_start[1]))
    for t in np.linspace(tc, 0, 30)[1:]:
        pts.append((-math.sin(t) * r_up, rt + r_up * (1 - math.cos(t))))
    tn = math.radians(thn)
    for t in np.linspace(0, tn, 20)[1:]:
        pts.append((math.sin(t) * r_dn, rt + r_dn * (1 - math.cos(t))))
    nx, ny = pts[-1]
    ln = bell * (math.sqrt(eps) - 1) * rt / math.tan(math.radians(15))
    ex, ey = ln, re
    te = math.radians(the)
    # quadratic Bezier control point = intersection of the two tangent lines
    m1, m2 = math.tan(tn), math.tan(te)
    qx = (ey - m2 * ex - ny + m1 * nx) / (m1 - m2)
    qy = m1 * (qx - nx) + ny
    for t in np.linspace(0, 1, 60)[1:]:
        pts.append(((1 - t) ** 2 * nx + 2 * (1 - t) * t * qx + t ** 2 * ex,
                    (1 - t) ** 2 * ny + 2 * (1 - t) * t * qy + t ** 2 * ey))
    conv = np.array(pts)

    # chamber barrel length from L*: V(injector face -> throat) = L* At
    xs, rs = conv[:, 0], conv[:, 1]
    mask = xs <= 0
    v_conv = np.trapezoid(math.pi * rs[mask] ** 2, xs[mask])  # mm3, cylinder end -> throat
    v_needed = l_star_vol
    l_cyl = (v_needed - v_conv) / (math.pi * rc ** 2)
    if l_cyl < 0:
        raise ValueError("L* too small for this contraction ratio")
    x0 = x_cyl_end - l_cyl
    full = np.vstack([[x0, rc], conv])
    full[:, 0] -= x0                      # injector face at x = 0
    # resample uniformly in arc length for downstream use
    seg = np.hypot(np.diff(full[:, 0]), np.diff(full[:, 1]))
    s = np.concatenate([[0], np.cumsum(seg)])
    si = np.linspace(0, s[-1], n)
    xr = np.column_stack([np.interp(si, s, full[:, 0]), np.interp(si, s, full[:, 1])])
    x_throat = -x0
    return xr, dict(re=re, thn=thn, the=the, l_cyl=l_cyl, l_conv=-x_cyl_end, l_div=ln, x_throat=x_throat,
                    length=full[-1, 0])


def main():
    E = P.ENGINE
    pc, pe, w = E["pc"], E["pe"], E["fuel_etoh_mass_frac"]
    ofs = np.round(np.arange(0.8, 2.21, 0.05), 3)
    sweep = {}
    for ww in (0.75, 0.95):
        sweep[ww] = [performance(of, pc, pe, ww) for of in ofs]
    isp_sl = np.array([r["isp_sl"] for r in sweep[w]])
    of_peak = float(ofs[int(np.argmax(isp_sl))])
    # run slightly fuel-rich of the Isp peak (cooler gas, better coolant margin): first O/F within 1 % of peak
    of_design = float(ofs[np.argmax(isp_sl >= 0.99 * isp_sl.max())])

    shift = performance(of_design, pc, pe, w, shifting=True)
    froz = performance(of_design, pc, pe, w, shifting=False)
    isp_del = E["eta_cstar"] * E["eta_cf"] * shift["isp_sl"]
    cstar_del = E["eta_cstar"] * shift["cstar"]
    mdot = E["thrust_sl"] / (isp_del * P.G0)
    at = mdot * cstar_del / pc                      # m2
    rt = math.sqrt(at / math.pi) * 1e3             # mm
    eps = shift["eps"]
    rc = rt * math.sqrt(E["contraction"])
    xr, geo = contour(rt, rc, eps, E["conv_half_angle"], E["l_star"] * at * 1e9, E["bell_fraction"])
    tb = E["burn_time"]
    m_prop = mdot * tb
    m_ox, m_f = m_prop * of_design / (1 + of_design), m_prop / (1 + of_design)
    total_impulse = E["thrust_sl"] * tb

    out = dict(
        inputs=E,
        of_peak_isp_sl=of_peak, of=of_design,
        shifting=shift, frozen=froz,
        delivered=dict(isp_sl=isp_del, isp_vac=E["eta_cstar"] * E["eta_cf"] * shift["isp_vac"], cstar=cstar_del,
                       mdot=mdot, mdot_ox=mdot * of_design / (1 + of_design), mdot_f=mdot / (1 + of_design),
                       thrust_vac=E["thrust_sl"] + 101325 * at * eps),
        geometry=dict(rt=rt, rc=rc, re=geo["re"], dt=2 * rt, dc=2 * rc, de=2 * geo["re"], eps=eps, at_m2=at,
                      l_cyl=geo["l_cyl"], l_conv=geo["l_conv"], l_div=geo["l_div"], x_throat=geo["x_throat"],
                      length=geo["length"], theta_n=geo["thn"], theta_e=geo["the"]),
        contour_x_mm=xr[:, 0].round(4).tolist(), contour_r_mm=xr[:, 1].round(4).tolist(),
        propellant=dict(m_total=m_prop * (1 + E["residual_frac"]), m_ox=m_ox * (1 + E["residual_frac"]),
                        m_fuel=m_f * (1 + E["residual_frac"]), burn_time=tb),
        total_impulse_Ns=total_impulse,
        sweep={str(k): v for k, v in sweep.items()},
    )
    (P.OUT / "engine.json").write_text(json.dumps(out, indent=1))

    # ---------------------------------------------------------------------------------------- figures
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    P.mpl_style()
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    for i, (ww, rows) in enumerate(sweep.items()):
        lab = f"{int(ww * 100)} % ethanol"
        c = P.SERIES[i]
        axs[0].plot(ofs, [r["isp_sl"] for r in rows], color=c, label=lab)
        axs[1].plot(ofs, [r["tc"] for r in rows], color=c, label=lab)
        axs[0].annotate(lab, (ofs[-1], rows[-1]["isp_sl"]), xytext=(4, 0), textcoords="offset points",
                        color=P.INK2, va="center", fontsize=9)
        axs[1].annotate(lab, (ofs[-1], rows[-1]["tc"]), xytext=(4, 0), textcoords="offset points",
                        color=P.INK2, va="center", fontsize=9)
    for ax in axs:
        ax.axvline(of_design, color=P.AXIS, lw=1, ls="--")
        ax.set_xlabel("O/F (mass)")
        ax.set_xlim(ofs[0], ofs[-1] + 0.45)
    axs[0].scatter([of_design], [shift["isp_sl"]], s=40, color=P.SERIES[0], zorder=5, edgecolor="white", lw=1.5)
    axs[0].annotate(f"design O/F {of_design:.2f}\n{shift['isp_sl']:.0f} s ideal, {isp_del:.0f} s delivered",
                    (of_design, shift["isp_sl"]), xytext=(8, -38), textcoords="offset points", fontsize=9,
                    color=P.INK)
    axs[0].set_title("Sea-level specific impulse (ideal, shifting eq.)", loc="left")
    axs[0].set_ylabel("Isp (s)")
    axs[1].set_title("Chamber temperature", loc="left")
    axs[1].set_ylabel("Tc (K)")
    fig.suptitle(f"LOX/ethanol at Pc = {pc / 1e6:.1f} MPa, pe = {pe / 1e3:.0f} kPa (Cantera equilibrium)",
                 x=0.01, ha="left", color=P.INK2, fontsize=9)
    fig.savefig(P.IMG / "engine_of_sweep.png")
    plt.close(fig)

    # contour with wall layers
    R = P.REGEN
    x, r = xr[:, 0], xr[:, 1]
    hch = np.interp(x, [0, geo["x_throat"], geo["length"]], [R["h_chamber"], R["h_throat"], R["h_exit"]])
    fig, ax = plt.subplots(figsize=(10, 3.4))
    ax.set_axisbelow(True)
    ax.fill_between(x, r, r + R["hot_wall"], color="#c87533", lw=0, label="hot wall (liner)")
    ax.fill_between(x, r + R["hot_wall"], r + R["hot_wall"] + hch, color=P.SERIES[0], lw=0, alpha=0.85,
                    label="coolant channel (48x)")
    ax.fill_between(x, r + R["hot_wall"] + hch, r + R["hot_wall"] + hch + R["closeout"], color="#8c5a2b", lw=0,
                    label="closeout jacket")
    ax.plot(x, r, color=P.INK, lw=1.2)
    ax.axhline(0, color=P.AXIS, lw=1, ls="-.")
    g = out["geometry"]
    ax.annotate(f"throat Ø{g['dt']:.1f}", (g["x_throat"], g["rt"]), xytext=(0, -26), textcoords="offset points",
                ha="center", fontsize=9, color=P.INK, arrowprops=dict(arrowstyle="-", color=P.INK2, lw=0.8))
    ax.annotate(f"chamber Ø{g['dc']:.1f}", (g["l_cyl"] * 0.5, g["rc"]), xytext=(0, -30),
                textcoords="offset points", ha="center", fontsize=9, color=P.INK,
                arrowprops=dict(arrowstyle="-", color=P.INK2, lw=0.8))
    ax.annotate(f"exit Ø{g['de']:.1f} (ε = {eps:.2f})", (g["length"], g["re"]), xytext=(-40, -48),
                textcoords="offset points", ha="right", fontsize=9, color=P.INK,
                arrowprops=dict(arrowstyle="-", color=P.INK2, lw=0.8))
    ax.set_aspect("equal")
    ax.set_xlabel("distance from injector face (mm)")
    ax.set_ylabel("radius (mm)")
    ax.set_ylim(-5, g["rc"] + 15)
    ax.set_title(f"Regeneratively cooled chamber, {g['length']:.0f} mm injector face to exit, L* = "
                 f"{E['l_star']:.2f} m", loc="left")
    ax.legend(loc="upper right", ncol=3, fontsize=9)
    fig.savefig(P.IMG / "engine_contour.png")
    plt.close(fig)

    d = out["delivered"]
    print(f"O/F peak {of_peak:.2f}, design {of_design:.2f}; Tc {shift['tc']:.0f} K, gamma {shift['gamma']:.3f}, "
          f"MW {shift['mw']:.2f}")
    print(f"c* ideal {shift['cstar']:.0f} (frozen {froz['cstar']:.0f}) m/s; Isp_sl ideal {shift['isp_sl']:.1f} s "
          f"(frozen {froz['isp_sl']:.1f}); delivered {d['isp_sl']:.1f} s, vac {d['isp_vac']:.1f} s")
    print(f"mdot {d['mdot']:.3f} kg/s (ox {d['mdot_ox']:.3f}, fuel {d['mdot_f']:.3f}); eps {eps:.2f}")
    print(f"Dt {g['dt']:.1f} Dc {g['dc']:.1f} De {g['de']:.1f} mm; Lcyl {g['l_cyl']:.0f} Lconv {g['l_conv']:.0f} "
          f"Ldiv {g['l_div']:.0f} total {g['length']:.0f} mm")
    print(f"propellant {out['propellant']['m_total']:.1f} kg; total impulse {total_impulse / 1e3:.0f} kN s")


if __name__ == "__main__":
    main()
