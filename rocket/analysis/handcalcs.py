"""Closed-form checks: tank wall, bulkhead plate, radial-bolt joints, pressurant budget.

    python analysis/handcalcs.py      # writes out/handcalcs.json and out/handcalcs.md

Design factors: 1.5 on yield for pressure loads at MEOP (ground-tested flight hardware), burst at 2 x MEOP
below ultimate. The bolt-joint check is what changed the model from 16 x M6 to 20 x M8 per tank joint, and
the pressurant budget is what changed the COPV from 6.8 L to 9 L.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P  # noqa: E402

AL = P.MATERIALS["Al 6061-T6"]
F_BRY_6061 = 386e6        # Pa, bearing yield of 6061-T6 at e/D = 2 (MMPDS-type value)
TAU_U_88 = 480e6          # Pa, ultimate shear of a property class 8.8 bolt (~0.6 x 800 MPa)
R_HE = 2077.0             # J/kg K
B_HE = 11.8e-6            # m3/mol, second virial coefficient of helium near room temperature


def joint(n, d, minor_area, t_wall, p, r_in, edge):
    F = p * math.pi * r_in ** 2
    f = F / n
    bearing = f / (d * t_wall)
    shear = f / minor_area
    tearout = f / (2 * edge * t_wall)                 # two shear planes from the hole to the tube end
    return dict(n=n, d_mm=d * 1e3, end_load_kN=F / 1e3, per_bolt_kN=f / 1e3, bearing_MPa=bearing / 1e6,
                SF_bearing_yield=F_BRY_6061 / bearing, shear_MPa=shear / 1e6, SF_shear_ult=TAU_U_88 / shear,
                tearout_MPa=tearout / 1e6, SF_tearout_yield=0.6 * AL["sy"] / tearout)


def he_density(p, T):
    Z = 1 + B_HE * p / (8.314 * T)
    return p / (Z * R_HE * T)


def main():
    E = P.engine_result()
    T = P.TANKS
    A = P.AIRFRAME
    p = T["meop"]
    t = A["tank_wall"] * 1e-3
    r_o = A["od"] / 2 * 1e-3
    r_i = r_o - t
    r_m = r_o - t / 2
    hoop = p * r_m / t
    out = {}
    out["tank_wall"] = dict(meop_MPa=p / 1e6, hoop_MPa=hoop / 1e6, SF_yield=AL["sy"] / hoop,
                            burst_2x_MEOP_MPa=2 * hoop / 1e6, burst_below_ultimate=bool(2 * hoop < AL["su"]))
    tb = 0.016                                         # bulkhead web, simply supported circular plate
    nu = 0.33
    s_plate = 3 * (3 + nu) * p * r_i ** 2 / (8 * tb ** 2)
    out["bulkhead_web"] = dict(t_mm=tb * 1e3, sigma_MPa=s_plate / 1e6, SF_yield=AL["sy"] / s_plate)
    out["bolt_joint_first_cad_16xM6"] = joint(16, 6e-3, 17.9e-6, t, p, r_i, 9e-3)
    out["bolt_joint_now"] = joint(T["n_radial_bolts"], T["bolt_d"] * 1e-3, T["bolt_minor_area_mm2"] * 1e-6, t, p,
                                  r_i, T["bolt_edge_mm"] * 1e-3)

    # pressurant: helium to push out the usable propellant at MEOP, against the COPV blowdown
    res = P.ENGINE["residual_frac"]
    v_ox = E["propellant"]["m_ox"] / (1 + res) / T["rho_lox"]
    v_f = E["propellant"]["m_fuel"] / (1 + res) / T["rho_fuel"]
    t_ull_ox, t_ull_f = 200.0, 280.0                   # mean ullage temperatures (LOX side chills the helium)
    m_need = p / R_HE * (v_ox / t_ull_ox + v_f / t_ull_f)
    pc = P.PRESSURANT
    p_end = p + 1.0e6                                  # regulator drop-out margin
    rows = {}
    for vol_l in sorted({6.8, pc["copv_volume_l"]}):
        V = vol_l * 1e-3
        m0 = he_density(pc["copv_p0"], 293.0) * V
        T_ad = 293.0 * (p_end / pc["copv_p0"]) ** (0.4)         # adiabatic blowdown (gamma 5/3)
        m_ad = m0 - he_density(p_end, T_ad) * V
        m_iso = m0 - he_density(p_end, 293.0) * V
        rows[f"{vol_l:.1f} L"] = dict(fill_kg=m0, usable_adiabatic_kg=m_ad, usable_isothermal_kg=m_iso,
                                      margin_adiabatic=m_ad / m_need, margin_isothermal=m_iso / m_need)
    out["pressurant"] = dict(needed_kg=m_need, expelled_volume_L=(v_ox + v_f) * 1e3, bottles=rows,
                             p_end_MPa=p_end / 1e6)
    (P.OUT / "handcalcs.json").write_text(json.dumps(out, indent=1))

    w, b = out["tank_wall"], out["bulkhead_web"]
    j0, j1 = out["bolt_joint_first_cad_16xM6"], out["bolt_joint_now"]
    L = ["# Hand calculations", "",
         f"- **Tank wall** (8 in x 0.125 in 6061-T6) at MEOP {w['meop_MPa']:.1f} MPa: hoop {w['hoop_MPa']:.0f} MPa, "
         f"SF {w['SF_yield']:.2f} on yield; at 2 x MEOP {w['burst_2x_MEOP_MPa']:.0f} MPa, below the 310 MPa "
         "ultimate.",
         f"- **Bulkhead web**, 16 mm, simply supported: {b['sigma_MPa']:.0f} MPa, SF {b['SF_yield']:.2f} on yield.",
         f"- **Radial-bolt tank joints**, end load {j1['end_load_kN']:.0f} kN at MEOP:",
         f"  - first CAD, 16 x M6 at 9 mm from the tube end: bearing {j0['bearing_MPa']:.0f} MPa "
         f"(SF {j0['SF_bearing_yield']:.2f}), tear-out SF {j0['SF_tearout_yield']:.2f}. **Too weak.**",
         f"  - now, {j1['n']} x M{j1['d_mm']:.0f} at {P.TANKS['bolt_edge_mm']:.0f} mm: bearing "
         f"{j1['bearing_MPa']:.0f} MPa (SF {j1['SF_bearing_yield']:.2f}), bolt shear SF {j1['SF_shear_ult']:.2f} on "
         f"ultimate (class 8.8), tear-out SF {j1['SF_tearout_yield']:.2f}.",
         f"- **Pressurant**: {out['pressurant']['needed_kg']:.3f} kg of helium pushes out "
         f"{out['pressurant']['expelled_volume_L']:.1f} L at MEOP (ullage 200 K LOX side, 280 K fuel side); the "
         f"bottle blows down from {P.PRESSURANT['copv_p0'] / 1e6:.0f} to {out['pressurant']['p_end_MPa']:.1f} MPa:"]
    for k, v in rows.items():
        L.append(f"  - {k}: usable {v['usable_adiabatic_kg']:.3f} kg (adiabatic) to {v['usable_isothermal_kg']:.3f} "
                 f"kg (isothermal), {v['margin_adiabatic']:.2f}x to {v['margin_isothermal']:.2f}x of the need.")
    (P.OUT / "handcalcs.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
