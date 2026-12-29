"""Audit 8: the Jan 4 list and the $35,000 cap, added up again from the files.

Does not import or run budget-35k's scripts. Reads, through git, PR 294's head (499a3a4): shop/out/jan4.csv and
budget-35k/bought.csv; and each open PR's budget-35k/out/summary.json for its own headroom. Everything else is a
labeled input below (Sterling's Dec 26 note, public prices read Dec 28, or this audit's line check).

    python3 budget_check.py <repo checkout with the branches fetched> [line-check csv] [merge-estimate json] \\
        [no-vendor-sellers csv] > out/budget.md

The line-check csv (line_check.py) gives the prices read on Dec 28; the merge-estimate json (merge_estimate.py)
gives what the four open PRs add to and cut from the list, at the level of list lines. The no-vendor-sellers csv
(a helper's read of Dec 29, recounted by no_vendor_sellers.py) gives a seller's price for the lines with no vendor.

Amounts already paid are rounded to the nearest $100 in the output (the repo is public).
"""
import csv
import io
import json
import subprocess
import sys

REPO = sys.argv[1]
LINECHECK = sys.argv[2] if len(sys.argv) > 2 else None
MERGE = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None
SELLERS = sys.argv[4] if len(sys.argv) > 4 else None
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
BOARD = 580.0      # round 6 scan controller boards: bought.csv's note on the canceled order, "about $580" with DDP
#                    shipping, duties and fees. Not on the Jan 4 list. Estimate.
POWDER = 830.0 + 100.0   # P2 on PR 517 (10 kg AlSi10Mg, in stock Dec 17) and its hazmat freight (PR 517's estimate)
# Cuts decided or offered in the repo that are not a PR's decision on a list line (those come from MERGE):
CHILLER = ("chiller: CW-5200 ($747, freight $100) in place of the CW-6000 ($1,395, freight $250): list lines 156-157 "
           "and 14; the Dec 19 review: CW-6000 only on Boss's written word that it is the 110 V unit", 798.00)
