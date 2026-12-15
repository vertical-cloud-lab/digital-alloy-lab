"""Closed-form checks that tie alloy properties to flywheel vibration, life and thermal stability.

1. Zener thermoelastic damping (TED): Q^-1 = Delta_E * w tau / (1 + (w tau)^2),
   Delta_E = E alpha^2 T / (rho c_p), tau = h^2 / (pi^2 D_th), D_th = k / (rho c_p)   (Zener 1937/1948)
2. Snoek relaxation of interstitial C in ferrite: tau = tau0 exp(H/RT), H = 84 kJ/mol; peak where w tau = 1.
   tau0 fixed so the 1 Hz peak sits at 313 K (40 C), the textbook position (Nowick & Berry 1972).
3. Charge/discharge fatigue of a solid disk: stress at the centre scales with w^2, so cycling between
   50 % and 100 % speed gives R = 0.25. Murakami sqrt(area) model for the allowable inclusion,
   sigma_w = 1.56 (HV + 120) / sqrt(area)^(1/6) * ((1 - R)/2)^alpha, alpha = 0.226 + HV 1e-4 (Murakami 2002),
   and Paris-law growth of an embedded penny crack, dK = (2/pi) dS sqrt(pi a),
   da/dN = C (dK^m - dK_th^m) (Klesnil-Lukas threshold form) with Barsom's martensitic-steel constants
   C = 1.36e-10 m/cycle, m = 2.25 (MPa sqrt m) and dK_th = 5 MPa sqrt m (typical for steels near R = 0.25).
4. Thermal bow: a side-to-side temperature difference dT across a shaft of diameter D bends it to a
   mid-span bow delta = alpha dT L^2 / (8 D); the disk mass then carries specific unbalance e = delta and
   balance grade G = e * Omega. For a given heat-flux asymmetry dT ~ q/k, so bow scales with alpha/k.
Writes damping_fatigue_thermal.json next to this script.
"""
import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
D = json.loads((HERE.parent / "materials.json").read_text())
MAT, ROT = D["materials"], D["baseline_rotor"]
R_GAS = 8.314
out = {}

# ---------- 1. Zener TED ----------
ted = []
for name in ["AISI 4340 Q&T", "18Ni(300) maraging", "Ti-6Al-4V", "Al 7075-T6"]:
    m = MAT[name]
    E, a, rho, cp, k = m["E"] * 1e9, m["alpha"], m["rho"], m["cp"], m["k"]
    dE = E * a**2 * 300.0 / (rho * cp)
    Dth = k / (rho * cp)
    for h, part in [(0.20, "shaft, 200 mm"), (0.15, "disk, 150 mm thick"), (0.01, "hub web, 10 mm"), (0.001, "1 mm sleeve")]:
        tau = h**2 / (math.pi**2 * Dth)
        f_peak = 1 / (2 * math.pi * tau)
        for f in [20.0, 85.8, 500.0]:
            wt = 2 * math.pi * f * tau
            ted.append({"material": name, "part": part, "h_m": h, "f_Hz": f, "Delta_E": dE,
                        "Qinv": dE * wt / (1 + wt**2), "f_peak_Hz": f_peak, "Qinv_max": dE / 2})
out["zener_TED"] = ted

# ---------- 2. Snoek peak temperature at flywheel frequencies ----------
H = 84e3
tau0 = (1 / (2 * math.pi)) * math.exp(-H / (R_GAS * 313.0))
snoek = []
for f in [1.0, 20.0, 50.0, 85.8, 120.0]:
    w = 2 * math.pi * f
    T = H / (R_GAS * math.log(1 / (w * tau0)))
    snoek.append({"f_Hz": f, "T_peak_K": T, "T_peak_C": T - 273.15})
out["snoek_C_in_ferrite"] = {"H_J_per_mol": H, "tau0_s": tau0, "peaks": snoek,
                             "note": "height scales with C (and N) dissolved in ferrite, which is tiny in quenched-and-tempered steel; position only"}

