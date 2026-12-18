"""Monte Carlo and one-at-a-time sensitivity on the total rows of part_volumes.csv.

    python market/sensitivity.py    # writes market/sensitivity.csv and prints a summary

Same assumptions as the Edison audit (edison/analysis/): units, printed price and yearly benefit are independent
triangular draws (benefit 0.5x / 1x / 2x its mid), 10,000 draws, seed 2026, independent across parts; qualification
time and cost stay at thread 3's geometric means in the Monte Carlo and move only in the one-at-a-time swings.
"""

import csv
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
TIME_CUT, COST_CUT, N, SEED = 0.40, 0.20, 10_000, 2026


def fqv(benefit, t_months, cost):
    return TIME_CUT * t_months * benefit / 12 + COST_CUT * cost


def pct(xs, q):
    xs = sorted(xs)
    k = (len(xs) - 1) * q
    lo, hi = math.floor(k), math.ceil(k)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def main():
    rows = [r for r in csv.DictReader((HERE / "part_volumes.csv").open()) if r["customer_type"] == "all (total)"]
    rng = random.Random(SEED)
    draws = {}
    for r in rows:
        g = lambda k: float(r[k])  # noqa: E731
        t_mid = math.sqrt(g("qual_time_months_low") * g("qual_time_months_high"))
        c_mid = math.sqrt(g("qual_cost_usd_low") * g("qual_cost_usd_high"))
        b = g("benefit_usd_per_yr_mid")
        spend, value = [], []
        for _ in range(N):
            u = rng.triangular(g("units_low"), g("units_high"), g("units_mid"))
            p = rng.triangular(g("price_am_usd_low"), g("price_am_usd_high"), g("price_am_usd_mid"))
            bb = rng.triangular(0.5 * b, 2 * b, b)
            spend.append(u * p)
            value.append(fqv(bb, t_mid, c_mid))
        swings = {
            "benefit": fqv(2 * b, t_mid, c_mid) - fqv(0.5 * b, t_mid, c_mid),
            "qual_time": fqv(b, g("qual_time_months_high"), c_mid) - fqv(b, g("qual_time_months_low"), c_mid),
            "qual_cost": fqv(b, t_mid, g("qual_cost_usd_high")) - fqv(b, t_mid, g("qual_cost_usd_low")),
        }
        draws[r["part_id"]] = dict(spend=spend, value=value, swings=swings)
    ids = list(draws)
    first = {k: 0 for k in ids}
    for i in range(N):
        first[max(ids, key=lambda k: draws[k]["value"][i])] += 1
    out = HERE / "sensitivity.csv"
    cols = ["part_id", "spend_p10", "spend_p50", "spend_p90", "faster_qual_value_p10", "faster_qual_value_p50",
            "faster_qual_value_p90", "share_ranked_first", "swing_benefit", "swing_qual_time", "swing_qual_cost", "biggest_driver"]
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for k in ids:
            d = draws[k]
            row = dict(part_id=k, share_ranked_first=round(first[k] / N, 4),
                       biggest_driver=max(d["swings"], key=d["swings"].get))
            for name, xs in (("spend", d["spend"]), ("faster_qual_value", d["value"])):
                for q in (10, 50, 90):
                    row[f"{name}_p{q}"] = round(pct(xs, q / 100))
            for s, v in d["swings"].items():
                row[f"swing_{s}"] = round(v)
            w.writerow(row)
            print(f"{k:16s} spend P10/P50/P90 ${row['spend_p10']/1e6:.2f}M/${row['spend_p50']/1e6:.2f}M/${row['spend_p90']/1e6:.2f}M"
                  f"  value ${row['faster_qual_value_p10']/1e6:.2f}M/${row['faster_qual_value_p50']/1e6:.2f}M/${row['faster_qual_value_p90']/1e6:.2f}M"
                  f"  first {row['share_ranked_first']:.1%}  driver {row['biggest_driver']}")
    # Order at the mid values, and how often the Monte Carlo keeps the second and third parts in that order.
    order = sorted(rows, key=lambda r: -float(r["faster_qual_value_usd_mid"]))
    second, third = order[1]["part_id"], order[2]["part_id"]
    kept = sum(draws[second]["value"][i] > draws[third]["value"][i] for i in range(N)) / N
    print(f"{second} ranks above {third} in {kept:.1%} of draws")
    # Where would P5 lose first place if only P5's qualification time moved? To the runner-up at mid values.
    r5 = next(r for r in rows if r["part_id"].startswith("P5"))
    runner = max((r for r in rows if r is not r5), key=lambda r: float(r["faster_qual_value_usd_mid"]))
    v_runner = float(runner["faster_qual_value_usd_mid"])
    b5 = float(r5["benefit_usd_per_yr_mid"])
    c5 = math.sqrt(float(r5["qual_cost_usd_low"]) * float(r5["qual_cost_usd_high"]))
    t_cross = (v_runner - COST_CUT * c5) / (TIME_CUT * b5 / 12)
    print(f"P5 ranks above {runner['part_id']} (the runner-up at mid values) when its qualification time passes {t_cross:.1f} months")
    print("wrote", out.relative_to(HERE.parent))
    update_readme(out, t_cross, runner["part_id"], (second, third, kept))


def money(v):
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(v) >= div:
            return f"${v / div:.2g}{suf}" if v / div < 10 else f"${v / div:.0f}{suf}"
    return f"${v:,.0f}"


def update_readme(csv_path, t_cross, runner_id, second_third):
    """Write the sensitivity table into README.md between its marker comments."""
    readme = HERE / "README.md"
    rows = {r["part_id"]: r for r in csv.DictReader((HERE / "part_volumes.csv").open()) if r["customer_type"] == "all (total)"}
    lines = ["| Part | Annual spend, P10 / P50 / P90 | Value of a 40% faster qualification, P10 / P50 / P90 | Ranks first by that value | Input that moves the value most |",
             "|---|---|---|---|---|"]
    names = {"benefit": "yearly benefit", "qual_time": "qualification time", "qual_cost": "qualification cost"}
    for r in csv.DictReader(csv_path.open()):
        t = rows[r["part_id"]]
        lines.append(f"| `{r['part_id']}` {t['part_short']} | "
                     + " / ".join(money(float(r[f'spend_p{q}'])) for q in (10, 50, 90)) + " | "
                     + " / ".join(money(float(r[f'faster_qual_value_p{q}'])) for q in (10, 50, 90)) + " | "
                     + f"{float(r['share_ranked_first']):.1%} | {names[r['biggest_driver']]} |")
    lines.append("")
    r5 = rows[next(k for k in rows if k.startswith("P5"))]
    lo, hi = float(r5["qual_time_months_low"]), float(r5["qual_time_months_high"])
    short = lambda k: k.split("-")[0]  # noqa: E731
    second, third, kept = second_third
    lines.append(f"With every other input at its mid value, P5 ranks above {short(runner_id)}, the runner-up, whenever P5's qualification"
                 f" time is above {t_cross:.0f} months (thread 3's range for P5 is {lo:.0f}-{hi:.0f} months)."
                 f" In the draws, {short(second)} ranks above {short(third)} in {kept:.0%} of them.")
    text = readme.read_text()
    start, end = "<!-- sensitivity:start -->", "<!-- sensitivity:end -->"
    if start in text and end in text:
        pre, rest = text.split(start, 1)
        _, post = rest.split(end, 1)
        readme.write_text(pre + start + "\n" + "\n".join(lines) + "\n" + end + post)


if __name__ == "__main__":
    main()
