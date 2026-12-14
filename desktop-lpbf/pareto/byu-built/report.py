"""Issue 435's three designs: their BOMs, what pushes each over $35,000, and the front's plot with the $35,000 line.

    python report.py     # after run_byu.py: writes bom/*.csv, bom/*.md, out/report.json, front.png

Each pick is re-evaluated in full (byu.evaluate, purchases only, student-hour schedule). The sensitivities change one
thing at a time and report the expected purchases and weeks; "what pushes it over" lists the changes that cross
$35,000 and how far.
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import byu as B  # noqa: E402

B.install()
S, E = B.S, B.E
sys.path.insert(0, str(B.FRONT))
from run_front import linkify  # noqa: E402

OUT = HERE / "out"
BOM = HERE / "bom"
BUDGET = B.BUDGET
NAMES = {"best": "Best design under $35,000", "cheapest_e8": "Cheapest safe design that prints E8 bars",
         "knee": "Knee under $35,000"}
SHORT = {"laser": {"L1v1": "new YLR-300-AC", "L1v2": "used YLR-300-AC (as-is import)",
                   "L1b": "refurbished YLR-200-SM-EOS", "L1q": "SPI QUBE AC 300"}}


def slug(d):
    keys = ("laser", "cooling", "chamber", "bed", "t3_route", "t3_gas", "d40_gas", "frame", "window", "recoater",
            "piston", "io", "route", "circuits")
    return "byu-" + "-".join(str(d[k]) for k in keys if d.get(k) not in (None, "na"))


def full(d):
    return B.evaluate(d, detail=True, schedule=True)


def money(x):
    return f"${x:,.0f}"


def r500(x):
    return f"${500 * round(x / 500):,.0f}"


# ---- sensitivities ------------------------------------------------------------------------------------------------
def sensitivities(d, o):
    """[(what, expected purchases, expected weeks, note)]: one change at a time from the pick."""
    base_p, base_w = o["purchases"][1], o["weeks"][1]
    out = [("as picked", base_p, base_w, "")]

    def ev(dd, note=""):
        ok, why = S.feasible(dd)
        if not ok:
            return None
        oo = B.evaluate(dd, detail=False, schedule=True)
        return oo["purchases"][1], oo["weeks"][1], ("" if oo["safety"] else "gate FAILS ") + note

    for what, ch in (("tax paid on everything (as the front)", dict(tax="paid")),
                     ("no tax at all (every seller has BYU's certificate)", dict(tax="exempt")),
                     ("owned items that need a check counted as bought (owned=fits)", dict(owned="fits")),
                     ("nothing owned counted (owned=none)", dict(owned="none")),
                     ("the well heated as drawn (H5 back)", dict(well="heated")),
                     ("the T3 bore EDMed outside (F1e)", dict(edm="outside")),
                     ("the Prototyping Lab won't take the CNC batch: made parts outside", dict(route="outside")),
                     ("... and the T3 pieces outside too (cheapest mix)", dict(route="outside", t3_route="mix_cheap")),
                     ("PF's machinists make the pieces ($65/h)", dict(shop="pf")),
                     ("Zaber and Thorlabs stages (as the front)", dict(recoater="zaber", piston="thorlabs")),
                     ("the Pi I/O node as drawn", dict(io="pinode"))):
        dd = dict(d, **ch)
        if all(d.get(k) == v for k, v in ch.items()):
            continue
        if "t3_route" in ch and d.get("t3_route") == "na":
            continue
        if ch.get("well") and d.get("well") == "heated" or ch.get("edm") and d.get("bed") not in ("t3", "d40_then_t3"):
            continue
        r = ev(dd)
        if r:
            out.append((what, *r))
    # schedule-only changes
    fr = o["front"]
    for what, kw in (("three students in place of two", dict(crew=3)),
                     ("two people full time (8 h a working day)", dict(person_h={"finals": (8.0, 8.0, 8.0),
                                                                                 "break": (8.0, 8.0, 8.0),
                                                                                 "semester": (8.0, 8.0, 8.0)}))):
        sc = B.student_schedule(d, fr, **kw)
        out.append((what, base_p, sc["weeks"][1], f"{sc['hours'][1]:.0f} h"))
    return out


def over_budget(d, o):
    """What would push the pick over $35,000: [(what, purchases after it (exp), how)]."""
    p = o["purchases"]
    rows = {r[0]: r for r in o["rows"]}
    apart = {r[0]: r for r in o["apart"]}
    out = [("prices at the high end of every range", p[2], "each line's high price, as quoted or estimated")]
    oc = next((r for k, r in rows.items() if k.startswith("Owned items bought")), None)
    if oc and oc[3] > 0:
        out.append((f"an owned item fails its check ({oc[4]})", p[1] + oc[3],
                    "the high price of each, from inventory.csv's checks"))
    cont = next((r for k, r in apart.items() if k.startswith("Contingency")), None)
    out.append(("a 10 % contingency held inside the $35,000", p[1] * 1.10, "the front keeps 10 % apart, on everything"))
    fe = next((r for k, r in apart.items() if "Field evaluation" in k), None)
    if fe:
        out.append(("the field evaluation paid from the $35,000", p[1] + fe[2],
                    f"${fe[1]:,.0f} / ${fe[2]:,.0f} / ${fe[3]:,.0f} (SAF-FIELD-EVAL, required by gate POW-11)"))
    fac = o["price_facility"]
    out.append(("all of CB 154's facility work paid from the $35,000", p[1] + fac[1],
                f"circuits, exhaust run, field evaluation, cooling tie-in: ${fac[0]:,.0f} / ${fac[1]:,.0f} / "
                f"${fac[2]:,.0f}"))
    las = E.lv(d, "laser").meta
    risk = next((r for k, r in apart.items() if k.startswith("Used-laser risk")), None)
    if risk and las.get("risk_p", 0) > 0:
        what = risk[0].split(":", 1)[1].strip() if ":" in risk[0] else risk[0]
        out.append((f"the used laser fails on arrival (p = {las['risk_p']:.2f})", p[1] + risk[3],
                    f"the front's risk row, the loss in full (${risk[3]:,.0f}): {what}"))
    _ = cont
    return out


# ---- the chance of coming in under $35,000 ------------------------------------------------------------------------
def _split_uniform(lo, ex, hi, u):
    """Inverse CDF of the split uniform on [lo, hi] whose mean is `ex`: uniform on [lo, ex] with probability
    q = (hi - ex) / (hi - lo), else uniform on [ex, hi]. Keeps every draw inside the row's range and puts the mean on
    the row's expected value (some rows' expected values aren't their midpoints)."""
    ex = np.clip(ex, lo, hi)
    span = np.where(hi > lo, hi - lo, 1.0)
    q = np.where(hi > lo, (hi - ex) / span, 1.0)
    qs = np.where(q > 0, q, 1.0)
    left = lo + (ex - lo) * u / qs
    right = ex + (hi - ex) * (u - q) / np.where(q < 1, 1 - q, 1.0)
    return np.where(u < q, left, right)


