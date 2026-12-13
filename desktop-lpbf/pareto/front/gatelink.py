"""The sibling runs' results, wired into the front's evaluator.

- Safety (claude/pareto-safety-20261212, desktop-lpbf/pareto/safety/): ``gate.py`` decides pass/fail. Each design
  is described in the gate's schema, merged onto ``gate.baseline()`` with ``gate.with_changes()``. What a design
  leaves unknown (a used laser's fiber end, a maker's interlock data) is left unknown, so the gate fails it closed:
  that is the strict pass. The same design with those facts assumed as hoped is the pass "if confirmed". The gate's
  approval tracks set the order network's approval tasks, and its fixes (``options.csv``, role ``fix``, plus the
  baseline's PPE and powder items the lean FT-1 doesn't list) go into the price.
- Controls (claude/pareto-controls-20261212, desktop-lpbf/pareto/controls/): the circuit plans (``EL-CIRC-*``,
  ``EL-LASER-*``) and right-sized cabinet supplies (``EL-PSU-RIGHT``) with their costs.

Sibling CSVs are read from the checkout when the branch is merged in, else from the fetched remote ref.
"""
from __future__ import annotations

import copy
import csv
import functools
import io
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
PARETO = HERE.parent
REPO = PARETO.parent.parent


def sibling_csv(area: str, name: str = "options.csv") -> tuple[list[dict], str]:
    """Rows of desktop-lpbf/pareto/<area>/<name>, and where they came from (checkout or remote ref)."""
    p = PARETO / area / name
    if p.exists():
        return list(csv.DictReader(open(p))), f"desktop-lpbf/pareto/{area}/{name} (merged)"
    ref = f"origin/claude/pareto-{area}-20261212"
    try:
        txt = subprocess.run(["git", "-C", str(REPO), "show", f"{ref}:desktop-lpbf/pareto/{area}/{name}"],
                             capture_output=True, text=True, check=True).stdout
    except subprocess.CalledProcessError:
        return [], "not landed"
    sha = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", ref], capture_output=True, text=True).stdout.strip()
    return list(csv.DictReader(io.StringIO(txt))), f"{ref} at {sha}: desktop-lpbf/pareto/{area}/{name}"


# ---- the gate ---------------------------------------------------------------------------------------------------
SAFETY_DIR = PARETO / "safety"
sys.path.insert(0, str(SAFETY_DIR))
import gate as G  # noqa: E402  (the safety run's gate.py, merged into this branch)

GATE_VERSION = G.GATE_VERSION
GATE_SRC = "desktop-lpbf/pareto/safety/gate.py (claude/pareto-safety-20261212)"

# Per laser: rated power, whether its hardware interlock input is documented, whether its fiber end is known to be
# an affixed collimator, and its current (controls run's power-budget.md; 10 A from the 200-240 V label where the
# laser isn't in that table). False = the listing doesn't show it: the gate fails it closed until the seller shows it.
LASER_GATE = {
    "L1": dict(power_w=400, interlock=True, fiber=True, amps=10.0, why=""),
    "L1b": dict(power_w=200, interlock=True, fiber=True, amps=10.0, why=""),
    "L1d": dict(power_w=400, interlock=True, fiber=False, amps=10.0, why="no fiber in the listing's photos"),
    "L1g": dict(power_w=500, interlock=True, fiber=False, amps=10.0, why="no label; fiber end not shown"),
    "L1h": dict(power_w=400, interlock=True, fiber=False, amps=10.0, why="collimator unknown"),
    "L1v1": dict(power_w=300, interlock=True, fiber=True, amps=8.8, why=""),
    "L1v2": dict(power_w=300, interlock=True, fiber=True, amps=8.8, why=""),
    "L1v3": dict(power_w=200, interlock=True, fiber=True, amps=6.1, why=""),
    "L1v9": dict(power_w=330, interlock=False, fiber=False, amps=13.7,
                 why="Raycus module: interlock loop and collimator are ours to add, not documented"),
    "L1p3": dict(power_w=500, interlock=False, fiber=False, amps=10.0, why="PRC: not IPG's interface"),
    "L1c": dict(power_w=500, interlock=True, fiber=True, amps=8.1, why=""),
}

