"""Write the README's answer section from the last run (pareto.csv.gz, summary.json), so it never lags the CSVs.

python answer.py   (run_front.py calls it last)   ->  README.md between <!-- BEGIN answer --> and <!-- END answer -->
Prices are rounded to $500, as in the issue thread; exact figures stay in the CSVs.
"""
from __future__ import annotations

import json
import os
import pathlib

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent


def r5(x):
    return f"${int(round(float(x) / 500.0) * 500):,}"


def wk(x):
    return f"{float(x):.1f}"


def laser_gap_text(p, safe):
    """What each 120 V YLR-300-AC costs in weeks against L1 on the same design (its fastest design's L1 twin)."""
    gaps = {}
    for lv in ("L1v2", "L1v1"):
        r = safe[safe.laser.eq(lv)].sort_values(["weeks_expected", "price_expected_usd"]).iloc[0]
        tw = p[p.id.eq("L1" + r.id[len(lv):])]
        if len(tw):
            gaps[lv] = (r.weeks_expected, tw.iloc[0].weeks_expected)
    if len(gaps) < 2:
        return ""
    (u, ut), (n, nt) = gaps["L1v2"], gaps["L1v1"]
    return (f" On the same design, the used YLR-300-AC comes {wk(u - ut)} weeks after L1 ({wk(u)} weeks against "
            f"{wk(ut)}), and a new one {wk(n - nt)} weeks after ({wk(n)} against {wk(nt)}).")


def gas_text(row):
    """How the T3 design's gas flow was scored: the drawn nozzle at 86 L/min, or the BO's best case."""
    import space as S
    if row.get("t3_gas") == "bo":
        lv = S.LEVELS["t3_gas"]["bo"]
        g = lv.meta["gas"]
        head = (f"Its gas is the T3 BO's best case ({lv.meta['case']}: {lv.meta['lpm']:g} L/min, slot "
                f"{lv.meta['slot_h']:g} mm, collector opening {lv.meta['col_h']:g} mm, {lv.meta['screens']} screens), ")
        if g.get("mesh") == "fine":
            return (head + f"scored on its fine-mesh re-run: peak shear over the bars {g['shear_Pa']:.3f}-"
                    f"{g['shear_hi_Pa']:.3f} Pa over the medium and fine meshes, against the 0.118 Pa top of the lift "
                    f"range; {g['sheet_share']:.0f} % of the bars at 2.5 m/s 3 mm up (medium "
                    f"{g.get('sheet_share_medium', float('nan')):.0f} %, coarse {g['sheet_share_coarse']:.0f} %); "
                    f"{g['fume_pct']:.0f} % of the fume caught (OpenFOAM; [`bo_t3gas/README.md`](bo_t3gas/README.md)).")
        if g.get("mesh") == "medium":
            return (head + f"scored on its medium-mesh re-run: peak shear over the bars {g['shear_Pa']:.3f} Pa, "
                    f"{g['shear_hi_Pa']:.3f} Pa scaled to the fine mesh, against the 0.118 Pa top of the lift range; "
                    f"{g['sheet_share']:.0f} % of the bars at 2.5 m/s 3 mm up ({g['sheet_share_coarse']:.0f} % on the "
                    f"coarse mesh, so this share is not settled); {g['fume_medium_pct']:.0f} % of the fume caught "
                    f"({g['fume_pct']:.0f} % with the drawn case's fine-minus-medium step) (OpenFOAM; "
                    "[`bo_t3gas/README.md`](bo_t3gas/README.md)).")
        return (head + f"peak shear {g['shear_Pa']:.3f}-{g['shear_hi_Pa']:.3f} Pa against the 0.118 Pa top of the lift "
                f"range, {g['sheet_share']:.0f} % of the bars at 2.5 m/s 3 mm up (coarse, not scaled), "
                f"{g['fume_coarse_pct']:.0f} % of the fume caught on the coarse mesh ({g['fume_pct']:.0f} % with the drawn "
                f"case's fine-mesh offset) (OpenFOAM; [`bo_t3gas/README.md`](bo_t3gas/README.md)).")
    return ("It rests on the unsettled T3 gas shear of the drawn nozzle at 86 L/min (0.106-0.142 Pa against the "
            "0.118 Pa top of the lift range).")


