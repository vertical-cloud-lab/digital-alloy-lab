#!/usr/bin/env python3
"""HTR-100 pre-order design checks.

Reads params.json (the one parameter source: inputs, sources and pass criteria), runs every
check for every design variant, and writes results.json stamped with the hash of params.json,
plus two SVG figures. Standard library only.

    python3 run_checks.py            # writes results.json, fig_fill.svg, fig_pressure.svg
"""
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = (HERE / "params.json").read_bytes()
P = json.loads(RAW)
STAMP = hashlib.sha256(RAW).hexdigest()[:12]

R = 8.314462618          # J/(mol K)
K = 273.15
PATM = P["constants"]["p_atm_bar"]
T0 = P["constants"]["room_C"]
TV = P["constants"]["vendor_room_C"]
CRIT = P["criteria"]
ASM = P["assumptions"]


# ---------------------------------------------------------------- helpers
def lerp(x, xs, ys):
    """Piecewise-linear interpolation, linear extrapolation from the end segments."""
    if x <= xs[0]:
        i = 0
    elif x >= xs[-1]:
        i = len(xs) - 2
    else:
        i = max(j for j in range(len(xs) - 1) if xs[j] <= x)
    return ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / (xs[i + 1] - xs[i])


def bisect(f, lo, hi, n=200):
    flo = f(lo)
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if (fm < 0) == (flo < 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return 0.5 * (lo + hi)


def v_upper(value, limit, pass_frac=CRIT["pressure_margin_pass"]):
    """Verdict for 'value must not exceed limit' (pressures, powers)."""
    if value is None or math.isinf(value) or math.isnan(value):
        return "FAIL", None
    m = (limit - value) / limit
    return ("PASS" if m >= pass_frac else "MARGINAL" if m >= 0 else "FAIL"), m


def v_temp(value_C, limit_C, pass_C=CRIT["temp_margin_pass_C"]):
    m = limit_C - value_C
    return ("PASS" if m >= pass_C else "MARGINAL" if m >= 0 else "FAIL"), m


# ---------------------------------------------------------------- water, route 1: design-notes table
ST = P["steam_table_design_notes"]


def psat_tab(t):
    return lerp(t, ST["T_C"], ST["p_sat_bar"])


def rhol_tab(t):
    return lerp(t, ST["T_C"], ST["rho_liq_kg_m3"])


# ---------------------------------------------------------------- water, route 2: IAPWS auxiliary equations
TC, PC, RHOC = 647.096, 22.064, 322.0
_A = [-7.85951783, 1.84408259, -11.7866497, 22.6807411, -15.9618719, 1.80122502]
_B = [1.99274064, 1.09965342, -0.510839303, -1.75493479, -45.5170352, -6.74694450e5]
_C = [-2.03150240, -2.68302940, -5.38626492, -17.2991605, -44.7586581, -63.9201063]


def psat_iapws(t):
    T = t + K
    tau = 1 - T / TC
    s = (_A[0] * tau + _A[1] * tau ** 1.5 + _A[2] * tau ** 3 + _A[3] * tau ** 3.5
         + _A[4] * tau ** 4 + _A[5] * tau ** 7.5)
    return PC * math.exp(TC / T * s) * 10.0


def rhol_iapws(t):
    tau = 1 - (t + K) / TC
    return RHOC * (1 + _B[0] * tau ** (1 / 3) + _B[1] * tau ** (2 / 3) + _B[2] * tau ** (5 / 3)
                   + _B[3] * tau ** (16 / 3) + _B[4] * tau ** (43 / 3) + _B[5] * tau ** (110 / 3))


def rhov_iapws(t):
    tau = 1 - (t + K) / TC
    return RHOC * math.exp(_C[0] * tau ** (2 / 6) + _C[1] * tau ** (4 / 6) + _C[2] * tau ** (8 / 6)
                           + _C[3] * tau ** (18 / 6) + _C[4] * tau ** (37 / 6) + _C[5] * tau ** (71 / 6))


def kH_H2_bar(t):
    """Henry constant of H2 in water (IAPWS G7-04 form), bar per unit mole fraction."""
    Tr = (t + K) / TC
    tau = 1 - Tr
    ln = -4.73284 / Tr + 6.08954 * tau ** 0.355 / Tr + 6.06066 * Tr ** (-0.41) * math.exp(tau)
    return math.exp(ln) * psat_iapws(t)


RHO20 = rhol_tab(T0)  # kg/m3 at the charging temperature


# ---------------------------------------------------------------- fill
# Routes: 1 = design-notes table, rigid vessel, no vapor mass, ideal gas (the owner's method, done right)
#         2 = IAPWS properties + vapor mass (lever rule) + steel thermal growth + H2 non-ideality and solubility
#         3 = route-1 physics with smooth IAPWS properties (used only to draw curves; equals route 1 at table points)
def v_free(V20, t, route):
    """Free volume at t. Route 2 lets the steel grow thermally; not inside the PTFE liner, whose cup
    expands more than the bore that holds it (so its free volume is taken as constant)."""
    if route in (1, 3) or V20 == P["vessel_common"]["V_free_liner_mL"]:
        return V20
    return V20 * (1 + 3 * ASM["alpha_316L_per_K"] * (t - T0))


def liquid_volume(fill_mL, V20, t, route, x_w=1.0):
    """Liquid volume (mL) at t for a charge of fill_mL measured at room temperature."""
    m = fill_mL * RHO20 / 1000.0                        # g
    if route in (1, 3):
        return 1000.0 * m / (rhol_tab(t) if route == 1 else rhol_iapws(t))   # no vapor mass, rigid vessel
    V = v_free(V20, t, 2)
    rl, rv = rhol_iapws(t) / 1000.0, x_w * rhov_iapws(t) / 1000.0   # g/mL
    return (m - rv * V) / (rl - rv)                      # lever rule


def liquid_full_T(fill_mL, V20, route):
    m = fill_mL * RHO20 / 1000.0
    if route == 1:
        f = lambda t: 1000.0 * m / rhol_tab(t) - V20
        hi = ST["T_C"][-1]
    elif route == 3:
        f = lambda t: 1000.0 * m / rhol_iapws(t) - V20
        hi = 372.0
    else:
        f = lambda t: 1000.0 * m / rhol_iapws(t) - v_free(V20, t, 2)
        hi = 372.0
    if f(T0) >= 0:
        return T0
    if f(hi) < 0:
        return None                                       # not liquid-full within range
    return bisect(f, T0, hi)


def max_fill(V20, t, route, vapor_frac=CRIT["vapor_space_min_frac"]):
    """Largest room-temperature charge (mL) leaving vapor_frac of the free volume as vapor at t."""
    f = lambda fill: liquid_volume(fill, V20, t, route) - (1 - vapor_frac) * v_free(V20, t, route)
    return bisect(f, 1.0, V20)


# ---------------------------------------------------------------- pressure
def p_air(fill_mL, V20, t, route):
    """Absolute pressure (bar), sealed with air at 1 atm and room temperature."""
    Vg0 = V20 - fill_mL
    Vl = liquid_volume(fill_mL, V20, t, route)
    Vg = v_free(V20, t, route) - Vl
    if Vg <= 0:
        return math.inf
    if route in (1, 3):
        return (psat_tab(t) if route == 1 else psat_iapws(t)) + PATM * (t + K) / (T0 + K) * Vg0 / Vg
    n_air = (PATM - psat_iapws(T0)) * 1e5 * Vg0 * 1e-6 / (R * (T0 + K))
    return psat_iapws(t) + n_air * R * (t + K) / (Vg * 1e-6) / 1e5


def p_h2(fill_mL, V20, t, pc_g, route, wfrac=0.0, Msol=116.12):
    """Absolute pressure (bar) for H2 charged to pc_g (bar gauge) at room temperature, no reaction."""
    Vg0 = V20 - fill_mL
    if route in (1, 3):
        Vl = liquid_volume(fill_mL, V20, t, route)
        Vg = V20 - Vl
        if Vg <= 0:
            return math.inf
        return (psat_tab(t) if route == 1 else psat_iapws(t)) + (pc_g + PATM) * (t + K) / (T0 + K) * Vg0 / Vg
    m = fill_mL * RHO20 / 1000.0
    n_w = (1 - wfrac) * m / 18.015
    n_s = wfrac * m / Msol
    x_w = n_w / (n_w + n_s)
    B = ASM["B_H2_cm3_mol"] * 1e-6
    pH0 = (pc_g + PATM - x_w * psat_iapws(T0)) * 1e5
    RT0 = R * (T0 + K)
    n_tot = pH0 * Vg0 * 1e-6 / (RT0 + B * pH0) + n_w * pH0 / (kH_H2_bar(T0) * 1e5)
    Vl = liquid_volume(fill_mL, V20, t, 2, x_w)
    Vg = (v_free(V20, t, 2) - Vl) * 1e-6
    if Vg <= 0:
        return math.inf
    RT = R * (t + K)
    kH = kH_H2_bar(t) * 1e5
    pH = bisect(lambda p: p * Vg / (RT + B * p) + n_w * p / kH - n_tot, 0.0, 5e8)
    return pH / 1e5 + x_w * psat_iapws(t)


def case_pressure(case, V20, route):
    run = P["runs"][case["run"]]
    if run["gas"] == "H2":
        return p_h2(case["fill_mL"], V20, case["T_C"], case["p_charge_bar_g"], route,
                    run.get("solute_wt_frac", 0.0), run.get("solute_M_g_mol", 116.12))
    return p_air(case["fill_mL"], V20, case["T_C"], route)


def nitrate_gas_bound(case, V20):
    """Upper bound (bar) from Ce(III)->CeO2 if every electron not covered by headspace O2 goes NO3- -> NO."""
    run = P["runs"][case["run"]]
    t, fill = case["T_C"], case["fill_mL"]
    Vg0 = V20 - fill
    n_air = (PATM - psat_iapws(T0)) * 1e5 * Vg0 * 1e-6 / (R * (T0 + K))
    n_ce = run["Ce_M_max"] * fill / 1000.0
    n_no = max(0.0, n_ce - 4 * 0.2095 * n_air) / 3.0
    Vg = v_free(V20, t, 2) - liquid_volume(fill, V20, t, 2)
    if Vg <= 0:
        return None, n_ce, n_air
    return n_no * R * (t + K) / (Vg * 1e-6) / 1e5, n_ce, n_air


# ---------------------------------------------------------------- head, disc, gauge, valve
HT = P["head_temperature"]


def t_head(t_vessel, cooled):
    ys = HT["cs02_C"] if cooled else HT["no_cooling_C"]
    return lerp(t_vessel, [TV] + HT["vessel_C"], [TV] + ys)


def vessel_T_for_head(limit_head_C, cooled):
    return bisect(lambda t: t_head(t, cooled) - limit_head_C, TV, 600.0)


D = P["discs"]


def disc_factor(t_disc):
    return lerp(t_disc, D["factor_T_C"], D["factor"])


def disc_numbers(disc, t_vessel, cooled):
    marked = D["marked_bar"][disc]
    f = disc_factor(t_head(t_vessel, cooled))
    return {"marked_bar": marked, "t_disc_C": t_head(t_vessel, cooled), "factor": f,
            "burst_nominal_bar": marked * f,
            "burst_low_bar": (1 - D["tolerance"]) * marked * f,
            "limit_cyclic_bar": D["ratio_cyclic"] * marked * f,
            "highest_burst_bar": (1 + D["tolerance"]) * marked * disc_factor(TV)}


G = P["gauges"]
VAL = P["valve_NV18"]


def valve_rating(t_head_C):
    (t1, p1), (t2, p2) = VAL["p_bar_at"]
    return lerp(t_head_C, [t1, t2], [p1, p2])


# ---------------------------------------------------------------- the checks for one design
def check_design(name, d):
    vessel = P["vessels"][d["vessel"]]
    seal = P["seals"][d["seal"]]
    mats = P["materials"]
    cooled = d["cs02"]
    out = {"label": d["label"], "checks": [], "cases": []}

    def add(cid, title, criterion, result, verdict, method, margin=None, route2=None, note=None):
        out["checks"].append({"id": cid, "check": title, "criterion": criterion, "result": result,
                              "margin": margin, "verdict": verdict, "method": method,
                              "route2": route2, "note": note})

    # --- seal / head compatibility (configuration)
    head_ok = (seal["head"] == "gasket") == d["gasket_head"]
    add("C0", "Seal fits the head ordered", f"{d['seal']} needs the {seal['head']} head",
        "gasket head" if d["gasket_head"] else "standard head", "PASS" if head_ok else "FAIL",
        "datasheet lookup")

    worst = {}
    for case in d["cases"]:
        run = P["runs"][case["run"]]
        t = case["T_C"]
        V20 = P["vessel_common"]["V_free_liner_mL"] if case["liner"] else P["vessel_common"]["V_free_mL"]
        tag = f"{run['label']} ({case['fill_mL']} mL{', liner' if case['liner'] else ''}, {t} C" + \
              (f", {case['p_charge_bar_g']} bar(g) H2 cold" if run["gas"] == "H2" else "") + ")"
        c = {"case": tag, "run": case["run"], "T_C": t, "fill_mL": case["fill_mL"], "V_free_mL": V20}

        # 1. assembled max temperature
        limits = {"vessel": vessel["T_max_C"], "seal " + d["seal"]: seal["T_max_C"]}
        if case["liner"]:
            limits["liner LN-100"] = P["liner"]["T_max_C"]
        limits["gauge socket (head 200 C)"] = vessel_T_for_head(G["socket_T_max_C"], cooled)
        limits["valve packing (head 232 C)"] = vessel_T_for_head(VAL["packing_T_max_C"], cooled)
        gov = min(limits, key=limits.get)
        vd, m = v_temp(t, limits[gov])
        add("C1", f"Usable temperature, {tag}", f"T max <= lowest part rating (gov.: {gov} {limits[gov]:.0f} C)",
            f"T max {t} C", vd, "min(vessel, seal, liner, head fittings at head temperature)",
            margin=f"{m:+.0f} C")

        # 2. fill
        r1_vl = liquid_volume(case["fill_mL"], V20, t, 1)
        r2_vl = liquid_volume(case["fill_mL"], V20, t, 2)
        frac1 = 1 - r1_vl / V20
        frac2 = 1 - r2_vl / v_free(V20, t, 2)
        tf1 = liquid_full_T(case["fill_mL"], V20, 1)
        tf2 = liquid_full_T(case["fill_mL"], V20, 2)
        c.update(vapor_frac_r1=frac1, vapor_frac_r2=frac2, liquid_full_r1=tf1, liquid_full_r2=tf2,
                 max_fill_r1=max_fill(V20, t, 1), max_fill_r2=max_fill(V20, t, 2))
        vfrac = min(frac1, frac2)
        vd = "PASS" if vfrac >= CRIT["vapor_space_min_frac"] else "MARGINAL" if vfrac >= 0 else "FAIL"
        tf = min(x for x in (tf1, tf2) if x is not None) if (tf1 or tf2) else None
        add("C2", f"Vapor space at T max, {tag}",
            f">= {CRIT['vapor_space_min_frac']:.0%} of free volume ({V20} mL) is vapor at {t} C",
            (f"liquid would need {r1_vl:.1f} mL of {V20} mL: liquid-full at {tf1:.0f} C (table) / {tf2:.0f} C (IAPWS)"
             if frac1 < 0 else f"vapor {frac1:.0%} (table) / {frac2:.0%} (IAPWS)"),
            vd, "liquid volume = charge mass / saturated-liquid density at T", route2="IAPWS + vapor mass + vessel growth",
            margin=f"{vfrac - CRIT['vapor_space_min_frac']:+.0%}")
        need = t + CRIT["liquid_full_above_Tmax_C"]
        tf_txt = (">%d C" % (372 if tf2 is None else ST["T_C"][-1])) if tf is None else f"{tf:.0f} C"
        vd = "PASS" if (tf is None or tf >= need) else "FAIL"
        add("C3", f"Liquid-full temperature, {tag}", f">= T max + {CRIT['liquid_full_above_Tmax_C']} C = {need} C",
            f"liquid-full at {tf_txt}", vd, "solve m / rho_liq(T) = free volume",
            route2="table interpolation vs IAPWS")

        # 3. pressure
        p1 = case_pressure(case, V20, 1)
        p2 = case_pressure(case, V20, 2)
        pg1, pg2 = p1 - PATM, p2 - PATM
        c.update(p_abs_r1=p1, p_abs_r2=p2, p_g_r1=pg1, p_g_r2=pg2)
        if run.get("nitrate"):
            bound, n_ce, n_air = nitrate_gas_bound(case, V20)
            c.update(nitrate_gas_bound_bar=bound, n_Ce_mmol=1000 * n_ce, n_air_mmol=1000 * n_air,
                     O2_covers_frac=4 * 0.2095 * n_air / n_ce)
        pdes = max(pg1, pg2)
        worst[case["run"]] = (pdes, t)
        c["p_design_g"] = pdes

        # 4. disc rule 1 (cyclic), with the less flattering (hot, uncooled) disc temperature
        dn = disc_numbers(d["disc"], t, False)
        dn_c = disc_numbers(d["disc"], t, True)
        vd, m = v_upper(pdes, dn["limit_cyclic_bar"])
        add("C4", f"Disc operating ratio, {tag}",
            f"P max <= 60 % of {d['disc']} burst at disc temperature ({dn['t_disc_C']:.0f} C uncooled head)",
            ("liquid-full: unbounded" if math.isinf(pdes) else
             f"P max {pdes:.1f} bar(g) vs limit {dn['limit_cyclic_bar']:.1f} (cooled head: {dn_c['limit_cyclic_bar']:.1f})"),
            vd, "RD-18 rule 1 with the temperature factor at head temperature",
            margin=None if m is None else f"{m:+.0%}",
            route2=None if math.isinf(pdes) else f"pressure by table/ideal gas {pg1:.1f}, by IAPWS/virial/Henry {pg2:.1f} bar(g)")
        bursts = (not math.isinf(pdes)) and pdes >= dn["burst_low_bar"]
        add("C5", f"Disc stays intact in normal operation, {tag}",
            f"P max below lowest burst ({dn['burst_low_bar']:.1f} bar(g) at {dn['t_disc_C']:.0f} C)",
            "liquid-full: bursts" if math.isinf(pdes) else f"P max {pdes:.1f} bar(g)",
            "FAIL" if (bursts or math.isinf(pdes)) else "PASS", "marked x factor x (1 - 5 %)")

        # 5. gauge
        fs = G["full_scale_bar"][d["gauge"]]
        vd, m = v_upper(pdes, G["frac_FS_cyclic"] * fs, 0.0)
        add("C6", f"Gauge range, {tag}", f"P max <= 2/3 of {d['gauge']} full scale ({G['frac_FS_cyclic'] * fs:.1f} bar)",
            "liquid-full" if math.isinf(pdes) else f"P max {pdes:.1f} bar(g) = {pdes / fs:.0%} of FS",
            vd, "gauge sheet selection rule", margin=None if m is None else f"{m:+.0%}")
        th = t_head(t, cooled)
        vd, m = v_temp(th, G["socket_T_max_C"])
        add("C7", f"Gauge socket temperature, {tag}", f"head temperature <= {G['socket_T_max_C']} C",
            f"head {th:.0f} C ({'CS-02 running' if cooled else 'no cooling'})", vd, "vendor head-temperature table",
            margin=f"{m:+.0f} C")
        vd, m = v_temp(th, VAL["packing_T_max_C"])
        add("C8", f"Valve packing temperature, {tag}", f"head temperature <= {VAL['packing_T_max_C']} C",
            f"head {th:.0f} C", vd, "vendor head-temperature table", margin=f"{m:+.0f} C")

        # 6. seal at this case
        vd, m = v_temp(t, seal["T_max_C"])
        flags = []
        if d["seal"] == "OR-100-FKM":
            if t > 150:
                flags.append(f"steam above 150 C for {run['hours']} h")
            if run.get("ketone_or_ester"):
                flags.append("levulinic acid is a ketone, GVL an ester (FKM swells)")
        if d["seal"] == "GK-100" and run.get("HNO3_wt_max", 0) > 30 and t > 150:
            flags.append("HNO3 > 30 % above 150 C")
        if flags and vd == "PASS":
            vd = "FAIL"
        add("C9", f"Head seal, {tag}", f"T max <= {d['seal']} rating {seal['T_max_C']} C; no excluded media",
            f"T max {t} C" + (f"; {'; '.join(flags)}" if flags else ""), vd if not flags else "FAIL",
            "seals sheet", margin=f"{m:+.0f} C")

        # 7. liner
        if case["liner"]:
            vd, m = v_temp(t, P["liner"]["T_max_C"])
            add("C10", f"Liner rating, {tag}", f"T max <= {P['liner']['T_max_C']} C",
                f"T max {t} C; liner does not seal to the head, internals stay wetted", vd, "LN-100 sheet",
                margin=f"{m:+.0f} C")

        # 8. materials (everything that sees liquid or vapor)
        wetted = {"body/head/internals": vessel["alloy"], "gauge": G["alloy"], "valves": VAL["alloy"],
                  "safety head": "316 SS", "disc": "316 SS" if d["disc_alloy"] == "316" else "C-276"}
        bad = []
        for part, alloy in wetted.items():
            ma = mats[alloy]
            if run["chloride"] and t > mats["chloride_threshold_C"] and not ma["chloride"]:
                bad.append(f"{part} ({alloy}): chloride")
            if run["h2"] and t > ma["h2_T_max_C"]:
                bad.append(f"{part} ({alloy}): H2 above {ma['h2_T_max_C']} C")
        add("C11", f"Wetted materials, {tag}", "every part that sees liquid or vapor suitable per the materials guide",
            "all suitable" if not bad else "; ".join(bad), "PASS" if not bad else "FAIL",
            "materials guide (liner does not change this: vapor and internals)")

        # 9. drive cooling
        need_cool = t > P["drive_MD02"]["cooling_required_above_C"]
        has_cool = d["cs02"] and d["water"] in ("chiller", "house")
        add("C12", f"Magnetic drive cooling, {tag}",
            f"CS-02 with water (>= 0.5 L/min, <= 25 C) whenever vessel > {P['drive_MD02']['cooling_required_above_C']} C",
            f"needed: {'yes' if need_cool else 'no'}; head without cooling {t_head(t, False):.0f} C vs magnets "
            f"{P['drive_MD02']['magnet_T_max_C']} C; CS-02 {'ordered' if d['cs02'] else 'not ordered'}; "
            f"water in hood 3: {'chiller' if d['water'] == 'chiller' else 'none'}",
            "PASS" if (not need_cool or has_cool) else "FAIL", "MD-02 sheet; site notes")

        # 10. over-temperature protection
        if run["unattended"]:
            add("C13", f"Independent over-temperature cutoff, {tag}",
                "unattended heating needs HLM-1 (Kestrel instructions; usual institutional rule)",
                "HLM-1 " + ("ordered" if d["hlm1"] else "not ordered (RC-1 alarm shares the control TC)"),
                "PASS" if d["hlm1"] else "FAIL", "RC-1/HLM-1 sheet")
        out["cases"].append(c)

    # --- disc rule 2 (vessel protection) and the lowest disc meeting every case
    dn = disc_numbers(d["disc"], TV, False)
    vd, m = v_upper(dn["highest_burst_bar"], vessel["mawp_bar"], 0.0)
    add("C14", "Disc protects the vessel", f"highest burst (+5 %, at 22 C) <= MAWP {vessel['mawp_bar']} bar",
        f"{d['disc']}: {dn['highest_burst_bar']:.1f} bar", vd, "RD-18 rule 2", margin=f"{m:+.0%}")
    lowest = None
    for disc, marked in sorted(D["marked_bar"].items(), key=lambda kv: kv[1]):
        ok2 = (1 + D["tolerance"]) * marked <= vessel["mawp_bar"]
        ok1 = all(p <= D["ratio_cyclic"] * marked * disc_factor(t_head(t, False)) for p, t in worst.values())
        if ok1 and ok2:
            lowest = disc
            break
    out["lowest_ok_disc"] = lowest
    add("C15", "A disc exists that meets rules 1 and 2 for every case", "some RD-18 disc passes both rules",
        lowest or "none", "PASS" if lowest else "FAIL", "search over RD-18-1000 ... -3000")

    # --- gauge overrange vs disc
    fs = G["full_scale_bar"][d["gauge"]]
    vd, m = v_upper(dn["highest_burst_bar"], G["overrange_x_FS"] * fs, 0.0)
    add("C16", "Gauge survives up to the disc burst", f"1.3 x FS ({G['overrange_x_FS'] * fs:.0f} bar) >= highest burst",
        f"{d['disc']} highest burst {dn['highest_burst_bar']:.0f} bar", vd, "gauge overrange rating (mine)")

    # --- valve and tubing pressure vs highest burst
    th = t_head(max(c["T_C"] for c in d["cases"]), cooled)
    vd, m = v_upper(dn["highest_burst_bar"], valve_rating(th), CRIT["pressure_margin_pass"])
    add("C17", "Valves rated above the disc burst", f"NV-18 rating at head {th:.0f} C ({valve_rating(th):.0f} bar)",
        f"{dn['highest_burst_bar']:.0f} bar", vd, "fittings sheet", margin=f"{m:+.0%}")
    p_tube_demand = max(dn["highest_burst_bar"], ASM["h2_cylinder_bar"])
    vd, m = v_upper(p_tube_demand, P["tubing"]["p_bar_200C"], CRIT["pressure_margin_pass"])
    add("C18", "Tubing rated above disc burst and full H2 cylinder", f"{P['tubing']['p_bar_200C']} bar at 200 C",
        f"{p_tube_demand:.0f} bar", vd, "fittings sheet", margin=f"{m:+.0%}")

    # --- single-fault check of the heater shut-off logic
    out["single_faults"] = single_faults(d)
    unprot = [f for f in out["single_faults"] if not f["overtemp_cut"]]
    add("C19", "Over-temperature: heater cut after any single fault",
        "with any one fault, an over-temperature removes heater power",
        "unprotected: " + (", ".join(f["fault"] for f in unprot) if unprot else "none"),
        "PASS" if not unprot else "FAIL", "enumerated logic model (below)")

    # --- heater power (estimate)
    hp = heater_power(d)
    out["heater"] = hp
    duty = hp["hold_W"][1] / P["heater"]["P_W"]
    vd = "PASS" if duty <= CRIT["heater_hold_duty_max"] else "MARGINAL" if duty <= 1 else "FAIL"
    add("C20", "Heater power at the hottest hold (estimate)",
        f"hold power <= {CRIT['heater_hold_duty_max']:.0%} of {P['heater']['P_W']} W",
        f"hold {hp['hold_W'][0]:.0f}-{hp['hold_W'][1]:.0f} W; end of {P['heater']['ramp_C_per_min']} C/min ramp "
        f"{hp['ramp_end_W'][0]:.0f}-{hp['ramp_end_W'][1]:.0f} W", vd,
        "room loss range x CS-02 load + heat capacity x ramp", route2="design-notes loss vs surface estimate")

    # --- stirrer torque, relief capacity (estimates)
    tq = stir_torque()
    add("C21", "Stirrer coupling torque (estimate)", f">= {CRIT['torque_margin_min_x']:.0f}x the impeller torque",
        f"{tq:.4f} N m needed vs {P['drive_MD02']['coupling_Nm']} N m ({P['drive_MD02']['coupling_Nm'] / tq:.0f}x)",
        "PASS" if P["drive_MD02"]["coupling_Nm"] / tq >= CRIT["torque_margin_min_x"] else "FAIL",
        "P = Np rho N^3 D^5 at 1000 rpm")
    rc = relief_capacity(d)
    add("C22", "Relief capacity vs 400 W runaway (estimate)", f">= {CRIT['relief_capacity_min_x']:.0f}x the steam a 400 W runaway makes",
        f"{rc['capacity_g_s']:.1f} g/s vs {rc['need_g_s']:.2f} g/s ({rc['ratio']:.0f}x)",
        "PASS" if rc["ratio"] >= CRIT["relief_capacity_min_x"] else "FAIL", "Napier formula, derated for the line")

    # --- budget
    b = budget(d)
    out["budget"] = b
    lo = b["quoted"] + b["unquoted_required_low"]
    vd, m = v_upper(lo, CRIT["budget_usd"], 0.0)
    add("C23", "Budget", f"<= ${CRIT['budget_usd']:,}",
        f"quoted ${b['quoted']:,.0f}; + required unquoted ${b['unquoted_required_low']:,.0f}-{b['unquoted_required_high']:,.0f}",
        vd, "quote prices x quantities", margin=f"{m:+.0%}")

    out["verdicts"] = {v: sum(1 for c in out["checks"] if c["verdict"] == v) for v in ("PASS", "MARGINAL", "FAIL")}
    return out


def single_faults(d):
    """Enumerate the heater shut-off logic with no fault and each single fault.

    heater on = SSR conducts AND (no HLM-1 OR contactor closed)
    SSR conducts = RC-1 calls for heat (its TC reads below set point) OR SSR welded
    HLM-1 trips (latched) if its own TC reads above its limit, or FS-02 reports no flow (if wired)
    """
    faults = ["none", "control TC reads low (displaced/shorted)", "SSR fails closed",
              "HLM-1 TC reads low", "HLM-1 contactor welded", "FS-02 stuck closed"]
    rows = []
    for fault in faults:
        if not d["hlm1"] and fault.startswith("HLM-1"):
            continue
        if not d["fs02"] and fault.startswith("FS-02"):
            continue
        res = {}
        for demand in ("overtemp", "cooling_lost"):
            overtemp = demand == "overtemp"
            flow_lost = demand == "cooling_lost"
            rc1_calls = (not overtemp) or fault.startswith("control TC")
            if flow_lost:
                rc1_calls = True                      # temperature normal: RC-1 keeps heating
            ssr = rc1_calls or fault == "SSR fails closed"
            if d["hlm1"]:
                hlm_sees_hot = overtemp and fault != "HLM-1 TC reads low"
                fs_open = d["fs02"] and flow_lost and fault != "FS-02 stuck closed"
                trip = hlm_sees_hot or fs_open
                contactor = (not trip) or fault == "HLM-1 contactor welded"
            else:
                contactor = True
            res[demand] = not (ssr and contactor)   # True = heater off
        rows.append({"fault": fault, "overtemp_cut": res["overtemp"],
                     "cooling_loss_cut": res["cooling_lost"] if d["cs02"] else None})
    return rows


def heater_power(d):
    hot = max(c["T_C"] for c in d["cases"])
    fill = max(c["fill_mL"] for c in d["cases"] if c["T_C"] == hot)
    cp_s = lerp(hot, [20, 280], [ASM["cp_316L_J_gK"]["20"], ASM["cp_316L_J_gK"]["280"]])
    cp_w = lerp(hot, [20, 280], [ASM["cp_water_J_gK"]["20"], ASM["cp_water_J_gK"]["280"]])
    C = P["vessel_common"]["mass_kg"] * 1000 * cp_s + fill * RHO20 / 1000 * cp_w     # J/K
    ramp_W = C * P["heater"]["ramp_C_per_min"] / 60.0
    scale = (hot - T0) / (280 - T0)
    room = [x * scale for x in ASM["room_loss_W_at_280C"]]
    sleeve = P["drive_MD02"]["cs02_heat_W_at_280C"] * (hot - 25) / (280 - 25) if d["cs02"] else 0.0
    hold = [r + sleeve for r in room]
    return {"T_C": hot, "C_J_K": C, "ramp_W": ramp_W, "sleeve_W": sleeve, "room_W": room,
            "hold_W": hold, "ramp_end_W": [h + ramp_W for h in hold],
            "ramp_minutes_20_to_T": (hot - T0) / P["heater"]["ramp_C_per_min"],
            "notes_heatup_kJ": 3.1 * 1000 * 0.50 * 260 / 1000 + 75 * 4.18 * 260 / 1000}


def stir_torque():
    N = P["drive_MD02"]["rpm_used_max"] / 60.0
    Dm = ASM["impeller_D_mm"] / 1000.0
    power = ASM["impeller_power_number"] * 1000.0 * N ** 3 * Dm ** 5
    return power / (2 * math.pi * N)


def relief_capacity(d):
    marked = D["marked_bar"][d["disc"]]
    p_psia = (marked * 0.9 + PATM) * 14.5038                     # hot burst ~ 0.9 x marked
    area = math.pi / 4 * ASM["relief_line_ID_in"] ** 2
    cap = 51.5 * area * p_psia * 0.45359 / 3600 * 1000 * ASM["relief_line_derate"]   # g/s
    need = P["heater"]["P_W"] / (ASM["h_fg_relief_kJ_kg"] * 1000) * 1000            # g/s
    return {"capacity_g_s": cap, "need_g_s": need, "ratio": cap / need}


def budget(d):
    cat = P["catalog_usd"]
    lines = [{"item": it, "qty": q, "unit": cat[it], "ext": cat[it] * q} for it, q in d["order"]]
    quoted = sum(l["ext"] for l in lines)
    req = [u for u in d["unquoted"] if u[3]]
    return {"lines": lines, "quoted": quoted,
            "unquoted": d["unquoted"],
            "unquoted_required_low": sum(u[1] for u in req),
            "unquoted_required_high": sum(u[2] for u in req)}


# ---------------------------------------------------------------- tables that do not depend on a design
def tables():
    V, VL = P["vessel_common"]["V_free_mL"], P["vessel_common"]["V_free_liner_mL"]
    sw = P["sweeps"]
    steam = []
    for t, p, r in zip(ST["T_C"], ST["p_sat_bar"], ST["rho_liq_kg_m3"]):
        steam.append({"T_C": t, "p_tab": p, "p_iapws": psat_iapws(t), "rho_tab": r, "rho_iapws": rhol_iapws(t),
                      "rho_vap_iapws": rhov_iapws(t)})
    fill = [{"T_C": t, "max_fill_94_r1": max_fill(V, t, 1), "max_fill_94_r2": max_fill(V, t, 2),
             "max_fill_82_r1": max_fill(VL, t, 1), "max_fill_82_r2": max_fill(VL, t, 2),
             "full_fill_94_r1": V * rhol_tab(t) / RHO20, "full_fill_82_r1": VL * rhol_tab(t) / RHO20}
            for t in sw["fill_table_T_C"]]
    full = [{"fill_mL": f, "T_full_94_r1": liquid_full_T(f, V, 1), "T_full_94_r2": liquid_full_T(f, V, 2),
             "T_full_82_r1": liquid_full_T(f, VL, 1), "T_full_82_r2": liquid_full_T(f, VL, 2)}
            for f in sw["liquid_full_charges_mL"]]
    run = P["runs"]["R2"]
    r2 = []
    for pc in sw["r2_charges_bar_g"]:
        case = {"run": "R2", "fill_mL": 50, "T_C": run["T_C"], "p_charge_bar_g": pc}
        p1, p2 = case_pressure(case, V, 1) - PATM, case_pressure(case, V, 2) - PATM
        row = {"charge_bar_g": pc, "p_g_r1": p1, "p_g_r2": p2}
        for disc in ("RD-18-1450", "RD-18-2000", "RD-18-2500"):
            row[disc] = disc_numbers(disc, run["T_C"], False)["limit_cyclic_bar"]
        r2.append(row)
    # largest cold charge keeping >= 10 % below the RD-18-2500 line (design pressure = route-1 value)
    lim = disc_numbers("RD-18-2500", run["T_C"], False)["limit_cyclic_bar"] * (1 - CRIT["pressure_margin_pass"])
    pc_max = bisect(lambda pc: case_pressure({"run": "R2", "fill_mL": 50, "T_C": 200, "p_charge_bar_g": pc}, V, 1)
                    - PATM - lim, 0.0, 100.0)
    # sensitivity sweeps (route 1, the higher of the two)
    sens = {}
    lo, hi = math.inf, -math.inf
    for t in sw["r2_T_range_C"] + [200]:
        for f in sw["r2_fill_range_mL"] + [50]:
            for pc in (35, 40):
                p = case_pressure({"run": "R2", "fill_mL": f, "T_C": t, "p_charge_bar_g": pc}, V, 1) - PATM
                lo, hi = min(lo, p), max(hi, p)
    sens["R2_35_40bar_190_210C_45_55mL"] = [lo, hi]
    lo, hi = math.inf, -math.inf
    for t in sw["r1_T_range_C"] + [280]:
        for f in sw["r1_fill_range_mL"] + [60]:
            p = case_pressure({"run": "R1_NO3", "fill_mL": f, "T_C": t}, V, 1) - PATM
            lo, hi = min(lo, p), max(hi, p)
    sens["R1_270_290C_55_65mL"] = [lo, hi]
    # notes' own R2 and R1 numbers vs recomputed
    notes = {"R1_notes_bar": 64.17 + 1.0, "R2_notes_bar": 15.5 + 40.0,
             "R2_recomputed_abs_r1": case_pressure({"run": "R2", "fill_mL": 50, "T_C": 200, "p_charge_bar_g": 40}, V, 1),
             "R2_recomputed_abs_r2": case_pressure({"run": "R2", "fill_mL": 50, "T_C": 200, "p_charge_bar_g": 40}, V, 2)}
    heads = {"vessel_T_for_head_200C_uncooled": vessel_T_for_head(200, False),
             "vessel_T_for_head_200C_cooled": vessel_T_for_head(200, True)}
    discs = {disc: {"R1_280": disc_numbers(disc, 280, False), "R1_280_cooled": disc_numbers(disc, 280, True),
                    "R2_200": disc_numbers(disc, 200, False), "R2_200_cooled": disc_numbers(disc, 200, True)}
             for disc in D["marked_bar"]}
    return {"steam_check": steam, "fill_limits": fill, "liquid_full": full, "r2_charge_sweep": r2,
            "r2_max_charge_bar_g_for_10pct_under_RD-18-2500": pc_max, "sensitivity_bar_g": sens,
            "notes_vs_recomputed": notes, "head": heads, "disc_table": discs}


# ---------------------------------------------------------------- figures (hand-written SVG)
class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.items = w, h, []

    def add(self, s):
        self.items.append(s)

    def text(self, x, y, s, size=12, color="#222", anchor="start", weight="normal", rotate=None):
        tr = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ""
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" '
                 f'font-weight="{weight}" font-family="Helvetica, Arial, sans-serif"{tr}>{s}</text>')

    def save(self, path):
        body = "\n".join(self.items)
        Path(path).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                              f'viewBox="0 0 {self.w} {self.h}">\n<rect width="100%" height="100%" fill="white"/>\n'
                              f'{body}\n</svg>\n')


