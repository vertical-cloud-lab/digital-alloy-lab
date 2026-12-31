#!/usr/bin/env python3
"""MK-22b's collar: clamp force, finger stress and set torque, worked by hand (Dec 30 re-check).

Independent of sleeve_fea.py and fea.json: nothing here reads them. Beam theory for the finger, Timoshenko shear,
an allowance for the root, and the screw torque-tension relation. Writes hand_calc.json beside this file.

    python3 hand_calc.py

The finger: the saw cut (plane y = 0, kerf k) splits the sleeve above z = 10 into two half-tubes. Each is a
cantilever from z = 10 to z = 36 (L = 26 mm), bent toward the axis by its collar half. The collar half (z 21 to 36)
is pulled by its two M6 screws (one at each split) with 2 x F_b and can rock, so its push on the finger acts on the
screws' line, the band's middle, z = 28.5 (a = 18.5 mm from the root). The finger first closes the bore's
clearance (c/2 a side at the crown, barrel centered); the tip touches first; past that, the finger is a cantilever
propped at its tip and the barrel takes a share of each further newton.
"""
import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent

E, NU, SY = 68.9e3, 0.33, 276.0        # 6061-T6, MPa (ASM: E 68.9 GPa, yield 276 MPa)
G = E / (2 * (1 + NU))
D_SCREW = 6.0                           # M6
SLEEVE = 35.0 - 0.04                    # mid tolerance of 35.00 -0.02/-0.06
Z_ROOT, Z_TOP, Z_BAND = 10.0, 36.0, (21.0, 36.0)
EDGE_BREAK = 0.4                        # 0.3 to 0.5 at the bore's top edge: contact starts this far below z 36
L = Z_TOP - EDGE_BREAK - Z_ROOT         # root to where the barrel is first touched
A_LOAD = sum(Z_BAND) / 2 - Z_ROOT       # root to the screws' line
MU = 0.15                               # aluminum bore on the barrel (anodized or steel), dry, low end
SNAG, SAFETY = 50.0, 2.0                # N pull on the fiber cable, and the margin on it
N_NEED = SNAG * SAFETY / (2 * MU)       # N a finger must press on the barrel


def section(r_in, r_out, k, n=4000):
    """Area, centroid (y) and I about the centroidal x axis of one finger: the annulus where y >= k/2."""
    a = yA = yyA = 0.0
    dr = (r_out - r_in) / n
    for i in range(n):
        r = r_in + (i + 0.5) * dr
        t0 = math.asin(min(1.0, (k / 2) / r))            # the kerf's face y = k/2
        span = math.pi - 2 * t0                          # theta from t0 to pi - t0
        da = r * span * dr
        # integrals of y = r sin(theta) and y^2 over theta in [t0, pi - t0]
        iy = r * 2 * math.cos(t0)
        iyy = r * r * (span / 2 + math.sin(2 * t0) / 2)
        a += da
        yA += r * dr * iy
        yyA += r * dr * iyy
    yc = yA / a
    return a, yc, yyA - a * yc * yc


def finger(barrel, k=1.3, clearance=None, root=1.25):
    """Compliances (mm/N) of one finger. root: factor on bending deflection for the root's own give (the 2 mm of
    uncut ring and the flange). 1.0 is a fixed root; 1.25 is the middle of 1.15 to 1.35, the range a short
    half-tube on a ring gets (the FE model in fe_model.py gives the actual figure)."""
    bore = barrel + 0.03 + 0.01                          # mid band of +0.03 (+0.02/0)
    ri, ro = bore / 2, SLEEVE / 2
    area, yc, i = section(ri, ro, k)
    kappa = 0.5                                          # shear factor, low for a thin curved section
    # tip deflection for a load at a: bending (with root factor) + shear (only up to a)
    c_tip = root * A_LOAD**2 * (3 * L - A_LOAD) / (6 * E * i) + A_LOAD / (kappa * G * area)
    c_a = root * A_LOAD**3 / (3 * E * i) + A_LOAD / (kappa * G * area)
    # propped at the tip: the share of a further load at a that the prop (the barrel) takes, Euler beam
    share = A_LOAD**2 * (3 * L - A_LOAD) / (2 * L**3)
    y_edge, y_crown = yc - k / 2, ro - yc
    return dict(barrel=barrel, bore=bore, wall=ro - ri, area=area, yc=yc, I=i, c_tip=c_tip, c_a=c_a, share=share,
                y_edge=y_edge, y_crown=y_crown)


