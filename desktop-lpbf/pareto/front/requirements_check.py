"""Check every front point against Sterling's cumulative requirements, and say which each point fails.

    python requirements_check.py      # after run_front.py: writes requirements.csv and requirements.md

The tests are the requirements audit's (issue 401, PR 402, `docs/requirements/` on `claude/issue-401-20261212-0746`
at ceec512b), copied with their sources to `../requirements/requirements_front.csv`. Only the rows a front point's
levels, bill or schedule can test are applied here; the rest are listed in `../requirements/README.md`.

Kinds: a hard threshold takes a point off the front if it fails; a goal or preference is reported, not enforced;
an open question is a decision the point rides on. Prices are expected, at the nearest $500 in the Markdown.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
from collections import defaultdict

import evaluate as E
import ftlib
import lean_cost as LC
import space as S

HERE = pathlib.Path(__file__).resolve().parent
REQ = HERE.parent / "requirements" / "requirements_front.csv"
CARD_ORDER, CARD_MONTH = 3500.0, 10000.0
LIFT_PA, SHEET_MIN = 0.118, 80.0
# what a level says about the tests (from space.py's levels and the children's files)
LASER_120V_300W = {"L1v1", "L1v2"}   # the YLR-300-AC: new by quote, the used import (L1v3 is a 200 W YLR-200-AC)
EXISTING_CIRCUITS = {"C", "BORROW"}               # the audit's `circuits == 'existing'`
G2B_CYL_PER_BUILD_86 = 1.6                         # parts.csv G2b: FT-1T3 uses about 1.6 size-300 cylinders a build
LASER_INFO = {k: dict(seller=v[0], cooling=v[3], mains=v[4], returns=v[5]) for k, v in S.LASERS.items()} \
    if hasattr(S, "LASERS") else {}


def r500(x):
    return int(round(float(x) / 500.0)) * 500


def gas_of(d):
    """(level name, gas dict) for the design's bed: the T3 recipe or the Ø40 one."""
    if d["bed"] in ("t3", "d40_then_t3"):      # Ø40 first: the score and this test are the T3 stage's (the bars)
        L = S.LEVELS["t3_gas"][d["t3_gas"]]
        return f"t3_gas={d['t3_gas']}", L.meta.get("gas")
    L = S.LEVELS["d40_gas"][d["d40_gas"]]
    return f"d40_gas={d['d40_gas']}", L.meta.get("gas")


def gas_test(d):
    name, g = gas_of(d)
    gs = g if isinstance(g, tuple) else (g,)
    bad = []
    for x in gs:
        if not x:
            bad.append("no gas numbers")
            continue
        shear = max(x.get("shear_Pa", 0), x.get("shear_hi_Pa", 0))
        sheet = min(v for k, v in x.items() if k.startswith("sheet_share"))
        if shear > LIFT_PA:
            bad.append(f"peak shear {shear:.3f} Pa > {LIFT_PA} Pa on the worst mesh")
        if sheet < SHEET_MIN:
            bad.append(f"sheet over {sheet:.0f} % of the bed on the worst mesh (< {SHEET_MIN:.0f} %)")
    return ("pass" if not bad else "fail"), (name + (": " + "; ".join(bad) if bad else ""))


def argon_test(d, cyl):
    """A-INERT-CYL: at most two cylinders, not manifolded, no dewar; otherwise the industrial hygienist's review is a
    task in the weeks."""
    if d["bed"] not in ("t3", "d40_then_t3"):
        return "pass", "one size-300 cylinder in service"
    g = S.LEVELS["t3_gas"][d["t3_gas"]].meta.get("gas") or {}
    lpm = g.get("flow_L_min", 86.0)
    per_build = G2B_CYL_PER_BUILD_86 * lpm / 86.0
    txt = (f"the T3 bed's two cylinders on a manifold (parts.csv G2b), about {per_build:.1f} cylinders a build at "
           f"{lpm:g} L/min (scaled from G2b's 1.6 at 86 L/min, estimate)" +
           ("; no margin left in two cylinders, so a swap during a long build" if per_build > 1.9 else ""))
    return "task", txt + ("; the College of Engineering industrial hygienist's review, asked on day 0, isn't timed "
                          "anywhere: at 1-4 weeks (estimate) it ends before the T3 bed's first build (after day 20), "
                          "so it isn't on the path to first print")


