#!/usr/bin/env python3
"""Natural convection off a warm body in still argon against still air (H-2, the stage's body).

Not a model of the stage: only the ratio of the two gases' heat-transfer coefficients for the same
body, temperature difference and pressure, from laminar natural convection (Nu ~ Ra^1/4 with
Churchill and Chu's Prandtl-number factor). Gas properties at the film temperature and Provo's
85.6 kPa: argon from the fits the design's own thermal study uses (NIST; k = 0.0177 (T/300)^0.79
W/m K, mu = 22.7 (T/300)^0.8 uPa s), air from Sutherland's law and k = 0.0263 (T/300)^0.82.
"""
P = 85.6e3  # Pa, Provo


def argon(T):
    k = 0.0177 * (T / 300.0) ** 0.79
    mu = 22.7e-6 * (T / 300.0) ** 0.8
    cp, R = 520.3, 208.13
    return k, mu, cp, P / (R * T)


def air(T):
    k = 0.0263 * (T / 300.0) ** 0.82
    mu = 1.716e-5 * (T / 273.15) ** 1.5 * (273.15 + 110.4) / (T + 110.4)
    cp, R = 1007.0, 287.05
    return k, mu, cp, P / (R * T)


def h_scale(gas, T):
    """h for a fixed body and temperature difference, up to a constant common to both gases."""
    k, mu, cp, rho = gas(T)
    nu, alpha = mu / rho, k / (rho * cp)
    pr = nu / alpha
    f_pr = (1.0 + (0.492 / pr) ** (9.0 / 16.0)) ** (-4.0 / 9.0)
    ra_scale = 1.0 / (nu * alpha)  # g beta dT L^3 is the same for both
    return k * ra_scale ** 0.25 * f_pr, pr, nu, alpha


print("film T (K)   Pr argon  Pr air   h argon / h air")
for T in (310.0, 320.0, 330.0, 350.0):
    ha, pra, _, _ = h_scale(argon, T)
    hb, prb, _, _ = h_scale(air, T)
    print(f"{T:8.0f}     {pra:6.3f}   {prb:6.3f}      {ha / hb:5.2f}")
print()
print("So for the same warm body, still argon carries about 30 % less heat by natural convection")
print("than still air. Radiation is unchanged, so the whole loss falls by less than that.")
