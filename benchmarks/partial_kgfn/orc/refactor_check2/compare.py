"""Compare two JSON outputs of the same check, old code against new: every value either has, apart
from timings and the recorded command-line settings. Prints the number of values compared, how
many differ, the largest absolute difference and the first field that differs.

    python compare.py OLD.json[.gz] NEW.json[.gz] [--label LABEL] [--table TABLE.jsonl]
"""

import argparse
import gzip
import json

SKIP = {"wall", "fit_seconds", "acq_seconds", "total_seconds", "peak_rss_mb", "seconds", "rebuild_seconds",
        "groups_seconds", "step_seconds", "settings"}


def load(path):
    with (gzip.open if path.endswith(".gz") else open)(path, "rt") as f:
        return json.load(f)


def flat(v, p=""):
    if isinstance(v, dict):
        for k, x in v.items():
            if k not in SKIP:
                yield from flat(x, f"{p}.{k}")
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from flat(x, f"{p}[{i}]")
    else:
        yield p, v


def compare(a, b):
    """(values compared, values different, largest absolute difference, first differing field)."""
    fa, fb = dict(flat(a)), dict(flat(b))
    n = nd = 0
    worst, first = 0.0, None
    for k in sorted(set(fa) | set(fb)):
        n += 1
        va, vb = fa.get(k, "<missing>"), fb.get(k, "<missing>")
        if va == vb:
            continue
        nd += 1
        first = first or k
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            worst = max(worst, abs(va - vb))
        else:
            worst = float("inf")
    return n, nd, worst, first


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--label", default="")
    ap.add_argument("--table", default=None, help="append the result as a JSON line to this file")
    a = ap.parse_args()
    n, nd, worst, first = compare(load(a.old), load(a.new))
    print(f"{a.label}: {n} values, {nd} different, largest difference {worst:.3g}"
          + (f", first at {first}" if first else ""))
    if a.table:
        with open(a.table, "a") as f:
            f.write(json.dumps({"check": a.label, "values": n, "different": nd, "largest": worst, "first": first})
                    + "\n")
