"""Audit 8: does the Jan 4 list rebuild from its own inputs, and how would this audit's change file merge into it?

    python3 merge_test.py <repo root> out/jan4-changes-audit8.csv > out/merge-test.md

Copies the text inputs under desktop-lpbf/fast-track and desktop-lpbf/pareto (csv, json, py, md, yaml, txt; no media
or CAD, and not this audit's folder) to a temporary folder and works only there:

1. runs the list's builder (shop/jan4_list.py) unchanged in the copy and compares what it writes with the committed
   shop/out/jan4.csv;
2. puts the audit's change file in the copy as a fourth reviewer's file, changes the one line of the copy's builder
   that names the reviewers, runs it again, and counts how each row was taken.

Nothing in the repo is written. This is a test of the committed list against its own inputs and of the change
file's format, not a check of the list's content. Standard library only.
"""
import csv
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter

REPO = pathlib.Path(sys.argv[1]).resolve()
CHANGES = pathlib.Path(sys.argv[2]).resolve()
KEEP = {".csv", ".json", ".py", ".md", ".yaml", ".yml", ".txt"}


def ignore(folder, names):
    out = []
    for n in names:
        p = pathlib.Path(folder) / n
        if p.is_dir():
            if n in ("audit-dec26", "__pycache__", ".git"):
                out.append(n)
        elif p.suffix.lower() not in KEEP:
            out.append(n)
    return out


def ext(r):
    try:
        return float(r["qty"] or 0) * float(r["price_each_usd"] or 0)
    except ValueError:
        return 0.0


def buy(rows):
    return [r for r in rows if r["priority"][:1] in "1234"]


def read(p):
    return list(csv.DictReader(open(p, newline="", encoding="utf-8")))


