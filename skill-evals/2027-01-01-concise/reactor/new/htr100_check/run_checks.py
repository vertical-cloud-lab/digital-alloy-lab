#!/usr/bin/env python3
"""Run every HTR-100 design check from params.yaml; write results.json and results.md.

Usage:  python3 run_checks.py      (pure Python 3 + PyYAML, runs in about a second)

Every input comes from params.yaml. Every verdict is computed from a result and a criterion kept there.
Each configuration in params.yaml (the draft and the candidate fixes) gets the same checks.
Water is the proxy for the salt and acid solutions (their expansion and vapor pressure are close to water's).
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib

import yaml

HERE = pathlib.Path(__file__).resolve().parent
RAW = (HERE / "params.yaml").read_bytes()
P = yaml.safe_load(RAW)
STAMP = hashlib.sha256(RAW).hexdigest()[:12]


def _no_numeric_strings(node, path="params"):
    """PyYAML reads 1.5e3 (no exponent sign) as text; refuse to run on a number stored as a string."""
    import re
    if isinstance(node, dict):
        for k, v in node.items():
            _no_numeric_strings(v, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _no_numeric_strings(v, f"{path}[{i}]")
    elif isinstance(node, str) and re.fullmatch(r"[-+]?\d*\.?\d+([eE][-+]?\d+)?", node.strip()):
        raise SystemExit(f"{path} = {node!r} was read as text, not a number; write the exponent with a sign (e+3)")


_no_numeric_strings(P)

K0 = 273.15
RGAS = 8.314462618
PATM = P["ambient"]["P_atm_bar"]
TCH = P["ambient"]["T_charge_C"]
CRIT = P["criteria"]
W = P["water"]
ST = W["steam_table"]
IA = W["iapws_sat"]
VES = P["vessel"]
DISC = P["discs"]
GAU = P["gauges"]
PRICE = P["prices_usd"]


# --------------------------------------------------------------------------------------------- helpers
def interp(x, xs, ys, extrapolate=True):
    """Piecewise-linear interpolation; linear extrapolation from the end segments if allowed, else clamp."""
    if x <= xs[0]:
        if not extrapolate:
            return ys[0]
        i = 0
    elif x >= xs[-1]:
        if not extrapolate:
            return ys[-1]
        i = len(xs) - 2
    else:
        i = max(j for j in range(len(xs) - 1) if xs[j] <= x)
    x0, x1, y0, y1 = xs[i], xs[i + 1], ys[i], ys[i + 1]
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


def bisect(f, lo, hi, n=100):
    """Root of f on [lo, hi]; f(lo) and f(hi) must differ in sign."""
    flo = f(lo)
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if (fm < 0) == (flo < 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return 0.5 * (lo + hi)


def r(x, nd=1):
    if x is None:
        return None
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    return round(x, nd)


# ------------------------------------------------------------------------------- water, three routes
def psat_A(T_C):
    """Route A: design notes' steam table, ln P interpolated in 1/T (valid 20-300 °C)."""
    if not ST["T_C"][0] <= T_C <= ST["T_C"][-1]:
        raise ValueError(f"route A covers {ST['T_C'][0]}-{ST['T_C'][-1]} °C, asked {T_C}")
    xs = [1.0 / (t + K0) for t in ST["T_C"][::-1]]
    ys = [math.log(p) for p in ST["Psat_bar"][::-1]]
    return math.exp(interp(1.0 / (T_C + K0), xs, ys))


def rho_l_A(T_C):
    if not ST["T_C"][0] <= T_C <= ST["T_C"][-1]:
        raise ValueError(f"route A covers {ST['T_C'][0]}-{ST['T_C'][-1]} °C, asked {T_C}")
    return interp(T_C, ST["T_C"], ST["rho_l"])


def _th(T_C):
    return 1.0 - (T_C + K0) / IA["Tc_K"]


def psat_B(T_C):
    """Route B: IAPWS 1992 saturation pressure (Wagner-Pruss), bar."""
    t, a = _th(T_C), IA["a"]
    s = a[0] * t + a[1] * t**1.5 + a[2] * t**3 + a[3] * t**3.5 + a[4] * t**4 + a[5] * t**7.5
    return IA["pc_MPa"] * 10.0 * math.exp(IA["Tc_K"] / (T_C + K0) * s)


def rho_l_B(T_C):
    t, b = _th(T_C), IA["b"]
    return IA["rhoc"] * (1 + b[0] * t ** (1 / 3) + b[1] * t ** (2 / 3) + b[2] * t ** (5 / 3)
                         + b[3] * t ** (16 / 3) + b[4] * t ** (43 / 3) + b[5] * t ** (110 / 3))


def rho_v_B(T_C):
    t, c = _th(T_C), IA["c"]
    return IA["rhoc"] * math.exp(c[0] * t ** (2 / 6) + c[1] * t ** (4 / 6) + c[2] * t ** (8 / 6)
                                 + c[3] * t ** (18 / 6) + c[4] * t ** (37 / 6) + c[5] * t ** (71 / 6))


def psat_C_MPa(T_K):
    """Route C: IAPWS-IF97 region 4 saturation pressure, MPa."""
    n = W["if97_n"]
    th = T_K + n[8] / (T_K - n[9])
    A = th * th + n[0] * th + n[1]
    B = n[2] * th * th + n[3] * th + n[4]
    C = n[5] * th * th + n[6] * th + n[7]
    return (2 * C / (-B + math.sqrt(B * B - 4 * A * C))) ** 4


def tsat_B(P_bar_abs):
    return bisect(lambda T: psat_B(T) - P_bar_abs, 1.0, 373.9)


def hfg_B(T_C):
    """Latent heat from Clapeyron on route B, J/kg."""
    d = 0.01
    dpdT = (psat_B(T_C + d) - psat_B(T_C - d)) * 1e5 / (2 * d)
    return (T_C + K0) * (1 / rho_v_B(T_C) - 1 / rho_l_B(T_C)) * dpdT


def water_property_selftest():
    out = {}
    v = W["if97_verification"]
    out["if97_vs_release_max_rel_err"] = max(abs(psat_C_MPa(T) / p - 1) for T, p in zip(v["T_K"], v["p_MPa"]))
    Ts = list(range(20, 371, 5))
    out["psat_B_vs_C_max_rel_err_20_370C"] = max(abs(psat_B(T) / (10 * psat_C_MPa(T + K0)) - 1) for T in Ts)
    rows = []
    for T, p, rho in zip(ST["T_C"], ST["Psat_bar"], ST["rho_l"]):
        rows.append({"T_C": T, "Psat_table": p, "Psat_B": r(psat_B(T), 3), "rho_table": rho, "rho_B": r(rho_l_B(T), 1),
                     "dP_pct": r(100 * (psat_B(T) / p - 1), 2), "drho_pct": r(100 * (rho_l_B(T) / rho - 1), 3)})
    out["table_vs_B"] = rows
    out["psat_table_vs_B_max_abs_pct_100_300C"] = max(abs(x["dP_pct"]) for x in rows if x["T_C"] >= 100)
    out["rho_table_vs_B_max_abs_pct"] = max(abs(x["drho_pct"]) for x in rows)
    rv = W["rho_v_reference"]
    out["rho_v_B_vs_reference_max_abs_pct"] = max(abs(100 * (rho_v_B(T) / x - 1)) for T, x in zip(rv["T_C"], rv["rho_v"]))
    out["hfg_B_100C_kJkg"] = r(hfg_B(100.0) / 1000, 0)
    return out


