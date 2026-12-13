"""Map a design (variable -> level) to the four objectives of the Pareto study.

    safety      pass / fail from the safety run's gate.py (gatelink.py): strict (unknowns fail closed) and if confirmed
    function    a score in [0, 1]: a weighted geometric mean of seven sub-scores (coupon, process, gas shear, gas
                sheet, fume capture, layer, frame) and the chamber's O2; weights in WEIGHTS
    weeks       working weeks (holidays not counted) from a Monday order (2026-12-14) to the first coupon of the
                design's coupon type, on the fast track's own network (ft_progression via mock_orders and lean_cost)
    price       all-in USD: bought parts with tax and shipping, made parts, BYU shop at SHOP_RATE, assembly at
                LABOR_RATE, argon, powder for BUILDS builds, CB 154 circuit work, CONTINGENCY

    python evaluate.py           # evaluates the lean FT-1 (the check against lean/README.md) and a T3 design

Every number carries a status (quote / datasheet / simulation / estimate); see design_space.md.
"""
from __future__ import annotations

import copy
import math

import ftlib
from ftlib import F, FP, LC, MO
import space as S
import gatelink as GLK

# ---- easy-to-change lines ----------------------------------------------------------------------------------------
LABOR_RATE = 30.0          # $/h, BYU assembly and commissioning (the request's line)
SHOP_RATE = 65.0           # $/h, BYU's shop (the request's line)
CONTINGENCY = 0.10         # on everything but labor (lean_cost.py's)
BUILDS = 5                 # builds after commissioning, for argon and powder
HOURS_A_DAY = 8.0
CREW_FACTOR = {1: 1.0, 2: 0.65}   # task durations with two people on each assembly day (estimate)
INCLUDE_FACILITY = True    # CB 154 circuit work in the total (lean_cost.py leaves it out)
TAX = LC.TAX               # 7.45 %, Provo (lean/prices.csv)
LIFT_PA = 0.118            # top of the range where loose powder can start to lift (configurations README §3)

# function score: weights of the weighted geometric mean (they sum to 1); COUPON: the coupon ladder
WEIGHTS = dict(coupon=0.30, process=0.15, shear=0.15, sheet=0.05, fume=0.05, layer=0.15, frame=0.10, o2=0.05)
COUPON = dict(e8_subsize=1.0, mini_bars=0.5, cubes=0.25, tracks=0.05)   # "smaller only if absolutely necessary"

MAINS = FP.MAINS
REAL_TASKS_FOR = FP.tasks_for
BUILD_TASKS = list(LC.BUILD_TASKS)
T3_FIRST_EXTRA = {"FT-1 re-commission": (2, 4), "FT-1 FIRST COUPONS": (3, 6)}   # estimate: 86 L/min, 4-6 h bar builds
T3_AFTER_TASKS = ["FT-1T3 bed in, 86 L/min commissioning", "FT-1 FIRST BARS"]
CUBE_TASKS = ["FT-1 -> FT-1V transfer", "FT-1V leak check and pump-purge", "FT-1V FIRST COUPONS (< 100 ppm)"]
RUSH_ARRIVE = (3, 4)       # OSH Cut Priority Rush ships Dec 15 against Standard's Dec 17 (lean/oshcut/lean_carts.csv)
if ftlib.OSH_PICKUP:       # picked up in Spanish Fork on the ship day (the synthesis): Tue Dec 15, or the next morning
    RUSH_ARRIVE = (LC.wd(__import__("datetime").date(2026, 12, 15)), LC.wd(__import__("datetime").date(2026, 12, 15)) + 1)
if ftlib.RECUT:
    RUSH_ARRIVE = (RUSH_ARRIVE[0] + ftlib.RECUT_ADD[0], RUSH_ARRIVE[1] + ftlib.RECUT_ADD[1])

# The control cabinet's build (controls run, issue 392: hours.py, staged build; schedule.py at 2 people, 6 h a day).
# Neither the fast track's network nor lean_cost has a task for it; "S2 interlocks wired and proven" covers only the
# safety chain. FT-0's part (heaters, O2, gas, 30 % of the I/O) holds FT-0's purge and heat; the rest holds FT-1's
# re-commission. Hours low / expected / high (estimates).
CAB_H = dict(ft0=(25.0, 38.0, 63.8), rest=(24.8, 44.2, 74.8))
CAB_PEOPLE, CAB_H_PER_DAY = int(__import__("os").environ.get("FRONT_CAB_PEOPLE", "2")), 6.0
FAC_COOL = "Facilities: the water-cooled laser's cooling (loop tie-in or chiller circuit)"
CAB_T0 = "cabinet wired: heaters, O2, gas (controls run)"
CAB_T1 = "the rest of the cabinet (controls run)"
CAB_SRC = ("desktop-lpbf/pareto/controls/hours.py and schedule.py (staged build, 2 people at 6 h a day; "
           "out/controls-schedule.json crew_sensitivity)")
CAB_LINES = {"C6": CAB_T0, "C6b": CAB_T0, "C2": CAB_T0, "C3": CAB_T0, "H2b": CAB_T0,     # the build starts when its
             "C5a": CAB_T1, "C5b": CAB_T1, "H5": CAB_T1}                                 # parts are in
RUSH_USD = {"v1": 1491.84 - 1028.84, "v2": 1646.60 - 1135.59}


# ---- the made-parts routes (lean variants, at Standard or Priority Rush) ------------------------------------------
def _routes():
    B = ftlib.baseline()
    out = {"v1": B["v1"], "v2": B["v2"]}
    real = LC.FLAT_ARRIVE
    LC.FLAT_ARRIVE = RUSH_ARRIVE
    try:
        out["v1_rush"] = LC.variant1(B["M"], B["ch"])
        out["v2_rush"], _ = LC.variant2_mix(B["M"], B["bought"], B["ch"])
    finally:
        LC.FLAT_ARRIVE = real
    return B, out


BASE, ROUTES = _routes()


def tri(lo, hi):
    return (lo, (lo + hi) / 2.0, hi)


def lv(d, var):
    return S.LEVELS[var][d[var]]


# ---- lines --------------------------------------------------------------------------------------------------------
def lines_for(d):
    L = copy.deepcopy(BASE["bought"])
    air = lv(d, "laser").meta["cooling"] == "air"
    for var in S.ORDER:
        if var == "family" or d.get(var) in (None, "na"):
            continue
        if var == "cooling" and air:            # an air-cooled laser's recirculator comes with its laser level
            continue
        x = lv(d, var)
        if x.remove:
            L = [ln for ln in L if ln["id"] not in x.remove]
        for a in x.add:
            b = dict(a)
            b["group"] = var
            L.append(b)
    for ln in L:
        ln.setdefault("status", "quote")
        ln.setdefault("group", "lean FT-1")
        ln.setdefault("freight", tuple(LC.FREIGHT.get(ln["id"], (0.0, 0.0))))
    # the powder-handling line holds FT-1's powder layers (the glove bag or box is needed before any powder goes in)
    for ln in L:
        if ln["id"] in CAB_LINES and ln["stage"] != "FT-1T3":
            ln["gate"] = CAB_LINES[ln["id"]]
        if ln["id"] in ("GB1", "GBX"):
            ln["gate"] = "FT-1 powder layers: dose, spread, pads"
        if d.get("bed") == "t3" and (ln["gate"] in T3_AFTER_TASKS or ln["stage"] == "FT-1T3"):
            ln["stage"] = "FT-1"               # the T3 bed is FT-1's first bed: bought and fitted with FT-1
            if ln["gate"] in T3_AFTER_TASKS:
                ln["gate"] = "FT-0 -> FT-1 upgrade"
    return L


def route_of(d):
    r = lv(d, "route").meta
    return ("v1" if r["key"] == "v1" else "v2") + ("_rush" if r["rush"] else ""), r


