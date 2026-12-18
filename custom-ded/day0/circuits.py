"""CB 154's circuits for both machines: who gets which circuit, what Facilities installs, how many breaker spaces and how
much load panel 1PA needs, and what the work costs (issue 512; Facilities' walkthrough of 2026-12-17 folded in on
2026-12-18).

    python custom-ded/day0/circuits.py   # standard library only, < 1 s; writes out/circuits.md and out/circuits.json,
                                         # and the allocation table in facilities-request.md (between its markers)

Two machines want circuits in CB 154:
- the aluminum LPBF, FT-1 (PR 294). Facilities walked the room on the morning of 2026-12-17 (issue 455): 208 V is the
  design voltage, since 220/240 V would need a transformer, and FT-1's laser gets a new 208 V circuit through an
  existing conduit, about $1,000 and a day of work. Sterling's work order (Dec 17-18) asks for a 20 A two-pole breaker,
  a lockable disconnect near the machine and a dedicated 120 V 20 A circuit for FT-1's TEYU CW-6000DN chiller.
  Facilities picks the laser's receptacle from its cut sheet; NEMA L6-20R was suggested. The rest of FT-1 needs a
  120 V 20 A circuit with nothing else on it (1PA-12 if it is free);
- the copper DED, CuDED-1 (issue 469): one of the routes in routes.py, and building chilled water (or, if Facilities
  refuses the tie-in, a circuit for a chiller of its own).

FT-1's circuits are settled by its work order, so one answer picks the DED's plan: whether the twist-lock at the sink is
free (question A7). A second, whether 1PA-12 is free (A9), says where the rest of FT-1 goes. The DED's loads and routes
come from ../design/power_budget.py and routes.py (imported). The LPBF's numbers are copied from PR 294's branch and
issue 455 with links; this file doesn't read that branch. Costs are estimates: routes.py's public-data model, and that
model scaled to the figure Facilities gave for FT-1's laser circuit (`new_208_circuit_usd` in FACILITY). They are not
quotes. Facilities' work sits outside FT-1's $35,000 hardware cap (budget-35k/README.md, "Cooling").
"""
from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
REQUEST = HERE / "facilities-request.md"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


RT = _load("routes", HERE / "routes.py")
PB = RT.PB
READ = RT.READ
WALK = PB.WALK
WALK_MD = f"[issue 455]({WALK}) (Facilities' walkthrough, 2026-12-17)"
SUGGEST_URL = PB.SUGGEST.split(", ")[1]
SUGGEST_MD = f"[Sterling's follow-up in issue 512]({SUGGEST_URL})"

# ----------------------------------------------------------------------------------------------------------------
# 1. What each machine needs
# ----------------------------------------------------------------------------------------------------------------
LPBF_SRC = "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/06ca8fe4/desktop-lpbf/fast-track"
NEEDS = [
    dict(key="L-A", machine="LPBF", what="FT-1's laser, IPG YLR-400-SM-EOS (label: 1/N/PE 200-240 VAC, 10 A)",
         volts=208, poles=2, amps=10.0,
         circuit="a new 208 V two-pole circuit through an existing conduit with a 20 A breaker (IPG: 20 A or less), a "
                 "lockable disconnect near the machine, and the receptacle Facilities picks from the laser's cut sheet "
                 "(NEMA L6-20R suggested): in Sterling's work order of Dec 17-18",
         src=f"[control/power-budget.csv]({LPBF_SRC}/control/power-budget.csv) row A; {WALK_MD}; {SUGGEST_MD}"),
    dict(key="L-C", machine="LPBF", what="FT-1's chiller, TEYU CW-6000DN (110 V 60 Hz, 7.5-17.4 A at 110 V)",
         volts=120, poles=1, amps=17.4,
         circuit="120 V 20 A, dedicated, in the same work order (or larger, by the chiller's nameplate: 17.4 A is over "
                 "80 % of 20 A; question A8)",
         src=f"[control/power-budget.csv]({LPBF_SRC}/control/power-budget.csv) row C; "
             f"[budget-35k/README.md]({LPBF_SRC}/budget-35k/README.md) \"Cooling\"; {WALK_MD}"),
    dict(key="L-B", machine="LPBF", what="the rest of FT-1: PC, scan-head and heater supplies, controls (15.2 A peak)",
         volts=120, poles=1, amps=15.2, circuit="120 V 20 A with nothing else on it (not in the work order)",
         src=f"[control/power-budget.csv]({LPBF_SRC}/control/power-budget.csv) row B"),
    dict(key="D-1", machine="DED", what="CuDED-1: the 1 kW laser and the rest of the machine (routes.py)",
         volts=208, poles=None, amps=None, circuit="one of routes.py's routes (below), at 208 V",
         src="[`routes.md`](routes.md); [`../design/out/power-budget.md`](../../design/out/power-budget.md)"),
    dict(key="D-C", machine="DED", what="CuDED-1's own chiller, TEYU CWFL-1000BNP, only if Facilities refuses the "
                                         "chilled-water tie-in (220-240 V, 2.3-15.6 A at 60 Hz, 3.25 kW at most)",
         volts=208, poles=2, amps=15.6, circuit="208 V two-pole 20 A; a buck-boost unless 208 V holds (A6)",
         src="[`../design/out/power-budget.md`](../../design/out/power-budget.md) section 7, from TEYU's page"),
]
NEED = {n["key"]: n for n in NEEDS}


def kva_at_most() -> dict:
    """Each machine's apparent power with every load at its maximum (kVA): FT-1 from its three circuits (the
    chiller at 120 V, conservatively), the DED from power_budget.py with a 1 kW JPT-class or the BOM's Raycus."""
    ft1 = (NEED["L-A"]["amps"] * 208 + NEED["L-C"]["amps"] * 120 + NEED["L-B"]["amps"] * 120) / 1000
    b40 = next(s for s in PB.SCEN if s["key"] == "b40")
    ded = {k: PB.check(b40, next(la for la in PB.LASERS if la["key"] == k), "strict")["total_va"] / 1000
           for k in ("L1000w", "L1000r")}
    return dict(ft1=ft1, ded_jpt=ded["L1000w"], ded_raycus=ded["L1000r"])

