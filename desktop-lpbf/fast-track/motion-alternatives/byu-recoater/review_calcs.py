"""Arithmetic behind argon-review.md: the rail-on-plate bow, a motor's heat in argon against air, and the shaft seal.

Standard library + numpy only. Run:  python desktop-lpbf/fast-track/motion-alternatives/byu-recoater/review_calcs.py
Writes out/review_calcs.md next to this file. Every input below is labeled:
  published  a maker's sheet or a handbook (link in SRC),
  model      arithmetic on published numbers,
  estimate   no source; a judgment to check on the bench or in the CAD.

1. Bow. A composite section (6061 plate, steel rails, and optionally the 6061 deck it is bolted to) heated uniformly by
   dT. Plane sections stay plane in both directions: strain = e0 + ky*y + kz*z. Axial force and both moments are zero
   (no outside load), so a 3 x 3 linear solve gives e0, ky, kz. The bow over a length L is the sagitta k*L^2/8. This
   assumes the rails are bonded (no slip under the M3 screws), an upper bound; slip makes the bow smaller but not
   repeatable.
2. Motor heat. Laminar natural convection on the motor's vertical faces (Churchill-Chu), with argon's properties from
   NIST and air's from Incropera, plus radiation to the box walls, solved for the case temperature.
3. Seal. Friction torque of the two FKM lip seals (bom.csv B08) on the 10 mm shaft (estimate) times the shaft speed
   at the stroke speeds.
"""
from __future__ import annotations

import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"

SRC = {
    "al6061": "6061-T6: E 68.9 GPa, CTE 23.2 um/m/K (20-100 C), k 167 W/m/K (AZoM, "
              "https://www.azom.com/article.aspx?ArticleID=6636, read 2026-12-18)",
    "thk": "THK RSR-M1 catalog (508-2E): rail and block 'average coefficient of linear expansion: 11.8 x 10^-6/C', "
           "endplates SUS304, end seals 'high temperature rubber', 150 C max "
           "(https://cdn.shopify.com/s/files/1/1148/4670/files/RSR-M1_-_High_Temperature_Type_-_Catalog.pdf, read 2026-12-18)",
    "ss430": "AISI 430: mean CTE 10.4 um/m/K (0-100 C), E 200 GPa (AZoM, https://www.azom.com/article.aspx?ArticleID=996, "
             "read 2026-12-18)",
    "ss416": "AISI 416: mean CTE 9.9 um/m/K (0-100 C), k 24.9 W/m/K, E 200 GPa (AK Steel 416 product data bulletin; "
             "the values every 416 sheet repeats, not re-read in this run)",
    "argon": "Argon at 0.101325 MPa, 300-360 K: density, cp, viscosity, conductivity (NIST Chemistry WebBook, "
             "https://webbook.nist.gov/chemistry/fluid/, read 2026-12-18)",
    "air": "Dry air at 1 atm, 300 and 350 K (Incropera and DeWitt, Fundamentals of Heat and Mass Transfer, Table A.4)",
    "motor": "StepperOnline 1-CL42T-S05-V41: NEMA 17, 52 N cm holding torque (budget-35k/adds.csv A09, read 2026-12-17)",
}

# ---------------- inputs ----------------
E_AL, A_AL = 68.9, 23.2e-6          # published [al6061]
E_ST, A_RAIL = 200.0, 11.8e-6       # rail E: published for 430 [ss430], used for the rail steel (estimate); CTE [thk]
A_430 = 10.4e-6                     # published [ss430]
A_416 = 9.9e-6                      # AISI 416, mean CTE 0-100 C (published [ss416])
RAIL_W, RAIL_H = 12.0, 8.0          # size-12 rail, 12 wide x 8 tall (estimate: nominal MGN12 / RSR12)
PLATE_T, PLATE_H = 12.7, 60.0       # concept v1 rail plate, 300 x 60 x 12.7 (concept)
L_RAIL, C_BED = 300.0, 112.0        # rail length (concept); the T3 plate's length along x (cad/ft_model.py T3 plate)
DECK_T, DECK_Y0, DECK_Y1 = 10.0, -172.5, 72.5   # MK-01, 10 mm, y -77.5..167.5, here relative to the rail plate's
                                                # front face at y 95 (concept)
