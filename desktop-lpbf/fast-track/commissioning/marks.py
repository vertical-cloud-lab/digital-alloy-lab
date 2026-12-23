"""The derived numbers behind FT-1's commissioning pass marks (issue 489; README.md in this folder).

Each block turns sourced inputs into the numbers a pass mark rests on. The README labels each input as a source, a
model or an estimate; the labels are repeated here next to the constants.

Run: python desktop-lpbf/fast-track/commissioning/marks.py  ->  out/marks.json, out/marks.md (about a minute: the
rung-1 table runs the process folder's Eagar-Tsai model).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
FT = HERE.parent

# --------------------------------------------------------------------------------------------------
# Calorimetric power check (S2): P = m_dot c_p dT across the water-cooled dump (parts.csv L9)
# --------------------------------------------------------------------------------------------------
RHO_W = 998.2            # kg/m3, water at 20 C (source: CRC Handbook / NIST WebBook)
CP_W = 4182.0            # J/kg K, water at 20 C (source: CRC Handbook / NIST WebBook)
FLOW_LPM = 2.0           # L/min through the dump (source: the every-step video's beat 6.0032, fast-track plan)
U_DT_K = 0.03            # K, 1 sigma of the zeroed rise (estimate: the zero-scatter mark this folder sets)
U_FLOW_CATCH = 0.005     # timed bucket catch: 2 L in about 60 s, 0.2 s and 1 g (estimate)
U_FLOW_FT110 = 0.03      # Gems FT-110 173931: +-3 % of reading (source: lo_parts.py, the repo's flowmeter row)

# NIST ITS-90 type T coefficients, 0 to 400 C: E (uV) = sum c_i t^i (source: NIST Monograph 175)
TYPE_T = (0.0, 3.8748106364e1, 3.3292227880e-2, 2.0618243404e-4, -2.1882256846e-6, 1.0996880928e-8,
          -3.0815758772e-11, 4.5479135290e-14, -2.7512901673e-17)


def mcp(flow_lpm=FLOW_LPM):
    """W/K carried by the water at flow_lpm."""
    return flow_lpm / 60e3 * RHO_W * CP_W


def type_t_seebeck(t_c=20.0):
    """uV/K of a type T pair at t_c (derivative of the ITS-90 polynomial)."""
    return sum(i * c * t_c ** (i - 1) for i, c in enumerate(TYPE_T) if i)


def calorimeter():
    k = mcp()
    rows = []
    for P in (40.0, 100.0, 200.0, 300.0, 400.0):
        dT = P / k
        u_catch = math.hypot(U_DT_K / dT, U_FLOW_CATCH)
        u_meter = math.hypot(U_DT_K / dT, U_FLOW_FT110)
        rows.append(dict(P_W=P, dT_K=round(dT, 3), dT_uV_typeT=round(dT * type_t_seebeck(), 2),
                         u_rel_catch=round(u_catch, 4), u_rel_FT110=round(u_meter, 4)))
    return dict(flow_Lpm=FLOW_LPM, mcp_W_per_K=round(k, 2), seebeck_T_uV_per_K_20C=round(type_t_seebeck(), 2),
                u_dT_K=U_DT_K, rows=rows,
                note="u_rel: 1 sigma relative uncertainty of P with the flow from a timed catch (0.5 %) or the FT-110 "
                     "alone (3 %); the zeroed rise's scatter is the 0.03 K mark")


# --------------------------------------------------------------------------------------------------
# Thermocouples (FT-0): fixed points and ASTM E230 tolerances
# --------------------------------------------------------------------------------------------------
P_PROVO_KPA = 85.6       # kPa, station pressure in Provo (source: the repo's CFD and gas notes, out/summary.md)
# Antoine, water, 344-373 K: log10(P/bar) = A - B / (T/K + C) (source: NIST WebBook, Bridgeman and Aldrich 1964)
ANT_A, ANT_B, ANT_C = 5.08354, 1663.125, -45.622

# ASTM E230 initial tolerances, the larger of a fixed value and a share of the reading (source: ASTM E230 table 1)
E230 = {"K standard": (2.2, 0.0075), "K special": (1.1, 0.004), "T standard": (1.0, 0.0075), "T special": (0.5, 0.004)}


def boiling_C(p_kpa):
    return ANT_B / (ANT_A - math.log10(p_kpa / 100.0)) - ANT_C - 273.15


def thermocouples():
    tb = boiling_C(P_PROVO_KPA)
    dTdP = (boiling_C(P_PROVO_KPA + 0.5) - boiling_C(P_PROVO_KPA - 0.5)) / 1.0
    tol = {k: {str(t): round(max(a, b * abs(t)), 2) for t in (0, 95, 200, 240)} for k, (a, b) in E230.items()}
    return dict(boiling_C_at_P=round(tb, 2), P_kPa=P_PROVO_KPA, boiling_C_at_1atm=round(boiling_C(101.325), 2),
                dT_per_kPa=round(dTdP, 3), E230_tolerance_C=tol)


# --------------------------------------------------------------------------------------------------
# Scan field: SCANLAB hurrySCAN 25 specs at the LINOS f = 254.4 mm (process/optics.py)
# --------------------------------------------------------------------------------------------------
F_MM = 254.4             # mm, LINOS 4401-288-000-20 EFL (source: datasheet, process/optics.py)
HS25 = dict(gain_mrad=5.0, offset_mrad=5.0, nonlinearity_mrad=3.5, nonlinearity_over_deg=44.0, skew_mrad=1.5,
            drift_8h_mrad=0.6)   # source: SCANLAB hurrySCAN 25 page (read 2026-12-17); 8 h drift: process/README.md
GALVO_RANGE_RAD = (0.26, 0.40)   # optical, galvo 1 and 2 (source: the same page)
CORREXION_UM, CORREXION_F = 20.0, 163.0   # correXion pro: < 20 um after correction at f = 163 (source: SCANLAB)
AXIS = (0.0, -30.0)      # lens axis in the machine frame (source: ftctl config.Scan offsets)
R_MIN = 15.0             # back-reflection keep-out radius (source: ftctl config.BackReflection)


def field():
    mm = lambda mrad: round(F_MM * mrad / 1e3, 3)
    half = 20.0 / F_MM                                    # optical half-angle for +-20 mm
    full_half = math.radians(HS25["nonlinearity_over_deg"]) / 2
    nl_scaled = HS25["nonlinearity_mrad"] * (half / full_half) ** 2       # quadratic scaling (estimate)
    grid = [(x, y) for x in range(-20, 21, 5) for y in range(-20, 21, 5)]
    inside = [(x, y) for x, y in grid if math.hypot(x - AXIS[0], y - AXIS[1]) < R_MIN]
    return dict(mm_per_mrad=round(F_MM / 1e3, 4),
                gain_mm=mm(HS25["gain_mrad"]), offset_mm=mm(HS25["offset_mrad"]), skew_mm=mm(HS25["skew_mrad"]),
                nonlinearity_full_field_mm=mm(HS25["nonlinearity_mrad"]),
                nonlinearity_pm20mm_mm=mm(nl_scaled), half_angle_pm20mm_rad=round(half, 4),
                gain_share_of_range=[round(HS25["gain_mrad"] / 1e3 / r, 4) for r in GALVO_RANGE_RAD],
                drift_8h_mm=mm(HS25["drift_8h_mrad"]),
                correxion_um_at_f=round(CORREXION_UM * F_MM / CORREXION_F, 1),
                grid_9x9_5mm_points=len(grid), grid_points_in_keepout=inside,
                keepout_share=round(len(inside) / len(grid), 3))


# --------------------------------------------------------------------------------------------------
# Cover slide (FT-0): what a sooted slide costs (process/README.md 1.4 and analysis/coupled/README.md Q2)
# --------------------------------------------------------------------------------------------------
Z_R_MM = 3.88            # Rayleigh range of the 76 um spot (source: process/README.md 1.2)
SLIDE = {0.01: 1.18, 0.02: 2.36}   # absorbed share -> scanning focus shift, mm (model: process/README.md 1.4)


def slide():
    rows = []
    for a, dz in SLIDE.items():
        g = math.sqrt(1 + (dz / Z_R_MM) ** 2)
        rows.append(dict(loss=a, dz_mm=dz, dz_over_zR=round(dz / Z_R_MM, 2), spot_growth=round(g, 3),
                         peak_irradiance=round((1 - a) / g ** 2, 3)))
    return dict(z_R_mm=Z_R_MM, rows=rows,
                note="the coupled model's layer-mean shift at 2 % soot is far smaller (0.033-0.074 mm): this is the "
                     "process README's transient worst case, the cautious one")


# --------------------------------------------------------------------------------------------------
# Coupons (rung 4): Archimedes density (ASTM B311) against the balance's readability
# --------------------------------------------------------------------------------------------------
RHO_ALSI = 2670.0        # kg/m3, AlSi10Mg (source: process/meltpool.py, Tang's thesis inputs)
RHO_WATER_22 = 997.8     # kg/m3, water at 22 C (source: CRC Handbook)
P4_SIGMA_MG = 2.0        # mg, the Scout STX223's repeatability, 1 sigma (source: Ohaus's datasheet via search; PR 517's P4)


def archimedes():
    rows = []
    for name, (a, b, h) in {"10 x 10 x 15": (10, 10, 15), "10 x 10 x 5": (10, 10, 5), "5 x 5 x 15": (5, 5, 15),
                            "5 x 5 x 5": (5, 5, 5)}.items():
        ma = a * b * h * 1e-9 * RHO_ALSI * 1e3            # g in air
        mw = ma * (1 - RHO_WATER_22 / RHO_ALSI)           # g, apparent in water
        D = ma - mw
        r = dict(coupon_mm=name, mass_g=round(ma, 3))
        for s_mg in (0.1, 1.0, P4_SIGMA_MG, 10.0):
            s = s_mg * 1e-3
            # rho = ma rho_w / (ma - mw): d rho / rho from each weighing's sigma
            rel = math.hypot(mw / (ma * D) * s, 1.0 / D * s)
            r[f"u_rel_{s_mg:g}mg"] = round(rel, 5)
        rows.append(r)
    return dict(rho_ref_kg_m3=RHO_ALSI, rows=rows,
                note="1 sigma relative uncertainty of the density from the two weighings alone; bubbles and water "
                     "temperature add to it (B311's surfactant and temperature correction)")


# --------------------------------------------------------------------------------------------------
# Dose calibration (FT-1): what a 1 mg balance (parts.csv P4, PR 517) does to the dose's numbers
# --------------------------------------------------------------------------------------------------
LAYER_G = 0.050          # g, one 30 um layer on the Ø40 (model: commission.layer_mass_g)
TARGET_LAYERS = 2.0      # the dose's target, in layers (source: commission.dose_calibration's default)
FREE_FLOW_LAYERS = 0.5   # its free-flow mark, in layers (source: the same)
REPEATS = 3              # strokes at each pulse length (source: the same)
CV_LIMIT = 0.15          # dose_spread_test's pass mark (source: commission.dose_spread_test)


def dose():
    s = P4_SIGMA_MG * 1e-3
    target, free = TARGET_LAYERS * LAYER_G, FREE_FLOW_LAYERS * LAYER_G
    return dict(sigma_g=s, target_g=target, free_flow_g=free,
                u_rel_target=round(s / target, 4), u_rel_free_mean=round(s / free / math.sqrt(REPEATS), 4),
                cv_measured_at_limit=round(math.hypot(CV_LIMIT, s / target), 4),
                note="the balance's 1 sigma on one stroke's dose at the target, on the mean of the repeats at the "
                     "free-flow mark, and the CV the 20-cycle test would read for a true CV at its limit (the two "
                     "add in quadrature)")


# --------------------------------------------------------------------------------------------------
# Rung 1 (bare 6061 plate, 25 C): track widths against absorptivity (process/meltpool.py, Eagar-Tsai)
# --------------------------------------------------------------------------------------------------
def rung1(As=(0.05, 0.1, 0.15, 0.2, 0.3, 0.4)):
    sys.path.insert(0, str(FT / "process"))
    import meltpool as mp                                 # noqa: E402
    lines = [(50.0, 0.5)] + [(P, v) for P in (100.0, 200.0, 300.0, 400.0) for v in (0.25, 0.5, 1.0, 2.0)]
    table = []
    for P, v in lines:
        row = dict(P_W=P, v_m_s=v)
        for A in As:
            t = mp.track(mp.AL6061, P, v, A, 25.0)
            row[f"W_um_A{A:g}"] = round(t["W_um"], 1)
            row[f"D_um_A{A:g}"] = round(t["D_um"], 1)
            row[f"Ke_A{A:g}"] = round(float(mp.keyhole_number(mp.AL6061, P, v, A, 25.0)), 1)
        table.append(row)
    return dict(material="6061 (process/meltpool.py AL6061)", T0_C=25.0, A=list(As), rows=table)


# --------------------------------------------------------------------------------------------------
# Single-layer pads (between rung 3 and rung 4): Tang's overlap at the cube set and its neighbors
# --------------------------------------------------------------------------------------------------
PADS = {"A": (255.0, 1.25, 0.08), "B": (255.0, 1.25, 0.10), "C": (255.0, 1.25, 0.12), "D": (255.0, 1.25, 0.14),
        "E": (255.0, 1.0, 0.10), "F": (205.0, 1.25, 0.10)}    # B is the cube set (source: process README 2.2)
LAYER_UM = 30.0          # the first build's layer (source: process README 2.2)


def pads():
    sys.path.insert(0, str(FT / "process"))
    import meltpool as mp                                 # noqa: E402
    A = json.loads((FT / "process" / "out" / "process_window.json").read_text())["calibration"]["A"]
    rows = []
    for k, (P, v, H) in PADS.items():
        t = mp.track(mp.ALSI10MG, P, v, A, 200.0)
        rows.append(dict(pad=k, P_W=P, v_m_s=v, hatch_mm=H, W_um=round(t["W_um"], 1), D_um=round(t["D_um"], 1),
                         tang=round(mp.tang_value(t["W_um"], t["D_um"], H * 1e3, LAYER_UM), 3),
                         E_J_mm3=round(P / (v * 1e3 * H * LAYER_UM * 1e-3), 1)))
    return dict(material="AlSi10Mg", T0_C=200.0, A=round(A, 3), layer_um=LAYER_UM, rows=rows)


def markdown(res):
    c, t, f, s, a, r = (res[k] for k in ("calorimeter", "thermocouples", "field", "slide", "archimedes", "rung1"))
    pd = res["pads"]
    L = ["# Derived numbers for the commissioning pass marks (`marks.py`)", "",
         "Generated by [`../marks.py`](../marks.py); the README in this folder says where each input comes from.", "",
         f"## Calorimeter at {c['flow_Lpm']:g} L/min: m_dot c_p = {c['mcp_W_per_K']} W/K "
         f"(type T: {c['seebeck_T_uV_per_K_20C']} uV/K at 20 C)", "",
         "| P (W) | Rise (K) | Rise, type T pair (uV) | u(P), timed catch | u(P), FT-110 alone |", "|---:|---:|---:|---:|---:|"]
    L += [f"| {x['P_W']:.0f} | {x['dT_K']:.3f} | {x['dT_uV_typeT']:.1f} | {100 * x['u_rel_catch']:.1f} % | "
          f"{100 * x['u_rel_FT110']:.1f} % |" for x in c["rows"]]
    L += ["", f"## Thermocouples: water boils at {t['boiling_C_at_P']} °C at {t['P_kPa']} kPa "
          f"({t['dT_per_kPa']} K per kPa; {t['boiling_C_at_1atm']} °C at 1 atm)", "",
          "| ASTM E230 class | 0 °C | 95 °C | 200 °C | 240 °C |", "|---|---:|---:|---:|---:|"]
    L += [f"| {k} | ±{v['0']} | ±{v['95']} | ±{v['200']} | ±{v['240']} |" for k, v in t["E230_tolerance_C"].items()]
    L += ["", "## Scan field at f = 254.4 mm", "",
          f"- 1 mrad = {f['mm_per_mrad']} mm. Gain error < 5 mrad = {f['gain_mm']} mm "
          f"({100 * f['gain_share_of_range'][0]:.1f} % of galvo 1's range, {100 * f['gain_share_of_range'][1]:.1f} % "
          f"of galvo 2's); zero offset {f['offset_mm']} mm; skew {f['skew_mm']} mm.",
          f"- Nonlinearity < 3.5 mrad over 44° = {f['nonlinearity_full_field_mm']} mm at full field; scaled "
          f"quadratically to ±20 mm ({f['half_angle_pm20mm_rad']} rad): {f['nonlinearity_pm20mm_mm']} mm.",
          f"- 8 h drift 0.6 mrad = {f['drift_8h_mm']} mm. correXion pro's 20 µm at f = 163 scales to "
          f"{f['correxion_um_at_f']} µm here.",
          f"- A 9 × 9 grid at 5 mm pitch: {len(f['grid_points_in_keepout'])} of {f['grid_9x9_5mm_points']} points fall "
          f"inside the 15 mm keep-out about (0, -30): {f['grid_points_in_keepout']}.", "",
          "## Cover slide (process README 1.4's thermal lens, transient worst case)", "",
          "| Loss | Focus shift (mm) | Over z_R | Spot growth | Peak irradiance |", "|---:|---:|---:|---:|---:|"]
    L += [f"| {100 * x['loss']:.0f} % | {x['dz_mm']} | {x['dz_over_zR']} | {x['spot_growth']} | "
          f"{x['peak_irradiance']} |" for x in s["rows"]]
    L += ["", "## Archimedes density: 1 sigma from the weighings alone", "",
          "Columns: the balance's 1 sigma per weighing. 2 mg is the Scout STX223's repeatability (parts.csv P4, "
          "PR 517).", "",
          "| Coupon (mm) | Mass (g) | 0.1 mg | 1 mg | 2 mg (P4) | 10 mg |", "|---|---:|---:|---:|---:|---:|"]
    L += [f"| {x['coupon_mm']} | {x['mass_g']} | {100 * x['u_rel_0.1mg']:.3f} % | {100 * x['u_rel_1mg']:.2f} % | "
          f"{100 * x['u_rel_2mg']:.2f} % | {100 * x['u_rel_10mg']:.1f} % |" for x in a["rows"]]
    d = res["dose"]
    L += ["", f"## Dose calibration on a balance with {1e3 * d['sigma_g']:g} mg 1 sigma (P4)", "",
          f"- One stroke at the target ({d['target_g']:.3f} g): {100 * d['u_rel_target']:.1f} %.",
          f"- The mean of the repeats at the free-flow mark ({d['free_flow_g']:.3f} g): "
          f"{100 * d['u_rel_free_mean']:.1f} %.",
          f"- The 20-cycle test: a true CV of 15 % reads {100 * d['cv_measured_at_limit']:.2f} %."]
    As = r["A"]
    L += ["", "## Rung 1: Eagar–Tsai width (µm) on 6061 at 25 °C against absorptivity A", "",
          "| P (W) | v (m/s) | " + " | ".join(f"A {A:g}" for A in As) + " |",
          "|---:|---:|" + "---:|" * len(As)]
    L += [f"| {x['P_W']:.0f} | {x['v_m_s']:g} | " + " | ".join(f"{x[f'W_um_A{A:g}']:.0f}" for A in As) + " |"
          for x in r["rows"]]
    L += ["", "0 = no melt in the model. Depths and keyhole numbers are in `marks.json`.", "",
          f"## Single-layer pads: AlSi10Mg at 200 °C, A = {pd['A']}, {pd['layer_um']:g} µm layer", "",
          "| Pad | P (W) | v (m/s) | Hatch (mm) | W (µm) | D (µm) | Tang | E (J/mm³) |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]
    L += [f"| {x['pad']} | {x['P_W']:.0f} | {x['v_m_s']:g} | {x['hatch_mm']:.2f} | {x['W_um']:.0f} | {x['D_um']:.0f} | "
          f"{x['tang']:.2f} | {x['E_J_mm3']:.0f} |" for x in pd["rows"]]
    return "\n".join(L) + "\n"


def main():
    res = dict(calorimeter=calorimeter(), thermocouples=thermocouples(), field=field(), slide=slide(),
               archimedes=archimedes(), dose=dose(), rung1=rung1(), pads=pads())
    OUT.mkdir(exist_ok=True)
    (OUT / "marks.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "marks.md").write_text(markdown(res))
    print((OUT / "marks.md").read_text())


if __name__ == "__main__":
    main()
