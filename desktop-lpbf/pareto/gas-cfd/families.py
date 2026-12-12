"""Nozzle families, plates and collectors as gcfd.py specs, with each family's own pressure-drop model (issue 389).

Plates (mm; the plate's centre at the origin, gas along +y):
  T3    FT-1T3's 112 x 51 plate, three 104 x 13 blanks (cad/ft_model.py T3)
  D40   the Ø40 plate, Ø30 build area (analysis/configurations/gas_spatter.py)
  D25   the Ø25 sleeve's plate, Ø20 build area (estimate: the Ø40's 5 mm margin)
  BAR1  one 104 x 13 blank on a 112 x 21 plate (estimate: 4 mm margins)

Families (how each exit is modelled in gcfd.py):
  REF     the current slot nozzle, MK-27 with three 100-mesh screens and the Ø4 pin (fix 2): a 120 x 4 slot at
          z 2-6, 7 mm before the plate, with fix 2's slot-exit profile along x from the repo's fine mesh
          (analysis/out/cfd/ft1t3.json, fix2_fine slot_exit profile_1mm, made symmetric), 5 % turbulence at 0.5 mm
  SLOT    an even slot of any height, height above the bed, angle and gap: what a porous-faced diffuser box, a
          DMLS nozzle with a printed straightener, or MK-27 would give if its exit were even. Turbulence 3-10 %
  KNIFE   a stock compressed-air knife (Coanda): a 0.05 mm (0.002 in.) gap, modelled by a slot 0.6 mm tall that
          carries the knife's momentum (a plane jet far from its source depends only on its momentum; the extra
          0.6/0.05 of mass is small against what the knife entrains), 20 % turbulence
  JETS    a row of round jets (drilled tube; flat-jet nozzles): square holes of the same area at a pitch, each
          with its share of the flow; fan_deg spreads a flat-jet nozzle's exit along x
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
FT1T3 = REPO / "desktop-lpbf" / "fast-track" / "analysis" / "out" / "cfd" / "ft1t3.json"
RHO, MU = 1.65, 2.26e-5

PLATES = {
    "T3": dict(plate=dict(shape="rect", w=112.0, l=51.0),
               build=dict(kind="rects", rects=[[-52, 52, -22.5, -9.5], [-52, 52, -6.5, 6.5], [-52, 52, 9.5, 22.5]])),
    "D40": dict(plate=dict(shape="round", d=40.0), build=dict(kind="circle", d=30.0)),
    "D25": dict(plate=dict(shape="round", d=24.8), build=dict(kind="circle", d=20.0)),
    "BAR1": dict(plate=dict(shape="rect", w=112.0, l=21.0), build=dict(kind="rects", rects=[[-52, 52, -6.5, 6.5]])),
}
PLATE_W = {"T3": 112.0, "D40": 40.0, "D25": 25.0, "BAR1": 112.0}


SLOT_W = {"T3": 120.0, "BAR1": 120.0, "D40": 45.0, "D25": 45.0}


def slot_width(plate: str) -> float:
    """The exit's width: T3 120 (MK-27a), Ø40 45 (MK-11a, cad/ft_model.py nozzle_slot); the Ø25 sleeve sits in the Ø40
    well and uses its nozzle; the single bar takes the T3's."""
    return SLOT_W.get(plate, PLATE_W[plate] + 8.0)


def ref_profile(bin_mm=4.0, half_w=60.0):
    """Fix 2's slot-exit speed along x (the repo's fine mesh, 1 mm points), made symmetric and averaged in 4 mm bins
    (the repo's own averaging scale), as factors on the mean."""
    d = json.loads(FT1T3.read_text())
    p = d["cases"]["fix2_fine"]["slot_exit"]["profile_1mm"]
    x, u = np.array(p["x_mm"]), np.array(p["uy"])
    edges = np.arange(0.0, half_w + 1e-9, bin_mm)
    f = []
    for a, b in zip(edges[:-1], edges[1:]):
        sel = (np.abs(x) >= a) & (np.abs(x) < b)
        f.append(float(u[sel].mean()))
    f = np.array(f) / np.mean(f)
    return dict(edges=edges.tolist(), f=f.tolist(), cov=float(np.std(f) / np.mean(f)),
                source="analysis/out/cfd/ft1t3.json, fix2_fine slot_exit profile_1mm, symmetrized, 4 mm bins")


