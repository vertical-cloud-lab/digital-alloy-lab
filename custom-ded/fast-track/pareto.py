"""Copper DED fast track and Pareto study (issue 469).

Enumerates full DED configurations from the per-subsystem options in options.csv, applies a compatibility check,
a safety gate that fails closed and a power gate (CB 154: one 20 A two-pole circuit at 208 V, 16 A continuous, or
facility work), then scores every configuration on

- cost: low / expected / high, machine (with 10 % contingency on expected and high, as PR 294) plus facility work
  and approvals, which are also reported apart;
- weeks to the first wall: longest lead + build hours at 20 h/week + commissioning + approvals after the build;
- expected relative density of (a) a Cu-alloy wall (NAB) and (b) a pure-Cu wall, from evidence.csv (published
  record by route, alloy and power), corrected by the melt-pool model's power margin and by the atmosphere;
- risk: probability of NOT reaching >= 99 % density within twice the expected weeks.

and writes Pareto fronts (minimize expected cost, expected weeks and risk; maximize density) for three goals:
(1) any dense Cu-alloy wall, (2) a dense pure-Cu wall, (3) a powder-fed machine with >= 2 feeders that can print
Cu-Ni-Al-Fe-Mn gradients from atomizer powder.

Run:  /tmp/venv312/bin/python custom-ded/fast-track/pareto.py   (about 10-20 s, under 300 MB)
Every constant below is a source-backed value or labeled "estimate".
"""
import argparse
import csv
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
IMG = HERE / "img"

HOURS_PER_WEEK = 20.0            # one student at 20 h/week (issue 469 brief)
CIRCUIT_208_KW = 208 * 16 / 1000  # 1PA-3,5: 20 A two-pole at 208 V, 80 % continuous (NEC 210.19/210.20)
CIRCUIT_120_KW = 120 * 16 / 1000  # an existing 120 V 20 A receptacle, used only under --aux-circuit 120v
AUX_RULE = "shared"               # default: every load (source + auxiliaries) on the one circuit, as the issue 469
                                  # brief ("1PA-3,5 may be free, nothing else") and the design worker's power budget;
                                  # "120v": auxiliaries on an existing 120 V receptacle (sensitivity)
NEW208_MAX_KW = 208 * 32 / 1000   # a 40 A two-pole circuit at 80 % (the design worker's scenario b')
ATOM_PANEL_KW = 7.6               # panel on the atomizer's 30 kVA transformer, interlocked (design worker, c')
M_ATOM = 0.90                     # the atomizer panel: Facilities' schedule, the PI's agreement, never both at once
ARC_WALL = 0.85 * 0.95            # inverter efficiency x power factor: arc kW per input kVA (estimate, routes worker)
PROCESS_MARGIN = 1.3              # set the arc 30 % above the melt-pool model's fusion power (estimate)
CONTINGENCY = 0.10                # on the machine's expected and high cost (PR 294 practice)
ARC_RULE = "nameplate"            # welders: circuit sized by the nameplate I1eff (NEC 630.11), fail closed;
                                  # "process": by the draw at the arc setting the alloy needs (sensitivity)
M_ARC_PROCESS_RULE = 0.95         # under the "process" rule: Facilities may still size by the nameplate
DENSE = 99.0                      # "dense" threshold, % relative density (issue 469 brief)
GOAL_ALLOY = {"cu_alloy": "NAB", "pure_cu": "Cu"}  # NAB: best laser and arc evidence; atomizer has run bronze
BUILD_SPREAD = (0.75, 1.0, 1.5)   # build hours low/expected/high multipliers (estimate)
# Atmosphere: density shift (percentage points) relative to each route's evidence (estimate). Arc evidence is from
# local shielding; laser evidence mostly from inert chambers or purged cells.
ATM_ARC = {"local": (0.0, 0.0), "purge": (0.1, 0.3), "sealed": (0.2, 0.4), "glovebox": (0.3, 0.5)}
ATM_LASER = {"local": (-0.3, -0.8), "purge": (0.0, 0.0), "sealed": (0.1, 0.2), "glovebox": (0.2, 0.4)}
# Risk multipliers on the probability of success (all estimates; README section 6 explains each)
M_USED = 0.92
M_DIY_HEAD = 0.85
M_DIY_FEEDER = 0.90
M_BACKREFL = {("laser_ir", "pure_cu", False): 0.85, ("laser_ir", "pure_cu", True): 0.95,
              ("laser_ir", "cu_alloy", False): 0.97, ("laser_ir", "cu_alloy", True): 0.99}
M_SHORTWAVE = 0.98               # blue/green back reflection (Cu reflects 0.54-0.59, safety worker)
M_SUPPLY_BLUE_GREEN = 0.90       # single-source, quote-only sources (Nuburu distress, PR 245)
M_ROBOT_SHARED = 0.90
M_ROBOT_POWDER = 0.95            # powder hoses moving with the arm pulse the flow (lab-fit robots.md)
M_FACILITY = 0.92                # new circuit: Facilities' schedule
M_CIRCUIT_TIGHT = 0.95           # within 10 % of 1PA-3,5's 16 A
M_START = 0.95                   # source can't fuse onto a thick same-alloy plate: start on steel or preheat
M_LSO = 0.95
M_FIELD = 0.95
M_GLOVEBOX_LASER = 0.95         # gloves are not laser barriers: capped, interlocked ports; the LSO may still balk
M_GLOVEBOX_ARC = 0.95           # arc next to glove ports: spatter, UV and the heat of 3-5 kW in a 0.3-0.4 m3 box
M_CNC = 0.95
M_STAGE_HEAVY = 0.95
M_COOL_CAP = 0.90                # heat load above the building loop's 5.6 kW cap
ALT_BUDGET = 10000.0             # README: the lowest-risk dense option within this much of each pick
CUDED1 = {"CuDED-1, commercial feeders": "IR1000/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400",
          "CuDED-1, lab-built feeder": "IR1000/POW2LAB/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400",
          "CuDED-1 on the atomizer panel": "IR1000/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400@ATOM"}

SHORT = {"H-": "", "F-": "", "D-": "", "M-": "", "E-": "", "C-": "", "S-": "", "P-": ""}


def aux_on_120(p120):
    """Under --aux-circuit 120v the auxiliaries use an existing 120 V receptacle if they fit it (1.92 kW);
    otherwise they go on the machine's circuit, as by default."""
    return AUX_RULE == "120v" and p120 <= CIRCUIT_120_KW


def need_new120(p120):
    """No configuration buys a new 120 V circuit: auxiliaries that overload the receptacle share the machine's."""
    return False


def short(oid):
    for k in SHORT:
        if oid.startswith(k):
            return oid[len(k):]
    return oid


def load_options():
    df = pd.read_csv(HERE / "options.csv")
    df["fm"] = df.function_metrics.fillna("{}").apply(json.loads)
    df["tags"] = df.compat.fillna("").apply(lambda s: dict(kv.split("=", 1) for kv in s.split(";") if "=" in kv))
    opts = {r.option_id: r for r in df.itertuples(index=False)}
    by_area = {a: [r for r in df.itertuples(index=False) if r.area == a] for a in df.area.unique()}
    return opts, by_area


def load_evidence():
    ev = pd.read_csv(HERE / "evidence.csv")
    ev["p_hi_w"] = ev.p_hi_w.replace("inf", np.inf).astype(float)
    ev["atm"] = ev["atm"].fillna("") if "atm" in ev else ""
    return ev


def load_meltpool():
    mp = pd.read_csv(HERE / "inputs" / "meltpool_fusion_power.csv")
    return {(r.alloy, r.source, int(r.T0_C)): (r.P_fusion_thick, r.P_fusion_wall) for r in mp.itertuples()}


def evidence_lookup(ev, route_key, alloy_class, p_w, atm_kind):
    sub = ev[(ev.route_key == route_key) & (ev.alloy_class == alloy_class) & (ev.p_lo_w <= p_w) &
             (ev.p_hi_w > p_w) & ((ev.atm == "") | (ev.atm == atm_kind))]
    if sub.empty:
        return None
    sub = sub.sort_values("atm", ascending=False)     # a row for this atmosphere wins over a general one
    r = sub.iloc[0]
    return float(r.density_pct), float(r.sd_pct), r.evidence_level, r.refs, r.basis, r.atm != ""


def norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def tri_cdf(x, a, c, b):
    """CDF of a triangular distribution (low a, mode c, high b) at x."""
    if b <= a:
        return 1.0 if x >= a else 0.0
    if x <= a:
        return 0.0
    if x >= b:
        return 1.0
    if x <= c:
        return (x - a) ** 2 / ((b - a) * (c - a)) if c > a else 0.0
    return 1 - (b - x) ** 2 / ((b - a) * (b - c)) if b > c else 1.0


# ---------------------------------------------------------------------------------------------------------------
# Compatibility
# ---------------------------------------------------------------------------------------------------------------
POWDER_FEEDS = {"F-POW1", "F-POW2", "F-POW2CN", "F-POW4", "F-POW2LAB"}
LASER_POWDER_HEADS = {"D-CNCOAX", "D-WCOAX", "D-LABNOZ"}
ENC_KIND = {"E-BOOTH": "booth", "E-TENT": "booth", "E-DIYBOX": "box", "E-DIYCHAMBER": "chamber", "E-GLOVEBOX": "glovebox",
            "E-SSGLOVEBOX": "ssglovebox", "E-ROBOTCELL": "robotcell"}


def compatible(h, f, d, m, e, c):
    """Returns (ok, reason). Physical fit only; safety is the gate's job."""
    t = h.tags
    fam, route = t["family"], t.get("route")
    if fam == "arc":
        if route == "tig" and not (f.option_id == "F-COLDWIRE" and d.option_id == "D-TIG"):
            return False, "feed/head"
        if route == "mig" and not (f.option_id == "F-MIGWIRE" and d.option_id == "D-MIG"):
            return False, "feed/head"
        if route == "cmt" and not (f.option_id == "F-MIGWIRE" and d.option_id == "D-CMT"):
            return False, "feed/head"
        if route == "pta" and not (f.option_id in POWDER_FEEDS and d.option_id == "D-PTA"):
            return False, "feed/head"
    else:
        powder = f.option_id in POWDER_FEEDS and d.option_id in LASER_POWDER_HEADS
        wire = f.option_id == "F-COLDWIRE" and d.option_id == "D-OFFAXWIRE"
        if not (powder or wire):
            return False, "feed/head"
        if d.fm.get("p_max_w", 1e9) < h.fm["p_max_w"]:
            return False, "head power"
    # motion and enclosure
    ek = ENC_KIND[e.option_id]
    if m.fm["kind"] not in e.fm["fits_motion"] or ek not in m.fm["fits"]:
        return False, "motion/enclosure"
    # cooling
    cool = t.get("cool")
    prov = c.fm["provides"]
    if cool == "water" and prov != "building_water":
        return False, "cooling"
    if cool in ("air", "torch") and prov == "air":
        return False, "cooling"      # laser heads and arc torches need a water loop
    if cool == "any" and d.fm.get("needs_water") and prov == "air":
        return False, "cooling"
    return True, ""


# ---------------------------------------------------------------------------------------------------------------
# Safety gate: fails closed. Any requirement not positively met is a failure, with its reason.
# ---------------------------------------------------------------------------------------------------------------
def safety_gate(h, m, e, s):
    fails = []
    covers = set(s.fm.get("covers", []))
    laser = h.tags["family"] == "laser"
    robot = m.fm["kind"] == "robot"
    if laser:
        if not e.fm["class1"]:
            fails.append("LAS-1 laser outside a Class 1 enclosure (CB 154 cannot become a laser-controlled area)")
        if "laser" not in covers:
            fails.append("LAS-2 no interlock chain, eyewear and LSO SOP")
    else:
        if "arc" not in covers:
            fails.append("ARC-1 no arc kit (helmets, interlock, O2 monitor)")
        if not (e.fm["uv"] and e.fm["fume"]):
            fails.append("ARC-2 no UV shielding or no fume capture at the arc (Ni fume, REL 0.015 mg/m3)")
    if robot:
        if "robot" not in covers:
            fails.append("ROB-1 robot carrying a heat source without guarding")
        if laser and e.option_id != "E-ROBOTCELL":
            fails.append("ROB-2 robot carrying a laser outside a Class 1 robot cell")
    if not covers:
        fails.append("GAS-1 no O2 monitor with argon cut-off")
    return (len(fails) == 0), fails


# ---------------------------------------------------------------------------------------------------------------
# Evaluation of one configuration for one alloy class
# ---------------------------------------------------------------------------------------------------------------
def tri_sum(rows, key_low="cost_low", key_exp="cost_expected", key_high="cost_high"):
    return np.array([sum(getattr(r, key_low) for r in rows), sum(getattr(r, key_exp) for r in rows),
                     sum(getattr(r, key_high) for r in rows)], dtype=float)