LATCH = ("second Saginaw quarter-turn latch: the Wiegmann box has clamps: line 255", 28.00)
# The ablation study (PR 564) offers these on top; none is applied to the list. Amounts are the list's lines:
ABLATION = [
    ("eight of the ten 80/20 30-2565 supports (line 74: 10 at $27.23)", 8 * 27.23),
    ("exhaust check valve CB75 and its two fittings (lines 328, 323, 286)", 81.61 + 79.36 + 22.27),
    ("Macor rod for the standoffs, made in aluminum instead (line 113; the study's figure)", 57.00),
    ("screws the study drops (its figure)", 20.00),
]
# Buys other reviews say are needed and no list or plan row carries (not added to any total here; estimates):
OPEN_ADDS = [
    ("a low-ripple +-15 V supply for the head in place of the HDR-150-15 pair (PR 653's system review, S9): Bel "
     "HCC15-3-AG, 235 in stock at Digi-Key on Dec 28", "$327 against $75: +$250"),
    ("the percent-range O2 transmitter back on the first order (PR 653's system review, S8; PR 562 moves it to later)",
     "+$554 (PR 562's figure for G6)"),
    ("heartbeat-adapter Pico and its USB lead; a second Pico for the bench list (PR 653's review, P1 and B-7)",
     "+$15 to $20"),
    ("a two-channel oscilloscope and a current-limited bench supply, if the lab still has neither (PR 653's review, B-7)",
     "not priced"),
    ("Facilities' 208 V circuit (the Dec 19 review: about $1,000, work order in)", "whether it counts toward the cap is "
     "Sterling's call"),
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

cut_lines = set(MERGE["cut_lines"]) if MERGE else set()
delta_stay = delta_cut = 0.0
n_read = 0
if LINECHECK:
    lc = list(csv.DictReader(open(LINECHECK, newline="")))
    for r in lc:
        if r["priority"][0] in "1234" and r.get("read_price_each_usd") not in ("", None):
            d = (f(r["read_price_each_usd"]) - f(r["list_price_each_usd"])) * f(r["qty"])
            n_read += 1
            if int(r["list_line"]) in cut_lines:
                delta_cut += d
            else:
                delta_stay += d

# The no-vendor lines at the price of the seller found for each (Dec 29). Only whole lines with a price, at
# priorities 1 to 4, that no open PR cuts. PACK marks the lines where the difference is the smallest pack the
# seller offers (100 ft of tube or sleeving, 1,500 ft of lacing tape, 25 ft of wire, six rolls of paper), which a
# different seller could avoid; the rest is price.
PACK = {209, 265, 289, 292, 312}
nv_delta = nv_pack = 0.0
nv_n = 0
if SELLERS:
    for r in csv.DictReader(open(SELLERS, newline="")):
        i = int(r["list_line"])
        j = jan4[i - 2]
        if (not r["ext_usd"] or "one item" in r["proposed_vendor"].lower() or j["priority"][0] not in "1234"
                or i in cut_lines):
            continue
        d = f(r["ext_usd"]) - ext(j)
        nv_delta += d
        nv_n += 1
        if i in PACK:
            nv_pack += d

print("\n## Against the $35,000 cap\n")
print("| | amount | running total | source |")
print("|---|---|---|---|")
run = 0.0


def money(x):
    return f"{'-' if x < 0 else ''}${abs(x):,.0f}"


def state(x):
    return f"{'over' if x > CAP else 'under'} by ${abs(x - CAP):,.0f}"


def row(label, amt, src):
    global run
    run += amt
    print(f"| {label} | {money(amt)} | ${run:,.0f} ({state(run)}) | {src} |")


def mark(label):
    print(f"| **{label}** | | **${run:,.0f} ({state(run)})** | |")


row("paid or due on delivery through Dec 22 (rounded)", r100(paid), "budget-35k/bought.csv, rows marked bought")
row("the Wiegmann box, ordered Dec 23", BOX, "public listings, estimate")
row(f"Jan 4 list, the {n_uncond} lines to buy", uncond, "shop/out/jan4.csv, recomputed")
row("two HDR-150-15 supplies (line 11, now needed)", HDR, "Digi-Key and Mouser APIs, Dec 28")
row("round 6 scan controller boards", BOARD, "bought.csv's note on the canceled order, estimate")
mark("the plan as the list has it")
as_listed = run
row("build powder and its hazmat freight (on no list)", POWDER, "PR 517 supply/README.md")
if MERGE:
    row("the open PRs' buys with no line on the list, 'now' or 'soon' (35 lines; the board is its own row above)", MERGE["adds_now_or_soon_usd"],
        "out/merge-estimate.md")
if LINECHECK:
    row(f"prices read Dec 28 against the list's, net, on lines that stay ({n_read} lines read)", delta_stay,
        "out/line-check.csv")
if SELLERS:
    row(f"the no-vendor lines at the price of the seller found for each on Dec 29, net ({nv_n} lines that stay; "
        f"${nv_pack:,.0f} of it is the seller's smallest pack)", nv_delta, "out/no-vendor-sellers.md")
mark("with what the machine needs and the list lacks")
needs = run
left = uncond + HDR + POWDER + (MERGE["adds_now_or_soon_usd"] if MERGE else 0.0) + delta_stay + nv_delta
lo, hi = SHIP_LOW * left, SHIP_HIGH * left
print(f"| shipping, tax and tariffs on what is left to buy | ${lo:,.0f} to ${hi:,.0f} | "
      f"${run + lo:,.0f} to ${run + hi:,.0f} (over by ${run + lo - CAP:,.0f} to ${run + hi - CAP:,.0f}) | "
      f"{SHIP_LOW:.0%} to {SHIP_HIGH:.0%}, estimate from the Dec 18 orders |")

print("\nCuts that a file in the repo already decided, none applied to the list:\n")
print("| cut | saves | running total, before shipping, tax and tariffs |")
print("|---|---|---|")
cuts = []
if MERGE:
    cuts.append((f"list lines the open PRs replace, drop or move to later ({len(cut_lines)} lines: the CB 154 bench in "
                 f"place of line 102, the two-cylinder header, the IDEC parts PR 506 replaces, the piston stage's cut pieces, "
                 f"the carton buys; out/merge-estimate.md)", MERGE["cut_lines_usd"]))
    cuts.append(("quantity changes in the same PRs (one argon cylinder, one plug lockout, 3 in. of bar)",
                 MERGE["qty_changes_usd"]))
cuts += [CHILLER, LATCH]
tot = 0.0
for name, amt in cuts:
    tot += amt
    print(f"| {name} | ${amt:,.0f} | ${needs - tot:,.0f} ({state(needs - tot)}) |")
print(f"| **all of them** | **${tot:,.0f}** | **${needs - tot:,.0f} ({state(needs - tot)})** |")
left2 = left - tot
lo2, hi2 = SHIP_LOW * left2, SHIP_HIGH * left2
a, b = needs - tot + lo2, needs - tot + hi2
print(f"\nWith every decided cut: ${needs - tot:,.0f} before shipping, tax and tariffs ({state(needs - tot)}); "
      f"${a:,.0f} to ${b:,.0f} with them ({state(a)} to {state(b)}).")
ab = sum(x for _, x in ABLATION)
print("\nThe ablation study (PR 564) offers these on top:\n")
print("| cut | saves |")
print("|---|---|")
for name, amt in ABLATION:
    print(f"| {name} | ${amt:,.0f} |")
print(f"| **all four** | **${ab:,.0f}** |")
a3, b3 = needs - tot - ab + SHIP_LOW * (left2 - ab), needs - tot - ab + SHIP_HIGH * (left2 - ab)
print(f"\nWith those too: ${needs - tot - ab:,.0f} before shipping, tax and tariffs ({state(needs - tot - ab)}); "
      f"${a3:,.0f} to ${b3:,.0f} with them ({state(a3)} to {state(b3)}).")
if LINECHECK:
    print(f"\nPrices read on Dec 28 on lines the PRs cut differ from the list's by ${delta_cut:+,.0f} "
          f"(not in any total above; most of it is the two-cylinder header).")
print("\nBuys other reviews call for that no list or plan row carries (in no total above):\n")
print("| buy | about |")
print("|---|---|")
for name, amt in OPEN_ADDS:
    print(f"| {name} | {amt} |")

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