def mc(o, n=40000, seed=435):
    """Monte Carlo of the purchases: each bought line (its freight included) and each other purchase row drawn
    between its low and high, with its mean on its expected value (a split uniform); the owned items' checks taken as
    passing (their failure is listed apart). Two cases: every item independent, and half of each item's draw shared
    by all (prices that move together: a busy season, freight, one person's estimates). Returns P(purchases <=
    $35,000) and the 10/50/90 % points."""
    rng = np.random.default_rng(seed)
    L = [x for x in o["lines"] if x["hi"] > 0 or x["lo"] > 0]
    lo = [x["lo"] for x in L]
    hi = [x["hi"] for x in L]
    ex = [x.get("exp", (x["lo"] + x["hi"]) / 2) for x in L]
    for r in o["rows"]:
        if r[0].startswith(("Bought parts", "Freight inside", "Owned items bought")):
            continue
        lo.append(r[1])
        ex.append(r[2])
        hi.append(r[3])
    lo, ex, hi = np.array(lo), np.array(ex), np.array(hi)
    # the $1,000 test can leave a tax row's expected value outside its low-high (an order taxed at the low end but not
    # at the expected one): widen the range to hold it, so the mean stays on the expected value
    lo, hi = np.minimum(lo, ex), np.maximum(hi, ex)
    out = {}
    for name, w in (("independent", 0.0), ("half shared", 0.5)):
        x_own = _split_uniform(lo, ex, hi, rng.random((n, len(lo))))
        x_all = _split_uniform(lo, ex, hi, np.repeat(rng.random((n, 1)), len(lo), axis=1))
        tot = ((1 - w) * x_own + w * x_all).sum(1)
        q = np.percentile(tot, [10, 50, 90])
        out[name] = dict(p_under=float((tot <= BUDGET).mean()), p10=float(q[0]), p50=float(q[1]), p90=float(q[2]),
                         mean=float(tot.mean()))
    return out


