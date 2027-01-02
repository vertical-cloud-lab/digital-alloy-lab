"""Compare two runs of PR 468's equivalence check, old code against new: every history entry's
shared fields (timings aside), and the steps (EIFN) or records (pKGFN) when both runs have them.
Prints the number of values compared, how many differ and the largest absolute difference.

    python compare_runs.py OLD.json[.gz] NEW.json[.gz]
"""

import gzip
import json
import sys

TIMINGS = {"wall", "fit_seconds", "acq_seconds"}


def load(path):
    with (gzip.open if path.endswith(".gz") else open)(path, "rt") as f:
        return json.load(f)


def flat(v, p=""):
    if isinstance(v, dict):
        for k, x in v.items():
            yield from flat(x, f"{p}.{k}")
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from flat(x, f"{p}[{i}]")
    else:
        yield p, v


def compare(a, b):
    """(values compared, values different, largest absolute difference, first differing field)."""
    n = nd = 0
    worst, first = 0.0, None
    pairs = [(ea, eb) for ea, eb in zip(a["history"], b["history"])]
    for key in ("steps", "records"):
        if a.get(key) and b.get(key):
            pairs.append(({key: a[key]}, {key: b[key]}))
    for i, (ea, eb) in enumerate(pairs):
        for k in sorted(set(ea) & set(eb) - TIMINGS):
            fa, fb = dict(flat(ea[k])), dict(flat(eb[k]))
            for kk in sorted(set(fa) | set(fb)):
                n += 1
                va, vb = fa.get(kk), fb.get(kk)
                if va == vb:
                    continue
                nd += 1
                first = first or f"entry {i} {k}{kk}"
                if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
                    worst = max(worst, abs(va - vb))
                else:
                    worst = float("inf")
    return n, nd, worst, first


if __name__ == "__main__":
    a, b = load(sys.argv[1]), load(sys.argv[2])
    n, nd, worst, first = compare(a, b)
    print(f"history entries {len(a['history'])} and {len(b['history'])}: {n} values, {nd} different, "
          f"largest difference {worst:.3g}" + (f", first at {first}" if first else ""))