RAILS_Z = (15.0, 45.0)              # rail centers above the plate's bottom edge, symmetric (estimate)
RAILS_Z_ASYM = (12.0, 42.0)         # the same 30 mm apart, 3 mm low (estimate)
# The final CAD (cad/byu_recoater.py, commit 51b4812c): MK-41 is 416, 10 mm thick, 60.85 mm tall (z -46.35..14.5),
# rails at z -30 and 0 (16.35 and 46.35 mm above its foot); it stands on MK-40, 6061, 6.35 mm, y 76.5..166.3.
F_T, F_H, F_RAILS = 10.0, 60.85, (16.35, 46.35)
F_BASE_T, F_BASE_Y1 = 6.35, 166.3 - 76.5
DTS = (16.0, 2.0, 1.0)              # warm-up 22 -> 38 C; a 1-2 K change during a build (requirements.csv R8; brief)


def rect(y0, y1, z0, z1, E, a, cell=0.25):
    ny, nz = max(1, round((y1 - y0) / cell)), max(1, round((z1 - z0) / cell))
    yc = y0 + (np.arange(ny) + 0.5) * (y1 - y0) / ny
    zc = z0 + (np.arange(nz) + 0.5) * (z1 - z0) / nz
    Y, Z = np.meshgrid(yc, zc, indexing="ij")
    dA = (y1 - y0) / ny * (z1 - z0) / nz
    n = Y.size
    return Y.ravel(), Z.ravel(), np.full(n, E * 1e3), np.full(n, dA), np.full(n, a)


def curvature(rects, dT):
    """Free thermal curvature (1/mm) of a composite section: returns (ky, kz), the bow in y and in z."""
    y, z, E, A, al = (np.concatenate(c) for c in zip(*rects))
    w = E * A
    M = np.array([[w.sum(), (w * y).sum(), (w * z).sum()],
                  [(w * y).sum(), (w * y * y).sum(), (w * y * z).sum()],
                  [(w * z).sum(), (w * y * z).sum(), (w * z * z).sum()]])
    f = w * al * dT
    _, ky, kz = np.linalg.solve(M, np.array([f.sum(), (f * y).sum(), (f * z).sum()]))
    return ky, kz


def sag_um(k, L):
    return abs(k) * L * L / 8.0 * 1e3


def rails_vertical(zs, a_rail=A_RAIL):
    """Rails on the vertical plate's back face (y > PLATE_T), one above the other."""
    return [rect(PLATE_T, PLATE_T + RAIL_H, zc - RAIL_W / 2, zc + RAIL_W / 2, E_ST, a_rail) for zc in zs]


def cases():
    plate = rect(0.0, PLATE_T, 0.0, PLATE_H, E_AL, A_AL)
    deck = rect(DECK_Y0, DECK_Y1, -DECK_T, 0.0, E_AL, A_AL)
    plate430 = rect(0.0, PLATE_T, 0.0, PLATE_H, E_ST, A_430)
    flat = rect(0.0, PLATE_H, 0.0, PLATE_T, E_AL, A_AL)                      # the plate lying flat (y 60, z 12.7)
    rails_top = [rect(yc - RAIL_W / 2, yc + RAIL_W / 2, PLATE_T, PLATE_T + RAIL_H, E_ST, A_RAIL) for yc in (15.0, 45.0)]
    deck_flat = rect(DECK_Y0 + 95.0 - 30.0, DECK_Y1 + 95.0 - 30.0, -DECK_T, 0.0, E_AL, A_AL)
    f416 = rect(0.0, F_T, 0.0, F_H, E_ST, A_416)
    base = rect(0.0, F_BASE_Y1, -F_BASE_T, 0.0, E_AL, A_AL)
    f_rails = [rect(F_T, F_T + RAIL_H, zc - RAIL_W / 2, zc + RAIL_W / 2, E_ST, A_RAIL) for zc in F_RAILS]
    # the deck MK-01 (6061, y -77.5..167.5) under MK-40, whose front edge (y 76.5) is this section's y = 0
    f_deck = rect(-77.5 - 76.5, 167.5 - 76.5, -F_BASE_T - DECK_T, -F_BASE_T, E_AL, A_AL)
    return [
        ("V1", "concept: 6061 plate on edge, rails on its back face, symmetric about mid-height, plate alone",
         [plate] + rails_vertical(RAILS_Z)),
        ("V2", "as V1, rails 3 mm below symmetric", [plate] + rails_vertical(RAILS_Z_ASYM)),
        ("V3", "as V1, plate bolted along its bottom edge to the 6061 deck (shear-tight)",
         [plate, deck] + rails_vertical(RAILS_Z)),
        ("V4", "as V1, a 25.4 mm thick 6061 plate", [rect(0.0, 25.4, 0.0, PLATE_H, E_AL, A_AL)]
         + [rect(25.4, 25.4 + RAIL_H, zc - 6, zc + 6, E_ST, A_RAIL) for zc in RAILS_Z]),
        ("H1", "plate lying flat, both rails on its top face, plate alone", [flat] + rails_top),
        ("H2", "as H1, plate bolted flat to the deck (shear-tight)", [flat, deck_flat] + rails_top),
        ("S1", "430 stainless plate on edge (CTE 10.4) with the rails (11.8), plate alone",
         [plate430] + rails_vertical(RAILS_Z)),
        ("S2", "as S1, but bolted along its bottom edge to the 6061 deck (shear-tight)",
         [plate430, deck] + rails_vertical(RAILS_Z)),
        ("F1", "final CAD as first drawn: 416 plate 10 x 60.85 on edge, its foot screwed at five points to the 6061 "
               "base plate MK-40 (shear-tight)",
         [f416, base] + f_rails),
        ("F1d", "as F1, with MK-40 screwed to the 6061 deck MK-01 along its length (shear-tight, an upper bound)",
         [f416, base, f_deck] + f_rails),
        ("F2", "final CAD with the fix: as F1, but MK-40's holes are x-slots except the left one, so the plate slides "
               "(plate alone)",
         [f416] + f_rails),
    ]


