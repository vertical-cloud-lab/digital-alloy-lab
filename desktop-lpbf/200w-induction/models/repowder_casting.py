"""Can the rePOWDER's induction module cast small samples of a new aluminum composition without atomizing?
Lumped heat balances for the routes in README section 4 (issue 450, the rePOWDER redo).

Routes
  A. Freeze the charge in the induction crucible (power off, stopper down): how long it takes, how coarse the
     structure is, and how long before the chamber can be opened.
  B. Pour the melt (stopper up, ultrasound off) into a copper chill mold set where the sonotrode's plate sits: how
     fast a 5-25 g casting freezes, and its arm spacing.
  C. Pour with the ultrasound off onto the plate itself: how much heat the melt brings to the plate and the cup,
     against the Nov 13 bronze run that the lab's collection-cup work was sized for.

Every input about the lab's machine is in REPOWDER below with its source; everything else is a handbook value or
an estimate, labeled. Models are lumped (one temperature per body), so they give times and rates to within a factor
of about 2, not profiles.

SDAS rule: lambda_2 = 10 um * (t_f / 1 s)^(1/3), the usual coarsening law for Al alloys with a coefficient near the
middle of the published 7.5-11 range for Al-Cu and Al-Si castings (estimate). It is the rule
models/furnace_casting.py used for the custom furnace, so the two answers compare.

Run:  python desktop-lpbf/200w-induction/models/repowder_casting.py
Writes desktop-lpbf/200w-induction/out/repowder_casting.json
"""
from __future__ import annotations

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"

SIG = 5.670374e-8

# Aluminum (pure-Al handbook values; alloys within about 10 %)
L_AL = 397.0            # J/g latent heat
CP_LIQ = 1.18           # J/g K liquid
RHO_LIQ = 2.375         # g/cm3 at 660 C
RHO_SOL = 2.70          # g/cm3
T_LIQ = 640.0           # C, a generic alloy (models/alloys.py `generic`)
T_SOL = 600.0           # C, generic: 40 K freezing range (estimate)
RHO_GRAPHITE = 1.80     # g/cm3, isostatic graphite (handbook range 1.75-1.90)

# Copper (chill mold)
CP_CU = 0.385           # J/g K
RHO_CU = 8.96           # g/cm3

# Bronze, for the Nov 13 comparison (C63000 nickel-aluminum bronze; handbook-type values, estimate)
CP_BRONZE_SOL = 0.42    # J/g K, average 25 C to the solidus
CP_BRONZE_LIQ = 0.50    # J/g K
L_BRONZE = 230.0        # J/g (Cu alloys 200-250; estimate)
T_BRONZE_LIQ = 1050.0   # C (C63000 melts 1040-1055 C; handbook)


def cp_al(T):
    """Solid Al, 25-660 C: 0.90 J/g K at 25 C rising to about 1.17 near the melting point (handbook trend)."""
    return 0.90 + 0.27 * (T - 25.0) / 635.0


def h_al_solid(T):
    """Sensible enthalpy of solid Al from 25 C (J/g), integrating cp_al."""
    T = max(T, 25.0)
    return 0.90 * (T - 25.0) + 0.27 * (T - 25.0) ** 2 / (2.0 * 635.0)


def h_al(T):
    """Enthalpy (J/g) from 25 C; latent heat released linearly between T_SOL and T_LIQ."""
    if T <= T_SOL:
        return h_al_solid(T)
    if T <= T_LIQ:
        return h_al_solid(T) + L_AL * (T - T_SOL) / (T_LIQ - T_SOL)
    return h_al_solid(T_LIQ) + L_AL + CP_LIQ * (T - T_LIQ)


def cp_graphite(T):
    """Graphite: about 0.71 J/g K at 25 C, 1.6 at 700 C (handbook trend; linear fit, capped at 1.8)."""
    return min(1.8, 0.71 + 0.89 * (T - 25.0) / 675.0)