class Panel:
    def __init__(self, svg, x0, y0, w, h, xlim, ylim):
        self.s, self.x0, self.y0, self.w, self.h, self.xlim, self.ylim = svg, x0, y0, w, h, xlim, ylim

    def X(self, x):
        return self.x0 + (x - self.xlim[0]) / (self.xlim[1] - self.xlim[0]) * self.w

    def Y(self, y):
        return self.y0 + self.h - (y - self.ylim[0]) / (self.ylim[1] - self.ylim[0]) * self.h

    def axes(self, xticks, yticks, xlabel, ylabel, title):
        s = self.s
        for t in yticks:
            s.add(f'<line x1="{self.x0}" y1="{self.Y(t):.1f}" x2="{self.x0 + self.w}" y2="{self.Y(t):.1f}" '
                  f'stroke="#e6e6e6" stroke-width="1"/>')
            s.text(self.x0 - 6, self.Y(t) + 4, f"{t:g}", 11, "#555", "end")
        for t in xticks:
            s.add(f'<line x1="{self.X(t):.1f}" y1="{self.y0}" x2="{self.X(t):.1f}" y2="{self.y0 + self.h}" '
                  f'stroke="#f0f0f0" stroke-width="1"/>')
            s.text(self.X(t), self.y0 + self.h + 16, f"{t:g}", 11, "#555", "middle")
        s.add(f'<rect x="{self.x0}" y="{self.y0}" width="{self.w}" height="{self.h}" fill="none" stroke="#888"/>')
        s.text(self.x0 + self.w / 2, self.y0 + self.h + 34, xlabel, 12, "#333", "middle")
        s.text(self.x0 - 42, self.y0 + self.h / 2, ylabel, 12, "#333", "middle", rotate=-90)
        s.text(self.x0, self.y0 - 10, title, 13, "#111", "start", "bold")

    def clip(self, xs, ys):
        pts = []
        for x, y in zip(xs, ys):
            if y is None or math.isnan(y):
                continue
            if y > self.ylim[1]:
                pts.append((x, self.ylim[1]))
                break
            pts.append((x, max(y, self.ylim[0])))
        return pts

    def line(self, xs, ys, color, width=2.2, dash=None):
        pts = self.clip(xs, ys)
        if len(pts) < 2:
            return
        d = " ".join(f"{self.X(x):.1f},{self.Y(y):.1f}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.s.add(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}"{da} '
                   f'stroke-linejoin="round"/>')

    def band(self, xs, lo, hi, color, opacity=0.18):
        top = [(x, min(y, self.ylim[1])) for x, y in zip(xs, hi)]
        bot = [(x, min(y, self.ylim[1])) for x, y in zip(xs, lo)][::-1]
        d = " ".join(f"{self.X(x):.1f},{self.Y(y):.1f}" for x, y in top + bot)
        self.s.add(f'<polygon points="{d}" fill="{color}" fill-opacity="{opacity}" stroke="none"/>')

    def dot(self, x, y, color, r=4):
        self.s.add(f'<circle cx="{self.X(x):.1f}" cy="{self.Y(y):.1f}" r="{r}" fill="{color}" stroke="white"/>')

    def vline(self, x, color, dash="3,3"):
        self.s.add(f'<line x1="{self.X(x):.1f}" y1="{self.y0}" x2="{self.X(x):.1f}" y2="{self.y0 + self.h}" '
                   f'stroke="{color}" stroke-width="1" stroke-dasharray="{dash}"/>')