# ---- where the savings come from ------------------------------------------------------------------------------------
STEPS = [("the front's knee, priced as purchases only (tax paid, nothing owned, everything bought or outsourced)", {}),
         ("owned equipment at $0 (inventory.csv, with its checks)", dict(owned="checked")),
         ("BYU's sales-tax exemption on orders of $1,000 or more and on purchase orders", dict(tax="byu")),
         ("recoater stage built at BYU (belt on an MGN12 rail)", dict(recoater="byu_belt")),
         ("piston stage built at BYU (ball screw)", dict(piston="byu_screw")),
         ("made parts at BYU by students and the Prototyping Lab", dict(route="byu_shop")),
         ("the T3 pieces at BYU too", dict(t3_route="byu_shop")),
         ("lean listed controls (the controls run's cheaper picks)", dict(cab="lean")),
         ("generic heater cartridges", dict(heater="generic")),
         ("Arduino Opta as the I/O node", dict(io="opta")),
         ("one heater zone (the well left unheated)", dict(well="cold")),
         ("the T3 bore on PF's wire EDM", dict(edm="pf")),
         ("the refurbished YLR-200-SM-EOS with a chiller in place of the used YLR-400 and its loop "
          "(the YLR-400 listing has ended)", dict(laser="L1b", cooling="chiller")),
         ("the unbraced gantry (g3)", dict(frame="g3"))]


def waterfall():
    d = dict(B.KNEE)
    out = []
    for what, ch in STEPS:
        d = dict(d, **ch)
        ok, why = S.feasible(d)
        assert ok, (what, why)
        o = B.evaluate(d, detail=False, schedule=True)
        out.append(dict(step=what, change=ch, purchases=o["purchases"], function=o["function"], weeks=o["weeks"],
                        hours=o["hours"], safety=o["safety"]))
    return out