# ---- the schedule -------------------------------------------------------------------------------------------------
GATE_LIGHT = "LSO registration and SOP"            # the fast track's own approval tasks, re-timed by the gate
GATE_POWDER = "EHS review (Al powder)"
GATE_TEST = "GATE: OSHA 1910.399 test record (grounding, insulation, interlock proof)"
GATE_CLASS1 = "GATE: Class 1 emission measured at full power with the LSO"
GATE_FIELD = "GATE: field evaluation by an approved agency (IFC 319.3.2)"
GATE_TASKS = (GATE_TEST, GATE_CLASS1, GATE_FIELD)


def gate_tasks(d):
    """The gate's approval tracks for this design, in working days: {task: ((low, high), expected, keys)}."""
    las = lv(d, "laser").meta
    nw = GLK.needs_weeks(GLK.check(d, las, optimistic=True))
    plan = GLK.CIRCUIT_PLANS[d.get("circuits", "A")]
    out = {MAINS: ((plan["weeks"][0] * 5, plan["weeks"][2] * 5), plan["weeks"][1] * 5,
                   [f"circuit plan {d.get('circuits', 'A')}"])}
    for grp, task in (("light", GATE_LIGHT), ("powder", GATE_POWDER), ("test_data", GATE_TEST),
                      ("class1", GATE_CLASS1), ("field_eval", GATE_FIELD)):
        if grp in nw:
            w, keys = nw[grp]
            out[task] = ((w[0] * 5, w[2] * 5), w[1] * 5, keys)
    return out


def task_patch(d, t3pieces_wd=None, cube_wd=None):
    """FP.tasks_for, changed for this design: the circuit plan and the safety gate's approvals, the T3 bed first,
    the cube ordered on day 0, crew. The returned function carries .exp: expected working days of the gate's tasks
    (their low/expected/high are not symmetric)."""
    gt = gate_tasks(d)
    bed = d["bed"]
    t3 = bed in ("t3", "d40_then_t3")
    t3_first = bed == "t3"
    cube = d["chamber"] == "cube"
    k = CREW_FACTOR[int(d["crew"])]
    scale = set(BUILD_TASKS) | (set(T3_AFTER_TASKS) if t3 else set()) | (set(CUBE_TASKS) if cube else set())

    def tasks_for(scn):
        t = REAL_TASKS_FOR(scn)
        plan = GLK.CIRCUIT_PLANS[d.get("circuits", "A")]
        t[MAINS] = (gt[MAINS][0], [], f"plan {d.get('circuits', 'A')}: {plan['label']} ({plan['weeks_src']})", "orders")
        for task in (GATE_LIGHT, GATE_POWDER):
            if task in gt:
                t[task] = (gt[task][0], [], "safety gate: " + ", ".join(gt[task][2]), "approvals")
        if GATE_TEST in gt:
            t[GATE_TEST] = (gt[GATE_TEST][0], ["S2 interlocks wired and proven"], "safety gate TEST_DATA", "S2")
            dur, deps, b, st = t["S2 FULL POWER INTO THE DUMP"]
            t["S2 FULL POWER INTO THE DUMP"] = (dur, deps + [GATE_TEST], b, st)
        first_powder = ["FT-0 FIRST TRACKS"]
        if GATE_CLASS1 in gt:
            t[GATE_CLASS1] = (gt[GATE_CLASS1][0], ["S2 FULL POWER INTO THE DUMP"], "safety gate CLASS1_MEASURE", "S2")
        if GATE_FIELD in gt:
            t[GATE_FIELD] = (gt[GATE_FIELD][0], ["FT-1 re-commission"],
                             "safety gate " + ", ".join(gt[GATE_FIELD][2]) + ": the machine as it will print, "
                             "before any powder", "approvals")
        for n in first_powder:
            dur, deps, b, st = t[n]
            t[n] = (dur, deps + [x for x in (GATE_CLASS1, GATE_FIELD) if x in gt], b, st)
        if t3pieces_wd is not None:
            t["FT-1T3 pieces made"] = (tuple(t3pieces_wd), [], "T3 pieces in hand (outside vendor)", "FT-1")
        if t3_first:
            dur, deps, b, st = t["FT-0 -> FT-1 upgrade"]
            t["FT-0 -> FT-1 upgrade"] = (dur, deps + ["FT-1T3 pieces made", "T3 bore, wire EDM (outside)",
                                                      "argon for 86 L/min"], b, st)
            for n, dd in T3_FIRST_EXTRA.items():
                t[n] = (dd, t[n][1], t[n][2] + "; T3 bed first (estimate)", t[n][3])
            for n in T3_AFTER_TASKS:           # the bed is already in: no swap
                t.pop(n, None)
        if cube:
            n = "cube frame and plates arrive (PO)"
            t[n] = (t[n][0], [], "ordered on day 0 (this design)", t[n][3])
            # an outside vendor's arrival from day 0, alongside the frame's. Xometry's quote prices the top and bottom
            # plates (MK-13, MK-14) in its own 6061; if they must be cut from Ideal Vacuum's P108171 blanks, as their
            # drawing says, they wait on E2 instead (no cube design is on the front; review of 2026-12-12)
            if cube_wd is not None:
                t["cube plates machined"] = (tuple(cube_wd), [], "cube pieces outside (Xometry), in hand", "FT-1V")
                tr = "FT-1 -> FT-1V transfer"
                t[tr] = (t[tr][0], t[tr][1] + ["cube frame and plates arrive (PO)"], t[tr][2], t[tr][3])
        for n in list(t):
            if n in scale and n in t:
                (a, b), deps, bb, st = t[n]
                t[n] = ((a * k, b * k), deps, bb, st)
        if lv(d, "laser").meta["cooling"] == "water" and d.get("cooling") in S.LEVELS["cooling"]:
            cm = lv(d, "cooling").meta
            t[FAC_COOL] = ((cm["fac_wd"][0], cm["fac_wd"][2]), [], cm["fac_text"], "approvals")
            dur, deps, b, st = t["S2 FULL POWER INTO THE DUMP"]
            t["S2 FULL POWER INTO THE DUMP"] = (dur, deps + [FAC_COOL], b, st)
        per_day = CAB_PEOPLE * CAB_H_PER_DAY
        t[CAB_T0] = ((CAB_H["ft0"][0] / per_day, CAB_H["ft0"][2] / per_day), [], CAB_SRC, "FT-0")
        t[CAB_T1] = ((CAB_H["rest"][0] / per_day, CAB_H["rest"][2] / per_day), [CAB_T0], CAB_SRC, "FT-1")
        for n, c in (("FT-0 purge and heat (O2 log)", CAB_T0), ("FT-1 re-commission", CAB_T1)):
            dur, deps, b, st = t[n]
            t[n] = (dur, deps + [c], b, st)
        return t
    tasks_for.exp = {k: v[1] for k, v in gt.items()}
    if lv(d, "laser").meta["cooling"] == "water" and d.get("cooling") in S.LEVELS["cooling"]:
        tasks_for.exp[FAC_COOL] = lv(d, "cooling").meta["fac_wd"][1]
    tasks_for.exp[CAB_T0] = CAB_H["ft0"][1] / (CAB_PEOPLE * CAB_H_PER_DAY)
    tasks_for.exp[CAB_T1] = CAB_H["rest"][1] / (CAB_PEOPLE * CAB_H_PER_DAY)
    return tasks_for


def milestone(d):
    if d["chamber"] == "cube":
        return "FT-1V FIRST COUPONS (< 100 ppm)"
    if d["bed"] == "d40_then_t3":
        return "FT-1 FIRST BARS"
    return "FT-1 FIRST COUPONS"


