"""What the synthesis's new facts do to the knee and the first-bars pick: each scenario re-evaluates them in a fresh
process (the order network is built at import), and the table gives the change against the plan as run.

    python sensitivities.py        # after run_front.py: writes sensitivities.md and sensitivities.json

Scenarios (each one change):
  osh_shipped     OSH Cut's parts shipped (1-2 days in transit) instead of picked up in Spanish Fork
  curtain         the LSO asks for the fallback curtain at the strip doors (S9a, a card order) before first full power
  newport         the LSO asks for the fallback Newport PLSP-02 (S9b, a PO and 5 weeks) before first full power
  newport_later   the same PLSP-02 bought for service only, after first full power
  door_sign       the LSO asks for the lit door sign (S7, S8)
  cab3            three people on the control cabinet instead of two (controls run's crew sensitivity)
  recut_pickup    one re-cut of the flat parts after fit-up, OSH Cut Priority Rush picked up
  recut_shipped   the same re-cut, shipped
  chiller         a water-cooled laser on the TEYU CW-6000DN with its own circuit (Facilities says no to the loop)
  stagger10       a vendor's second card order two weeks after its first instead of one
"""
from __future__ import annotations

import csv
import json
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
SCEN = {
    "plan": ({}, {}, "the plan as run: OSH Cut picked up, no barrier (the sealed Class 1 kit, 2026-12-13), 2 on the "
                     "cabinet, building loop"),
    "osh_shipped": ({"FRONT_OSH_PICKUP": "0"}, {}, "OSH Cut's parts shipped instead of picked up in Spanish Fork"),
    "curtain": ({"FRONT_BARRIER": "curtain"}, {},
                "the LSO asks for the fallback curtain at the strip doors (parts.csv S9a, $2,000-3,000, a card order, "
                "one maker's read in stock) before first full power"),
    "newport": ({"FRONT_BARRIER": "newport"}, {},
                "the LSO asks for the fallback Newport PLSP-02 (parts.csv S9b, $3,720: a PO, and '5 Weeks') before first "
                "full power"),
    "newport_later": ({"FRONT_BARRIER": "newport", "FRONT_BARRIER_TASK": "later"}, {},
                      "the same PLSP-02 bought for service only, after first full power (holds no task)"),
    "door_sign": ({"FRONT_DOOR_SIGN": "1"}, {}, "the LSO asks for the lit door sign (parts.csv S7, S8)"),
    "cab3": ({"FRONT_CAB_PEOPLE": "3"}, {}, "three people on the control cabinet instead of two"),
    "recut_pickup": ({"FRONT_OSH_RECUT": "1"}, {},
                     "one re-cut of the flat parts after fit-up, OSH Cut Priority Rush picked up (+2 / +3 days)"),
    "recut_shipped": ({"FRONT_OSH_RECUT": "1", "FRONT_OSH_PICKUP": "0"}, {},
                      "the same re-cut shipped instead of picked up (+3 / +5 days)"),
    "chiller": ({}, {"cooling": "chiller"}, "Facilities says no to the loop: the TEYU CW-6000DN on its own circuit"),
    "stagger10": ({"FRONT_STAGGER_WD": "10"}, {},
                  "a vendor's second card order (the T3 pieces) two weeks after its first instead of one "
                  "(mock_orders.py's STAGGER puts FT-1T3's own order on day 10)"),
    "cool_fast": ({"FRONT_PATCH": "cool_fast"}, {},
                  "Facilities does the water-cooled laser's tie-in in 1-4 weeks, 2 expected (instead of 2-8, 4)"),
    "laser_ok": ({"FRONT_PATCH": "laser_ok"}, {},
                 "the used laser passes its acceptance test (the used-laser risk allowance taken out)"),
    "both": ({"FRONT_PATCH": "cool_fast,laser_ok"}, {}, "both of the last two"),
    "dump_fast": ({"FRONT_PATCH": "dump_fast"}, {},
                  "EKSMA's dump in stock again (2-4 days to ship instead of 10-20; out of stock since the lean run)"),
    "field_fast": ({"FRONT_PATCH": "field_fast"}, {},
                   "the field evaluation booked for the day assembly ends (0.5 weeks expected instead of 1.5)"),
    "all_four": ({"FRONT_PATCH": "cool_fast,laser_ok,dump_fast,field_fast"}, {},
                 "all at once: Facilities in 2 weeks, the laser passes, the dump in stock, the field evaluation "
                 "the day assembly ends (the fifth, the barrier only for service, is the plan since 2026-12-13)"),
}
# what-ifs that change a level's numbers, applied in the child before it evaluates (estimates, for "what would change
# the pick"; not levels of the design space)
PATCHES = {
    "cool_fast": lambda S: [S.LEVELS["cooling"][k].meta.__setitem__("fac_wd", (5.0, 10.0, 20.0))
                            for k in S.LEVELS["cooling"]],
    "laser_ok": lambda S: [L.meta.__setitem__("risk_p", 0.0) for L in S.LEVELS["laser"].values()],
    "dump_fast": lambda S: __import__("mock_orders").V.__setitem__(
        "EKSMA Optics", ("Vilnius, Lithuania", (2, 4), (3, 6), "what-if: back in stock")),
    "field_fast": lambda S: __import__("gate").NEED_WEEKS.__setitem__(
        "FIELD_EVAL_PREBOOKED", __import__("gate").NEED_WEEKS["FIELD_EVAL_PREBOOKED"][:2] + ((0.5, 0.5, 6),) +
        __import__("gate").NEED_WEEKS["FIELD_EVAL_PREBOOKED"][3:]),
}


