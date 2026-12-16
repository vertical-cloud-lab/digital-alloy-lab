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
CIRCUIT_120_KW = 120 * 16 / 1000  # one existing 120 V 20 A receptacle for the auxiliaries (assumption, see README)
NEW208_MAX_KW = 208 * 40 / 1000   # a 50 A two-pole circuit at 80 % (estimate of what Facilities would add)
ARC_WALL = 0.85 * 0.95            # inverter efficiency x power factor: arc kW per input kVA (estimate, routes worker)
PROCESS_MARGIN = 1.3              # set the arc 30 % above the melt-pool model's fusion power (estimate)
CONTINGENCY = 0.10                # on the machine's expected and high cost (PR 294 practice)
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
M_GLOVEBOX_LASER = 0.95
M_CNC = 0.95
M_STAGE_HEAVY = 0.95
M_COOL_CAP = 0.90                # heat load above the building loop's 5.6 kW cap

SHORT = {"H-": "", "F-": "", "D-": "", "M-": "", "E-": "", "C-": "", "S-": "", "P-": ""}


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
    return ev


def load_meltpool():
    mp = pd.read_csv(HERE / "inputs" / "meltpool_fusion_power.csv")
    return {(r.alloy, r.source, int(r.T0_C)): (r.P_fusion_thick, r.P_fusion_wall) for r in mp.itertuples()}


def evidence_lookup(ev, route_key, alloy_class, p_w):
    sub = ev[(ev.route_key == route_key) & (ev.alloy_class == alloy_class) & (ev.p_lo_w <= p_w) &
             (ev.p_hi_w > p_w)]
    if sub.empty:
        return None
    r = sub.iloc[0]
    return float(r.density_pct), float(r.sd_pct), r.evidence_level, r.refs, r.basis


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
POWDER_FEEDS = {"F-POW1", "F-POW2", "F-POW4", "F-POW2LAB"}
LASER_POWDER_HEADS = {"D-CNCOAX", "D-WCOAX", "D-LABNOZ"}
ENC_KIND = {"E-BOOTH": "booth", "E-DIYBOX": "box", "E-DIYCHAMBER": "chamber", "E-GLOVEBOX": "glovebox",
            "E-ROBOTCELL": "robotcell"}


def compatible(h, f, d, m, e, c):
    """Returns (ok, reason). Physical fit only; safety is the gate's job."""
    t = h.tags
    fam, route = t["family"], t.get("route")
    if fam == "arc":
        if route == "tig" and not (f.option_id == "F-COLDWIRE" and d.option_id == "D-TIG"):
            return False, "feed/head"
        if route in ("mig", "cmt") and not (f.option_id == "F-MIGWIRE" and d.option_id == "D-MIG"):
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