# ---------------- 2. motor heat: argon against air ----------------
AR = dict(T=[300.0, 320.0, 340.0, 360.0], rho=[1.6238, 1.5220, 1.4323, 1.3525], cp=[521.54, 521.36, 521.22, 521.11],
          mu=[22.741e-6, 23.989e-6, 25.207e-6, 26.399e-6], k=[0.017837, 0.018817, 0.019774, 0.020708])  # [argon]
AIR = dict(T=[300.0, 350.0], rho=[1.1614, 0.9950], cp=[1007.0, 1009.0], mu=[184.6e-7, 208.2e-7],
           k=[26.3e-3, 30.0e-3])                                                                  # [air]
SIGMA = 5.670e-8
MOTOR = dict(side=0.042, length=0.048, eps=0.85)     # NEMA 17 case (published frame size; length and eps: estimates)
P_MOTOR = (2.0, 5.0, 8.0)                            # W in the case: closed-loop drive cuts current at light load (estimate)
G_MOUNT = 1.5                                        # W/K, flange bolted to a 6061 end plate (estimate)


def props(gas, T):
    return {q: float(np.interp(T, gas["T"], gas[q])) for q in ("rho", "cp", "mu", "k")}


def h_conv(gas, Ts, Tinf, L):
    p = props(gas, 0.5 * (Ts + Tinf))
    nu, alpha = p["mu"] / p["rho"], p["k"] / (p["rho"] * p["cp"])
    Pr = nu / alpha
    Ra = 9.81 * (1.0 / (0.5 * (Ts + Tinf))) * abs(Ts - Tinf) * L ** 3 / (nu * alpha)
    Nu = 0.68 + 0.670 * Ra ** 0.25 / (1 + (0.492 / Pr) ** (9 / 16)) ** (4 / 9)       # Churchill-Chu, laminar
    return Nu * p["k"] / L


def motor_T(gas, P, Tbox, G=0.0):
    s, l = MOTOR["side"], MOTOR["length"]
    A = 4 * s * l + s * s                     # four sides and the back face; the flange face is on the mount
    Ts = Tbox + 10.0
    for _ in range(200):
        hr = MOTOR["eps"] * SIGMA * (Ts ** 2 + Tbox ** 2) * (Ts + Tbox)
        hc = h_conv(gas, Ts, Tbox, s)
        Ts = Tbox + P / ((hc + hr) * A + G)
    return Ts, hc, hr, A


# ---------------- 3. the shaft seal, motor outside ----------------
F_RING = (3.0, 10.0)            # N of drag per FKM lip seal on the 10 mm shaft, PFPE-greased (estimate; the range first
                                # taken for O-rings, kept until the bench measures the torque)
R_SHAFT = 0.005                 # m (the 10 mm hardened 420 shaft, bom.csv B11)
SPEEDS = (40.0, 104.0)          # mm/s spread and return (requirements.csv R2)
F_STROKE, ETA = 1.9, 0.9        # N (requirements.csv R3); ball-screw efficiency (estimate)
T_HOLD = 0.52                   # N m [motor]