def h_graphite(T):
    T = max(T, 25.0)
    if T <= 25.0 + 675.0 * (1.8 - 0.71) / 0.89:
        return 0.71 * (T - 25.0) + 0.89 * (T - 25.0) ** 2 / (2.0 * 675.0)
    Tc = 25.0 + 675.0 * (1.8 - 0.71) / 0.89
    return h_graphite(Tc) + 1.8 * (T - Tc)


def h_bronze(T):
    if T <= T_BRONZE_LIQ:
        return CP_BRONZE_SOL * (T - 25.0)
    return CP_BRONZE_SOL * (T_BRONZE_LIQ - 25.0) + L_BRONZE + CP_BRONZE_LIQ * (T - T_BRONZE_LIQ)


def sdas_um(t_f_s):
    return 10.0 * max(t_f_s, 1e-6) ** (1.0 / 3.0)


def invert(hfun, H, lo=0.0, hi=2000.0):
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if hfun(mid) < H:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------------------------------------------------------
# The machine. The lab's crucible (atomizer-charge/README.md and atomizer-charge/repowder-reference/README.md on
# branch claude/issue-222-20260925-0343): graphite, 225 cm3 as quoted, with a sealing rod; bore 57 mm, 81 mm of
# straight bore and 102 mm from the rim to the floor's apex, rod 12.6 mm, about 0.5 kg of Al to the rim. Those were
# scaled from Indutherm's GU500 drawing (Fig. 61) and agree with what AMAZEMET's engineer said at the install. The
# graphite wall and base are not dimensioned anywhere the lab has: WALL_MM and BASE_MM are estimates. The 400 cm3
# crucible is an upgrade the lab doesn't own, kept for comparison with the same proportions scaled up.
LAB_CRUCIBLE = dict(cc=225.0, id_mm=57.0, inner_height_mm=95.0, rod_od_mm=12.6, max_al_g=499.0,
                    basis="atomizer-charge/README.md (claude/issue-222-20260925-0343): bore 57 mm, 81 mm straight "
                          "bore and 102 mm rim to apex (95 mm used as the mean depth), rod 12.6 mm, 499 g of Al to "
                          "the rim; scaled from GU500 Fig. 61")
WALL_MM = 8.0           # graphite wall (estimate)
BASE_MM = 15.0          # base thickness, with the pour hole (estimate)
CRUCIBLES = {
    "225 cm3 (the lab's)": dict(id_mm=57.0, inner_height_mm=95.0),
    "400 cm3 (upgrade, same proportions)": dict(id_mm=57.0 * (400.0 / 225.0) ** (1 / 3),
                                                inner_height_mm=95.0 * (400.0 / 225.0) ** (1 / 3)),
}


def crucible_geometry(id_mm, inner_height_mm):
    d, h = id_mm, inner_height_mm
    od = d + 2.0 * WALL_MM
    vol_graphite_cm3 = (math.pi / 4.0 * (od ** 2 - d ** 2) * h + math.pi / 4.0 * od ** 2 * BASE_MM) / 1000.0
    area_out_m2 = (math.pi * od * (h + BASE_MM) + math.pi / 4.0 * od ** 2) / 1e6
    return dict(id_mm=round(d, 1), inner_height_mm=round(h, 1), od_mm=round(od, 1),
                graphite_g=round(vol_graphite_cm3 * RHO_GRAPHITE, 0), outer_area_m2=round(area_out_m2, 5))


def slug_height_mm(charge_g, id_mm=57.0, rod_mm=12.6):
    """Height of a charge frozen around the seated rod (flat-floor approximation; the real floor is a cone, so the
    slug is a few mm taller at the axis)."""
    return charge_g / RHO_SOL * 1000.0 / (math.pi / 4.0 * (id_mm ** 2 - rod_mm ** 2))