# ------------------------------------------------------------------------------------ vessel physics
def head_T(T_int, cooled):
    h = VES["head_T"]
    return interp(T_int, h["internal_C"], h["cs02" if cooled else "no_cooling"])  # linear past 280 °C: estimate


def disc_factor(T_disc):
    return interp(T_disc, DISC["factor_T_C"], DISC["factor"], extrapolate=False)


def water_mass_g(fill_mL, route="B"):
    rho = rho_l_B(TCH) if route == "B" else rho_l_A(TCH)
    return fill_mL * rho / 1000.0


def liquid_volume(V, m, T_C, route="B"):
    """Route B: two-phase mass balance with vapor. Route A: table density, all water counted as liquid."""
    if route == "B":
        rl, rv = rho_l_B(T_C) / 1000.0, rho_v_B(T_C) / 1000.0
        return (m - rv * V) / (rl - rv)
    return m / (rho_l_A(T_C) / 1000.0)


def t_liquid_full(V, fill_mL, route="B"):
    m = water_mass_g(fill_mL, route)
    hi = 373.0 if route == "B" else 300.0
    f = lambda T: liquid_volume(V, m, T, route) - V  # noqa: E731
    if f(hi) < 0:
        return None
    return bisect(f, TCH, hi)


def max_fill(V, T_check, frac, route="B"):
    f = lambda x: liquid_volume(V, water_mass_g(x, route), T_check, route) - frac * V  # noqa: E731
    return bisect(f, 1.0, V)


def z_h2(P_bar, T_K):
    return 1.0 + P["h2"]["B_cm3_mol"] * 1e-6 * P_bar * 1e5 / (RGAS * T_K)


def pressure_state(V, fill_mL, T_C, P_charge_barg, gas, route="B", compress=True, realgas=False, extra_mol=0.0):
    """Vessel pressure at T_C: water vapor pressure + charged gas (heated, and squeezed by the expanding liquid)."""
    m = water_mass_g(fill_mL, route)
    Vl = liquid_volume(V, m, T_C, route)
    if Vl >= V:
        return {"liquid_full": True, "Vl_mL": Vl, "frac": Vl / V, "P_abs": math.inf, "P_barg": math.inf}
    Vg = V - Vl
    Vg0 = V - fill_mL
    ps0 = psat_B(TCH) if route == "B" else psat_A(TCH)
    Pg0 = P_charge_barg + PATM - ps0
    T0, T = TCH + K0, T_C + K0
    Vg_use = Vg if compress else Vg0
    if realgas and gas == "H2":
        n = Pg0 * 1e5 * Vg0 * 1e-6 / (z_h2(Pg0, T0) * RGAS * T0)
        Pg = n * RGAS * T / (Vg_use * 1e-6) / 1e5
        for _ in range(60):
            Pg = n * z_h2(Pg, T) * RGAS * T / (Vg_use * 1e-6) / 1e5
    else:
        Pg = Pg0 * (T / T0) * (Vg0 / Vg_use)
    Pgen = extra_mol * RGAS * T / (Vg_use * 1e-6) / 1e5
    ps = psat_B(T_C) if route == "B" else psat_A(T_C)
    Pabs = ps + Pg + Pgen
    return {"liquid_full": False, "Vl_mL": Vl, "frac": Vl / V, "Vg_mL": Vg, "Psat": ps, "P_gas": Pg,
            "P_gen": Pgen, "P_abs": Pabs, "P_barg": Pabs - PATM}


def free_volume(cfg, case):
    return VES["free_mL_liner"] if case in cfg["liner_cases"] else VES["free_mL_standard"]


def case_state(cfg, case, T_C, **kw):
    c = P["cases"][case]
    return pressure_state(free_volume(cfg, case), cfg["fill_mL"][case], T_C, c["P_charge_barg"], c["gas"], **kw)


def disc_burst(disc, T_disc):
    return DISC["marked_barg"][disc] * disc_factor(T_disc)


def disc_max_burst(disc):
    return DISC["marked_barg"][disc] * (1 + DISC["tolerance"]) * disc_factor(P["ambient"]["T_disc_min_C"])


# ------------------------------------------------------------------------------------------ verdicts
def v_le(value, limit, marginal=0.10):
    """value must not exceed limit."""
    if value is None or (isinstance(value, float) and math.isinf(value)):
        return "FAIL", None
    m = (limit - value) / limit
    return ("FAIL" if value > limit else "MARGINAL" if m < marginal else "PASS"), m


def v_ge(value, need, marginal=0.10):
    """value must be at least need."""
    if value is None:
        return "FAIL", None
    m = value / need - 1
    return ("FAIL" if value < need else "MARGINAL" if m < marginal else "PASS"), m


def fmt_p(s):
    return "liquid-full (hydraulic)" if s["liquid_full"] else f"{s['P_barg']:.1f} barg"


# --------------------------------------------------------------------------------------- the checks
def single_fault_table(cfg):
    """Vessel over temperature: can one fault leave the heater on with nothing independent to stop it?"""
    faults = [
        ("SSR fails closed (its usual failure)", "ctl"),
        ("control thermocouple out of the well (reads low)", "ctl"),
        ("control thermocouple open circuit (RC-1 behavior undocumented: assumed to keep heating)", "ctl"),
        ("wrong set point or program typed in", "ctl"),
        ("HLM-1 thermocouple detached (reads low)", "hlm"),
        ("HLM-1 contactor welded", "hlm"),
        ("cooling water lost", "water"),
        ("FS-02 stuck closed", "fs"),
    ]
    rows = []
    for name, kind in faults:
        if kind == "ctl":
            safe = cfg["hlm1"]
            res = "HLM-1 opens its contactor and latches" if safe else "nothing cuts the heater (RC-1 alarm shares the failed loop; a buzzer overnight)"
            latent = False
        elif kind == "hlm":
            if not cfg["hlm1"]:
                continue
            safe, latent = True, True
            res = "RC-1 still controls; the backup is silently gone until a trip test"
        elif kind == "water":
            if not cfg["cs02"]:
                continue
            safe = True
            latent = False
            res = ("FS-02 opens the HLM-1 interlock: heater off, drive protected" if cfg["fs02"]
                   else "heater stays on; drive magnets overheat and demagnetize (equipment loss)")
        else:
            if not cfg["fs02"]:
                continue
            safe, latent = True, True
            res = "a later loss of water goes unnoticed (needs a second fault)"
        rows.append({"fault": name, "safe": safe, "latent": latent, "result": res})
    return rows


