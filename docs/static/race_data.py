"""Write the data behind the spend race in docs/index.html (#race) into the page.

The race plots the BOFN benchmark's mean curves: the best alloy each policy has printed and
tested so far, as a percentage of the optimum, against money spent, on a $1k grid from $0 to
$100k, with one standard error, for eight policies at kappa = 0, 0.5 and 1. They are the
benchmark's own statistics, benchmarks/bofn-paper/paper-stats/curves.csv at 0719d0b
(written by paper_stats.py there from results-rerun/ and results-kgfn/, the same runs as the
speed-up figure on the page), the means to 0.01 percentage points, so that the page rounds them
to whole percentages as the Advanced Materials article does, and the standard errors to 0.1. With them go the mean
purchases of each stage per run, from paper-stats/allocation.csv at the same commit.

    python docs/static/race_data.py           # rewrites the block between the RACE markers in index.html
    python docs/static/race_data.py --print   # prints it instead

Run it in a clone that has commit 0719d0b.
"""
import csv
import io
import subprocess
import sys
from pathlib import Path

PAGE = Path(__file__).resolve().parent.parent / "index.html"
BEGIN, END = "    /* RACE:BEGIN, written by docs/static/race_data.py */\n", "    /* RACE:END */"

POLICIES = ("eifn_reuse", "tiered", "eifn", "pkgfn", "kgfn", "ei", "tiered_naive", "random")
KAPPAS = ("0", "0.5", "1")


def num(x, digits):
    s = "%.*f" % (digits, float(x))
    return s.rstrip("0").rstrip(".") if "." in s else s


def block():
    text = subprocess.run(["git", "show", "0719d0b:benchmarks/bofn-paper/paper-stats/curves.csv"],
                          check=True, capture_output=True, text=True).stdout
    rows = list(csv.DictReader(io.StringIO(text)))
    m, se, n = {}, {}, {}
    for r in rows:
        key = (r["kappa"], r["policy"])
        m.setdefault(key, []).append((int(r["spent_usd"]), r["mean_pct"]))
        se.setdefault(key, []).append((int(r["spent_usd"]), r["se_pct"]))
        n[r["kappa"]] = int(r["n_seeds"])
    out = ["var RACE = {"]
    out.append("  n: {" + ", ".join(f'"{k}": {n[k]}' for k in KAPPAS) + "},")
    for name, table, digits in (("m", m, 2), ("se", se, 1)):
        out.append(f"  {name}: {{")
        for k in KAPPAS:
            out.append(f'    "{k}": {{')
            for p in POLICIES:
                pts = sorted(table[(k, p)])
                assert [s for s, _ in pts] == list(range(0, 100_001, 1000)), (k, p)
                out.append(f"      {p}: [" + ",".join(num(v, digits) for _, v in pts) + "],")
            out.append("    },")
        out.append("  },")
    alloc = csv.DictReader(io.StringIO(subprocess.run(
        ["git", "show", "0719d0b:benchmarks/bofn-paper/paper-stats/allocation.csv"],
        check=True, capture_output=True, text=True).stdout))
    buys = {(r["kappa"], r["policy"]): [r[s + "_mean"] for s in "CALT"] for r in alloc}
    out.append("  buys: {")
    for k in KAPPAS:
        out.append(f'    "{k}": {{ ' + ", ".join(f"{p}: [" + ",".join(num(v, 2) for v in buys[(k, p)]) + "]"
                                         for p in POLICIES) + " },")
    out.append("  }")
    out.append("};")
    return "".join("    " + line + "\n" for line in out)


if __name__ == "__main__":
    js = block()
    if "--print" in sys.argv:
        sys.stdout.write(js)
    else:
        page = PAGE.read_text()
        i, j = page.index(BEGIN) + len(BEGIN), page.index(END)
        PAGE.write_text(page[:i] + js + page[j:])