def evaluate(cfg, opts, ev, mp):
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
            m_w, m_s = p_set / (p_wall * ef), p_set / (p_thick * ef)
            route_key = h.fm["route_key"]
            p_ev = p_set
            underpowered = need > h.fm["p_max_w"]
            p_avail = p_set
        phases = int(h.tags.get("phases", "1"))
        if phases == 3 or p208 > NEW208_MAX_KW:
            circ = opts["FW-NEW3PH"]
        elif p208 > CIRCUIT_208_KW:
            circ = opts["FW-NEW208"]
        else:
            circ = opts["FW-1PA35"]
        fac_rows = [circ, opts["FW-EXHAUST"]]
        if p120 > CIRCUIT_120_KW:
            fac_rows.append(opts["FW-NEW120"])
        fac = tri_sum(fac_rows) + fe_cost
        total = mach + fac
        lead = np.max([[float(x.lead_weeks_low), float(x.lead_weeks_expected), float(x.lead_weeks_high)]
                       for x in lead_rows + fac_rows], axis=0)
        build_wk = build_h / HOURS_PER_WEEK * np.array(BUILD_SPREAD)
        weeks = lead + build_wk + comm + appr_wk + share_wk
        # density
        look = evidence_lookup(ev, route_key, ac, p_ev)
        if look is None:
            dens, sd, lvl, refs, basis = 95.0, 3.0, "none", "", "no evidence row (estimate)"
        else:
            dens, sd, lvl, refs, basis = look
        if m_w < 1.0:
            dens = min(dens, 99.0 - 8.0 * (1.0 - m_w))
            sd = max(sd, 2.0)
        elif m_w < 1.3:
            dens -= 1.5 * (1.3 - m_w)
        atm = e.fm["atmosphere"]
        shift = (ATM_LASER if laser else ATM_ARC)[atm][0 if ac == "cu_alloy" else 1]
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
        if circ.option_id != "FW-1PA35":
            mul(M_FACILITY, "new circuit")
        elif p208 > 0.9 * CIRCUIT_208_KW:
            mul(M_CIRCUIT_TIGHT, "circuit within 10 %")
        if m_s < 1.0:
            mul(M_START, "can't fuse a thick plate")
        if laser:
            mul(M_LSO, "LSO")
        if powder or laser:
            mul(M_FIELD, "field evaluation")
        if laser and e.option_id == "E-GLOVEBOX":
            mul(M_GLOVEBOX_LASER, "laser in a glovebox")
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
                      weeks_low=weeks[0], weeks_exp=weeks[1], weeks_high=weeks[2],
                      density=dens, density_sd=sd, evidence=lvl, p_dense=p_dense, p_sched=p_sched,
                      risk=risk, risk_factors="; ".join(why), circuit=circ.option_id, p208_kw=p208,
                      p120_kw=p120, process_power_w=p_avail, margin_wall=m_w, margin_thick=m_s,
                      underpowered=underpowered, route_key=route_key, evidence_refs=refs,
                      lead_weeks=lead[1], build_hours=build_h, commission_weeks=comm[1],
                      approval_weeks=appr_wk[1]))
        res[ac] = r
    return res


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
                                passed, fails = safety_gate(h, m, e, s)
                                for p in A["preheat"]:
                                    n_total += 1
                                    if not passed:
                                        for fl in fails:
                                            gate_fail[fl.split(" ")[0]] = gate_fail.get(fl.split(" ")[0], 0) + 1
                                        continue
                                    cfg = (h, f, d, m, e, c, s, p)
                                    res = evaluate(cfg, opts, ev, mp)
                                    base = dict(
                                        config="/".join(short(x.option_id) for x in cfg),
                                        heat_source=h.option_id, feed=f.option_id, head=d.option_id,
                                        motion=m.option_id, enclosure=e.option_id, cooling=c.option_id,
                                        safety=s.option_id, preheat=p.option_id,
                                        family=h.tags["family"], powder_fed=f.option_id in POWDER_FEEDS,
                                        n_feeders=int(f.fm.get("n_feeders", 0)),
                                        small_lot=f.fm.get("small_lot", ""),
                                        atmosphere=e.fm["atmosphere"])
                                    for ac, r in res.items():
                                        for k, v in r.items():
                                            base[f"{k}_{ac}"] = v
                                    rows.append(base)
    df = pd.DataFrame(rows)
    df["gradient_capable"] = df.powder_fed & (df.n_feeders >= 2)
    df["pure_cu_capable"] = (df.density_pure_cu >= DENSE) & (df.p_dense_pure_cu >= 0.5)
    OUT.mkdir(exist_ok=True)
    IMG.mkdir(exist_ok=True)
    stats = dict(enumerated=int(n_total + n_incompat), incompatible=int(n_incompat), checked=int(n_total),
                 safety_pass=int(len(df)), safety_fail=int(n_total - len(df)), gate_fail_counts=gate_fail)
    goals = {
        "goal1_cu_alloy": ("cu_alloy", df.index == df.index),
        "goal2_pure_cu": ("pure_cu", df.index == df.index),
        "goal3_powder_gradient": ("cu_alloy", df.gradient_capable.values),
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
    df.to_csv(OUT / "all_configs.csv.gz", index=False, float_format="%.4g", compression="gzip")
    summary = dict(stats=stats, max_risk_for_pick=args.max_risk,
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
    summary["reference_points"] = ref
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=float))
    option_frequency(df, fronts, opts)
    gate_table(stats)
    figures(df, fronts, picks, args)
    readme_blocks(fronts, picks, summary, opts)
    print(json.dumps(dict(stats=stats, front_sizes=summary["front_sizes"],
                          picks={g: (p["config"] if p else None) for g, p in summary["picks"].items()}), indent=1))