with tempfile.TemporaryDirectory(prefix="audit8-merge-") as tmp:
    tmp = pathlib.Path(tmp)
    for sub in ("fast-track", "pareto"):
        shutil.copytree(REPO / "desktop-lpbf" / sub, tmp / sub, ignore=ignore)
    ft = tmp / "fast-track"
    committed = read(ft / "shop/out/jan4.csv")
    r0 = subprocess.run([sys.executable, "shop/jan4_list.py", "."], cwd=ft, capture_output=True, text=True)
    if r0.returncode:
        print("The builder did not run in the copy:\n\n```\n" + r0.stderr[-1500:] + "\n```")
        sys.exit(0)
    rebuilt = read(ft / "shop/out/jan4.csv")

    print("# The list rebuilt from its own inputs, and the change file merged (a scratch copy)\n")
    print("`checks/merge_test.py`: the list's builder run in a temporary copy of the branch's text files. Nothing in "
          "the repo is written.\n")
    print("## 1. The committed list against a rebuild from the committed inputs\n")
    key = lambda r: (r["vendor"], r["part_number"], r["item"][:60])
    ka, kb = Counter(key(r) for r in committed), Counter(key(r) for r in rebuilt)
    print("| | lines | lines to buy | to buy |")
    print("|---|---:|---:|---:|")
    print(f"| `shop/out/jan4.csv` as committed | {len(committed)} | {len(buy(committed))} | "
          f"${sum(ext(r) for r in buy(committed)):,.2f} |")
    print(f"| rebuilt in the copy | {len(rebuilt)} | {len(buy(rebuilt))} | ${sum(ext(r) for r in buy(rebuilt)):,.2f} |")
    only_a = [r for r in committed if key(r) not in kb]
    only_b = [r for r in rebuilt if key(r) not in ka]
    if not only_a and not only_b:
        print("\nSame lines in both.")
    for name, rows in (("Only on the committed list", only_a), ("Only on the rebuilt list", only_b)):
        if rows:
            print(f"\n{name}:\n")
            print("| priority | row | vendor | part | qty | each | note (start) |")
            print("|---|---|---|---|---:|---:|---|")
            for r in rows:
                print(f"| {r['priority']} | {r['row']} | {r['vendor']} | {r['part_number'][:50]} | {r['qty']} | "
                      f"${r['price_each_usd']} | {r['note'][:90]} |")
    da, db = {key(r): r for r in committed}, {key(r): r for r in rebuilt}
    cells = ("priority", "row", "qty", "price_each_usd", "need_by", "need_for")
    diff = [(k, [c for c in cells if da[k][c] != db[k][c]]) for k in da if k in db]
    diff = [(k, c) for k, c in diff if c]
    print(f"\nLines on both whose priority, row, quantity, price or need-by differ: {len(diff)}"
          + (": " + "; ".join(f"{da[k]['row']} ({', '.join(c)})" for k, c in diff[:8]) if diff else "") + ".")

    print("\n## 2. This audit's change file, merged as a fourth reviewer's file\n")
    shutil.copy(CHANGES, ft / "shop/jan4-changes/audit8.csv")
    src = (ft / "shop/jan4_list.py").read_text(encoding="utf-8")
    new, n = re.subn(r'^REVIEWERS = \("optics", "power", "cooling"\)$',
                     'REVIEWERS = ("optics", "power", "cooling", "audit8")', src, flags=re.M)
    if n != 1:
        print("The copy's builder no longer names its reviewers on one line; the merge was not tried.")
        sys.exit(0)
    (ft / "shop/jan4_list.py").write_text(new, encoding="utf-8")
    r1 = subprocess.run([sys.executable, "shop/jan4_list.py", "."], cwd=ft, capture_output=True, text=True)
    if r1.returncode:
        print("The builder stopped on the change file:\n\n```\n" + r1.stderr[-1500:] + "\n```")
        sys.exit(0)
    merged = read(ft / "shop/out/jan4.csv")
    mine = read(CHANGES)
    seen = [x for x in json.load(open(ft / "shop/out/jan4-totals.json"))["merged"] if x["reviewer"] == "audit8"]
    print(f"The builder read all {len(seen)} of the file's {len(mine)} rows without an error.\n")
    c = Counter((x["action"], bool(x["targets"])) for x in seen)
    print("| the builder's reading of the row | found its line | rows |")
    print("|---|---|---:|")
    for (act, hit), n in sorted(c.items()):
        print(f"| {act} | {'yes' if hit else 'no: added as a new line'} | {n} |")
    loose, cond = [], []
    for x in seen:
        if x["targets"] or x["action"] == "ADD":
            continue
        r = mine[x["line"] - 2]
        m = re.search(r"\(list line (\d+)", r["note"])
        if m:
            loose.append((int(m.group(1)), x["action"], r["row"], r["part_number"][:40]))
        else:           # a conditional add: it names no list line, and is meant to become a new conditional line
            got = [g for g in merged if g["row"] == r["row"] and g["part_number"] == r["part_number"]]
            cond.append((r["row"], r["part_number"][:40], got[0]["priority"] if got else "not found"))
    took = sum(n for (a, hit), n in c.items() if hit)
    adds = sum(n for (a, hit), n in c.items() if a == "ADD")
    in_total = sum(1 for row, part, pr in cond if pr[:1] in "1234")
    print(f"\n{took} rows changed the line they name; {adds} are adds and became new lines, as meant; {len(cond)} are "
          f"conditional adds (ONLY IF rows that name no list line) and became new lines too, {in_total} of them "
          f"counted in the total to buy; {len(loose)} name a line the builder does not take as a target, so it "
          "added them as new lines beside the old one. Those need a hand edit:\n")
    print("| list line | read as | row | part |")
    print("|---:|---|---|---|")
    for ln, act, row, part in sorted(loose):
        print(f"| {ln} | {act} | {row} | {part} |")
    print("\nThe conditional adds, and the priority the builder gave each:\n")
    print("| row | part | priority on the merged list |")
    print("|---|---|---|")
    for row, part, pr in sorted(cond):
        print(f"| {row} | {part} | {pr} |")
    print("\nThe builder takes a change only on a line that comes from the cap plan and that it can find by a BOM "
          "id (B0000), an add id (A00) or the row and part number. A line that another reviewer's file added (its "
          "row says 'new'), an alternative ('alt'), or a line that is no longer on the rebuilt list is not a "
          "target.\n")
    print("| | lines | lines to buy | to buy |")
    print("|---|---:|---:|---:|")
    print(f"| rebuilt, before this file | {len(rebuilt)} | {len(buy(rebuilt))} | ${sum(ext(r) for r in buy(rebuilt)):,.2f} |")
    print(f"| with this file merged as it stands (the {len(loose)} loose rows doubled) | {len(merged)} | "
          f"{len(buy(merged))} | ${sum(ext(r) for r in buy(merged)):,.2f} |")
