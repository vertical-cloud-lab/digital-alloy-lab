"""The design-of-record table checked against git: does each cited commit exist on the named branch, and does it
touch the named file?

    python3 -I dor_integrity.py <repo> <design-of-record.csv> > dor_integrity.txt

For each row: the PR numbers named in its branch column give the heads (the audited heads, listed below); every
8-or-more and 7-hex token in its commit column is resolved; every path-like token in its file column (relative to
desktop-lpbf/fast-track/) is looked up on those heads. A commit is "on the branch" if it is an ancestor of one of
the row's heads, and "touches" a file if `git log <head> -- <file>` lists it. Rows naming no branch are skipped.
Written by the retry run as a check on the table, not on the design.
"""
import csv
import re
import subprocess
import sys

repo, path = sys.argv[1:3]
HEADS = {"294": "499a3a40", "506": "2837a3a2", "500": "7fdcf988", "556": "6b4855a3", "510": "bda5bdc4",
         "505": "59cf1d81", "504": "cf54bf05", "562": "85ab4559", "517": "43957418", "498": "fe653ccd",
         "508": "c7437d4a", "511": "cc3a0340", "649": "24ce2057", "653": "43c39a4e"}
BASE = "desktop-lpbf/fast-track/"


def git(*a):
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def full(sha):
    rc, out = git("rev-parse", "--verify", "--quiet", sha + "^{commit}")
    return out if rc == 0 else None


def exists(head, f):
    rc, _ = git("cat-file", "-e", f"{head}:{f}")
    return rc == 0


rows = list(csv.DictReader(open(path)))
problems, checked = [], 0
for i, r in enumerate(rows, 2):
    prs = re.findall(r"PR (\d{3})", r["branch"]) or (["294"] if "every head" in r["branch"] else [])
    heads = [HEADS[p] for p in prs if p in HEADS]
    if not heads:
        continue
    shas = re.findall(r"\b[0-9a-f]{7,40}\b", r["commit"])
    files = []
    for tok in re.split(r"[;,]| and | against |->", r["file"]):
        tok = tok.strip().split(" ")[0].strip("`'\"()")
        if "/" in tok or re.search(r"\.(py|md|csv|json)$", tok):
            if "*" in tok or tok.startswith("("):
                continue
            files.append(tok)
    for s in shas:
        checked += 1
        f = full(s)
        if not f:
            problems.append(f"row {i} ({r['topic'][:50]}): commit {s} not found")
            continue
        on = [h for h in heads if git("merge-base", "--is-ancestor", f, h)[0] == 0]
        if not on:
            problems.append(f"row {i} ({r['topic'][:50]}): commit {s} is on none of PR {', '.join(prs)}'s heads")
    for fl in files:
        p = fl[3:] if fl.startswith("../") else fl
        cands = [("desktop-lpbf/" + p) if fl.startswith("../") else (BASE + p)]
        if p.endswith("/"):
            cands = [c.rstrip("/") for c in cands]
        found = [h for h in heads for c in cands if exists(h, c)]
        checked += 1
        if not found:
            problems.append(f"row {i} ({r['topic'][:50]}): file {fl} not found on PR {', '.join(prs)}'s heads")
            continue
        # does any cited commit touch it?
        if shas:
            touch = False
            for s in shas:
                f = full(s)
                if not f:
                    continue
                for h in heads:
                    rc, out = git("log", "--format=%H", h, "--", cands[0])
                    if f in out.split():
                        touch = True
                        break
                if touch:
                    break
            if not touch:
                problems.append(f"row {i} ({r['topic'][:50]}): none of {', '.join(shas)} touches {fl} (may be a "
                                f"commit for another file in the same row)")
print(f"{len(rows)} rows; {checked} commit and file references checked")
print(f"{len(problems)} notes:")
for p in problems:
    print("  " + p)
