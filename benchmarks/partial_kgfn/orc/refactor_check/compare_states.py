"""Compare saved_state.py outputs of the old and new code, per quantity: how many numbers, how many differ,
the largest absolute difference. Also whether the recomputed next step equals the stored run's.
Usage: python compare_states.py DIR  (reads DIR/old_*.json and DIR/new_*.json)"""
import json
import sys
from pathlib import Path

SKIP = {"code", "seconds", "search_seconds", "fit_seconds", "acq_seconds"}


def flat(v, p=""):
    if isinstance(v, dict):
        for k, x in v.items():
            if k not in SKIP:
                yield from flat(x, f"{p}.{k}" if p else k)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from flat(x, f"{p}[{i}]")
    else:
        yield p, v


def group(key):
    top = key.split(".")[0].split("[")[0]
    if top == "steps":  # steps[i].field...
        rest = key.split(".", 1)[1] if "." in key else ""
        return "steps." + rest.split(".")[0].split("[")[0]
    return top


def compare(a, b):
    fa, fb = dict(flat(a)), dict(flat(b))
    out = {}
    for k in sorted(set(fa) | set(fb)):
        g = group(k)
        n, nd, worst = out.get(g, (0, 0, 0.0))
        x, y = fa.get(k), fb.get(k)
        n += 1
        if x != y:
            nd += 1
            if isinstance(x, (int, float)) and isinstance(y, (int, float)):
                worst = max(worst, abs(x - y))
            else:
                worst = float("inf")
        out[g] = (n, nd, worst)
    return out


def main(d):
    rows = []
    for fo in sorted(Path(d).glob("old_*.json")):
        fn = fo.with_name("new_" + fo.name[4:])
        if not fn.exists():
            continue
        a, b = json.loads(fo.read_text()), json.loads(fn.read_text())
        res = compare(a, b)
        n = sum(v[0] for v in res.values())
        nd = sum(v[1] for v in res.values())
        worst = max((v[2] for v in res.values()), default=0.0)
        # the recomputed next step against the stored run
        same_stored = None
        if "stored_next_x" in a:
            same_stored = a["next_x"] == a["stored_next_x"]
        elif "stored_next" in a and "next_reuse" in a:
            sn = a["stored_next"]
            mine = a["next_reuse"] if sn["kind"] == "reuse" else a.get("next_new")
            same_stored = mine is not None and (sn["powder"] == mine.get("powder", sn["powder"])) and \
                mine["x"] == sn["x"][:len(mine["x"])]
        elif "steps" in a and a["steps"] and "stored" in a["steps"][0]:
            same_stored = all(s["stored"]["group"] == s["group"] and s["stored"]["parent"] == s["parent"] and
                              s["stored"]["own"] == s["own"] for s in a["steps"])
        rows.append((fo.name[4:-5], n, nd, worst, same_stored, res))
    for name, n, nd, worst, same_stored, res in rows:
        print(f"{name}: {n} numbers, {nd} different, max abs diff {worst:.3g}; next step as stored: {same_stored}")
        for g, (gn, gd, gw) in res.items():
            if gd:
                print(f"    {g}: {gn} numbers, {gd} different, max {gw:.3g}")
    return rows


if __name__ == "__main__":
    main(sys.argv[1])