# Heat loss from the crucible once the power is off. Two bounds (estimates):
#  - "bare": the crucible radiates to the water-cooled coil and chamber (emissivity of graphite 0.8, view to cold
#    surroundings 1.0) - the fastest the charge can freeze in place;
#  - "insulated": a 10 mm ceramic-fiber or alumina sleeve between crucible and coil (k = 0.15 W/m K), most heat
#    leaving through it, plus radiation from the top of the melt (emissivity 0.3 for oxidized Al).
EPS_GRAPHITE = 0.8
EPS_AL_TOP = 0.3
K_SLEEVE = 0.15
SLEEVE_MM = 10.0
T_SURR = 30.0
T_OPEN = 400.0          # C: "Open the chamber at or below 400 C" (AMAZEMET's trainer, atomizer-training/sop.md L264,
                        # branch claude/issue-124-20261003-0335); Indutherm's GU500 manual (p. 42) says below 500 C

# A check on the two bounds: on Oct 28 the generator held 858 g of bronze at 1300 C on 3.9 kW (atomizer-runs/
# 2026-10-28/README.md, claude/issue-219-20261029-0156). With 50-80 % of that reaching the crucible (estimate for a
# 7 kHz coil on graphite), the crucible lost 2.0-3.1 kW at 1300 C. Scaled to 700 C as radiation (T^4) or as
# conduction (linear in T - T_SURR), that is the range below, which the two bounds should bracket.
HOLD_KW_1300 = 3.9
COIL_EFF = (0.5, 0.8)
T_HANDLE = 100.0        # C: cool enough to lift the crucible and slug out by hand with heat gloves (estimate)


def q_loss_w(T, geom, mode):
    Tk, Ts = T + 273.15, T_SURR + 273.15
    top = math.pi / 4.0 * (geom["id_mm"] / 1000.0) ** 2
    q_top = EPS_AL_TOP * SIG * top * (Tk ** 4 - Ts ** 4)
    if mode == "bare":
        return EPS_GRAPHITE * SIG * geom["outer_area_m2"] * (Tk ** 4 - Ts ** 4) + q_top
    return K_SLEEVE / (SLEEVE_MM / 1000.0) * geom["outer_area_m2"] * (T - T_SURR) + q_top


def freeze_in_crucible(charge_g, geom, mode, T0=800.0, dt=0.5):
    """Lumped melt + crucible cooling from T0. Returns start and end of freezing, the local freezing time, the
    SDAS rule's estimate, and the times until the crucible is at T_OPEN and T_HANDLE."""
    m_c = geom["graphite_g"]

    def H(T):
        return charge_g * h_al(T) + m_c * h_graphite(T)

    Ht = H(T0)
    t = 0.0
    T = T0
    t_start = t_end = t_open = None
    while T > T_HANDLE and t < 8 * 3600:
        Ht -= q_loss_w(T, geom, mode) * dt
        t += dt
        T = invert(H, Ht)
        if t_start is None and T <= T_LIQ:
            t_start = t
        if t_end is None and T <= T_SOL:
            t_end = t
        if t_open is None and T <= T_OPEN:
            t_open = t
    t_f = t_end - t_start
    return dict(t_freeze_start_min=round(t_start / 60.0, 1), t_freeze_end_min=round(t_end / 60.0, 1),
                local_freezing_time_s=round(t_f, 0), sdas_um=round(sdas_um(t_f), 0),
                t_to_400C_min=round(t_open / 60.0, 0), t_to_100C_min=round(t / 60.0, 0),
                q_loss_at_700C_W=round(q_loss_w(700.0, geom, mode), 0),
                slug_height_mm=round(slug_height_mm(charge_g, geom["id_mm"]), 0))


# Route B: a copper chill mold at the plate position. Interface heat-transfer coefficient (estimate): 300 W/m2 K
# is the low end (an air gap opens, a coated mold), 3,000 W/m2 K a clean copper chill early in freezing. A check
# against measurements: SDAS of 26-59 um in 19 mm copper molds (Khajeh 2011, doi:10.14288/1.0072022, as extracted
# by Edison in ../edison/atomizer-melt-casting).
H_CHILL = (300.0, 1000.0, 3000.0)