# ----------------------------------------------------------------------------------------------------------------
# 2. What CB 154 has (byu-vcl PR 441's inventory, sheet E1.0 as the LPBF summarized it, and the walkthrough)
# ----------------------------------------------------------------------------------------------------------------
INV = "https://github.com/vertical-cloud-lab/byu-vcl/blob/32cb492/docs/lab-tour/electrical/inventory.csv"
EXISTING = [
    dict(key="existing conduit", what="the conduit Facilities will pull FT-1's new laser circuit through; which one "
                                      "isn't recorded (perhaps the one E1.0 drew for 1PA-3,5 to box C3: an inference)",
         where="from the panel into the enclosure", unknown="its size and fill, and whether it has room for the DED's "
                                                            "circuit too", q="A11", fact="new_208_circuit_usd"),
    dict(key="1PA-3,5", what="two-pole circuit, 20 A assumed; E1.0 drew it for the atomizer heat exchanger's 230 V 10 A "
                             "Type F receptacle, which was never installed. FT-1 no longer needs it",
         where="the blank-covered box C3 beside the heat exchanger, inside the enclosure (x 1.05 m, y 0.03 m, 0.32 m up)",
         unknown="whether it was pulled to that box and is live, and its breaker", q="A2",
         fact="circuit_1pa35_amps"),
    dict(key="twist-lock", what="Hubbell 30 A twist-lock, plate \"120/208V 3Ø 5W\" (NEMA L21-30R), 208 V as Facilities "
                                "confirmed on Dec 17; not on E1.0",
         where="the sink backsplash, outside the enclosure (x 7.85 m, y 1.95 m, 1.1 m up)",
         unknown="its panel and breaker, what it was installed for, whether it is free, and whether it is on a GFCI "
                 "breaker", q="A7", fact="twistlock_amps"),
    dict(key="1PA-12", what="NEMA 5-20R on 1PA-12, drawn for a planned 120 V metal printer whose maker asked for 35 A",
         where="not traced in the videos", unknown="whether the printer was bought and the circuit is free", q="A9",
         fact="circuit_1pa12_free"),
    dict(key="IEC 60309", what="the atomizer's red 400Y/231 V receptacle on the 45 kVA transformer, fused at 40 A",
         where="the enclosure's page-top wall behind the vacuum pump (x 4.0 m)",
         unknown="its listed rating; whether a second machine may share the secondary", q="B3, C1", fact="xfmr_kva"),
]

# ----------------------------------------------------------------------------------------------------------------
# 3. The jobs, priced with routes.py's model (the DED's are routes.py's routes)
# ----------------------------------------------------------------------------------------------------------------
def lpbf_jobs(case: str = "expected") -> dict[str, dict]:
    rb = RT.ft(RT.RUN_M[case]) * 1.1          # panel 1PA to the enclosure, as the DED's new circuit (question A5)
    new_120 = dict(
        material=[("brk_1p20", 1), ("thhn12", lambda: 3 * rb), ("emt12", lambda: rb), ("fittings", 1),
                  ("rcpt_520", 1), ("labels", 1)],
        labor=[("mobilize", 1), ("emt12", lambda: rb), ("wire12", lambda: 3 * rb), ("brk1p", 1), ("rcpt", 1),
               ("test", 0.5)],
        design_h=(0, 2), permit=(0, 250), lead_wk=(2, 8))
    return {
        "lpbf_a_wo": dict(
            name="FT-1's laser on a new 208 V two-pole 20 A circuit through an existing conduit (the work order): a "
                 "2-pole 20 A breaker, #10 copper pulled in (Facilities sized the circuit at about 30 A), a lockable "
                 "30 A two-pole switch and an L6-20R",
            material=[("brk_2p20", 1), ("thhn10", lambda: 3 * rb), ("fittings", 0.5), ("disc_2p30", 1),
                      ("rcpt_l620", 1), ("labels", 1)],
            labor=[("mobilize", 1), ("wire10", lambda: 3 * rb), ("brk2p", 1), ("disc", 1), ("rcpt", 1), ("test", 1)],
            design_h=(0, 4), permit=(0, 250), lead_wk=(0.5, 2)),
        "lpbf_c_new": dict(name="FT-1's chiller on a new 120 V 20 A circuit from 1PA (the work order), #12 copper in "
                                "1/2 in. EMT, a 5-20R", **new_120),
        "lpbf_b_new": dict(name="the rest of FT-1 on a new 120 V 20 A circuit (if 1PA-12 isn't free)", **new_120),
        "lpbf_b_1pa12": dict(name="the rest of FT-1 on 1PA-12, if the printer it was drawn for isn't there: confirm "
                                  "and label", material=[("labels", 0.5)], labor=[("mobilize", 0.5), ("test", 0.5)],
                             design_h=(0, 0), permit=(0, 0), lead_wk=(0.5, 2)),
        "ded_chiller": dict(name="the DED's own chiller on a new two-pole 20 A circuit (only if the tie-in is refused)",
                            material=[("brk_2p20", 1), ("thhn12", lambda: 3 * rb), ("emt12", lambda: rb),
                                      ("fittings", 1), ("rcpt_620", 1), ("labels", 1)],
                            labor=[("mobilize", 1), ("emt12", lambda: rb), ("wire12", lambda: 3 * rb), ("brk2p", 1),
                                   ("rcpt", 1), ("test", 0.5)],
                            design_h=(0, 2), permit=(0, 250), lead_wk=(2, 8)),
    }


def ded_jobs(case: str = "expected") -> dict[str, dict]:
    return {r["key"]: r for r in RT._route_defs(case)}


def job(key: str, case: str = "expected") -> dict:
    lj = lpbf_jobs(case)
    return lj[key] if key in lj else ded_jobs(case)[key]


def in_existing_conduit(j: dict) -> dict:
    """The same job with no new conduit: the conductors pulled through one already there (as Facilities plans for
    FT-1's laser). Drops the EMT's material and labor and half the fittings."""
    return dict(j, material=[(k, (0.5 if k == "fittings" else q)) for k, q in j["material"] if not k.startswith("emt")],
                labor=[x for x in j["labor"] if not x[0].startswith("emt")])


def no_trip(j: dict) -> dict:
    """The same job done on a visit that is happening anyway: no mobilization of its own."""
    return dict(j, labor=[x for x in j["labor"] if x[0] != "mobilize"])


def without_disconnect(j: dict) -> dict:
    """The same job without its lockable switch (material and labor)."""
    return dict(j, material=[m for m in j["material"] if not m[0].startswith("disc")],
                labor=[x for x in j["labor"] if x[0] != "disc"])


def second_in_conduit(j: dict) -> dict:
    """A second circuit pulled into the conduit run for the first, on the same visit: no conduit, half the fittings,
    and no design hours or permit of its own. Two 120 V 20 A circuits (four current-carrying #12 and a shared
    ground) fit a 1/2 in. EMT and keep 24 A after derating (NEC 310.15(C)(1)), enough for 20 A."""
    return dict(in_existing_conduit(j), design_h=(0, 0), permit=(0, 0))