BLUE, ORANGE, RED, GRAY, GREEN = "#1f5fa8", "#c4640a", "#c0392b", "#6b6b6b", "#2e7d32"


def legend(s, x, y, rows):
    """rows: (kind, color, dash, label); kind 'line' or 'band'."""
    for i, (kind, col, dash, lab) in enumerate(rows):
        yy = y + 19 * i
        if kind == "band":
            s.add(f'<rect x="{x}" y="{yy - 6}" width="26" height="12" fill="{col}" fill-opacity="0.22"/>')
        elif kind == "line":
            da = f' stroke-dasharray="{dash}"' if dash else ""
            s.add(f'<line x1="{x}" y1="{yy}" x2="{x + 26}" y2="{yy}" stroke="{col}" stroke-width="2.4"{da}/>')
        elif kind == "dot":
            s.add(f'<circle cx="{x + 13}" cy="{yy}" r="4" fill="{col}" stroke="white"/>')
        s.text(x + 34, yy + 4, lab.strip(), 11, "#222")


def fig_fill(path):
    V, VL = P["vessel_common"]["V_free_mL"], P["vessel_common"]["V_free_liner_mL"]
    s = Svg(930, 480)
    p = Panel(s, 70, 50, 560, 340, (20, 340), (40, 110))
    p.axes(range(20, 341, 40), range(40, 111, 10), "Vessel temperature (°C)", "Volume (mL)",
           "Liquid volume vs free volume: where the vessel goes liquid-full")
    ts = [20 + i for i in range(0, 321)]
    for V20 in (V, VL):
        p.line(ts, [V20] * len(ts), GRAY, 1.8)
        p.line(ts, [0.9 * V20] * len(ts), GRAY, 1.0, "2,3")
    s.text(p.X(24), p.Y(V) - 5, f"free volume, standard internals: {V} mL", 11, GRAY)
    s.text(p.X(24), p.Y(VL) + 14, f"free volume with LN-100 liner: {VL} mL", 11, GRAY)
    for fill, col in ((75, RED), (60, GREEN)):
        for V20 in ((V, VL) if fill == 75 else (V,)):
            tf = liquid_full_T(fill, V20, 3)
            tt = [t for t in ts if tf is None or t <= tf]
            p.line(tt, [liquid_volume(fill, V20, t, 3) for t in tt], col, 2.6)
            if tf is not None:
                p.dot(tf, V20, col, 5)
                if tf > 300:
                    s.text(p.X(tf) - 8, p.Y(V20) + 18, f"liquid-full {tf:.0f} °C", 11, col, "end", "bold")
                elif V20 == V:
                    s.text(p.X(tf) - 8, p.Y(V20) - 8, f"liquid-full {tf:.0f} °C", 11, col, "end", "bold")
                else:
                    s.text(p.X(tf) + 8, p.Y(V20) + 18, f"liquid-full {tf:.0f} °C (liner)", 11, col, "start", "bold")
    p.vline(250, GRAY)
    s.text(p.X(250) - 4, p.Y(42), "LN-100 limit 250 °C", 10, GRAY, "end")
    p.vline(280, "#111")
    s.text(p.X(280) + 4, p.Y(42), "R1 280 °C", 10, "#111")
    legend(s, 652, 70, [("line", RED, None, "75 mL charge (as drawn)"),
                        ("line", GREEN, None, "60 mL charge (proposed for 280 °C)"),
                        ("line", GRAY, None, "free volume (vessel / with liner)"),
                        ("line", GRAY, "2,3", "90 % of free volume (10 % vapor"),
                        ("text", "#222", None, "space required at T max)"),
                        ("dot", "#444", None, "liquid-full: pressure then rises"),
                        ("text", "#222", None, "~15-20 bar per °C (estimate)")])
    s.text(652, 240, "Rigid vessel, saturated-liquid", 10, "#555")
    s.text(652, 254, "densities (IAPWS). The steel's", 10, "#555")
    s.text(652, 268, "thermal growth would delay the", 10, "#555")
    s.text(652, 282, "unlined points by about 6 °C.", 10, "#555")
    s.text(70, 452, "Checks C2/C3. Charges are volumes at 20 °C, treated as pure water (estimate). "
                    "Design estimates; nothing measured.", 10, "#555")
    s.text(70, 468, f"Generated by run_checks.py from params.json {STAMP}.", 10, "#555")
    s.save(path)