def orders(d):
    """The orders as the order model boxes them (fast-track/orders/mock_orders.py: one vendor's lines a box, a vendor
    over the limit split by stage a week apart, a box at $3,500 or more before tax a PO), each with tax and the
    shipping allowance added, plus the made parts' orders by vendor."""
    full = E.evaluate(d, detail=True)
    out = {}
    for (vk, rel, grp), xs in full["sched"]["boxes"].items():
        if all(x.get("later") for x in xs) or rel:
            continue
        hi = sum(x["hi"] * ((1 + E.TAX) if x.get("taxable", True) else 1.0) for x in xs)
        ship = (0.0, 0.0) if any(x.get("ship_in_price") for x in xs) else LC.SHIP_EST.get(vk, (0.0, 0.0))
        out[(vk, grp)] = dict(vendor=vk, total_hi=hi + ship[1], total_ship_lo=hi + ship[0],
                              channel=xs[0].get("channel", "PCard"), order_wd=xs[0].get("order_wd", 0))
    if d["family"] == "diy":                   # the made parts: one order a vendor
        rkey, _ = E.route_of(d)
        v = E.ROUTES[rkey]
        made = defaultdict(float)
        for row in (v.get("rows") or v.get("v1rows") or []):
            if row["vendor"] in ("lab", "lab H2D", "BYU shop"):
                continue
            made[row["vendor"]] += float(row["price"]) * (1 + E.TAX)
        for vk, hi in made.items():
            out[(vk, "made")] = dict(vendor=vk, total_hi=hi, total_ship_lo=hi,
                                     channel="PO" if hi >= CARD_ORDER else "PCard", order_wd=0)
        if d.get("t3_route") in ("mix_cheap", "mix_fast") and d["bed"] in ("t3", "d40_then_t3"):
            # the T3 pieces: the outsourced-parts run's cheapest or fastest quote each, one order a vendor for the T3
            # stage (the order model splits a vendor's lines by stage)
            import run_front as RF
            k = "cheapest" if d["t3_route"] == "mix_cheap" else "fastest"
            t3 = defaultdict(float)
            for p in S.T3_PIECES:
                b = RF._outsrc_best().get(p)
                if b:
                    t3[RF._vendor_of_route(b[f"{k}_route"])] += float(b[f"{k}_usd"]) * (1 + E.TAX)
            # evaluate.card_rule boxes them as the schedule does: a vendor's pieces join its made-part order while
            # the two fit a card, else go as their own card order STAGGER_WD later, or on a PO if they alone are
            # over (the BOM's vendor table follows the same rule; a fifth review of 2026-12-12 found this count
            # had kept them apart, two orders more than the BOM)
            how = E.card_rule_text(v, S.T3_VENDOR_USD.get(d["t3_route"], {}))
            for vk, hi in t3.items():
                rule = how.get(vk, "card")
                if rule.startswith("with the made-part order") and (vk, "made") in out:
                    o = out[(vk, "made")]
                    o.update(vendor=vk + " (made parts and T3 pieces)", total_hi=o["total_hi"] + hi,
                             total_ship_lo=o["total_ship_lo"] + hi)
                    continue
                out[(vk, "made T3")] = dict(vendor=vk + " (T3 pieces)", total_hi=hi, total_ship_lo=hi,
                                            channel="PO" if rule.startswith("a PO") else "PCard",
                                            order_wd=E.STAGGER_WD if rule.startswith("its own card order") else 0)
    return out, full