# ---- BOM pages ----------------------------------------------------------------------------------------------------
def bom(name, d, o, sens, over):
    BOM.mkdir(exist_ok=True)
    sl = slug(d)
    rows = []
    for x in o["lines"]:
        b = x.get("bought")
        rows.append(dict(id=x["id"], item=str(x.get("item", ""))[:140], vendor=x.get("vendor", ""),
                         qty=x.get("qty", 1), low_usd=round(x["lo"], 2), high_usd=round(x["hi"], 2),
                         stage=x.get("stage", ""), status=x.get("status", ""), group=x.get("group", ""),
                         owned=x.get("owned", ""), bought_if_not_owned=(f"{b[0]:.2f}-{b[1]:.2f}" if b else ""),
                         source=str(x.get("source", ""))[:220]))
    for p in B.student_pieces(d):
        cold = d.get("well") == "cold" and p["id"] == "MK-25"
        rows.append(dict(id=p["id"], item=p["name"][:140], vendor=("BYU (students, from bar stock)" if cold else
                                                                     p["decision"]),
                         qty=p["qty"], low_usd=(float(p["outside_usd"]) if p["decision"] in B.OUT_DECISIONS and
                                                p["outside_usd"] else 0.0),
                         high_usd=(float(p["outside_usd"]) if p["decision"] in B.OUT_DECISIONS and p["outside_usd"]
                                   else 0.0),
                         stage=p["state"], status="made", group="made piece: " + p["used_by"], owned="",
                         bought_if_not_owned="", source=f"make_buy.csv: {p['why'][:180]}"))
    with open(BOM / f"{sl}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    p, fac, h, wk, dt = o["purchases"], o["price_facility"], o["hours"], o["weeks"], o["date"]
    md = [f"# {NAMES[name]}: `{sl}`", "",
          f"- **Purchases {money(p[0])} / {money(p[1])} / {money(p[2])}** (low / expected / high), with CB 154's "
          f"facility work apart: {money(fac[0])} / {money(fac[1])} / {money(fac[2])}.",
          f"- Chance the purchases come in at or under $35,000: {o['mc']['independent']['p_under']:.0%} with every "
          f"price independent, {o['mc']['half shared']['p_under']:.0%} with half of each price's draw shared "
          f"(Monte Carlo, each price drawn over its range with its mean on the expected price; median "
          f"{money(o['mc']['independent']['p50'])}).",
          f"- Function score {o['function']:.3f}; prints E8 bars: "
          f"{'yes' if d['bed'] in ('t3', 'd40_then_t3') else 'no (Ø40 coupons only)'}.",
          f"- **Student hours {h[0]:.0f} / {h[1]:.0f} / {h[2]:.0f}; weeks to first print {wk[0]:.1f} / {wk[1]:.1f} / "
          f"{wk[2]:.1f}** (first print {dt[0]} / {dt[1]} / {dt[2]}, at {o['milestone']}).",
          f"- Safety gate: {'pass' if o['safety'] else 'FAIL'} (strict), "
          f"{'pass' if o['safety_if_confirmed'] else 'FAIL'} (optimistic)" +
          (f"; conditions: {'; '.join(o['safety_conditions'])}" if o["safety_conditions"] else "") + ".",
          "- Hours by kind (expected): " + ", ".join(f"{k} {v:.0f} h" for k, v in sorted(
              o["hours_split"].items(), key=lambda kv: -kv[1])) + ".", ""]
    if o["owned_checks"]:
        md += ["Owned items counted at $0 that need a check first (inventory.csv):", ""]
        md += [f"- {c.rstrip('.')}." for c in o["owned_checks"]]
        md.append("")
    md += ["## The levels", ""]
    for v in S.ORDER:
        if d.get(v) in (None, "na"):
            continue
        lv_ = S.LEVELS[v].get(d[v])
        if lv_ is None:
            continue
        md.append(f"- **{v}**: {lv_.label} ({lv_.status}; {linkify(str(lv_.source)[:300])})")
    md += ["", "## Purchases", "", "| Row | Low | Expected | High | Basis |", "|---|---:|---:|---:|---|"]
    for r in o["rows"]:
        md.append(f"| {r[0]} | {money(r[1])} | {money(r[2])} | {money(r[3])} | {linkify(str(r[4]))[:300]} |")
    md.append(f"| **Total** | **{money(p[0])}** | **{money(p[1])}** | **{money(p[2])}** | |")
    md += ["", "## Kept apart (not purchases)", "", "| Row | Low | Expected | High | Basis |", "|---|---:|---:|---:|---|"]
    for r in o["apart"]:
        md.append(f"| {r[0]} | {money(r[1])} | {money(r[2])} | {money(r[3])} | {linkify(str(r[4]))[:300]} |")
    md += ["", "Labor rows are the front's dollars at $30/h, shown for comparison only. This study counts labor in "
           "hours (above) and weeks.", "", "## One change at a time", "",
           "| Change | Purchases (expected) | Weeks (expected) | Note |", "|---|---:|---:|---|"]
    for w, pp, ww, note in sens:
        md.append(f"| {w} | {money(pp)} | {ww:.1f} | {note} |")
    md += ["", "## What would push it over $35,000", "", "| If | Purchases (expected) | Basis |", "|---|---:|---|"]
    for w, pp, how in over:
        md.append(f"| {w} | {money(pp)}{' (over)' if pp > BUDGET else ''} | {how} |")
    md += ["", "## Lines", "", f"Every bought line and made piece: [`{sl}.csv`]({sl}.csv).", ""]
    by_v = {}
    for x in o["lines"]:
        by_v.setdefault(x.get("vendor", ""), []).append(x)
    md += ["| Vendor | Lines | Low | High |", "|---|---|---:|---:|"]
    for v, xs in sorted(by_v.items(), key=lambda kv: -sum(x["hi"] for x in kv[1])):
        md.append(f"| {v} | {', '.join(x['id'] for x in xs)} | {money(sum(x['lo'] for x in xs))} | "
                  f"{money(sum(x['hi'] for x in xs))} |")
    (BOM / f"{sl}.md").write_text("\n".join(md) + "\n")
    return sl


# ---- the plot -----------------------------------------------------------------------------------------------------
def plot(picks, res):
    import gzip
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    TEXT, TEXT2, GRID, BLUE, ORANGE, GREY = "#191919", "#666666", "#e6e6e6", "#257de0", "#f47230", "#c8c8c8"
    with gzip.open(OUT / "phase1.csv.gz", "rt") as f:
        p1 = [r for r in csv.DictReader(f) if r["safety"] == "True"]
    p2 = json.load(open(OUT / "phase2_safe.json"))
    fig, axs = plt.subplots(1, 2, figsize=(13.0, 6.0), dpi=150, sharex=True)
    x1 = np.array([float(r["purchases_exp"]) for r in p1]) / 1000
    y1 = np.array([float(r["function"]) for r in p1])
    ax = axs[0]
    ax.scatter(x1, y1, s=6, c=GREY, lw=0, label="phase 1: every safe design, cheapest BYU levels (function only)",
               zorder=1)
    for e8, col, lab in ((True, BLUE, "phase 2, prints E8 bars"), (False, ORANGE, "phase 2, Ø40 coupons only")):
        q = [r for r in p2 if (r["design"]["bed"] in ("t3", "d40_then_t3")) == e8]
        ax.scatter([r["purchases"][1] / 1000 for r in q], [r["function"] for r in q], s=16, c=col, lw=0.6,
                   edgecolors="white", label=lab, zorder=2)
        axs[1].scatter([r["purchases"][1] / 1000 for r in q], [r["weeks"][1] for r in q], s=16, c=col, lw=0.6,
                       edgecolors="white", zorder=2)
    for a in axs:
        a.axvline(BUDGET / 1000, color=TEXT, lw=1.2, ls=(0, (4, 3)), zorder=3)
        a.grid(True, color=GRID, lw=0.8)
        a.set_axisbelow(True)
        for sp in ("top", "right"):
            a.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            a.spines[sp].set_color(TEXT2)
        a.tick_params(colors=TEXT2, labelsize=9)
        a.set_xlabel("Expected purchases ($ thousands; labor in hours, facility work apart)", color=TEXT, fontsize=10)
        a.text(BUDGET / 1000 + 0.2, 1.0, "$35,000", transform=a.get_xaxis_transform(), color=TEXT, fontsize=9,
               va="top")
    axs[0].set_ylabel("Function score (the front's)", color=TEXT, fontsize=10)
    axs[1].set_ylabel("Weeks to first print, two students (expected)", color=TEXT, fontsize=10)
    marks = {"best": "B", "cheapest_e8": "C", "knee": "K"}
    off = {"best": ((-1.6, 0.035), (0.5, 0.9)), "cheapest_e8": ((0.9, 0.04), (0.6, 0.6)),
           "knee": ((-1.6, -0.045), (-1.6, -0.9))}
    box = dict(boxstyle="round,pad=0.2", fc="white", ec=TEXT2, lw=0.6)
    for k, r in picks.items():
        if not r:
            continue
        x, y, w = r["purchases"][1] / 1000, r["function"], r["weeks"][1]
        for i, (a, yy) in enumerate(((axs[0], y), (axs[1], w))):
            a.scatter([x], [yy], s=110, facecolors="none", edgecolors=TEXT, lw=1.8, zorder=4)
            dx, dy = off[k][i]
            a.annotate(marks[k], (x, yy), (x + dx, yy + dy), fontsize=9.5, color=TEXT, fontweight="bold",
                       bbox=box, zorder=5, ha="center", va="center",
                       arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.8, shrinkA=0, shrinkB=5))
    axs[0].set_title("Function against purchases", color=TEXT, fontsize=11, loc="left")
    axs[1].set_title("Weeks to first print against purchases", color=TEXT, fontsize=11, loc="left")
    axs[0].set_xlim(30, 60)
    h, lab = axs[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=3, fontsize=9, frameon=False, labelcolor=TEXT, markerscale=1.8,
               bbox_to_anchor=(0.5, 0.045))
    fig.text(0.5, 0.012, "Rings: B the best design under \\$35,000, C the cheapest safe design that prints E8 bars, "
             "K the knee under \\$35,000. Every design shown passes the safety gate.", ha="center", color=TEXT2,
             fontsize=9)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(HERE / "front.png", facecolor="white")
    plt.close(fig)


