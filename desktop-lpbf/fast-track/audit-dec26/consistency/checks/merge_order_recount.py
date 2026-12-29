"""A second count of the merge order's conflicts, by a different method from merge/chain_merge.py.

    python3 -I merge_order_recount.py <repo> > merge_order_recount.txt

For each step of the order, the conflicted files of `git merge-tree --write-tree --name-only` of the accumulated
commit and the PR's head. The accumulated commit is then built with `-X theirs`: every conflicting hunk takes the
PR's side, and every non-conflicting change of both sides is kept (chain_merge.py instead union-merges hand-kept
files and takes the PR's side only for generated ones). So the counts can differ after the first conflicted step;
what has to agree is which steps are clean and which files conflict. Also: each PR merged alone into PR 294's
head, which depends on no resolution policy. Objects only (git commit-tree): no ref, no worktree, nothing pushed.
Written by the retry run.
"""
import subprocess
import sys

repo = sys.argv[1]
BASE = "499a3a404085bf0d3cb539993836958cab500517"
ORDER = ["649", "653", "504", "508", "511", "498", "505", "510", "556", "562", "506", "500", "517"]
HEADS = {"506": "2837a3a2", "500": "7fdcf988", "556": "6b4855a3", "510": "bda5bdc4", "505": "59cf1d81",
         "504": "cf54bf05", "562": "85ab4559", "517": "43957418", "498": "fe653ccd", "508": "c7437d4a",
         "511": "cc3a0340", "649": "24ce2057", "653": "43c39a4e"}
FT = "desktop-lpbf/fast-track/"
# which files a script in the repo writes: the same classification as merge/chain_merge.py's GENERATED list (paths
# or prefixes under fast-track/), copied so that the hand-resolved files can be compared step by step
GENERATED = ["bom-full/bom-full.csv", "bom-full/by-subassembly.csv", "bom-full/cart-by-vendor.csv",
             "bom-full/reconcile.csv", "bom-full/out/", "bom-full/README.md", "bom-full/by-subassembly.md",
             "bom-full/cart-by-vendor.md", "bom-full/reconcile.md", "bom-full/holes.md", "bom-full/order-rows.csv",
             "bom-full/order-rows.md", "budget-35k/out/", "shop/order-now.md", "shop/out/order-now.csv", "shop/out/jan4",
             "control/io-list.csv", "control/power-budget.csv", "control/diagrams/", "fab/out/", "fab/drawings/"]
NOT_GENERATED = {"control/diagrams/draw.py"}


def generated(f):
    r = f.replace(FT, "")
    return r not in NOT_GENERATED and any(r == g or (g.endswith("/") and r.startswith(g)) or
                                          (not g.endswith("/") and r.startswith(g) and g.endswith("jan4")) for g in GENERATED)


def git(*a, check=False):
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)
    if check and r.returncode not in (0, 1):
        raise SystemExit(f"git {' '.join(a)} failed: {r.stderr}")
    return r.returncode, r.stdout


def conflicts(a, b):
    rc, out = git("merge-tree", "--write-tree", "--name-only", "--no-messages", a, b, check=True)
    lines = out.strip().split("\n")
    return [l for l in lines[1:] if l.strip()]


print("Each PR merged alone into PR 294's head (499a3a4):")
alone = {}
for pr in ORDER:
    c = conflicts(BASE, HEADS[pr])
    alone[pr] = c
    print(f"  PR {pr}: {len(c)} conflicted files" + (": " + ", ".join(f.replace(FT, '') for f in c[:6]) + (" ..." if len(c) > 6 else "") if c else ""))
print()
print("Chained in the order " + " -> ".join(ORDER) + " (conflicts listed, then resolved with -X theirs):")
acc = BASE
total = 0
hand_total = []
for i, pr in enumerate(ORDER, 1):
    c = conflicts(acc, HEADS[pr])
    total += len(c)
    shown = ", ".join(f.replace(FT, "") for f in c[:8]) + (" ..." if len(c) > 8 else "")
    hand = [f.replace(FT, "") for f in c if not generated(f)]
    hand_total.append(len(hand))
    print(f"  step {i:2d} PR {pr}: {len(c):2d} conflicted files, {len(hand)} by hand" + (f": {', '.join(hand)}" if hand else ""))
    rc, out = git("merge-tree", "--write-tree", "-X", "theirs", "--no-messages", acc, HEADS[pr], check=True)
    tree = out.strip().split("\n")[0]
    rc, out = git("commit-tree", tree, "-p", acc, "-p", HEADS[pr], "-m", f"recount step {i}: PR {pr} (never pushed)")
    acc = out.strip()
print(f"  total: {total} conflicted file instances, {sum(hand_total)} of them in files a person resolves; final scratch "
      f"commit {acc[:8]} (local objects only)")