# ---------------- 4. small checks quoted in the review ----------------
T_BLOCK, T_PLATE = 473.15, 311.15      # K: the T3 block's faces at 200 C (thermal.md); the rail plate at the box's 38 C
BLOCK_FACE_M2 = 0.136 * 0.040          # the well block's back face, 136 x 40 mm (ft_model.py T3 well)
F_VIEW, EPS_AL = 0.5, 0.08             # view factor at ~40 mm, bare machined 6061 on both faces (estimates)
G_PLATE = 2.0                          # W/K from the rail plate to the deck and the box air (estimate)
RHO_AL, MU_AR, D_FINE = 2670.0, 2.27e-5, 20e-6   # AlSi10Mg (estimate), argon at 25 C (NIST), a 20 um grain
SWEEP_LPM, SLOT_GAP_MM2 = 1.5, 30.0    # the pocket's sweep and the slot's open area round the lips (estimates)
RHO_316, BRAID_MM2, BRAID_M = 0.74e-6, 10.0, 0.3   # ohm m (estimate), the ground strap's section and length


GAP_F, F_VIEW_F, EPS_416 = 22.5, 0.65, 0.2   # final CAD: block back face y 54 to the plate's face y 76.5 (mm);
                                             # view factor at 22.5 mm and ground 416's emissivity (estimates)
G_PLATE_F = 1.5                              # W/K, the 416 plate's patch to its foot and the gas (estimate)


def small_checks():
    eps_eff = 1.0 / (2.0 / EPS_AL - 1.0)
    q_rad = eps_eff * SIGMA * (T_BLOCK ** 4 - T_PLATE ** 4) * F_VIEW * BLOCK_FACE_M2
    v_settle = RHO_AL * 9.81 * D_FINE ** 2 / (18 * MU_AR)
    v_slot = SWEEP_LPM / 60e3 / (SLOT_GAP_MM2 * 1e-6)
    r_braid = RHO_316 * BRAID_M / (BRAID_MM2 * 1e-6)
    eps_f = 1.0 / (1.0 / EPS_416 + 1.0 / EPS_AL - 1.0)
    q_f = eps_f * SIGMA * (T_BLOCK ** 4 - T_PLATE ** 4) * F_VIEW_F * BLOCK_FACE_M2
    return [f"- Radiation from the T3 block's back face (200 °C) to the bare rail plate about 40 mm away: "
            f"{q_rad:.2f} W (ε {EPS_AL} both faces, view factor {F_VIEW}); it warms the plate by "
            f"{q_rad / G_PLATE:.2f} K at {G_PLATE} W/K.",
            f"- A 20 µm AlSi10Mg grain settles in argon at {v_settle:.3f} m/s (Stokes); the pocket's {SWEEP_LPM} L/min "
            f"leaves {SLOT_GAP_MM2:.0f} mm² of slot at {v_slot:.2f} m/s.",
            f"- Final CAD: the 416 plate's face is {GAP_F} mm from the block (ε {EPS_416} plate, {EPS_AL} block, view "
            f"factor {F_VIEW_F}): {q_f:.2f} W, which warms the plate's middle by about {q_f / G_PLATE_F:.2f} K. Held "
            f"steady through a build, the top-to-foot gradient that leaves (at most that much) bows the 416 plate "
            f"{sag_um(A_416 * q_f / G_PLATE_F / F_H, L_RAIL):.2f} µm in z over 300 mm, and it doesn't change from layer to layer.",
            f"- The ground strap, {BRAID_MM2:.0f} mm² of 316 braid, {BRAID_M * 1e3:.0f} mm long: {r_braid * 1e3:.0f} mΩ."]