def schedule(d, L, done, t3pieces_wd=None, cube_wd=None):
    tf = task_patch(d, t3pieces_wd, cube_wd)
    FP.tasks_for = tf
    try:
        Lb, boxes, tasks, f = LC.network(L, done)
    finally:
        FP.tasks_for = REAL_TASKS_FOR
    ms = milestone(d)
    mid = F.forward({k: ((tf.exp.get(k, (v[0][0] + v[0][1]) / 2),) * 2, v[1], v[2]) for k, v in tasks.items()})
    chain = LC.critical_chain(tasks, f, 0) if False else None
    return dict(Lb=Lb, boxes=boxes, tasks=tasks, f=f, ms=ms, wd=(f[ms][2], mid[ms][2], f[ms][3]), mid=mid)


def chain_of(tasks, f, goal, end=0):
    chain, k = [], goal
    while k:
        chain.append((k, round(f[k][2 + end], 1)))
        deps = tasks[k][1]
        if not deps:
            break
        k = max(deps, key=lambda x: f[x][2 + end])
    return chain[::-1]


# ---- argon and powder ---------------------------------------------------------------------------------------------
def argon_powder(d, sched, lines):
    ap = LC.argon_powder()                               # the Ø40 bed: lean_cost's
    bed = lv(d, "bed").meta
    if d["bed"] not in ("t3", "d40_then_t3"):
        dl = S.LEVELS.get("d40_gas", {}).get(d.get("d40_gas", "na"))
        k = (dl.meta.get("lpm", 27.0) / 27.0) if dl is not None and dl.meta else 1.0   # lean_cost's 27 L/min
        return dict(argon=tri(*[x * k for x in ap["argon_usd"]]), powder=tri(*ap["powder_usd"]),
                    m3=tuple(x * k for x in ap["total_m3"]), g=ap["powder_g"],
                    note=f"lean_cost.argon_powder() at 27 L/min, x {k:.2f} for the nozzle's flow: "
                         f"{ap['total_m3'][0] * k:.0f}-{ap['total_m3'][1] * k:.0f} std m3")
    p = F.purge()[-1]
    gl = S.LEVELS.get("t3_gas", {}).get(d.get("t3_gas", "na"))
    lpm = gl.meta.get("lpm", 86.0) if gl is not None else 86.0
    noz = lpm * 60 / 1000                                # m3/h at the setting's flow (86 L/min as drawn)
    flow_h = (1.5, 3.0)
    gas_days = [sum(sched["tasks"][t][0][j] for t in LC.GAS_TASKS if t in sched["tasks"]) for j in (0, 1)]
    if d["bed"] == "t3":
        com = [gas_days[j] * (p[("argon_L_low", "argon_L_high")[j]] / 1000 + flow_h[j] * noz) for j in (0, 1)]
    else:
        extra = [sched["tasks"].get("FT-1T3 bed in, 86 L/min commissioning", ((1, 3),))[0][j] for j in (0, 1)]
        com = [ap["com_m3"][j] + extra[j] * (p[("argon_L_low", "argon_L_high")[j]] / 1000 + flow_h[j] * noz)
               for j in (0, 1)]
    builds = (BUILDS * bed["argon_m3_build"][0] * lpm / 86.0, BUILDS * bed["argon_m3_build"][1] * lpm / 86.0)
    tot = (builds[0] + com[0], builds[1] + com[1])
    refill, rent = LC.price("argon_refill"), LC.price("cylinder_rent")
    fills_in_lines = 1 + (1 if any(x["id"] == "G2b" for x in lines) else 0)
    refills = [max(0, math.ceil(tot[j] / F.CYLINDER_M3 - 1e-9) - fills_in_lines) for j in (0, 1)]
    argon = (refills[0] * refill[0] + 2 * 1 * rent[0], refills[1] * refill[1] + 2 * 2 * rent[1])
    per_build = bed["plate_area_cm2"] * bed["build_mm"] / 10 * 2.67 * LC.F.PACKING * LC.F.DOSE_FACTOR
    g = (BUILDS * per_build + 150 + 150, BUILDS * per_build * 1.3 + 400 + 300)
    kg = [max(1, math.ceil(x / 1000)) for x in g]
    pkg = LC.price("powder_kg")
    return dict(argon=tri(*argon), powder=tri(kg[0] * pkg[0], kg[1] * pkg[1]), m3=tot, g=g,
                note=f"T3 at {lpm:g} L/min: {BUILDS} builds at {bed['argon_m3_build'][0] * lpm / 86:.1f}-"
                     f"{bed['argon_m3_build'][1] * lpm / 86:.1f} m3 (configurations.csv argon_per_build_m3 at 86 L/min, "
                     f"scaled by the flow) + commissioning; {tot[0]:.0f}-{tot[1]:.0f} std m3 (estimate)")


# ---- function score ---------------------------------------------------------------------------------------------
def clip01(x):
    return max(0.0, min(1.0, x))


def subscores(d):
    """Each sub-score in [0, 1], with its basis. Commercial machines use their own meta."""
    if d["family"] != "diy":
        m = lv(d, "family").meta
        pr = m["process"]
        o2 = 1.0 if (m.get("o2_ppm") or 10 ** 6) <= 100 else 0.9
        s = dict(coupon=COUPON[m["coupon"]], process=_process_score(pr["power_W"], pr["build_rate"]),
                 shear=0.8, sheet=0.8, fume=0.8, layer=0.8, frame=0.9, o2=o2)
        basis = {k: "estimate: a commercial machine's own gas, recoater and frame (not stated)" for k in s}
        basis["coupon"] = m["coupon_text"]
        basis["process"] = f"data sheet: {pr['power_W']:.0f} W"
        basis["o2"] = f"maker's O2 spec: {m.get('o2_ppm') or 'not published'} ppm"
        return s, basis
    las = lv(d, "laser").meta
    bed = lv(d, "bed").meta
    g = bed["gas"]
    s, basis = {}, {}
    s["coupon"] = COUPON[bed["coupon"]]
    basis["coupon"] = bed["coupon_text"]
    s["process"] = _process_score(las["power_W"], las["build_rate"])
    basis["process"] = (f"{las['power_W']:.0f} W: {las['build_rate']:.2f} cm3/h AlSi10Mg at the 76 um spot against the "
                        f"13.65 cm3/h the head's speed allows (configurations.csv, simulated process window)")
    gl = S.LEVELS.get("t3_gas", {}).get(d.get("t3_gas", "na"))
    if gl is not None and gl.meta.get("gas"):            # the T3 nozzle setting (gas run, or this run's SAASBO pick)
        g = gl.meta["gas"]
    dl = S.LEVELS.get("d40_gas", {}).get(d.get("d40_gas", "na"))
    if dl is not None and dl.meta.get("gas"):            # the Ø40 nozzle setting (gas run, mesh-checked)
        g = dl.meta["gas"]
    ratio = g["shear_Pa"] / LIFT_PA
    if g.get("shear_hi_Pa"):
        hi_ratio = g["shear_hi_Pa"] / LIFT_PA
    else:
        hi_ratio = ratio * (0.142 / 0.106 if d["bed"] in ("t3", "d40_then_t3") else 1.10)   # T3: mesh not settled
    s["shear"] = (clip01((1.2 - ratio) / 0.4) + clip01((1.2 - hi_ratio) / 0.4)) / 2
    basis["shear"] = (f"peak bed shear {g['shear_Pa']:.3f}-{g['shear_Pa'] * hi_ratio / ratio:.3f} Pa against "
                      f"{LIFT_PA} Pa (OpenFOAM, configurations.csv); 1 at <= 80 %, 0 at >= 120 %")
    s["sheet"] = clip01(g["sheet_share"] / 80.0)
    basis["sheet"] = f"{g['sheet_share']:.1f} % of the bed at >= 2.5 m/s (OpenFOAM); 1 at >= 80 %"
    s["fume"] = clip01((g["fume_pct"] - 80.0) / 20.0)
    basis["fume"] = f"{g['fume_pct']:.0f} % of the fume caught at the outlet (OpenFOAM); 0 at 80 %, 1 at 100 %"
    pw = lv(d, "powder").meta
    s["layer"] = pw["s_layer"]
    basis["layer"] = (f"{lv(d, 'powder').label}: {pw['layers_per_stroke'] or 'not simulated'} layers a stroke "
                      f"(PR 355 DEM where simulated)")
    fr = lv(d, "frame").meta
    s["frame"] = clip01(0.5 + 0.5 * (fr["f1_Hz"] - 40.0) / 20.0)
    basis["frame"] = f"first mode {fr['f1_Hz']:.1f} Hz with the full head, bolted (CalculiX); 0.5 at 40 Hz, 1 at 60 Hz"
    ch = lv(d, "chamber").meta
    s["o2"] = 1.0 if ch["o2_ppm"][1] <= 100 else 0.9
    basis["o2"] = f"O2 {ch['o2_ppm'][0]}-{ch['o2_ppm'][1]} ppm (purge CFD / pump-purge)"
    return s, basis


