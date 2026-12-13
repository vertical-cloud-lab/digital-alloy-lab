"""The knee and what would change it: every one-variable swap around the knee, read from pareto.csv.gz.

python knee.py  ->  knee_neighbors.csv, knee.md
Run after run_front.py (it reads pareto.csv.gz and summary.json).
"""
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
VARS = ["laser", "cooling", "chamber", "bed", "t3_route", "t3_gas", "d40_gas", "piston", "powder", "frame", "route",
        "dump", "window", "circuits", "field_eval", "site", "handling", "cylinder", "pump", "controls", "monitoring",
        "crew"]


def r500(x):
    return int(round(x / 500.0) * 500)


def _fmt(r):
    pr = r500(r.d_price_expected_usd)
    return (f"{r.d_weeks_expected:+.1f} weeks, {'+' if pr >= 0 else '-'}${abs(pr):,}, function "
            f"{r.d_function:+.2f}" + ("" if r.safety_pass == "yes" else ", and it fails the strict gate until its "
                                      "seller's facts are confirmed"))


def what_would_change(p, nb, k):
    """Plain bullets from the one-variable swaps: the facts and choices that would move the knee, and by how much."""
    def row(v, to):
        m = nb[(nb.variable == v) & (nb.swap_to.astype(str) == to)]
        return m.iloc[0] if len(m) else None
    L = ["## What would change it", ""]
    front = p[(p.safety_pass == "yes") & (p.dominated == "no")]
    bars = front[front.bed.isin(["t3", "d40_then_t3"]) & (front.family == "diy")]
    if len(bars):
        tied = bars[bars.weeks_expected <= bars.weeks_expected.min() + 0.05]
        Z = np.c_[-front.function_score, front.weeks_expected, front.price_expected_usd]
        lo, span = Z.min(0), np.where(np.ptp(Z, 0) > 1e-9, np.ptp(Z, 0), 1.0)
        zt = (np.c_[-tied.function_score, tied.weeks_expected, tied.price_expected_usd] - lo) / span
        b = tied.iloc[int(np.argmin(np.sqrt((zt ** 2).sum(1))))]
        first = "the T3 bed from the start" if b.bed == "t3" else "Ø40 coupons first, then the T3 bed"
        if b.id == k.id:
            L.append(f"- **A preference: the earliest sub-size E8 bars.** The knee already has them ({first}, "
                     f"{b.weeks_expected:.1f} weeks expected).")
        else:
            dp = b.price_expected_usd - k.price_expected_usd
            L.append(f"- **A preference: the earliest sub-size E8 bars** ({b.weeks_expected:.1f} weeks expected"
                     + ("" if b.weeks_expected <= 6.0 else ", still past the 6-week threshold") + f"; {first}). "
                     f"The pick becomes `{b.id}`: {b.weeks_expected - k.weeks_expected:+.1f} weeks, "
                     f"{'+' if dp >= 0 else '-'}${r500(abs(dp)):,}, function "
                     f"{b.function_score - k.function_score:+.2f}.")
    las = nb[(nb.variable == "laser")].sort_values(["d_weeks_expected", "d_price_expected_usd"])
    safe_las = las[las.safety_pass == "yes"]
    if len(las):
        L.append(f"- **If L1 is gone or not as described** (a used unit with a 30-day guarantee): the next lasers are "
                 + "; ".join(f"{r.swap_to} ({_fmt(r)})" for r in las.head(3).itertuples())
                 + (f". The fastest that passes the strict gate as it stands is {safe_las.iloc[0].swap_to} "
                    f"({_fmt(safe_las.iloc[0])})." if len(safe_las) and safe_las.iloc[0].swap_to != las.iloc[0].swap_to
                    else "."))
    for v, to, text in (("circuits", "D", "If Facilities can't free 1PA-3,5 and 1PA-12 (plan D: two new circuits)"),
                        ("field_eval", "after", "If the field evaluation can't be booked before assembly"),
                        ("crew", "1", "If only one person can build it"),
                        ("dump", "eksma", "With the cheaper EKSMA beam dump in place of the Ophir"),
                        ("powder", "slot3_as_drawn", "If the Ø40 hopper had kept its 3.0 mm slot (before #413)"),
                        ("d40_gas", "drawn32", "With the drawn Ø40 nozzle at 32.4 L/min in place of the gas run's recipe"),
                        ("d40_gas", "recipe47", "With the gas run's Ø40 recipe at 47 L/min"),
                        ("frame", "portal", "With the chamber run's aluminum plate portal (CH-16, 89 Hz)"),
                        ("frame", "g4b", "With the braced 80/20 gantry (g4b, 55 Hz)"),
                        ("piston", "zaber_vsr20a", "If the Thorlabs piston stage gives way to the Zaber X-VSR20A (100 N)")):
        r = row(v, to)
        if r is not None:
            L.append(f"- **{text}:** {_fmt(r)}.")
    six = bool((front.weeks_expected <= 6.0).any())
    L += ["- **The thresholds:** no design that passes the gate reaches 3 weeks even at its low end, or $35,000 "
          "expected, so neither line moves the knee; " + (
              "the 6-week line does (it limits the candidates)." if six else
              "nor does the 6-week line, since no design that passes the gate reaches it either (the knee is picked "
              "from the whole front)."), ""]
    return L