def chill_button(mass_g, d_mm, T_pour=750.0, T_mold0=30.0, mold_g=400.0, h=1000.0, dt=0.01):
    """A cylindrical casting of diameter d in a copper mold (side and bottom in contact, top free).
    Lumped casting and lumped mold; returns local freezing time, SDAS, and the mold's temperature rise."""
    vol_cm3 = mass_g / RHO_SOL
    height_mm = vol_cm3 * 1000.0 / (math.pi / 4.0 * d_mm ** 2)
    a_contact = (math.pi * d_mm * height_mm + math.pi / 4.0 * d_mm ** 2) / 1e6
    H_cast = mass_g * h_al(T_pour)
    T, Tm, t = T_pour, T_mold0, 0.0
    t_start = t_end = None
    while T > T_SOL - 1.0 and t < 3600:
        q = h * a_contact * (T - Tm)
        H_cast -= q * dt
        Tm += q * dt / (mold_g * CP_CU)
        t += dt
        T = invert(h_al, H_cast / mass_g)
        if t_start is None and T <= T_LIQ:
            t_start = t
        if t_end is None and T <= T_SOL:
            t_end = t
    t_f = t_end - t_start
    return dict(mass_g=mass_g, d_mm=d_mm, height_mm=round(height_mm, 1), h_W_m2K=h,
                local_freezing_time_s=round(t_f, 2), sdas_um=round(sdas_um(t_f), 1),
                mold_temp_at_solidus_C=round(Tm, 0))


def khajeh_check():
    """19 mm rod, 60 mm tall (estimate of their mold), the same lumped model: which h gives their 26-59 um?"""
    out = {}
    for h in (50.0, 100.0, 300.0, 1000.0, 3000.0):
        m = RHO_SOL * math.pi / 4.0 * 1.9 ** 2 * 6.0
        r = chill_button(m, 19.0, h=h, mold_g=2000.0)
        out[f"h={h:.0f}"] = dict(sdas_um=r["sdas_um"], t_f_s=r["local_freezing_time_s"])
    return out


# Route C: heat a pour with the ultrasound off would bring to the plate and cup, against the Nov 13 bronze run.
NOV13_BRONZE = dict(charge_g=815.989, T_pour_C=1300.0,
                    basis="atomizer-runs/runs.csv (claude/issue-219-20261125-2156), 2026-11-13: C63000, "
                          "815.989 g, melt 1300 C, 5 min hold")


# Pour rate through the crucible's bottom hole: an orifice, Q = Cd A sqrt(2 dp / rho). With a 0.5 mm bore and Cd 0.6
# it gives 1.1 g/s for Al at the 0.19 bar graining pressure and 5.6 g/s for bronze at 1.48 bar (turbo), against the
# lab's about 1 g/s (Oct 21, Al 4047) and 5.1 g/s (Oct 27, bronze) (atomizer-runs on branches
# claude/issue-261-20261020-2328 and claude/issue-219-20261029-0156). The lab's own analysis of Oct 28 fits a 0.7-0.9 mm
# bore, which would mean a lower Cd; the d^2 scaling below holds either way. Bores: 0.5 mm standard, 0.7 mm for
# Al-Si-Mg, 1 mm the largest atomizing nozzle; 2 mm is Indutherm's hole for water granulation (repowder-reference
# section 4.5, atomizer-training/sop.md L164).
CD = 0.6
RHO_BRONZE_LIQ = 7500.0   # kg/m3 (estimate for liquid C63000)


def orifice_g_s(d_mm, dp_bar, rho=RHO_LIQ * 1000.0, cd=CD):
    a = math.pi / 4.0 * (d_mm / 1000.0) ** 2
    return cd * a * math.sqrt(2.0 * dp_bar * 1e5 / rho) * rho * 1000.0


def pour_rates():
    # Oct 21: 169 g poured in at most 3.5 min, so at least 0.8 g/s.
    out = dict(check=dict(al_0p5mm_0p19bar_g_s=round(orifice_g_s(0.5, 0.19), 2), measured_oct21_g_s_at_least=0.8,
                          bronze_0p5mm_1p48bar_g_s=round(orifice_g_s(0.5, 1.48, rho=RHO_BRONZE_LIQ), 2),
                          measured_oct27_g_s=5.1))
    rows = []
    for d in (0.5, 0.7, 1.0, 2.0):
        for dp in (0.19, 1.5):
            q = orifice_g_s(d, dp)
            rows.append(dict(bore_mm=d, dp_bar=dp, g_s=round(q, 1), s_for_150_g=round(150.0 / q, 0),
                             s_for_300_g=round(300.0 / q, 0)))
    out["aluminum"] = rows
    return out