def evaluate(cfg, opts, ev, mp, mode="building"):
    h, f, d, m, e, c, s, p = cfg
    laser = h.tags["family"] == "laser"
    powder = f.option_id in POWDER_FEEDS
    wavelength = h.tags.get("route") if laser else None
    t0 = int(p.fm["t0_c"])
    res = {}
    # derived machine lines
    derived = [opts["X-CONTROLS"], opts["X-GAS"], opts["X-CONS-POWDER"] if powder else opts["X-CONS-WIRE"]]
    if powder:
        derived.append(opts["X-POWDER"])
    if wavelength in ("blue", "green"):
        derived.append(opts["X-EYEWEAR-VIS"])
    chosen = [h, f, d, m, e, c, s, p]
    mach_rows = chosen + derived
    mach = tri_sum(mach_rows)
    mach = mach * np.array([1.0, 1 + CONTINGENCY, 1 + CONTINGENCY])
    build_h = sum(float(r.build_hours) for r in mach_rows)
    lead_rows = mach_rows[:]
    p120 = sum(float(r.wall_kw) for r in [f, m, e, c, p, opts["X-CONTROLS"]] if not pd.isna(r.wall_kw))
    # approvals after the build
    appr = []
    if laser:
        appr.append(opts["AP-LSO"])
    else:
        appr.append(opts["AP-EHS-ARC"])
    if m.fm["kind"] == "robot":
        appr.append(opts["AP-ROBOT"])
    fe = opts["AP-FIELDEVAL"]
    if powder or laser:
        fe_cost = np.array([fe.cost_low, fe.cost_expected, fe.cost_high], float)
        fe_wk = np.array([fe.lead_weeks_low, fe.lead_weeks_expected, fe.lead_weeks_high], float)
    else:   # arc wire on argon: 50 % chance the Fire Marshal requires it (estimate)
        fe_cost = np.array([0.0, 0.5 * fe.cost_expected, fe.cost_high])
        fe_wk = np.array([0.0, 0.5 * fe.lead_weeks_expected, fe.lead_weeks_high])
    appr_wk = np.maximum.reduce([np.array([a.lead_weeks_low, a.lead_weeks_expected, a.lead_weeks_high], float)
                                 for a in appr] + [fe_wk])
    comm = np.array(h.fm["commission_weeks"], float)
    if d.fm.get("diy"):
        comm = comm + np.array([1, 2, 4])
    if f.fm.get("diy"):
        comm = comm + np.array([0.5, 1, 2])
    if h.fm.get("used"):
        comm = comm + np.array([0.5, 1, 2])
    if m.fm["kind"] == "robot":
        comm = comm + np.array([0.5, 1, 2])
    if f.fm.get("n_feeders", 0) >= 4:
        comm = comm + np.array([0.25, 0.5, 1])
    share_wk = np.array([1, 2, 4], float) if m.fm.get("shared") else np.zeros(3)
    sched = np.array([schedule_end(mach_rows, i) for i in range(3)])

    for ac, alloy in GOAL_ALLOY.items():
        r = {}
        src = h.fm["melt_source"]
        p_thick, p_wall = mp[(alloy, src, t0)]
        if laser:
            p_avail = float(h.fm["p_max_w"])
            p208 = float(h.wall_kw)
            m_w, m_s = p_avail / p_wall, p_avail / p_thick
            route_key = f"laser_{wavelength}_{'powder' if powder else 'wire'}"
            p_ev = p_avail
            underpowered = m_w < 1.0
        else:
            ef = float(h.fm["eff_factor"])
            need = p_wall * PROCESS_MARGIN * ef
            p_set = min(max(need, h.fm["p_min_w"]), h.fm["p_max_w"])
            p208 = p_set / 1000 / ARC_WALL
            if ARC_RULE == "nameplate" and "i1eff_208_a" in h.fm:
                p208 = max(p208, float(h.fm["i1eff_208_a"]) * 208 / 1000)
            m_w, m_s = p_set / (p_wall * ef), p_set / (p_thick * ef)
            route_key = h.fm["route_key"]
            p_ev = p_set
            underpowered = need > h.fm["p_max_w"]
            p_avail = p_set
        phases = int(h.tags.get("phases", "1"))
        # what the machine's circuit must carry, as a continuous load (NEC 210.19/210.20: 125 %). A welder sized by
        # its nameplate I1eff counts at 100 % (NEC 630.11 compares I1eff with the conductor ampacity directly).
        welder_nameplate = (not laser) and ARC_RULE == "nameplate" and "i1eff_208_a" in h.fm
        p_wall = (p208 / 1.25 if welder_nameplate else p208) + (0.0 if aux_on_120(p120) else p120)
        if phases == 3 or p_wall > NEW208_MAX_KW:
            circ = opts["FW-NEW3PH"]
        elif p_wall > CIRCUIT_208_KW:
            circ = opts["FW-NEW208"]
        else:
            circ = opts["FW-1PA35"]
        feasible = True
        if mode == "atom":
            # the source on one 231 V phase (or a 400 V three-phase source), the rest on the other phases; only
            # worth it where the building would need a new circuit
            fits = (h.tags.get("v400") == "1") if phases == 3 else (p208 * 208 / 231 <= ATOM_PANEL_KW)
            feasible = fits and circ.option_id != "FW-1PA35"
            circ = opts["FW-ATOMPANEL"]
        fac_rows = [circ, opts["FW-EXHAUST"]]
        if need_new120(p120):
            fac_rows.append(opts["FW-NEW120"])
        fac = tri_sum(fac_rows) + fe_cost
        total = mach + fac
        lead = np.max([[float(x.lead_weeks_low), float(x.lead_weeks_expected), float(x.lead_weeks_high)]
                       for x in lead_rows + fac_rows], axis=0)
        fac_lead = np.max([[float(x.lead_weeks_low), float(x.lead_weeks_expected), float(x.lead_weeks_high)]
                           for x in fac_rows], axis=0)
        build_wk = build_h / HOURS_PER_WEEK * np.array(BUILD_SPREAD)
        # parts are built as they arrive (list schedule at HOURS_PER_WEEK); the machine can't run before the
        # facility work is done; then commissioning and approvals
        weeks = np.maximum(sched, fac_lead) + comm + appr_wk + share_wk
        weeks_sum = lead + build_wk + comm + appr_wk + share_wk   # the plain sum, for comparison
        # density
        atm = e.fm["atmosphere"]
        look = evidence_lookup(ev, route_key, ac, p_ev, "local" if atm == "local" else "inert")
        if look is None:
            dens, sd, lvl, refs, basis, atm_specific = 95.0, 3.0, "none", "", "no evidence row (estimate)", False
        else:
            dens, sd, lvl, refs, basis, atm_specific = look
        if m_w < 1.0:
            dens = min(dens, 99.0 - 8.0 * (1.0 - m_w))
            sd = max(sd, 2.0)
        elif m_w < 1.3:
            dens -= 1.5 * (1.3 - m_w)
        shift = (ATM_LASER if laser else ATM_ARC)[atm][0 if ac == "cu_alloy" else 1]
        if not atm_specific:      # rows for one atmosphere already include it
            dens += shift
        if d.fm.get("diy"):
            dens -= 0.2
        if f.fm.get("diy"):
            dens -= 0.1
        dens = min(dens, 99.9)
        p_dense = 1 - norm_cdf((DENSE - dens) / sd)
        # risk
        mult, why = 1.0, []

        def mul(x, tag):
            nonlocal mult
            mult *= x
            why.append(f"{tag} x{x:g}")
        if h.fm.get("used"):
            mul(M_USED, "used source")
        if d.fm.get("diy"):
            mul(M_DIY_HEAD, "lab-made head")
        if f.fm.get("diy"):
            mul(M_DIY_FEEDER, "lab-built feeder")
        if laser and wavelength == "ir":
            mul(M_BACKREFL[("laser_ir", ac, bool(h.fm.get("anti_hr")))], "IR back reflection")
        elif laser:
            mul(M_SHORTWAVE, "back reflection")
            mul(M_SUPPLY_BLUE_GREEN, "source supply")
        if m.fm.get("shared"):
            mul(M_ROBOT_SHARED, "shared robot")
            if powder:
                mul(M_ROBOT_POWDER, "powder on the arm")
        if not laser and ARC_RULE == "process" and circ.option_id == "FW-1PA35" and \
                float(h.fm.get("i1eff_208_a", 0)) > 20:
            mul(M_ARC_PROCESS_RULE, "welder nameplate above 20 A")
        if circ.option_id == "FW-ATOMPANEL":
            mul(M_ATOM, "atomizer panel")
        elif circ.option_id != "FW-1PA35":
            mul(M_FACILITY, "new circuit")
        elif p_wall > 0.9 * CIRCUIT_208_KW:
            mul(M_CIRCUIT_TIGHT, "circuit within 10 %")
        if m_s < 1.0:
            mul(M_START, "can't fuse a thick plate")
        if laser:
            mul(M_LSO, "LSO")
        if powder or laser:
            mul(M_FIELD, "field evaluation")
        if e.fm.get("gloves"):
            if laser:
                mul(M_GLOVEBOX_LASER, "laser in a glovebox")
            else:
                mul(M_GLOVEBOX_ARC, "arc in a glovebox")
        if m.option_id == "M-CNCCONV":
            mul(M_CNC, "CNC conversion")
        if m.option_id == "M-PRECSTAGE" and d.fm.get("mass_kg", 0) > 3:
            mul(M_STAGE_HEAVY, "heavy head on stages")
        heat_kw = (p208 - p_avail / 1000) if laser and h.tags.get("cool") == "water" else 0.0
        if c.option_id == "C-PHX" and heat_kw > c.fm["capacity_kw"]:
            mul(M_COOL_CAP, "cooling above 5.6 kW")
        p_sched = tri_cdf(2 * weeks[1], *weeks)
        risk = 1 - p_dense * p_sched * mult
        r.update(dict(cost_machine_low=mach[0], cost_machine_exp=mach[1], cost_machine_high=mach[2],
                      cost_facility_low=fac[0], cost_facility_exp=fac[1], cost_facility_high=fac[2],
                      cost_low=total[0], cost_exp=total[1], cost_high=total[2],
                      weeks_low=weeks[0], weeks_exp=weeks[1], weeks_high=weeks[2], weeks_sum_exp=weeks_sum[1],
                      build_end_weeks=sched[1], facility_lead_weeks=fac_lead[1],
                      density=dens, density_sd=sd, evidence=lvl, p_dense=p_dense, p_sched=p_sched,
                      risk=risk, risk_factors="; ".join(why), circuit=circ.option_id, p208_kw=p208,
                      p_wall_kw=p_wall,
                      p120_kw=p120, process_power_w=p_avail, margin_wall=m_w, margin_thick=m_s,
                      underpowered=underpowered, route_key=route_key, evidence_refs=refs,
                      lead_weeks=lead[1], build_hours=build_h, commission_weeks=comm[1],
                      approval_weeks=appr_wk[1]))
        r["feasible"] = feasible
        res[ac] = r
    if not any(r["feasible"] for r in res.values()):
        return None
    return res


def schedule_end(rows, i, hours_per_week=None):
    """Week the build ends: tasks start when their part arrives (lead low/expected/high = i) and use
    hours_per_week of student time one after another, earliest arrival first. Parts with no build hours still
    have to arrive before the machine is finished."""
    hpw = hours_per_week or HOURS_PER_WEEK
    keys = ("lead_weeks_low", "lead_weeks_expected", "lead_weeks_high")
    tasks = sorted((float(getattr(r, keys[i])), float(r.build_hours) * BUILD_SPREAD[i]) for r in rows)
    t = 0.0
    for lead, hrs in tasks:
        if hrs > 0:
            t = max(t, lead) + hrs / hpw
    return max(t, max(l for l, _ in tasks))


def pareto_mask(obj):
    """obj: (n, k) array, all to minimize. Returns a boolean mask of the non-dominated rows."""
    n = obj.shape[0]
    order = np.lexsort(obj.T[::-1])
    mask = np.zeros(n, bool)
    front = []
    for i in order:
        oi = obj[i]
        dominated = False
        for j in front:
            oj = obj[j]
            if np.all(oj <= oi) and np.any(oj < oi):
                dominated = True
                break
        if not dominated:
            front = [j for j in front if not (np.all(oi <= obj[j]) and np.any(oi < obj[j]))]
            front.append(i)
    mask[front] = True
    return mask


