"""Enumerate the design space, evaluate every design, and write the Pareto front.

    python run_front.py                # enumerate the trade-off variables (the rest at their cheapest safe level)
    python run_front.py --all-toggles  # also enumerate the toggles (site, handling, cylinder, pump, controls, ...)

Writes, in this folder:
    pareto.csv.gz    every evaluated design (gzip): levels, the four objectives (low / expected / high), sub-scores,
                     safety (strict and if-confirmed) with reasons, and whether it is dominated
    front.csv        the non-dominated designs that pass the strict safety gate
    front.png        function score against expected weeks, price as color; 3- and 6-week lines, the $35,000 mark
    knee.md          the knee point, why, and what would change it
    bom/<id>.csv     each front point's lines, vendor by vendor, with status and source; bom/<id>.md its BYU work
    sensitivity.csv  the function score's weights resampled: how often each front design stays on the front

Objectives: safety pass (a gate, never traded), function score (max), weeks expected (min), price expected (min).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import pathlib
import random
import sys
import time
from collections import defaultdict

import numpy as np

import evaluate as E
import space as S

HERE = pathlib.Path(__file__).resolve().parent
TARGET_WEEKS = (3.0, 6.0)
TARGET_PRICE = 35000.0

# the toggles held at one level in the default run (their other levels are costed one at a time in options.md)
HELD = dict(cooling="loop", site="buy", handling="glove_bag", cylinder="wall", pump="yes", controls="rtc4_refurb_pc",
            monitoring="deferred")


def design_id(d):
    fe = {"prebooked": "fepre", "after": "feafter"}.get(d.get("field_eval"), "")
    if d["family"] != "diy":
        return f"{d['family']}-c{d['crew']}-{d['site']}" + (f"-{fe}" if fe else "")
    parts = [d["laser"], d["chamber"], d["bed"], d["t3_route"] if d["t3_route"] != "na" else "",
             {"bo": "gasbo", "recipe110": "gasr110"}.get(d.get("t3_gas"), ""),
             {"recipe47": "gasr47", "drawn32": "gas32"}.get(d.get("d40_gas"), ""),
             "thor" if d["piston"] == "thorlabs" else "zab", d["powder"], d["frame"], d["route"], d["dump"],
             d["window"], f"circ{d.get('circuits', 'A')}", fe, f"c{d['crew']}"]
    extra = [f"{k}={d[k]}" for k in HELD if d.get(k) not in (None, "na", HELD[k])]
    return "-".join(p for p in parts if p) + ("-" + "-".join(extra) if extra else "")


def nondominated(F):
    """F: n x m array to minimize. Returns a boolean mask of the non-dominated rows (sorted sweep, vectorized against
    the front found so far)."""
    F = np.asarray(F, dtype=float)
    n = len(F)
    mask = np.zeros(n, dtype=bool)
    order = np.lexsort(F.T[::-1])                 # by the first objective, ties broken by the next ones
    best = np.empty((0, F.shape[1]))
    for i in order:
        f = F[i]
        if len(best) and np.any(np.all(best <= f, axis=1) & np.any(best < f, axis=1)):
            continue
        if len(best) and np.any(np.all(best == f, axis=1)):
            mask[i] = True                        # a duplicate of a front point is on the front too
            continue
        mask[i] = True
        best = np.vstack([best, f])
    return mask


# The price the front ranks on. R-FACILITY-APART (the requirements audit, issue 401): "CB 154 work (circuit, exhaust,
# argon plumbing, LSO, EHS) is a separate list, outside the all-in total." So the front ranks on the all-in with the
# facility rows apart (evaluate.FACILITY_ROW_KEYS), and a tie on it goes to the design with less facility work.
# FRONT_PRICE_WITH_FACILITY=1 ranks on the total instead (the 19:39 run did).
PRICE_APART = os.environ.get("FRONT_PRICE_WITH_FACILITY", "0") != "1"


def pobj(r):
    p = r["price"][1]
    if not PRICE_APART:
        return p
    return p - r.get("price_facility", (0.0, 0.0, 0.0))[1] + 1e-6 * p


def objectives(r):
    return np.array([-r["function"], r["weeks"][1], pobj(r)])


# "The desktop LPBF machine BYU only assembles" (the synthesis request; R-BYU-ASSEMBLES in the requirements audit,
# issue 401): every made part from outside, BYU doing assembly and at most minor machining. The BYU-shop routes
# (28.7-71.5 shop hours) are more than minor, so the front is built from the other routes. `--with-shop` puts them
# back, for the comparison in the README.
ASSEMBLE_ONLY = True
OUTSIDE_ROUTES = ("outside", "outside_rush")
OUTSIDE_T3 = ("na", "xometry", "mix_cheap", "mix_fast")


def byu_assembles(d):
    return d["family"] != "diy" or (d["route"] in OUTSIDE_ROUTES and d.get("t3_route", "na") in OUTSIDE_T3)


def _ex_fac(r):
    f = r.get("price_facility", (0.0, 0.0, 0.0))
    return tuple(r["price"][i] - f[i] for i in range(3))


def _eval_one(d):
    r = E.evaluate(d)
    r["id"] = design_id(d)
    return r


def run(all_toggles=False, extra_fix=None, quiet=False):
    t0 = time.time()
    fix = {} if all_toggles else dict(HELD)
    fix.update(extra_fix or {})
    ds = list(S.designs(fix=fix))
    if ASSEMBLE_ONLY:
        ds = [d for d in ds if byu_assembles(d)]
    import multiprocessing as mp
    n = max(1, min(4, mp.cpu_count()))
    if n > 1 and len(ds) > 2000:
        with mp.get_context("fork").Pool(n) as pool:
            res = pool.map(_eval_one, ds, chunksize=500)
    else:
        res = [_eval_one(d) for d in ds]
    if not quiet:
        print(f"{len(res)} designs in {time.time() - t0:.1f} s")
    return res


def mark_front(res, key="safety"):
    safe = [r for r in res if r[key]]
    if not safe:
        return []
    Fm = np.array([objectives(r) for r in safe])
    m = nondominated(Fm)
    for r in res:
        r["dominated_" + key] = None if not r[key] else True
    front = []
    for r, ok in zip(safe, m):
        r["dominated_" + key] = not ok
        if ok:
            front.append(r)
    front.sort(key=lambda r: (r["weeks"][1], pobj(r)))
    return front


def knee(front):
    """The front point nearest the ideal after scaling each objective to [0, 1] over the front, among those that
    meet the 6-week threshold if any do."""
    Fall = np.array([objectives(r) for r in front])
    lo, hi = Fall.min(0), Fall.max(0)                  # scaled over the whole front, so a few dollars between two
    span = np.where(hi - lo > 1e-9, hi - lo, 1.0)      # near-identical points don't count as the full price range
    cand = [r for r in front if r["weeks"][1] <= TARGET_WEEKS[1]] or front
    F = np.array([objectives(r) for r in cand])
    Z = (F - lo) / span
    dist = np.sqrt((Z ** 2).sum(1))
    i = int(np.argmin(dist))
    return cand[i], dict(zip([r["id"] for r in cand], dist.round(3)))


VARS = [v for v in S.ORDER]


def write_pareto(res, path):
    cols = (["id", "family"] + [v for v in VARS if v != "family"] +
            ["safety_pass", "safety_pass_if_confirmed", "safety_fails", "safety_conditions", "function_score"] +
            [f"s_{k}" for k in E.WEIGHTS] +
            ["weeks_low", "weeks_expected", "weeks_high", "milestone", "price_low_usd", "price_expected_usd", "price_high_usd", "byu_shop_h_expected",
             "byu_labor_h_expected", "under_35k_expected", "within_6_weeks_expected", "within_3_weeks_expected",
             "dominated", "price_ex_facility_low_usd", "price_ex_facility_expected_usd", "price_ex_facility_high_usd",
             "price_facility_expected_usd", "price_labor_expected_usd", "card_orders_high_usd", "po_vendors",
             "argon_cylinders", "byu_assembles"])
    import gzip
    opener = (lambda p: gzip.open(p, "wt", newline="", compresslevel=6)) if str(path).endswith(".gz") else \
        (lambda p: open(p, "w", newline=""))
    with opener(path) as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in res:
            d = r["design"]
            dom = r.get("dominated_safety")
            w.writerow([r["id"], d["family"]] + [d.get(v, "na") for v in VARS if v != "family"] +
                       ["yes" if r["safety"] else "no", "yes" if r["safety_if_confirmed"] else "no",
                        "; ".join(r["safety_fails"]), ";".join(c.split(":")[0] for c in r["safety_conditions"]),
                        f"{r['function']:.4f}"] +
                       [f"{r['sub'][k]:.3f}" for k in E.WEIGHTS] +
                       [f"{x:.2f}" for x in r["weeks"]] + [r["milestone"]] +
                       [f"{x:.0f}" for x in r["price"]] + [f"{r['shop_h'][1]:.1f}", f"{r['labor_h'][1]:.0f}",
                                                           "yes" if pobj(r) <= TARGET_PRICE else "no",
                                                           "yes" if r["weeks"][1] <= TARGET_WEEKS[1] else "no",
                                                           "yes" if r["weeks"][1] <= TARGET_WEEKS[0] else "no",
                                                           "unsafe" if dom is None else ("yes" if dom else "no")] +
                       [f"{x:.0f}" for x in _ex_fac(r)] +
                       [f"{r.get('price_facility', (0, 0, 0))[1]:.0f}", f"{r.get('price_labor', (0, 0, 0))[1]:.0f}",
                        f"{r.get('card_usd', 0):.0f}", " / ".join(r.get("po_vendors", ())), r.get("cylinders", ""),
                        "yes" if byu_assembles(d) else "no"])


OUTSRC_BEST = HERE.parent / "outsourced-parts" / "out" / "best.csv"
OUTSRC_BEST_SRC = "desktop-lpbf/pareto/outsourced-parts/out/best.csv"
_OB = {}


def _outsrc_best():
    """The outsourced-parts run's picks per piece (merged in PR 404): best, floor, cheapest and fastest routes."""
    if not _OB and OUTSRC_BEST.exists():
        _OB.update({x["pid"]: x for x in csv.DictReader(open(OUTSRC_BEST))})
    return _OB


