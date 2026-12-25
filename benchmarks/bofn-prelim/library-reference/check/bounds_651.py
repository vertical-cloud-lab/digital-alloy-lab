"""How often issue 651's optimized planners put a chosen setting on a bound of the box.

Reads 651's saved states (`../rerun-651/ckpt/k<kappa>/<planner>_s<seed>/it*.pt`, the latest
one per run) and counts, for every purchase after the 5 starting experiments, the settings the
planner chose in that purchase: all 7 for a new alloy; atomizer setting, power and speed for a
new lot of an existing alloy (every new lot in tiered screening, whose screen fixes the
composition); power and speed for a reprint. Same rule as the library runs
(`common.at_bound`, tolerance 1e-6). The saved states stop a few steps before the end of a
run (every 5 steps), so the counts cover about the first 20 purchases.

    /tmp/libref-venv/bin/python check/bounds_651.py
"""
import glob
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRELIM = HERE.parent.parent
sys.path.insert(0, str(PRELIM))
sys.path.insert(0, str(PRELIM / "rerun-651"))

import torch  # noqa: E402

TOL = 1e-6


def on_bound(v):
    return int(sum(1 for t in v if t <= TOL or t >= 1 - TOL))


def run_counts(st, tiered=False):
    builds, lots = st["builds"], st["lots"]
    seen_lot = set()
    out = []
    for j, b in enumerate(builds):
        lot = b["lot"]
        first = lot not in seen_lot
        seen_lot.add(lot)
        if j < 5:
            continue  # the starting experiments
        L = lots[lot]
        comp_new = all(not torch.equal(L["c"], lots[k]["c"]) for k in range(lot))
        if first and comp_new and not tiered:  # tiered: the screen fixes the composition
            free = [float(t) for t in L["c"]] + [float(L["a"])] + list(b["pv"])
        elif first:
            free = [float(L["a"])] + list(b["pv"])
        else:
            free = list(b["pv"])
        out.append((on_bound(free), len(free)))
    return out


def main(root=PRELIM / "rerun-651" / "ckpt"):
    res = {}
    for d in sorted(glob.glob(str(Path(root) / "k*" / "*_s*"))):
        kap = Path(d).parent.name
        plan = Path(d).name.rsplit("_s", 1)[0]
        files = sorted(glob.glob(d + "/it*.pt"))
        if not files:
            continue
        st = torch.load(files[-1], weights_only=False)
        if "builds" not in st:
            continue
        res.setdefault((kap, plan), []).extend(run_counts(st, tiered=plan.startswith("tiered")))
    rows = []
    for (kap, plan), c in sorted(res.items()):
        n = len(c)
        if not n:
            continue
        rows.append({"kappa": kap, "planner": plan, "purchases": n,
                     "share_with_a_bound": sum(1 for b, _ in c if b) / n,
                     "share_of_settings_on_a_bound": sum(b for b, _ in c) / sum(m for _, m in c)})
    for r in rows:
        print(f"{r['kappa']:5s} {r['planner']:15s} purchases {r['purchases']:4d}  with a bound {100 * r['share_with_a_bound']:5.1f}%  settings on a bound {100 * r['share_of_settings_on_a_bound']:5.1f}%")
    (HERE.parent / "out" / "bounds_651.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
