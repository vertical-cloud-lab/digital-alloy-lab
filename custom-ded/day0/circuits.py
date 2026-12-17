"""CB 154's circuits for both machines: who gets which circuit, what Facilities installs, how many breaker spaces and how
much load panel 1PA needs, and what the work costs (issue 512, 2026-12-17).

    python custom-ded/day0/circuits.py   # standard library only, < 1 s; writes out/circuits.md and out/circuits.json,
                                         # and the allocation table in facilities-request.md (between its markers)

Two machines want circuits in CB 154 at about the same time:
- the aluminum LPBF, FT-1 (PR 294): its laser's 208/240 V 15 A two-pole circuit (1PA-3,5 if that circuit is live, else
  a new one) and, since the $35,000 cut plan of 2026-12-17, a new 120 V 20 A circuit for its TEYU CW-6000DN chiller.
  The rest of FT-1 needs a 120 V 20 A circuit with nothing else on it;
- the copper DED, CuDED-1 (issue 469): one of the routes in routes.py, and building chilled water (or, if Facilities
  refuses the tie-in, a circuit for a chiller of its own).

Facilities visited CB 154 on the morning of 2026-12-17. One request covering both machines lets them do the work in one
visit. The DED's loads and routes come from ../design/power_budget.py and routes.py (imported). The LPBF's numbers are
copied from PR 294's branch with links; this file doesn't read that branch. Costs are estimates from public data, priced
with routes.py's model, and are not quotes. Facilities' work sits outside FT-1's $35,000 hardware cap
(budget-35k/README.md, "Cooling": the chiller's circuit "is Facilities' work and sits outside the cap").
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

# ----------------------------------------------------------------------------------------------------------------
# 1. What each machine needs
# ----------------------------------------------------------------------------------------------------------------
LPBF_SRC = "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/06ca8fe4/desktop-lpbf/fast-track"
NEEDS = [
    dict(key="L-A", machine="LPBF", what="FT-1's laser, IPG YLR-400-SM-EOS (label: 1/N/PE 200-240 VAC, 10 A)",
         volts=208, poles=2, amps=10.0,
         circuit="208/240 V two-pole, 15 A (IPG: a breaker of 20 A or less), with a lockable disconnect within reach",
         src=f"[control/power-budget.csv]({LPBF_SRC}/control/power-budget.csv) row A; "
             f"[day0/cb154-facility.md]({LPBF_SRC}/day0/cb154-facility.md)"),
    dict(key="L-C", machine="LPBF", what="FT-1's chiller, TEYU CW-6000DN (110 V 60 Hz, 7.5-17.4 A at 110 V)",
         volts=120, poles=1, amps=17.4,
         circuit="120 V 20 A, dedicated (or larger, by the chiller's nameplate: 17.4 A is over 80 % of 20 A)",
         src=f"[control/power-budget.csv]({LPBF_SRC}/control/power-budget.csv) row C; "
             f"[budget-35k/README.md]({LPBF_SRC}/budget-35k/README.md) \"Cooling\""),
    dict(key="L-B", machine="LPBF", what="the rest of FT-1: PC, scan-head and heater supplies, controls (15.2 A peak)",
         volts=120, poles=1, amps=15.2, circuit="120 V 20 A with nothing else on it",
         src=f"[control/power-budget.csv]({LPBF_SRC}/control/power-budget.csv) row B"),
    dict(key="D-1", machine="DED", what="CuDED-1: the 1 kW laser and the rest of the machine (routes.py)",
         volts=208, poles=None, amps=None, circuit="one of routes.py's routes (below)",
         src="[`routes.md`](routes.md); [`../design/out/power-budget.md`](../../design/out/power-budget.md)"),
    dict(key="D-C", machine="DED", what="CuDED-1's own chiller, TEYU CWFL-1000BNP, only if Facilities refuses the "
                                         "chilled-water tie-in (220-240 V, 2.3-15.6 A at 60 Hz, 3.25 kW at most)",
         volts=208, poles=2, amps=15.6, circuit="208/240 V two-pole 20 A; a buck-boost on 208 V",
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
# 2. What CB 154 has (byu-vcl PR 441's inventory, sheet E1.0 as the LPBF summarized it)
# ----------------------------------------------------------------------------------------------------------------
INV = "https://github.com/vertical-cloud-lab/byu-vcl/blob/32cb492/docs/lab-tour/electrical/inventory.csv"
EXISTING = [
    dict(key="1PA-3,5", what="two-pole circuit, 20 A assumed; E1.0 drew it for the atomizer heat exchanger's 230 V 10 A "
                             "Type F receptacle, which was never installed",
         where="the blank-covered box C3 beside the heat exchanger, inside the enclosure (x 1.05 m, y 0.03 m, 0.32 m up)",
         unknown="whether it was pulled to that box and is live, and its breaker", q="A2",
         fact="circuit_1pa35_amps"),
    dict(key="twist-lock", what="Hubbell 30 A twist-lock, plate \"120/208V 3Ø 5W\" (NEMA L21-30R); not on E1.0",
         where="the sink backsplash, outside the enclosure (x 7.85 m, y 1.95 m, 1.1 m up)",
         unknown="its panel and breaker, what it was installed for, and whether it is free", q="A7",
         fact="twistlock_amps"),
    dict(key="1PA-12", what="NEMA 5-20R on 1PA-12, drawn for a planned 120 V metal printer whose maker asked for 35 A",
         where="not traced in the videos", unknown="whether the printer was bought and the circuit is free", q="A9",
         fact="circuit_1pa12_free"),
    dict(key="IEC 60309", what="the atomizer's red 400Y/231 V receptacle on the 45 kVA transformer, fused at 40 A",
         where="the enclosure's page-top wall behind the vacuum pump (x 4.0 m)",
         unknown="its listed rating; whether a second machine may share the secondary", q="B3, C1", fact="xfmr_kva"),
]

# ----------------------------------------------------------------------------------------------------------------
# 3. The LPBF's jobs, priced with routes.py's model (the DED's are routes.py's routes)
# ----------------------------------------------------------------------------------------------------------------
RUN_REUSE_M = dict(low=0.0, expected=3.0, high=6.0)   # estimate: the blank box to FT-1's laser, if FT-1 stands off it


def lpbf_jobs(case: str = "expected") -> dict[str, dict]:
    rb = RT.ft(RT.RUN_M[case]) * 1.1          # panel 1PA to the enclosure, as the DED's new circuit (question A5)
    rr = RT.ft(RUN_REUSE_M[case]) * 1.1
    new_120 = dict(
        material=[("brk_1p20", 1), ("thhn12", lambda: 3 * rb), ("emt12", lambda: rb), ("fittings", 1),
                  ("rcpt_520", 1), ("labels", 1)],
        labor=[("mobilize", 1), ("emt12", lambda: rb), ("wire12", lambda: 3 * rb), ("brk1p", 1), ("rcpt", 1),
               ("test", 0.5)],
        design_h=(0, 2), permit=(0, 250), lead_wk=(2, 8))
    return {
        "lpbf_a_reuse": dict(
            name="FT-1's laser on 1PA-3,5: confirm the breaker (20 A or less), fit a lockable 30 A two-pole switch and "
                 "the laser's receptacle (6-20R assumed) at the blank box, extended to FT-1 if needed",
            material=[("disc_2p30", 1), ("rcpt_620", 1), ("emt12", lambda: rr), ("thhn12", lambda: 3 * rr),
                      ("fittings", 0.5), ("labels", 1)],
            labor=[("mobilize", 0.5), ("emt12", lambda: rr), ("wire12", lambda: 3 * rr), ("disc", 1), ("rcpt", 1),
                   ("test", 0.5)],
            design_h=(0, 2), permit=(0, 250), lead_wk=(0.5, 3)),
        "lpbf_a_new": dict(
            name="FT-1's laser on a new two-pole 15 A circuit from 1PA (what the LPBF asks for; IPG allows up to 20 A): "
                 "a 2-pole breaker, #12 copper in 1/2 in. EMT, a lockable 30 A switch and the laser's receptacle",
            material=[("brk_2p20", 1), ("thhn12", lambda: 3 * rb), ("emt12", lambda: rb), ("fittings", 1),
                      ("disc_2p30", 1), ("rcpt_620", 1), ("labels", 1)],
            labor=[("mobilize", 1), ("emt12", lambda: rb), ("wire12", lambda: 3 * rb), ("brk2p", 1), ("disc", 1),
                   ("rcpt", 1), ("test", 1)],
            design_h=(0, 4), permit=(0, 250), lead_wk=(2, 8)),
        "lpbf_c_new": dict(name="FT-1's chiller on a new 120 V 20 A circuit from 1PA, #12 copper in 1/2 in. EMT, a "
                                "5-20R", **new_120),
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
# 4. The allocations: one per answer to the two questions that decide it (A2: is 1PA-3,5 live? A7: is the twist-lock
#    free?). FT-1's laser wants a breaker of 20 A or less (IPG), which 1PA-3,5 matches and the twist-lock's 30 A
#    doesn't; the DED is the only machine that can use a 30 A three-phase circuit. So 1PA-3,5 goes to FT-1's laser and
#    the twist-lock to the DED.
# ----------------------------------------------------------------------------------------------------------------
JPT = next(la for la in PB.LASERS if la["key"] == "L1000w")
SCEN = {s["key"]: s for s in PB.SCEN}
PLANS = [
    dict(key="I", when="1PA-3,5 is live, and the twist-lock is free",
         assign=[("L-A", "1PA-3,5", "lpbf_a_reuse"), ("L-C", "new 120 V 20 A", "lpbf_c_new"),
                 ("D-1", "the twist-lock, route (b''): a JPT- or IPG-class laser", "b''")]),
    dict(key="II", when="1PA-3,5 is live; the twist-lock is taken",
         assign=[("L-A", "1PA-3,5", "lpbf_a_reuse"), ("L-C", "new 120 V 20 A", "lpbf_c_new"),
                 ("D-1", "new 208 V 40 A two-pole, route (b'); 50 A for the BOM's Raycus", "b'")],
         alt="the DED on 50 A (b'50) instead of 40 A for the BOM's Raycus, or on 60 A (b'60) for a 1.5 kW laser"),
    dict(key="III", when="1PA-3,5 isn't there or is taken; the twist-lock is free",
         assign=[("L-A", "new 208 V 15 A two-pole", "lpbf_a_new"), ("L-C", "new 120 V 20 A", "lpbf_c_new"),
                 ("D-1", "the twist-lock, route (b''): a JPT- or IPG-class laser", "b''")]),
    dict(key="IV", when="neither",
         assign=[("L-A", "new 208 V 15 A two-pole", "lpbf_a_new"), ("L-C", "new 120 V 20 A", "lpbf_c_new"),
                 ("D-1", "new 208 V 40 A two-pole, route (b'); 50 A for the BOM's Raycus", "b'")],
         alt="the DED on 50 A (b'50) instead of 40 A for the BOM's Raycus, or on 60 A (b'60) for a 1.5 kW laser"),
]
PLAN_ANSWERS = {"I": (True, True), "II": (True, False), "III": (False, True), "IV": (False, False)}


def applicable() -> dict:
    """The plans still possible, from FACILITY's circuit_1pa35_live (A2) and twistlock_free (A7), and where the rest
    of FT-1 goes, from circuit_1pa12_free (A9). None means not answered yet."""
    live, free, p12 = (PB.FACILITY[k]["value"] for k in ("circuit_1pa35_live", "twistlock_free", "circuit_1pa12_free"))
    plans = [p for p, (a2, a7) in PLAN_ANSWERS.items()
             if (live is None or bool(live) == a2) and (free is None or bool(free) == a7)]
    b = ["1PA-12", "new"] if p12 is None else (["1PA-12"] if p12 else ["new"])
    open_q = [q for q, v in (("A2", live), ("A7", free), ("A9", p12)) if v is None]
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
NEW_SPACES = {"lpbf_a_reuse": 0, "lpbf_a_new": 2, "lpbf_c_new": 1, "lpbf_b_new": 1, "lpbf_b_1pa12": 0,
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


def plan_rows() -> list[dict]:
    rows = []
    for p in PLANS:
        for b_key in ("lpbf_b_1pa12", "lpbf_b_new"):
            keys = [j for _, _, j in p["assign"]] + [b_key]

            def build(case, keys=keys):
                lj, dj = lpbf_jobs(case), ded_jobs(case)
                return merged([lj[k] if k in lj else dj[k] for k in keys])

            def separate(case, keys=keys):
                lj, dj = lpbf_jobs(case), ded_jobs(case)
                return [lj[k] if k in lj else dj[k] for k in keys]

            together = cost3(build)
            ded_key = next(j for n, _, j in p["assign"] if n == "D-1")
            ded_alone = cost3(lambda case, k=ded_key: ded_jobs(case)[k])
            apart = tuple(sum(RT.route_cost(j)["total"][i] for j in separate(c))
                          for i, c in enumerate(("low", "expected", "high")))
            lpbf_only = cost3(lambda case, keys=keys: merged([lpbf_jobs(case)[k] for k in keys
                                                              if k in lpbf_jobs(case)]))
            items = [("L-A", (NEED["L-A"]["amps"],) * 2), ("L-C", (NEED["L-C"]["amps"],)),
                     ("L-B", (NEED["L-B"]["amps"],))]
            ded_route = next(j for n, _, j in p["assign"] if n == "D-1")
            ded_amps = DED_LINE[ded_route]()
            on_1pa = items + [("D-1", ded_amps)]
            ph_all = phase_loads(on_1pa)
            ph_no_tl = phase_loads(items) if ded_route == "b''" else ph_all
            rows.append(dict(plan=p["key"], when=p["when"], b=("1PA-12" if b_key == "lpbf_b_1pa12" else "new"),
                             assign=p["assign"], alt=p.get("alt", ""), keys=keys,
                             spaces=sum(NEW_SPACES[k] for k in keys),
                             together=together, apart=apart, lpbf_alone=lpbf_only, ded_alone=ded_alone,
                             lpbf_share=tuple((la + tg - da) / 2 for la, tg, da in zip(lpbf_only, together, ded_alone)),
                             ded_share=tuple((da + tg - la) / 2 for la, tg, da in zip(lpbf_only, together, ded_alone)),
                             lead=build("expected")["lead_wk"], ded_route=ded_route,
                             ded_cap=RT.capacity(next(r for r in RT._route_defs() if r["key"] == ded_route)["scen"]),
                             phases_all=ph_all, phases_lpbf=ph_no_tl))
    return rows


# ----------------------------------------------------------------------------------------------------------------
# 5. Heat into CB 154 from both machines (for Facilities' question F5)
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
    L = ["# CB 154's circuits for both machines (generated by `circuits.py`; do not edit by hand)", "",
         f"For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512), {READ}. Two machines "
         "want circuits in CB 154: the aluminum LPBF (FT-1, PR 294) and the copper DED (CuDED-1). BYU Facilities "
         "visited the room on the morning of 2026-12-17; what they found isn't recorded here yet. Asking for both "
         "machines at once lets Facilities do the work in one visit. **Costs are estimates from public data, priced "
         "with [`routes.py`](../routes.py)'s model, not quotes.** Facilities' work sits outside FT-1's $35,000 hardware "
         "cap (PR 294's `budget-35k/README.md`).", ""]
    ap = applicable()
    L += [f"**Which plan applies now:** {ap['note']}. Set `circuit_1pa35_live` (A2), `twistlock_free` (A7) and "
          "`circuit_1pa12_free` (A9) in `power_budget.py`'s `FACILITY` to `True` or `False` as Facilities answers, "
          "then rerun; the plans that no longer apply drop out of the request's table.", ""]
    L += ["## 1. What each machine needs", "", "| Key | Machine | What | Circuit | Source |", "|---|---|---|---|---|"]
    for n in NEEDS:
        L.append(f"| {n['key']} | {n['machine']} | {n['what']} | {n['circuit']} | {n['src']} |")
    k = kva_at_most()
    L += ["", f"At most, with every load at its maximum: **FT-1 about {k['ft1']:.1f} kVA** (its three circuits, the "
          f"chiller at 120 V) and **CuDED-1 {k['ded_jpt']:.1f} kVA** with a 1 kW JPT-class laser, "
          f"{k['ded_raycus']:.1f} kVA with the BOM's Raycus RFL-C1000 (`power_budget.py`), on the chilled-water "
          "tie-in. Both together: "
          f"{k['ft1'] + k['ded_jpt']:.1f}-{k['ft1'] + k['ded_raycus']:.1f} kVA."]
    L += ["", "## 2. What CB 154 has that could serve them", "",
          f"From byu-vcl PR 441's inventory of the room as built ([`inventory.csv`]({INV}), positions in plan meters "
          "from the Facilities plan's page-left and page-top walls) and sheet E1.0 as the LPBF summarized it.", "",
          "| Circuit | What it is | Where | Not known | Question |", "|---|---|---|---|---|"]
    for e in EXISTING:
        L.append(f"| {e['key']} | {e['what']} | {e['where']} | {e['unknown']} | {e['q']} |")
    L += ["", "**Who gets what:** FT-1's laser wants a breaker of 20 A or less (IPG), which 1PA-3,5's assumed 20 A "
          "matches and the twist-lock's 30 A doesn't, while the DED is the only machine that can use a 30 A "
          "three-phase circuit. So 1PA-3,5 goes to FT-1's laser and the twist-lock to the DED. FT-1's chiller needs a "
          "new circuit in every case: E1.0's seven 120 V 20 A circuits (1PA-4, -10, -12, -14, -16, -18 and -20) are all assigned, and 1PA-12, if it is free, goes to the rest of FT-1.", ""]
    L += ["## 3. The four allocations", "",
          "Two answers decide which applies: whether 1PA-3,5 is live (question A2) and whether the twist-lock is free "
          "(A7). Each row is priced twice, with the rest of FT-1 on 1PA-12 (if free, A9) and on a new circuit. "
          "\"Together\" is one visit for everything; \"apart\" prices each job as its own work order. **The shares "
          "split the one visit evenly where the machines share it:** each machine pays half of what its own jobs would "
          "cost alone plus half of what they add to the other's (the Shapley split of two parties), so the shared "
          "mobilization, permit and trip are halved, and the two shares add up to \"together\".", "",
          "| Plan | When | FT-1's laser | FT-1's chiller | The DED | The rest of FT-1 | New spaces in 1PA | "
          "Together, low-high (expected) | Apart, expected | FT-1's share / the DED's, expected | Lead time | "
          "DED's largest laser, strict (JPT-class / Raycus-class) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        a = {n: (sup, j) for n, sup, j in r["assign"]}
        t, ap, ls, ds = r["together"], r["apart"], r["lpbf_share"], r["ded_share"]
        cap = r["ded_cap"]
        L.append(f"| {r['plan']} | {r['when']} | {a['L-A'][0]} | {a['L-C'][0]} | {a['D-1'][0]} | {r['b']} | "
                 f"{r['spaces']} | {RT.money_range(t[0], t[2])} ({money(t[1])}) | {money(ap[1])} | "
                 f"{money(ls[1])} / {money(ds[1])} | "
                 f"{r['lead'][0]:g}-{r['lead'][1]:g} weeks | {cap['strict']:,} W / {cap['strict_raycus']:,} W |")
    L += ["", "Alternatives:"]
    for p in PLANS:
        if not p.get("alt"):
            continue
        r = next(x for x in rows if x["plan"] == p["key"] and x["b"] == "1PA-12")
        keys = [k if k != "b'" else "c'1" for k in r["keys"]]
        alt = cost3(lambda case, keys=keys: merged([lpbf_jobs(case)[k] if k in lpbf_jobs(case) else
                                                    ded_jobs(case)[k] for k in keys]))
        L.append(f"- Plan {p['key']}: {p['alt']}; or the DED on the atomizer's receptacle instead (c'1, never both "
                 f"at once, if B3 allows it): two spaces fewer and about {money(r['together'][1] - alt[1])} less in "
                 f"one visit ({money(alt[1])} instead of {money(r['together'][1])}).")
    L += ["- In every plan, a new run from 1PA could carry the new circuits for both machines in one conduit; that "
          "saves labor but derates the conductors (NEC 310.15(C)(1)), so it is Facilities' call.",
          "- **If Facilities refuses the DED's chilled-water tie-in**, the DED's own chiller needs two more spaces "
          f"and a two-pole 20 A circuit, about {money(cost3(lambda c: lpbf_jobs(c)['ded_chiller'])[1])} on its own "
          f"(estimate), or rides on the DED's circuit, which then has to be {chiller_on_ded_text()} on a 208 V route "
          "([`../design/out/power-budget.md`](../../design/out/power-budget.md) section 7).", ""]
    L += ["## 4. Load on panel 1PA", "",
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
    L += ["", "1PA-3,5 and 1PA-12 are in E1.0's design already (the heat exchanger's 10 A and the printer), so on "
          "plan I with 1PA-12 the only load E1.0 didn't plan for is FT-1's chiller and the DED; the twist-lock's "
          "panel is not known.", ""]
    L += ["## 5. Heat into CB 154 from both machines (question F5)", "",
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
    L += ["## 6. What to ask (in the request)", "",
          "- **First: Facilities' notes from the Dec 17 visit.** Anything they read at panel 1PA (its directory, "
          "1PA-3,5's breaker and where it ends, spare spaces) or about the twist-lock answers A2, A3, A7 and A9 and "
          "picks the plan above.",
          "- **One work order for both machines,** with the split of the cost between the two projects (the "
          "shares in section 3, or Facilities' own split), so FT-1's part can be charged apart from its hardware "
          "budget.",
          "- **FT-1's chiller: its nameplate decides the circuit.** TEYU gives the CW-6000DN 7.5-17.4 A at 110 V. "
          "A chiller's circuit is sized from the minimum circuit ampacity and maximum overcurrent protection on its "
          "nameplate (NEC 440.4(B), 440.32, 440.22), not from the 80 % rule, so if its MCA is over 20 A the circuit is "
          "25 or 30 A with #10 copper and a 5-30R, not the 20 A the LPBF plans. Worth reading off the unit (or "
          "TEYU's manual) before the request goes out.", ""]
    L += ["## 7. Line items", "", "Each job alone, expected (`routes.py`'s prices and hours; sources in "
          "[`routes.md`](routes.md) section 6):", "", "| Job | Total, low-high (expected) | Lead time |",
          "|---|---|---|"]
    lj = lpbf_jobs()
    for k in lj:
        t = cost3(lambda c, k=k: lpbf_jobs(c)[k])
        L.append(f"| {lj[k]['name']} | {RT.money_range(t[0], t[2])} ({money(t[1])}) | "
                 f"{lj[k]['lead_wk'][0]:g}-{lj[k]['lead_wk'][1]:g} weeks |")
    for k in ("b''", "b'", "c'1"):
        r = ded_jobs()[k]
        t = cost3(lambda c, k=k: ded_jobs(c)[k])
        L.append(f"| the DED, route ({k}): {r['name'][0].lower() + r['name'][1:]} | {RT.money_range(t[0], t[2])} "
                 f"({money(t[1])}) | "
                 f"{r['lead_wk'][0]:g}-{r['lead_wk'][1]:g} weeks |")
    L.append("")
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
    L = ["| If Facilities finds | FT-1's laser | FT-1's chiller | The DED | New spaces in 1PA | Both, one visit, "
         "estimate (expected) |", "|---|---|---|---|---|---|"]
    ap = applicable()
    verb = "applies" if len(ap["plans"]) == 1 else "apply"
    both_b = len(ap["b"]) == 2          # A9 not answered: 1PA-12's rows, the new circuit's in brackets
    for r in rows:
        if r["b"] != ap["b"][0] or r["plan"] not in ap["plans"]:
            continue
        a = {n: sup for n, sup, _ in r["assign"]}
        t = r["together"]
        spaces, cost = f"{r['spaces']}", f"{RT.money_range(t[0], t[2])} ({money(t[1])})"
        if both_b:
            new_b = next(x for x in rows if x["plan"] == r["plan"] and x["b"] == "new")
            spaces += f" ({new_b['spaces']})"
            cost = f"{RT.money_range(t[0], t[2])} ({money(t[1])}; {money(new_b['together'][1])})"
        L.append(f"| {r['when']} | {a['L-A']} | {a['L-C']} | {a['D-1']} | {spaces} | {cost} |")
    L.append("")
    where = {True: "In brackets: with the rest of FT-1 on a new 120 V circuit too, if 1PA-12 isn't free.",
             False: ("With the rest of FT-1 on 1PA-12 (A9)." if ap["b"] == ["1PA-12"]
                     else "With the rest of FT-1 on a new 120 V circuit, since 1PA-12 isn't free (A9).")}[both_b]
    L.append(where + " Estimates from public data (`circuits.py`), not quotes; Facilities' own figures replace them."
             + ("" if len(ap["plans"]) == 4 else f" Only {ap['plans_text']} still {verb} (`FACILITY`); the others "
                                                 "are left out."))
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
    js = dict(read=READ, applicable=applicable(), needs=NEEDS, existing=EXISTING, kva_at_most=kva_at_most(),
              plans=[{k: v for k, v in r.items()} for r in rows], heat=HEAT, heat_ded_chiller=HEAT_DED_CHILLER)
    (OUT / "circuits.json").write_text(json.dumps(js, indent=1, default=str))
    if "<!-- allocation-table:start -->" in REQUEST.read_text():
        replace_block(REQUEST, "allocation-table", request_table(rows))
    print("applies now:", applicable()["note"])
    for r in rows:
        t = r["together"]
        print(f"plan {r['plan']:3s} B on {r['b']:6s} spaces {r['spaces']}  together {money(t[1]):>7s} "
              f"({money(t[0])}-{money(t[2])})  apart {money(r['apart'][1]):>7s}  FT-1 {money(r['lpbf_share'][1]):>6s}  "
              f"busiest phase {max(r['phases_all']):.1f} A")


if __name__ == "__main__":
    main()