def run(args):
    opts, A = load_options()
    ev = load_evidence()
    mp = load_meltpool()
    rows, gate_fail, n_total, n_incompat = [], {}, 0, 0
    for h in A["heat_source"]:
        for f in A["feed"]:
            for d in A["head"]:
                for m in A["motion"]:
                    for e in A["enclosure"]:
                        for c in A["cooling"]:
                            ok, why = compatible(h, f, d, m, e, c)
                            if not ok:
                                n_incompat += len(A["safety"]) * len(A["preheat"])
                                continue
                            for s in A["safety"]:
                                if "robot" in s.fm.get("covers", []) and m.fm["kind"] != "robot":
                                    n_incompat += len(A["preheat"])   # a robot kit with no robot
                                    continue
                                passed, fails = safety_gate(h, m, e, s)
                                for p in A["preheat"]:
                                    n_total += 1
                                    if not passed:
                                        for fl in fails:
                                            gate_fail[fl.split(" ")[0]] = gate_fail.get(fl.split(" ")[0], 0) + 1
                                        continue
                                    cfg = (h, f, d, m, e, c, s, p)
                                    for mode in ("building", "atom"):
                                        res = evaluate(cfg, opts, ev, mp, mode)
                                        if res is None:
                                            continue
                                        rows.append(row_of(cfg, res, mode))
    df = pd.DataFrame(rows)
    df["gradient_capable"] = df.powder_fed & (df.n_feeders >= 2)
    df["pure_cu_capable"] = (df.density_pure_cu >= DENSE) & (df.p_dense_pure_cu >= 0.5)
    return finish_run(args, df, opts, n_total, n_incompat, gate_fail)


def row_of(cfg, res, mode):
    h, f, d, m, e, c, s, p = cfg
    base = dict(config="/".join(short(x.option_id) for x in cfg) + ("@ATOM" if mode == "atom" else ""),
                circuit_mode=mode, heat_source=h.option_id, feed=f.option_id, head=d.option_id,
                motion=m.option_id, enclosure=e.option_id, cooling=c.option_id,
                safety=s.option_id, preheat=p.option_id,
                family=h.tags["family"], powder_fed=f.option_id in POWDER_FEEDS,
                n_feeders=int(f.fm.get("n_feeders", 0)),
                small_lot=f.fm.get("small_lot", ""),
                atmosphere=e.fm["atmosphere"])
    for ac, r in res.items():
        for k, v in r.items():
            base[f"{k}_{ac}"] = v
    return base


def finish_run(args, df, opts, n_total, n_incompat, gate_fail):
    OUT.mkdir(parents=True, exist_ok=True)
    IMG.mkdir(exist_ok=True)
    bld = df.circuit_mode == "building"
    stats = dict(enumerated=int(n_total + n_incompat), incompatible=int(n_incompat), checked=int(n_total),
                 safety_pass=int(bld.sum()), safety_fail=int(n_total - bld.sum()), gate_fail_counts=gate_fail,
                 atomizer_panel_variants=int((~bld).sum()))
    goals = {
        "goal1_cu_alloy": ("cu_alloy", df.feasible_cu_alloy.values),
        "goal2_pure_cu": ("pure_cu", df.feasible_pure_cu.values),
        "goal3_powder_gradient": ("cu_alloy", (df.gradient_capable & df.feasible_cu_alloy).values),
    }
    fronts, picks = {}, {}
    for g, (ac, elig) in goals.items():
        sub = df[elig].copy()
        obj = np.c_[np.round(sub[f"cost_exp_{ac}"] / 500.0), np.round(sub[f"weeks_exp_{ac}"] / 0.25),
                    np.round(sub[f"risk_{ac}"] / 0.01), -np.round(sub[f"density_{ac}"] / 0.05)]
        # one representative per rounded objective vector (the cheapest exact cost)
        sub["_key"] = [tuple(x) for x in obj]
        sub = sub.sort_values(f"cost_exp_{ac}").drop_duplicates("_key")
        obj = np.array(list(sub["_key"]), float)
        mask = pareto_mask(obj)
        fr = sub[mask].drop(columns="_key").sort_values(f"cost_exp_{ac}")
        fronts[g] = (ac, fr)
        cols = front_columns(ac)
        fr[cols].to_csv(OUT / f"front_{g}.csv", index=False, float_format="%.4g")
        picks[g] = choose(df[elig], ac, args.max_risk)
    if not args.out:
        df.to_csv(OUT / "all_configs.csv.gz", index=False, float_format="%.4g", compression={"method": "gzip", "mtime": 0})
    summary = dict(stats=stats, max_risk_for_pick=args.max_risk, arc_rule=ARC_RULE, aux_rule=AUX_RULE,
                   hours_per_week=HOURS_PER_WEEK,
                   front_sizes={g: int(len(fr)) for g, (ac, fr) in fronts.items()},
                   picks={g: pick_dict(p, goals[g][0]) for g, p in picks.items()})
    # extra reference points
    ref = {}
    for g, (ac, elig) in goals.items():
        sub = df[elig]
        dense = sub[sub[f"density_{ac}"] >= DENSE]
        if len(dense):
            ref[f"{g}_cheapest_dense_any_risk"] = pick_dict(dense.sort_values(f"cost_exp_{ac}").iloc[0], ac)
            ref[f"{g}_lowest_risk"] = pick_dict(sub.sort_values([f"risk_{ac}", f"cost_exp_{ac}"]).iloc[0], ac)
            ref[f"{g}_fastest_dense"] = pick_dict(dense.sort_values([f"weeks_exp_{ac}", f"cost_exp_{ac}"]).iloc[0],
                                                  ac)
    # pure Cu from 99.9 % powder (arc walls use Cu1897/CuAg1-type wire)
    sub = df[df.powder_fed & (df.density_pure_cu >= DENSE) & df.feasible_pure_cu]
    if len(sub):
        ref["goal2_pure_cu_cheapest_powder_fed"] = pick_dict(sub.sort_values("cost_exp_pure_cu").iloc[0], "pure_cu")
    sub = df[df.powder_fed & (df.density_cu_alloy >= DENSE) & df.feasible_cu_alloy]
    if len(sub):
        ref["goal3_cheapest_powder_fed_any_feeders"] = pick_dict(sub.sort_values("cost_exp_cu_alloy").iloc[0],
                                                                 "cu_alloy")
    summary["reference_points"] = ref
    # the lowest-risk dense configuration that costs at most ALT_BUDGET more than each pick
    alt = {}
    for g, (ac, elig) in goals.items():
        p = picks[g]
        if p is None:
            continue
        sub = df[elig]
        sub = sub[(sub[f"density_{ac}"] >= DENSE) & (sub[f"cost_exp_{ac}"] <= p[f"cost_exp_{ac}"] + ALT_BUDGET)]
        best = sub.sort_values([f"risk_{ac}", f"cost_exp_{ac}"]).iloc[0]
        if best.config != p.config:
            alt[g] = pick_dict(best, ac)
    summary["alternatives"] = alt
    summary["alternative_budget"] = ALT_BUDGET
    # the cheapest dense, low-risk configuration that needs no new building circuit (1PA-3,5 or the atomizer panel)
    nnc = {}
    for g, (ac, elig) in goals.items():
        sub = df[elig]
        sub = sub[sub[f"circuit_{ac}"].isin(["FW-1PA35", "FW-ATOMPANEL"]) & (sub[f"density_{ac}"] >= DENSE)]
        ok = sub[sub[f"risk_{ac}"] <= args.max_risk]
        best = (ok if len(ok) else sub).sort_values(f"cost_exp_{ac}")
        nnc[g] = pick_dict(best.iloc[0], ac) if len(best) else None
    summary["no_new_circuit"] = nnc
    # the design worker's CuDED-1 (custom-ded/design/architecture.md): 1 kW water-cooled fiber laser, Chinese coaxial
    # head, two feeders, ballscrew XY + Z, made Class 1 box, chilled-water loop, 400 C heater
    refc = {}
    for name, cfg in CUDED1.items():
        sub = df[(df.config == cfg) & df.feasible_cu_alloy]
        if len(sub):
            refc[name] = pick_dict(sub.iloc[0], "cu_alloy")
    summary["reference_configs"] = refc
    # two students: build hours at 40 h/week instead of 20 (expected weeks only)
    for g, p in summary["picks"].items():
        if p:
            ac = goals[g][0]
            rows_ = machine_rows(picks[g], opts)
            fac = [opts[p["circuit"]], opts["FW-EXHAUST"]] + ([opts["FW-NEW120"]] if need_new120(p["p120_kw"])
                                                             else [])
            fac_lead = max(float(x.lead_weeks_expected) for x in fac)
            s1, s2 = schedule_end(rows_, 1), schedule_end(rows_, 1, 2 * HOURS_PER_WEEK)
            p["weeks_exp_two_students"] = p["weeks_exp"] - (max(s1, fac_lead) - max(s2, fac_lead))
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=float))
    option_frequency(df, fronts, opts)
    gate_table(stats)
    if args.out:
        return
    figures(df, fronts, picks, args)
    plans = {g: plan_for(p, goals[g][0], opts, g) for g, p in picks.items() if p is not None}
    refs = {name: df[(df.config == cfg) & df.feasible_cu_alloy] for name, cfg in CUDED1.items()}
    readme_blocks(fronts, picks, summary, opts, plans, refs={k: v.iloc[0] for k, v in refs.items() if len(v)})
    pareto_readme(opts)
    print(json.dumps(dict(stats=stats, front_sizes=summary["front_sizes"],
                          picks={g: (p["config"] if p else None) for g, p in summary["picks"].items()}), indent=1))


