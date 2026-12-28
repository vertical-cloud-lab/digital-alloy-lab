"""Audit 8: what the Jan 4 list's total becomes if the four open FT-1 PRs' buys and cuts are applied to it.

Each PR (506, 500, 562, 517) proves it fits the cap against its own base. Nobody has added the four together, and the
Jan 4 list was built without them. This script works at the level of list lines, so that a cut two PRs both take
(the second cylinder and its header) is counted once.

Inputs: shop/out/jan4.csv at PR 294's head (through git), and out/open-pr-lines.csv from open_pr_lines.py (each
PR's adds and decisions against the merge base 169c14bc).

    python3 merge_estimate.py <repo checkout> out/open-pr-lines.csv [out/merge-estimate.json] > out/merge-estimate.md

It does not decide whether a PR's cut is a good idea; it only adds them up. Decision kinds that take money off the
list: drop, later, lab (use the lab's own), sub (replaced by an add), qty and trim (fewer). For qty and trim the
saving is not computed from the list line (the line's quantity may already be the smaller one): those lines are
listed for a person to check.
"""
import csv
import io
import json
import re
import subprocess
import sys

REPO, PRLINES = sys.argv[1], sys.argv[2]
HEAD = "499a3a4"
FT = "desktop-lpbf/fast-track/"


def show(ref, path):
    return subprocess.run(["git", "-C", REPO, "show", f"{ref}:{path}"], capture_output=True, text=True).stdout


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


jan4 = list(csv.DictReader(io.StringIO(show(HEAD, FT + "shop/out/jan4.csv"))))
for i, r in enumerate(jan4, start=2):
    r["_line"] = i
    r["_ext"] = f(r["qty"]) * f(r["price_each_usd"])
    r["_buy"] = r["priority"][:1] in "1234"
pr = list(csv.DictReader(open(PRLINES, newline="")))


def lines_for(idv):
    """List lines to buy whose `row` cell names this BOM id (B0123) or this row key (G2b)."""
    out = []
    for r in jan4:
        if not r["_buy"]:
            continue
        row = r["row"]
        if re.fullmatch(r"B\d{4}", idv):
            if re.search(r"\b" + idv + r"\b", row):
                out.append(r)
        else:
            if re.match(re.escape(idv) + r"(\s|\(|$)", row):
                out.append(r)
    return out


print("## The four open PRs applied to the Jan 4 list (an estimate at the level of list lines)\n")
adds_missing = [r for r in pr if r["kind"] == "add" and r["on_jan4_list"] == "no"]
adds_present = [r for r in pr if r["kind"] == "add" and r["on_jan4_list"] == "yes"]
print("### Adds with no line on the list\n")
print("| PR | lines | amount |")
print("|---|---|---|")
tot_add = 0.0
board = 0.0
for p in ("506", "500", "562", "517"):
    rows = [r for r in adds_missing if r["pr"] == p]
    s = sum(f(r["ext_usd"]) for r in rows)
    b = sum(f(r["ext_usd"]) for r in rows if r["id"] == "A30")
    board += b
    tot_add += s
    note = f" (of which the scan controller board, counted separately in budget.md: ${b:,.2f})" if b else ""
    print(f"| {p} | {len(rows)} | ${s:,.2f}{note} |")
print(f"| **all four** | **{len(adds_missing)}** | **${tot_add:,.2f}** (${tot_add - board:,.2f} without the board) |")
later_adds = [r for r in adds_missing if r["group"] in ("later", "wait")]
s_later = sum(f(r["ext_usd"]) for r in later_adds)
print(f"\nOf these, {len(later_adds)} lines (${s_later:,.2f}) are in a PR's own 'later' or 'wait' group and are not "
      f"needed on Jan 4; the rest, ${tot_add - board - s_later:,.2f}, are 'now' or 'soon'.")

