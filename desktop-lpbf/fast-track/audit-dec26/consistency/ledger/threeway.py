#!/usr/bin/env python3
"""Row-and-field three-way comparison of FT-1's keyed ledgers across PR 294 and the open PR branches.

For each ledger and each branch: base = the merge base with PR 294 (499a3a4). For every row (by its id column)
and every field, classify:
  branch-only   the branch changed it, PR 294 did not            -> the branch's value is the newer statement
  294-only      PR 294 changed it after the branch forked        -> PR 294's value is the newer statement
  both-same     both made the same change
  BOTH-DIFFER   both changed it, to different values             -> a person has to pick
and rows added (by the branch, by 294, or by both under one id with different content = ID COLLISION), and rows
the branch or 294 deleted. Also compares branches with each other: the same id added by two branches with
different content, and the same existing field changed by two branches to different values.

Reads the text-only worktrees in /tmp/ft/<pr> and `git show <base>:<path>`. Writes out/threeway-*.csv.
Standard library only.
"""
import csv, io, itertools, json, os, re, subprocess, sys, collections

def scrub(t):
    """Keep listing and quote numbers and amounts paid out of the output (the repo is public)."""
    t = re.sub(r"\bQ\d\d-\d{4}-\d{4}\b", "[quote no.]", str(t))
    t = re.sub(r"\b\d{12}\b", "[listing no.]", t)
    return re.sub(r"\$[\d,]+(?:\.\d+)? paid", "paid", t)


REPO = "/home/runner/work/digital-alloy-lab/digital-alloy-lab"
FT = "desktop-lpbf/fast-track/"
B294 = "499a3a404085bf0d3cb539993836958cab500517"
PRS = ["506", "500", "556", "510", "505", "504", "562", "517", "498", "508", "511", "649", "653"]
LEDGERS = {  # path -> key column(s)
    "parts.csv": ["id"],
    "budget-35k/adds.csv": ["add_id"],
    "budget-35k/decisions.csv": ["key", "match", "action"],
    "budget-35k/bought.csv": ["row"],
    "budget-35k/byu-built.csv": None,
    "cooling/parts-loop.csv": None,
    "lean/prices.csv": None,
    "shop/jan4-changes/cooling.csv": None, "shop/jan4-changes/optics.csv": None, "shop/jan4-changes/power.csv": None,
}
for a in ["bed-recoater", "electrical", "enclosure-optics", "frame", "gas-water", "monitoring-safety", "stock-services"]:
    LEDGERS[f"bom-full/lines/{a}.csv"] = ["parts_csv_id", "vendor", "part_number", "description"]
    LEDGERS[f"bom-full/lines/{a}-holes.csv"] = ["parts_csv_id", "vendor", "part_number", "description"]


def sh(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True)


def load_text(txt, keycols):
    rows = list(csv.DictReader(io.StringIO(txt)))
    if not rows:
        return {}, []
    cols = list(rows[0].keys())
    if keycols is None:
        keycols = [cols[0]]
    out = collections.OrderedDict()
    for r in rows:
        k = " | ".join((r.get(c) or "").strip() for c in keycols)
        n = 2
        k0 = k
        while k in out:   # duplicate key inside one file
            k = f"{k0} #dup{n}"
            n += 1
        out[k] = r
    return out, cols


def at(commit, path, keycols):
    r = sh("show", f"{commit}:{FT}{path}")
    if r.returncode:
        return None, []
    return load_text(r.stdout, keycols)


def wt(pr, path, keycols):
    p = f"/tmp/ft/{pr}/{FT}{path}"
    if not os.path.exists(p):
        return None, []
    return load_text(open(p, newline="").read(), keycols)


