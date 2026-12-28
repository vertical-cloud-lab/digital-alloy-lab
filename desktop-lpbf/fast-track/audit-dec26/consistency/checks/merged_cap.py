#!/usr/bin/env python3
"""Estimate the merged plan's room under the $35,000 cap from each PR's own changes to the buy-now plan.

Not a rerun of budget.py (that needs a hand merge first: merge report, M4). It sums, from
../ledger/out/plan-rows-delta.csv, what each PR adds to and takes out of the buy-now plan against its own fork point,
counts a line that two PRs both cut once, and adds the result to PR 294's own margin ($758, budget-35k/out/summary.json
at 499a3a4). Then it applies the three open choices that move the answer.
"""
import collections
import csv
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE.parent / "ledger" / "out" / "plan-rows-delta.csv")))

adds = collections.defaultdict(float)
cuts = collections.defaultdict(float)
seen = {}
double = []
for r in rows:
    d = float(r["delta"] or 0)
    key = (r["vendor"], r["part_number"] or r["description"][:50])
    if d > 0:
        adds[r["pr"]] += d
    elif d < 0:
        cuts[r["pr"]] += d
        if key in seen and seen[key][0] != r["pr"] and abs(seen[key][1] - d) < 0.01:
            double.append(dict(line=r["description"][:70], prs=[seen[key][0], r["pr"]], usd=-d))
        seen.setdefault(key, (r["pr"], d))

sum_adds = sum(adds.values())
sum_cuts = sum(cuts.values())
twice = sum(x["usd"] for x in double)
net = sum_adds + sum_cuts + twice           # cuts are negative; add back what was counted twice
margin_294 = 758.0
merged = margin_294 - net

board_saving = 150.0       # PR 500 cut the rev A board row to 2 assembled + 3 bare; round 6 is not priced yet
chiller_extra = (1395 + 250) - (747 + 100)   # CW-6000 with freight, against the budget's line (ledger report, L01)
bench = 769.0              # PR 562's plan uses the bench in CB 154; PR 294's Jan 4 list buys one

out = dict(
    adds_by_pr={k: round(v) for k, v in sorted(adds.items())},
    cuts_by_pr={k: round(v) for k, v in sorted(cuts.items())},
    sum_adds=round(sum_adds), sum_cuts=round(sum_cuts),
    cut_by_two_prs=double, cut_by_two_prs_usd=round(twice),
    net_change=round(net),
    margin_pr294_alone=margin_294,
    margin_merged_estimate=round(merged),
    cases={
        "merged as the PRs wrote it (CW-5200-priced chiller, bench not bought, 2 assembled boards)": round(merged),
        "with 5 assembled boards (PR 500's saving undone)": round(merged - board_saving),
        "and the CW-6000 with freight": round(merged - board_saving - chiller_extra),
        "and the bench bought as on the Jan 4 list": round(merged - board_saving - chiller_extra - bench),
    },
    note="An estimate from each PR's own deltas. Prices are the repo's reads; the Wiegmann box and the round 6 board are not priced in any file.",
)
(HERE / "merged_cap.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