_vendor_of_route = S.vendor_of_route


def _vendor_table(rows, full, d):
    """Each vendor's lines and how its order is bought, as the order model boxes them (fast-track/orders/mock_orders.py
    with lean_cost's limit: a vendor's lines a box, a box whose goods reach $3,201 at the high price a PO, which is
    $3,500 with tax and $60 of shipping); made parts are one order a vendor, and a second set of made pieces at the
    same vendor follows evaluate.card_rule."""
    lim = E.F.PO_LIMIT
    how = defaultdict(set)
    card_days = defaultdict(set)                  # a vendor over the limit orders one stage at a time, a week apart
    for (vk, rel, grp), xs in full["sched"]["boxes"].items():
        hi = sum(x["hi"] for x in xs)
        for x in xs:
            ch = x.get("channel", "PCard")
            if ch == "eBay" and hi >= lim:
                how[vk].add(f"eBay (card; ${hi * (1 + E.TAX):,.0f} with tax at the high price, over a card's $3,500: "
                            "a question for purchasing, R-CARDS-POS)")
            else:
                how[vk].add({"PCard": "card", "eBay": "eBay (card)", "PO": "purchase order"}.get(ch, ch))
            if ch == "PCard":
                day = x.get("order_wd", 0)
                if x["id"] in E.ftlib.ORDER_DATE and not rel:      # ordered on its own on a later day (ftlib.py)
                    day = E.ftlib.wd_of_date(__import__("datetime").date.fromisoformat(E.ftlib.ORDER_DATE[x["id"]]))
                card_days[vk].add(("after FT-0's O2 log, day " if rel else "day ") + f"{day:g}")
    for vk, days in card_days.items():
        srt = sorted(days, key=lambda t: (t.startswith("after"), float(t.split()[-1])))
        if "card" in how[vk] and (len(days) > 1 or srt != ["day 0"]):
            how[vk].discard("card")
            how[vk].add(f"card, {len(days)} orders by stage ({', '.join(srt)})" if len(days) > 1 else
                        f"card ({srt[0]})")
    rkey, _ = E.route_of(d)
    route = E.ROUTES[rkey]
    t3v = E.card_rule_text(route, S.T3_VENDOR_USD.get(d.get("t3_route"), {})) if d.get("bed") in ("t3", "d40_then_t3") \
        else {}
    made = defaultdict(float)                     # (vendor, T3 stage?) -> the made-part order's high end
    for x in rows:
        if str(x["group"]).startswith("made part"):
            made[(x["vendor"], x["stage"] == "FT-1T3")] += float(x["high_usd"])
    by = defaultdict(lambda: [0, 0.0, 0.0, []])
    for x in rows:
        b = by[x["vendor"] or "?"]
        b[0] += 1
        b[1] += float(x["low_usd"])
        b[2] += float(x["high_usd"])
        b[3].append(x["id"])
    out = ["", "## Vendors (each line's vendor; how the order is bought)", "",
           "| Vendor | Lines | Low | High | Bought by | Line ids |", "|---|---:|---:|---:|---|---|"]
    for v, (n, lo, hi, ids) in sorted(by.items(), key=lambda kv: -kv[1][2]):
        if v in ("lab", "lab H2D", "BYU shop"):
            ch = "BYU (no purchase)"
        elif v in how:
            ch = " and ".join(sorted(how[v]))
        else:
            parts = [(t3, made[(v, t3)]) for t3 in (False, True) if made.get((v, t3))]
            ch = "; ".join(
                (f"T3 pieces ${x:,.0f}: {t3v.get(v, 'card')}" if t3 else
                 f"made-part order ${x:,.0f}: " + ("a PO" if x >= lim else "card"))
                for t3, x in parts) or "order"
        out.append(f"| {v} | {n} | ${lo:,.0f} | ${hi:,.0f} | {ch} | {', '.join(ids[:12])}"
                   f"{' ...' if len(ids) > 12 else ''} |")
    out += ["", "Before tax and the shipping allowance. A vendor's order whose goods reach "
            f"${lim:,.0f} at the high price is a purchase order (10-14 working days in the weeks): a card's $3,500 "
            "less tax and $60 of shipping (lean_cost.py). R-CARDS-POS in requirements.md also tries each card order "
            "with its shipping allowance's ends, so an order just under the limit here can show there as on the edge. "
            "A vendor whose bought lines across stages reach the limit orders one stage at a time, a week apart "
            "(mock_orders.py's STAGGER: S1 and S2 on day 0, FT-0 on day 5, FT-1 on day 10), so each order stays on a "
            "card; the table lists those days, and the day of a line ordered on its own later (S20). A vendor with both made-part and T3 orders takes them as one card order while they fit; if not, the T3 "
            "pieces go a week later as their own card order (evaluate.STAGGER_WD), or on a PO if they alone "
            "are over. Prices of the T3 pieces on a mixed route are the outsourced-parts run's per-piece quotes; the "
            "all-in carries the set as its level's lump sum."]
    return out


