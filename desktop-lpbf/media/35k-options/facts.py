"""Numbers the video draws, read from the repo's files (issue 445). Nothing here is typed in by hand except where a
comment names the file and section it was copied from.

    python3 facts.py      # prints every number and writes out/facts.json
"""
from __future__ import annotations

import csv
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BYU = ROOT / "desktop-lpbf" / "pareto" / "byu-built"
HT = ROOT / "desktop-lpbf" / "fast-track" / "printed" / "high-temp"
OUT = HERE / "out"

BILLS = {
    "B": "byu-L1v2-loop-box-d40-recipe47-g4b-d508-byu_belt-byu_screw-pinode-byu_shop-C",
    "K": "byu-L1b-chiller-box-d40-recipe47-g3-d508-byu_belt-byu_screw-pinode-byu_shop-C",
    "C": "byu-L1b-chiller-box-d40_then_t3-byu_shop-bo-g3-d100-byu_belt-byu_screw-opta-byu_shop-C",
}

BLOCKS = ["Laser and cooling", "Scan head, optics, controls", "Chamber, gas, bed, stages", "Safety",
          "Made parts, stock, tooling", "Argon, powder, shipping, tax"]


def block_of_line(i: str) -> str:
    if i.startswith("MK-"):
        return "made"                         # in the md's "Made parts outside" row instead
    if re.match(r"L1(?!\d)|L1[a-z]|L10", i):
        return BLOCKS[0]
    if i in ("F1", "F1t", "F1e"):
        return BLOCKS[4]
    if re.match(r"L\d|C\d|JB1|FIT1", i):
        return BLOCKS[1]
    if i.startswith("S"):
        return BLOCKS[3]
    return BLOCKS[2]                          # E, G, H, M, B, PS-S, RC-B, CYLW, GB1, GZD40, FR4 ...


MD_ROWS = {                                   # the bill .md's "Purchases" rows other than the bought lines
    "Made parts outside": BLOCKS[4], "Filament": BLOCKS[4], "Tooling": BLOCKS[4],
    "Argon refills": BLOCKS[5], "AlSi10Mg powder": BLOCKS[5], "Powder's hazmat freight": BLOCKS[5],
    "Consumables": BLOCKS[5], "Shipping not in the listings": BLOCKS[5], "Sales tax": BLOCKS[5],
    "Safety gate's fixes": BLOCKS[3], "Filter-change bag-out kit": BLOCKS[3],
    "Cabinet power supplies": BLOCKS[1], "Owned items bought after all": None,
}


def money(s):
    return float(s.replace("$", "").replace(",", ""))


def bill(design):
    name = BILLS[design]
    lines = list(csv.DictReader(open(BYU / "bom" / f"{name}.csv")))
    md = (BYU / "bom" / f"{name}.md").read_text()
    rows = {}
    for m in re.finditer(r"^\| ([^|]+?) \| \*{0,2}\$([\d,]+)\*{0,2} \| \*{0,2}\$([\d,]+)\*{0,2} \| "
                         r"\*{0,2}\$([\d,]+)\*{0,2} \|", md.split("## Kept apart")[0], re.M):
        rows[m.group(1).strip("* ")] = tuple(money(x) for x in m.groups()[1:])
    blocks = {b: 0.0 for b in BLOCKS}
    for r in lines:
        b = block_of_line(r["id"])
        if b != "made":
            blocks[b] += (float(r["low_usd"] or 0) + float(r["high_usd"] or 0)) / 2
    for label, (lo, ex, hi) in rows.items():
        for k, b in MD_ROWS.items():
            if label.startswith(k) and b:
                blocks[b] += ex
    total = rows["Total"][1]
    resid = total - sum(blocks.values())
    return dict(blocks={k: round(v, 0) for k, v in blocks.items()}, total=total, low=rows["Total"][0],
                high=rows["Total"][2], residual=round(resid, 0))


def main():
    OUT.mkdir(exist_ok=True)
    f = {}
    for d in BILLS:
        f[d] = bill(d)
        print(d, f[d])
    # copied from ../../pareto/byu-built/README.md, "The answer" table and "What pushes each over $35,000"
    f["chance"] = {"B": "53-57 %", "K": "65-88 %", "C": "<1-23 %"}
    f["pushover_B"] = [("As picked", 34847), ("Sales tax on everything", 36121),
                       ("Prototyping Lab won't take the CNC batch", 36610),
                       ("Bench test set for the laser's arrival", 38347), ("10 % contingency inside", 38332),
                       ("An owned item fails its check", 38502), ("The used laser is dead on arrival", 39363),
                       ("Field evaluation from the $35,000", 40847), ("Every price at its high end", 45387)]
    # ../../pareto/byu-built/details.md, answer 6 (cheapest design with each laser), and the bills' laser lines
    f["lasers"] = [
        dict(name="Used YLR-300-AC, as-is", power="300 W", design=34847, note="B; sold as-is"),
        dict(name="Refurbished YLR-200-SM-EOS + chiller", power="200 W", design=34034, note="K; returns"),
        dict(name="New YLR-300-AC (estimate)", power="300 W", design=46500, note="11-15 weeks"),
        dict(name="New SPI QUBE AC 300 (estimate)", power="300 W", design=50500, note="TRUMPF: no price"),
    ]
    # design K's bought lines, largest first (owned lines are $0 and listed apart)
    lines = [r for r in csv.DictReader(open(BYU / "bom" / f"{BILLS['K']}.csv")) if not r["id"].startswith("MK-")]
    kl = sorted(((r["id"], r["item"], (float(r["low_usd"] or 0) + float(r["high_usd"] or 0)) / 2) for r in lines),
                key=lambda t: -t[2])
    f["K_lines"] = [dict(id=i, item=n, mid=round(m, 2)) for i, n, m in kl]
    paid = [m for _, _, m in kl if m > 0]
    f["K_lines_stats"] = dict(bought=len(paid), owned=sum(m == 0 for _, _, m in kl),
                              top10=round(sum(paid[:10])), top10_share=round(sum(paid[:10]) / f["K"]["total"], 3),
                              under500=sum(0 < m < 500 for m in paid))
    fea = json.loads((HT / "out" / "fea_coated.json").read_text())
    f["fea_scatter"] = [r for r in fea["scatter"]["rows"] if r["A"] == 0.3]
    f["fea_recoater"] = fea["recoater"]["rows"]
    (OUT / "facts.json").write_text(json.dumps(f, indent=1))


if __name__ == "__main__":
    main()