def _process_score(power, rate):
    head = power / 258.0
    margin = 1.0 if head >= 1.25 else (0.9 + 0.1 * max(0.0, head - 1.0) / 0.25 if head >= 1.0 else 0.9)
    return clip01(rate / 13.65) * margin


def function_score(s, w=None):
    w = w or WEIGHTS
    tot = sum(w.values())
    return math.exp(sum(w[k] / tot * math.log(max(s[k], 1e-6)) for k in w))


# ---- safety gate ----------------------------------------------------------------------------------------------
RULES = [
    ("L1-enclosure", "Class 1 enclosure of the Class 4 beam: fiber to plate in the box, window, beam tube, lid switch"),
    ("L2-chain", "two-channel safety relay (G9SE-201) with E-stop, lid (D4NS-2CF), beam tube, key and two thermostats "
                 "into the laser's two interlock loops; RTC /STOP through K3 (control/README.md §2)"),
    ("L3-eyewear", "laser eyewear for alignment and service (S2)"),
    ("G1-chamber-o2", "trace O2 analyzer (G5) and percent sensor (G6); heaters start below 1 % O2, lasing below 1000 ppm"),
    ("G2-room-o2", "room O2-deficiency monitor whose alarm relay holds K4 and closes the argon (S4)"),
    ("G3-relief", "box relief below +20 mbar and door hold-down (E6)"),
    ("G4-exhaust", "HEPA exhaust (G4)"),
    ("G5-cylinder", "argon cylinder restrained (stand or wall bracket and chain)"),
    ("P1-handling", "powder loaded under argon (glove bag or glovebox)"),
    ("P2-classd", "Class D extinguisher at the bench (S3)"),
    ("E1-laser-circuit", "the laser on a circuit rated for it (CB 154 sheet; 120 V note §4)"),
    ("E2-branch", "machine branch within 16 A continuous; 600 W heater supply (H2b), not the LRS-350 (15.3 A peak)"),
    ("E3-hot", "bimetal thermostats (S6) in the chain; heater bus behind K1/K2"),
]


def safety(d, L):
    """Returns (strict pass, pass if the listed confirmations come back, [failed rules], [conditions])."""
    ids = {x["id"] for x in L}
    fails, conds = [], []
    if d["family"] != "diy":
        m = lv(d, "family").meta
        conds += [f"{d['family']}: {c}" for c in m["cond"]]
        for var in ("site", "handling", "pump"):
            conds += list(lv(d, var).meta.get("cond", ()))
        return (not conds, True, fails, conds)
    need = {"L1-enclosure": {"MK-10a"} if False else set(), "L2-chain": {"S1", "S5", "S6", "C4"},
            "L3-eyewear": {"S2"}, "G1-chamber-o2": {"G5", "G6"}, "G3-relief": {"E6"}, "G4-exhaust": {"G4"},
            "E2-branch": {"H2b"}, "E3-hot": {"S6"}}
    for rule, req in need.items():
        if not req <= ids:
            fails.append(f"{rule}: missing {', '.join(sorted(req - ids))}")
    if "S4" not in ids:
        c = [x for x in lv(d, "site").meta.get("cond", ()) if x.startswith("S4")]
        (conds.extend(c) if c else fails.append("G2-room-o2: no room O2 monitor"))
    if "S3" not in ids:
        c = [x for x in lv(d, "site").meta.get("cond", ()) if x.startswith("S3")]
        (conds.extend(c) if c else fails.append("P2-classd: no Class D extinguisher"))
    if not ({"GB1", "GBX"} & ids):
        c = list(lv(d, "handling").meta.get("cond", ()))
        (conds.extend(c) if c else fails.append("P1-handling: no inert powder handling"))
    if not ({"G10b", "CYLW"} & ids):
        fails.append("G5-cylinder: no restraint")
    if "G8" not in ids:
        conds.extend(lv(d, "pump").meta.get("cond", ()))
    las = lv(d, "laser").meta
    if not las["interlock_documented"]:
        conds.append(f"{d['laser']}: its interlock input is not documented; check it before the chain is wired")
    return (not fails and not conds, not fails, fails, conds)