def front_columns(ac):
    keep = ["config", "heat_source", "feed", "head", "motion", "enclosure", "cooling", "safety", "preheat",
            "powder_fed", "n_feeders", "gradient_capable", "pure_cu_capable", "small_lot", "atmosphere"]
    per = ["cost_low", "cost_exp", "cost_high", "cost_machine_exp", "cost_facility_exp", "weeks_low", "weeks_exp",
           "weeks_high", "weeks_sum_exp", "build_end_weeks", "density", "density_sd", "evidence", "p_dense", "p_sched", "risk", "risk_factors",
           "circuit", "p208_kw", "p120_kw", "p_wall_kw", "process_power_w", "margin_wall", "margin_thick",
           "route_key",
           "evidence_refs", "lead_weeks", "build_hours", "commission_weeks", "approval_weeks"]
    other = "pure_cu" if ac == "cu_alloy" else "cu_alloy"
    return keep + [f"{k}_{ac}" for k in per] + [f"density_{other}", f"risk_{other}"]


def choose(sub, ac, max_risk):
    ok = sub[(sub[f"density_{ac}"] >= DENSE) & (sub[f"risk_{ac}"] <= max_risk)]
    if ok.empty:
        return None
    return ok.sort_values([f"cost_exp_{ac}", f"weeks_exp_{ac}", f"risk_{ac}"]).iloc[0]


def pick_dict(p, ac):
    if p is None:
        return None
    keys = ["config", "heat_source", "feed", "head", "motion", "enclosure", "cooling", "safety", "preheat",
            "powder_fed", "n_feeders", "gradient_capable", "pure_cu_capable"]
    d = {k: (p[k].item() if hasattr(p[k], "item") else p[k]) for k in keys}
    for k in ["cost_low", "cost_exp", "cost_high", "cost_machine_low", "cost_machine_exp", "cost_machine_high",
              "cost_facility_low", "cost_facility_exp", "cost_facility_high", "weeks_low", "weeks_exp",
              "weeks_high", "density", "risk", "p_dense", "p_sched", "circuit", "p208_kw", "p120_kw", "p_wall_kw",
              "process_power_w", "margin_wall", "margin_thick", "risk_factors", "evidence", "build_hours",
              "lead_weeks", "commission_weeks", "approval_weeks", "weeks_sum_exp", "build_end_weeks",
              "facility_lead_weeks"]:
        v = p[f"{k}_{ac}"]
        d[k] = v.item() if hasattr(v, "item") else v
    other = "pure_cu" if ac == "cu_alloy" else "cu_alloy"
    d[f"density_{other}"] = float(p[f"density_{other}"])
    d[f"risk_{other}"] = float(p[f"risk_{other}"])
    return d


def option_frequency(df, fronts, opts):
    rows = []
    for oid, o in opts.items():
        if o.area in ("derived", "facility", "approval"):
            continue
        col = {"heat_source": "heat_source", "feed": "feed", "head": "head", "motion": "motion",
               "enclosure": "enclosure", "cooling": "cooling", "safety": "safety", "preheat": "preheat"}[o.area]
        r = dict(option_id=oid, area=o.area, label=o.label, cost_expected=o.cost_expected,
                 in_safe_configs=int(((df[col] == oid) & (df.circuit_mode == "building")).sum()))
        for g, (ac, fr) in fronts.items():
            r[f"on_{g}"] = int((fr[col] == oid).sum())
            sub = df[(df[col] == oid) & df[f"feasible_{ac}"] &
                     (df.gradient_capable if g == "goal3_powder_gradient" else True)]
            r[f"best_risk_{g}"] = float(sub[f"risk_{ac}"].min()) if len(sub) else np.nan
            r[f"best_density_{g}"] = float(sub[f"density_{ac}"].max()) if len(sub) else np.nan
            r[f"cheapest_dense_{g}"] = float(sub[sub[f"density_{ac}"] >= DENSE][f"cost_exp_{ac}"].min()) \
                if len(sub[sub[f"density_{ac}"] >= DENSE]) else np.nan
        rows.append(r)
    pd.DataFrame(rows).to_csv(OUT / "option_frequency.csv", index=False, float_format="%.4g")


def gate_table(stats):
    with open(OUT / "gate_failures.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rule", "configurations_failing"])
        for k, v in sorted(stats["gate_fail_counts"].items()):
            w.writerow([k, v])


# ---------------------------------------------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------------------------------------------
GOAL_TITLE = {"goal1_cu_alloy": "Goal 1: dense Cu-alloy (NAB) wall",
              "goal2_pure_cu": "Goal 2: dense pure-Cu wall",
              "goal3_powder_gradient": "Goal 3: powder-fed, 2+ feeders (gradients)"}


def label_of(row):
    h = short(row.heat_source)
    return f"{h} / {short(row.enclosure)}"


