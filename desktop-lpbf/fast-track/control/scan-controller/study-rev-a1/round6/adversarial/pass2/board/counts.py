#!/usr/bin/env python3
"""Adversarial pass 2 (board): recompute the counts ROUNDS.md quotes for round 6 from the committed files: stock and
BOM, the price change, the supply-study totals, and the solder-fault classes against round 4's. Reads only.

    python3 -I counts.py > results/counts.txt
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
R6 = HERE.parents[2]
R4 = R6.parent / "round4"

# stock and BOM
rows = list(csv.DictReader(open(R6 / "order/stock.csv")))
bom = list(csv.DictReader(open(R6 / "order/jlc/scan-controller-bom.csv")))
print(f"stock.csv: {len(rows)} lines, {len({r['lcsc'] for r in rows})} part numbers, {sum(int(r['qty']) for r in rows)} designators;"
      f" read {min(r['read_utc'] for r in rows)} to {max(r['lcsc_read_utc'] for r in rows)}")
print("  same lines as the BOM:", all(b["Designator"] == s["designators"] and b["LCSC Part #"] == s["lcsc"] for b, s in zip(bom, rows)))
print("  short for 5 boards:", [r["designators"] for r in rows if int(r["jlc_stock"]) < int(r["need_part_number"])])
print("  under 1,000 at JLCPCB:", [(r["designators"], r["lcsc"], int(r["jlc_stock"])) for r in rows if int(r["jlc_stock"]) < 1000])
print("  flags:", [(r["designators"], r["flag"]) for r in rows if r["flag"]])
c = Counter(r["lcsc"] for r in rows)
print("  rows sharing a part number:", sum(v for v in c.values() if v > 1), "rows,", sum(1 for v in c.values() if v > 1), "part numbers")
ext6 = {r["lcsc"] for r in rows if r["jlc_type"] == "extended"}
ext4 = {r["lcsc"] for r in csv.DictReader(open(R4 / "order/stock.csv")) if r["jlc_type"] == "extended"}
print(f"  extended part numbers: round 4 {len(ext4)}, round 6 {len(ext6)}; gone {sorted(ext4 - ext6)}, new {sorted(ext6 - ext4)}")

# prices
P = {r["lcsc"]: float(r["price_1pc_usd"]) for r in csv.DictReader(open(R6 / "part-checks/prices/changed_parts_2026-12-26.csv"))}
d = P["C2878299"] - P["C92651"] - P["C75547"] + P["C25804"] + 2 * P["C14663"]
print(f"price change per board (U20 swap, -Q2, +R39, +C81, +C82; R12/R31/R33 value swaps not priced): {d:+.4f} USD; x5 = {5 * d:.2f}")

# supply study totals (from the committed summary)
md = (R6 / "circuit-checks/out/supply6_round6.md").read_text()
tot = 0
nr = 0
for line in md.splitlines():
    m = re.match(r"\| (R0|R|U|S0|S|L|A|C|B|E|D|F) \| (\d+) \| \d+ \| (\d+) \((\d+)\) of (\d+) \|", line)
    if m:
        g, runs, bad, _, of = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4), int(m.group(5))
        tot += runs
        if g in "RSLACBEDF" and len(g) == 1 and g != "U":
            nr += of
            assert bad == 0, (g, bad)
print(f"supply study: {tot} runs; no-request states in groups R, S, L, A, C, B, E, D, F: {nr}, all with the gate under 0.5 V")

# faults
f4 = {r["id"]: r["cls"] for r in json.load(open(R4 / "circuit-checks/out/faults_round4.json"))["rows"]}
f6 = {r["id"]: r["cls"] for r in json.load(open(R6 / "circuit-checks/out/faults_round6.json"))["rows"]}
print(f"faults: round 4 {len(f4)} {dict(Counter(f4.values()))}")
print(f"        round 6 {len(f6)} {dict(Counter(f6.values()))}")
L4 = {k for k, v in f4.items() if v == "latent"}
L6 = {k for k, v in f6.items() if v == "latent"}
new = sorted(L6 - L4)
gone = sorted(L4 - L6)
newparts = [k for k in new if re.search(r"C81|C82|R39|D8-2", k)]
margins = [k for k in new if k not in newparts and "U27" not in k]
print(f"latent rows new in round 6: {len(new)}; of them on the new parts (incl. the two D8 bridges): {len(newparts)} {newparts}")
print(f"  where a margin rests on a resistor or +5V_L: {len(margins)} {margins}")
print(f"  others: {[k for k in new if k not in newparts and k not in margins]}")
print(f"latent rows gone: {len(gone)} {[(k, f6.get(k)) for k in gone]}")
print(f"check: {len(L4)} + {len(new)} - {len(gone)} = {len(L4) + len(new) - len(gone)} (round 6 has {len(L6)})")
D4 = {k for k, v in f4.items() if v == "dangerous"}
D6 = {k for k, v in f6.items() if v == "dangerous"}
print(f"dangerous: new {sorted(D6 - D4)}, gone {[(k, f6.get(k)) for k in sorted(D4 - D6)]}")