# ---- price ------------------------------------------------------------------------------------------------------
def allin(d, L, sched, rkey, made_extra, shop_h, hand_h, changes_h, ap, fac, extra_rows=(), extra_h=0.0,
          fac_note="space.CIRCUITS"):
    v = ROUTES[rkey]
    var = 1 if rkey.startswith("v1") else 2
    rows = []
    goods = [0.0, 0.0, 0.0]
    fr = [0.0, 0.0, 0.0]
    for x in L:
        lo, hi = (100.0, 250.0) if (x["id"] == "F1" and var == 1) else (x["lo"], x["hi"])
        t = tri(lo, hi)
        f = tri(*x.get("freight", (0.0, 0.0)))
        for i in range(3):
            goods[i] += t[i]
            fr[i] += f[i]
    rows.append(("Bought parts (listing prices)", *[goods[i] - fr[i] for i in range(3)], True, "lines below"))
    rows.append(("Freight inside listing prices (not taxed)", *fr, False, "lasers' and scan head's freight"))
    if var == 1:
        mo = v["orders"]
        made = [sum(o["lo"] for o in mo.values()), 0.0, sum(o["hi"] for o in mo.values())]
        made[1] = (made[0] + made[2]) / 2
    else:
        B = BASE["M"]
        osh = B["fresh"][2][0] if B["fresh"] else v["osh"]
        scs = sum(B["scs"].values())
        noz = sum(r["price"] for r in v["v1rows"] if r["kind"] == "nozzle" and not r["route"].startswith("flat"))
        made = [osh + scs + noz] * 3
    if rkey.endswith("_rush"):
        made = [m + RUSH_USD["v1" if var == 1 else "v2"] for m in made]
    made = [made[i] + made_extra[i] for i in range(3)]
    src = ["lean/out/made-parts.csv"]
    if d["bed"] in ("t3", "d40_then_t3"):
        src.append({"mix_cheap": "T3 pieces: the outsourced-parts run's cheapest quote for each piece "
                                 "(desktop-lpbf/pareto/outsourced-parts/out/best.csv)",
                    "mix_fast": "T3 pieces: the outsourced-parts run's fastest quote for each piece "
                                "(desktop-lpbf/pareto/outsourced-parts/out/best.csv)",
                    "xometry": "T3 pieces: fab/out/xometry-quotes.csv lowest tier"}.get(d.get("t3_route"),
                                                                                      "T3 pieces in BYU's shop"))
    if var == 1 and (d["bed"] == "d25" or d["chamber"] == "cube"):
        src.append("Ø25 and cube pieces: fab/out/xometry-quotes.csv lowest tier")
    rows.append(("Made parts (outside vendors)", *made, True, "; ".join(src)))
    pc, petg = LC.price("filament_pc"), LC.price("filament_petg")
    rows.append(("Filament: 1 kg PC, 1 kg PETG", pc[0] + petg[0], (pc[0] + pc[1]) / 2 + petg[0], pc[1] + petg[1], True,
                 "lean/prices.csv"))
    rows.append(("Argon refills and cylinder rental", *ap["argon"], True, ap["note"]))
    rows.append(("AlSi10Mg powder", *ap["powder"], True, f"{ap['g'][0]:.0f}-{ap['g'][1]:.0f} g for commissioning and "
                 f"{BUILDS} builds"))
    rows.append(("Powder's hazmat freight (not taxed)", *tri(*LC.price("powder_freight")), False, "estimate"))
    rows.append(("Consumables", *tri(*LC.price("consumables")), True, "estimate"))
    ship = [0.0, 0.0, 0.0]
    n_ship = 0
    for (vk, rel_, grp), xs in sched["boxes"].items():
        if all(x.get("ship_in_price") for x in xs):
            continue
        a, b = LC.SHIP_EST.get(vk, (10.0, 40.0))
        for i, s_ in enumerate(tri(a, b)):
            ship[i] += s_
        n_ship += 1
    for vk, o in (v.get("orders") or {}).items():
        for i, s_ in enumerate(tri(*o["ship"])):
            ship[i] += s_
        n_ship += 1
    rows.append(("Shipping not in the listings (allowance)", *ship, LC.SHIP_TAXABLE, "lean_cost.SHIP_EST a vendor order"))
    taxable = [sum(r[i + 1] for r in rows if r[4]) for i in range(3)]
    rows.append((f"Sales tax, {TAX * 100:.2f} % (Provo)", *[TAX * t for t in taxable], False, "on goods"))
    rows.append((f"BYU shop time at ${SHOP_RATE:.0f}/h", *[h * SHOP_RATE for h in shop_h], False,
                 f"{shop_h[0]:.1f} / {shop_h[1]:.1f} / {shop_h[2]:.1f} h"))
    if INCLUDE_FACILITY:
        rows.append(("CB 154 circuits, estimate", *fac, False, fac_note))
    rows.extend(extra_rows)
    sub = [sum(r[i + 1] for r in rows) for i in range(3)]
    rows.append((f"Contingency, {CONTINGENCY * 100:.0f} %", *[CONTINGENCY * s_ for s_ in sub], False, "not on labor"))
    n_orders = n_ship + 2
    asm = [sum(sched["tasks"][t][0][j] for t in _labor_tasks(d) if t in sched["tasks"]) for j in (0, 1)]
    crew = int(d["crew"])
    per = (0.25, 0.5)
    hrs = [asm[0] * HOURS_A_DAY * crew + changes_h[0] + n_orders * per[0] + hand_h + extra_h,
           (asm[0] + asm[1]) / 2 * HOURS_A_DAY * crew + sum(changes_h) / 2 + n_orders * sum(per) / 2 + hand_h + extra_h,
           asm[1] * HOURS_A_DAY * crew + changes_h[1] + n_orders * per[1] + hand_h + extra_h]
    rows.append((f"Assembly and commissioning labor at ${LABOR_RATE:.0f}/h", *[h * LABOR_RATE for h in hrs], False,
                 f"{asm[0]:.1f}-{asm[1]:.1f} days x {HOURS_A_DAY:g} h x {crew}, {hand_h:.0f} h hand work, "
                 f"{changes_h[0]:.0f}-{changes_h[1]:.0f} h changes, {n_orders} orders at {per[0]:g}-{per[1]:g} h "
                 f"(lean_cost.py's allowance), {extra_h:.0f} h for the "
                 f"safety and circuit rows"))
    total = [sum(r[i + 1] for r in rows) for i in range(3)]
    return rows, total, hrs, n_orders


def _labor_tasks(d):
    t = list(BUILD_TASKS)
    if d["bed"] == "d40_then_t3":
        t += T3_AFTER_TASKS
    if d["chamber"] == "cube":
        t += CUBE_TASKS
    return t



STAGGER_WD = int(__import__("os").environ.get("FRONT_STAGGER_WD", "5"))   # a vendor's second card order goes a week
# after its first (the week mock_orders.py puts between a vendor's stage orders; its STAGGER puts FT-1T3's own order
# on day 10, two weeks: FRONT_STAGGER_WD=10 is that reading, a sensitivity)


def card_rule(v, extra_usd, arr_wd):
    """Arrival (working days) of a second set of made pieces under the order model's card rule (lean_cost: an order's
    goods at the high price under $3,201, i.e. $3,500 with tax and $60 of shipping, go on a card; else a PO of 10-14
    working days). A vendor that also has the route's made-part order on day 0 takes the pieces in the same order
    if the two still fit a card; if not, the pieces go a week later as their own order (STAGGER_WD),
    or on a PO requested on day 0 if they alone are over. Reviewer finding of 2026-12-12: the model had placed two
    card orders with Xometry on day 0."""
    if arr_wd is None:
        return None
    made = {vk: o["hi"] for vk, o in (v.get("orders") or {}).items()}
    late = (0, 0)
    for vk, usd in extra_usd.items():
        if usd >= F.PO_LIMIT:
            late = max(late, MO.PO_DAYS)
        elif made.get(vk, 0.0) + usd >= F.PO_LIMIT:
            late = max(late, (STAGGER_WD, STAGGER_WD))
    return (arr_wd[0] + late[0], arr_wd[1] + late[1])


def card_rule_text(v, extra_usd):
    """The card rule's verdict for the BOM, per vendor: 'one order', 'a week later' or 'a PO'."""
    made = {vk: o["hi"] for vk, o in (v.get("orders") or {}).items()}
    out = {}
    for vk, usd in extra_usd.items():
        if usd >= F.PO_LIMIT:
            out[vk] = "a PO (10-14 working days)"
        elif vk in made and made[vk] + usd >= F.PO_LIMIT:
            out[vk] = "its own card order a week after the made-part order"
        elif vk in made:
            out[vk] = "with the made-part order (one card order)"
        else:
            out[vk] = "card"
    return out


# ---- the siblings' lines (gatelink.py) ---------------------------------------------------------------------------
def circuit_cost(d, las):
    """(low, exp, high) USD, BYU hours and a note for the design's circuit plan (controls run's options.csv). Falls
    back to space.CIRCUITS if the controls rows aren't there. The right-sized cabinet supplies are machine parts, a
    row of their own (psu_row): reviewer finding of 2026-12-12, they had been counted with the facility work."""
    plan = GLK.CIRCUIT_PLANS[d.get("circuits", "A")]
    oid = plan["opt"]["120" if las["circuit"].startswith("120") else "208"]
    usd, h, found = GLK.opt_cost("controls", [oid])
    if oid not in found:
        c = S.CIRCUITS[las["circuit"]]["usd"]
        return list(tri(*c)), 0.0, "space.CIRCUITS (controls rows not found)"
    # a water-cooled laser's cooling (loop or chiller with its circuit) is a line of the cooling level (#411)
    return usd, h, f"plan {d.get('circuits', 'A')}: {', '.join(found)} ({GLK.options('controls')[1]})"


def psu_row():
    """The right-sized cabinet supplies (controls run's EL-PSU-RIGHT), with tax: a machine row, and its BYU hours."""
    usd, h, found = GLK.opt_cost("controls", [GLK.PSU_RIGHT])
    if not found:
        return None, 0.0
    return ((f"Cabinet power supplies, right-sized ({GLK.PSU_RIGHT}), with tax", *[u * (1 + TAX) for u in usd],
             False, f"{GLK.options('controls')[1]} {GLK.PSU_RIGHT}"), h)


# R-FACILITY-APART (Sterling, 2026-12-12: "CB 154 work (circuit, exhaust, argon plumbing, LSO, EHS) is a separate
# list, outside the all-in total"): the rows that are facility or approval work, so the $35,000 test can leave them out.
# The field evaluation is an approval of the assembled machine, counted with them (an interpretation).
FACILITY_ROW_KEYS = ("CB 154 circuits", "CB 154 cooling work", "SAF-EXHAUST-RUN", "Field evaluation")