def figures(df, fronts, picks, args):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter, NullLocator
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "text.color": "#191919", "axes.labelcolor": "#191919", "xtick.color": "#191919",
                         "ytick.color": "#191919"})
    ticks = [20, 30, 40, 60, 100, 150, 200, 300, 400, 600]

    def kfmt(ax, axis):
        a = ax.yaxis if axis == "y" else ax.xaxis
        a.set_major_locator(FixedLocator(ticks))
        a.set_major_formatter(FuncFormatter(lambda v, _: f"${v:g}k"))
        a.set_minor_locator(NullLocator())
        a.set_minor_formatter(NullFormatter())
    # sequential palette for density, light (low) to dark (high); gray cloud for all safe configurations
    cmap = LinearSegmentedColormap.from_list("dens", ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"])
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.6), sharey=False)
    for ax, (g, (ac, fr)) in zip(axes, fronts.items()):
        sub = df[df[f"feasible_{ac}"] & (df.gradient_capable if g == "goal3_powder_gradient" else True)]
        ax.scatter(sub[f"weeks_exp_{ac}"], sub[f"cost_exp_{ac}"] / 1000, s=4, c="#d0d0d0", alpha=0.35,
                   linewidths=0, rasterized=True, label="all safe configurations")
        sc = ax.scatter(fr[f"weeks_exp_{ac}"], fr[f"cost_exp_{ac}"] / 1000, s=20 + 160 * (1 - fr[f"risk_{ac}"]),
                        c=fr[f"density_{ac}"].clip(95, 99.9), cmap=cmap, vmin=95, vmax=99.9,
                        edgecolors="#ffffff", linewidths=0.8, label="Pareto front (bigger = lower risk)")
        pk = picks[g]
        if pk is not None:
            ax.scatter([pk[f"weeks_exp_{ac}"]], [pk[f"cost_exp_{ac}"] / 1000], marker="*", s=380, c="#f47230",
                       edgecolors="white", linewidths=1.0, zorder=5, label="pick")
            ax.annotate("pick: " + label_of(pk), (pk[f"weeks_exp_{ac}"], pk[f"cost_exp_{ac}"] / 1000),
                        xytext=(14, -4), textcoords="offset points", fontsize=9, color="#191919",
                        va="center")
        ax.set_title(GOAL_TITLE[g], fontsize=11, loc="left")
        ax.set_xlabel("Weeks to first wall (expected)")
        ax.set_ylabel("Cost with facility work, expected")
        ax.set_yscale("log")
        lo = 0.85 * sub[f"cost_exp_{ac}"].min() / 1000
        hi = 1.15 * sub[f"cost_exp_{ac}"].max() / 1000
        ax.set_ylim(lo, hi)
        kfmt(ax, "y")
        ax.grid(True, which="major", color="#eeeeee", linewidth=0.8)
        ax.set_axisbelow(True)
    cb = fig.colorbar(sc, ax=axes, shrink=0.85, pad=0.01)
    cb.set_label("Expected relative density (%)")
    axes[0].legend(loc="upper right", fontsize=8, frameon=False)
    fig.savefig(IMG / "cost_vs_weeks_fronts.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    # risk vs cost for goal 1 and 3 fronts, labeled
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2))
    for ax, (g, (ac, fr)) in zip(axes, fronts.items()):
        sc = ax.scatter(fr[f"cost_exp_{ac}"] / 1000, fr[f"risk_{ac}"], c=fr[f"density_{ac}"].clip(95, 99.9),
                        cmap=cmap, vmin=95, vmax=99.9, s=40, edgecolors="#ffffff", linewidths=0.8)
        ax.axhline(args.max_risk, color="#8a8a8a", linewidth=1.0, linestyle="--", zorder=0)
        ax.text(0.99, args.max_risk + 0.015, f"risk ceiling for the pick ({args.max_risk:g})", ha="right",
                va="bottom", fontsize=8, color="#5a5a5a", transform=ax.get_yaxis_transform())
        # label three points only: the cheapest, the pick and the lowest risk
        pk = picks[g]
        marks = [("cheapest", fr.sort_values(f"cost_exp_{ac}").iloc[0], 10),
                 ("lowest risk", fr.sort_values([f"risk_{ac}", f"cost_exp_{ac}"]).iloc[0], -16)]
        if pk is not None:
            ax.scatter([pk[f"cost_exp_{ac}"] / 1000], [pk[f"risk_{ac}"]], marker="*", s=300, c="#f47230",
                       edgecolors="white", linewidths=1.0, zorder=5)
            marks.insert(0, ("pick", pk, -18))
        x0, x1 = np.log10(0.85 * fr[f"cost_exp_{ac}"].min()), np.log10(1.3 * fr[f"cost_exp_{ac}"].max())
        seen = set()
        for name, r, dy in marks:
            if r.config in seen:
                continue
            seen.add(r.config)
            right = (np.log10(r[f"cost_exp_{ac}"]) - x0) / (x1 - x0) > 0.6
            ax.annotate(f"{name}: {label_of(r)}", (r[f"cost_exp_{ac}"] / 1000, r[f"risk_{ac}"]),
                        xytext=(-6 if right else 6, dy), textcoords="offset points", fontsize=8,
                        color="#191919", ha="right" if right else "left")
        ax.set_xscale("log")
        ax.set_xlim(0.85 * fr[f"cost_exp_{ac}"].min() / 1000, 1.3 * fr[f"cost_exp_{ac}"].max() / 1000)
        kfmt(ax, "x")
        ax.set_xlabel("Cost with facility work, expected")
        ax.set_ylabel("Risk: not 99 % dense within 2x the weeks")
        ax.set_ylim(0, 1)
        ax.set_title(GOAL_TITLE[g], fontsize=11, loc="left")
        ax.grid(True, color="#eeeeee", linewidth=0.8)
        ax.set_axisbelow(True)
    cb = fig.colorbar(sc, ax=axes, shrink=0.85, pad=0.01)
    cb.set_label("Expected relative density (%)")
    fig.savefig(IMG / "risk_vs_cost_fronts.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------------------------------------------
# README blocks (written between <!-- BEGIN name --> / <!-- END name --> markers)
# ---------------------------------------------------------------------------------------------------------------
def r500(x):
    return int(500 * round(float(x) / 500.0))


def money(x):
    x = float(x)
    return f"${r500(x):,}" if x >= 1000 else f"${x:,.0f}"


def cfg_words(p, opts):
    parts = [opts[p["heat_source"]].label, opts[p["feed"]].label, opts[p["head"]].label, opts[p["motion"]].label,
             opts[p["enclosure"]].label, opts[p["cooling"]].label, opts[p["preheat"]].label]
    return "; ".join(parts)


def front_table(fr, ac, opts, n=25):
    lines = ["| # | Configuration (heat source / feed / head / motion / enclosure / cooling / safety / preheat) | "
             "Cost, expected (low-high) | Machine / facility + approvals, expected | Weeks, expected (low-high) | "
             "Density, % | Risk | Circuit | Powder / feeders |",
             "|---|---|---|---|---|---|---|---|---|"]
    fr = fr.sort_values(f"cost_exp_{ac}").head(n)
    for i, (_, r) in enumerate(fr.iterrows(), 1):
        lines.append(front_row(i, r, ac))
    return "\n".join(lines)


def front_row(label, r, ac):
    return (f"| {label} | `{r.config}` | {money(r[f'cost_exp_{ac}'])} ({money(r[f'cost_low_{ac}'])}-"
            f"{money(r[f'cost_high_{ac}'])}) | {money(r[f'cost_machine_exp_{ac}'])} / "
            f"{money(r[f'cost_facility_exp_{ac}'])} | {r[f'weeks_exp_{ac}']:.1f} ({r[f'weeks_low_{ac}']:.1f}-"
            f"{r[f'weeks_high_{ac}']:.1f}) | {r[f'density_{ac}']:.1f} | {r[f'risk_{ac}']:.2f} | "
            f"{r[f'circuit_{ac}'].replace('FW-', '')} | {'yes, ' + str(r.n_feeders) if r.powder_fed else 'no (wire)'} |")


def replace_block(text, name, body):
    pat = re.compile(rf"(<!-- BEGIN {name} -->)(.*?)(<!-- END {name} -->)", re.S)
    if not pat.search(text):
        return text
    return pat.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(3)}", text)


def machine_rows(p, opts):
    ids = [p[k] for k in ["heat_source", "feed", "head", "motion", "enclosure", "cooling", "safety", "preheat"]]
    powder = bool(p["powder_fed"])
    der = ["X-CONTROLS", "X-GAS", "X-CONS-POWDER" if powder else "X-CONS-WIRE"]
    if powder:
        der.append("X-POWDER")
    if opts[p["heat_source"]].tags.get("route") in ("blue", "green"):
        der.append("X-EYEWEAR-VIS")
    return [opts[o] for o in ids + der]


def plan_for(p, ac, opts, g):
    """Order list and a week-by-week plan for a pick. Build hours are scheduled at HOURS_PER_WEEK on the parts
    that have arrived (expected lead), longest-lead parts first; then commissioning and approvals."""
    ids = [p[k] for k in ["heat_source", "feed", "head", "motion", "enclosure", "cooling", "safety", "preheat"]]
    powder = bool(p["powder_fed"])
    laser = opts[p["heat_source"]].tags["family"] == "laser"
    der = ["X-CONTROLS", "X-GAS", "X-CONS-POWDER" if powder else "X-CONS-WIRE"]
    if powder:
        der.append("X-POWDER")
    if opts[p["heat_source"]].tags.get("route") in ("blue", "green"):
        der.append("X-EYEWEAR-VIS")
    fac = [p[f"circuit_{ac}"], "FW-EXHAUST"]
    if need_new120(p[f"p120_kw_{ac}"]):
        fac.append("FW-NEW120")
    order = []
    for oid in ids + der + fac + ["AP-FIELDEVAL"]:
        o = opts[oid]
        if o.cost_high == 0 and o.build_hours == 0:
            continue
        order.append(dict(line=oid, item=o.label, cost_low=o.cost_low, cost_expected=o.cost_expected,
                          cost_high=o.cost_high, lead_weeks_expected=o.lead_weeks_expected,
                          build_hours=o.build_hours, status=o.status, source=o.source_url))
    pd.DataFrame(order).to_csv(OUT / f"order_list_{g}.csv", index=False)
    # schedule
    tasks = sorted([(float(opts[oid].lead_weeks_expected), float(opts[oid].build_hours), opts[oid].label, oid)
                    for oid in ids + der if opts[oid].build_hours > 0])
    week, plan, left = 0, [], [[lw, bh, lab, oid] for lw, bh, lab, oid in tasks]
    lead_all = max(float(opts[oid].lead_weeks_expected) for oid in ids + der + fac)
    plan.append(("Day 0", "Order everything in the order list; Facilities requests for "
                    f"{', '.join(fac)}; first contacts with the LSO (if laser), EHS and the Fire Marshal."))
    while any(t[1] > 1e-9 for t in left) and week < 200:
        week += 1
        hours, done = HOURS_PER_WEEK, []
        for t in left:
            # week N runs from N-1 to N weeks after the orders; a part with lead L arrives at the end of week L
            if t[1] <= 1e-9 or t[0] > week - 1:
                continue
            use = min(hours, t[1])
            t[1] -= use
            hours -= use
            done.append(f"{t[3]} ({use:.0f} h{', done' if t[1] <= 1e-9 else ''})")
            if hours <= 1e-9:
                break
        if not done:
            done = ["waiting for parts: CAD, wiring diagrams, SOPs, G-code and the parameter plan"]
        plan.append((week, "; ".join(done)))
    # the same times as the weeks score: max(build end, facility lead) + commissioning + approvals (+ sharing)
    end_t = max(float(p[f"build_end_weeks_{ac}"]), float(p[f"facility_lead_weeks_{ac}"]), lead_all)
    comm, ap = float(p[f"commission_weeks_{ac}"]), float(p[f"approval_weeks_{ac}"])

    def span(a, b):
        lo = math.floor(a + 1e-9) + 1
        hi = max(lo, math.ceil(b - 1e-9))
        return f"{lo}-{hi}" if hi > lo else f"{lo}"

    plan.append((span(end_t, end_t + comm),
                 "Commissioning: dry runs, gas and interlock checks, bead-on-plate on steel, single tracks over a "
                 "power-speed grid, then 3-5 layer walls; density by Archimedes and a polished section"))
    plan.append((span(end_t + comm, end_t + comm + ap),
                 "Approvals after the build (" + ("LSO review, field evaluation" if laser or powder
                                                  else "EHS review; field evaluation if the Fire Marshal asks")
                 + f"); first test wall for the record at week {float(p[f'weeks_exp_{ac}']):.1f}"))
    return dict(order=order, plan=plan)


