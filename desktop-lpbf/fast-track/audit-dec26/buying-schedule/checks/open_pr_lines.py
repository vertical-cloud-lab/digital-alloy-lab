"""Audit 8: which purchase lines and cuts on the open FT-1 PRs never reached the Jan 4 list.

For each open PR that changes the cap plan (budget-35k/adds.csv and decisions.csv), list every add and decision that
differs from the PR's merge base with PR 294, then look for it in shop/out/jan4.csv at PR 294's head two ways:
by part number (plain text search over the whole line) and by the add's id in the list's `row` column.

    python3 open_pr_lines.py <repo checkout with the branches fetched> <out csv>

Reads git objects only; writes one CSV. Standard library only.
"""
import csv
import io
import re
import subprocess
import sys

REPO, OUT = sys.argv[1], sys.argv[2]
HEAD = "499a3a4"                       # PR 294's head
BASE = "169c14bc"                      # the merge base of PRs 506, 500, 562 and 517 with PR 294
PRS = {"506": "origin/claude/ft1-wiring-gas-20261217", "500": "origin/claude/ft1-install-power-gaps-20261217",
       "562": "origin/claude/build-modules-20261217", "517": "origin/claude/ft1-gas-powder-order-gaps-20261217"}
ADDS = "desktop-lpbf/fast-track/budget-35k/adds.csv"
DECS = "desktop-lpbf/fast-track/budget-35k/decisions.csv"
LIST = "desktop-lpbf/fast-track/shop/out/jan4.csv"


def show(ref, path):
    r = subprocess.run(["git", "-C", REPO, "show", f"{ref}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def rows(ref, path):
    return list(csv.DictReader(io.StringIO(show(ref, path))))


jan4_text = show(HEAD, LIST)
jan4 = list(csv.DictReader(io.StringIO(jan4_text)))
base_adds = {r["add_id"]: r for r in rows(BASE, ADDS)}
base_decs = {(r["cut"], r["key"]): r for r in rows(BASE, DECS)}
head_adds = {r["add_id"]: r for r in rows(HEAD, ADDS)}


def find_part(part):
    """List line numbers (file lines, header = 1) whose text holds this part number."""
    part = part.strip()
    if len(part) < 4:
        return []
    return [i for i, r in enumerate(jan4, start=2) if part.lower() in ",".join(r.values()).lower()]


out = []
for pr, ref in PRS.items():
    for r in rows(ref, ADDS):
        if r["add_id"] in base_adds and base_adds[r["add_id"]] == r:
            continue
        part = r["part_number"]
        # a part cell can hold "X or Y" or a description: try each token that looks like a part number
        toks = [t for t in re.split(r"[\s,;()]+", part) if re.search(r"\d", t) and len(t) >= 5] or [part]
        hits = sorted({h for t in toks for h in find_part(t)})
        same_id_on_294 = head_adds.get(r["add_id"])
        out.append(dict(pr=pr, kind="add", id=r["add_id"], replaces=r["replaces"], group=r["group"], vendor=r["vendor"],
                        part_number=part, qty=r["qty"], unit_usd=r["unit_usd"], ext_usd=r["ext_usd"], item=r["item"],
                        on_jan4_list_lines=" ".join(map(str, hits)),
                        on_jan4_list="yes" if hits else "no",
                        same_add_id_on_pr294=(same_id_on_294["item"][:80] if same_id_on_294 else ""),
                        notes=r["notes"]))
    for r in rows(ref, DECS):
        k = (r["cut"], r["key"])
        if k in base_decs and base_decs[k] == r:
            continue
        out.append(dict(pr=pr, kind="decision", id=r["key"], replaces=r["cut"], group=r["action"], vendor="",
                        part_number="", qty=r.get("new_qty", ""), unit_usd="", ext_usd=r.get("later_usd", ""),
                        item=r["gives_up"], on_jan4_list_lines="", on_jan4_list="",
                        same_add_id_on_pr294="", notes=(r.get("when", "") + " || " + r.get("evidence", ""))))
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)

adds = [o for o in out if o["kind"] == "add"]
print(f"{len(adds)} adds on the four PRs differ from their base; "
      f"{sum(o['on_jan4_list'] == 'no' for o in adds)} have no line on the Jan 4 list by part number")
for pr in PRS:
    a = [o for o in adds if o["pr"] == pr]
    miss = [o for o in a if o["on_jan4_list"] == "no"]
    tot = sum(float(o["ext_usd"] or 0) for o in miss)
    print(f"PR {pr}: {len(a)} adds, {len(miss)} not on the list (${tot:,.2f}); "
          f"{sum(bool(o['same_add_id_on_pr294']) for o in a)} reuse an add id that PR 294 gives to something else")
    for o in a:
        print(f"   {o['id']:>4} {o['on_jan4_list']:3} lines[{o['on_jan4_list_lines'][:14]:14}] ${float(o['ext_usd'] or 0):8.2f} "
              f"{o['group'][:5]:5} {o['vendor'][:16]:16} {o['part_number'][:24]:24} {o['item'][:70]}"
              + (f"  << id clash: PR 294's {o['id']} = {o['same_add_id_on_pr294'][:40]}" if o['same_add_id_on_pr294'] else ""))