def price_split(rows):
    """(low, exp, high) of the facility and approval rows with their 10 % contingency, of the labor rows, and of the
    sales tax, out of a design's all-in rows."""
    fac, lab, tax = [0.0] * 3, [0.0] * 3, [0.0] * 3
    for r in rows:
        name = r[0]
        if any(k in name for k in FACILITY_ROW_KEYS):
            fac = [fac[i] + r[i + 1] * (1 + CONTINGENCY) for i in range(3)]
        elif "labor" in name or "cabinet build" in name or "shop time" in name:
            lab = [lab[i] + r[i + 1] for i in range(3)]
        elif name.startswith("Sales tax"):
            tax = [tax[i] + r[i + 1] for i in range(3)]
    return dict(facility=tuple(fac), labor=tuple(lab), tax=tuple(tax))


def card_orders(Lb):
    """R-CARDS-POS: the card orders' total at the high prices with tax (for the $10,000 a card a month), and the
    vendors on a purchase order."""
    card, po = 0.0, set()
    for x in Lb:
        if x.get("later"):
            continue
        if x.get("channel") == "PO":
            po.add(x["vendor"])
        elif x.get("channel") in ("PCard", "card"):
            card += x["hi"] * (1 + TAX)
    return dict(card_usd=card, po_vendors=tuple(sorted(po)))


def kit_usd(extra_s2_pairs=0):
    """The safety kit's lines (#412 as trimmed on 2026-12-13: parts.csv S10-S28 less S12, and S2's extra pairs) with tax
    and an allowance for shipping from the kit's own vendors: (low, exp, high), for a bought machine, whose bill has no
    kit lines of its own."""
    lo = hi = 0.0
    vendors = set()
    for i, (_task, vk, _why) in ftlib.KIT.items():
        if not i.startswith("S"):
            continue
        r = S.PARTS[i]
        q = ftlib.KIT_QTY.get(i, float(r["FT1"] or 0))
        lo, hi = lo + q * float(r["unit_low"]), hi + q * float(r["unit_high"])
        vendors.add(vk)
    r = S.PARTS["S2"]
    lo, hi = lo + extra_s2_pairs * float(r["unit_low"]), hi + extra_s2_pairs * float(r["unit_high"])
    ship = (sum(v[0] for k, v in ftlib.NEW_SHIP.items() if k in vendors),
            sum(v[1] for k, v in ftlib.NEW_SHIP.items() if k in vendors))
    t = tri(lo * (1 + TAX) + ship[0], hi * (1 + TAX) + ship[1])
    return t


def safety_rows(d, commercial=False):
    """Rows for the gate's fixes, the gate baseline's items the lean FT-1 lacks, and the field evaluation. The safety
    kit (#412) is in an assembled design's bill (ftlib.KIT); a bought machine gets it here as one row."""
    rows, hours = [], 0.0
    src = GLK.options("safety")[1]
    fix_ids = GLK.SAFETY_FIX_IDS if not commercial else ["SAF-O2-STROBE"]
    extra_ids = [i for i in GLK.SAFETY_EXTRA_IDS if i != "SAF-BAGOUT"]
    for label, ids in (("Safety gate's fixes", fix_ids),
                       ("Safety gate's baseline items the lean FT-1 doesn't list", extra_ids)):
        usd, h, found = GLK.opt_cost("safety", ids)
        if found:
            rows.append((f"{label} ({', '.join(found)}), with tax and shipping", *usd, False, src))
            hours += h
    if "SAF-BAGOUT" in GLK.SAFETY_EXTRA_IDS:
        rows.append(("Filter-change bag-out kit less its scoop (SAF-BAGOUT's bags and butyl gloves; S18 has the "
                     "scoop), estimate", *GLK.BAGOUT_LESS_SCOOP, False, src))
        hours += GLK.options("safety")[0]["SAF-BAGOUT"]["hours"]
    if commercial:
        rows.append(("Safety kit (#412 as trimmed on 2026-12-13: parts.csv S10-S28 less S12, and a third pair of S2), "
                     "with tax and shipping", *kit_usd(extra_s2_pairs=1), False,
                     "desktop-lpbf/fast-track/parts.csv; day0/safety-equipment.md"))
    usd, h, found = GLK.opt_cost("safety", [GLK.FIELD_EVAL_ID])
    if found:
        rows.append(("Field evaluation by an approved agency (SAF-FIELD-EVAL), estimate", *usd, False,
                     f"{src}; IFC 2024 319.3.2"))
        hours += h
    return rows, hours


def gate_safety(d, las):
    """(strict pass, pass if confirmed, [rules failed even if confirmed], [rules failed until confirmed])."""
    rs = GLK.check(d, las, optimistic=False)
    ro = GLK.check(d, las, optimistic=True)
    hard = [f"{x['rule']}: {x['why']}" for a in ro["areas"].values() for x in a["failed"]]
    hard_ids = {h.split(":")[0] for h in hard}
    conds = [f"{x['rule']}: {x['why']}" for a in rs["areas"].values() for x in a["failed"] if x["rule"] not in hard_ids]
    return rs["pass"], ro["pass"], hard, conds

