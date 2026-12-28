#!/usr/bin/env python3
"""Trial-merge FT-1's open PRs onto PR 294, one after another, without a worktree and without pushing.

    python3 chain_merge.py --order 649,653,504,... [--tag name] [--out DIR]

For each step: `git merge-tree --write-tree` of the accumulated commit and the PR's head, the conflicted files,
the conflict hunks in each (counted from the markers git writes), and the file's class:
  generated   a script in the repo rewrites it (the generator is named); resolved here by taking the PR's side,
              to be rerun after the last merge
  hand        a hand-maintained ledger or text; resolved here with `git merge-file --union` (both sides' lines)
  code        a script both sides edited; also union-merged here, and flagged for a person
The step's result is committed with `git commit-tree` (objects only; no ref, no worktree, nothing pushed).
Writes <out>/chain-<tag>.json and prints a table. Standard library only.
"""
import argparse, json, os, subprocess, sys, tempfile

REPO = os.environ.get("FT1_REPO", "/home/runner/work/digital-alloy-lab/digital-alloy-lab")
BASE = "499a3a404085bf0d3cb539993836958cab500517"   # PR 294's head
HEADS = {  # PR -> branch head audited
    "506": "2837a3a", "500": "7fdcf98", "556": "6b4855a", "510": "bda5bdc", "505": "59cf1d8", "504": "cf54bf0",
    "562": "85ab455", "517": "4395741", "498": "fe653cc", "508": "c7437d4", "511": "cc3a034", "649": "24ce205",
    "653": "43c39a4",
}
FT = "desktop-lpbf/fast-track/"
GENERATED = [  # (path or prefix under fast-track, generator)
    ("bom-full/bom-full.csv", "bom-full/bom_full.py"), ("bom-full/by-subassembly.csv", "bom-full/bom_full.py"),
    ("bom-full/cart-by-vendor.csv", "bom-full/bom_full.py"), ("bom-full/reconcile.csv", "bom-full/reconcile.py"),
    ("bom-full/out/line-audit.csv", "bom-full/bom_full.py"), ("bom-full/out/line-values.csv", "bom-full/bom_full.py"),
    ("bom-full/out/summary.json", "bom-full/bom_full.py"), ("bom-full/out/reconcile-summary.json", "bom-full/reconcile.py"),
    ("bom-full/README.md", "bom-full/report.py"), ("bom-full/by-subassembly.md", "bom-full/report.py"),
    ("bom-full/cart-by-vendor.md", "bom-full/report.py"), ("bom-full/reconcile.md", "bom-full/report.py"),
    ("bom-full/holes.md", "bom-full/report.py"),
    ("bom-full/order-rows.csv", "bom-full/orders.py"), ("bom-full/order-rows.md", "bom-full/orders.py"),
    ("bom-full/out/orders-summary.json", "bom-full/orders.py"),
    ("budget-35k/out/", "budget-35k/budget.py"),
    ("shop/order-now.md", "shop/order_list.py, then budget-35k/budget.py (rewrites its cap section)"),
    ("shop/out/order-now.csv", "shop/order_list.py"),
    ("shop/out/jan4", "shop/jan4_list.py, shop/jan4_summary.py"),
    ("control/io-list.csv", "control/make_tables.py"), ("control/power-budget.csv", "control/make_tables.py"),
    ("control/diagrams/", "control/diagrams/draw.py"),
    ("fab/out/", "fab/ scripts (parts.py, cam.py, setup_sheets.py, tables.py)"),
    ("fab/drawings/", "fab/drawings.py"),
]
NOT_GENERATED = {"control/diagrams/draw.py"}
PART_GENERATED = {"budget-35k/README.md": "hand text, with tables between BEGIN/END markers rewritten by budget-35k/budget.py"}


def git(*a, inp=None, check=True, env=None):
    r = subprocess.run(["git", "-C", REPO, *a], input=inp, capture_output=True, text=True, env=env)
    if check and r.returncode not in (0,):
        raise RuntimeError(f"git {' '.join(a)}: {r.stderr}")
    return r


def classify(path):
    p = path[len(FT):] if path.startswith(FT) else path
    for pre, gen in GENERATED:
        if p in NOT_GENERATED:
            break
        if p == pre or (pre.endswith("/") and p.startswith(pre)) or (pre.endswith("jan4") and p.startswith(pre)):
            return "generated", gen
    if p in PART_GENERATED:
        return "hand+generated", PART_GENERATED[p]
    if p.endswith(".py"):
        return "code", ""
    return "hand", ""


def blob(oid):
    return subprocess.run(["git", "-C", REPO, "cat-file", "blob", oid], capture_output=True).stdout


