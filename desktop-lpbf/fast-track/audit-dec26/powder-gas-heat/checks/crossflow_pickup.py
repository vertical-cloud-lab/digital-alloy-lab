#!/usr/bin/env python3
"""Cross-flow over the bed against powder pick-up: an estimate that owes nothing to the repo's CFD.

Written for the Dec 26 audit (issue 663). Two independent pieces:
 1. the shear a 4 mm argon sheet at about 3 m/s puts on the bed, from flat-plate boundary-layer relations;
 2. the shear at which a resting particle first lifts, from Shao and Lu (2000), J. Geophys. Res. 105, 22437:
        u*_t = sqrt( A_N * ( (rho_p/rho_g) g d + gamma / (rho_g d) ) ),  A_N = 0.0123,
    with their cohesion constant gamma between 1.65e-4 and 5e-4 kg/s2 (3e-4 is their preferred value).

The repo quotes 0.053 Pa in one place (README section 3.4) and 0.118 Pa in another (section FT-1T3) for
"63 um AlSi10Mg". This script shows both are the same formula at the two ends of gamma's range.
"""
import math

R = 8.314
M_AR = 0.039948
P_BOX = 87.1e3            # Pa: Provo's 85.6 kPa plus the box's ~15 mbar
T_GAS = 310.0             # K: the sheet leaves the nozzle at about 36 C (the repo's FE); 300-320 changes little


def argon(T, p=P_BOX):
    rho = p * M_AR / (R * T)
    mu = 2.27e-5 * (T / 300.0) ** 0.72      # Pa s, power-law fit to tabulated argon viscosity (2.27e-5 at 300 K)
    return rho, mu


rho, mu = argon(T_GAS)
nu = mu / rho
print(f"argon in the box: rho {rho:.3f} kg/m3, mu {mu:.2e} Pa s, nu {nu:.2e} m2/s (sea level would be rho {argon(T_GAS, 101325 + 1500)[0]:.3f})")

# ---------------------------------------------------------------- 1. the sheet
Q = 86.0 / 60000.0        # m3/s in the box
SLOT = (0.120, 0.004)     # m
U0 = Q / (SLOT[0] * SLOT[1])
Re_slot = U0 * 2 * SLOT[1] / nu          # hydraulic diameter of a wide slot = 2 h
print(f"slot exit: {U0:.2f} m/s mean, Re (2h) {Re_slot:.0f}: laminar to transitional; channel length 13 mm = {13 / 4:.1f} h, not developed")
print()
print("wall shear under the sheet, by distance from the slot exit (the plate runs from 7 to 58 mm):")
print(f"{'x mm':>6}{'laminar (Blasius), U = U0':>28}{'turbulent flat plate':>22}")
for x_mm in (7, 15, 25, 32.5, 45, 58):
    x = x_mm / 1000.0
    Re_x = U0 * x / nu
    tau_blasius = 0.332 * rho * U0 ** 2 / math.sqrt(Re_x)
    tau_turb = 0.0296 * rho * U0 ** 2 * Re_x ** -0.2
    print(f"{x_mm:>6.1f}{tau_blasius:>25.3f} Pa{tau_turb:>19.3f} Pa")
print("  (A boundary layer growing from the slot exit under a uniform 3 m/s core. The real sheet is a wall jet whose")
print("   core decays and whose exit profile is not uniform, so read these as the level, not the map. The turbulent")
print("   column is what a sheet left turbulent by the screens would give.)")
print()

# ---------------------------------------------------------------- 2. the threshold
A_N = 0.0123
G = 9.81


def tau_t(d, rho_p, gamma, rho_g=rho):
    ust2 = A_N * ((rho_p / rho_g) * G * d + gamma / (rho_g * d))
    return rho_g * ust2, math.sqrt(ust2)


print("threshold shear (Pa) for a resting sphere, Shao and Lu (2000):")
print(f"{'d um':>6}{'AlSi10Mg g=1.65e-4':>20}{'g=3e-4':>10}{'g=5e-4':>10}{'316L g=1.65e-4':>18}{'g=3e-4':>10}{'g=5e-4':>10}")
for d_um in (15, 20, 30, 45, 63, 80, 100, 150):
    d = d_um * 1e-6
    row = [tau_t(d, 2670.0, g)[0] for g in (1.65e-4, 3e-4, 5e-4)] + [tau_t(d, 7950.0, g)[0] for g in (1.65e-4, 3e-4, 5e-4)]
    print(f"{d_um:>6}{row[0]:>20.3f}{row[1]:>10.3f}{row[2]:>10.3f}{row[3]:>18.3f}{row[4]:>10.3f}{row[5]:>10.3f}")
print()
lo, hi = tau_t(63e-6, 2670.0, 1.65e-4)[0], tau_t(63e-6, 2670.0, 5e-4)[0]
print(f"63 um AlSi10Mg: {lo:.3f} Pa at gamma 1.65e-4 and {hi:.3f} Pa at gamma 5e-4.")
print("  The repo's 0.053 Pa (README 3.4) and 0.118 Pa (FT-1T3) are these two ends, computed at sea-level density;")
print("  the threshold shear rho*u*^2 does not depend on gas density, so Provo's thinner argon does not move them.")
print()
print("the repo's CFD on the T3 nozzle (its numbers, quoted): peak shear 0.145-0.155 Pa, 0.4-0.7 % of the plate over 0.118 Pa.")
print("  Against the low end of the cohesion range the picture differs: any particle from about 45 to 150 um has a")
print(f"  threshold under 0.10 Pa at gamma 1.65e-4, and the Blasius estimate above gives 0.040-0.115 Pa (0.04-0.12) over the whole plate.")
print()
# what the sheet does to a loose, freshly spread layer depends on the low-gamma tail; say what fraction of flow margin exists
for target in (lo, tau_t(45e-6, 2670.0, 1.65e-4)[0], tau_t(63e-6, 2670.0, 3e-4)[0], hi):
    # U at which the Blasius shear at mid-plate (x = 32.5 mm) equals the target: tau ~ U^1.5
    x = 0.0325
    U = (target * math.sqrt(x / nu) / (0.332 * rho)) ** (2 / 3)
    print(f"  mid-plate Blasius shear reaches {target:.3f} Pa at {U:.2f} m/s core speed ({U * SLOT[0] * SLOT[1] * 60000:.0f} L/min through the slot)")