# ---- the evaluation ---------------------------------------------------------------------------------------------
def evaluate(d, detail=False):
    if d["family"] != "diy":
        return evaluate_commercial(d, detail)
    L = lines_for(d)
    d0 = d
    d = dict(d, _kit_missing=GLK.kit_missing([x["id"] for x in L]))      # the gate reads the kit from the bill
    rkey, rmeta = route_of(d)
    v = ROUTES[rkey]
    done = dict(v["done"])
    made_extra = [0.0, 0.0, 0.0]
    shop = [0.0, 0.0, 0.0]
    if rkey.startswith("v2"):
        shop = list(v["hours"])
    hand = float(v["lab_h"])
    changes = [0.0, 0.0]
    bedm = lv(d, "bed").meta
    t3pieces_wd = None
    cube_wd = None
    if d["bed"] in ("t3", "d40_then_t3"):
        tr = lv(d, "t3_route").meta
        if d["t3_route"] in ("xometry", "mix_cheap", "mix_fast"):
            u = (tr["usd"][0], (tr["usd"][0] + tr["usd"][1]) / 2, tr["usd"][1])
            made_extra = [made_extra[i] + u[i] for i in range(3)]
            t3pieces_wd = card_rule(v, S.T3_VENDOR_USD[d["t3_route"]], tr["arr_wd"])
        else:
            shop = [shop[i] + tr["shop_h"][i] for i in range(3)]
        hand += tr["hand_h"]
    if d["bed"] == "d25":
        usd, arr, h = S.D25_X
        if rkey.startswith("v1"):
            made_extra = [m + usd for m in made_extra]
            a = card_rule(v, {"Xometry": usd}, (arr, arr + 1))
            done["FT-1"] = (max(done["FT-1"][0], a[0]), max(done["FT-1"][1], a[1]))
        else:
            shop = [shop[i] + h[i] for i in range(3)]
    if d["chamber"] == "cube":
        usd, arr, h = S.CUBE_X
        if rkey.startswith("v1"):
            made_extra = [m + usd for m in made_extra]
            cube_wd = card_rule(v, {"Xometry": usd}, (arr, arr + 1))
        else:
            shop = [shop[i] + h[i] for i in range(3)]
    las = lv(d, "laser").meta
    for var, key in (("piston", "changes_h"), ("powder", "redraw_h"), ("window", "redraw_h"), ("frame", "hours"),
                     ("monitoring", "hours"), ("t3_gas", "redraw_h"), ("d40_gas", "redraw_h")):
        x = S.LEVELS[var].get(d.get(var, "na"))
        h = x.meta.get(key, (0.0, 0.0)) if x is not None else (0.0, 0.0)
        changes = [changes[0] + h[0], changes[1] + h[1]]
    changes = [changes[0] + las["backend_h"] * 0.5, changes[1] + las["backend_h"]]
    mon = lv(d, "monitoring").meta.get("extra_usd")
    if mon:
        made_extra = [made_extra[0] + mon[0], made_extra[1] + sum(mon) / 2, made_extra[2] + mon[1]]
    made_extra[1] = (made_extra[0] + made_extra[2]) / 2 if made_extra[1] == 0 else made_extra[1]
    sched = schedule(d, L, done, t3pieces_wd, cube_wd)
    fac, fac_h, fac_note = circuit_cost(d, las)
    prow, p_h = psu_row()
    if d["chamber"] == "cube":
        fac = [fac[0], fac[1] + 750.0, fac[2] + 1500.0]
    srows, s_h = safety_rows(d)
    if prow is not None:
        srows, s_h = list(srows) + [prow], s_h + p_h
    if INCLUDE_FACILITY and las["cooling"] == "water" and d.get("cooling") in S.LEVELS["cooling"]:
        cm = lv(d, "cooling").meta            # #411's allowance for Facilities' side: the tie-in or the new circuit
        if cm.get("fac_usd"):
            a_, b_ = cm["fac_usd"]
            srows = list(srows) + [(f"{cm['fac_row']}, estimate", a_, (a_ + b_) / 2, b_, False,
                                    "desktop-lpbf/fast-track/cooling/README.md §4 (#411): an allowance")]
    ap = argon_powder(d, sched, L)
    shop_t = (shop[0], shop[1], shop[2])
    rows, total, hrs, n_orders = allin(d, L, sched, rkey, made_extra, shop_t, hand, changes, ap, fac,
                                       extra_rows=srows, extra_h=fac_h + s_h, fac_note=fac_note)
    risk_usd = (0.0, las["risk_p"] * (las["price_mid"] if las["risk_lose_price"] else 400.0),
                las["price_mid"] if las["risk_lose_price"] else 400.0)
    rows.insert(len(rows) - 1, (f"Used-laser risk allowance: {las['risk_text']} (p = {las['risk_p']:.2f}), estimate",
                                *risk_usd, False, "expected value p x loss; the high end has the loss in full"))
    total = [total[i] + risk_usd[i] for i in range(3)]
    cab = CAB_H["ft0"][0] + CAB_H["rest"][0], CAB_H["ft0"][1] + CAB_H["rest"][1], CAB_H["ft0"][2] + CAB_H["rest"][2]
    rows.append((f"Control cabinet build at ${LABOR_RATE:.0f}/h: {cab[0]:.0f} / {cab[1]:.0f} / {cab[2]:.0f} h "
                 "(controls run, estimate)", *[h * LABOR_RATE for h in cab], False, CAB_SRC))
    total = [total[i] + cab[i] * LABOR_RATE for i in range(3)]
    hrs = [hrs[i] + cab[i] for i in range(3)]
    s, basis = subscores(d)
    fs = function_score(s)
    strict, if_conf, fails, conds = gate_safety(d, las)
    split = price_split(rows)
    cards = card_orders(sched["Lb"])
    rw = S.RISK_WEEKS * 5
    wd = (sched["wd"][0], sched["wd"][1] + las["risk_p"] * rw, sched["wd"][2] + (rw if las["risk_p"] >= 0.1 else 0.0))
    out = dict(design=d0, safety=strict, safety_if_confirmed=if_conf, safety_fails=fails, safety_conditions=conds,
               function=fs, sub=s, weeks=(wd[0] / 5, wd[1] / 5, wd[2] / 5), price=tuple(total),
               shop_h=shop_t, labor_h=tuple(hrs), milestone=sched["ms"],
               date=(str(ftlib.date_of_wd(wd[0])), str(ftlib.date_of_wd(wd[1])), str(ftlib.date_of_wd(wd[2]))),
               price_facility=split["facility"], price_labor=split["labor"], price_tax=split["tax"],
               card_usd=cards["card_usd"], po_vendors=cards["po_vendors"],
               cylinders=2 if any(x["id"] == "G2b" for x in L) else 1)
    if detail:
        out.update(lines=L, rows=rows, sched=sched, basis=basis, ap=ap, n_orders=n_orders,
                   chain_early=chain_of(sched["tasks"], sched["f"], sched["ms"], 0),
                   chain_mid=chain_of(sched["tasks"], sched["mid"], sched["ms"], 0),
                   chain_late=chain_of(sched["tasks"], sched["f"], sched["ms"], 1))
    return out


def evaluate_sibling_machine(d, m, detail=False):
    """A machine from the commercial run's options.csv: its all-in plus the field evaluation and the gate's room
    items; its weeks (no field evaluation, 1-3 week approvals) re-timed with the gate's tracks."""
    pre = d.get("field_eval") == "prebooked"
    circuits = [dict(id="the machine's circuit (in the commercial run's all-in and weeks)", volts=120, breaker_a=20,
                     receptacle_a=20, loads_a=[12.0], assigned_to=None, confirmed_free=True)]
    kw = dict(power_w=m["process"]["power_W"], argon_lpm=20.0, circuits=circuits, field_eval_prebooked=pre)
    listed = "UL 2011" in m["ul2011"] and "none" not in m["ul2011"]
    rs = GLK.G.check(GLK.G.bought_machine(m["label"], listed_ul2011=listed, class1_certified=m["class1"], **kw))
    ro = GLK.G.check(GLK.G.bought_machine(m["label"], listed_ul2011=listed, class1_certified=True, interlock_pl="d",
                                          window_od_1070=7.0, **kw))
    if m.get("crowd_or_kit") or m.get("gate_pass_sibling") == "no":
        rs = dict(rs, **{"pass": False})
    nw = GLK.needs_weeks(ro)
    par = [max([nw[g][0][i] for g in ("light", "powder") if g in nw] or [0]) for i in range(3)]
    after = [sum(nw[g][0][i] for g in ("test_data", "class1", "field_eval", "listed") if g in nw) for i in range(3)]
    fb = (0.4, 1.0, 1.0)                                  # the first build after the approvals (estimate)
    wk = [max(m["weeks3"][i], par[i] + fb[i]) + after[i] for i in range(3)]
    srows, s_h = safety_rows(d, commercial=True)
    rows = [("Machine all-in (commercial run: machine, freight, duty, install, software, S3, S4, electrical, tax, "
             "contingency, BYU hours)", *m["usd3"], False, m["source"])] + srows
    total = [sum(r[i + 1] for r in rows) + (CONTINGENCY * sum(x[i + 1] for x in srows)) for i in range(3)]
    rows.append(("Contingency on the added rows, 10 %", *[CONTINGENCY * sum(x[i + 1] for x in srows) for i in range(3)],
                 False, ""))
    total = [sum(r[i + 1] for r in rows) for i in range(3)]
    s, basis = subscores(d)
    hard = [f"{x['rule']}: {x['why']}" for a in ro["areas"].values() for x in a["failed"]]
    hard_ids = {h.split(":")[0] for h in hard}
    conds = [f"{x['rule']}: {x['why']}" for a in rs["areas"].values() for x in a["failed"] if x["rule"] not in hard_ids]
    if not rs["pass"] and not conds:
        conds = ["the commercial run: no laser class, interlocks or O2 level published"]
    wd = [x * 5 for x in wk]
    out = dict(design=d, safety=rs["pass"], safety_if_confirmed=ro["pass"], safety_fails=hard, safety_conditions=conds,
               function=function_score(s), sub=s, weeks=tuple(wk), price=tuple(total), shop_h=(0.0, 0.0, 0.0),
               labor_h=(s_h, s_h, s_h), milestone="first build on the machine after the field evaluation",
               date=tuple(str(ftlib.date_of_wd(x)) for x in wd))
    if detail:
        out.update(lines=[dict(id=d["family"], item=m["label"], lo=m["usd3"][0], hi=m["usd3"][2], vendor=m["vendor"],
                               status=m["status"])], rows=rows, basis=basis, sched=None, chain_early=[], chain_late=[])
    return out