def main():
    p = pd.read_csv(os.path.join(HERE, "pareto.csv.gz"), dtype={"crew": str}, low_memory=False)
    if os.environ.get("FRONT_PRICE_WITH_FACILITY", "0") != "1":
        # R-FACILITY-APART: the all-in leaves CB 154's facility work apart, and the front ranks on it (run_front.pobj)
        for c_ in ("low", "expected", "high"):
            p[f"price_{c_}_usd"] = p[f"price_ex_facility_{c_}_usd"]
    s = json.load(open(os.path.join(HERE, "summary.json")))
    kid = s["knee"]
    k = p[p.id == kid].iloc[0]
    rows = []
    for v in VARS:
        same = p
        for u in VARS:
            if u != v:
                same = same[same[u].astype(str) == str(k[u])]
        for _, r in same.iterrows():
            if str(r[v]) == str(k[v]):
                continue
            rows.append(dict(variable=v, knee_level=k[v], swap_to=r[v], id=r.id, safety_pass=r.safety_pass,
                             d_function=round(r.function_score - k.function_score, 4),
                             d_weeks_expected=round(r.weeks_expected - k.weeks_expected, 2),
                             d_price_expected_usd=round(r.price_expected_usd - k.price_expected_usd),
                             on_front=(r.dominated == "no")))
    nb = pd.DataFrame(rows)
    nb.to_csv(os.path.join(HERE, "knee_neighbors.csv"), index=False)

    shares = s.get("knee_shares", {})
    L = [f"# The knee, and what would change it", "",
         f"Generated by `knee.py` from `pareto.csv.gz` (run of {s.get('run_utc', 'see summary.json')}). Prices rounded "
         f"to $500 here; exact figures in `pareto.csv.gz` and `bom/{kid}.csv`.", "",
         f"**Knee: `{kid}`**", "",
         f"- All-in price ${r500(k.price_low_usd):,} / ${r500(k.price_expected_usd):,} / ${r500(k.price_high_usd):,} "
         f"(low / expected / high), with CB 154's facility work apart (R-FACILITY-APART); "
         f"${r500(float(k.price_facility_expected_usd)):,} of facility work expected on top",
         f"- Weeks to first print ({'first E8 bars' if str(getattr(k, 'bed', '')) in ('t3', 'd40_then_t3') else 'first coupons'}) "
         f"{k.weeks_low:.1f} / {k.weeks_expected:.1f} / {k.weeks_high:.1f} working weeks from a Monday Dec 14 order",
         f"- Function score {k.function_score:.2f}; safety gate: {k.safety_pass}",
         f"- BOM with a vendor on every line and the BYU-side work: [`bom/{kid}.md`](bom/{kid}.md)", "",
         "How it is picked: among front points that pass the safety gate and reach first print within 6 working "
         "weeks (expected), the one nearest the ideal corner after scaling each objective to 0-1 over the whole front "
         "(function up, weeks down, price down, equal weight)" + (
             "; no front point is within 6 weeks, so the whole front is the candidate set" if not any(
                 float(x["weeks_expected"]) <= 6.0 for x in __import__("csv").DictReader(open(os.path.join(HERE, "front.csv"))))
             else "") + ".", ""]
    L += what_would_change(p, nb, k)
    L += ["## How stable it is", "",
         "Share of 1,000 random function-weight draws (Dirichlet around the default weights, mini-bar value "
         "uniform 0.25-0.8; `sensitivity.csv`, and `summary.json` for designs off the front) in which each design was the "
         "knee:", ""]
    for d, sh in sorted(shares.items(), key=lambda t: -t[1]):
        L.append(f"- `{d}`: {sh:.1%}")
    L += ["", "## One change at a time", "",
          "Each row swaps one variable of the knee and keeps the rest. Positive price and weeks are worse; positive "
          "function is better. `front` = that swap is itself on the Pareto front.", "",
          "| Variable | Knee level | Swap to | Safety | Function | Weeks | Price (expected) | Front |",
          "|---|---|---|---|---:|---:|---:|---|"]
    for _, r in nb.sort_values(["variable", "d_price_expected_usd"]).iterrows():
        L.append(f"| {r.variable} | {r.knee_level} | {r.swap_to} | {r.safety_pass} | {r.d_function:+.3f} | "
                 f"{r.d_weeks_expected:+.2f} | {'+' if r500(r.d_price_expected_usd) >= 0 else '-'}"
                 f"${abs(r500(r.d_price_expected_usd)):,} | {'yes' if r.on_front else ''} |")
    with open(os.path.join(HERE, "knee.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    print(f"knee {kid}: {len(nb)} one-variable swaps -> knee_neighbors.csv, knee.md")


if __name__ == "__main__":
    main()