_ROOT = HERE.parents[2]                       # the repository's root (front -> pareto -> desktop-lpbf -> root)
_SHORT = {"configurations.csv": "desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv",
          "lean/": "desktop-lpbf/fast-track/lean/", "fab/": "desktop-lpbf/fast-track/fab/",
          "flat/": "desktop-lpbf/fast-track/flat/"}
_GH = "https://github.com/vertical-cloud-lab/digital-alloy-lab"


def linkify(text, up="../../../../"):
    """A BOM page's sources as links: repository paths (full, or the lean run's short ones) to the files, from
    front/bom/ (`up` climbs to the repository's root from the page), and PR / issue numbers to GitHub. Only paths
    that exist are linked."""
    import re

    def path_link(m):
        raw = m.group(0)
        path = raw.rstrip(".,;:)")
        tail = raw[len(path):]
        full = path
        if not path.startswith("desktop-lpbf/"):
            for k, v in _SHORT.items():
                if path == k or (k.endswith("/") and path.startswith(k)):
                    full = v + path[len(k):] if k.endswith("/") else v
                    break
            else:
                return raw
        if not (_ROOT / full).exists():
            return raw
        return f"[{path}]({up}{full}){tail}"
    out = re.sub(r"(?<![\w/\[])(?<!\]\()(?:desktop-lpbf/[\w./-]+|configurations\.csv|(?:lean|fab|flat)/[\w./-]+)",
                 path_link, text)
    out = re.sub(r"\bPR #?(\d{3})\b", lambda m: f"[PR {m.group(1)}]({_GH}/pull/{m.group(1)})", out)
    out = re.sub(r"\bissue #?(\d{3})\b", lambda m: f"[issue {m.group(1)}]({_GH}/issues/{m.group(1)})", out)
    out = re.sub(r"(?<![\w\[/])#(\d{3})\b", lambda m: f"[#{m.group(1)}]({_GH}/issues/{m.group(1)})", out)
    return out