def pour_heat(charge_g, T_pour):
    return charge_g * h_al(T_pour) / 1000.0     # kJ above 25 C


def main():
    out = dict(inputs=dict(L_al=L_AL, cp_liq=CP_LIQ, T_liq=T_LIQ, T_sol=T_SOL, rho_graphite=RHO_GRAPHITE,
                           lab_crucible=LAB_CRUCIBLE, wall_mm=WALL_MM, base_mm=BASE_MM, eps_graphite=EPS_GRAPHITE,
                           k_sleeve=K_SLEEVE, sleeve_mm=SLEEVE_MM, T_open=T_OPEN, T_handle=T_HANDLE,
                           h_chill=H_CHILL, nov13=NOV13_BRONZE))
    a = {}
    for name, c in CRUCIBLES.items():
        g = crucible_geometry(c["id_mm"], c["inner_height_mm"])
        a[name] = dict(geometry=g)
        for charge in (100.0, 169.0, 300.0, 499.0):
            if "400" in name and charge < 300.0:
                continue
            for mode in ("bare", "insulated"):
                a[name][f"{charge:.0f} g, {mode}"] = freeze_in_crucible(charge, g, mode)
    out["A_freeze_in_crucible"] = a
    g = crucible_geometry(57.0, 95.0)
    lo = HOLD_KW_1300 * 1000.0 * COIL_EFF[0]
    hi = HOLD_KW_1300 * 1000.0 * COIL_EFF[1]
    t4 = ((700.0 + 273.15) ** 4 - (T_SURR + 273.15) ** 4) / ((1300.0 + 273.15) ** 4 - (T_SURR + 273.15) ** 4)
    lin = (700.0 - T_SURR) / (1300.0 - T_SURR)
    out["A_loss_check_from_oct28_holding_power"] = dict(
        loss_at_1300C_W=[round(lo), round(hi)],
        implied_loss_at_700C_W=[round(lo * t4), round(hi * lin)],
        model_bounds_at_700C_W=dict(insulated=round(q_loss_w(700.0, g, "insulated")),
                                    bare=round(q_loss_w(700.0, g, "bare"))))
    b = []
    for mass, d in ((5.0, 12.0), (10.0, 15.0), (25.0, 20.0)):
        for h in H_CHILL:
            b.append(chill_button(mass, d, h=h))
    out["B_chill_mold"] = b
    out["B_khajeh_check_19mm"] = khajeh_check()
    bronze_kJ = NOV13_BRONZE["charge_g"] * h_bronze(NOV13_BRONZE["T_pour_C"]) / 1000.0
    c = dict(nov13_bronze_kJ=round(bronze_kJ, 0))
    for g in (100.0, 250.0, 500.0):
        for T in (750.0, 800.0, 900.0):
            kj = pour_heat(g, T)
            c[f"{g:.0f} g Al at {T:.0f} C"] = dict(kJ=round(kj, 0), fraction_of_nov13=round(kj / bronze_kJ, 2))
    # radiant flux from a melt surface relative to the Nov 13 bronze (T^4 ratio, same emissivity)
    c["radiant_flux_ratio_800C_vs_nov13"] = round(((800 + 273.15) / (NOV13_BRONZE["T_pour_C"] + 273.15)) ** 4, 2)
    out["C_pour_on_plate"] = c
    out["pour_rates"] = pour_rates()
    out["B_ingots_for_a_whole_charge"] = [chill_button(m, d, h=h, mold_g=mg)
                                          for (m, d, mg) in ((100.0, 30.0, 1500.0), (150.0, 40.0, 2500.0))
                                          for h in H_CHILL]
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    res = main()
    (OUT / "repowder_casting.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "inputs"}, indent=1))