def main():
    outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(outdir, exist_ok=True)
    head = {pr: sh("rev-parse", "--short=7", f"HEAD").stdout.strip() for pr in []}
    rows_out = []
    adds = collections.defaultdict(dict)       # (ledger, key) -> {pr: row}
    changes = collections.defaultdict(dict)    # (ledger, key, field) -> {pr: value}
    for path, keycols in LEDGERS.items():
        cur, cols294 = wt("294", path, keycols)
        for pr in PRS:
            br, cols = wt(pr, path, keycols)
            mb = subprocess.run(["git", "-C", REPO, "merge-base", B294, subprocess.run(
                ["git", "-C", f"/tmp/ft/{pr}", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()],
                capture_output=True, text=True).stdout.strip()
            base, _ = at(mb, path, keycols)
            if br is None and cur is None:
                continue
            base = base or {}
            brd = br or {}
            curd = cur or {}
            if br is None and base:
                rows_out.append([path, pr, mb[:7], "(file)", "", "FILE-DELETED-ON-BRANCH", "", "", ""])
                continue
            for k in list(dict.fromkeys(list(base) + list(brd) + list(curd))):
                b, x, c = base.get(k), brd.get(k), curd.get(k)
                if b is None and x is not None and c is None:
                    rows_out.append([path, pr, mb[:7], k, "", "added-by-branch", "", json.dumps(x)[:400], ""])
                    adds[(path, k)][pr] = x
                elif b is None and x is None and c is not None:
                    continue  # added on 294 after the fork: nothing to say about this branch
                elif b is None and x is not None and c is not None:
                    if x != c:
                        diff = [f for f in set(x) | set(c) if (x.get(f) or "") != (c.get(f) or "")]
                        rows_out.append([path, pr, mb[:7], k, ",".join(sorted(diff)), "ID-COLLISION-with-294", "",
                                         json.dumps({f: x.get(f) for f in diff})[:400],
                                         json.dumps({f: c.get(f) for f in diff})[:400]])
                elif b is not None and x is None and c is not None:
                    rows_out.append([path, pr, mb[:7], k, "", "deleted-by-branch", json.dumps(b)[:200], "", ""])
                elif b is not None and x is not None and c is None:
                    if x != b:
                        rows_out.append([path, pr, mb[:7], k, "", "MODIFIED-on-branch-DELETED-on-294", "", "", ""])
                elif b is not None and x is not None and c is not None:
                    for f in dict.fromkeys(list(b) + list(x) + list(c)):
                        bv, xv, cv = (b.get(f) or ""), (x.get(f) or ""), (c.get(f) or "")
                        if xv == bv and cv == bv:
                            continue
                        if xv != bv and cv == bv:
                            kind = "branch-only"
                            changes[(path, k, f)][pr] = xv
                        elif xv == bv and cv != bv:
                            kind = "294-only"
                        elif xv == cv:
                            kind = "both-same"
                        else:
                            kind = "BOTH-DIFFER"
                            changes[(path, k, f)][pr] = xv
                        rows_out.append([path, pr, mb[:7], k, f, kind, bv[:300], xv[:300], cv[:300]])
    w = csv.writer(open(os.path.join(outdir, "threeway-fields.csv"), "w", newline=""))
    w.writerow(["ledger", "pr", "merge_base", "row", "field", "kind", "base", "branch", "pr294"])
    w.writerows([[scrub(c) for c in r] for r in rows_out])
    # branch against branch
    bb = []
    for (path, k), d in adds.items():
        prs = sorted(d)
        for a, b in itertools.combinations(prs, 2):
            if d[a] != d[b]:
                diff = sorted(f for f in set(d[a]) | set(d[b]) if (d[a].get(f) or "") != (d[b].get(f) or ""))
                bb.append([path, k, "", "SAME-ID-ADDED-BY-TWO-BRANCHES", a, json.dumps({f: d[a].get(f) for f in diff})[:500],
                           b, json.dumps({f: d[b].get(f) for f in diff})[:500]])
    for (path, k, f), d in changes.items():
        prs = sorted(d)
        for a, b in itertools.combinations(prs, 2):
            if d[a] != d[b]:
                bb.append([path, k, f, "SAME-FIELD-CHANGED-BY-TWO-BRANCHES", a, d[a][:500], b, d[b][:500]])
    w = csv.writer(open(os.path.join(outdir, "threeway-branch-vs-branch.csv"), "w", newline=""))
    w.writerow(["ledger", "row", "field", "kind", "pr_a", "value_a", "pr_b", "value_b"])
    w.writerows([[scrub(c) for c in r] for r in bb])
    c = collections.Counter((r[0], r[5]) for r in rows_out)
    for (p, kind), n in sorted(c.items()):
        print(f"{p:45s} {kind:36s} {n}")
    print("branch-vs-branch:", collections.Counter((r[0], r[3]) for r in bb))


if __name__ == "__main__":
    main()