def _child(ids_designs, changes):
    import evaluate as E
    import space as S
    for name in filter(None, os.environ.get("FRONT_PATCH", "").split(",")):
        PATCHES[name](S)
    out = {}
    for pid, d in ids_designs.items():
        dd = dict(d)
        dd.update(changes)
        r = E.evaluate(dd)
        pf = r.get("price_facility", (0.0, 0.0, 0.0))
        out[pid] = dict(weeks=r["weeks"], price=r["price"], function=r["function"], safety=r["safety"],
                        price_ex_facility=[r["price"][i] - pf[i] for i in range(3)], price_facility=list(pf))
    return out


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--child":
        payload = json.loads(sys.stdin.read())
        print(json.dumps(_child(payload["designs"], payload["changes"])))
        return
    import run_front as RF
    summ = json.loads((HERE / "summary.json").read_text())
    front = {r["id"]: r for r in csv.DictReader(open(HERE / "front.csv"))}
    picks = {"knee": summ["knee"]}
    bars = [r for r in front.values() if r["bed"] in ("t3", "d40_then_t3")]
    six = [r for r in bars if float(r["weeks_expected"]) <= 6.0] or bars
    if six:
        picks["best-scoring E8 bars" + ("" if six is not bars else " (none within 6 weeks)")] = max(
            six, key=lambda r: (float(r["function_score"]), -float(r["price_ex_facility_expected_usd"])))["id"]
    rq = HERE / "requirements_summary.json"
    if rq.exists():                    # requirements_check.py's picks (the requirements applied)
        for role, pid in json.loads(rq.read_text()).get("picks", {}).get("picks", {}).items():
            if pid in front and role != "cheapest":
                picks[role] = pid
    cheapest = min(front.values(), key=lambda r: float(r["price_ex_facility_expected_usd"]))
    fastest = min(front.values(), key=lambda r: float(r["weeks_expected"]))
    picks["cheapest"], picks["fastest"] = cheapest["id"], fastest["id"]
    designs = {pid: {v: front[pid][v] for v in RF.VARS} for pid in set(picks.values())}
    res = {}
    for name, (env, changes, _) in SCEN.items():
        e = dict(os.environ, **env)
        out = subprocess.run([sys.executable, str(HERE / "sensitivities.py"), "--child"], input=json.dumps(
            dict(designs=designs, changes=changes)), capture_output=True, text=True, env=e, cwd=HERE, check=True)
        res[name] = json.loads(out.stdout.strip().splitlines()[-1])
    (HERE / "sensitivities.json").write_text(json.dumps(dict(picks=picks, results=res), indent=1))
    r5 = lambda x: int(round(x / 500.0)) * 500  # noqa: E731
    L = ["# What the synthesis's new facts do to the picks", "",
         "Generated by `sensitivities.py` after `run_front.py`. Each scenario changes one thing and re-evaluates the "
         "pick in a fresh process. Weeks are working weeks from a Monday Dec 14 order (low / expected / high); prices "
         "are expected, to the nearest $500. The all-in leaves CB 154's facility work apart (circuits, the cooling "
         "work, the exhaust run, the field evaluation), as R-FACILITY-APART asks; the last price column adds it back.",
         ""]
    for role, pid in picks.items():
        base = res["plan"][pid]
        L += [f"## {role[0].upper() + role[1:]}: `{pid}`", "",
              f"Plan: {base['weeks'][0]:.1f} / {base['weeks'][1]:.1f} / {base['weeks'][2]:.1f} weeks, "
              f"${r5(base['price_ex_facility'][1]):,} all-in expected (${r5(base['price'][1]):,} with facility "
              f"work), function {base['function']:.3f}.", "",
              "| Scenario | Weeks (low / exp / high) | Change, expected weeks | All-in, expected | Change | "
              "With facility work | Change | Safety |",
              "|---|---|---:|---:|---:|---:|---:|---|"]
        for name, (_, _, text) in SCEN.items():
            if name == "plan":
                continue
            r = res[name][pid]
            dp = r5(r["price"][1] - base["price"][1])
            dx = r5(r["price_ex_facility"][1] - base["price_ex_facility"][1])
            L.append(f"| {text} | {r['weeks'][0]:.1f} / {r['weeks'][1]:.1f} / {r['weeks'][2]:.1f} | "
                     f"{r['weeks'][1] - base['weeks'][1]:+.2f} | ${r5(r['price_ex_facility'][1]):,} | "
                     f"{'+' if dx >= 0 else '-'}${abs(dx):,} | ${r5(r['price'][1]):,} | "
                     f"{'+' if dp >= 0 else '-'}${abs(dp):,} | {'pass' if r['safety'] else 'fail'} |")
        L.append("")
    (HERE / "sensitivities.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