def spec(family: str, plate: str = "T3", *, h=4.0, z0=2.0, theta=0.0, gap=7.0, lpm=86.0, tu=0.05, lm=None,
         col_z1=8.0, col_gap=7.0, col_z0=2.0, w=None, mode="3d", pitch=4.0, d_hole=1.5, fan_deg=0.0, knife_gap=0.0508,
         jet_w=6.0, jet_h=1.5,
         iters=500, avg=200, chamber=None):
    w = slot_width(plate) if w is None else w
    r2 = lambda v: round(float(v), 2)                      # geometry on a 0.01 mm grid (exact block faces)
    h, z0, gap, col_z1, col_gap, col_z0, w = map(r2, (h, z0, gap, col_z1, col_gap, col_z0, w))
    theta, lpm, tu = round(float(theta), 3), round(float(lpm), 3), round(float(tu), 4)
    s = dict(mode=mode, **json.loads(json.dumps(PLATES[plate])))
    noz = dict(kind="slot", w=w, h=h, z0=z0, theta=theta, gap=gap, lpm=lpm, tu=tu, lm=lm, profile=None,
               body_h=max(14.0, z0 + h + 2.0), body_d=28.0, body_margin=7.5)
    if family == "REF":
        noz.update(h=4.0, z0=2.0, theta=0.0, w=120.0, tu=0.05, lm=0.5, profile=ref_profile())
    elif family == "KNIFE":
        # momentum per unit width of the real knife: rho (Q/W)^2 / b; carried by a 0.6 mm virtual slot
        q_w = lpm / 60000.0 / (w * 1e-3)
        j = RHO * q_w ** 2 / (knife_gap * 1e-3)
        h_e = 0.6
        u_e = math.sqrt(j / (RHO * h_e * 1e-3))
        lpm_e = u_e * h_e * 1e-3 * w * 1e-3 * 60000.0
        noz.update(h=h_e, lpm=lpm_e, tu=max(tu, 0.2), lm=0.1, body_h=max(25.0, z0 + h_e + 10.0), body_d=30.0, sz_exit=0.1,
                   knife=dict(gap_mm=knife_gap, lpm_real=lpm, momentum_N_per_m=j, u_gap_m_s=q_w / (knife_gap * 1e-3)))
    elif family == "JETS":
        a = round(d_hole * math.sqrt(math.pi / 4.0), 2)   # square of the hole's area (0.01 mm, so the mesh's
                                                          # breakpoints and the inlet's area agree to round-off)
        n = int(round(w / pitch))
        noz.update(kind="jets", h=a, n=n, pitch=pitch, fan_deg=fan_deg, d_hole=d_hole, lm=0.07 * d_hole,
                   body_h=max(14.0, z0 + a + 4.0))
    elif family == "FLAT":
        # flat-jet nozzles: rectangular orifices jet_w x jet_h at a pitch, the exit fanned +-fan_deg/2 along x
        n = int(round(w / pitch))
        noz.update(kind="jets", h=jet_h, jet_w=jet_w, n=n, pitch=pitch, fan_deg=fan_deg, stagger=True,
                   lm=0.07 * jet_h, body_h=max(14.0, z0 + jet_h + 6.0), body_d=20.0)
    elif family != "SLOT":
        raise ValueError(family)
    s["noz"] = noz
    s["col"] = dict(w=w + 5.0, z0=col_z0, z1=col_z1, gap=col_gap, body_h=max(15.0, col_z1 + 4.0), body_d=20.0,
                    body_margin=5.0)
    if family == "KNIFE":
        # the collector draws the knife's real flow; the virtual slot's extra mass leaves by a vent in the chamber
        # roof behind the collector (in the machine that gas is entrained chamber gas, not new gas)
        s["col"].update(lpm=lpm, vent=True)
    s["chamber"] = dict(xh=200.0, y0=-150.0, y1=150.0, zt=148.0) if chamber is None else chamber
    s["iters"], s["avg"] = iters, avg
    s["family"] = family
    s["plate_id"] = plate
    return s


