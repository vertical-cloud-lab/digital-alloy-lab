#!/usr/bin/env python3
"""Back-of-envelope numbers behind the issue #323 video. Every input is cited in ../README.md.

    python flywheel_numbers.py          # prints the numbers and writes numbers.json next to this file
"""
import json
import math
from pathlib import Path

RPM = 2 * math.pi / 60

# --- Texas A&M shaftless 4340 rotor (Li et al. 2018, IEEE TIE 65:6667, Table I) ---
tamu = dict(D=2.133, h=0.203, m=5443.0, I=3087.0, rpm=5000.0, tip=558.0, E_kwh=100.0, uts_mpa=1500.0)
w = tamu["rpm"] * RPM
R = tamu["D"] / 2
rho, E, nu = 7850.0, 205e9, 0.3
ke_kwh = 0.5 * tamu["I"] * w**2 / 3.6e6                       # stored at top speed
sig_center = (3 + nu) / 8 * rho * w**2 * R**2                 # solid disk, plane stress, centre
spec_wh_kg = ke_kwh * 1000 / tamu["m"]

# Fatigue fit quoted by Li et al. 2018, eq. (9), for 4340 (S in ksi):
#   log10 Nf = 11.62 - 3.75 log10(S - 80),  S = smax (1 - R)^0.44,  R = 1 - DOD
KSI = 6.894757e6
def nf(smax_ksi, dod, knee=80.0):
    R_ = 1 - dod
    S = smax_ksi * (1 - R_) ** 0.44
    if S <= knee:
        return math.inf
    return 10 ** (11.62 - 3.75 * math.log10(S - knee))
smax_ksi = sig_center / KSI
fat = {f"{int(d*100)}% DOD": {"knee 80 ksi": nf(smax_ksi, d), "knee 90 ksi": nf(smax_ksi, d, 90.0)} for d in (0.6, 0.85)}

# --- Speed-dependent unbalance from a one-sided stiffness variation ---
# Disk with E(theta) = E0 (1 + d cos theta), local plane-stress growth u0(r) (1 - d cos theta).
# Centre-of-mass shift x_c = d / R^2 * int_0^R u0(r) r dr = d * c * rho w^2 R^3 / E
c_nu = (1 - nu) * (12 + 2 * nu) / 15 / 8
def ecc_um(delta, rpm, R_, rho_=rho, E_=E):
    w_ = rpm * RPM
    return 1e6 * delta * c_nu * rho_ * w_**2 * R_**3 / E_
ecc_1pct = ecc_um(0.01, tamu["rpm"], R)
g25_um = 1e6 * 2.5e-3 / w                                      # ISO 21940-11 G2.5 permissible eccentricity
g1_um = 1e6 * 1.0e-3 / w

# --- Amber Kinetics M32 (CEC-500-2019-012; DOE final report): 5000 lb steel, 32 kWh at 9000 rpm ---
m_amber = 5000 * 0.45359237
amber = dict(mass_kg=m_amber, spec_wh_kg=32e3 / m_amber,
             overspeed_rpm=11800, overstress=(11800 / 9000) ** 2 - 1,
             resonance_rpm=2500, energy_below_resonance=(2500 / 9000) ** 2)
# implied mean stress level for K ~ 0.6 (E/m = K sigma / rho)
amber["sigma_eff_mpa_K0.6"] = amber["spec_wh_kg"] * 3600 * rho / 0.6 / 1e6

# --- Active Power: forged 4340, 10,000 rpm, 758 mph tip speed, 6.2 MJ ---
ap_tip = 758 * 0.44704
ap_R = ap_tip / (10000 * RPM)

# --- Specific stiffness and bending frequency (f ~ sqrt(E/rho)) ---
spec_mod = {"steel": 205 / 7.85, "Ti-6Al-4V": 114 / 4.43, "Al 7075": 71.7 / 2.81, "Fe-TiB2 HMS (cast, 15 vol%)": 34.0}
freq_gain_hms = math.sqrt(1.25) - 1                              # Springer et al. 2017: +25 % E/rho

# --- Hub alloys: elastic strain capacity yield/E (typical handbook values; gum metal from Saito 2003) ---
hub = {  # name: (yield MPa, E GPa)
    "Al 7075-T6": (503, 71.7),
    "AISI 4340 (Q&T)": (1400, 205),
    "Ti-6Al-4V": (880, 114),
    "Maraging 300": (2000, 190),
    "Beta Ti (Ti-15V-3Cr-3Al-3Sn, aged)": (1100, 100),
}
hub_strain = {k: 100 * y / (e * 1000) for k, (y, e) in hub.items()}
hub_strain["Gum metal (Ti-Nb-Ta-Zr-O, cold worked)"] = 2.5
rim = {f"v={v} m/s": 100 * 1600 * v**2 / 140e9 for v in (600, 800)}   # CFRP thin ring, rho v^2 / E_theta

# --- Jeffcott rotor with rotating (internal) damping: onset of whirl instability ---
def threshold(zeta_ext, zeta_int):
    return 1 + zeta_ext / zeta_int                               # Omega_th / omega_n (Crandall 1980)

out = {
    "tamu": {"stored_kwh_top_speed": ke_kwh, "center_stress_mpa": sig_center / 1e6, "center_stress_ksi": smax_ksi,
             "spec_energy_wh_kg": spec_wh_kg, "cycles": fat},
    "unbalance": {"ecc_um_1pct_stiffness_asym_tamu": ecc_1pct, "iso_g2.5_um_5000rpm": g25_um, "iso_g1_um_5000rpm": g1_um},
    "amber_m32": amber,
    "active_power": {"tip_m_s": ap_tip, "radius_m": ap_R, "energy_kwh": 6.2e6 / 3.6e6},
    "specific_modulus_GPa_cm3_g": spec_mod, "bending_freq_gain_hms": freq_gain_hms,
    "hub_elastic_strain_pct": hub_strain, "cfrp_rim_hoop_strain_pct": rim,
    "whirl_threshold_examples": {"zeta_ext=zeta_int": threshold(0.02, 0.02), "zeta_ext=0.1*zeta_int": threshold(0.002, 0.02)},
}
if __name__ == "__main__":
    print(json.dumps(out, indent=2, default=lambda x: "inf" if x == math.inf else x))
    (Path(__file__).with_name("numbers.json")).write_text(json.dumps(out, indent=2) + "\n")