# Circuit plans (controls run's options.csv; the gate's needs set the weeks). Weeks: low / expected / high.
CIRCUIT_PLANS = {
    "C": dict(label="laser on 1PA-3,5 at 208 V (receptacle changed), cabinet on 1PA-12: no new circuit",
              opt={"120": "EL-CIRC-C", "208": "EL-CIRC-C"}, new=0, weeks=(1.0, 2.0, 4.0),
              weeks_src="controls options.csv EL-CIRC-C lead 14 days (receptacle change); gate CIRCUIT_CONFIRM 0.5/1/2",
              needs="1PA-3,5 unused (planned for the atomizer's heat exchanger) and the MX120 not coming (1PA-12)"),
    "A": dict(label="one new circuit: a 120 V laser on 1PA-12 and the cabinet on a new 120 V 20 A circuit; a 208 V "
                    "laser on a new two-pole circuit and the cabinet on 1PA-12",
              opt={"120": "EL-CIRC-A", "208": "EL-LASER-L1e"}, new=1, weeks=(2.0, 4.0, 8.0),
              weeks_src="gate CIRCUIT_NEW 2/4/8 weeks", needs="the MX120 not coming (1PA-12)"),
    "D": dict(label="two new circuits (nothing taken from existing circuits)",
              opt={"120": "EL-CIRC-D", "208": "EL-LASER-L1"}, new=2, weeks=(2.0, 4.0, 8.0),
              weeks_src="gate CIRCUIT_NEW 2/4/8 weeks (both by one work order)", needs="nothing"),
}
PSU_RIGHT = "EL-PSU-RIGHT"     # the cabinet fits one 20 A circuit by nameplate only with right-sized supplies

# Safety rows added to every assembled design: the gate's fixes and the gate baseline's items the lean FT-1 lacks.
# The synthesis (2026-12-12): #412's safety kit (parts.csv S10-S28, in every design's lines through ftlib.KIT) now
# supplies the signs and labels (SAF-SIGNS), the respirators (SAF-RESP), the flame-resistant coats and heat gloves
# (SAF-FR), bonding (SAF-BOND) and the dry sand (SAF-SAND, in S19's spill kit), so those rows are no longer added;
# SAF-BAGOUT is counted without its scoop (S18 has one). The rest the kit doesn't have.
SAFETY_FIX_IDS = ["SAF-BEAMCATCH", "SAF-WIN-CAM", "SAF-O2-STROBE"]
SAFETY_EXTRA_IDS = ["SAF-BAGOUT", "SAF-EXHAUST-RUN"]
SAFETY_KIT_REPLACES = ["SAF-SIGNS", "SAF-RESP", "SAF-FR", "SAF-BOND", "SAF-SAND"]
BAGOUT_LESS_SCOOP = (84.0, 116.5, 149.0)   # SAF-BAGOUT's bags ($47-100) and butyl gloves ($37-49), its notes
FIELD_EVAL_ID = "SAF-FIELD-EVAL"

# The gate's fields the kit supplies (#412, parts.csv): a design whose lines lack any of a field's kit lines gets the
# field's failing value, so the gate fails it. That is how the gate includes the kit: it reads it from the bill.
# 2026-12-13 (the sealed Class 1 kit): with the box or the beam tube open nothing fires above the guide laser, so the
# temporary controlled area for service is the enclosure behind the strip doors, posted with S10's NOTICE sign (ANSI
# Z136.1's posting for a temporary controlled area) and run by the SOP; no barrier. S10 is also the area-entry sign
# and S25 the machine's labels (LAS-16); the lit door sign (S7) is the LSO's option.
KIT_FIELDS = {
    "service.signs_labels": (("S10", "S25"), False, "LAS-16"),
    "service.controlled_area_plan": (("S10",), False, "LAS-14"),
    "service.eyewear_od_1070": (("S2",), 0.0, "LAS-14"),
    "powder.bonded_grounded": (("S17",), False, "POW-04"),
    "powder.vacuum": (("S20",), "none", "POW-05"),
    "powder.respirator_program": (("S13", "S14"), False, "POW-09"),
    "powder.storage": (("S21",), "open", "POW-10"),
}
KIT_IDS = sorted({i for ids, _, _ in KIT_FIELDS.values() for i in ids})


def kit_missing(line_ids) -> tuple:
    """The kit lines a design's bill lacks (an empty tuple for every design the optimizer builds)."""
    have = set(line_ids)
    return tuple(i for i in KIT_IDS if i not in have)


def kit_changes(missing) -> dict:
    out = {}
    for path, (ids, bad, _rule) in KIT_FIELDS.items():
        if any(i in missing for i in ids):
            a, b = path.split(".")
            out.setdefault(a, {})[b] = bad
    return out

