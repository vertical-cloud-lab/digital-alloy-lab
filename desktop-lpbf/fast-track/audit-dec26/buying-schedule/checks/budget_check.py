"""Audit 8: the Jan 4 list and the $35,000 cap, added up again from the files.

Does not import or run budget-35k's scripts. Reads, through git, PR 294's head (499a3a4): shop/out/jan4.csv and
budget-35k/bought.csv; and each open PR's budget-35k/out/summary.json for its own headroom. Everything else is a
labeled input below (Sterling's Dec 26 note, public prices read Dec 28, or this audit's line check).

    python3 budget_check.py <repo checkout with the branches fetched> [line-check csv] > out/budget.md

Amounts already paid are rounded to the nearest $100 in the output (the repo is public).
"""
import csv
import io
import json
import subprocess
import sys

REPO = sys.argv[1]
LINECHECK = sys.argv[2] if len(sys.argv) > 2 else None
HEAD = "499a3a4"
CAP = 35000.0
FT = "desktop-lpbf/fast-track/"


def show(ref, path):
    r = subprocess.run(["git", "-C", REPO, "show", f"{ref}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


jan4 = list(csv.DictReader(io.StringIO(show(HEAD, FT + "shop/out/jan4.csv"))))
bought = list(csv.DictReader(io.StringIO(show(HEAD, FT + "budget-35k/bought.csv"))))
ext = lambda r: f(r["qty"]) * f(r["price_each_usd"])
by = {}
for r in jan4:
    k = r["priority"][0]            # D drop, C conditional or alternative, 1-4 to buy, S stock at no cost
    by.setdefault(k, [0, 0.0])
    by[k][0] += 1
    by[k][1] += ext(r)
uncond = sum(v[1] for k, v in by.items() if k in "1234")
n_uncond = sum(v[0] for k, v in by.items() if k in "1234")
paid = sum(f(r["paid_usd"]) + f(r["due_on_delivery_usd"]) for r in bought if r["status"] == "bought")
r100 = lambda x: round(x / 100.0) * 100

# ---- labeled inputs ---------------------------------------------------------------------------------------------
BOX = 850.0        # Wiegmann SSN4161208, ordered Dec 23 (Sterling). Public listings read Dec 28: $831 and $865
#                    (two web sellers); the plan's row for the Saginaw box was $694. Estimate, not the amount paid.
HDR = 2 * 37.60    # two HDR-150-15: line 11 is "only if the Dec 18 order did not go through"; Sterling: not bought.
#                    $37.60 each at Digi-Key, Mouser (APIs) and Master Electronics, all in stock Dec 28.
BOARD = 580.0      # round 6 scan controller boards: bought.csv's note on the cancelled order, "about $580" with DDP
#                    shipping, duties and fees. Not on the Jan 4 list. Estimate.
POWDER = 830.0 + 100.0   # P2 on PR 517 (10 kg AlSi10Mg, in stock Dec 17) and its hazmat freight (PR 517's estimate)
# Cuts that some file in the repo has already decided or offered, none of them applied to the list:
CUTS = [
    ("chiller: CW-5200 ($747, freight $100) in place of the CW-6000 ($1,395, freight $250): list lines 156-157 and 14", 798.00),
    ("second argon cylinder and the two-cylinder header, held for the industrial hygienist (t3.md, PRs 517 and 562): lines 243 (one of two), 322, 329-333", 680.00),
    ("workbench: the bench already in CB 154, if it passes PR 562's checks: line 102", 769.00),
    ("isopropyl alcohol: one pint (McMaster 3190K809, $8.74) in place of MSC's carton of 12: line 173 (PR 517)", 138.96 - 8.74),
    ("spent-powder cans: six McMaster 4084T66 ($52.26) in place of Uline's carton of 34: line 398 (PR 517)", 156.00 - 52.26),
    ("piston brackets MK-15a, MK-15b, MK-15d moved to later (PR 562): lines 389, 344 and MK-15d", 93.80 + 68.87 + 15.98),
    ("second Saginaw quarter-turn latch: the Wiegmann box has clamps: line 255", 28.00),
]
# Shipping, tax and tariffs are in no row (budget-35k/out/summary.json: now_shipping_known 0). The three catalog
# orders of Dec 18 with a plan row to compare came to +7 %, +10 % and +31 % over their plan rows (bought.csv notes:
# Zaber supply, Digi-Key, Mouser with a tariff line). Estimate for what is left to buy: 3 % to 6 %.
SHIP_LOW, SHIP_HIGH = 0.03, 0.06
# -----------------------------------------------------------------------------------------------------------------

print("## The Jan 4 list, added up again\n")
print("| priority | lines | extended |")
print("|---|---|---|")
names = {"D": "D: drop", "C": "C: conditional or alternative (in no total)", "1": "1", "2": "2", "3": "3", "4": "4",
         "S": "S: from stock, no cost"}
for k in "DC1234S":
    if k in by:
        print(f"| {names[k]} | {by[k][0]} | ${by[k][1]:,.2f} |")
print(f"| **to buy (1-4)** | **{n_uncond}** | **${uncond:,.2f}** |")
vend = {}
for r in jan4:
    if r["priority"][0] in "1234":
        vend.setdefault(r["vendor"], [0, 0.0])
        vend[r["vendor"]][0] += 1
        vend[r["vendor"]][1] += ext(r)
novendor = vend.get("(vendor to choose)", [0, 0.0])
print(f"\n{len(vend)} vendors on the lines to buy; {novendor[0]} lines (${novendor[1]:,.2f}) have no vendor chosen; "
      f"largest single vendor ${max(v[1] for v in vend.values()):,.2f} "
      f"({max(vend, key=lambda k: vend[k][1])}); P-card limit $3,500 a transaction.")
est = sum(ext(r) for r in jan4 if r["priority"][0] in "1234" and r["price_label"].strip().lower().startswith("estimate"))
n_est = sum(1 for r in jan4 if r["priority"][0] in "1234" and r["price_label"].strip().lower().startswith("estimate"))
print(f"{n_est} of the lines to buy carry an estimated price (${est:,.2f} in all), not a vendor's.")

delta = 0.0
if LINECHECK:
    lc = list(csv.DictReader(open(LINECHECK, newline="")))
    for r in lc:
        if r["priority"][0] in "1234" and r.get("read_price_each_usd") not in ("", None):
            delta += (f(r["read_price_each_usd"]) - f(r["list_price_each_usd"])) * f(r["qty"])

print("\n## Against the $35,000 cap\n")
print("| | amount | running total | source |")
print("|---|---|---|---|")
run = 0.0


def row(label, amt, src):
    global run
    run += amt
    print(f"| {label} | {'-' if amt < 0 else ''}${abs(amt):,.0f} | ${run:,.0f} ({'over' if run > CAP else 'under'} by ${abs(run - CAP):,.0f}) | {src} |")


row("paid or due on delivery through Dec 22 (rounded)", r100(paid), "budget-35k/bought.csv, rows marked bought")
row("the Wiegmann box, ordered Dec 23", BOX, "public listings, estimate")
row(f"Jan 4 list, the {n_uncond} lines to buy", uncond, "shop/out/jan4.csv, recomputed")
row("two HDR-150-15 supplies (line 11, now needed)", HDR, "Digi-Key and Mouser APIs, Dec 28")
row("round 6 scan controller boards", BOARD, "bought.csv's note on the cancelled order, estimate")
as_listed = run
print(f"| **the plan as the list has it** | | **${run:,.0f} ({'over' if run > CAP else 'under'} by ${abs(run - CAP):,.0f})** | |")
row("build powder and its hazmat freight (on no list)", POWDER, "PR 517 supply/README.md")
if LINECHECK:
    row("prices read Dec 28 against the list's, net", delta, "out/line-check.csv")
lo, hi = SHIP_LOW * (uncond + HDR + POWDER), SHIP_HIGH * (uncond + HDR + POWDER)
print(f"| shipping, tax and tariffs on what is left to buy | ${lo:,.0f} to ${hi:,.0f} | "
      f"${run + lo:,.0f} to ${run + hi:,.0f} (over by ${run + lo - CAP:,.0f} to ${run + hi - CAP:,.0f}) | "
      f"{SHIP_LOW:.0%} to {SHIP_HIGH:.0%}, estimate from the Dec 18 orders |")
needed = run
print("\nCuts that a file in the repo already decided or offered, none applied to the list:\n")
print("| cut | saves |")
print("|---|---|")
tot = 0.0
for name, amt in CUTS:
    tot += amt
    print(f"| {name} | ${amt:,.0f} |")
print(f"| **all of them** | **${tot:,.0f}** |")
print(f"\nWith every cut taken: ${needed - tot:,.0f} before shipping, tax and tariffs "
      f"({'over' if needed - tot > CAP else 'under'} the cap by ${abs(needed - tot - CAP):,.0f}); "
      f"${needed - tot + lo:,.0f} to ${needed - tot + hi:,.0f} with them "
      f"({'over' if needed - tot + lo > CAP else 'under'} by ${abs(needed - tot + lo - CAP):,.0f} to "
      f"{'over' if needed - tot + hi > CAP else 'under'} by ${abs(needed - tot + hi - CAP):,.0f}).")

print("\n## Each open PR's own headroom (its budget-35k/out/summary.json), against its merge base with PR 294\n")
print("| branch | headroom under the cap |")
print("|---|---|")
for name, ref in [("merge base 169c14b", "169c14bc"), ("PR 506", "origin/claude/ft1-wiring-gas-20261217"),
                  ("PR 500", "origin/claude/ft1-install-power-gaps-20261217"),
                  ("PR 562", "origin/claude/build-modules-20261217"),
                  ("PR 517", "origin/claude/ft1-gas-powder-order-gaps-20261217"), ("PR 294 head 499a3a4", HEAD)]:
    try:
        s = json.loads(show(ref, FT + "budget-35k/out/summary.json"))
        print(f"| {name} | ${s.get('headroom', float('nan')):,.2f} |")
    except Exception as e:      # noqa: BLE001
        print(f"| {name} | not read ({type(e).__name__}) |")