def bom(r, folder):
    """The front point's lines by vendor, with status and source, and its BYU-side work."""
    d = r["design"]
    full = E.evaluate(d, detail=True)
    folder.mkdir(exist_ok=True)
    rows = []
    for x in full["lines"]:
        rows.append(dict(id=x["id"], item=x.get("item", "")[:120], vendor=x.get("vendor", ""),
                         qty=x.get("qty", 1), low_usd=round(x["lo"], 2), high_usd=round(x["hi"], 2),
                         stage=x.get("stage", ""), status=x.get("status", "quote"), group=x.get("group", ""),
                         source=x.get("source", "")[:200]))
    if d["family"] == "diy":
        rkey, _ = E.route_of(d)
        v = E.ROUTES[rkey]
        for row in (v.get("rows") or v.get("v1rows") or []):
            if rkey.startswith("v2") and row["kind"] in ("machined", "hand"):
                continue                       # variant 2: these come from BYU's shop (below)
            rows.append(dict(id=row["pid"], item=row["name"][:120], vendor=row["vendor"], qty=row["qty"],
                             low_usd=round(row["price"], 2), high_usd=round(row["price"], 2), stage=row["state"],
                             status="quote" if row["vendor"] not in ("lab", "lab H2D", "BYU shop") else "estimate",
                             group="made part: " + row["route"][:60], source="desktop-lpbf/fast-track/lean/out/made-parts.csv"))
        if rkey.startswith("v2"):
            for pid in v["shop_pids"]:
                rows.append(dict(id=pid, item="BYU shop", vendor="BYU shop", qty=1, low_usd=0, high_usd=0, stage="",
                                 status="estimate", group="made part: BYU shop", source="flat/out/hours_flat.json"))
        if d["bed"] in ("t3", "d40_then_t3"):
            for p in S.T3_PIECES:
                xr = S.XOM[p]
                if d["t3_route"] == "xometry":
                    rows.append(dict(id=p, item=xr["name"][:100] + " (Xometry's lowest tier)", vendor="Xometry", qty=xr["qty_ft1"],
                                     low_usd=float(xr["xometry_ft1_least_usd"]), high_usd=float(xr["xometry_ft1_least_usd"]),
                                     stage="FT-1T3", status="quote", group="made part: T3",
                                     source=f"{S.XOM_SRC} {xr['xometry_quote'] if 'xometry_quote' in xr else ''}"))
                elif d["t3_route"] in ("mix_cheap", "mix_fast") and p in _outsrc_best():
                    # the outsourced-parts run's pick for the piece (cheapest or fastest quote with the drawing's fits
                    # in front of the vendor); the all-in prices the set as the level's lump sum
                    k = "cheapest" if d["t3_route"] == "mix_cheap" else "fastest"
                    b = _outsrc_best()[p]
                    lv_ = S.LEVELS["t3_route"][d["t3_route"]].meta["usd"]
                    rows.append(dict(id=p, item=xr["name"][:120], vendor=_vendor_of_route(b[f"{k}_route"]),
                                     qty=xr["qty_ft1"], low_usd=float(b[f"{k}_usd"]), high_usd=float(b[f"{k}_usd"]),
                                     stage="FT-1T3", status="quote",
                                     group=f"made part: T3 ({b[f'{k}_route'][:40]}, {b[f'{k}_lead_days']} days)",
                                     source=f"{OUTSRC_BEST_SRC} {b[f'{k}_option']}; the all-in carries the 14 pieces "
                                     f"as the level's ${lv_[0]:,.0f}-{lv_[1]:,.0f} (c80cb04a)"))
                else:
                    rows.append(dict(id=p, item=xr["name"][:120], vendor="BYU shop", qty=xr["qty_ft1"], low_usd=0,
                                     high_usd=0, stage="FT-1T3", status="estimate", group="made part: T3 (BYU shop "
                                     f"{xr['in_house_h_expected']} h)", source=S.XOM_SRC))
        if d["t3_route"] in ("xometry", "mix_cheap", "mix_fast"):
            # the T3 route's 2.3 h of hand work (space.t3_route_levels): the Macor standoffs, cut from H4's rod
            rows.append(dict(id="MK-24s", item="Macor standoffs for the T3 well block, cut by hand from H4's rod",
                             vendor="lab", qty=1, low_usd=0, high_usd=0, stage="FT-1T3", status="estimate",
                             group="made part: T3 (hand work, 2.3 h)",
                             source="desktop-lpbf/pareto/bed-recoater/options.csv (MK-24s lab)"))
    with open(folder / f"{r['id']}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    ex = _ex_fac(r)
    md = [f"# {r['id']}", "", f"- Function score {r['function']:.3f}; weeks {r['weeks'][0]:.1f} / {r['weeks'][1]:.1f} / "
          f"{r['weeks'][2]:.1f} (first print {r['date'][0]} / {r['date'][1]} / {r['date'][2]}, {r['milestone']})",
          f"- All-in ${ex[0]:,.0f} / ${ex[1]:,.0f} / ${ex[2]:,.0f}, with CB 154's facility work apart "
          f"(R-FACILITY-APART); with it ${r['price'][0]:,.0f} / ${r['price'][1]:,.0f} / ${r['price'][2]:,.0f}",
          f"- Safety: {'pass' if r['safety'] else 'FAIL'}" + (f"; conditions: {'; '.join(r['safety_conditions'])}"
                                                               if r["safety_conditions"] else ""), "",
          "## The levels", ""]
    air = S.LEVELS["laser"][d["laser"]].meta.get("cooling") != "water"
    for v in VARS:
        if d.get(v) not in (None, "na"):
            if v == "cooling" and air:
                # the cooling level applies to water-cooled lasers only (reviewer finding, 2026-12-12)
                md.append("- **cooling**: none for the laser (air-cooled); the TEYU CW-5000DI recirculator (L10a) "
                          "cools the scan head and the dump, a line of the bill")
                continue
            L = S.LEVELS[v][d[v]]
            md.append(f"- **{v}**: {L.label} ({L.status}; {linkify(L.source)})")
    md += ["", "## The price's lines (low / expected / high)", "",
           "Lines marked *facility work* are CB 154's: the circuits, the cooling work, the exhaust run and the field "
           "evaluation. The all-in leaves them out, as R-FACILITY-APART asks; the 10 % contingency covers them too, "
           "so its facility share is left out of the all-in as well.", "",
           "| Line | Low | Expected | High | Note |", "|---|---:|---:|---:|---|"]
    for row in full["rows"]:
        name = f"{row[0]} (*facility work*)" if any(k in str(row[0]) for k in E.FACILITY_ROW_KEYS) else row[0]
        md.append(f"| {name} | ${row[1]:,.0f} | ${row[2]:,.0f} | ${row[3]:,.0f} | {linkify(str(row[5]))} |")
    md += [f"| **All-in, facility work apart** | **${ex[0]:,.0f}** | **${ex[1]:,.0f}** | **${ex[2]:,.0f}** | |",
           f"| **With facility work** | **${r['price'][0]:,.0f}** | **${r['price'][1]:,.0f}** | "
           f"**${r['price'][2]:,.0f}** | |"]
    md += _vendor_table(rows, full, d)
    lab_note = next((x[5] for x in full["rows"] if str(x[0]).startswith("Assembly and commissioning labor")), "")
    own = [x for x in rows if x["vendor"] in ("lab", "lab H2D", "BYU shop")]
    cab_h = [E.CAB_H["ft0"][i] + E.CAB_H["rest"][i] for i in range(3)]
    own_h = [r["labor_h"][i] - cab_h[i] for i in range(3)]
    md += ["", "## BYU-side work", "",
           f"- The lab crew's hours in all: {r['labor_h'][0]:.0f} / {r['labor_h'][1]:.0f} / {r['labor_h'][2]:.0f} h "
           f"at ${E.LABOR_RATE:.0f}/h, of which:",
           f"  - assembly, commissioning, orders and hand work: {own_h[0]:.0f} / {own_h[1]:.0f} / {own_h[2]:.0f} h"
           + (f" ({lab_note})" if lab_note else ""),
           f"  - the control cabinet build: {cab_h[0]:.0f} / {cab_h[1]:.0f} / {cab_h[2]:.0f} h (controls run, estimate)",
           f"- BYU shop: {r['shop_h'][0]:.1f} / {r['shop_h'][1]:.1f} / {r['shop_h'][2]:.1f} h at ${E.SHOP_RATE:.0f}/h"]
    if own:
        md.append("- Made by BYU's own hands, not bought: " + "; ".join(
            f"{x['id']} {x['item'][:60]} ({x['vendor']}{', ' + x['group'].split(': ', 1)[-1][:50] if x['group'] else ''})"
            for x in own))
    fac = []
    if d.get("circuits") not in (None, "na"):
        fac.append(S.LEVELS["circuits"][d["circuits"]].label)
    if not air and d.get("cooling") not in (None, "na"):
        cm = S.LEVELS["cooling"][d["cooling"]].meta
        fac.append(cm["fac_row"].replace("CB 154 cooling work: ", "")
                   + (" (the loop's own parts, L10w, are a lab order inside the all-in)" if d["cooling"] == "loop"
                      else " (the chiller itself, L10c, is a lab order inside the all-in)"))
    if any("SAF-EXHAUST-RUN" in str(x[0]) for x in full["rows"]):
        fac.append("the building exhaust run (SAF-EXHAUST-RUN)")
    if fac:
        md.append("- BYU Facilities (not the lab crew; in the price as facility work): " + "; ".join(fac))
    if d.get("field_eval") not in (None, "na"):
        md.append(f"- Outside agency: {S.LEVELS['field_eval'][d['field_eval']].label}")
    if full.get("chain_early"):
        md += ["", "## Critical chain (expected durations; the gate's approvals at their expected weeks)", ""]
        md += [f"- {n}: day {x}" for n, x in full.get("chain_mid", [])]
        md += ["", "## Critical chain (early end, working days from Mon Dec 14)", ""]
        md += [f"- {n}: day {x}" for n, x in full["chain_early"]]
        md += ["", "## Critical chain (late end)", ""]
        md += [f"- {n}: day {x}" for n, x in full["chain_late"]]
    md += ["", "## Function sub-scores", ""]
    md += [f"- {k}: {r['sub'][k]:.2f} ({linkify(full['basis'].get(k, ''))})" for k in E.WEIGHTS]
    md += ["", f"Lines with vendor, status and source: [`{r['id']}.csv`]({r['id']}.csv)", ""]
    (folder / f"{r['id']}.md").write_text("\n".join(md))
    return full


def _usd500(x):
    """A price on the plot, to the nearest $500 as the synthesis request asks; the backslash keeps matplotlib from
    reading two dollar signs as mathtext."""
    return f"\\${int(round(float(x) / 500.0)) * 500:,}"


def plot(res, front, kn, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap, Normalize
    ramp = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
    cmap = LinearSegmentedColormap.from_list("seq_blue", ramp)
    ink, ink2, grid = "#191919", "#666666", "#e6e6e6"
    plt.rcParams.update({"font.size": 22, "axes.titlesize": 30, "axes.labelsize": 24, "font.family": "DejaVu Sans"})
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    ax = fig.add_axes([0.07, 0.16, 0.70, 0.70])
    cax = fig.add_axes([0.83, 0.16, 0.02, 0.70])
    safe = [r for r in res if r["safety"]]
    prices = [pobj(r) for r in safe]
    norm = Normalize(vmin=min(30000.0, min(prices)), vmax=max(min(max(prices), 100000.0), TARGET_PRICE + 5000))
    xs = np.array([r["weeks"][1] for r in safe])
    ys = np.array([r["function"] for r in safe])
    ax.scatter(xs, ys, s=10, color="#c9c9c9", alpha=0.35, lw=0, label="dominated designs (safety pass)", zorder=1)
    unsafe = [r for r in res if not r["safety"]]
    fx = np.array([r["weeks"][1] for r in front])
    fy = np.array([r["function"] for r in front])
    fc = np.array([pobj(r) for r in front])
    under = fc <= TARGET_PRICE
    bought = np.array([r["design"]["family"] != "diy" for r in front])
    sel = ~under & ~bought
    ax.scatter(fx[sel], fy[sel], s=170, c=fc[sel], cmap=cmap, norm=norm, edgecolors="white", linewidths=2,
               zorder=3, label="front: assembled at BYU (all over $35,000)")
    if (bought & ~under).any():
        sel = bought & ~under
        ax.scatter(fx[sel], fy[sel], s=200, marker="s", c=fc[sel], cmap=cmap, norm=norm, edgecolors="white",
                   linewidths=2, zorder=3, label="front: bought machine (all over $35,000)")
        names = {"PROXDMP200": "used ProX DMP 200", "PROXDMP320": "used ProX DMP 320", "MLAB200R": "used Mlab 200R",
                 "SLM125HL": "used SLM 125 HL", "MX100": "MX100", "MX120": "MX120", "MX100PRO": "MX100 PRO"}
        groups = {}
        for r in [r for r in front if r["design"]["family"] != "diy"]:
            groups.setdefault((round(r["weeks"][1], 1), round(r["function"], 2)), []).append(r)
        for (gx, gy), rs in groups.items():
            txt = "\n".join(f"{names.get(r['design']['family'].split('-')[1], r['design']['family'])} "
                             f"{_usd500(r['price'][1])}" for r in sorted(rs, key=lambda r: pobj(r)))
            ax.annotate(txt, (gx, gy), xytext=(12, -4 - 9 * (len(rs) - 1)), textcoords="offset points", fontsize=15,
                        color=ink2, va="center")
    if under.any():
        ax.scatter(fx[under], fy[under], s=230, marker="D", c=fc[under], cmap=cmap, norm=norm, edgecolors=ink,
                   linewidths=2, zorder=4, label="Pareto front, $35,000 or less")
    for wk, txt in ((TARGET_WEEKS[0], "3-week goal"), (TARGET_WEEKS[1], "6-week threshold")):
        ax.axvline(wk, color=ink2, lw=2, ls=(0, (6, 4)), zorder=2)
        ax.text(wk + 0.08, 1.005, txt, color=ink2, fontsize=20, va="bottom", ha="left",
                transform=ax.get_xaxis_transform())
    k = kn
    ax.scatter([k["weeks"][1]], [k["function"]], s=900, facecolors="none", edgecolors=ink, linewidths=2.5, zorder=5)
    kd = k["design"]
    klab = (f"knee: {kd.get('laser', kd['family'])}, {kd.get('bed', '')}, crew {kd['crew']}\n"
            f"{_usd500(pobj(k))} all-in, {k['weeks'][1]:.1f} wk, F = {k['function']:.2f}")
    ax.annotate(klab, (k["weeks"][1], k["function"]), xytext=(0.30, 0.24), textcoords="axes fraction", fontsize=19,
                color=ink, arrowprops=dict(arrowstyle="-", color=ink2, lw=1.5))
    t3f = [r for r in front if r["design"].get("bed") in ("t3", "d40_then_t3")]
    if t3f:                                          # the sub-size E8 bar designs: label the fastest one
        w0 = min(r["weeks"][1] for r in t3f)
        fast = sorted((r for r in t3f if r["weeks"][1] <= w0 + 0.05), key=lambda r: pobj(r))
        b, hi = fast[0], max(fast, key=lambda r: r["function"])
        gas = S.LEVELS["t3_gas"].get(b["design"].get("t3_gas", "drawn"))
        lpm = gas.meta.get("lpm", 86.0) if gas is not None else 86.0
        rng = (f"F = {b['function']:.2f} at {_usd500(pobj(b))}" + (
            f" to {hi['function']:.2f} at {_usd500(pobj(hi))}" if hi is not b else ""))
        tlab = f"sub-size E8 bars (T3 bed), argon {lpm:g} L/min\nfastest, {w0:.1f} wk: {rng}"
        ax.annotate(tlab, (b["weeks"][1], b["function"]), xytext=(0.49, 0.965), textcoords="axes fraction",
                    fontsize=19, color=ink, va="top", arrowprops=dict(arrowstyle="-", color=ink2, lw=1.5))
    ax.set_xlabel("Weeks to first print, expected (working weeks from Mon Dec 14, holidays not counted)", color=ink)
    ax.set_ylabel("Function score (0-1)", color=ink)
    ax.set_title("Desktop LPBF: the Pareto front (strict safety gate pass only)", color=ink, loc="left", pad=40)
    ax.grid(True, color=grid, lw=1)
    ax.set_axisbelow(True)
    for s_ in ax.spines.values():
        s_.set_color("#bdbdbd")
    ax.tick_params(colors=ink2)
    xmax = max(16.0, min(float(np.percentile(xs, 99)) + 1, 30.0))
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, 1.0)
    ax.legend(loc="lower right", fontsize=18, frameon=False)
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax,
                      extend="max" if max(prices) > norm.vmax else "neither")
    cb.set_label("All-in price, expected (USD; facility work apart)" if PRICE_APART else "All-in price, expected (USD)",
                 color=ink, labelpad=18)
    cb.ax.axhline(TARGET_PRICE, color=ink, lw=3)
    cb.ax.text(-0.3, TARGET_PRICE, "$35,000 ", va="center", ha="right", fontsize=18, color=ink,
               transform=cb.ax.get_yaxis_transform())
    cb.ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"${v / 1000:.0f}k"))
    cb.ax.tick_params(colors=ink2)
    n_safe, n_unsafe = len(safe), len(unsafe)
    fig.text(0.07, 0.045, f"{len(res):,} designs evaluated; {n_safe:,} pass the safety gate ({n_unsafe:,} fail it and are not "
             f"drawn); {len(front)} on the front. Weeks: the fast track's network with the gate's approvals.",
             fontsize=15, color=ink2)
    fig.text(0.07, 0.018, "Price: the lean FT-1's all-in lines with each design's changes; bought machines: the commercial "
             "run's all-in plus the field evaluation. Sources: pareto.csv.gz, bom/.", fontsize=15, color=ink2)
    fig.savefig(path, dpi=100)
    plt.close(fig)