# Where the gate's needs sit in the fast track's order network
BEFORE_LIGHT = ("LSO", "LSO_CUSTOM", "SOP")
BEFORE_POWDER = ("EHS", "DHA", "POWDER_TEST", "PERMIT", "EXHAUST", "ERP", "RESPIRATOR")


@functools.lru_cache(maxsize=None)
def options(area: str) -> tuple[dict, str]:
    rows, src = sibling_csv(area)
    out = {}
    for r in rows:
        def f(k):
            try:
                return float(r.get(k) or 0.0)
            except ValueError:
                return 0.0
        out[r["option_id"]] = dict(r, lo=f("cost_low_usd"), exp=f("cost_exp_usd"), hi=f("cost_high_usd"),
                                   hours=f("byu_hours"))
    return out, src


def opt_cost(area: str, ids) -> tuple[list[float], float, list[str]]:
    """Summed (low, exp, high) cost, BYU hours and the ids found."""
    rows, _ = options(area)
    tot, h, found = [0.0, 0.0, 0.0], 0.0, []
    for i in ids:
        r = rows.get(i)
        if r is None:
            continue
        tot = [tot[0] + r["lo"], tot[1] + r["exp"], tot[2] + r["hi"]]
        h += r["hours"]
        found.append(i)
    return tot, h, found


def _volts(circuit_key: str) -> str:
    return "120" if circuit_key.startswith("120") else "208"


def circuits_for(laser: str, las_circuit: str, cooling: str, plan: str, optimistic: bool,
                 cool_level: str = "loop") -> list[dict]:
    """The gate's electrical.circuits for a laser and a circuit plan."""
    g = LASER_GATE[laser]
    v = _volts(las_circuit)
    machine_a = 15.2                                    # the gate baseline's circuit B (cabinet, right-sized)
    if plan == "C":
        c = [dict(id="1PA-3,5 (208 V, receptacle changed)", volts=208, breaker_a=20, receptacle_a=20,
                  loads_a=[round(g["amps"] * (120 / 208 if v == "120" else 1.0), 1)],
                  assigned_to="atomizer heat exchanger (planned)", confirmed_free="pending"),
             dict(id="1PA-12", volts=120, breaker_a=20, receptacle_a=20, loads_a=[machine_a],
                  assigned_to="Mastrex MX120 (planned)", confirmed_free="pending")]
    elif plan == "A":
        if v == "120":
            c = [dict(id="1PA-12", volts=120, breaker_a=20, receptacle_a=20, loads_a=[g["amps"]],
                      assigned_to="Mastrex MX120 (planned)", confirmed_free="pending"),
                 dict(id="new 120 V 20 A (cabinet)", volts=120, breaker_a=20, receptacle_a=20, loads_a=[machine_a],
                      assigned_to=None, new=True)]
        else:
            c = [dict(id="new 208 V two-pole (laser)", volts=208, breaker_a=20, receptacle_a=20, loads_a=[g["amps"]],
                      assigned_to=None, new=True),
                 dict(id="1PA-12", volts=120, breaker_a=20, receptacle_a=20, loads_a=[machine_a],
                      assigned_to="Mastrex MX120 (planned)", confirmed_free="pending")]
    else:
        c = [dict(id=f"new {v} V (laser)", volts=int(v), breaker_a=20, receptacle_a=20, loads_a=[g["amps"]],
                  assigned_to=None, new=True),
             dict(id="new 120 V 20 A (cabinet)", volts=120, breaker_a=20, receptacle_a=20, loads_a=[machine_a],
                  assigned_to=None, new=True)]
    if cooling == "water" and cool_level == "chiller":      # #411's fallback: the chiller on a circuit of its own
        c.append(dict(id="new 120 V 20 A (chiller)", volts=120, breaker_a=20, receptacle_a=20, loads_a=[9.0],
                      assigned_to=None, new=True))
    return c


_CH07 = next(r for r in json.loads((SAFETY_DIR / "out" / "sibling-chamber-gate.json").read_text())["results"]
             if r["option_id"] == "CH-07")["changes"]