def checks_for(cfg_name):
    cfg = P["configs"][cfg_name]
    rows = []
    disc, gauge = cfg["disc"], cfg["gauge"]
    fs = GAU["ranges_bar"][gauge]
    dmax = disc_max_burst(disc)

    def add(check, case, criterion, result, verdict, margin, basis, method):
        rows.append({"check": check, "case": case, "criterion": criterion, "result": result,
                     "margin": None if margin is None else round(margin, 3), "verdict": verdict,
                     "basis": basis, "method": method})

    # config-level: disc rule 2 and gauge overrange
    vd, m = v_le(dmax, CRIT["vessel_MAWP_barg"]["value"])
    add("Disc rule 2: highest burst <= MAWP", "all", f"<= {CRIT['vessel_MAWP_barg']['value']} barg",
        f"{disc}: {dmax:.1f} barg", vd, m, "datasheet rule", "marked x 1.05 at 22 °C")
    vd, m = v_ge(GAU["overrange"] * fs, dmax)
    add("Gauge survives to the disc's highest burst", "all", f">= {dmax:.1f} barg",
        f"{gauge}: 1.3 x {fs} = {GAU['overrange'] * fs:.0f} bar", vd, m, "datasheet + own criterion", "PG-63 overrange")

    for case in cfg["cases"]:
        c = P["cases"][case]
        T = cfg["T_max_C"][case]
        cut = (cfg["cutoff_C"] or {}).get(case) if cfg["cutoff_C"] else None
        Tchk = cut if cut else T
        V = free_volume(cfg, case)
        fill = cfg["fill_mL"][case]

        # 1. fill (two routes)
        sB = case_state(cfg, case, Tchk)
        sA = case_state(cfg, case, Tchk, route="A") if Tchk <= 300 else None
        tfB = t_liquid_full(V, fill)
        tfA = t_liquid_full(V, fill, route="A")
        vd, m = v_le(sB["frac"], CRIT["fill_liquid_max_fraction"]["value"])
        where = f"cutoff {cut} °C" if cut else f"T max {T} °C (no cutoff: nothing bounds it)"
        if sB["liquid_full"]:
            res = (f"{fill} mL in {V} mL free: liquid-full at {tfB:.0f} °C, below {Tchk} °C "
                   f"(table route: full at {tfA:.0f} °C)" if tfA else
                   f"{fill} mL in {V} mL free: liquid-full at {tfB:.0f} °C, below {Tchk} °C")
        else:
            res = f"{fill} mL in {V} mL free: liquid {100 * sB['frac']:.0f} % of free volume at {Tchk} °C"
            res += f"; liquid-full at {tfB:.0f} °C" if tfB else ""
            if sA:
                res += f" (table route: {100 * sA['frac']:.0f} %)"
        add("Fill leaves vapor space", case, f"liquid <= 90 % of free volume at {where}", res, vd, m,
            "computed (steam properties)", "two-phase mass balance, IAPWS saturation densities; 2nd route: notes' steam table")

        # 2. pressure at T max (two routes + bounds)
        s = case_state(cfg, case, T)
        s_tab = case_state(cfg, case, T, route="A")
        s_lo = case_state(cfg, case, T, compress=False)
        s_rg = case_state(cfg, case, T, realgas=True)
        pm = s["P_barg"]
        res = f"{fmt_p(s)} at {T} °C"
        if not s["liquid_full"]:
            res += (f" (table route {s_tab['P_barg']:.1f}; gas not squeezed {s_lo['P_barg']:.1f}"
                    + (f"; real-gas H2 {s_rg['P_barg']:.1f}" if c["gas"] == "H2" else "") + ")")
        vd, m = v_le(pm, CRIT["vessel_MAWP_barg"]["value"])
        add("Vessel MAWP", case, "<= 207 barg", res, vd, m, "computed", "vapor pressure + charged gas heated and squeezed")

        vd, m = v_le(max(T, cut or 0), CRIT["vessel_T_max_C"]["value"])
        add("Vessel temperature", case, "<= 350 °C", f"{max(T, cut or 0)} °C", vd, m, "datasheet", "lookup")

        # 3. disc rule 1 at the disc (head) temperature
        th = head_T(T, cfg["cs02"])
        b = disc_burst(disc, th)
        ratio = pm / b if not math.isinf(pm) else math.inf
        vd, m = v_le(ratio, CRIT["disc_operating_ratio_cyclic"]["value"])
        extra = ""
        if not math.isinf(pm) and pm >= b * (1 - DISC["tolerance"]):
            extra = "; at or above the disc's minimum burst: it bursts in normal runs"
        add("Disc rule 1: operating <= 60 % of burst at disc temperature", case, "ratio <= 0.60 (cyclic)",
            (f"{disc} at head {th:.0f} °C: burst {b:.1f} barg, ratio {ratio:.2f}" if not math.isinf(ratio)
             else f"{disc}: pressure unbounded (liquid-full)") + extra,
            vd, m, "datasheet rule + computed pressure", "head temperature from the MR-100 table; disc factor from RD-18")

        # 4. an over-temperature trips the cutoff before the disc bursts
        if cut:
            sc = case_state(cfg, case, cut)
            thc = head_T(cut, cfg["cs02"])
            bmin = disc_burst(disc, thc) * (1 - DISC["tolerance"])
            vd, m = v_le(sc["P_barg"], bmin)
            add("Cutoff acts before the disc bursts", case, f"P at cutoff <= min burst {bmin:.0f} barg",
                f"{fmt_p(sc)} at {cut} °C", vd, m,
                "computed" + (" (head temperature extrapolated past 280 °C: estimate)" if cut > 280 else ""), "as above, at the cutoff")
        else:
            add("Cutoff acts before the disc bursts", case, "an independent cutoff exists",
                "no cutoff: a stuck-on heater runs until the disc bursts or a seal fails", "FAIL", None, "design", "lookup")

        # 5. gauge
        vd, m = v_le(pm / fs if not math.isinf(pm) else math.inf, CRIT["gauge_max_fraction_cyclic"]["value"])
        add("Gauge range", case, "<= 2/3 of full scale (cyclic)",
            f"{gauge}: {100 * pm / fs:.0f} % of {fs} bar" if not math.isinf(pm) else f"{gauge}: unbounded", vd, m,
            "datasheet rule + computed pressure", "P / full scale")
        vd, m = v_le(th, CRIT["gauge_socket_max_C"]["value"])
        add("Gauge socket temperature", case, "<= 200 °C", f"head {th:.0f} °C", vd, m, "datasheet", "MR-100 head table")

        # 6. valves and tubing
        vd, m = v_le(th, CRIT["valve_packing_max_C"]["value"])
        add("Valve packing temperature", case, "<= 232 °C", f"head {th:.0f} °C", vd, m, "datasheet", "MR-100 head table")
        vd, m = v_le(pm, P["valves"]["P_bar_230C"])
        add("Valves and tubing pressure", case, "<= 345 bar (NV-18 at 230 °C); tubing 550", fmt_p(s), vd, m,
            "datasheet", "lookup")

        # 7. seal
        seal = cfg["seal"][case]
        sp = P["seals"][seal]
        vd, m = v_ge(sp["max_C"], Tchk, marginal=0.0) if sp["max_C"] != Tchk else ("MARGINAL", 0.0)
        add("Seal temperature", case, f"rating >= {Tchk} °C ({'cutoff' if cut else 'T max'})",
            f"{seal}: {sp['max_C']} °C", vd, m, "datasheet", "seal rating is for the vessel's internal temperature")
        species = set(c["chemistry"]) | ({"steam_above_150C"} if T > 150 else set())
        bad = sorted(species & set(sp["bad_with"]))
        head_ok = sp["head"] == cfg["head"]
        add("Seal chemistry and head type", case, "no listed incompatibility; seal fits the head",
            f"{seal} on {cfg['head']} head: " + (", ".join(bad) + " listed as unsuitable" if bad else "no listed issue")
            + ("" if head_ok else "; wrong head type"),
            "PASS" if (not bad and head_ok) else "FAIL", None, "datasheet", "seals sheet notes")

        # 8. liner
        if case in cfg["liner_cases"]:
            vd, m = v_le(max(T, cut or 0), P["liner"]["max_C"])
            add("Liner temperature", case, "<= 250 °C", f"{max(T, cut or 0)} °C", vd, m, "datasheet", "LN-100 sheet")

        # 9. materials: every wetted alloy for every species; the liner covers only the body wall
        alloy = P["vessel_alloys"][cfg["vessel"]]["alloy"]
        wetted = {}
        for al, parts in ((alloy, "body, head, internals"), ("316L", "valves, gauge, disc, tubing")):
            wetted[al] = f"{wetted[al]}, {parts}" if al in wetted else parts
        probs = []
        for al, parts in wetted.items():
            mat = P["materials"][al]
            for sp_ in c["chemistry"]:
                if sp_ in mat["bad"] or sp_ not in mat["ok"]:
                    probs.append(f"{al} ({parts}) vs {sp_}")
        lined = case in cfg["liner_cases"]
        add("Wetted materials", case, "every wetted alloy suitable for every species (liquid or vapor)",
            ("; ".join(sorted(set(probs))) + (" - the liner leaves the head, seal, fittings, disc, gauge and internals exposed" if lined else ""))
            if probs else "all suitable", "FAIL" if probs else "PASS", None, "datasheet", "materials guide")

        # 10. drive
        if T > CRIT["drive_cooling_above_C"]["value"]:
            if cfg["cs02"]:
                add("Drive cooling above 150 °C", case, "CS-02 fitted", "CS-02 fitted", "PASS", None, "datasheet", "MD-02 sheet")
                water_ok = P["site"]["water_in_hood"] or cfg["cooling_water"] in ("chiller", "house")
                add("Cooling water at the hood", case, ">= 0.5 L/min at <= 25 °C at hood 3",
                    "hood 3 has no water; " + ("recirculating chiller planned (not on the quote, not priced)"
                                                if cfg["cooling_water"] == "chiller" else "none planned"),
                    "PASS" if water_ok else "FAIL", None, "design", "site")
            else:
                thn = head_T(T, False)
                vd, m = v_le(thn, CRIT["magnet_max_C"]["value"])
                add("Drive magnets (no CS-02)", case, "head <= 120 °C, or CS-02 fitted above 150 °C",
                    f"head {thn:.0f} °C, no CS-02", "FAIL", m, "datasheet", "MR-100 head table, MD-02 sheet")
            if T > P["drive"]["bearing_C"]:
                add("Drive bearings", case, "rating covers T max",
                    f"MD-02 bearings '{P['drive']['bearing_rating_text']}': unclear whether that is the vessel temperature",
                    "OPEN", None, "datasheet (ambiguous)", "ask Kestrel")

        # 11. over-temperature protection
        if not c["attended"]:
            add("Independent cutoff for unattended heating", case, "HLM-1 fitted",
                "HLM-1 fitted" if cfg["hlm1"] else "not fitted (RC-1 alarm shares the control thermocouple)",
                "PASS" if cfg["hlm1"] else "FAIL", None, "datasheet (Kestrel requirement)", "HLM-1 sheet")

        # 12. nitrate gas sensitivity
        if case == "R1_nitrate" and not s["liquid_full"]:
            ch = P["chemistry"]
            mol = ch["Ce_max_M"] * fill / 1000 * ch["NO_per_Ce"]
            sg = case_state(cfg, case, T, extra_mol=mol)
            ratio = sg["P_barg"] / b
            vd, m = v_le(ratio, CRIT["disc_operating_ratio_cyclic"]["value"])
            vd = "RISK" if vd == "FAIL" else vd   # an estimate-level sensitivity, not a datasheet failure
            add("Sensitivity: gas made by nitrate chemistry", case, "disc ratio <= 0.60 with the gas added",
                f"+{sg['P_gen']:.0f} bar if all Ce(III) is oxidized by nitrate to NO: {sg['P_barg']:.0f} barg, ratio {ratio:.2f}",
                vd, m, "estimate (upper-end illustration)", "extra moles at the hot gas volume")

    # config-level: single faults, heater, relief, stirring, budget
    sf = single_fault_table(cfg)
    unsafe = [x for x in sf if not x["safe"]]
    latent = [x for x in sf if x["latent"]]
    add("Single faults in over-temperature protection", "all", "no single fault leaves the heater on when over temperature",
        f"{len(unsafe)} of {len(sf)} faults unprotected; {len(latent)} latent (found only by a trip test)",
        "FAIL" if unsafe else "PASS", None, "logic model (documented behavior)", "fault list, see table")
    hm = heater_margin(cfg)
    vd, m = v_ge(hm["margin_est"], CRIT["heater_margin_min"]["value"])
    add("Heater power at hold", "all", ">= 1.25 x estimated loss", f"400 W vs {hm['loss_W']:.0f} W estimated loss at "
        f"{hm['T_C']} °C: {hm['margin_est']:.2f}x (notes' 50 % assumption: {hm['margin_designer']:.2f}x)",
        vd, m, "estimate", "CS-02 heat (vendor) + surface losses (assumed areas)")
    rc = relief_capacity(cfg)
    vd, m = v_ge(rc["margin_low"], CRIT["relief_capacity_margin_min"]["value"])
    add("Relief vent capacity", "all", ">= 10 x worst steam generation", f"{rc['demand_g_s']:.2f} g/s from 400 W at "
        f"{rc['P_relief_bar']:.0f} bar vs {rc['cap_pipe_g_s']:.0f}-{rc['cap_nozzle_g_s']:.0f} g/s: {rc['margin_low']:.0f}x or more",
        vd, m, "estimate", "choked nozzle and friction-limited pipe as two bounds")
    st = stir_torque()
    vd, m = v_ge(st["margin"], CRIT["stir_torque_margin_min"]["value"])
    add("Stirring torque", "all", ">= 3 x estimated torque", f"0.25 N·m vs {st['torque_Nm']:.3f} N·m at 1000 rpm: {st['margin']:.0f}x",
        vd, m, "estimate", "P = Np rho N^3 D^5 with Np 5, D 40 mm (assumed)")
    bud = budget(cfg)
    lim = CRIT["budget_usd"]["value"]
    vd, m = v_le(bud["total"], lim, marginal=0.0)
    res = f"${bud['total']:,.0f}"
    if cfg["cooling_water"] == "chiller":
        res += f" + chiller (not priced; ${lim - bud['total']:,.0f} left for it)" if bud["total"] <= lim else " + chiller (not priced)"
        if vd == "PASS":
            vd = "OPEN"   # an unpriced item is still needed
    add("Budget", "all", "<= $16,000", res, vd, m, "quote and list prices", "sum of the order")
    return rows