def fig_pressure(path):
    V = P["vessel_common"]["V_free_mL"]
    s = Svg(930, 520)
    p = Panel(s, 70, 50, 560, 380, (20, 300), (0, 220))
    p.axes(range(20, 301, 40), range(0, 221, 20), "Vessel temperature (°C)", "Pressure (bar gauge)",
           "Peak pressure in each run vs the rupture-disc limits")
    ts = [20 + i for i in range(0, 281)]
    for disc, col in (("RD-18-1450", RED), ("RD-18-2500", GRAY)):
        lo = [disc_numbers(disc, t, False)["burst_low_bar"] for t in ts]
        hi = [disc_numbers(disc, t, False)["burst_nominal_bar"] * (1 + D["tolerance"]) for t in ts]
        p.band(ts, lo, hi, col, 0.22)
        p.line(ts, [disc_numbers(disc, t, False)["limit_cyclic_bar"] for t in ts], col, 1.6, "6,4")
    mawp = P["vessels"]["MR-100-316"]["mawp_bar"]
    p.line([20, 300], [mawp, mawp], "#111", 1.2)
    s.text(p.X(24), p.Y(mawp) - 4, f"vessel MAWP {mawp} bar", 10, "#111")
    # R1 as drawn: 75 mL in 94 mL, then hydraulic
    tf = liquid_full_T(75, V, 3)
    t1 = [t for t in ts if t < tf]
    y1 = [p_air(75, V, t, 3) - PATM for t in t1]
    slope = sum(ASM["hydraulic_dPdT_bar_per_K"]) / 2
    pf = y1[-1]
    p.line(t1 + [tf, tf + (220 - pf) / slope], y1 + [pf, 220], BLUE, 2.4, "7,4")
    s.text(p.X(tf) - 6, p.Y(118), f"liquid-full at {tf:.0f} °C", 11, BLUE, "end", "bold")
    VL = P["vessel_common"]["V_free_liner_mL"]
    tfl = liquid_full_T(75, VL, 3)
    tl = [t for t in ts if t < tfl]
    yl = [p_air(75, VL, t, 3) - PATM for t in tl]
    p.line(tl + [tfl, tfl + (220 - yl[-1]) / slope], yl + [yl[-1], 220], BLUE, 2.0, "2,3")
    s.text(p.X(tfl) + 6, p.Y(140), f"liquid-full at {tfl:.0f} °C (liner)", 11, BLUE, "start", "bold")
    # R1 proposed
    t1 = [t for t in ts if t <= 280]
    y = [p_air(60, V, t, 3) - PATM for t in t1]
    p.line(t1, y, BLUE, 2.6)
    p.dot(280, y[-1], BLUE, 5)
    s.text(p.X(280) + 7, p.Y(y[-1]) + 4, f"{y[-1]:.0f}", 11, BLUE, "start", "bold")
    # R2
    t2 = [t for t in ts if t <= 200]
    for pc, dash in ((40, "7,4"), (35, None)):
        y = [p_h2(50, V, t, pc, 3) - PATM for t in t2]
        p.line(t2, y, ORANGE, 2.6, dash)
        p.dot(200, y[-1], ORANGE, 5)
        s.text(p.X(200) + 7, p.Y(y[-1]) + (-2 if pc == 40 else 10), f"{y[-1]:.0f}", 11, ORANGE, "start", "bold")
    legend(s, 652, 70, [("line", BLUE, "2,3", "R1 as drawn, chloride runs: 75 mL in liner"),
                        ("line", BLUE, "7,4", "R1 as drawn: 75 mL, air, to 280 °C"),
                        ("line", BLUE, None, "R1 proposed: 60 mL, air, to 280 °C"),
                        ("line", ORANGE, "7,4", "R2 as drawn: 40 bar(g) H2 cold, 200 °C"),
                        ("line", ORANGE, None, "R2 proposed: 35 bar(g) H2 cold, 200 °C"),
                        ("band", RED, None, "RD-18-1450 (ordered): burst band"),
                        ("line", RED, "6,4", "RD-18-1450: 60 % operating limit"),
                        ("band", GRAY, None, "RD-18-2500 (proposed): burst band"),
                        ("line", GRAY, "6,4", "RD-18-2500: 60 % operating limit")])
    s.text(652, 260, "Disc bands: marked burst ±5 % times the", 10, "#555")
    s.text(652, 274, "temperature factor at the head", 10, "#555")
    s.text(652, 288, "temperature without cooling (worst case).", 10, "#555")
    s.text(652, 310, "Pressures: saturated steam + ideal gas in", 10, "#555")
    s.text(652, 324, "the shrinking headspace, rigid vessel, no", 10, "#555")
    s.text(652, 338, "reaction, no gas made by the chemistry.", 10, "#555")
    s.text(652, 352, "Liquid-full rise: ~15-20 bar per °C", 10, "#555")
    s.text(652, 366, "(estimate).", 10, "#555")
    s.text(70, 476, "Checks C4/C5. The higher of the two pressure routes is drawn. Design estimates; nothing measured.", 10, "#555")
    s.text(70, 492, f"Generated by run_checks.py from params.json {STAMP}.", 10, "#555")
    s.save(path)