SPUR_M = dict(low=3.0, expected=5.0, high=10.0)   # estimate: from the end of FT-1's conduit to the DED's spot (A11)
DED_OCPD = {"b'": 40, "b'50": 50, "b'60": 60}


def own_size(route: str) -> str:
    return next(k[4:] for k, _ in job(route)["material"] if k.startswith("thhn") and k != "thhn10")


def shared_size(route: str) -> str | None:
    """The DED's conductor size if it shares FT-1's conduit: the route's own, or #6 if derating needs it; None if
    even #6 isn't enough."""
    for size in dict.fromkeys((own_size(route), "6")):
        if shared_conduit(DED_OCPD[route], size)["laser"]["ok"]:
            return size
    return None


def via_ft1_conduit(route: str, case: str = "expected") -> dict:
    """The DED's two-pole circuit pulled through FT-1's conduit (if it has room, A11) and on in a short new spur from
    its end to the DED (SPUR_M, estimate): new EMT only for the spur, and #6 if derating needs it."""
    j, own, size = job(route, case), own_size(route), shared_size(route)
    spur = RT.ft(SPUR_M[case]) * 1.1
    swap = lambda k: (k[:4] + size) if k == f"thhn{own}" else (k[:4] + size) if k == f"wire{own}" else k
    return dict(j, material=[(swap(k), (spur if k.startswith("emt") else q)) for k, q in j["material"]],
                labor=[(swap(k), (spur if k.startswith("emt") else q)) for k, q in j["labor"]])


def merged(jobs: list[dict]) -> dict:
    """One visit: the jobs' material and labor together, one mobilization (the largest), the design hours summed, one
    permit (the largest) and the longest lead time."""
    mob = max((q for j in jobs for k, q in j["labor"] if k == "mobilize"), default=0)
    return dict(material=[m for j in jobs for m in j["material"]],
                labor=[x for j in jobs for x in j["labor"] if x[0] != "mobilize"] + [("mobilize", mob)],
                design_h=(sum(j["design_h"][0] for j in jobs), sum(j["design_h"][1] for j in jobs)),
                permit=(max(j["permit"][0] for j in jobs), max(j["permit"][1] for j in jobs)),
                lead_wk=(max(j["lead_wk"][0] for j in jobs), max(j["lead_wk"][1] for j in jobs)))


def cost3(build) -> tuple[float, float, float]:
    """(low, expected, high) total of a job built by `build(case)`: low inputs at the short runs, high at the long."""
    return (RT.route_cost(build("low"))["total"][0], RT.route_cost(build("expected"))["total"][1],
            RT.route_cost(build("high"))["total"][2])


# ----------------------------------------------------------------------------------------------------------------
# 4. The model against Facilities' figure (2026-12-17)
# ----------------------------------------------------------------------------------------------------------------
def calibration() -> dict:
    """routes.py's model priced for the one job Facilities has priced, FT-1's laser on a new 208 V circuit through an
    existing conduit, against Facilities' figure. Facilities' figure came before the lockable disconnect was asked
    for, so the job is priced without it; `ratio_with_disc` is the ratio if the figure included it. `ratio` scales the
    model's expected costs to Facilities' basis."""
    model = cost3(lambda c: without_disconnect(job("lpbf_a_wo", c)))
    with_disc = cost3(lambda c: job("lpbf_a_wo", c))
    fac = PB.fact("new_208_circuit_usd")
    exp = RT.route_cost(without_disconnect(job("lpbf_a_wo", "expected")))
    hours, mat = exp["hours"][1], exp["material"]
    # Facilities' "day of work" taken as the model's expected hours: what the figure leaves per hour for labor once
    # the materials (the model's low to high, no markup) are paid
    implied = ((fac - mat[2]) / hours, (fac - mat[0]) / hours)
    return dict(model=model, facilities=fac, ratio=fac / model[1], model_with_disc=with_disc,
                ratio_with_disc=fac / with_disc[1], hours=hours, material=mat, implied_rate=implied,
                rate=RT.RATE[1], design=exp["design"][1], permit=exp["permit"][1])


K = calibration()["ratio"]


def round5(x: float) -> int:
    """Dollars per hour to the nearest $5."""
    return int(5 * round(x / 5))


def scaled(x: float) -> float:
    """A model cost (expected) scaled to Facilities' basis: the ratio of Facilities' figure to the model's for the same
    job. One data point, so an estimate."""
    return x * K


def ft1_visit(b: str) -> dict:
    """FT-1's circuits on Facilities' visit: Facilities' figure for the laser's circuit, plus what the disconnect, the
    chiller's circuit (the work order) and the rest of FT-1's circuit (1PA-12, or a new one in the chiller's conduit)
    add on that visit, from the model and scaled."""
    disc = tuple(a - x for a, x in zip(cost3(lambda c: job("lpbf_a_wo", c)),
                                       cost3(lambda c: without_disconnect(job("lpbf_a_wo", c)))))
    wo = tuple(d + x for d, x in zip(disc, cost3(lambda c: no_trip(job("lpbf_c_new", c)))))
    if b == "new":
        rest = tuple(a - x for a, x in zip(
            cost3(lambda c: merged([no_trip(job("lpbf_c_new", c)), no_trip(second_in_conduit(job("lpbf_b_new", c)))])),
            cost3(lambda c: no_trip(job("lpbf_c_new", c)))))
    else:
        rest = cost3(lambda c: no_trip(job("lpbf_b_1pa12", c)))
    fac = PB.fact("new_208_circuit_usd")
    return dict(laser=fac, work_order=fac + scaled(wo[1]), rest=rest, rest_k=scaled(rest[1]),
                expected=fac + scaled(wo[1]) + scaled(rest[1]))


# ----------------------------------------------------------------------------------------------------------------
# 5. The plans: FT-1's circuits are the work order's in both; the DED's depends on question A7 (is the twist-lock
#    free?). FT-1's laser wants a breaker of 20 A or less (IPG), so the twist-lock's 30 A suits only the DED, the one
#    machine that can use a 30 A three-phase circuit.
# ----------------------------------------------------------------------------------------------------------------
JPT = next(la for la in PB.LASERS if la["key"] == "L1000w")
SCEN = {s["key"]: s for s in PB.SCEN}
FT1_ASSIGN = [("L-A", "new 208 V 20 A two-pole (work order)", "lpbf_a_wo"),
              ("L-C", "new 120 V 20 A (work order)", "lpbf_c_new")]