print("\n### List lines a PR's decision replaces, cuts or moves to later\n")
print("| list line | row | vendor and part | extended | PR | decision |")
print("|---|---|---|---|---|---|")
seen = {}
check = []
for d in pr:
    if d["kind"] != "decision":
        continue
    kind = d["group"]             # decision rows: id = the BOM row or row key, replaces = the cut's name, group = the action
    idv = d["id"]
    for r in lines_for(idv):
        key = r["_line"]
        if kind in ("qty", "trim"):
            check.append((r, d))
            continue
        if kind not in ("drop", "later", "lab", "sub"):
            continue
        seen.setdefault(key, (r, []))[1].append((d["pr"], kind))
tot_cut = 0.0
dup = 0.0
for key in sorted(seen):
    r, ds = seen[key]
    tot_cut += r["_ext"]
    if len({p for p, _ in ds}) > 1:
        dup += r["_ext"]
    print(f"| {key} | {r['row']} | {r['vendor']} {r['part_number'][:36]} | ${r['_ext']:,.2f} | "
          f"{', '.join(sorted({p for p, _ in ds}))} | {', '.join(sorted({k for _, k in ds}))} |")
print(f"| **{len(seen)} lines** | | | **${tot_cut:,.2f}** | | |")
print(f"\n${dup:,.2f} of that is on lines two PRs both cut (counted once here; each PR counts it for itself).")
if check:
    print("\nQuantity changes to check by hand (not in the total above):\n")
    done = set()
    for r, d in check:
        k = (r["_line"], d["pr"])
        if k in done:
            continue
        done.add(k)
        print(f"- line {r['_line']} ({r['row']}, {r['vendor']} {r['part_number'][:30]}, qty {r['qty']}, ${r['_ext']:,.2f}): "
              f"PR {d['pr']} changes the quantity")

# Quantity changes, worked by hand from each PR's decision (the new quantity) and the list line's unit price:
QTY = [
    (243, "argon cylinders: one, not two, until the industrial hygienist allows a manifold (PRs 562 and 517)", 1),
    (274, "plug lockouts: one, not two (PR 506: Facilities' lockable disconnect locks the laser)", 1),
    (39, "2-1/2 in. bar for the light-port blocks: 3 in., not 7 (PR 517)", 3),
]
by_line = {r["_line"]: r for r in jan4}
tot_qty = 0.0
print("\nWorked by hand from the decisions' new quantities:\n")
qty_rows = []
for line, why, newq in QTY:
    r = by_line[line]
    save = (f(r["qty"]) - newq) * f(r["price_each_usd"])
    tot_qty += save
    qty_rows.append(dict(line=line, why=why, saves=round(save, 2)))
    print(f"- line {line}: {why}: saves ${save:,.2f}")
print(f"- **quantity changes together: ${tot_qty:,.2f}**")

net = tot_add - board - tot_cut - tot_qty
print("\n### Net\n")
print(f"- adds not on the list, without the board: +${tot_add - board:,.2f}")
print(f"- list lines the PRs replace or cut: -${tot_cut:,.2f}")
print(f"- quantity changes: -${tot_qty:,.2f}")
print(f"- **net change to the list's total: {'+' if net >= 0 else '-'}${abs(net):,.2f}**")
if len(sys.argv) > 3:
    json.dump(dict(adds_missing_usd=round(tot_add, 2), board_usd=round(board, 2), adds_later_or_wait_usd=round(s_later, 2),
                   adds_now_or_soon_usd=round(tot_add - board - s_later, 2), cut_lines_usd=round(tot_cut, 2),
                   cut_lines=sorted(seen), cut_by_two_prs_usd=round(dup, 2), qty_changes=qty_rows,
                   qty_changes_usd=round(tot_qty, 2), net_usd=round(net, 2)),
              open(sys.argv[3], "w"), indent=1)
print("\nThis is not a merge: where two PRs change the same row differently, or PR 294 has changed it since, a person "
      "has to choose. It shows the order of size, and that the PRs' cuts and adds roughly pay for each other only "
      "if the bench and second-cylinder cuts are taken.")