def _bench_hz():
    """Each frame's first mode on fixturing's bench, from bench_frames.json ({} before bench_frames.py has run)."""
    p = HERE / "bench_frames.json"
    if not p.exists():
        return {}
    return {k: v["bench_Hz"] for k, v in json.load(open(p))["frames"].items()}


BENCH_HZ = _bench_hz()


def cards_test(od):
    card = {k: o for k, o in od.items() if o["channel"] != "PO"}
    over = [(o["vendor"], o["total_hi"], o["channel"]) for o in card.values() if o["total_ship_lo"] > CARD_ORDER]
    edge = [(o["vendor"], o["total_ship_lo"], o["total_hi"]) for o in card.values()
            if o["total_hi"] > CARD_ORDER >= o["total_ship_lo"]]
    month = sum(o["total_hi"] for o in card.values())
    n_cards = max(1, math.ceil(month / CARD_MONTH))
    pos = sorted({o["vendor"] for o in od.values() if o["channel"] == "PO"})
    txt = (f"{len(card)} card orders, ${r500(month):,} at the high end with tax and shipping: at least {n_cards} cards "
           f"at $10,000 a card a month; POs (10-14 working days, in the weeks): {', '.join(pos) or 'none'}")
    etxt = ("; on the card only if shipping comes in low: " + ", ".join(
        f"{v} ${a:,.0f}-{b:,.0f} with tax and the shipping allowance's low and high ends (else a PO)" for v, a, b in edge)
        if edge else "")
    if over:
        return "fail", txt + etxt + "; over $3,500 on a card even at the low shipping: " + ", ".join(
            f"{v} ${x:,.0f}" + (" (eBay takes cards: how BYU buys a listing this size is a question for purchasing)"
                                if ch == "eBay" else "") for v, x, ch in over)
    return ("edge" if edge else "pass"), txt + etxt


