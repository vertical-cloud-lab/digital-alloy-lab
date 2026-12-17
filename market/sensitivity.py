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
    # Where would P5 overtake P3 if only P5's qualification time moved?
    r5 = next(r for r in rows if r["part_id"].startswith("P5"))
    r3 = next(r for r in rows if r["part_id"].startswith("P3"))
    v3 = float(r3["faster_qual_value_usd_mid"])
    b5 = float(r5["benefit_usd_per_yr_mid"])
    c5 = math.sqrt(float(r5["qual_cost_usd_low"]) * float(r5["qual_cost_usd_high"]))
    t_cross = (v3 - COST_CUT * c5) / (TIME_CUT * b5 / 12)
    print(f"P5 overtakes P3 (at mid values) when its qualification time passes {t_cross:.1f} months")
    print("wrote", out.relative_to(HERE.parent))


if __name__ == "__main__":
    main()