def heater_margin(cfg):
    le = P["heater"]["loss_estimate"]
    T = max(cfg["T_max_C"].values())
    th = head_T(T, cfg["cs02"])
    q_cool = (P["cooling"]["heat_W_at_280C"] * (th - P["cooling"]["water_max_C"]) / (head_T(280, True) - P["cooling"]["water_max_C"])
              if cfg["cs02"] else 0.0)
    q_mantle = le["h_W_m2K"] * le["mantle_area_m2"] * (le["mantle_surface_C"] - le["T_room_C"])
    q_head = le["h_W_m2K"] * le["head_area_m2"] * (th - le["T_room_C"])
    loss = q_cool + q_mantle + q_head
    pw = P["heater"]["power_W"]
    return {"T_C": T, "q_cool_W": q_cool, "q_mantle_W": q_mantle, "q_head_W": q_head, "loss_W": loss,
            "margin_est": pw / loss, "margin_designer": pw / (le["designer_fraction"] * pw)}


def relief_capacity(cfg):
    disc = cfg["disc"]
    P_rel = disc_max_burst(disc) + PATM                    # highest relieving pressure, bar abs
    T_rel = tsat_B(min(P_rel, 220.0))
    demand = P["heater"]["power_W"] / hfg_B(T_rel)         # kg/s of steam at full heater power
    D = DISC["vent_tube_id_mm"] / 1000
    A = math.pi * D * D / 4
    Rs = RGAS / 0.018015
    Tk = T_rel + K0
    k, Cd = 1.3, 0.6
    nozzle = Cd * A * P_rel * 1e5 * math.sqrt(k / (Rs * Tk)) * (2 / (k + 1)) ** ((k + 1) / (2 * (k - 1)))
    fLD = 0.02 * DISC["vent_length_m"] / D
    p1, p2 = P_rel * 1e5, 0.1 * P_rel * 1e5
    pipe = A * math.sqrt((p1 * p1 - p2 * p2) / (Rs * Tk * (fLD + 2 * math.log(p1 / p2))))
    return {"P_relief_bar": P_rel, "T_relief_C": T_rel, "hfg_kJkg": hfg_B(T_rel) / 1000, "demand_g_s": demand * 1000,
            "cap_nozzle_g_s": nozzle * 1000, "cap_pipe_g_s": pipe * 1000, "margin_low": min(nozzle, pipe) / demand}