def check(row):
    d = {v: row[v] for v in S.ORDER}
    wk = [float(row[k]) for k in ("weeks_low", "weeks_expected", "weeks_high")]
    pex = [float(row[k]) for k in ("price_ex_facility_low_usd", "price_ex_facility_expected_usd",
                                   "price_ex_facility_high_usd")]
    lab = float(row["price_labor_expected_usd"])
    od, full = orders(d)
    split = E.price_split(full["rows"])
    tax_e = split["tax"][1]
    las = d["laser"]
    info = LASER_INFO.get(las, {})
    T = {}
    # hard thresholds
    T["R-SAFE-GATE"] = ("pass", "strict gate, fails closed (safety/gate.py)")
    T["R-SAFETY-KIT"] = ("pass", "S2 eyewear (3 pairs), S10 NOTICE sign, S25 labels and the rest of the kit (#412 as "
                                 "trimmed for a sealed Class 1 machine, 2026-12-13) in the bill and the price")
    T["A-INERT-CYL"] = argon_test(d, row.get("argon_cylinders"))
    T["R-WEEKS-6"] = ("pass" if wk[1] <= 6.0 else "fail",
                      f"{wk[1]:.1f} weeks expected ({wk[0]:.1f}-{wk[2]:.1f})" + ("; the high end too" if wk[2] <= 6
                                                                                  else ""))
    T["R-PRICE-35K"] = ("pass" if pex[1] < 35000 else "fail",
                        f"${r500(pex[1]):,} expected without facility work (${r500(pex[0]):,}-${r500(pex[2]):,})")
    T["R-BYU-ASSEMBLES"] = ("pass" if row["route"] in ("outside", "outside_rush") else "fail",
                            f"route {row['route']}, BYU shop {float(row['byu_shop_h_expected']):.1f} h")
    if d["bed"] in ("d40", "d40_then_t3"):
        T["R-D40-OVERDOSE-FIX"] = ("pass" if d["powder"] in ("slit15", "shutter") else "fail", f"hopper {d['powder']}")
    else:
        T["R-D40-OVERDOSE-FIX"] = ("n/a", "no Ø40 bed")
    T["R-CLOSED-LOOP"] = ("partly", "monitoring deferred: three spare glands (FIT1) and MK-15c's AE face now; the camera "
                          "and light ports' places kept clear, their blocks and rings later (lean README)")
    T["R-CARDS-POS"] = cards_test(od)
    T["R-SIEVE"] = ("pass", "the DEM's PSD sits at the 20-63 um cut's limits (analysis/powder/deposit/dem.py)")
    T["FM-NO-INHOUSE-LASER"] = ("pass", "bought laser")
    # goals and preferences
    T["R-WEEKS-3"] = ("pass" if wk[1] <= 3.0 else "miss", f"{wk[1]:.1f} weeks expected")
    sub = dict(x.split("=") for x in row["sub_scores"].split())
    T["R-PART-POWER"] = ("pass" if float(sub["process"]) > 0 else "miss", f"process sub-score {float(sub['process']):.2f}")
    T["R-PART-GAS"] = (lambda t: ("pass" if t[0] == "pass" else "miss", t[1]))(gas_test(d))
    T["R-PART-SPREAD"] = ("pass" if d["powder"] != "slot3_as_drawn" else "miss", f"hopper {d['powder']}")
    hz = S.LEVELS["frame"][d["frame"]].meta.get("f1_both_legs_Hz") or S.LEVELS["frame"][d["frame"]].meta["f1_Hz"]
    bh = BENCH_HZ.get(d["frame"])
    if bh is not None:      # "as fixed to its table": fixturing's bench (PR 421) under the frame (bench_frames.py)
        T["R-FRAME-60HZ"] = ("pass" if bh >= 60 else "miss", f"frame {d['frame']}: {bh:.1f} Hz on fixturing's bench "
                             f"(bench_frames.md; {hz:.1f} Hz on a rigid base, the level's)")
    else:
        T["R-FRAME-60HZ"] = ("pass" if hz >= 60 else "miss", f"frame {d['frame']}: {hz:.1f} Hz first mode, full head "
                             "(rigid base)")
    e8 = d["bed"] in ("t3", "d40_then_t3")
    T["R-SPECIMEN"] = ("pass" if e8 else "allowed",
                       "three sub-size E8 bars a build" if e8 else
                       "smaller bars on the Ø40: allowed, since no safe E8 design meets both thresholds")
    T["R-E8-3BARS"] = ("pass" if e8 else "miss", "three a build" if e8 else "no E8 bars")
    T["R-LASER-DEFAULT"] = ("pass" if las in LASER_120V_300W and d["circuits"] in EXISTING_CIRCUITS else "reason",
                            f"{las} ({info.get('mains', '?')}, {info.get('cooling', '?')}-cooled), circuits "
                            f"{d['circuits']}")
    T["R-COOLING"] = ("pass" if info.get("cooling") == "air" else "miss",
                      f"{info.get('cooling', '?')}-cooled" + ("" if info.get("cooling") == "air" else
                                                             f"; cooling {d['cooling']} (Facilities, OQ-CHILLED-WATER)"))
    ret = info.get("returns", "")
    used = las != "L1v1"
    ok = (not used) or any(k in ret for k in ("guarantee", "returns")) and "no returns" not in ret
    T["R-USED-OK"] = ("pass" if ok else "miss", f"{las}: {ret}")
    # open questions the point rides on
    oq = []
    if d["chamber"] == "box":
        oq.append("OQ-PURGE-O2")
    if d["circuits"] in EXISTING_CIRCUITS:
        oq.append("OQ-120V-CIRCUIT")
    if info.get("cooling") == "water" and d["cooling"] == "loop":
        oq.append("OQ-CHILLED-WATER")
    oq.append("OQ-35K-COVERS")
    three = (pex[1], pex[1] - lab, pex[1] - lab - tax_e)
    return T, oq, three, od