def _candidates(safe, keys):
    """Designs that could be on the front for some weights: not dominated in (every sub-score, weeks, price)."""
    groups = {}
    for i, r in enumerate(safe):
        groups.setdefault(tuple(round(r["sub"][k], 6) for k in keys), []).append(i)
    cand = []
    for key, idx in groups.items():                       # 2-D front (weeks, price) inside each sub-score group
        idx.sort(key=lambda i: (safe[i]["weeks"][1], pobj(safe[i])))
        best = math.inf
        for i in idx:
            if pobj(safe[i]) < best - 1e-9:
                cand.append(i)
                best = pobj(safe[i])
    A = np.array([[-safe[i]["sub"][k] for k in keys] + [safe[i]["weeks"][1], pobj(safe[i])] for i in cand])
    keep = nondominated(A)
    return [cand[j] for j in np.nonzero(keep)[0]]


def sensitivity(res, front, n=1000, seed=1):
    """Resample the function score's weights (Dirichlet around the defaults) and the smaller bars' place on the coupon
    ladder, recompute each safe design's score, and count how often each default-front design is still non-dominated
    and how often each design is the knee."""
    rng = np.random.default_rng(seed)
    safe = [r for r in res if r["safety"]]
    keys = list(E.WEIGHTS)
    cidx = _candidates(safe, keys)
    sub = [safe[i] for i in cidx]
    base = np.array([E.WEIGHTS[k] for k in keys])
    subs = np.array([[r["sub"][k] for k in keys] for r in sub])
    other = np.array([[r["weeks"][1], pobj(r)] for r in sub])
    ci = keys.index("coupon")
    ids = [r["id"] for r in sub]
    stay = {r["id"]: 0 for r in front}
    knee_count = {}
    for _ in range(n):
        w = rng.dirichlet(base * 20)
        s = subs.copy()
        mb = rng.uniform(0.25, 0.8)          # the smaller bars' value, between cubes and E8 bars
        s[:, ci] = np.where(np.isclose(subs[:, ci], E.COUPON["mini_bars"]), mb, subs[:, ci])
        fs = np.exp((np.log(np.maximum(s, 1e-6)) * w).sum(1))
        m = nondominated(np.column_stack([-fs, other]))
        for i in np.nonzero(m)[0]:
            if ids[i] in stay:
                stay[ids[i]] += 1
        fr = [dict(id=ids[i], function=fs[i], weeks=(0, other[i, 0], 0), price=(0, other[i, 1], 0))
              for i in np.nonzero(m)[0]]
        kk, _ = knee(fr)
        knee_count[kk["id"]] = knee_count.get(kk["id"], 0) + 1
    return ({k: v / n for k, v in stay.items()},
            {k: v / n for k, v in sorted(knee_count.items(), key=lambda x: -x[1])}, len(sub))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all-toggles", action="store_true")
    ap.add_argument("--no-bom", action="store_true")
    ap.add_argument("--with-shop", action="store_true", help="also the BYU-shop routes (not 'BYU only assembles')")
    ap.add_argument("--bom-only", action="store_true", help="rewrite bom/ for the points in front.csv, no sweep")
    a = ap.parse_args()
    if a.bom_only:
        for old in (HERE / "bom").glob("*"):
            old.unlink()
        for row in csv.DictReader(open(HERE / "front.csv")):
            d = {v: row[v] for v in VARS}
            r = E.evaluate(d)
            r["id"] = design_id(d)
            assert r["id"] == row["id"], (r["id"], row["id"])
            bom(r, HERE / "bom")
        print("bom/ rewritten for", len(list((HERE / "bom").glob("*.md"))), "points")
        return
    global ASSEMBLE_ONLY
    if a.with_shop:
        ASSEMBLE_ONLY = False
    res = run(all_toggles=a.all_toggles)
    front = mark_front(res, "safety")
    front_c = mark_front(res, "safety_if_confirmed")
    kn, dist = knee(front)
    write_pareto(res, HERE / "pareto.csv.gz")      # gzip: 215,000+ rows are ~77 MB as plain text
    (HERE / "pareto.csv").unlink(missing_ok=True)
    with open(HERE / "front.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "function_score", "weeks_low", "weeks_expected", "weeks_high", "first_print_expected",
                    "price_low_usd", "price_expected_usd", "price_high_usd", "byu_shop_h_expected", "byu_labor_h_expected",
                    "under_35k_expected", "within_6_weeks_expected", "knee_distance", "bom",
                    "price_ex_facility_low_usd", "price_ex_facility_expected_usd", "price_ex_facility_high_usd",
                    "price_facility_expected_usd", "price_labor_expected_usd", "card_orders_high_usd", "po_vendors",
                    "argon_cylinders", "safety_pass_if_confirmed", "sub_scores"] +
                   [v for v in VARS])
        for r in front:
            w.writerow([r["id"], f"{r['function']:.4f}"] + [f"{x:.2f}" for x in r["weeks"]] + [r["date"][1]] +
                       [f"{x:.0f}" for x in r["price"]] + [f"{r['shop_h'][1]:.1f}", f"{r['labor_h'][1]:.0f}",
                                                           "yes" if pobj(r) <= TARGET_PRICE else "no",
                                                           "yes" if r["weeks"][1] <= TARGET_WEEKS[1] else "no",
                                                           dist.get(r["id"], ""), f"bom/{r['id']}.md"] +
                       [f"{x:.0f}" for x in _ex_fac(r)] +
                       [f"{r.get('price_facility', (0, 0, 0))[1]:.0f}", f"{r.get('price_labor', (0, 0, 0))[1]:.0f}",
                        f"{r.get('card_usd', 0):.0f}", " / ".join(r.get("po_vendors", ())), r.get("cylinders", ""),
                        "yes" if r["safety_if_confirmed"] else "no",
                        " ".join(f"{k}={v:.2f}" for k, v in r["sub"].items())] +
                       [r["design"].get(v, "na") for v in VARS])
    plot(res, front, kn, HERE / "front.png")
    stay, kc, n_cand = sensitivity(res, front)
    with open(HERE / "sensitivity.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "share_of_weight_draws_on_front", "share_as_knee"])
        for r in front:
            w.writerow([r["id"], f"{stay[r['id']]:.3f}", f"{kc.get(r['id'], 0):.3f}"])
    if not a.no_bom:
        for old in (HERE / "bom").glob("*"):      # a front point that dropped off must not leave a stale BOM
            old.unlink()
        for r in front:
            bom(r, HERE / "bom")
    import subprocess
    sib = {}
    for area in ("safety", "controls", "chamber", "process", "outsourced-parts", "bed-recoater", "gas-cfd", "commercial"):
        ref = f"origin/claude/pareto-{area}-20261212"
        sha = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short", ref], capture_output=True, text=True)
        sib[area] = sha.stdout.strip() or "not fetched"
    summ = dict(run_utc=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), siblings_read=sib, n=len(res), n_safe=sum(r["safety"] for r in res), n_front=len(front),
                n_front_if_confirmed=len(front_c), knee=kn["id"], knee_price=kn["price"], knee_weeks=kn["weeks"],
                knee_function=kn["function"], knee_shares=kc, sensitivity_candidates=n_cand, held=HELD,
                weights=E.WEIGHTS, coupon=E.COUPON, labor_rate=E.LABOR_RATE, shop_rate=E.SHOP_RATE,
                front_under_35k=[r["id"] for r in front if pobj(r) <= TARGET_PRICE],
                front_within_6=[r["id"] for r in front if r["weeks"][1] <= TARGET_WEEKS[1]],
                front_if_confirmed=[dict(id=r["id"], f=round(r["function"], 3), w=round(r["weeks"][1], 2),
                                         p=round(pobj(r))) for r in front_c])
    (HERE / "summary.json").write_text(json.dumps(summ, indent=1, default=str))
    print(json.dumps({k: summ[k] for k in ("n", "n_safe", "n_front", "knee", "knee_price", "knee_weeks", "knee_function")},
                     default=str))
    for r in front:
        print(f"  {r['id'][:80]:80s} F={r['function']:.3f} wk={r['weeks'][1]:5.2f} ${r['price'][1]:>9,.0f}")
    import knee as KN
    KN.main()
    import answer as AN
    AN.main()
    return res, front, kn


if __name__ == "__main__":
    main()