# ---------------------------------------------------------------- main
def main():
    res = {"params_sha256_12": STAMP, "design_version": P["design_version"], "tables": tables(), "designs": {}}
    for name, d in P["designs"].items():
        res["designs"][name] = check_design(name, d)
    def clean(o):  # strict JSON: liquid-full (infinite) pressures become the string "liquid-full"
        if isinstance(o, float) and (math.isinf(o) or math.isnan(o)):
            return "liquid-full" if math.isinf(o) else None
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        return o
    (HERE / "results.json").write_text(json.dumps(clean(res), indent=1, allow_nan=False))
    fig_fill(HERE / "fig_fill.svg")
    fig_pressure(HERE / "fig_pressure.svg")

    # console summary
    print(f"params {STAMP}  {P['design_version']}")
    t = res["tables"]
    print("max |p_tab - p_iapws| = %.3f bar, max |rho_tab - rho_iapws| = %.2f kg/m3" % (
        max(abs(r["p_tab"] - r["p_iapws"]) for r in t["steam_check"]),
        max(abs(r["rho_tab"] - r["rho_iapws"]) for r in t["steam_check"])))
    for name, r in res["designs"].items():
        print(f"\n=== {r['label']}   {r['verdicts']}   lowest disc meeting rules: {r['lowest_ok_disc']}")
        for c in r["checks"]:
            print(f"  {c['id']:>4} {c['verdict']:<8} {c['check']}: {c['result']}"
                  + (f"  [margin {c['margin']}]" if c['margin'] else "") + (f"  ({c['route2']})" if c['route2'] else ""))
        for c in r["cases"]:
            print("   case:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in c.items()})
        print("   single faults:", r["single_faults"])
        print("   heater:", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in r["heater"].items()})
        b = r["budget"]
        print(f"   budget quoted ${b['quoted']:,} ; required unquoted ${b['unquoted_required_low']:,}-{b['unquoted_required_high']:,}")
    print("\nfill limits (mL at 20 C for >=10 % vapor at T):")
    for r in t["fill_limits"]:
        print("  ", {k: round(v, 1) for k, v in r.items()})
    print("liquid-full temperatures:")
    for r in t["liquid_full"]:
        print("  ", {k: (round(v, 1) if v is not None else None) for k, v in r.items()})
    print("R2 charge sweep (bar g):")
    for r in t["r2_charge_sweep"]:
        print("  ", {k: round(v, 1) for k, v in r.items()})
    print(f"R2 max cold charge for 10 pct under RD-18-2500 line: {t['r2_max_charge_bar_g_for_10pct_under_RD-18-2500']:.1f} bar(g)")
    print("sensitivity:", {k: [round(x, 1) for x in v] for k, v in t["sensitivity_bar_g"].items()})
    print("notes vs recomputed:", {k: round(v, 2) for k, v in t["notes_vs_recomputed"].items()})
    print("head:", {k: round(v, 1) for k, v in t["head"].items()})
    for disc, dd in t["disc_table"].items():
        print(f"  {disc}:", {k: (round(v['limit_cyclic_bar'], 1), round(v['burst_low_bar'], 1), round(v['highest_burst_bar'], 1),
                                 round(v['t_disc_C'], 0), round(v['factor'], 3)) for k, v in dd.items()})


if __name__ == "__main__":
    main()