def step(cur, head):
    """Merge head into cur. Returns (new_commit, info)."""
    r = git("merge-tree", "--write-tree", "--messages", cur, head, check=False)
    out = r.stdout.split("\n")
    tree = out[0].strip()
    stages = {}  # path -> {stage: (mode, oid)}
    i = 1
    while i < len(out) and out[i].strip():
        meta, path = out[i].split("\t", 1)
        mode, oid, st = meta.split()
        stages.setdefault(path, {})[int(st)] = (mode, oid)
        i += 1
    messages = [l for l in out[i + 1:] if l.strip()]
    files = []
    env = dict(os.environ)
    with tempfile.TemporaryDirectory() as td:
        env["GIT_INDEX_FILE"] = os.path.join(td, "index")
        git("read-tree", tree, env=env)
        for path, st in sorted(stages.items()):
            kind, gen = classify(path)
            merged = blob(subprocess.run(["git", "-C", REPO, "rev-parse", f"{tree}:{path}"], capture_output=True,
                                         text=True).stdout.strip()) if True else b""
            hunks = merged.count(b"\n<<<<<<< ") + (1 if merged.startswith(b"<<<<<<< ") else 0)
            how = ""
            if kind == "generated":
                pick = st.get(3) or st.get(2)
                new_oid, mode = pick[1], pick[0]
                how = "took the PR's side; rerun the generator"
            else:
                if 2 in st and 3 in st:
                    fs = []
                    for k in (2, 1, 3):
                        fn = os.path.join(td, f"s{k}")
                        open(fn, "wb").write(blob(st[k][1]) if k in st else b"")
                        fs.append(fn)
                    u = subprocess.run(["git", "merge-file", "-p", "--union", *fs], capture_output=True)
                    new_oid = subprocess.run(["git", "-C", REPO, "hash-object", "-w", "--stdin"], input=u.stdout,
                                             capture_output=True).stdout.decode().strip()
                    mode = st[2][0]
                    how = "union (both sides' lines)"
                else:
                    pick = st.get(3) or st.get(2)
                    new_oid, mode = pick[1], pick[0]
                    how = "one side deleted it; kept the surviving side"
            git("update-index", "--add", "--cacheinfo", f"{mode},{new_oid},{path}", env=env)
            files.append({"path": path, "class": kind, "generator": gen, "hunks": hunks, "resolved": how,
                          "stages": sorted(st)})
        new_tree = git("write-tree", env=env).stdout.strip()
    cenv = dict(os.environ, GIT_AUTHOR_NAME="audit", GIT_AUTHOR_EMAIL="audit@invalid", GIT_COMMITTER_NAME="audit",
                GIT_COMMITTER_EMAIL="audit@invalid", GIT_AUTHOR_DATE="2026-12-28T00:00:00Z",
                GIT_COMMITTER_DATE="2026-12-28T00:00:00Z")
    c = git("commit-tree", new_tree, "-p", cur, "-p", head, "-m", f"scratch trial merge of {head[:7]} (never pushed)",
            env=cenv).stdout.strip()
    return c, {"conflicted": files, "messages": [m for m in messages if m.startswith("CONFLICT")]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--order", default="")
    ap.add_argument("--greedy", action="store_true", help="pick, at each step, the PR with the fewest hand hunks")
    ap.add_argument("--tag", default="order")
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)) + "/out")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cur = BASE
    steps = []

    def cost(info):
        h = [f for f in info["conflicted"] if f["class"] != "generated"]
        return (sum(f["hunks"] for f in h), len(h), len(info["conflicted"]))

    if a.greedy:
        left = list(HEADS)
        order = []
        while left:
            best = None
            for pr in left:
                if pr == "653" and "649" in left:
                    continue  # 653 is stacked on 649
                head = git("rev-parse", HEADS[pr]).stdout.strip()
                c, info = step(cur, head)
                k = (cost(info), int(pr))
                if best is None or k < best[0]:
                    best = (k, pr, c, info, head)
            _, pr, cur, info, head = best
            info.update({"pr": pr, "head": head[:7], "result_commit": cur})
            steps.append(info)
            left.remove(pr)
            order.append(pr)
        a.order = ",".join(order)
        print("greedy order:", a.order)
    else:
        for pr in a.order.split(","):
            head = git("rev-parse", HEADS[pr]).stdout.strip()
            cur, info = step(cur, head)
            info.update({"pr": pr, "head": head[:7], "result_commit": cur})
            steps.append(info)
    tot = {"generated": [0, 0], "hand": [0, 0], "hand+generated": [0, 0], "code": [0, 0]}
    print(f"{'PR':>4} {'files':>5} {'gen':>4} {'hand':>5} {'hand hunks':>10}  hand-resolved files")
    for s in steps:
        g = [f for f in s["conflicted"] if f["class"] == "generated"]
        h = [f for f in s["conflicted"] if f["class"] != "generated"]
        for f in s["conflicted"]:
            tot[f["class"]][0] += 1
            tot[f["class"]][1] += f["hunks"]
        print(f"{s['pr']:>4} {len(s['conflicted']):>5} {len(g):>4} {len(h):>5} {sum(f['hunks'] for f in h):>10}  "
              + ", ".join(f"{f['path'][len(FT):]}({f['hunks']})" for f in h))
    print("totals (files, hunks):", tot)
    res = {"base": BASE, "order": a.order.split(","), "steps": steps, "final_commit": cur, "totals": tot}
    json.dump(res, open(f"{a.out}/chain-{a.tag}.json", "w"), indent=1)
    print("final scratch commit:", cur)


if __name__ == "__main__":
    main()