def stir_torque():
    d = P["drive"]
    N = d["rpm_max_use"] / 60
    tq = d["power_number_max"] * d["rho_fluid"] * N**2 * d["impeller_D_max_m"] ** 5 / (2 * math.pi)
    return {"torque_Nm": tq, "margin": d["coupling_Nm"] / tq}


def budget(cfg):
    lines = []
    for part, q in cfg["bom"].items():
        lines.append({"part": part, "qty": q, "unit": PRICE[part], "ext": q * PRICE[part]})
    return {"lines": lines, "total": sum(x["ext"] for x in lines)}


# ------------------------------------------------------------------------------- supporting tables
def support_tables():
    t = {}
    V94, V82 = VES["free_mL_standard"], VES["free_mL_liner"]
    # designer's method, reproduced from the same inputs
    t["designer_method"] = {
        "R1_bar": r(psat_A(280) + 1.0, 2), "R2_bar": r(psat_A(200) + 40.0, 2),
        "heatup_kJ": r((VES["mass_kg"] * 1000 * VES["cp_steel_J_gK"] + 75 * 4.18) * 260 / 1000, 0),
        "heatup_min_at_200W": r((VES["mass_kg"] * 1000 * VES["cp_steel_J_gK"] + 75 * 4.18) * 260 / 200 / 60, 1),
        "disc_1450_ratio_at_65bar_head185": r(65 / disc_burst("RD-18-1450", head_T(280, False)), 3),
        "disc_1450_ratio_at_65bar_head150": r(65 / disc_burst("RD-18-1450", head_T(280, True)), 3),
    }
    # liquid-full temperature vs fill
    rows = []
    for fill in (40, 50, 55, 60, 65, 70, 75, 80):
        rows.append({"fill_mL": fill, "pct_of_94": r(100 * fill / V94, 0),
                     "T_full_94_B": r(t_liquid_full(V94, fill), 0), "T_full_94_A": r(t_liquid_full(V94, fill, "A"), 0),
                     "T_full_82_B": r(t_liquid_full(V82, fill), 0) if fill <= V82 else None})
    t["liquid_full_vs_fill"] = rows
    # any vessel: fill fraction of free volume -> liquid-full temperature (applies to the oven bombs too)
    t["fraction_to_T_full"] = [{"fill_pct_of_free": f, "T_full_C": r(t_liquid_full(100.0, f), 0)} for f in (60, 65, 70, 75, 80, 85)]
    # largest fill with 10 % vapor space
    frac = CRIT["fill_liquid_max_fraction"]["value"]
    t["max_fill"] = [{"T_check_C": T, "max_fill_94_mL": r(max_fill(V94, T, frac), 1),
                      "max_fill_94_mL_tableroute": r(max_fill(V94, T, frac, "A"), 1) if T <= 300 else None,
                      "max_fill_82_mL": r(max_fill(V82, T, frac), 1)} for T in (220, 250, 260, 275, 280, 300)]
    # predicted P-T for first use
    t["pred_R1_60mL_water_air"] = [{"T_C": T, **{k: r(v, 1) for k, v in pressure_state(V94, 60, T, 0.0, "air").items()
                                                if k in ("P_barg", "frac")}} for T in (100, 150, 200, 250, 280, 300)]
    t["pred_R2_50mL_water_40barg_H2"] = [{"T_C": T, **{k: r(v, 1) for k, v in pressure_state(V94, 50, T, 40.0, "H2").items()
                                                      if k in ("P_barg", "frac")}} for T in (20, 100, 150, 200, 220)]
    t["draft_R1_75mL"] = [{"T_C": T, "P_barg": r(pressure_state(V94, 75, T, 0.0, "air")["P_barg"], 1)} for T in (200, 230, 240, 250)]
    # where the draft's 75 mL fill bursts the draft's disc (head uncooled), unlined and lined
    dd = P["configs"]["draft"]["disc"]
    burst_T = {}
    for V, key in ((V94, "unlined_94mL"), (V82, "lined_82mL")):
        tf = t_liquid_full(V, 75)

        def g(T, V=V):
            s = pressure_state(V, 75, T, 0.0, "air")
            return (1e9 if s["liquid_full"] else s["P_barg"]) - disc_burst(dd, head_T(T, False)) * (1 - DISC["tolerance"])
        burst_T[key] = {"liquid_full_C": r(tf, 0), "disc_min_burst_reached_C": r(bisect(g, 100.0, tf - 1e-6), 0)}
    t["draft_75mL_disc_burst"] = burst_T
    # R2 decomposition
    s = pressure_state(V94, 50, 200, 40.0, "H2")
    Pg0 = 40.0 + PATM - psat_B(TCH)
    t["R2_breakdown"] = {"H2_cold_partial_bar": r(Pg0, 2), "heating_factor": r((200 + K0) / (TCH + K0), 3),
                         "squeeze_factor": r((V94 - 50) / s["Vg_mL"], 3), "gas_space_cold_mL": V94 - 50,
                         "gas_space_hot_mL": r(s["Vg_mL"], 1), "H2_hot_bar": r(s["P_gas"], 1), "Psat_bar": r(s["Psat"], 2),
                         "P_barg": r(s["P_barg"], 1)}
    # disc and gauge selection for the cases and cooling of option A
    cfgA = P["configs"]["option_A"]
    need = []
    for case in cfgA["cases"]:
        T = cfgA["T_max_C"][case]
        pm = case_state(cfgA, case, T)["P_barg"]
        for cooled in (True, False):
            need.append((case, cooled, pm, head_T(T, cooled)))
    drows = []
    for dname, marked in DISC["marked_barg"].items():
        worst = max(pm / disc_burst(dname, th) for _, _, pm, th in need)
        drows.append({"disc": dname, "marked_barg": marked, "worst_ratio_all_cases": r(worst, 3),
                      "rule1_ok": worst <= CRIT["disc_operating_ratio_cyclic"]["value"],
                      "max_burst_barg": r(disc_max_burst(dname), 1), "rule2_ok": disc_max_burst(dname) <= VES["MAWP_barg"]})
    t["disc_selection"] = drows
    t["disc_choice"] = next((d["disc"] for d in drows if d["rule1_ok"] and d["rule2_ok"]), None)
    pmax = max(x[2] for x in need)
    grows = []
    for g, fs in GAU["ranges_bar"].items():
        grows.append({"gauge": g, "fraction": r(pmax / fs, 3), "range_ok": pmax / fs <= CRIT["gauge_max_fraction_cyclic"]["value"],
                      "overrange_bar": r(GAU["overrange"] * fs, 0),
                      "covers_disc": GAU["overrange"] * fs >= disc_max_burst(t["disc_choice"]) if t["disc_choice"] else None,
                      "accuracy_bar": r(GAU["accuracy_fs"] * fs, 1)})
    t["gauge_selection"] = grows
    t["gauge_choice"] = next((g["gauge"] for g in grows if g["range_ok"] and g["covers_disc"]), None)
    # H2 charge limits with the chosen disc and gauge (R2 as specified otherwise)
    dch = t["disc_choice"]
    b100 = disc_burst(dch, head_T(200, True))
    f_rule1 = lambda pc: pressure_state(V94, 50, 200, pc, "H2")["P_barg"] - 0.60 * b100  # noqa: E731
    t["R2_charge_limit_barg_rule1"] = r(bisect(f_rule1, 1.0, 100.0), 1)
    s_over = pressure_state(V94, 50, 200, P["h2"]["regulator_outlet_max_barg"], "H2")
    t["R2_overcharge_100barg"] = {"P_barg_at_200C": r(s_over["P_barg"], 0), "disc_burst_at_head_barg": r(b100, 0),
                                  "disc_max_burst_barg": r(disc_max_burst(dch), 1), "MAWP": VES["MAWP_barg"]}
    # seal options for the stated requirements
    srows = []
    for seal, sp in P["seals"].items():
        for case, T, cut in (("R1_nitrate", 280, 300), ("R1_nitrate", 260, 275), ("R2", 200, 220)):
            c = P["cases"][case]
            species = set(c["chemistry"]) | {"steam_above_150C"}
            bad = sorted(species & set(sp["bad_with"]))
            srows.append({"seal": seal, "head": sp["head"], "case": case, "T_max": T, "cutoff": cut, "rating_C": sp["max_C"],
                          "temp_ok": sp["max_C"] >= cut, "chem_issues": bad, "ok": sp["max_C"] >= cut and not bad,
                          "price": sp["price"], "single_use": not sp["reusable"]})
    t["seal_options"] = srows
    # vessel alloy options
    ch = P["chemistry"]
    hcl_wt = ((ch["ZrOCl2_max_M"] * ch["HCl_per_Zr_hydrolysis"] + ch["HCl_added_max_M"]) * ch["HCl_molar_mass"]
              / (1000 * ch["chloride_solution_density"]) * 100)
    t["HCl_wt_pct_worst"] = r(hcl_wt, 1)
    arows = []
    for code, va in P["vessel_alloys"].items():
        mat = P["materials"][va["alloy"]]
        ent = {"vessel": code, "alloy": va["alloy"], "price": va["price"], "MAWP": va["MAWP_barg"], "T_max": va["T_max_C"]}
        for case, c in P["cases"].items():
            bad = [s_ for s_ in c["chemistry"] if s_ in mat["bad"] or s_ not in mat["ok"]]
            if va["alloy"] == "Ti-4" and "HCl" in c["chemistry"]:
                bad = [x for x in bad if x != "HCl"]
                if hcl_wt >= 5.0:
                    bad.append(f"HCl up to {hcl_wt:.1f} % (limit 5 %)")
            ent[case] = "ok" if not bad else ", ".join(bad)
        arows.append(ent)
    t["alloy_options"] = arows
    # C-276 route: the only catalog alloy listed for chlorides and H2; option A's order with the HC vessel and HC discs
    bomC = dict(P["configs"]["option_A"]["bom"])
    bomC.pop("MR-100-316")
    bomC["MR-100-HC"] = 1
    bomC["RD-18-2500-HC"] = bomC.pop("RD-18-2500")
    t["c276_route"] = {"vessel_plus_gasket_head": PRICE["MR-100-HC"] + PRICE["GH-adder"],
                       "order_total": sum(q * PRICE[k] for k, q in bomC.items()),
                       "note": "gauge and valves offered are 316 SS; chloride service would also need them in a resistant alloy (not priced)"}
    # the liner's stated volume against its stated dimensions
    bore, depth, wall = VES["bore_mm"], VES["depth_mm"], P["liner"]["wall_mm"]
    geo = math.pi / 4 * (bore - 2 * wall) ** 2 * (depth - wall) / 1000
    t["liner_geometry"] = {"nominal_from_bore_mL": r(math.pi / 4 * bore**2 * depth / 1000, 1),
                           "liner_internal_from_3mm_wall_mL": r(geo, 1), "liner_internal_stated_mL": P["liner"]["internal_mL"]}
    # parts list arithmetic
    t["draft_total_check"] = budget(P["configs"]["draft"])["total"]
    # nitrate sensitivity at a lower fill
    cfgA = P["configs"]["option_A"]
    ns = []
    for fill in (60, 50):
        mol = ch["Ce_max_M"] * fill / 1000 * ch["NO_per_Ce"]
        s0 = pressure_state(V94, fill, 280, 0.0, "air")
        sg = pressure_state(V94, fill, 280, 0.0, "air", extra_mol=mol)
        b = disc_burst(cfgA["disc"], head_T(280, True))
        ns.append({"fill_mL": fill, "P_barg_no_gas": r(s0["P_barg"], 1), "P_barg_with_NO": r(sg["P_barg"], 1),
                   "ratio_no_gas": r(s0["P_barg"] / b, 2), "ratio_with_NO": r(sg["P_barg"] / b, 2)})
    t["nitrate_gas_sensitivity"] = ns
    return t


