#!/usr/bin/env python3
"""How fast does the exhaust HEPA element load? (FT-1 audit, Dec 26, topic 4: powder, gas and heat; finding G-4)

An estimate, not a measurement: PR 517 4395741 gas-monitoring/README.md section 3.3 sets the point to change the
element (a rise of 1.5 mbar on the T3 with the CB75 and bigger bores, 7.5 mbar on the Ø40) and leaves any cap on
the condensate an element may hold to the dust hazard analysis. This script brackets the rise per gram of fume with the
Kozeny-Carman law for a packed bed of fine spheres with the Cunningham slip correction, the usual first model for
a filter cake. It is a bracket, not a prediction: the cake's particle size and porosity are assumed.

Imports nothing from the repo. Inputs:
  flows                 86 L/min (T3), 27 L/min (Ø40)             PR 294 499a3a4 fast_track.py gas_line()
  element               2-11/16 in. high, in a housing rated 18 scfm    PR 517 gas-monitoring/README.md:259-261
  element area          0.03-0.08 m2 of pleated media: the repo's own estimate for this 2-1/2 in. OD element
                        (PR 294 499a3a4 fast_track.py:268, HEPA_MEDIA_CM2 = 300-800 cm2; not published by the seller)
  fume per T3 build     0.24-2.38 g: checks/gas_checks.py section 7 (0.2-2 % of the 119 g melted)
  primary particle      20-100 nm, cake porosity 0.95-0.98: typical of metal condensate cakes (estimate)
  gas                   argon at 85.6 kPa and about 60 C at the filter (checks/heat_checks.py)
"""
import math

MU = 2.4e-5                 # Pa s, argon near 60 C
RHO_P = 2700.0              # kg/m3, aluminum (the oxide skin raises it a little)
MFP = 68e-9 * (101.3 / 85.6) * (333.0 / 293.0)      # m, mean free path of argon at 85.6 kPa and 60 C


def slip(d: float) -> float:
    kn = 2 * MFP / d
    return 1 + kn * (1.257 + 0.4 * math.exp(-1.1 / kn))


def k2(d: float, eps: float) -> float:
    """Pa per (m/s) per (kg/m2): pressure drop of a cake per unit face velocity and unit areal mass."""
    alpha = 180.0 * (1 - eps) / (RHO_P * d ** 2 * eps ** 3)          # m/kg, Kozeny-Carman
    return alpha * MU / slip(d)


print("Mean free path of argon at the filter: %.0f nm" % (MFP * 1e9))
print()
print("Cake resistance K2 = dp / (v W), in 1/s:")
for d in (20e-9, 50e-9, 100e-9):
    print("  primary particle %3.0f nm: " % (d * 1e9)
          + ", ".join("porosity %.2f -> %.1e" % (e, k2(d, e)) for e in (0.95, 0.98)))
print()

CASES = (("low  (100 nm, porosity 0.98, 0.08 m2)", 100e-9, 0.98, 0.08),
         ("mid  ( 50 nm, porosity 0.97, 0.05 m2)", 50e-9, 0.97, 0.05),
         ("high ( 20 nm, porosity 0.95, 0.03 m2)", 20e-9, 0.95, 0.03))

for bed, q_lpm, change_mbar, fumes in (("T3 three-bar build", 86.0, 1.5, (0.24, 0.71, 2.38)),
                                       ("Ø40 coupon build", 27.0, 7.5, (0.02, 0.1, 0.4))):
    print("%s at %.0f L/min; PR 517 changes the element at a rise of %.1f mbar" % (bed, q_lpm, change_mbar))
    for name, d, eps, area in CASES:
        v = q_lpm / 1000 / 60 / area
        per_g = k2(d, eps) * v * (1e-3 / area) / 100.0            # mbar per gram of fume on the element
        rises = ", ".join("%.2f g -> %.2f mbar" % (g, per_g * g) for g in fumes)
        print("  %s: %.2f mbar per gram; %s; %.1f g to the change point" % (name, per_g, rises, change_mbar / per_g))
    print()

print("Reading: the rise goes with the square of 1/area (velocity and areal mass both), so the spread is wide.")
print("On the T3 the element's allowed rise is used up inside one three-bar build in every case but the lowest;")
print("on the Ø40 it lasts from a few coupon builds to a few hundred. Not all the fume reaches the filter (some")
print("stays on the walls and in the collector), which makes these upper figures.")
