"""Compare the supervisor's pin map and its numeric defaults across the branch worktrees.

usage: python ftctl_diff.py /tmp/ft          (one text-only worktree per PR number under that folder)

For control/ftctl/hw/pinode.py: every "NAME": <int> pair inside a dict and every NAME = <int> constant.
For control/ftctl/config.py: every dataclass field default, keyed by class and field name.
A row is printed only where a branch differs from PR 294 (the base), or adds or drops a name.
"""
import os
import re
import sys

PRS = ["294", "506", "500", "556", "510", "505", "504", "562", "517", "498", "508", "511", "649", "653"]
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ft"


def pins(path):
    out, table = {}, ""
    for line in open(path, errors="replace"):
        m = re.match(r"^([A-Z][A-Z0-9_]*)\s*(?::[^=]+)?=\s*(.*)$", line)
        if m:
            table = m.group(1)
            v = m.group(2).split("#")[0].strip()
            if re.fullmatch(r"-?\d+", v):
                out[table] = v
        for k, v in re.findall(r'"([A-Z][A-Z0-9_]*)":\s*(-?\d+)\b', line):
            out[f"{table}[{k}]"] = v
    return out


def defaults(path):
    out, cls = {}, ""
    for line in open(path, errors="replace"):
        m = re.match(r"^class (\w+)", line)
        if m:
            cls = m.group(1)
        m = re.match(r"^    (\w+):\s*[\w\[\], .|]+=\s*(.+?)\s*(#.*)?$", line)
        if m and cls:
            out[f"{cls}.{m.group(1)}"] = m.group(2)
    return out


def compare(rel, reader, label):
    rows, base = [], None
    seen = {}
    for pr in PRS:
        p = os.path.join(ROOT, pr, "desktop-lpbf/fast-track", rel)
        if os.path.exists(p):
            seen[pr] = reader(p)
    base = seen.get("294", {})
    for pr, d in seen.items():
        if pr == "294":
            continue
        for k in sorted(set(d) | set(base)):
            a, b = base.get(k), d.get(k)
            if a != b:
                rows.append(f"{label}\tPR {pr}\t{k}\t294: {a}\tPR {pr}: {b}")
    return rows, {pr: len(d) for pr, d in seen.items()}


if __name__ == "__main__":
    for rel, reader, label in (("control/ftctl/hw/pinode.py", pins, "pin"),
                               ("control/ftctl/config.py", defaults, "default")):
        rows, counts = compare(rel, reader, label)
        print(f"# {rel}: names read per branch {counts}; differences from PR 294: {len(rows)}")
        print("\n".join(rows))
