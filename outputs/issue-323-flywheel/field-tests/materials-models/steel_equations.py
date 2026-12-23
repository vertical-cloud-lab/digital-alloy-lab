#!/usr/bin/env python
"""Issue #323, task 4: steel metallurgy equations for flywheel rotor forgings.

(a) Grossmann ideal critical diameter D_I from the ASTM A255 multiplying factors (Table 5 of
    ASTM A255 "Standard Test Methods for Determining Hardenability of Steel"; carbon base factor for
    ASTM grain size No. 7, in inches). D_I is converted to the largest round, and the largest plate,
    that reach 50 % martensite at the centre under a Grossmann quench severity H, by equating the
    centre "half-temperature time" of the ideally quenched bar (H = inf) with that of the real section
    (analytical Bessel / Fourier series, constant thermal diffusivity -- which cancels out).
(b) Andrews (1965) linear Ms and Ac1/Ac3 formulas, J. Iron Steel Inst. 203, 721-727.
    Koistinen & Marburger (1959) martensite fraction f = 1 - exp(-0.011 (Ms - T)), Acta Metall. 7, 59.
    Radial growth of a disk if retained austenite transforms in service, and the unbalance that a
    non-uniform transformation would cause, expressed as an ISO 21940-11 balance grade G = e * Omega.

Writes steel_equations_results.json and fig_hardenability.png next to this script.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import j0, j1, jn_zeros

HERE = Path(__file__).resolve().parent
INCH = 25.4

STEELS = {  # wt %, nominal mid-spec
    "AISI 4340": dict(C=0.40, Mn=0.70, Si=0.25, Ni=1.80, Cr=0.80, Mo=0.25, Cu=0.0, V=0.0),
    "300M (4340 + Si + V)": dict(C=0.42, Mn=0.75, Si=1.60, Ni=1.80, Cr=0.80, Mo=0.40, Cu=0.0, V=0.08),
    "4330V (mod.)": dict(C=0.30, Mn=0.85, Si=0.25, Ni=1.80, Cr=0.85, Mo=0.42, Cu=0.0, V=0.08),
    "26NiCrMoV14-5 (3.5NiCrMoV rotor)": dict(C=0.26, Mn=0.30, Si=0.05, Ni=3.50, Cr=1.50, Mo=0.40, Cu=0.0, V=0.10),
}
# ASTM A255 Table 5 validity limits for the alloy factors (wt %)
LIMITS = dict(Mn=1.95, Si=2.00, Ni=2.00, Cr=1.75, Mo=0.55, Cu=0.55, V=0.20, C=0.90)

# Grossmann quench severity H (1/inch), classic table values
QUENCHES = {"oil, moderate agitation (H=0.35)": 0.35, "oil, good agitation (H=0.5)": 0.5,
            "water, still (H=1.0)": 1.0, "water, strong agitation (H=2.0)": 2.0}


def carbon_factor(C):
    """D_I base (inch) for ASTM grain size 7, A255 Table 5."""
    if C <= 0.39:
        return 0.54 * C
    if C <= 0.55:
        return 0.171 + 0.001 * C + 0.265 * C ** 2
    if C <= 0.65:
        return 0.115 + 0.268 * C - 0.038 * C ** 2
    if C <= 0.75:
        return 0.143 + 0.2 * C
    return 0.062 + 0.409 * C - 0.135 * C ** 2


def alloy_factors(c):
    Mn = c["Mn"]
    return {
        "Mn": 3.3333 * Mn + 1.0 if Mn <= 1.20 else 5.10 * Mn - 1.12,
        "Si": 1.0 + 0.7 * c["Si"],
        "Ni": 1.0 + 0.363 * c["Ni"],
        "Cr": 1.0 + 2.16 * c["Cr"],
        "Mo": 1.0 + 3.00 * c["Mo"],
        "Cu": 1.0 + 0.365 * c["Cu"],
        "V": 1.0 + 1.73 * c["V"],
    }


def ideal_diameter(c):
    f = alloy_factors(c)
    DI = carbon_factor(c["C"]) * np.prod(list(f.values()))
    outside = [k for k, lim in LIMITS.items() if c.get(k, 0) > lim]
    return DI, f, outside


# ---- heat-flow conversion between D_I and real sections ----------------------------------------
def _roots_cyl(Bi, n=40):
    if np.isinf(Bi):
        return jn_zeros(0, n)
    g = lambda z: z * j1(z) - Bi * j0(z)  # noqa: E731
    z0 = np.concatenate([[1e-9], jn_zeros(0, n)])  # one root in each interval (z0_{k-1}, z0_k)
    return np.array([brentq(g, z0[k] + 1e-12, z0[k + 1] - 1e-12) for k in range(n)])


def _roots_slab(Bi, n=40):
    if np.isinf(Bi):
        return (np.arange(n) + 0.5) * np.pi
    g = lambda z: z * np.tan(z) - Bi  # noqa: E731
    return np.array([brentq(g, k * np.pi + 1e-12, k * np.pi + np.pi / 2 - 1e-12) for k in range(n)])


def fo_half(Bi, geom):
    """Fourier number at which the centre reaches theta/theta0 = 0.5."""
    if geom == "cyl":
        z = _roots_cyl(Bi)
        C = 2 / z * j1(z) / (j0(z) ** 2 + j1(z) ** 2)
    else:
        z = _roots_slab(Bi)
        C = 4 * np.sin(z) / (2 * z + np.sin(2 * z))
    f = lambda Fo: np.sum(C * np.exp(-z ** 2 * Fo)) - 0.5  # noqa: E731
    return brentq(f, 1e-5, 50.0 + (0.0 if np.isinf(Bi) else 5.0 / Bi))


FO_IDEAL = fo_half(np.inf, "cyl")


def t_half(size_in, H, geom):
    """Centre half-temperature time in units of 1/alpha (inch^2): Fo * (half size)^2."""
    Bi = H * size_in  # Bi = h R / k = 2 H R = H * D  (Grossmann H = h / 2k, 1/inch)
    return fo_half(Bi, geom) * (size_in / 2) ** 2


def critical_size(DI, H, geom):
    """Largest round diameter or plate thickness (inch) with the same centre cooling as the D_I bar."""
    target = FO_IDEAL * (DI / 2) ** 2
    return brentq(lambda s: t_half(s, H, geom) - target, 0.05, 200)


def required_DI(size_in, H, geom):
    return 2 * np.sqrt(t_half(size_in, H, geom) / FO_IDEAL)


# ---- transformation temperatures, retained austenite ----------------------------------------------
def andrews_ms(c):
    return 539 - 423 * c["C"] - 30.4 * c["Mn"] - 17.7 * c["Ni"] - 12.1 * c["Cr"] - 7.5 * c["Mo"]


def andrews_ac3(c):
    return 910 - 203 * np.sqrt(c["C"]) - 15.2 * c["Ni"] + 44.7 * c["Si"] + 104 * c["V"] + 31.5 * c["Mo"]


def andrews_ac1(c):
    return 723 - 10.7 * c["Mn"] - 16.9 * c["Ni"] + 29.1 * c["Si"] + 16.9 * c["Cr"]


def km_retained(Ms, Tq):
    return float(np.exp(-0.011 * (Ms - Tq))) if Tq < Ms else 1.0


def main():
    plate_m = 0.15
    R_disk, h_disk = 0.80, 0.15
    rho, sig_y, nu = 7850.0, 1000.0e6, 0.29
    res = {"method": {"FO_half_ideal_cyl": FO_IDEAL}, "steels": {}}
    for name, c in STEELS.items():
        DI, f, outside = ideal_diameter(c)
        row = {"composition_wt_pct": c, "carbon_base_in": carbon_factor(c["C"]), "factors": f,
               "D_I_in": DI, "D_I_mm": DI * INCH, "outside_A255_range": outside, "quench": {}}
        for q, H in QUENCHES.items():
            D = critical_size(DI, H, "cyl")
            T = critical_size(DI, H, "slab")
            row["quench"][q] = {"H": H, "max_round_mm": D * INCH, "max_plate_mm": T * INCH,
                                "required_DI_for_150mm_plate_mm": required_DI(plate_m * 1000 / INCH, H, "slab") * INCH,
                                "through_hardens_150mm_plate": bool(T * INCH >= plate_m * 1000)}
        Ms = andrews_ms(c)
        row["Ms_C"] = Ms
        row["Ac1_C"] = andrews_ac1(c)
        row["Ac3_C"] = andrews_ac3(c)
        row["retained_austenite_KM"] = {str(T): km_retained(Ms, T) for T in (20, -80, -196)}
        res["steels"][name] = row
    res["maraging_18Ni300"] = ("Air-hardening Fe-18Ni-Co-Mo-Ti martensite: the ideal-diameter method and Andrews' "
                               "formulas do not apply (outside their composition ranges).")

    # Dimensional stability of the baseline disk (materials.json): R = 0.8 m, t = 0.15 m, 4340 Q&T.
    omega_max = np.sqrt(8 * 0.6 * sig_y / ((3 + nu) * rho * R_disk ** 2))  # solid disk, centre stress = 0.6 sy
    m_disk = rho * np.pi * R_disk ** 2 * h_disk
    dV = 0.04  # austenite -> martensite volume change, approx. (brief); ~3-4.5 % depending on C
    stab = {"omega_max_rad_s": omega_max, "rpm_max": omega_max * 60 / (2 * np.pi),
            "tip_speed_m_s": omega_max * R_disk, "disk_mass_kg": m_disk, "dV_over_V": dV, "cases": []}
    for name in ("AISI 4340", "26NiCrMoV14-5 (3.5NiCrMoV rotor)"):
        for Tq in (20, -80):
            fRA = res["steels"][name]["retained_austenite_KM"][str(Tq)]
            eps = dV * fRA / 3  # linear strain if all retained austenite transforms
            dr = eps * R_disk
            asym = 0.10  # u_r = eps r (1 + a cos theta): centre-of-mass shift e = a eps R / 3
            e = asym * eps * R_disk / 3
            G_max = e * 1000 * omega_max  # mm/s
            stab["cases"].append({"steel": name, "quench_T_C": Tq, "retained_austenite": fRA,
                                  "linear_strain": eps, "radial_growth_mm": dr * 1000,
                                  "asymmetry": asym, "eccentricity_um": e * 1e6,
                                  "G_at_omega_max_mm_s": G_max, "G_at_half_speed_mm_s": G_max / 2,
                                  "unbalance_force_kN_at_omega_max": m_disk * e * omega_max ** 2 / 1000})
    res["dimensional_stability"] = stab
    (HERE / "steel_equations_results.json").write_text(json.dumps(res, indent=1))

    print("FO_half ideal cylinder = %.4f" % FO_IDEAL)
    for name, r in res["steels"].items():
        print("== %s: D_I = %.2f in (%.0f mm), outside A255 range: %s; Ms %.0f C, Ac1 %.0f, Ac3 %.0f; RA(20C) %.3f"
              % (name, r["D_I_in"], r["D_I_mm"], r["outside_A255_range"], r["Ms_C"], r["Ac1_C"], r["Ac3_C"],
                 r["retained_austenite_KM"]["20"]))
        for q, v in r["quench"].items():
            print("   %-36s round %.0f mm, plate %.0f mm, 150 mm plate needs D_I %.0f mm -> %s"
                  % (q, v["max_round_mm"], v["max_plate_mm"], v["required_DI_for_150mm_plate_mm"],
                     "YES" if v["through_hardens_150mm_plate"] else "no"))
    print("omega_max %.0f rad/s (%.0f rpm), tip %.0f m/s, mass %.0f kg" % (
        stab["omega_max_rad_s"], stab["rpm_max"], stab["tip_speed_m_s"], stab["disk_mass_kg"]))
    for cse in stab["cases"]:
        print("  ", {k: (round(v, 5) if isinstance(v, float) else v) for k, v in cse.items()})
    plot(res)


def plot(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, str(HERE))
    from style import apply_style, COLORS, TEXT, TEXT2
    apply_style()
    names = list(res["steels"])
    qs = list(QUENCHES)
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    w = 0.18
    x = np.arange(len(names))
    for i, q in enumerate(qs):
        vals = [res["steels"][n]["quench"][q]["max_plate_mm"] for n in names]
        ax.bar(x + (i - 1.5) * w, vals, width=w * 0.9, color=COLORS[i], label="plate, " + q)
        for xx, v in zip(x + (i - 1.5) * w, vals):
            ax.text(xx, v + 3, "%.0f" % v, ha="center", va="bottom", fontsize=7.5, color=TEXT)
    di = [res["steels"][n]["D_I_mm"] for n in names]
    ax.hlines(di, x - 0.36, x + 0.36, color=TEXT, lw=2, zorder=5, label="ideal critical diameter D_I (round, H = inf)")
    for xx, v in zip(x, di):
        ax.text(xx + 0.38, v, "D_I %.0f" % v, va="center", ha="left", fontsize=8, color=TEXT)
    ax.axhline(150, color=TEXT2, lw=1.5, ls=(0, (4, 2)), label="150 mm baseline disk thickness")
    labels = [n.replace(" (", "\n(") + ("\n[Ni outside A255 range]" if res["steels"][n]["outside_A255_range"] else "")
              for n in names]
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylabel("Largest section with 50 % martensite at centre (mm)")
    ax.set_title("Through-hardening: ASTM A255 D_I converted to plate thickness (centre half-temperature time)",
                 loc="left", fontsize=10.5)
    ax.legend(fontsize=8, loc="upper left", ncol=2)
    ax.set_ylim(0, max(di) * 1.3)
    ax.set_xlim(-0.55, len(names) - 0.5 + 0.3)
    fig.tight_layout()
    fig.savefig(HERE / "fig_hardenability.png", dpi=120, facecolor="white")


if __name__ == "__main__":
    main()