KINDS = {"R-SAFE-GATE": "hard", "R-SAFETY-KIT": "hard", "A-INERT-CYL": "hard", "R-WEEKS-6": "hard",
         "R-PRICE-35K": "hard", "R-BYU-ASSEMBLES": "hard", "R-D40-OVERDOSE-FIX": "hard", "R-CLOSED-LOOP": "hard",
         "R-CARDS-POS": "hard", "R-SIEVE": "hard", "FM-NO-INHOUSE-LASER": "hard", "R-WEEKS-3": "goal",
         "R-PART-POWER": "goal", "R-PART-GAS": "goal", "R-PART-SPREAD": "goal", "R-FRAME-60HZ": "goal",
         "R-SPECIMEN": "preference", "R-E8-3BARS": "preference", "R-LASER-DEFAULT": "preference",
         "R-COOLING": "preference", "R-USED-OK": "process rule"}


def short(pid):
    return pid.replace("-thor", "").replace("-eksma", "").replace("-fepre", "")


def main(front_csv=HERE / "front.csv"):
    rows = list(csv.DictReader(open(front_csv)))
    src = {r["req_id"]: r for r in csv.DictReader(open(REQ))} if REQ.exists() else {}
    out, md_rows, counts = [], [], defaultdict(lambda: defaultdict(int))
    for row in rows:
        T, oq, three, od = check(row)
        hard = [k for k, (s, _) in T.items() if KINDS[k] == "hard" and s == "fail"]
        soft = [k for k, (s, _) in T.items() if KINDS[k] != "hard" and s in ("miss", "reason")]
        part = [k for k, (s, _) in T.items() if s in ("partly", "task", "edge")]
        for k, (s, _) in T.items():
            counts[k][s] += 1
        out.append(dict(id=row["id"], function=row["function_score"], weeks_expected=row["weeks_expected"],
                        price_ex_facility_expected=f"{three[0]:.0f}", price_without_labor=f"{three[1]:.0f}",
                        price_without_labor_or_tax=f"{three[2]:.0f}", hard_fails=" ".join(hard),
                        goals_missed=" ".join(soft), partly=" ".join(part), open_questions=" ".join(oq),
                        **{k: f"{s}: {t}" for k, (s, t) in T.items()}))
        md_rows.append((row, hard, soft, part, oq, three))
    with open(HERE / "requirements.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    n = len(rows)
    L = ["# The front against Sterling's requirements", "",
         "Generated by `requirements_check.py` from `front.csv`. The tests come from the requirements audit (issue 401, "
         "PR 402, `docs/requirements/` at `ceec512b` on `claude/issue-401-20261212-0746`), with their sources, in "
         "[`../requirements/requirements_front.csv`](../requirements/requirements_front.csv). A hard threshold takes a "
         "point off the front when it fails; goals and preferences are reported. `reason` means the point departs "
         "from a stated default and the write-up has to say why. Per point and test: [`requirements.csv`](requirements.csv).",
         "", f"## How the {n} front points do", "",
         "| Test | Kind | Pass | Fail or miss | Other | What the test reads |", "|---|---|---:|---:|---|---|"]
    for k, kind in KINDS.items():
        c = counts[k]
        other = ", ".join(f"{v} {s}" for s, v in c.items() if s not in ("pass", "fail", "miss"))
        test = src.get(k, {}).get("test", "")[:140].replace("|", "/")
        L.append(f"| {k} | {kind} | {c.get('pass', 0)} | {c.get('fail', 0) + c.get('miss', 0)} | {other} | {test} |")
    L += ["", "## Each point", "",
          "Prices are expected, without facility work (R-FACILITY-APART), then without the labor line, then without "
          "labor and sales tax (OQ-35K-COVERS asks which of these $35,000 covers).", "",
          "| Point | Function | Weeks (exp) | Price | No labor | No labor or tax | Hard thresholds failed | "
          "Goals and preferences missed | Partly met | Open questions it rides on |",
          "|---|---:|---:|---:|---:|---:|---|---|---|---|"]
    for row, hard, soft, part, oq, three in md_rows:
        L.append(f"| `{short(row['id'])}` | {float(row['function_score']):.2f} | {float(row['weeks_expected']):.1f} | "
                 f"${r500(three[0]):,} | ${r500(three[1]):,} | ${r500(three[2]):,} | {', '.join(hard) or 'none'} | "
                 f"{', '.join(soft) or 'none'} | {', '.join(part) or 'none'} | {', '.join(oq)} |")
    L += ["", "Point ids drop the levels every front point shares (Thorlabs piston, EKSMA dump, field evaluation booked "
          "early). Full ids, levels and bills: [`front.csv`](front.csv), [`bom/`](bom/).", ""]
    picks = pick_with_requirements(rows, out)
    L += ["## The picks once the requirements are applied", "",
          "No front point meets R-WEEKS-6 or R-PRICE-35K, so those two can't choose. R-PRIORITY ranks a real part "
          "above weeks and weeks above price. These picks keep the front points that fail no other hard threshold "
          "(a task, such as the industrial hygienist's review before the T3 bed, is allowed), print a real part "
          "(R-PART-GAS, R-PART-SPREAD, R-PART-POWER) and have a return window or guarantee on the laser (R-USED-OK). "
          f"{len(picks['set'])} of {n} points are left.", "",
          "| Pick | Point | Function | Weeks (low / exp / high) | All-in, expected (facility work apart) | "
          "With facility work |",
          "|---|---|---:|---|---:|---:|"]
    byid = {r["id"]: r for r in rows}
    for role, pid in picks["picks"].items():
        r = byid[pid]
        L.append(f"| {role} | `{short(pid)}` | {float(r['function_score']):.2f} | {float(r['weeks_low']):.1f} / "
                 f"{float(r['weeks_expected']):.1f} / {float(r['weeks_high']):.1f} | "
                 f"${r500(r['price_ex_facility_expected_usd']):,} | ${r500(r['price_expected_usd']):,} |")
    L.append("")
    (HERE / "requirements.md").write_text("\n".join(L))
    summ = {k: dict(v) for k, v in counts.items()}
    (HERE / "requirements_summary.json").write_text(json.dumps(dict(n=n, counts=summ, picks=picks), indent=1))
    print(json.dumps(dict(n=n, counts=summ, picks=picks["picks"])))


def pick_with_requirements(rows, out):
    """The front points that pass every hard threshold except weeks and price, print a real part and have a returnable
    or guaranteed laser; then the knee rule over them (scaled over the whole front), the fastest, the cheapest and
    the fastest with E8 bars."""
    import numpy as np
    keep = []
    for row, o in zip(rows, out):
        hard = set(o["hard_fails"].split())
        if hard - {"R-WEEKS-6", "R-PRICE-35K"}:
            continue
        if any(o[k].startswith(("miss", "fail")) for k in ("R-PART-GAS", "R-PART-SPREAD", "R-PART-POWER", "R-USED-OK")):
            continue
        keep.append(row)
    F = lambda r: np.array([-float(r["function_score"]), float(r["weeks_expected"]),  # noqa: E731
                            float(r["price_ex_facility_expected_usd"])])
    allF = np.array([F(r) for r in rows])
    lo, span = allF.min(0), np.where(np.ptp(allF, 0) > 1e-9, np.ptp(allF, 0), 1.0)
    picks = {}
    if keep:
        dist = [float(np.sqrt((((F(r) - lo) / span) ** 2).sum())) for r in keep]
        picks["knee, requirements applied"] = keep[int(np.argmin(dist))]["id"]
        key = lambda r: (round(float(r["weeks_expected"]), 2), float(r["price_ex_facility_expected_usd"]))  # noqa: E731
        picks["fastest real part"] = min(keep, key=key)["id"]
        bars = [r for r in keep if r["bed"] in ("t3", "d40_then_t3")]
        if bars:
            picks["fastest E8 bars"] = min(bars, key=key)["id"]
        picks["cheapest, requirements applied"] = min(
            keep, key=lambda r: float(r["price_ex_facility_expected_usd"]))["id"]
    return dict(set=[r["id"] for r in keep], picks=picks)


if __name__ == "__main__":
    main()