PLANS = [
    dict(key="I", when="the twist-lock is free",
         assign=FT1_ASSIGN + [("D-1", "the twist-lock, route (b''): a JPT- or IPG-class laser", "b''")]),
    dict(key="II", when="the twist-lock is taken",
         assign=FT1_ASSIGN + [("D-1", "new 208 V 40 A two-pole, route (b'); 50 A for the BOM's Raycus", "b'")],
         alt="the DED on 50 A (b'50) instead of 40 A for the BOM's Raycus, or on 60 A (b'60) for a 1.5 kW laser"),
]
PLAN_ANSWERS = {"I": True, "II": False}


def applicable() -> dict:
    """The plans still possible, from FACILITY's twistlock_free (A7), and where the rest of FT-1 goes, from
    circuit_1pa12_free (A9). None means not answered yet."""
    free, p12 = (PB.FACILITY[k]["value"] for k in ("twistlock_free", "circuit_1pa12_free"))
    plans = [p for p, a7 in PLAN_ANSWERS.items() if free is None or bool(free) == a7]
    b = ["1PA-12", "new"] if p12 is None else (["1PA-12"] if p12 else ["new"])
    open_q = [q for q, v in (("A7", free), ("A9", p12)) if v is None]
    if len(plans) == 1 and len(b) == 1:
        note = f"plan {plans[0]}, with the rest of FT-1 on {'1PA-12' if b == ['1PA-12'] else 'a new circuit'}"
    else:
        note = (f"plan{'s' if len(plans) > 1 else ''} {', '.join(plans)} "
                f"({', '.join(open_q)} not answered yet)" if open_q else f"plans {', '.join(plans)}")
    plans_text = ("plan " + plans[0]) if len(plans) == 1 else ("plans " + ", ".join(plans[:-1]) + " and " + plans[-1])
    return dict(plans=plans, b=b, open=open_q, note=note, plans_text=plans_text)


DED_LINE = {"b''": lambda: PB.line_currents(SCEN["b3ph"], JPT, "strict"),
            "b'": lambda: PB.line_currents(SCEN["b40"], JPT, "strict"),
            "b'50": lambda: PB.line_currents(SCEN["b50"], JPT, "strict"),
            "b'60": lambda: PB.line_currents(SCEN["b60"], JPT, "strict"),
            "c'1": lambda: ()}
# New breaker spaces in 1PA. FT-1's laser takes two unless Facilities reuses 1PA-3,5's breaker (A2).
NEW_SPACES = {"lpbf_a_wo": 2, "lpbf_c_new": 1, "lpbf_b_new": 1, "lpbf_b_1pa12": 0,
              "ded_chiller": 2, "b''": 0, "b'": 2, "b'50": 2, "b'60": 2, "c'1": 0}


def phase_loads(items: list[tuple[str, tuple[float, ...]]]) -> list[float]:
    """Spread line currents over panel 1PA's three phases, largest first, each on the least-loaded phase(s)."""
    ph = [0.0, 0.0, 0.0]
    for _, amps in sorted(items, key=lambda x: -max(x[1], default=0)):
        if not amps:
            continue
        order = sorted(range(3), key=lambda i: ph[i])
        for i, a in zip(order, sorted(amps, reverse=True)):
            ph[i] += a
    return ph


# NEC Chapter 9 Table 5 (THHN/THWN-2 areas, in2), Table 4 (EMT, 40 % fill for three or more conductors, in2),
# Table 310.16's 90 C column (THHN, for derating) and 310.15(C)(1)'s adjustment for more than three current-carrying
# conductors in a raceway.
THHN_AREA_IN2 = {"12": 0.0133, "10": 0.0211, "8": 0.0366, "6": 0.0507}
EMT_40PCT_IN2 = {"1/2": 0.122, "3/4": 0.213, "1": 0.346, "1-1/4": 0.598}
AMPACITY_90C = {"12": 30, "10": 40, "8": 55, "6": 75}
ADJUST = [(3, 1.0), (6, 0.8), (9, 0.7), (20, 0.5)]   # up to n current-carrying conductors: factor


def shared_conduit(ded_ocpd: int = 40, ded_size: str = "8") -> dict:
    """The DED's two-pole circuit with a neutral (two hots and a neutral of size ded_size, a #10 ground) in the same
    conduit as FT-1's laser circuit (two #10 hots and a #10 ground, sized by Facilities for about 30 A): the smallest
    EMT at 40 % fill, and the DED's conductors' ampacity after derating. The neutral counts as current-carrying: it is
    the common conductor of two phases of a 4-wire wye (NEC 310.15(E)(2)). With the chiller's circuit (#12, three
    wires) too, as a second case."""
    def case(extra):
        wires = [("10", 3)] + [(ded_size, 3), ("10", 1)] + extra
        area = sum(THHN_AREA_IN2[s] * n for s, n in wires)
        emt = next(k for k, a in EMT_40PCT_IN2.items() if a >= area)
        ccc = 2 + 3 + (2 if extra else 0)
        f = next(x for n, x in ADJUST if ccc <= n)
        amp = AMPACITY_90C[ded_size] * f
        lim = min(amp, RT.AMPACITY_75C[ded_size])       # 75 C terminations (NEC 110.14(C))
        return dict(area=area, emt=emt, ccc=ccc, factor=f, ampacity=amp, usable=lim, ok=lim >= ded_ocpd)
    return dict(ded_ocpd=ded_ocpd, ded_size=ded_size, laser=case([]), with_chiller=case([("12", 3)]))


def ded_costs(route: str) -> dict:
    """The DED's route on its own visit and added to FT-1's (no trip of its own), from the model, and both scaled to
    Facilities' figure; the 208 V routes also in an existing conduit, if one with room reaches the DED (A11)."""
    alone = cost3(lambda c: job(route, c))
    added = cost3(lambda c: no_trip(job(route, c)))
    out = dict(alone=alone, added=added, alone_k=scaled(alone[1]), added_k=scaled(added[1]),
               saved_k=scaled(alone[1]) - scaled(added[1]))
    if route in DED_OCPD and shared_size(route):
        conduit = cost3(lambda c: no_trip(via_ft1_conduit(route, c)))
        out.update(conduit=conduit, conduit_k=scaled(conduit[1]), conduit_size=shared_size(route))
    return out


def ft1_items() -> list[tuple[str, tuple[float, ...]]]:
    """FT-1's line currents on 1PA: its laser's two-pole circuit, its chiller and the rest of FT-1."""
    return [("L-A", (NEED["L-A"]["amps"],) * 2), ("L-C", (NEED["L-C"]["amps"],)), ("L-B", (NEED["L-B"]["amps"],))]


def busiest_raycus() -> float:
    """1PA's busiest phase with the BOM's Raycus on a new 50 A circuit (b'50), for the request's question 3."""
    return max(phase_loads(ft1_items() + [("D-1", PB.line_currents(SCEN["b50"], _RAY, "strict"))]))