def at(f, squeeze, clr):
    """Barrel force and root stress for a finger squeezed with `squeeze` N, bore clearance clr (diametral)."""
    p0 = (clr / 2) / f["c_tip"]                          # squeeze that closes the tip onto the barrel
    if squeeze <= p0:
        n, m = 0.0, squeeze * A_LOAD
    else:
        n = (squeeze - p0) * f["share"]
        m = squeeze * A_LOAD - n * L
    s_edge = m * f["y_edge"] / f["I"]                    # compression at the kerf's faces (the cut's end)
    s_crown = m * f["y_crown"] / f["I"]                  # tension on the crown, outside
    return dict(p_close=p0, barrel_N=n, root_moment_Nmm=m, stress_edge=s_edge, stress_crown=s_crown)


def squeeze(torque, k_nut):
    return 2 * torque * 1000 / (k_nut * D_SCREW)         # two screws a collar half


out = dict(inputs=dict(E=E, nu=NU, yield_MPa=SY, sleeve_mm=SLEEVE, L_mm=L, a_mm=A_LOAD, mu=MU,
                       snag_N=SNAG, safety=SAFETY, barrel_force_needed_N=round(N_NEED, 1)), cases=[])
for barrel in (25.6, 27.0, 29.5):
    for k in (1.0, 1.6):
        for root in (1.0, 1.35):
            f = finger(barrel, k=k, root=root)
            row = dict(barrel=barrel, kerf=k, root=root, wall=round(f["wall"], 2), I_mm4=round(f["I"], 0),
                       stiffness_tip_kN_per_mm=round(1 / f["c_tip"] / 1000, 1), prop_share=round(f["share"], 3))
            # torque to get N_NEED on the barrel at the loosest bore (+0.05) and the least preload (K 0.25)
            clr = 0.05
            p_need = (clr / 2) / f["c_tip"] + N_NEED / f["share"]
            row["squeeze_needed_N"] = round(p_need)
            row["torque_needed_K025_Nm"] = round(p_need * 0.25 * D_SCREW / 2 / 1000, 2)
            row["torque_needed_K020_Nm"] = round(p_need * 0.20 * D_SCREW / 2 / 1000, 2)
            # stress at given torques, tightest bore (+0.03) and the most preload (K 0.15, oiled)
            for t in (0.75, 1.00, 1.25, 1.50):
                for kn in (0.15, 0.20, 0.25):
                    for c in (0.03, 0.05):
                        r = at(f, squeeze(t, kn), c)
                        row["T%.2f_K%.2f_c%.2f" % (t, kn, c)] = dict(
                            squeeze_N=round(squeeze(t, kn)), barrel_N=round(r["barrel_N"]),
                            edge_MPa=round(r["stress_edge"]), crown_MPa=round(r["stress_crown"]))
            out["cases"].append(row)

(HERE / "hand_calc.json").write_text(json.dumps(out, indent=1) + "\n")

# a short table to the console
print("barrel kerf root  wall   I    k_tip  share  squeeze_need  T@K0.25  T@K0.20")
for r in out["cases"]:
    print("%5.1f %4.1f %4.2f %5.2f %6.0f %6.1f %6.3f %8d %8.2f %8.2f" % (
        r["barrel"], r["kerf"], r["root"], r["wall"], r["I_mm4"], r["stiffness_tip_kN_per_mm"], r["prop_share"],
        r["squeeze_needed_N"], r["torque_needed_K025_Nm"], r["torque_needed_K020_Nm"]))
print()
print("stress (edge, MPa) at 1.00 / 1.25 / 1.50 N.m, K 0.15, bore +0.03 (worst for stress):")
for r in out["cases"]:
    print("%5.1f k%.1f root %.2f:" % (r["barrel"], r["kerf"], r["root"]),
          " ".join("%4d" % r["T%.2f_K0.15_c0.03" % t]["edge_MPa"] for t in (1.0, 1.25, 1.5)),
          "| barrel N at 0.75 / 1.00, K 0.25, +0.05:",
          " ".join("%4d" % r["T%.2f_K0.25_c0.05" % t]["barrel_N"] for t in (0.75, 1.0)))