def main():
    OUT.mkdir(exist_ok=True)
    L = ["# Arithmetic behind argon-review.md (review_calcs.py)", "",
         "Inputs are labeled in the script. Sources:", ""]
    L += [f"- `{k}`: {v}" for k, v in SRC.items()]
    L += ["", "## 1. Thermal bow of a size-12 rail pair on its plate (model, rails bonded: an upper bound)", "",
          f"Sagitta over the {L_RAIL:.0f} mm rail and over the T3 plate's {C_BED:.0f} mm, in µm, for a uniform "
          "temperature change. 'y' is sideways (harmless to the blade), 'z' is up and down (the blade's height).", "",
          "| case | what | dT (K) | bow in y, 300 / 112 mm | bow in z, 300 / 112 mm |", "|---|---|---:|---:|---:|"]
    res = {}
    for key, what, rects in cases():
        for dT in DTS:
            ky, kz = curvature(rects, dT)
            res[(key, dT)] = (ky, kz)
            L.append(f"| {key} | {what} | {dT:g} | {sag_um(ky, L_RAIL):.1f} / {sag_um(ky, C_BED):.2f} | "
                     f"{sag_um(kz, L_RAIL):.1f} / {sag_um(kz, C_BED):.2f} |")
    # gradients
    kg_v = A_AL * 1.0 / PLATE_H                     # 1 K top-to-bottom across the 60 mm tall plate
    kg_h = A_AL * 0.1 / PLATE_T                     # 0.1 K through the 12.7 mm plate lying flat
    L += ["", "Gradients (model, a single 6061 plate, no rails needed):", "",
          f"- 1 K from the bottom to the top of the 60 mm tall plate on edge bows it in z by "
          f"{sag_um(kg_v, L_RAIL):.1f} µm over 300 mm, {sag_um(kg_v, C_BED):.2f} µm over 112 mm.",
          f"- 0.1 K through the 12.7 mm plate lying flat bows it in z by {sag_um(kg_h, L_RAIL):.1f} µm over 300 mm, "
          f"{sag_um(kg_h, C_BED):.2f} µm over 112 mm."]
    # interface force for V1 at 16 K (bilayer estimate)
    EA_p, EA_r = E_AL * 1e3 * PLATE_T * PLATE_H, E_ST * 1e3 * 2 * RAIL_W * RAIL_H
    EI = E_AL * 1e3 * PLATE_H * PLATE_T ** 3 / 12 + E_ST * 1e3 * 2 * RAIL_W * RAIL_H ** 3 / 12
    d = (PLATE_T + RAIL_H) / 2
    P16 = (A_AL - A_RAIL) * 16.0 / (1 / EA_p + 1 / EA_r + d * d / EI)
    L += [f"- Force the rail screws must carry to keep V1's rails bonded through a 16 K warm-up: {P16:.0f} N in the two "
          f"rails (model, bilayer). A 1 K change needs {P16 / 16:.0f} N."]

    # motor
    L += ["", "## 2. A NEMA 17 inside the box: case temperature in argon and in air (model)", "",
          "| box gas | box at | P (W) | h conv (W/m²K) | h rad (W/m²K) | case, free | case, flange on 1.5 W/K |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for gname, gas in (("argon", AR), ("air", AIR)):
        for Tb in (39.0, 71.0):
            for P in P_MOTOR:
                Ts, hc, hr, A = motor_T(gas, P, Tb + 273.15)
                Tm, _, _, _ = motor_T(gas, P, Tb + 273.15, G_MOUNT)
                L.append(f"| {gname} | {Tb:.0f} °C | {P:g} | {hc:.1f} | {hr:.1f} | {Ts - 273.15:.0f} °C "
                         f"(+{Ts - 273.15 - Tb:.0f} K) | {Tm - 273.15:.0f} °C (+{Tm - 273.15 - Tb:.1f} K) |")
    L += [f"", f"Exposed case area {A * 1e4:.0f} cm² (four sides and the back; estimate). Radiation is the same in both "
          "gases; argon's lower conductivity cuts the convection by about a quarter."]

    # seal
    L += ["", "## 3. Two FKM lip seals on the 10 mm shaft (motor outside): torque and heat (estimate)", "",
          "| lead | stroke | shaft speed (rev/s) | surface speed (m/s) | seal torque (N m) | seal heat while moving (W) | "
          "stroke torque at 1.9 N (N m) |", "|---|---|---:|---:|---:|---:|---:|"]
    for lead in (4.0, 10.0):
        for v, name in zip(SPEEDS, ("spread 40 mm/s", "return 104 mm/s")):
            rps = v / lead
            w = 2 * math.pi * rps
            Tlo, Thi = (2 * f * R_SHAFT for f in F_RING)
            Tload = F_STROKE * lead * 1e-3 / (2 * math.pi * ETA)
            L.append(f"| {lead:g} mm | {name} | {rps:.1f} | {w * R_SHAFT:.2f} | {Tlo:.2f}-{Thi:.2f} | "
                     f"{Tlo * w:.1f}-{Thi * w:.1f} | {Tload:.4f} |")
    L += ["", f"The motor holds {T_HOLD} N m (published). The seals take 6-19 % of it; the stroke itself well under 1 %.",
          "", "The BYU stage returns at 40 mm/s too (requirements R6), so on it both strokes take the 40 mm/s rows; "
          "the 104 mm/s rows are ftctl's default return. The drag per seal is the range first taken for O-rings, "
          "kept until the bench measures the torque (a spring scale on a lever)."]
    L += ["", "## 4. Small checks quoted in the review (model on estimates)", ""] + small_checks()
    (OUT / "review_calcs.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
