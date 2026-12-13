"""Fill the generated blocks of desktop-lpbf/pareto/README.md from this folder's outputs, so the write-up's tables
match the CSVs.

    python synthesis_readme.py     # after run_front.py, requirements_check.py, sensitivities.py, video_configs.py

Blocks (between `<!-- BEGIN name -->` and `<!-- END name -->` in ../README.md):
    headline   the run's counts and the picks
    picks      the picks with their low / expected / high and the scenarios that move them
    front      every front point: levels, function, weeks, price (all-in and without facility work), what it fails;
               each number links to the point's BOM, where its sources are
    reqs       how many front points pass each requirement
    money      where the requirements knee's money goes, its orders (card or PO) and the BYU-side work
    video      decision video v3.1's configurations against the front
Prices to the nearest $500 (the request).
"""
from __future__ import annotations

import csv
import json
import pathlib
import re
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent
README = HERE.parent / "README.md"
ANCH_FN = "function-sub-scores"
ANCH_WK = "critical-chain-expected-durations-the-gates-approvals-at-their-expected-weeks"
ANCH_PR = "the-prices-lines-low--expected--high"


def r500(x):
    return int(round(float(x) / 500.0)) * 500


def usd(x):
    return f"${r500(x):,}"


def usd_line(x):
    """A line of the all-in: to the nearest $500, but a small line says so instead of reading $0."""
    x = float(x)
    return "$0" if abs(x) < 0.5 else ("under $250" if x < 250 else usd(x))


def short(pid):
    return pid.replace("-thor", "").replace("-eksma", "").replace("-fepre", "")


GAS = {"gas32": "Ø40 as drawn, 32 L/min", "gasr47": "Ø40 recipe, 47 L/min", "gasbo": "T3 BO case, 90 L/min",
       "gasr110": "T3 recipe, 110 L/min"}
BED = {"d40": "Ø40", "t3": "T3 (E8 bars)", "d40_then_t3": "Ø40, then T3 (E8 bars)"}
LASER = {"L1": "L1: used YLR-400, water, 208 V", "L1c": "L1c: used, air, 208 V", "L1v2": "L1v2: used YLR-300-AC, 120 V",
         "L1v3": "L1v3: used 200 W YLR-200-AC (eBay), 120 V", "L1v1": "L1v1: new YLR-300-AC, 120 V"}
FRAME = {"g3": "g3, 43 Hz", "g4b": "g4b, 55 Hz", "welded": "welded, 75 Hz (est.)", "portal": "portal, 58 Hz",
         "portal_steel": "steel portal, 55 Hz"}


def gas_of(row):
    t = {"bo": "gasbo", "recipe110": "gasr110", "drawn": "T3 as drawn"}.get(row["t3_gas"], "")
    dd = {"recipe47": "gasr47", "drawn32": "gas32"}.get(row["d40_gas"], "")
    return GAS.get(t or dd, t or dd)


def block(name, text, s):
    a, b = f"<!-- BEGIN {name} -->", f"<!-- END {name} -->"
    if a not in s:
        raise SystemExit(f"README has no {a}")
    return re.sub(re.escape(a) + r".*?" + re.escape(b), lambda m: a + "\n" + text.strip("\n") + "\n" + b, s,
                  flags=re.S)