def plan_rows() -> list[dict]:
    rows = []
    for p in PLANS:
        for b_key in ("lpbf_b_1pa12", "lpbf_b_new"):
            b = "1PA-12" if b_key == "lpbf_b_1pa12" else "new"
            keys = [j for _, _, j in p["assign"]] + [b_key]
            ded_route = next(j for n, _, j in p["assign"] if n == "D-1")
            items = ft1_items()
            ded_amps = DED_LINE[ded_route]()
            ph_all = phase_loads(items + [("D-1", ded_amps)])
            ph_no_tl = phase_loads(items) if ded_route == "b''" else ph_all
            wo = ft1_visit(b)
            ded = ded_costs(ded_route)
            rows.append(dict(plan=p["key"], when=p["when"], b=b, assign=p["assign"], alt=p.get("alt", ""), keys=keys,
                             spaces=sum(NEW_SPACES[k] for k in keys),
                             spaces_ft1=sum(NEW_SPACES[k] for k in keys if k in lpbf_jobs()),
                             ft1=wo, ded=ded, both_k=wo["expected"] + ded["added_k"],
                             ded_lead=job(ded_route)["lead_wk"], ded_route=ded_route,
                             ded_cap=RT.capacity(next(r for r in RT._route_defs() if r["key"] == ded_route)["scen"]),
                             phases_all=ph_all, phases_lpbf=ph_no_tl))
    return rows


# ----------------------------------------------------------------------------------------------------------------
# 6. Heat into CB 154 from both machines (for Facilities' question F5)
# ----------------------------------------------------------------------------------------------------------------
HEAT = [
    ("FT-1's chiller (TEYU CW-6000DN)", 1900, 2500, f"[budget-35k/README.md]({LPBF_SRC}/budget-35k/README.md): "
                                                    "\"puts 1.9-2.5 kW into the room\""),
    ("the rest of FT-1, typical", 558, 558, f"[control/power-budget.csv]({LPBF_SRC}/control/power-budget.csv) row B "
                                            "typical"),
]
_IPG = next(la for la in PB.LASERS if la["key"] == "L1000ipg")
_RAY = next(la for la in PB.LASERS if la["key"] == "L1000r")
HEAT.append(("CuDED-1 on the chilled-water tie-in, a water-cooled 1 kW laser", round(PB.room_heat_tie_in(_IPG)),
             round(PB.room_heat_tie_in(_RAY)),
             "[`../design/out/power-budget.md`](../../design/out/power-budget.md) section 4 (IPG to Raycus)"))
HEAT_DED_CHILLER = ("CuDED-1 with a chiller of its own instead, in place of the line above (everything the DED and its "
                    "chiller draw stays in the room)",
                    round(PB.room_heat_own_chiller(_IPG)), round(PB.room_heat_own_chiller(_RAY)),
                    "[`../design/out/power-budget.md`](../../design/out/power-budget.md) section 7")


def money(x: float) -> str:
    return RT.money(x)