# ---------- 3. Fatigue of a cycled solid disk ----------
fat = []
C_PARIS, M_PARIS = 1.36e-10, 2.25
for name, HV, KIC_list in [("AISI 4340 Q&T", 350, [60.0, 100.0]), ("18Ni(300) maraging", 560, [70.0])]:
    m = MAT[name]
    smax = ROT["allowable_stress_fraction_of_yield"] * m["sigma_y"]        # MPa at the disk centre
    R = 0.25
    sa, dS = smax * (1 - R) / 2, smax * (1 - R)
    alpha = 0.226 + HV * 1e-4
    rfac = ((1 - R) / 2) ** alpha
    # Murakami: allowable sqrt(area) [um] such that sigma_w >= sa, interior (1.56) and surface (1.43)
    sqa_int = (1.56 * (HV + 120) * rfac / sa) ** 6
    sqa_surf = (1.43 * (HV + 120) * rfac / sa) ** 6
    for dKth in [5.0]:
        a_th = (dKth / ((2 / math.pi) * dS * math.sqrt(math.pi))) ** 2      # m, penny radius
        for KIC in KIC_list:
            a_c = math.pi * (KIC / (2 * smax)) ** 2
            Y = (2 / math.pi) * dS * math.sqrt(math.pi)
            def N(a0):
                if a0 <= a_th:
                    return float("inf")
                a = np.geomspace(a0, a_c, 4000)
                rate = C_PARIS * ((Y * np.sqrt(a)) ** M_PARIS - dKth ** M_PARIS)
                return float(np.trapezoid(1 / rate, a))
            a0s = [1.5e-4, 2e-4, 5e-4, 1e-3, 2e-3]
            fat.append({"material": name, "HV": HV, "sigma_max_MPa": smax, "R": R, "sigma_a_MPa": sa,
                        "murakami_sqrt_area_allow_interior_um": sqa_int, "murakami_sqrt_area_allow_surface_um": sqa_surf,
                        "dK_th_MPa_sqrt_m": dKth, "penny_radius_nonpropagating_mm": a_th * 1e3,
                        "K_IC_MPa_sqrt_m": KIC, "critical_penny_radius_mm": a_c * 1e3,
                        "cycles_to_failure_from_a0": {f"{a0*1e3:g} mm": N(a0) for a0 in a0s},
                        "note": "embedded penny crack at the disk centre; annular disks double the bore stress"})
out["fatigue_cycled_disk"] = fat

# ---------- 4. Thermal bow ----------
L, Dsh = ROT["bearing_span_m"], ROT["shaft_diameter_m"]
bow = []
for name, m in MAT.items():
    if m.get("k") is None or "CFRP" in name or "Mn-Cu" in name:
        continue
    smax = 0.6 * m["sigma_y"] * 1e6
    wmax = math.sqrt(8 * smax / ((3 + m["nu"]) * m["rho"] * ROT["disk_outer_radius_m"] ** 2))
    delta = m["alpha"] * 1.0 * L**2 / (8 * Dsh)          # 1 K across the shaft
    bow.append({"material": name, "alpha_per_K": m["alpha"], "k_W_mK": m["k"], "alpha_over_k_m_per_W": m["alpha"] / m["k"],
                "bow_um_per_K": delta * 1e6, "omega_max": wmax, "G_mm_s_per_K_at_max_speed": delta * wmax * 1e3})
out["thermal_bow"] = bow
(HERE / "damping_fatigue_thermal.json").write_text(json.dumps(out, indent=2) + "\n")

print("TED (Q^-1) at 85.8 Hz:")
for r in ted:
    if r["f_Hz"] == 85.8:
        print(f"  {r['material']:20s} {r['part']:20s} Q^-1={r['Qinv']:.2e} (peak {r['Qinv_max']:.2e} at {r['f_peak_Hz']:.3g} Hz)")
print("Snoek peak:", [(s['f_Hz'], round(s['T_peak_C'], 1)) for s in snoek])
for r in fat:
    print(f"{r['material']}: smax={r['sigma_max_MPa']:.0f} sa={r['sigma_a_MPa']:.0f}; Murakami sqrt(area) allow int={r['murakami_sqrt_area_allow_interior_um']:.0f} um, surf={r['murakami_sqrt_area_allow_surface_um']:.0f} um; "
          f"a_th={r['penny_radius_nonpropagating_mm']:.3f} mm; KIC={r['K_IC_MPa_sqrt_m']} a_c={r['critical_penny_radius_mm']:.1f} mm; N={ {k: f'{v:.3g}' for k, v in r['cycles_to_failure_from_a0'].items()} }")
for b in bow:
    print(f"  bow {b['material']:20s} alpha/k={b['alpha_over_k_m_per_W']:.2e}  {b['bow_um_per_K']:.1f} um/K  G={b['G_mm_s_per_K_at_max_speed']:.2f} mm/s per K")