def main():
    summ = json.loads((HERE / "summary.json").read_text())
    front = list(csv.DictReader(open(HERE / "front.csv")))
    byid = {r["id"]: r for r in front}
    req = {r["id"]: r for r in csv.DictReader(open(HERE / "requirements.csv"))}
    rs = json.loads((HERE / "requirements_summary.json").read_text())
    sens = json.loads((HERE / "sensitivities.json").read_text())
    picks = dict(rs["picks"]["picks"])
    knee = summ["knee"]
    shop = json.loads((HERE / "with_shop" / "summary.json").read_text())
    s = README.read_text()

    # ---- headline ------------------------------------------------------------------------------------------------
    pk, pf = picks["knee, requirements applied"], picks["fastest real part"]
    K, Fp = byid[pk], byid[pf]
    cheapest = min(front, key=lambda r: float(r["price_ex_facility_expected_usd"]))
    fastest = min(front, key=lambda r: (float(r["weeks_expected"]), float(r["price_ex_facility_expected_usd"])))
    # a real part (gas, spread, power) that is faster only because R-USED-OK is waived
    real = [r for r in front if all(req[r["id"]][k].startswith("pass")
                                    for k in ("R-PART-GAS", "R-PART-SPREAD", "R-PART-POWER"))]
    fr = min(real, key=lambda r: (float(r["weeks_expected"]), float(r["price_ex_facility_expected_usd"])))
    faster_note = ""
    if float(fr["weeks_expected"]) < float(Fp["weeks_expected"]) - 0.04:
        faster_note = (f" Without R-USED-OK, [`{short(fr['id'])}`](front/bom/{fr['id']}.md) is "
                       f"{float(Fp['weeks_expected']) - float(fr['weeks_expected']):.1f} weeks faster, at "
                       f"{usd(fr['price_ex_facility_expected_usd'])} all-in, but its laser ({fr['laser']}) has no "
                       "return window or guarantee.")
    head = [
        f"Run of {summ['run_utc']}: **{summ['n']:,} designs where BYU only assembles, {summ['n_safe']:,} pass the "
        f"strict safety gate, {summ['n_front']} on the front** (all assembled; no bought machine is on it). With BYU's "
        f"shop allowed as well, the run has {shop['n']:,} designs and {shop['n_front']} front points "
        f"([`front/with_shop/`](front/with_shop/)).", "",
        f"- **The pick once the requirements are applied:** [`{short(pk)}`](front/bom/{pk}.md), "
        f"function {float(K['function_score']):.2f}, **{float(K['weeks_expected']):.1f} weeks** to first E8 bars "
        f"({float(K['weeks_low']):.1f}-{float(K['weeks_high']):.1f}), **{usd(K['price_ex_facility_expected_usd'])} "
        f"all-in** ({usd(K['price_ex_facility_low_usd'])}-{usd(K['price_ex_facility_high_usd'])}) with CB 154's "
        f"facility work apart; {usd(K['price_expected_usd'])} with it.",
        f"- **The fastest real part, with the requirements applied:** [`{short(pf)}`](front/bom/{pf}.md), function "
        f"{float(Fp['function_score']):.2f}, {float(Fp['weeks_expected']):.1f} weeks to first coupons on the Ø40 "
        f"plate, {usd(Fp['price_ex_facility_expected_usd'])} all-in ({usd(Fp['price_expected_usd'])} with facility "
        "work)." + faster_note,
        f"- **The knee by the optimizer's own rule** (nearest the ideal corner): [`{short(knee)}`](front/bom/{knee}.md), "
        f"{float(byid[knee]['weeks_expected']):.1f} weeks, {usd(byid[knee]['price_ex_facility_expected_usd'])} all-in, "
        f"function "
        f"{float(byid[knee]['function_score']):.2f}. Its gas case isn't mesh-converged (below), so the pick above "
        "swaps in the gas run's recipe.",
        f"- **Fastest on the front:** [`{short(fastest['id'])}`](front/bom/{fastest['id']}.md), "
        f"{float(fastest['weeks_expected']):.1f} weeks, {usd(fastest['price_ex_facility_expected_usd'])} all-in. "
        f"**Cheapest:** [`{short(cheapest['id'])}`](front/bom/{cheapest['id']}.md), "
        f"{usd(cheapest['price_ex_facility_expected_usd'])} all-in ({usd(cheapest['price_expected_usd'])} with facility "
        f"work), {float(cheapest['weeks_expected']):.1f} weeks.",
    ]
    s = block("headline", "\n".join(head), s)

    # ---- picks and scenarios -------------------------------------------------------------------------------------
    roles = [("knee, requirements applied", pk), ("fastest real part", pf), ("knee (optimizer's rule)", knee),
             ("fastest", fastest["id"]), ("cheapest", cheapest["id"])]
    res = sens["results"]
    scen = [("osh_shipped", "OSH Cut shipped, not picked up"), ("recut_pickup", "a re-cut after fit-up, picked up"),
            ("recut_shipped", "the re-cut shipped"),
            ("curtain", "LSO asks for the curtain (S9a) before full power"),
            ("newport", "LSO asks for the PLSP-02 (S9b) before full power"),
            ("newport_later", "the PLSP-02 for service only"), ("door_sign", "LSO asks for the lit door sign"),
            ("cab3", "3 on the cabinet"), ("chiller", "chiller, not the loop"),
            ("stagger10", "Xometry's second card order two weeks after its first, not one"),
            ("cool_fast", "Facilities in 2 weeks"), ("dump_fast", "EKSMA dump in stock"),
            ("field_fast", "field evaluation as assembly ends"), ("laser_ok", "the used laser passes"),
            ("all_four", "all four at once")]
    P = ["| Scenario | " + " | ".join(f"[{role}](front/bom/{pid}.md)" for role, pid in roles) + " |",
         "|---|" + "---|" * len(roles)]
    P.append("| **The plan** (weeks low / exp / high; all-in expected, and with facility work) | " + " | ".join(
        f"{res['plan'][pid]['weeks'][0]:.1f} / **{res['plan'][pid]['weeks'][1]:.1f}** / "
        f"{res['plan'][pid]['weeks'][2]:.1f}; {usd(res['plan'][pid]['price_ex_facility'][1])} "
        f"({usd(res['plan'][pid]['price'][1])})" if pid in res["plan"] else "n/a"
        for _, pid in roles) + " |")
    for key, text in scen:
        cells = []
        for _, pid in roles:
            if key not in res or pid not in res[key]:
                cells.append("n/a")
                continue
            a, b = res["plan"][pid], res[key][pid]
            dw = b["weeks"][1] - a["weeks"][1]
            dp = b["price_ex_facility"][1] - a["price_ex_facility"][1]
            dfac = (b["price"][1] - a["price"][1]) - dp
            dh = b["weeks"][2] - a["weeks"][2]
            dl = b["weeks"][0] - a["weeks"][0]
            cells.append(("no change" if abs(dw) < 0.005 and abs(dh) < 0.005 and abs(dl) < 0.05 and abs(dp) < 250
                          and abs(dfac) < 250
                          else f"{dw:+.2f} wk" + (f" (low {dl:+.1f})" if abs(dl) >= 0.05 else "") +
                          (f" (high {dh:+.1f})" if abs(dh) >= 0.05 else "") +
                          (f", {'+' if dp > 0 else '-'}${abs(r500(dp)):,}" if abs(dp) >= 250 else "") +
                          (f", facility work {'+' if dfac > 0 else '-'}${abs(r500(dfac)):,}" if abs(dfac) >= 250
                           else "")))
        P.append(f"| {text} | " + " | ".join(cells) + " |")
    s = block("picks", "\n".join(P), s)

    # ---- the front ----------------------------------------------------------------------------------------------
    T = ["| # | Point (its BOM) | Laser | Bed | Gas | Frame | Crew | Safety | Function | Weeks: low / **exp** / "
         "high | All-in, facility work apart: low / **exp** / high | Facility work, exp. | With facility work, exp. | "
         "Hard thresholds failed | Goals and preferences missed |",
         "|---:|---|---|---|---|---|---:|---|---:|---|---|---:|---:|---|---|"]
    for i, r in enumerate(front, 1):
        pid = r["id"]
        q = req[pid]
        b = f"front/bom/{pid}"
        mark = " ⭐" if pid == pk else (" (knee)" if pid == knee else "")
        T.append(
            f"| {i} | [`{short(pid)}`]({b}.md){mark} | {r['laser']} | {BED.get(r['bed'], r['bed'])} | {gas_of(r)} | "
            f"{FRAME.get(r['frame'], r['frame'])} | {r['crew']} | pass | [{float(r['function_score']):.2f}]"
            f"({b}.md#{ANCH_FN}) | [{float(r['weeks_low']):.1f} / **{float(r['weeks_expected']):.1f}** / "
            f"{float(r['weeks_high']):.1f}]({b}.md#{ANCH_WK}) | [{usd(r['price_ex_facility_low_usd'])} / "
            f"**{usd(r['price_ex_facility_expected_usd'])}** / {usd(r['price_ex_facility_high_usd'])}]({b}.md#{ANCH_PR}) | "
            f"{usd(r['price_facility_expected_usd'])} | [{usd(r['price_expected_usd'])}]({b}.csv) | "
            f"{q['hard_fails'].replace(' ', ', ') or 'none'} | "
            f"{q['goals_missed'].replace(' ', ', ') or 'none'} |")
    s = block("front", "\n".join(T), s)

    # ---- requirements summary -----------------------------------------------------------------------------------
    src = {r["req_id"]: r for r in csv.DictReader(open(HERE.parent / "requirements" / "requirements_front.csv"))}
    import requirements_check as RC
    Q = ["| Requirement | Kind | Pass | Fail or miss | Other | Its test (the audit's words, shortened) |",
         "|---|---|---:|---:|---|---|"]
    for k, kind in RC.KINDS.items():
        c = rs["counts"].get(k, {})
        other = ", ".join(f"{v} {s_}" for s_, v in c.items() if s_ not in ("pass", "fail", "miss"))
        Q.append(f"| {k} | {kind} | {c.get('pass', 0)} | {c.get('fail', 0) + c.get('miss', 0)} | {other or ''} | "
                 f"{src.get(k, {}).get('test', '')[:150].replace('|', '/')} |")
    s = block("reqs", "\n".join(Q), s)

    # ---- where the money goes (the requirements knee) -----------------------------------------------------------
    import evaluate as E
    import space as S
    import requirements_check as RC2
    import run_front as RF
    d = {v: K[v] for v in S.ORDER}
    full = E.evaluate(d, detail=True)
    def src(x, n=150):                 # a line's source, cut at a word, its paths and PRs linked from this README
        x = str(x)
        if len(x) > n:
            x = x[:n].rsplit(" ", 1)[0].rstrip(",;(") + " …"
        return RF.linkify(x, up="../../")

    M = ["| All-in line | Low | Expected | High | Source |", "|---|---:|---:|---:|---|"]
    fac_rows = [row for row in full["rows"] if any(k in str(row[0]) for k in E.FACILITY_ROW_KEYS)]
    fac_cont = [E.CONTINGENCY * sum(row[i + 1] for row in fac_rows) for i in range(3)]
    for row in full["rows"]:
        if row in fac_rows:
            continue
        vals = list(row[1:4])
        note = src(row[5])
        if str(row[0]).startswith("Contingency"):          # its share on the facility rows goes with them, below
            vals = [vals[i] - fac_cont[i] for i in range(3)]
            note = "not on labor; on the facility rows it is listed with them"
        M.append(f"| {row[0][:110]} | {usd_line(vals[0])} | {usd_line(vals[1])} | {usd_line(vals[2])} | {note} |")
    M.append(f"| **All-in, facility work apart** | **{usd(K['price_ex_facility_low_usd'])}** | "
             f"**{usd(K['price_ex_facility_expected_usd'])}** | **{usd(K['price_ex_facility_high_usd'])}** | |")
    for row in fac_rows:
        M.append(f"| Facility work: {row[0][:100]} | {usd_line(row[1])} | {usd_line(row[2])} | {usd_line(row[3])} | "
                 f"{src(row[5])} |")
    M.append(f"| Facility work: its 10 % contingency | {usd_line(fac_cont[0])} | {usd_line(fac_cont[1])} | "
             f"{usd_line(fac_cont[2])} | |")
    M.append(f"| **With facility work** | **{usd(K['price_low_usd'])}** | **{usd(K['price_expected_usd'])}** | "
             f"**{usd(K['price_high_usd'])}** | |")
    groups = defaultdict(lambda: [0.0, 0.0, 0])
    for x in csv.DictReader(open(HERE / "bom" / f"{pk}.csv")):
        gname = x["group"] or "other"
        if gname.startswith("made part: T3 ("):
            gname = "made part: T3 pieces (the outsourced-parts run's per-piece quotes)"
        g = groups[gname]
        g[0] += float(x["low_usd"])
        g[1] += float(x["high_usd"])
        g[2] += 1
    M += ["", "Its bought and made lines by group (before tax and shipping; every line's vendor, status and source "
          f"are in [`front/bom/{short(pk)[:30]}...csv`](front/bom/{pk}.csv)):", "",
          "| Group | Lines | Low | High |", "|---|---:|---:|---:|"]
    for g, (lo, hi, n) in sorted(groups.items(), key=lambda x: -x[1][1]):
        M.append(f"| {g} | {n} | {usd_line(lo)} | {usd_line(hi)} |")
    od, _ = RC2.orders(d)
    pos = sorted((o for o in od.values() if o["channel"] == "PO"), key=lambda o: -o["total_hi"])
    cards = [o for o in od.values() if o["channel"] != "PO"]
    big = sorted(cards, key=lambda o: -o["total_hi"])[:6]
    M += ["", f"**Orders:** {len(od)} in all. On purchase orders (10-14 working days before each goes out, in the "
          "weeks): " + ", ".join(f"{o['vendor']} ({usd(o['total_hi'])} at the high end with tax and shipping)"
                                  for o in pos) +
          f". The other {len(cards)} go on cards, {usd(sum(o['total_hi'] for o in cards))} at the high end, so at "
          f"least {max(1, -(-int(sum(o['total_hi'] for o in cards)) // 10000))} cards' $10,000 monthly limits in "
          "December. The largest card orders: " + ", ".join(f"{o['vendor']} {usd(o['total_hi'])}" for o in big) + "."]
    hrs = (float(K["byu_labor_h_expected"]))
    M += ["", f"**BYU-side work:** {hrs:.0f} h expected of assembly, commissioning, orders, hand work and the "
          "cabinet build (the controls run's 50 / 82 / 139 h are in it), at the $30/h placeholder; no BYU shop time. "
          f"The point's [BOM]({'front/bom/' + pk + '.md'}#byu-side-work) splits the hours."]
    s = block("money", "\n".join(M), s)

    # ---- decision video v3.1 ------------------------------------------------------------------------------------
    vm = (HERE / "video_configs.md").read_text().split("\n")
    tbl = [ln for ln in vm if ln.startswith("|")]
    s = block("video", "\n".join(tbl), s)
    README.write_text(s)
    print("README blocks written")


if __name__ == "__main__":
    main()