def plan_md(pl):
    lines = ["| Line | Item | Cost, expected (low-high) | Lead, weeks | Build h | Status |", "|---|---|---|---|---|---|"]
    for o in pl["order"]:
        lines.append(f"| {o['line']} | {o['item']} | {money(o['cost_expected'])} ({money(o['cost_low'])}-"
                     f"{money(o['cost_high'])}) | {o['lead_weeks_expected']:g} | {o['build_hours']:g} | {o['status']} |")
    lines += ["", "| Week | What happens |", "|---|---|"]
    for w, txt in pl["plan"]:
        lines.append(f"| {w} | {txt} |")
    return "\n".join(lines)


AREA_TITLE = {"heat_source": "Heat source", "feed": "Feed", "head": "Head", "motion": "Motion",
              "enclosure": "Enclosure and atmosphere", "cooling": "Cooling", "safety": "Safety and controls",
              "preheat": "Preheat"}


def pareto_readme(opts):
    """Per-area option tables for custom-ded/pareto/README.md (between markers)."""
    fq = pd.read_csv(OUT / "option_frequency.csv")
    path = HERE.parent / "pareto" / "README.md"
    if not path.exists():
        return
    t = path.read_text()
    for area, title in AREA_TITLE.items():
        sub = fq[fq.area == area]
        lines = ["| Option | Cost, expected (low-high) | Lead, weeks | Build h | Wall kW | Status | Safe configs | "
                 "On fronts, goal 1 / 2 / 3 | Best density, goal 1 / 2 | Least risk, goal 1 / 2 / 3 | "
                 "Cheapest dense config, goal 1 / 2 / 3 |",
                 "|---|---|---|---|---|---|---|---|---|---|---|"]
        for _, r in sub.iterrows():
            o = opts[r.option_id]

            def f1(x):
                return "-" if pd.isna(x) else f"{x:.1f}"

            def f2(x):
                return "-" if pd.isna(x) else f"{x:.2f}"

            def fm(x):
                return "-" if pd.isna(x) else money(x)
            if not pd.isna(o.wall_kw):
                wk = f"{o.wall_kw:g}"
            elif "i1eff_208_a" in o.fm:
                wk = f"{float(o.fm['i1eff_208_a']) * 0.208:.1f} (nameplate)"
            elif o.tags.get("phases") == "3":
                wk = "3-phase"
            else:
                wk = ""
            lines.append(
                f"| **{r.option_id}** {o.label} | {money(o.cost_expected)} ({money(o.cost_low)}-{money(o.cost_high)}) "
                f"| {o.lead_weeks_expected:g} | {o.build_hours:g} | {wk} | {o.status} | {r.in_safe_configs} | "
                f"{r.on_goal1_cu_alloy} / {r.on_goal2_pure_cu} / {r.on_goal3_powder_gradient} | "
                f"{f1(r.best_density_goal1_cu_alloy)} / {f1(r.best_density_goal2_pure_cu)} | "
                f"{f2(r.best_risk_goal1_cu_alloy)} / {f2(r.best_risk_goal2_pure_cu)} / "
                f"{f2(r.best_risk_goal3_powder_gradient)} | {fm(r.cheapest_dense_goal1_cu_alloy)} / "
                f"{fm(r.cheapest_dense_goal2_pure_cu)} / {fm(r.cheapest_dense_goal3_powder_gradient)} |")
        t = replace_block(t, f"area-{area}", "\n".join(lines))
    path.write_text(t)


NICE = {"S-ARC": "arc safety kit", "S-LASER": "Class 1 laser kit", "S-ARC-ROBOT": "arc and robot safety kit",
        "S-LASER-ROBOT": "Class 1 laser and robot safety kit"}
KEEP_CAPS = {"Chinese", "Western", "IR", "IPG", "DIY", "JPT", "Fronius", "PTA", "CMT", "TIG", "MIG"}


def nice(opts, oid):
    """Short name of an option: its label up to the first colon, comma or parenthesis, in lower case."""
    if oid in NICE:
        return NICE[oid]
    s = re.split(r":|, | \(", opts[oid].label)[0].strip()
    first = s.split(" ")[0]
    return s if first in KEEP_CAPS or first.isupper() else s[0].lower() + s[1:]


def circuit_words(p, opts, arc_rule="nameplate", aux_rule="shared"):
    c = p["circuit"]
    if c == "FW-1PA35":
        return (f"Runs on circuit 1PA-3,5 ({p['p_wall_kw']:.1f} kW of its {CIRCUIT_208_KW:.1f} kW), with a receptacle "
                "change.")
    if c == "FW-ATOMPANEL":
        three = opts[p["heat_source"]].tags.get("phases") == "3"
        where = "its 400 V three-phase input" if three else \
            f"the source on one 231 V phase ({p['p208_kw'] * 208 / 231:.1f} kVA of {ATOM_PANEL_KW:g})"
        return (f"Runs on a new panel on the atomizer's 30 kVA transformer ({where}), interlocked so the DED and the "
                "atomizer never run together.")
    if c == "FW-NEW3PH":
        three = opts[p["heat_source"]].tags.get("phases") == "3"
        return ("Needs a new three-phase circuit " + ("(the source is three-phase)." if three else
                                                     f"({p['p_wall_kw']:.1f} kW at the wall)."))
    if opts[p["heat_source"]].tags.get("family") == "arc":
        src = (f"the welder's nameplate input, about {p['p208_kw'] / 0.208:.0f} A at 208 V (NEC 630.11)"
               if arc_rule == "nameplate" else f"the welder's draw at the arc setting, {p['p208_kw']:.1f} kW")
    else:
        src = f"the laser's nameplate input, {p['p208_kw']:.1f} kW"
    aux = ("," if aux_rule == "120v" and p["p120_kw"] <= CIRCUIT_120_KW else
           f", plus {p['p120_kw']:.1f} kW for the rest of the machine,")
    return f"Needs a new 208 V circuit: {src}{aux} is over 1PA-3,5's {CIRCUIT_208_KW:.1f} kW (16 A continuous)."


def pick_words(p, opts, words=True):
    parts = [nice(opts, p[k]) for k in ("heat_source", "feed", "head", "motion", "enclosure", "cooling", "safety",
                                         "preheat") if not (p[k].endswith("-NONE") or p[k] == "F-MIGWIRE")]
    head = (", ".join(parts) + f" (`{p['config']}`). ") if words else f"`{p['config']}`. "
    return (head + f"About {money(p['cost_exp'])} expected ({money(p['cost_low'])}-{money(p['cost_high'])}), of "
            f"which {money(p['cost_machine_exp'])} is the machine with 10 % contingency and "
            f"{money(p['cost_facility_exp'])} facility work and approvals; first wall in {p['weeks_exp']:.1f} weeks "
            f"({p['weeks_low']:.1f}-{p['weeks_high']:.1f}); expected density {p['density']:.1f} %; risk "
            f"{p['risk']:.2f}.")