def evaluate_commercial(d, detail=False):
    m = lv(d, "family").meta
    if m.get("sibling"):
        return evaluate_sibling_machine(d, m, detail)
    crew = int(d["crew"])
    k = CREW_FACTOR[crew]
    circ = S.CIRCUITS[m["circuit"]]
    # The safety gate's template for a bought machine: unknowns fail closed (strict); "if confirmed" = the maker
    # certifies Class 1 at its power with a PL d interlock and an OD 7 window, still not UL 2011 listed (none found)
    pre = d.get("field_eval") == "prebooked"
    circuits = [dict(id="1PA-12 (sheet E1.0: planned for the MX120)", volts=120, breaker_a=20, receptacle_a=20,
                     loads_a=[12.0], assigned_to=None, confirmed_free=True)]
    kw = dict(power_w=m["process"]["power_W"], argon_lpm=20.0, circuits=circuits, field_eval_prebooked=pre)
    rs = GLK.G.check(GLK.G.bought_machine(m["label"], listed_ul2011=False, class1_certified=None, **kw))
    ro = GLK.G.check(GLK.G.bought_machine(m["label"], listed_ul2011=False, class1_certified=True, interlock_pl="d",
                                          window_od_1070=7.0, **kw))
    nw = GLK.needs_weeks(ro)
    par = [5 * max([nw[g][0][i] for g in ("light", "powder") if g in nw] or [0]) for i in range(3)]
    after = [5 * sum(nw[g][0][i] for g in ("test_data", "class1", "field_eval", "listed") if g in nw) for i in range(3)]
    first = (2 * k, 5 * k)
    inst = (m["install_wd"][0] * k, m["install_wd"][1] * k)
    build = [m["lead_wd"][0] + inst[0], (sum(m["lead_wd"]) + sum(inst)) / 2, m["lead_wd"][1] + inst[1]]
    fm = (first[0], sum(first) / 2, first[1])
    w3 = [max(build[i], par[i]) + after[i] + fm[i] for i in range(3)]
    wd = [w3[0], w3[2]]
    wdm = w3[1]
    site = []
    for i in ("S2", "S3", "S4", "G1", "G2", "G10b"):
        r = S.PARTS[i]
        q = 2 if i == "S2" else 1
        site.append((i, r["item"][:60], q * float(r["unit_low"]), q * float(r["unit_high"])))
    if d["site"] == "cb154":
        site = [x for x in site if x[0] not in ("S3", "S4")]
    if d["cylinder"] == "wall":
        site = [x for x in site if x[0] != "G10b"] + [("CYLW", "wall bracket and chain", 40.0, 90.0)]
    gb = LC.price("glove_bag")
    if d["handling"] == "glove_bag":
        site.append(("GB1", "glove bag", gb[0], gb[1]))
    elif d["handling"] == "glovebox":
        site.append(("GBX", "Cleatech glovebox", 1330.0, 1450.0))
    goods = [m["usd"][0] + sum(x[2] for x in site), 0, m["usd"][1] + sum(x[3] for x in site)]
    goods[1] = (goods[0] + goods[2]) / 2
    ap = LC.argon_powder()
    rows = [("Machine and site parts", *goods, True, m["source"]),
            ("Machine freight (not taxed), estimate", *tri(*m["freight"]), False, "estimate"),
            ("Argon", *tri(*ap["argon_usd"]), True, "as the lean FT-1 (estimate)"),
            ("AlSi10Mg powder (a machine this size takes more: x3, estimate)", *[3 * x for x in tri(*ap["powder_usd"])],
             True, "estimate"),
            ("Consumables", *tri(*LC.price("consumables")), True, "estimate")]
    taxable = [sum(r[i + 1] for r in rows if r[4]) for i in range(3)]
    rows.append((f"Sales tax, {TAX * 100:.2f} %", *[TAX * t for t in taxable], False, "on goods"))
    if INCLUDE_FACILITY:
        rows.append(("CB 154 circuit work, estimate", *tri(*circ["usd"]), False, circ["text"]))
    srows, s_h = safety_rows(d, commercial=True)
    rows.extend(srows)
    sub = [sum(r[i + 1] for r in rows) for i in range(3)]
    rows.append(("Contingency, 10 %", *[CONTINGENCY * s_ for s_ in sub], False, ""))
    hrs = [(inst[0] + first[0]) * HOURS_A_DAY * crew + 16 + s_h, 0, (inst[1] + first[1]) * HOURS_A_DAY * crew + 40 + s_h]
    hrs[1] = (hrs[0] + hrs[2]) / 2
    rows.append(("Installation, training and first builds at $30/h", *[h * LABOR_RATE for h in hrs], False, "estimate"))
    total = [sum(r[i + 1] for r in rows) for i in range(3)]
    s, basis = subscores(d)
    hard = [f"{x['rule']}: {x['why']}" for a in ro["areas"].values() for x in a["failed"]]
    hard_ids = {h.split(":")[0] for h in hard}
    conds = [f"{x['rule']}: {x['why']}" for a in rs["areas"].values() for x in a["failed"] if x["rule"] not in hard_ids]
    strict, if_conf, fails = rs["pass"], ro["pass"], hard
    out = dict(design=d, safety=strict, safety_if_confirmed=if_conf, safety_fails=fails, safety_conditions=conds,
               function=function_score(s), sub=s, weeks=(wd[0] / 5, wdm / 5, wd[1] / 5), price=tuple(total),
               shop_h=(0.0, 0.0, 0.0), labor_h=tuple(hrs), milestone="first coupons on the machine",
               date=(str(ftlib.date_of_wd(wd[0])), str(ftlib.date_of_wd(wdm)), str(ftlib.date_of_wd(wd[1]))))
    if detail:
        out.update(lines=[dict(id=x[0], item=x[1], lo=x[2], hi=x[3], vendor="", status="quote") for x in site],
                   rows=rows, basis=basis, sched=None, chain_early=[], chain_late=[])
    return out


LEAN = dict(family="diy", laser="L1", chamber="box", bed="d40", t3_route="na", piston="thorlabs", powder="slot3_as_drawn",
            frame="g3", route="outside", dump="eksma", window="d100", site="buy", handling="glove_bag", cylinder="stand",
            pump="yes", controls="rtc4_refurb_pc", monitoring="deferred", crew="1")


if __name__ == "__main__":
    import time
    t = time.time()
    r = evaluate(LEAN, detail=True)
    print("lean FT-1 as costed (lean/README, 2026-12-13: $47,500 / $58,500 / $69,500 before the gate's rows and circuit "
          "work; Jan 19 - Feb 15)")
    print("  price", [round(x) for x in r["price"]], "weeks", [round(x, 2) for x in r["weeks"]], r["date"])
    print("  function", round(r["function"], 3), {k: round(v, 2) for k, v in r["sub"].items()})
    print("  safety", r["safety"], r["safety_fails"], r["safety_conditions"])
    for row in r["rows"]:
        print(f"    {row[0][:60]:60s} {row[1]:10.0f} {row[2]:10.0f} {row[3]:10.0f}")
    print("  chain early", r["chain_early"])
    d = dict(LEAN, laser="L1v2", bed="t3", t3_route="xometry", piston="zaber_vsr20a", powder="t3_hopper", frame="g4b",
             dump="ophir", crew="2")
    r = evaluate(d, detail=True)
    print("T3 design", [round(x) for x in r["price"]], [round(x, 2) for x in r["weeks"]], r["date"], round(r["function"], 3))
    print("  chain early", r["chain_early"])
    print("time a design", (time.time() - t) / 2)