def front_columns(ac):
    keep = ["config", "heat_source", "feed", "head", "motion", "enclosure", "cooling", "safety", "preheat",
            "powder_fed", "n_feeders", "gradient_capable", "pure_cu_capable", "small_lot", "atmosphere"]
    per = ["cost_low", "cost_exp", "cost_high", "cost_machine_exp", "cost_facility_exp", "weeks_low", "weeks_exp",
           "weeks_high", "density", "density_sd", "evidence", "p_dense", "p_sched", "risk", "risk_factors",
           "circuit", "p208_kw", "p120_kw", "process_power_w", "margin_wall", "margin_thick", "route_key",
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
              "weeks_high", "density", "risk", "p_dense", "p_sched", "circuit", "p208_kw", "p120_kw",
              "process_power_w", "margin_wall", "margin_thick", "risk_factors", "evidence", "build_hours",
              "lead_weeks", "commission_weeks", "approval_weeks"]:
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
                 in_safe_configs=int((df[col] == oid).sum()))
        for g, (ac, fr) in fronts.items():
            r[f"on_{g}"] = int((fr[col] == oid).sum())
            sub = df[df[col] == oid]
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
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    # sequential palette for density, light (low) to dark (high); gray cloud for all safe configurations
    cmap = LinearSegmentedColormap.from_list("dens", ["#fde0c5", "#f59e5b", "#d4572a", "#8c2d04"])
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.6), sharey=False)
    for ax, (g, (ac, fr)) in zip(axes, fronts.items()):
        sub = df if g != "goal3_powder_gradient" else df[df.gradient_capable]
        ax.scatter(sub[f"weeks_exp_{ac}"], sub[f"cost_exp_{ac}"] / 1000, s=4, c="#d0d0d0", alpha=0.35,
                   linewidths=0, rasterized=True, label="all safe configurations")
        sc = ax.scatter(fr[f"weeks_exp_{ac}"], fr[f"cost_exp_{ac}"] / 1000, s=20 + 160 * (1 - fr[f"risk_{ac}"]),
                        c=fr[f"density_{ac}"].clip(95, 99.9), cmap=cmap, vmin=95, vmax=99.9,
                        edgecolors="#333333", linewidths=0.5, label="Pareto front (size = 1 - risk)")
        pk = picks[g]
        if pk is not None:
            ax.scatter([pk[f"weeks_exp_{ac}"]], [pk[f"cost_exp_{ac}"] / 1000], marker="*", s=380, c="#1f4e9c",
                       edgecolors="white", linewidths=1.0, zorder=5, label="pick")
            ax.annotate(label_of(pk), (pk[f"weeks_exp_{ac}"], pk[f"cost_exp_{ac}"] / 1000),
                        xytext=(8, -16), textcoords="offset points", fontsize=9, color="#1f4e9c")
        ax.set_title(GOAL_TITLE[g], fontsize=11, loc="left")
        ax.set_xlabel("Weeks to first wall (expected)")
        ax.set_ylabel("Cost with facility work, expected ($k)")
        ax.set_yscale("log")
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
                        cmap=cmap, vmin=95, vmax=99.9, s=30, edgecolors="#333333", linewidths=0.4)
        # label the lowest-risk point in each cost decade band
        lab = fr.sort_values(f"risk_{ac}").groupby(pd.cut(np.log10(fr[f"cost_exp_{ac}"]), 6),
                                                   observed=True).head(1)
        for _, r in lab.iterrows():
            ax.annotate(label_of(r), (r[f"cost_exp_{ac}"] / 1000, r[f"risk_{ac}"]), xytext=(4, 4),
                        textcoords="offset points", fontsize=8, color="#333333")
        ax.set_xscale("log")
        ax.set_xlabel("Cost with facility work, expected ($k)")
        ax.set_ylabel("Risk: P(not >= 99 % dense within 2x expected weeks)")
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
        lines.append(
            f"| {i} | `{r.config}` | {money(r[f'cost_exp_{ac}'])} ({money(r[f'cost_low_{ac}'])}-"
            f"{money(r[f'cost_high_{ac}'])}) | {money(r[f'cost_machine_exp_{ac}'])} / "
            f"{money(r[f'cost_facility_exp_{ac}'])} | {r[f'weeks_exp_{ac}']:.1f} ({r[f'weeks_low_{ac}']:.1f}-"
            f"{r[f'weeks_high_{ac}']:.1f}) | {r[f'density_{ac}']:.1f} | {r[f'risk_{ac}']:.2f} | "
            f"{r[f'circuit_{ac}'].replace('FW-', '')} | {'yes, ' + str(r.n_feeders) if r.powder_fed else 'no (wire)'} |")
    return "\n".join(lines)


def replace_block(text, name, body):
    pat = re.compile(rf"(<!-- BEGIN {name} -->)(.*?)(<!-- END {name} -->)", re.S)
    if not pat.search(text):
        return text
    return pat.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(3)}", text)


def readme_blocks(fronts, picks, summary, opts):
    blocks = {}
    for g, (ac, fr) in fronts.items():
        blocks[f"front-{g}"] = (f"{len(fr)} configurations on the front; the 25 cheapest are shown (all of them are in "
                                f"[`out/front_{g}.csv`](out/front_{g}.csv)).\n\n" + front_table(fr, ac, opts))
    lines = ["| Goal | Pick (cheapest with expected density >= 99 % and risk <= "
             f"{summary['max_risk_for_pick']:.0%}) | Cost, expected (low-high) | Weeks, expected (low-high) | "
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
                       + ", ".join(f"{GOAL_TITLE[g]} {n}" for g, n in summary["front_sizes"].items()) + ".")
    readme = HERE / "README.md"
    if readme.exists():
        t = readme.read_text()
        for k, v in blocks.items():
            t = replace_block(t, k, v)
        readme.write_text(t)
    (OUT / "readme_blocks.md").write_text("\n\n".join(f"<!-- {k} -->\n{v}" for k, v in blocks.items()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-risk", type=float, default=0.5, help="risk ceiling for the picks")
    run(ap.parse_args())