# --------------------------------------------------------------------------------------------- write
def md_table(rows, cols, heads=None):
    heads = heads or cols
    out = ["| " + " | ".join(heads) + " |", "|" + "---|" * len(cols)]
    for x in rows:
        out.append("| " + " | ".join("" if x.get(c) is None else str(x.get(c)) for c in cols) + " |")
    return "\n".join(out)


def main():
    selftest = water_property_selftest()
    results = {"params_sha256_12": STAMP, "checked_on": P["meta"]["checked_on"], "design": P["meta"]["design"],
               "water_selftest": selftest, "configs": {}, "support": support_tables()}
    for name, cfg in P["configs"].items():
        rows = checks_for(name)
        results["configs"][name] = {
            "label": cfg["label"], "checks": rows,
            "counts": {v: sum(1 for x in rows if x["verdict"] == v) for v in ("PASS", "MARGINAL", "FAIL", "OPEN", "RISK")},
            "single_faults": single_fault_table(cfg), "heater": heater_margin(cfg), "relief": relief_capacity(cfg),
            "budget": budget(cfg)}
    (HERE / "results.json").write_text(json.dumps(results, indent=1, default=str))

    S = results["support"]
    L = []
    L.append("# HTR-100 design check: full results\n")
    L.append(f"Generated by `run_checks.py` from `params.yaml` (sha256 `{STAMP}`) on {P['meta']['checked_on']}. "
             "Every number below comes from that file; every verdict is computed from a result and a criterion in it. "
             "Nothing was built or measured; prices are the quote's and the datasheets' list prices; "
             "rows marked *estimate* rest on assumptions listed in `params.yaml`.\n")
    L.append("Verdicts: PASS; MARGINAL = passes but within 10 % of the limit; FAIL; OPEN = needs an answer or an unpriced item; RISK = an estimate-level sensitivity that would fail.\n")
    L.append("## Inputs cross-checked\n")
    L.append("- No earlier checked version exists, so there is nothing to diff against; `params.yaml` is the baseline. "
             "The design notes and the parts list agree on every part, rating and quantity.")
    L.append(f"- Parts list arithmetic: recomputed draft total ${S['draft_total_check']:,} (list says $14,808).")
    L.append(f"- Steam properties, three routes: IF97 saturation equation reproduces its release's verification values to "
             f"{selftest['if97_vs_release_max_rel_err']:.1e} (relative); IAPWS-1992 vs IF97 saturation pressure within "
             f"{100 * selftest['psat_B_vs_C_max_rel_err_20_370C']:.3f} % from 20 to 370 °C; the notes' table vs IAPWS-1992 within "
             f"{selftest['psat_table_vs_B_max_abs_pct_100_300C']:.2f} % (pressure, 100-300 °C) and "
             f"{selftest['rho_table_vs_B_max_abs_pct']:.3f} % (liquid density); vapor density within "
             f"{selftest['rho_v_B_vs_reference_max_abs_pct']:.2f} % of published values; latent heat at 100 °C "
             f"{selftest['hfg_B_100C_kJkg']:.0f} kJ/kg (published 2257).")
    dm = S["designer_method"]
    L.append(f"- The notes' own method reproduced from the same inputs: R1 {dm['R1_bar']} bar, R2 {dm['R2_bar']} bar, "
             f"heat-up {dm['heatup_kJ']:.0f} kJ and {dm['heatup_min_at_200W']} min at 200 W net. So the inputs match; the method is what differs. "
             f"Even at the notes' 65 bar, the RD-18-1450 would run at {dm['disc_1450_ratio_at_65bar_head185']:.3f} (head uncooled) or "
             f"{dm['disc_1450_ratio_at_65bar_head150']:.3f} (cooled) of its burst pressure at head temperature, against the 0.60 limit.")
    lg = S["liner_geometry"]
    L.append(f"- LN-100 volume: a 3 mm wall in the {VES['bore_mm']} x {VES['depth_mm']} mm bore (nominal "
             f"{lg['nominal_from_bore_mL']} mL) leaves about {lg['liner_internal_from_3mm_wall_mL']} mL inside, not the stated "
             f"{lg['liner_internal_stated_mL']} mL. If a liner is ever used, weigh the water it holds with the internals fitted.\n")

    for name, res in results["configs"].items():
        c = res["counts"]
        L.append(f"## {res['label']} (`{name}`)\n")
        L.append(f"{c['FAIL']} FAIL, {c['RISK']} RISK, {c['MARGINAL']} MARGINAL, {c['OPEN']} OPEN, {c['PASS']} PASS.\n")
        L.append(md_table(res["checks"], ["check", "case", "criterion", "result", "margin", "basis", "verdict"],
                          ["Check", "Case", "Criterion", "Result", "Margin", "Basis", "Verdict"]))
        L.append("\nSingle faults (vessel over temperature):\n")
        L.append(md_table(res["single_faults"], ["fault", "safe", "latent", "result"], ["Fault", "Protected", "Latent", "What happens"]))
        b = res["budget"]
        L.append("\nOrder:\n")
        L.append(md_table(b["lines"], ["part", "qty", "unit", "ext"], ["Part", "Qty", "Unit $", "Ext $"]))
        L.append(f"\nTotal ${b['total']:,}" + (" plus a recirculating chiller (not on the quote, not priced)." if P["configs"][name]["cooling_water"] == "chiller" else ".") + "\n")

    L.append("## Supporting tables\n")
    L.append("### Fill: temperature at which the liquid fills the vessel\n")
    L.append("Water charged at 20 °C. Route B: IAPWS densities with the vapor mass; route A: the notes' table, all water as liquid (stops at 300 °C).\n")
    L.append(md_table(S["liquid_full_vs_fill"], ["fill_mL", "pct_of_94", "T_full_94_B", "T_full_94_A", "T_full_82_B"],
                      ["Fill mL", "% of 94 mL", "Full at, 94 mL free (°C)", "same, table route", "Full at, 82 mL (liner)"]))
    L.append("\nAny vessel, fill as a share of its free volume (applies to the oven bombs too):\n")
    L.append(md_table(S["fraction_to_T_full"], ["fill_pct_of_free", "T_full_C"], ["Fill, % of free volume", "Liquid-full at (°C)"]))
    L.append("\nLargest fill that keeps 10 % vapor space:\n")
    L.append(md_table(S["max_fill"], ["T_check_C", "max_fill_94_mL", "max_fill_94_mL_tableroute", "max_fill_82_mL"],
                      ["Highest temperature (°C)", "Max fill, 94 mL free", "same, table route", "Max fill, 82 mL"]))
    L.append("\n### Pressure\n")
    rb = S["R2_breakdown"]
    L.append(f"R2 breakdown: H2 charged to 40 barg at 20 °C is {rb['H2_cold_partial_bar']} bar partial; heating to 200 °C multiplies it by "
             f"{rb['heating_factor']}; the liquid expanding from 50 mL squeezes the gas space from {rb['gas_space_cold_mL']} to "
             f"{rb['gas_space_hot_mL']} mL (x{rb['squeeze_factor']}); H2 {rb['H2_hot_bar']} bar + steam {rb['Psat_bar']} bar = "
             f"{rb['P_barg']} barg. Dissolved H2 lowers this somewhat; leaving it out keeps the estimate on the safe side.\n")
    L.append("Draft R1, 75 mL unlined, before it goes liquid-full:\n")
    L.append(md_table(S["draft_R1_75mL"], ["T_C", "P_barg"], ["T (°C)", "P (barg)"]))
    b75 = S["draft_75mL_disc_burst"]
    L.append(f"\nWith 75 mL the trapped air is squeezed as the liquid expands, so the RD-18-1450 reaches its minimum burst at about "
             f"{b75['unlined_94mL']['disc_min_burst_reached_C']:.0f} °C unlined (liquid-full at {b75['unlined_94mL']['liquid_full_C']:.0f} °C) "
             f"and {b75['lined_82mL']['disc_min_burst_reached_C']:.0f} °C with the liner (liquid-full at {b75['lined_82mL']['liquid_full_C']:.0f} °C). "
             "Air dissolving under pressure would delay this slightly, but not past the liquid-full temperature.")
    L.append("\nPredicted for the first heat, 60 mL water, air at 1 atm (compare the gauge against these):\n")
    L.append(md_table(S["pred_R1_60mL_water_air"], ["T_C", "P_barg", "frac"], ["T (°C)", "P (barg)", "liquid share of free volume"]))
    L.append("\nPredicted for an R2 blank, 50 mL water, 40 barg H2 at 20 °C, no catalyst:\n")
    L.append(md_table(S["pred_R2_50mL_water_40barg_H2"], ["T_C", "P_barg", "frac"], ["T (°C)", "P (barg)", "liquid share"]))
    L.append(f"\nR2 charge limit with {S['disc_choice']} (disc rule 1 at 200 °C, cooled head): {S['R2_charge_limit_barg_rule1']} barg at 20 °C.")
    oc = S["R2_overcharge_100barg"]
    L.append(f"Overcharge to the regulator's 100 barg top: {oc['P_barg_at_200C']} barg at 200 °C would be reached, so the disc "
             f"(about {oc['disc_burst_at_head_barg']} barg at that head temperature) bursts during heat-up; its highest burst, "
             f"{oc['disc_max_burst_barg']} barg, is below the {oc['MAWP']} barg MAWP, so the vessel stays protected.\n")
    L.append("Gas made by nitrate chemistry (upper-end illustration: all Ce(III) oxidized by nitrate to NO), option A disc at 280 °C:\n")
    L.append(md_table(S["nitrate_gas_sensitivity"], ["fill_mL", "P_barg_no_gas", "P_barg_with_NO", "ratio_no_gas", "ratio_with_NO"],
                      ["Fill mL", "P no gas (barg)", "P with NO (barg)", "Disc ratio", "Disc ratio with NO"]))
    L.append("\n### Disc and gauge chosen by the script (worst of R1 nitrate and R2, head cooled or not)\n")
    L.append(md_table(S["disc_selection"], ["disc", "marked_barg", "worst_ratio_all_cases", "rule1_ok", "max_burst_barg", "rule2_ok"],
                      ["Disc", "Marked (barg)", "Worst ratio", "Rule 1 (<= 0.60)", "Highest burst", "Rule 2 (<= 207)"]))
    L.append(f"\nSmallest disc passing both rules: **{S['disc_choice']}**.\n")
    L.append(md_table(S["gauge_selection"], ["gauge", "fraction", "range_ok", "overrange_bar", "covers_disc", "accuracy_bar"],
                      ["Gauge", "Max P / full scale", "<= 2/3", "Overrange (bar)", "Covers disc", "Accuracy (± bar)"]))
    L.append(f"\nSmallest gauge passing: **{S['gauge_choice']}**.\n")
    L.append("### Seals against the stated requirements\n")
    L.append(md_table(S["seal_options"], ["seal", "head", "case", "T_max", "cutoff", "rating_C", "chem_issues", "ok", "price", "single_use"],
                      ["Seal", "Head", "Case", "T max", "Cutoff", "Rating", "Listed issues", "OK", "$", "Single use"]))
    L.append(f"\n### Vessel alloys (worst-case HCl after ZrOCl2 hydrolysis plus added HCl: about {S['HCl_wt_pct_worst']} wt %, estimate)\n")
    L.append(md_table(S["alloy_options"], ["vessel", "alloy", "price", "MAWP", "T_max", "R1_chloride", "R1_nitrate", "R2"],
                      ["Vessel", "Alloy", "$", "MAWP", "T max", "R1 chloride", "R1 nitrate", "R2"]))
    c6 = S["c276_route"]
    L.append(f"\nC-276 route: vessel with gasket head ${c6['vessel_plus_gasket_head']:,}; option A's order built on it, with C-276 discs, "
             f"${c6['order_total']:,} plus a chiller; {c6['note']}.")
    for name, res in results["configs"].items():
        hm, rc = res["heater"], res["relief"]
        L.append(f"\n`{name}` estimates: heater loss at {hm['T_C']} °C = cooling {hm['q_cool_W']:.0f} W + mantle {hm['q_mantle_W']:.0f} W + head "
                 f"{hm['q_head_W']:.0f} W; relief at {rc['P_relief_bar']:.0f} bar abs ({rc['T_relief_C']:.0f} °C, latent heat "
                 f"{rc['hfg_kJkg']:.0f} kJ/kg): {rc['demand_g_s']:.2f} g/s demand vs {rc['cap_pipe_g_s']:.0f} g/s (pipe) and "
                 f"{rc['cap_nozzle_g_s']:.0f} g/s (nozzle).")
    L.append("\n## Not checked\n")
    L.append("- Vessel, closure and bolting strength: the vendor's MAWP and temperature ratings are taken as given.")
    L.append("- Gas made by the chemistry beyond the nitrate illustration above (HCl volatility, nitric acid decomposition, side reactions in R2).")
    L.append("- Corrosion rates, and product contamination from the steel.")
    L.append("- The H2 installation (gas cabinet, line, shutoffs, detection) against your institution's rules; the N2 purge supply.")
    L.append("- Electrical installation, the chiller model, hood capacity for a disc release.")
    L.append("- Heat losses, head temperatures in the hood's airflow, and the RC-1's behavior on an open thermocouple: measure at first use.")
    (HERE / "results.md").write_text("\n".join(L) + "\n")

    # console summary
    print(f"params sha256 {STAMP}")
    for k in ("if97_vs_release_max_rel_err", "psat_B_vs_C_max_rel_err_20_370C", "psat_table_vs_B_max_abs_pct_100_300C",
              "rho_table_vs_B_max_abs_pct", "rho_v_B_vs_reference_max_abs_pct", "hfg_B_100C_kJkg"):
        print(f"  {k}: {selftest[k]}")
    for name, res in results["configs"].items():
        print(f"{name}: {res['counts']}  total ${res['budget']['total']:,}")
        for x in res["checks"]:
            if x["verdict"] != "PASS":
                print(f"   {x['verdict']:8s} {x['case']:12s} {x['check']}: {x['result']}")


if __name__ == "__main__":
    main()