# ------------------------------------------------------------------------------------- pressure drops of the hardware
def perforated_plate_K(phi: float, t_over_d: float = 0.5) -> float:
    """Loss coefficient on the approach velocity of a perforated plate (Idelchik, Handbook of Hydraulic Resistance,
    diagram 8-3, thick-edged orifices: K = (0.5 (1-phi)^0.75 + tau (1-phi)^1.375 + (1-phi)^2 + lambda l/d) / phi^2,
    with tau from t/d; friction dropped)."""
    tau = {0.0: 1.35, 0.2: 1.22, 0.4: 1.10, 0.6: 0.84, 0.8: 0.42, 1.0: 0.24, 1.4: 0.10, 2.0: 0.02}
    ks = sorted(tau)
    tt = float(np.interp(t_over_d, ks, [tau[k] for k in ks]))
    return (0.5 * (1 - phi) ** 0.75 + tt * (1 - phi) ** 1.375 + (1 - phi) ** 2) / phi ** 2


def screen_dp(u, mesh_per_in=100.0, wire_mm=0.114, n=1):
    """Armour & Cannon (1968) woven screen, as the repo's MK-27e (analysis/out/cfd/ft1t3.md section 5)."""
    dw = wire_mm * 1e-3
    M = mesh_per_in / 0.0254
    eps = 1 - math.pi * M * dw / 4
    a = 4 * (1 - eps) / dw
    L = 2 * dw
    Re = RHO * u / (MU * a)
    f = 8.61 / Re + 0.52
    return n * f * RHO * u ** 2 * a * L / eps ** 2


MOTT = {10: (0.062, 7.0), 20: (0.062, 4.7), 40: (0.078, 2.9), 100: (0.093, 1.9)}   # grade: (thickness in, K_G)


def sintered_dp(u, grade=20, mu_cp=0.0225):
    """Pressure drop (Pa) of Mott 316L porous sheet at face speed u (m/s), from Mott's data sheet as read on
    2026-12-12 (vendor/NOTES.md section 4): dP (psid) = K_G x flux (acfm/ft2) x viscosity (cP) x thickness (in).
    Argon 0.0225 cP. The law is linear (viscous); at the few m/s of a slot face an inertial term would add to it."""
    t_in, kg = MOTT[grade]
    flux = u * 196.85                         # m/s -> ft/min (acfm per ft2)
    return kg * flux * mu_cp * t_in * 6894.76


def orifice_dp(u_hole, cd=0.62):
    return 0.5 * RHO * (u_hole / cd) ** 2


def knife_dp(lpm, w_mm, gap_mm=0.0508, cd=0.8):
    """Pressure a Coanda knife needs to pass lpm through its gap (compressible isentropic, argon gamma 5/3)."""
    q = lpm / 60000.0
    u = q / (w_mm * 1e-3 * gap_mm * 1e-3) / cd
    c = 323.0
    M = min(u / c, 0.99)
    g = 5.0 / 3.0
    p0 = 101325.0 * (1 + (g - 1) / 2 * M ** 2) ** (g / (g - 1))
    return p0 - 101325.0, u * cd, M


if __name__ == "__main__":
    print(json.dumps(spec("REF")["noz"]["profile"]["f"][:5]))
    for phi in (0.2, 0.3, 0.4):
        print("perforated K", phi, round(perforated_plate_K(phi), 2), "dp at 3 m/s", round(perforated_plate_K(phi) * 0.5 * RHO * 9, 1))
    print("screen dp 3 m/s x3", round(screen_dp(2.99, n=3), 1))
    for g in (10, 20, 40, 100):
        print("Mott grade", g, "0.5 m/s", round(sintered_dp(0.5, g)), "Pa; 3 m/s", round(sintered_dp(3.0, g)), "Pa")
    print("knife 86 L/min 6 in", knife_dp(86, 152.4))
    print("knife 25 L/min 6 in", knife_dp(25, 152.4))