SENSITIVITY = {
    "sensitivity_arc_process": "If Facilities sizes a welder's circuit by its draw at the arc setting the alloy "
                               "needs, not its nameplate",
    "sensitivity_aux_120v": "If the auxiliaries can go on an existing 120 V receptacle",
    "sensitivity_power_best_case": "If both (welder by its draw, auxiliaries on 120 V)",
}


def answer_block(summary, opts):
    sens = {}
    for name in list(SENSITIVITY) + ["sensitivity_two_students"]:
        f = HERE / "out" / name / "summary.json"
        if f.exists():
            sens[name] = json.loads(f.read_text())
    title = {"goal1_cu_alloy": "Cheapest dense Cu-alloy wall (goal 1)",
             "goal2_pure_cu": "Cheapest dense pure-Cu wall (goal 2)",
             "goal3_powder_gradient": "Cheapest powder-fed machine that can print gradients (goal 3)"}
    out = []
    for g, p in summary["picks"].items():
        if p is None:
            out.append(f"- **{title[g]}:** nothing reaches {DENSE:g} % with risk <= {summary['max_risk_for_pick']}.")
            continue
        out.append(f"- **{title[g]}:** {pick_words(p, opts)} "
                   f"{circuit_words(p, opts, summary.get('arc_rule'), summary.get('aux_rule', 'shared'))}")
        out.append("  - What sets the weeks: " + weeks_words(p))
        nn = summary.get("no_new_circuit", {}).get(g)
        if nn and nn["config"] != p["config"]:
            out.append("  - Cheapest dense option with no new building circuit (1PA-3,5 or the atomizer panel): "
                       + pick_words(nn, opts, words=False) + " "
                       + circuit_words(nn, opts, summary.get('arc_rule'), summary.get('aux_rule', 'shared')))
        elif nn is None:
            out.append("  - No dense option runs without a new building circuit (1PA-3,5 or the atomizer panel).")
        a = summary.get("alternatives", {}).get(g)
        if a:
            out.append(f"  - Lowest-risk dense option within {money(summary['alternative_budget'])} of it: "
                       + pick_words(a, opts, words=False))
        shown = [(p["config"], round(p["cost_exp"]))]
        for name, what in SENSITIVITY.items():
            ss = sens.get(name, {})
            s = ss.get("picks", {}).get(g)
            if s and (s["config"], round(s["cost_exp"])) not in shown:
                shown.append((s["config"], round(s["cost_exp"])))
                out.append(f"  - {what}: " + pick_words(s, opts, words=False) + " "
                           + circuit_words(s, opts, ss.get("arc_rule"), ss.get("aux_rule", "shared")))
        s = sens.get("sensitivity_two_students", {}).get("picks", {}).get(g)
        if s:
            same = s["config"] == p["config"]
            out.append(f"  - With two students (40 h/week): "
                       + (f"first wall in {s['weeks_exp']:.1f} weeks ({s['weeks_low']:.1f}-{s['weeks_high']:.1f})."
                          if same else pick_words(s, opts, words=False)))
    for name, rc in summary.get("reference_configs", {}).items():
        out.append(f"- **The design worker's {name}** (for comparison, goal 3): " + pick_words(rc, opts, words=False)
                   + " " + circuit_words(rc, opts, summary.get('arc_rule'), summary.get('aux_rule', 'shared')))
    return "\n".join(out)


def weeks_words(p):
    hrs, end, fl = p["build_hours"], p["build_end_weeks"], p.get("facility_lead_weeks", 0.0)
    drive = ("the build" if end >= fl else "the facility work")
    return (f"{hrs:.0f} build hours at {HOURS_PER_WEEK:g} h/week, done by week {end:.1f} as parts arrive; the "
            f"facility work takes {fl:g} weeks (expected) alongside, so {drive} sets the start of commissioning; "
            f"then {p['commission_weeks']:g} weeks of commissioning and {p['approval_weeks']:g} of approvals after "
            "the build.")


def readme_blocks(fronts, picks, summary, opts, plans=None, refs=None):
    blocks = {"answer": answer_block(summary, opts)}
    for g, pl in (plans or {}).items():
        blocks[f"plan-{g}"] = plan_md(pl)
    for g, (ac, fr) in fronts.items():
        link = f"[`out/front_{g}.csv`](out/front_{g}.csv)"
        head = (f"{len(fr)} configurations on the front, all shown, cheapest first (also in {link})."
                if len(fr) <= 25 else
                f"{len(fr)} configurations on the front; the 25 cheapest are shown, and all of them are in {link}.")
        body = head + "\n\n" + front_table(fr, ac, opts)
        if g == "goal3_powder_gradient" and refs:
            on = set(fr.config)
            body += ("\n\nThe design worker's CuDED-1 ([`custom-ded/design/architecture.md`](../design/architecture.md)), "
                     "scored by the same model for comparison (section 1):\n\n"
                     + front_table(fr.iloc[0:0], ac, opts).replace("| # |", "| Reference |", 1))
            for name, r in refs.items():
                if r.config in on:
                    label = f"{name} (on the front)"
                else:
                    k = [f"cost_exp_{ac}", f"weeks_exp_{ac}", f"risk_{ac}"]
                    beat = fr[(fr[k[0]] <= r[k[0]]) & (fr[k[1]] <= r[k[1]]) & (fr[k[2]] <= r[k[2]])
                              & (fr[f"density_{ac}"] >= r[f"density_{ac}"])].sort_values(k[0])
                    label = (f"{name}; beaten on all four by `{beat.iloc[0].config}`" if len(beat)
                             else f"{name}, not on the front")
                body += "\n" + front_row(label, r, ac)
        blocks[f"front-{g}"] = body
    lines = ["| Goal | Pick (cheapest with expected density >= 99 % and risk <= "
             f"{summary['max_risk_for_pick']:.2f}) | Cost, expected (low-high) | Weeks, expected (low-high) | "
             "Density, % | Risk |", "|---|---|---|---|---|---|"]
    for g, p in summary["picks"].items():
        if p is None:
            lines.append(f"| {GOAL_TITLE[g]} | none meets the threshold | | | | |")
            continue
        lines.append(f"| {GOAL_TITLE[g]} | `{p['config']}` | {money(p['cost_exp'])} ({money(p['cost_low'])}-"
                     f"{money(p['cost_high'])}) | {p['weeks_exp']:.1f} ({p['weeks_low']:.1f}-{p['weeks_high']:.1f}) | "
                     f"{p['density']:.1f} | {p['risk']:.2f} |")
    blocks["picks"] = "\n".join(lines)
    st = summary["stats"]
    blocks["stats"] = (f"{st['enumerated']:,} combinations enumerated; {st['incompatible']:,} physically incompatible "
                       f"(feed, head, cooling or motion and enclosure don't fit); {st['checked']:,} checked by the "
                       f"safety gate, {st['safety_fail']:,} fail it and {st['safety_pass']:,} pass. Front sizes: "
                       + "; ".join(f"goal {i}, {n}" for i, n in enumerate(summary["front_sizes"].values(), 1))
                       + ".")
    readme = HERE / "README.md"
    if readme.exists():
        t = readme.read_text()
        for k, v in blocks.items():
            t = replace_block(t, k, v)
        readme.write_text(t)
    (OUT / "readme_blocks.md").write_text("\n\n".join(f"<!-- {k} -->\n{v}" for k, v in blocks.items()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-risk", type=float, default=0.4, help="risk ceiling for the picks")
    ap.add_argument("--arc-rule", choices=["nameplate", "process"], default="nameplate",
                    help="how a welder's circuit is sized (default: nameplate I1eff, NEC 630.11)")
    ap.add_argument("--hours-per-week", type=float, default=20.0, help="student build hours per week")
    ap.add_argument("--aux-circuit", choices=["shared", "120v"], default="shared",
                    help="auxiliaries on the machine's circuit (default) or on an existing 120 V receptacle")
    ap.add_argument("--out", default="", help="write to out/<name>/ only (sensitivity run: no figures or README)")
    a = ap.parse_args()
    ARC_RULE = a.arc_rule
    AUX_RULE = a.aux_circuit
    HOURS_PER_WEEK = a.hours_per_week
    if a.out:
        OUT = HERE / "out" / a.out
    run(a)