def gate_design(d: dict, las_meta: dict, optimistic: bool = False) -> dict:
    """A front design in the gate's schema (merged onto gate.baseline())."""
    g = LASER_GATE[d["laser"]]
    known = optimistic
    ch = {"name": d.get("_id", "front design"),
          "laser": {"power_w": float(g["power_w"]),
                    "hardware_interlock": True if (g["interlock"] or known) else None,
                    "fiber_termination": "affixed_collimator" if (g["fiber"] or known) else None},
          "powder": {"field_eval_prebooked": d.get("field_eval") == "prebooked"},
          "electrical": {"circuits": circuits_for(d["laser"], las_meta["circuit"], las_meta["cooling"],
                                                  d.get("circuits", "A"), optimistic, d.get("cooling") or "loop")}}
    if d.get("chamber") == "cube":
        # Gate 1.6+ makes a change of enclosure type restate every type-dependent field (gate.TYPE_DEPENDENT). The cube
        # is the chamber run's CH-07 as the safety run encodes it (safety/out/sibling-chamber-gate.json; safety README,
        # "What this does to the optimizer's front"): Ideal Vacuum's 12 in. aluminum cube, the head on a bolted closed
        # riser, the safety switch on the front door. Its own assumptions are listed in that file.
        ch["enclosure"], ch["interlocks"] = (copy.deepcopy(_CH07["enclosure"]), copy.deepcopy(_CH07["interlocks"]))
    if d.get("site") == "cb154" and not known:       # the room's own extinguisher and O2 monitor, not yet confirmed
        ch["room"] = {"o2_monitor": None}
        ch["powder"]["class_d"] = None
    if d.get("pump") == "no" and not known:          # the trace analyzer fed by the box's own pressure: untested
        ch["gas"] = {"chamber_o2_trace": None}
    if d.get("handling") in ("glove_bag", "glovebox", "lab_glovebox"):
        ch["powder"]["handling"] = "glove_bag" if d["handling"] == "glove_bag" else "glovebox"
    for a, kv in kit_changes(d.get("_kit_missing", ())).items():     # the safety kit, read from the bill
        ch.setdefault(a, {}).update(kv)
    return G.with_changes(ch)


@functools.lru_cache(maxsize=None)
def _check_cached(key):
    d, las_meta, optimistic = dict(key[0]), dict(key[1]), key[2]
    r = G.check(gate_design(d, las_meta, optimistic))
    return r


GATE_VARS = ("laser", "cooling", "chamber", "circuits", "field_eval", "site", "pump", "handling", "_kit_missing")


def check(d: dict, las_meta: dict, optimistic: bool = False) -> dict:
    key = (tuple((k, d.get(k)) for k in GATE_VARS),
           tuple((k, las_meta[k]) for k in ("circuit", "cooling")), optimistic)
    return _check_cached(key)


def unknowns(d: dict) -> list[str]:
    """What the strict gate can't credit for this design, in words."""
    g = LASER_GATE[d["laser"]]
    out = []
    if not g["interlock"]:
        out.append(f"{d['laser']}: hardware interlock input not documented ({g['why']})")
    if not g["fiber"]:
        out.append(f"{d['laser']}: fiber end not known to be an affixed collimator ({g['why']})")
    if d.get("site") == "cb154":
        out.append("CB 154's own Class D extinguisher and O2 monitor not confirmed")
    if d.get("pump") == "no":
        out.append("trace analyzer without its sample pump: flow through it not shown")
    return out


def needs_weeks(r: dict) -> dict:
    """The gate's needs, grouped by where they sit in the network: {group: (low, exp, high) weeks, keys}."""
    groups = {"light": [], "powder": [], "test_data": [], "class1": [], "field_eval": [], "listed": []}
    for n in r["needs"]:
        k = n["key"]
        if k in BEFORE_LIGHT:
            groups["light"].append(n)
        elif k in BEFORE_POWDER:
            groups["powder"].append(n)
        elif k == "TEST_DATA":
            groups["test_data"].append(n)
        elif k == "CLASS1_MEASURE":
            groups["class1"].append(n)
        elif k in ("FIELD_EVAL", "FIELD_EVAL_PREBOOKED"):
            groups["field_eval"].append(n)
        elif k == "LISTED_INSPECTION":
            groups["listed"].append(n)
    out = {}
    for gname, ns in groups.items():
        if ns:
            out[gname] = (tuple(max(n["weeks"][i] for n in ns) for i in range(3)), [n["key"] for n in ns])
    return out


if __name__ == "__main__":
    import json
    print("gate", GATE_VERSION, "| safety options:", options("safety")[1], "| controls options:", options("controls")[1])
    b = G.check(G.baseline())
    print("baseline pass", b["pass"], b["approval_weeks"])
    for k, v in needs_weeks(b).items():
        print(" ", k, v)
    print(json.dumps(opt_cost("safety", SAFETY_FIX_IDS + SAFETY_EXTRA_IDS)[:2]))