def main():
    picks = json.load(open(OUT / "picks.json"))
    res = {}
    for k, p in picks.items():
        d = p["design"]
        o = full(d)
        o["mc"] = mc(o)
        sens = sensitivities(d, o)
        over = over_budget(d, o)
        sl = bom(k, d, o, sens, over)
        res[k] = dict(slug=sl, design=d, function=o["function"], safety=o["safety"],
                      safety_if_confirmed=o["safety_if_confirmed"], purchases=o["purchases"],
                      facility=o["price_facility"], hours=o["hours"], split=o["hours_split"], weeks=o["weeks"],
                      date=o["date"], milestone=o["milestone"], owned_checks=o["owned_checks"],
                      rows=[list(r) for r in o["rows"]], sens=sens, over=over, mc=o["mc"],
                      chain=o["sched"]["chain"] if o.get("sched") else None)
        print(k, sl, [round(x) for x in o["purchases"]], round(o["function"], 3), [round(w, 1) for w in o["weeks"]],
              [round(x) for x in o["hours"]], {c: round(v["p_under"], 2) for c, v in o["mc"].items()}, flush=True)
    res["_waterfall"] = waterfall()
    for w in res["_waterfall"]:
        print(f"{w['purchases'][1]:9.0f} {w['function']:.3f} {w['weeks'][1]:5.1f} {w['hours'][1]:5.0f} "
              f"{w['safety']} {w['step'][:70]}", flush=True)
    json.dump(res, open(OUT / "report.json", "w"), indent=1, default=str)
    plot(picks, {k: v for k, v in res.items() if not k.startswith("_")})


if __name__ == "__main__":
    main()