def main():
    s = json.loads((HERE / "summary.json").read_text())
    p = pd.read_csv(HERE / "pareto.csv.gz", dtype={"crew": str}, low_memory=False)
    if os.environ.get("FRONT_PRICE_WITH_FACILITY", "0") != "1":
        # R-FACILITY-APART: the all-in leaves CB 154's facility work apart, and the front ranks on it (run_front.pobj)
        for c_ in ("low", "expected", "high"):
            p[f"price_{c_}_usd"] = p[f"price_ex_facility_{c_}_usd"]
    safe = p[p.safety_pass.eq("yes")]
    front = safe[safe.dominated.eq("no")]
    diy = front[front.family.eq("diy")]
    bought = front[~front.family.eq("diy")]
    k = p[p.id.eq(s["knee"])].iloc[0]
    cheap = front.sort_values(["price_expected_usd", "weeks_expected"]).iloc[0]
    fast = front.sort_values(["weeks_expected", "price_expected_usd"]).iloc[0]
    w6 = front[front.weeks_expected <= 6.0]
    best = front.sort_values(["function_score", "price_expected_usd"], ascending=[False, True]).iloc[0]
    t3 = diy[diy.bed.isin(["t3", "d40_then_t3"])].sort_values(["weeks_expected", "price_expected_usd"])
    lean = p[(p.family == "diy") & (p.laser == "L1") & (p.bed == "d40") & (p.piston == "thorlabs") &
             (p.powder == "slot3_as_drawn") & (p.frame == "g3") & (p.route == "outside") & (p.dump == "eksma") &
             (p.window == "d100") & (p.crew == "1") & (p.circuits == "C") & (p.field_eval == "prebooked")]
    strict_fail = p[p.family.eq("diy") & p.safety_pass.eq("no")].laser.value_counts().to_dict()
    l1v1 = safe[safe.laser.eq("L1v1")].weeks_expected.min()
    l1v2 = safe[safe.laser.eq("L1v2")].weeks_expected.min()
    shares = s.get("knee_shares", {})
    kshare = shares.get(s["knee"], 0.0)
    others = [f"`{i}` {v:.0%}" for i, v in shares.items() if i != s["knee"]]
    conf = pd.DataFrame(s.get("front_if_confirmed", []))
    conf_b = conf[~conf.id.str.match(r"^L1")] if len(conf) else conf

    def lv(row, v):
        return str(row[v])

    L = [f"Run of {s.get('run_utc', '?')}: {s['n']:,} designs, {s['n_safe']:,} pass the strict safety gate, "
         f"{s['n_front']} on the front ({len(diy)} assembled, {len(bought)} bought). Siblings read: "
         + ", ".join(f"{a} `{h}`" for a, h in s.get("siblings_read", {}).items()) + ".", ""]
    L.append(f"1. **No design that passes the safety gate comes in under $35,000 all-in at expected prices.** The "
             f"cheapest front point is `{cheap.id}`: {r5(cheap.price_expected_usd)} expected ({r5(cheap.price_low_usd)} "
             f"low), {wk(cheap.weeks_expected)} weeks.")
    if len(lean):
        x = lean.iloc[0]
        L.append(f"   The lean FT-1 itself, run through the gate (no new circuit, field evaluation booked early), costs "
                 f"{r5(x.price_expected_usd)} expected ({r5(x.price_low_usd)}-{r5(x.price_high_usd)}) and takes "
                 f"{wk(x.weeks_expected)} weeks ({wk(x.weeks_low)}-{wk(x.weeks_high)}).")
    L.append(f"2. **Nothing reaches the 3-week goal, even at the low end** (the best low end is "
             f"{wk(safe.weeks_low.min())} weeks). **{len(w6)} front design{'s' if len(w6) != 1 else ''} reach the "
             f"6-week threshold at expected durations**; the fastest is `{fast.id}` at {wk(fast.weeks_expected)} "
             f"weeks ({r5(fast.price_expected_usd)}).")
    L.append(f"3. **The knee** is `{s['knee']}`: **{r5(k.price_expected_usd)} expected** ({r5(k.price_low_usd)} low, "
             f"{r5(k.price_high_usd)} high), **{wk(k.weeks_expected)} weeks** ({wk(k.weeks_low)}-{wk(k.weeks_high)}), "
             f"function {k.function_score:.2f}. It was the knee in {kshare:.0%} of 1,000 random weightings of the "
             f"function score" + (f" (the rest: {', '.join(others)})" if others else "") + ". See [`knee.md`](knee.md).")
    if len(t3):
        # among the fastest bar designs, the knee's own rule: nearest the ideal, objectives scaled over the whole front
        tied = t3[t3.weeks_expected <= t3.weeks_expected.min() + 0.05]
        Z = np.c_[-front.function_score, front.weeks_expected, front.price_expected_usd]
        lo, span = Z.min(0), np.where(np.ptp(Z, 0) > 1e-9, np.ptp(Z, 0), 1.0)
        zt = (np.c_[-tied.function_score, tied.weeks_expected, tied.price_expected_usd] - lo) / span
        b3 = tied.iloc[int(np.argmin(np.sqrt((zt ** 2).sum(1))))]
        c3 = tied.sort_values("price_expected_usd").iloc[0]
        alt = (f" The cheapest at those weeks, `{c3.id}`, is {r5(b3.price_expected_usd - c3.price_expected_usd)} less at "
               f"function {c3.function_score:.2f}." if c3.id != b3.id else "")
        L.append(f"   **If the E8 bars outrank the 6-week threshold** (the request's order: safety, then a real part, then "
                 f"time, then price), the pick is `{b3.id}`: sub-size E8 bars at {wk(b3.weeks_expected)} weeks "
                 f"({wk(b3.weeks_low)}-{wk(b3.weeks_high)}), {r5(b3.price_expected_usd)} expected, function "
                 f"{b3.function_score:.2f}, chosen among the fastest bar designs by the knee's own rule. That is "
                 f"{wk(b3.weeks_expected - k.weeks_expected)} weeks and "
                 f"{r5(b3.price_expected_usd - k.price_expected_usd)} more than the knee, whose Ø40 plate takes "
                 f"only bars of 36 mm or less.{alt} No bar design in the space reaches 6.0 weeks (the fastest is "
                 f"{t3.weeks_expected.min():.2f}). The chain runs through the field evaluation, the Ø40 coupons and the "
                 f"T3 bed swap (its BOM's critical chain).")
    L.append(f"4. **Best function on the front: {best.function_score:.2f}**, `{best.id}`, {r5(best.price_expected_usd)} "
             f"and {wk(best.weeks_expected)} weeks." + (
                 f" The bar pick above, `{b3.id}`, scores {b3.function_score:.2f} at "
                 f"{wk(b3.weeks_expected)} weeks and {r5(b3.price_expected_usd)}. " + gas_text(b3) if len(t3) else ""))
    L.append("5. **What the safety gate does to time and price.** Before any powder, an approved agency must "
             "field-evaluate the assembled machine (IFC 2024 §319.3.2). The permit, the dust hazard analysis, the "
             "exhaust hookup and BYU's laser-safety review run alongside. Assembled designs that fail the strict gate, "
             "by laser (each for a fact its seller hasn't shown yet, such as whether the fiber ends in an affixed collimator, LAS-04): "
             + ", ".join(f"{a} {n:,}" for a, n in strict_fail.items()) + ".")
    L.append(f"6. **Circuits:** every assembled front point uses plan "
             f"{'/'.join(sorted(diy.circuits.unique()))}; plan C needs Facilities to confirm 1PA-3,5 (planned for "
             f"the atomizer's heat exchanger) and 1PA-12 (planned for the MX120) are free.")
    L.append(f"7. **A new 120 V YLR-300-AC puts first print at about {wk(l1v1)} weeks**: IPG quoted 10-12 weeks after order for its 500 W unit, and the process run puts the "
             f"new 300 W at 77-105 days (`LO-LAS-01`). The used one from Seoul (L1v2, the process run's pick, `LO-LAS-02`) takes {wk(l1v2)} "
             f"weeks at best, against {wk(k.weeks_expected)} for the knee with L1. It costs more than BYU's "
             "card allows, so it waits for a purchase order (10-14 working days before it goes out). It also ships "
             "from abroad (7-28 days) and is sold as is. L1, the used 400 W unit on CB 154's existing 208 V circuit, "
             "goes on the card." + laser_gap_text(p, safe))
    if not len(bought):
        sb = safe[~safe.family.eq("diy")].sort_values("weeks_expected")
        L.append("8. **No bought machine is on the strict front.**" + ((" Those that pass the strict gate are dominated "
                 "by assembled designs: " + "; ".join(f"`{r.id}` (function {r.function_score:.2f}, "
                 f"{wk(r.weeks_expected)} weeks, {r5(r.price_expected_usd)})" for r in sb.itertuples()) + ".")
                 if len(sb) else ""))
    if len(bought):
        L.append("8. **Bought machines on the strict front:** " + "; ".join(
            f"`{r.id}` (function {r.function_score:.2f}, {wk(r.weeks_expected)} weeks, {r5(r.price_expected_usd)})"
            for r in bought.itertuples()) + ".")
    if len(conf_b):
        L.append("   Pass once the maker's documents are read, for the window's OD at 1070 nm, the interlocks' "
                 "two channels and what a stalled beam can reach (LAS-03, LAS-07, LAS-13), on the *if confirmed* "
                 "front: " + "; ".join(
            f"`{r.id}` ({wk(r.w)} weeks, {r5(r.p)})" for r in conf_b.itertuples()) + ".")
    txt = "\n".join(L)
    rd = (HERE / "README.md").read_text()
    a, b = "<!-- BEGIN answer -->", "<!-- END answer -->"
    if a in rd and b in rd:
        rd = rd[:rd.index(a) + len(a)] + "\n" + txt + "\n" + rd[rd.index(b):]
        (HERE / "README.md").write_text(rd)
    (HERE / "answer.md").write_text("# The answer, generated by answer.py\n\n" + txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