def write_md(rows: list[dict]) -> str:
    cal = calibration()
    L = ["# CB 154's circuits for both machines (generated by `circuits.py`; do not edit by hand)", "",
         f"For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512), {READ}; Facilities' "
         f"walkthrough of 2026-12-17 ([issue 455]({WALK})) folded in on 2026-12-18. Two machines want circuits in CB 154: the "
         "aluminum LPBF (FT-1, PR 294) and the copper DED (CuDED-1). **Costs are estimates, not quotes:** "
         f"[`routes.py`](../routes.py)'s public-data model, and that model scaled to the figure Facilities gave for "
         "FT-1's laser circuit (section 5). Facilities' work sits outside FT-1's $35,000 hardware cap (PR 294's "
         "`budget-35k/README.md`).", ""]
    ap = applicable()
    L += [f"**Which plan applies now:** {ap['note']}. Set `twistlock_free` (A7) and `circuit_1pa12_free` (A9) in "
          "`power_budget.py`'s `FACILITY` to `True` or `False` as Facilities answers, then rerun; the plan that no "
          "longer applies drops out of the request's table.", ""]
    L += ["## 1. What each machine needs", "", "| Key | Machine | What | Circuit | Source |", "|---|---|---|---|---|"]
    for n in NEEDS:
        L.append(f"| {n['key']} | {n['machine']} | {n['what']} | {n['circuit']} | {n['src']} |")
    k = kva_at_most()
    L += ["", f"At most, with every load at its maximum: **FT-1 about {k['ft1']:.1f} kVA** (its three circuits, the "
          f"chiller at 120 V) and **CuDED-1 {k['ded_jpt']:.1f} kVA** with a 1 kW JPT-class laser, "
          f"{k['ded_raycus']:.1f} kVA with the BOM's Raycus RFL-C1000 (`power_budget.py`), on the chilled-water "
          "tie-in. Both together: "
          f"{k['ft1'] + k['ded_jpt']:.1f}-{k['ft1'] + k['ded_raycus']:.1f} kVA."]
    L += ["", "## 2. What Facilities said on 2026-12-17, and FT-1's work order", "",
          f"From {WALK_MD}, where Sterling recorded the walkthrough with Facilities' electrical designer and an "
          "electrician:", "",
          "- **208 V is the design voltage.** The sink's 30 A twist-lock is 208 V, and 220/240 V would need a "
          "transformer, which would cost more. Every laser here takes 208 V at its nominal value (FT-1's IPG "
          "200-240 V; the DED's candidates 200-240 V or 220 V +/-10 %), with the buck-boost question (A6) as before. "
          "The walkthrough didn't name a panel, so panel 1PA's 208Y/120 V is an inference (A1). On a 208 V two-pole "
          "circuit, a laser labeled 1/N/PE (FT-1's IPG) has 120 V to ground on its \"N\" terminal, which is safe only "
          "if the laser fuses and switches both lines: read that in IPG's manual (and the DED's laser's) before the "
          "plug goes on.",
          f"- **FT-1's laser gets a new 208 V circuit** inside the enclosure, run through an existing conduit: about "
          f"30 A, **about ${cal['facilities']:,.0f} and about a day of work**, feasible before the end of the year. "
          "Under PF's $5,000 line, so it skips most of the approval and estimate steps.",
          "- **Sterling's work order (Dec 17-18)** asks for a 20 A two-pole breaker for that circuit (IPG asks for "
          "20 A or less), a lockable disconnect near the machine, and a dedicated 120 V 20 A circuit for FT-1's TEYU "
          "CW-6000DN chiller. Facilities wanted the laser's cut sheet to pick the receptacle; **NEMA L6-20R** "
          f"(250 V 20 A, locking) was suggested ({SUGGEST_MD}). It goes with the 20 A breaker Sterling asked for: at "
          "the \"about 30 A\" first mentioned, it would be an L6-30R, and the breaker would be over IPG's 20 A.",
          "- **Not settled by the walkthrough:** whether the twist-lock is free, what feeds it and whether it is on a "
          "GFCI breaker (A7); whether 1PA-12 is free (A9); panel 1PA's rating, load and spare spaces (A3); which "
          "panel feeds FT-1's new circuit, which conduit it uses and whether that conduit has room for another (A11). "
          "\"About 30 A at 208 V through an existing conduit\" also fits the twist-lock's own circuit: if Facilities "
          "feeds FT-1's laser from it, the twist-lock isn't free for the DED (plan II).", "",
          "So **1PA-3,5 no longer goes to FT-1's laser**, and the plans of 2026-12-17 (I-IV, set by A2, whether "
          "1PA-3,5 is live, and A7) reduce to two, set by the twist-lock alone.", ""]
    L += ["## 3. What CB 154 has that could serve them", "",
          f"From byu-vcl PR 441's inventory of the room as built ([`inventory.csv`]({INV}), positions in plan meters "
          "from the Facilities plan's page-left and page-top walls), sheet E1.0 as the LPBF summarized it, and the "
          "walkthrough.", "",
          "| Circuit | What it is | Where | Not known | Question |", "|---|---|---|---|---|"]
    for e in EXISTING:
        L.append(f"| {e['key']} | {e['what']} | {e['where']} | {e['unknown']} | {e['q']} |")
    L += ["", "**Who gets what:** FT-1's laser and chiller get the work order's two new circuits. The twist-lock's 30 A "
          "is too big for FT-1's laser (IPG wants a breaker of 20 A or less), and the DED is the only machine that can "
          "use a 30 A three-phase circuit, so the twist-lock goes to the DED if it is free. 1PA-12, if it is free, "
          "goes to the rest of FT-1. 1PA-3,5, if it is live and Facilities doesn't reuse it for FT-1's laser, is "
          "nobody's: it could take the DED's own chiller (two-pole 20 A) if the chilled-water tie-in is refused.", ""]
    L += ["## 4. The two plans", "",
          "One answer decides which applies: whether the twist-lock is free (question A7). Each plan is shown with the "
          "rest of FT-1 on 1PA-12 (if free, A9) and on a new circuit. **FT-1's circuits on that visit** are "
          "Facilities' figure for the laser's circuit, plus what the work order's disconnect and chiller circuit and "
          "the rest of FT-1's circuit add, scaled (the rest of FT-1 on a new circuit shares the chiller's conduit). **The DED's circuit** is priced on a visit of its own and added to FT-1's visit (no trip of its "
          "own), by the public-data model and scaled to Facilities' figure (section 5).", "",
          "| Plan | When | FT-1's laser | FT-1's chiller | The DED | The rest of FT-1 | New spaces in 1PA: all / FT-1's | "
          "FT-1's circuits on that visit, scaled | The DED alone: model, low-high (expected); scaled | The DED added to FT-1's "
          "visit, scaled | The DED's lead time | DED's largest laser, strict (JPT-class / Raycus-class) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        a = {n: (sup, j) for n, sup, j in r["assign"]}
        d, cap = r["ded"], r["ded_cap"]
        L.append(f"| {r['plan']} | {r['when']} | {a['L-A'][0]} | {a['L-C'][0]} | {a['D-1'][0]} | {r['b']} | "
                 f"{r['spaces']} / {r['spaces_ft1']} | {money(r['ft1']['expected'])} | "
                 f"{RT.money_range(d['alone'][0], d['alone'][2])} ({money(d['alone'][1])}); {money(d['alone_k'])} | "
                 f"{money(d['added_k'])} | {r['ded_lead'][0]:g}-{r['ded_lead'][1]:g} weeks | "
                 f"{cap['strict']:,} W / {cap['strict_raycus']:,} W |")
    L += ["", "Alternatives:"]
    for p in PLANS:
        if not p.get("alt"):
            continue
        r = next(x for x in rows if x["plan"] == p["key"] and x["b"] == "1PA-12")
        b50, b60, c1 = (ded_costs(k) for k in ("b'50", "b'60", "c'1"))
        L.append(f"- Plan {p['key']}: {p['alt']}: about {money(b50['alone'][1])} and {money(b60['alone'][1])} by the "
                 f"model, {money(b50['alone_k'])} and {money(b60['alone_k'])} scaled; or the DED on the atomizer's "
                 "receptacle instead (c'1, never both at once, if B3 allows it): two spaces fewer, about "
                 f"{money(c1['alone'][1])} by the model.")
        if "conduit" in r["ded"]:
            c = r["ded"]["conduit"]
            s40, s6 = shared_conduit(40, "8"), shared_conduit(50, "6")
            a, b = s40["laser"], s40["with_chiller"]
            short = "" if b["ok"] else ", short of 40 A, so #6"
            c50, c60 = ded_costs("b'50"), ded_costs("b'60")
            L.append(f"- Plan {p['key']}: if the DED's 40 A circuit can go through FT-1's conduit (A11) and on in a "
                     f"new spur of {SPUR_M['low']:g}-{SPUR_M['high']:g} m from its end to the DED (estimate), about "
                     f"{money(c[1])} by the model ({RT.money_range(c[0], c[2])}), {money(r['ded']['conduit_k'])} "
                     f"scaled, on FT-1's visit. With FT-1's laser circuit (three #10), the DED's three #8 and a #10 "
                     f"ground fill {a['area']:.3f} in2: a {a['emt']} in. EMT or larger at 40 % (NEC Chapter 9, Tables "
                     f"4 and 5); {b['emt']} in. with the chiller's circuit too. {a['ccc']} current-carrying conductors "
                     f"take {a['factor'] * 100:.0f} % (NEC 310.15(C)(1)): #8 THHN carries {a['ampacity']:.0f} A, "
                     f"enough for 40 A but not for 50 A; with the chiller's two as well, {b['ccc']} take "
                     f"{b['factor'] * 100:.0f} %, so {b['ampacity']:.1f} A{short} (no next-size-up, as in routes.py). "
                     f"50 or 60 A (b'50, b'60) shared needs #6 ({s6['laser']['ampacity']:.0f} A derated) and a "
                     f"{s6['laser']['emt']} in. conduit: about {money(c50['conduit_k'])} and "
                     f"{money(c60['conduit_k'])} scaled. Facilities' call.")
    L += ["- In every plan, a new run from 1PA could carry the new circuits for both machines in one conduit; that "
          "saves labor but derates the conductors (NEC 310.15(C)(1)), so it is Facilities' call.",
          "- **If Facilities refuses the DED's chilled-water tie-in**, the DED's own chiller needs two more spaces "
          f"and a two-pole 20 A circuit, about {money(cost3(lambda c: lpbf_jobs(c)['ded_chiller'])[1])} on its own by "
          f"the model ({money(scaled(cost3(lambda c: lpbf_jobs(c)['ded_chiller'])[1]))} scaled), or 1PA-3,5 if it "
          f"is live and free (A2), or rides on the DED's circuit, which then has to be {chiller_on_ded_text()} on a "
          "208 V route ([`../design/out/power-budget.md`](../../design/out/power-budget.md) section 7).", ""]
    L += ["## 5. The cost model against Facilities' figure", "",
          f"Facilities priced one job on 2026-12-17: a new 208 V circuit of about 30 A to FT-1's laser through an "
          f"existing conduit, **about ${cal['facilities']:,.0f} and a day of work** ({WALK_MD}). The lockable "
          "disconnect was asked for afterward, so the figure is taken not to include it. `routes.py`'s model, given "
          "the same job (a 2-pole breaker, #10 copper pulled through 15-40 m of existing conduit and an L6-20R, no "
          f"new conduit and no disconnect), gives **{RT.money_range(cal['model'][0], cal['model'][2])}, "
          f"{money(cal['model'][1])} expected**. Facilities' \"day of work\" is about the model's expected "
          f"{cal['hours']:.1f} h, so the hours aren't the difference. What is: ${cal['facilities']:,.0f} less the "
          f"materials (${round(cal['material'][0], -1):,.0f}-{round(cal['material'][2], -1):,.0f} by the model) "
          f"leaves about ${round5(cal['implied_rate'][0])}-{round5(cal['implied_rate'][1])}/h for labor, where the "
          f"model's expected case assumes ${cal['rate']:.0f}/h (the GSA median and an estimating service's rate); "
          f"and the model adds design hours (${cal['design']:,.0f}), a permit (${cal['permit']:,.0f}), a "
          f"{RT.MARKUP * 100:.0f} % markup on materials and a {RT.CONTINGENCY * 100:.0f} % contingency, which an "
          "in-house job this size evidently doesn't carry (question E3).", "",
          f"So this page also gives each cost **scaled to Facilities' basis**: the model's expected cost times "
          f"{cal['ratio']:.2f} (Facilities' figure over the model's expected for the same job). If the figure did "
          f"include the disconnect, the factor is {cal['ratio_with_disc']:.2f} (the model gives "
          f"{money(cal['model_with_disc'][1])} with it), and every scaled cost here is about "
          f"{(1 - cal['ratio_with_disc'] / cal['ratio']) * 100:.0f} % lower. One data point, so these are estimates "
          "too; Facilities' own estimate for each job replaces them (question E1).", ""]
    L += ["## 6. Load on panel 1PA", "",
          "Both machines' loads on panel 1PA, spread over its three phases, largest first, each on the least-loaded "
          "phase (Facilities balances the real panel). Currents at most: FT-1's laser 10 A at 208 V (its label), its "
          "chiller 17.4 A and the rest of FT-1 15.2 A at 120 V, and the DED with a 1 kW JPT-class laser and every load "
          "at its maximum. The rest of FT-1 is on 1PA whether it takes 1PA-12 or a new circuit. Compare with 1PA's "
          "rating and present load (question A3).", "",
          "| Plan | The DED | Per phase, A (A / B / C) | Busiest phase, A | If the twist-lock isn't fed from 1PA |",
          "|---|---|---|---|---|"]
    for r in rows:
        if r["b"] != "1PA-12":
            continue
        pa, pl = r["phases_all"], r["phases_lpbf"]
        alt = (f"{pl[0]:.1f} / {pl[1]:.1f} / {pl[2]:.1f} (busiest {max(pl):.1f})" if r["ded_route"] == "b''" else
               "the same")
        ded = next(sup for n, sup, _ in r["assign"] if n == "D-1")
        L.append(f"| {r['plan']} | {ded} | {pa[0]:.1f} / {pa[1]:.1f} / {pa[2]:.1f} | {max(pa):.1f} | {alt} |")
    L += ["", f"With the BOM's Raycus RFL-C1000 on a new 50 A circuit (route b'50) in plan II, the busiest phase carries "
          f"{busiest_raycus():.1f} A.", "",
          "1PA-12 is in E1.0's design already (the printer), so with 1PA-12 the loads E1.0 didn't plan for are "
          "FT-1's laser and chiller and the DED. E1.0 also put the heat exchanger's 10 A on 1PA-3,5, a receptacle "
          "never installed; if it stays unused, that load is not on 1PA. The twist-lock's panel is not known.", ""]
    L += ["## 7. Heat into CB 154 from both machines (question F5)", "",
          "| Source | Low, W | High, W | Source |", "|---|---|---|---|"]
    lo = hi = 0
    for name, a, b, src in HEAT:
        L.append(f"| {name} | {a:,} | {b:,} | {src} |")
        lo, hi = lo + a, hi + b
    L.append(f"| **Both machines, the DED on the tie-in** | **{lo:,}** | **{hi:,}** | sum |")
    name, a, b, src = HEAT_DED_CHILLER
    lo2, hi2 = lo - HEAT[-1][1] + a, hi - HEAT[-1][2] + b
    L.append(f"| {name} | {a:,} | {b:,} | {src} |")
    L.append(f"| **Both machines, both on chillers** | **{lo2:,}** | **{hi2:,}** | sum |")
    L += ["", "The atomizer's heat goes to building chilled water through its own exchanger and isn't counted; nor is "
          "the dehumidifier's. CB 154's cooling capacity isn't known (question F5).", ""]
    L += ["## 8. What to ask (in the request)", "",
          "- **The twist-lock (A7) first:** whether it is free, what feeds it, and whether it is on a GFCI breaker. "
          "It picks the plan above.",
          "- **Whether the DED's circuit can ride on FT-1's work order or its conduit** (A11): adding it to FT-1's "
          "visit saves a trip, and sharing the existing conduit saves the new run, if the conduit's fill and the "
          "conductors' derating allow it. Or a separate work order when the DED is funded; the estimate is free.",
          "- **FT-1's chiller: its nameplate decides the circuit.** TEYU gives the CW-6000DN 7.5-17.4 A at 110 V. "
          "A chiller's circuit is sized from the minimum circuit ampacity and maximum overcurrent protection on its "
          "nameplate (NEC 440.4(B), 440.32, 440.22), not from the 80 % rule, so if its MCA is over 20 A the circuit is "
          "25 or 30 A with #10 copper and a 5-30R, not the 20 A in the work order. Worth reading off the unit (or "
          "TEYU's manual) before Facilities pulls the wire.", ""]
    L += ["## 9. Line items", "", "Each job alone (`routes.py`'s prices and hours; sources in "
          "[`routes.md`](routes.md) section 6), by the model and scaled to Facilities' figure:", "",
          "| Job | Model, low-high (expected) | Scaled | Lead time |", "|---|---|---|---|"]
    lj = lpbf_jobs()
    for k in lj:
        t = cost3(lambda c, k=k: lpbf_jobs(c)[k])
        L.append(f"| {lj[k]['name']} | {RT.money_range(t[0], t[2])} ({money(t[1])}) | {money(scaled(t[1]))} | "
                 f"{lj[k]['lead_wk'][0]:g}-{lj[k]['lead_wk'][1]:g} weeks |")
    for k in ("b''", "b'", "b'50", "c'1"):
        r = ded_jobs()[k]
        t = cost3(lambda c, k=k: ded_jobs(c)[k])
        L.append(f"| the DED, route ({k}): {r['name'][0].lower() + r['name'][1:]} | {RT.money_range(t[0], t[2])} "
                 f"({money(t[1])}) | {money(scaled(t[1]))} | {r['lead_wk'][0]:g}-{r['lead_wk'][1]:g} weeks |")
    L += ["", f"FT-1's laser circuit is the job Facilities priced, plus the lockable disconnect asked for afterward. "
          f"Facilities' figure, about ${cal['facilities']:,.0f} and a day of work, is taken to be for the circuit alone "
          "(section 5; question E1), and the "
          "job is feasible before the end of the year, so its lead time here is 0.5-2 weeks (estimate). The chiller's "
          "circuit is in the same work order, so it should come at the same time, not after the model's 2-8 weeks.",
          ""]
    return "\n".join(L) + "\n"


def chiller_on_ded_amps() -> dict[str, int]:
    """The two-pole breaker the DED needs at 208 V if its own chiller rides on its circuit: 125 % of the worst leg
    with every load at its maximum, to the next standard size (NEC 210.19(A), 240.6(A))."""
    out = {}
    for key in ("L1000w", "L1000ipg", "L1000r"):
        la = next(x for x in PB.LASERS if x["key"] == key)
        worst = PB.check(SCEN["b60"], la, "strict", PB.LOADS_OWN_CHILLER)["worst_a"]
        out[key] = RT.next_ocpd(1.25 * worst)
    return out


def chiller_on_ded_text() -> str:
    a = chiller_on_ded_amps()
    jpt_ipg = max(a["L1000w"], a["L1000ipg"])
    return (f"{jpt_ipg} A with a JPT- or IPG-class laser and {a['L1000r']} A with the BOM's Raycus"
            if a["L1000r"] != jpt_ipg else f"{jpt_ipg} A")


def request_table(rows: list[dict]) -> str:
    L = ["| If Facilities finds | The DED | New spaces in 1PA, with FT-1's | The DED's circuit, estimate: model "
         "(expected); scaled to Facilities' Dec 17 figure | Added to FT-1's visit, scaled |", "|---|---|---|---|---|"]
    ap = applicable()
    verb = "applies" if len(ap["plans"]) == 1 else "apply"
    both_b = len(ap["b"]) == 2          # A9 not answered: 1PA-12's rows, the new circuit's in brackets
    for r in rows:
        if r["b"] != ap["b"][0] or r["plan"] not in ap["plans"]:
            continue
        a = {n: sup for n, sup, _ in r["assign"]}
        d = r["ded"]
        spaces = f"{r['spaces']}"
        if both_b:
            new_b = next(x for x in rows if x["plan"] == r["plan"] and x["b"] == "new")
            spaces += f" ({new_b['spaces']})"
        L.append(f"| {r['when']} | {a['D-1']} | {spaces} | {RT.money_range(d['alone'][0], d['alone'][2])} "
                 f"({money(d['alone'][1])}); {money(d['alone_k'])} | {money(d['added_k'])} |")
    L.append("")
    where = {True: "In brackets: with the rest of FT-1 on a new 120 V circuit too, if 1PA-12 isn't free (A9).",
             False: ("With the rest of FT-1 on 1PA-12 (A9)." if ap["b"] == ["1PA-12"]
                     else "With the rest of FT-1 on a new 120 V circuit, since 1PA-12 isn't free (A9).")}[both_b]
    L.append(where + " FT-1's work order (laser and chiller) is in every row. Estimates from public data "
             "(`circuits.py`), scaled by the ratio of Facilities' figure for FT-1's laser circuit to the model's for "
             "the same job; not quotes."
             + ("" if len(ap["plans"]) == len(PLANS) else f" Only {ap['plans_text']} still {verb} (`FACILITY`); the "
                                                          "other is left out."))
    return "\n".join(L)


def replace_block(path: Path, name: str, body: str) -> None:
    text = path.read_text()
    pat = re.compile(rf"(<!-- {name}:start -->)\n.*?(<!-- {name}:end -->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"{path.name}: no {name} markers")
    path.write_text(pat.sub(lambda m: m.group(1) + "\n" + body + "\n" + m.group(2), text))


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rows = plan_rows()
    (OUT / "circuits.md").write_text(write_md(rows))
    js = dict(read=READ, walkthrough=WALK, applicable=applicable(), calibration=calibration(), needs=NEEDS,
              existing=EXISTING, kva_at_most=kva_at_most(), plans=[{k: v for k, v in r.items()} for r in rows],
              heat=HEAT, heat_ded_chiller=HEAT_DED_CHILLER)
    (OUT / "circuits.json").write_text(json.dumps(js, indent=1, default=str))
    if "<!-- allocation-table:start -->" in REQUEST.read_text():
        replace_block(REQUEST, "allocation-table", request_table(rows))
    cal = calibration()
    print(f"model for FT-1's laser circuit: {money(cal['model'][0])}-{money(cal['model'][2])} "
          f"({money(cal['model'][1])}); Facilities ${cal['facilities']:,.0f}; ratio {cal['ratio']:.2f}")
    print("applies now:", applicable()["note"])
    for r in rows:
        d = r["ded"]
        print(f"plan {r['plan']:3s} B on {r['b']:6s} spaces {r['spaces']} (FT-1 {r['spaces_ft1']})  FT-1's visit "
              f"{money(r['ft1']['expected']):>7s}  DED alone {money(d['alone'][1]):>7s} (scaled {money(d['alone_k'])})"
              f"  added {money(d['added_k'])}  busiest phase {max(r['phases_all']):.1f} A")


if __name__ == "__main__":
    main()
