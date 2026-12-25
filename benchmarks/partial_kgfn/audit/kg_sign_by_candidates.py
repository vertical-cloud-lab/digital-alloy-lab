"""Audit check (issue 464): is "the knowledge gradient is positive in N% of steps" evidence of value?

``orc/RESULTS.md`` reports, per group, the share of steps in which the group's knowledge gradient
is positive (100% for CALPHAD, 99% for single tracks and pads, 44% and 49% for density and
tensile). The logged number is the *largest* over the group's candidates. If a candidate's value
were pure noise, symmetric around 0, the largest of n would still be positive in 1 - 2^-n of
steps: 50% for one candidate, 99.998% for 16. So the share positive has to be read against the
number of candidates.

This reads every step of the 48 published pKGFN (a) runs that logged all groups and tabulates the
share positive by group and by the number of candidates the group had at that step.

Run from the repo root:
    python -m benchmarks.partial_kgfn.audit.kg_sign_by_candidates
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from benchmarks.partial_kgfn.audit import pkgfn_review_common as c

OUT = Path(__file__).resolve().parent / "kg_sign_by_candidates_output.md"


def main() -> None:
    pos: dict = defaultdict(lambda: [0, 0])
    med: dict = defaultdict(list)
    for run in c.long_runs().values():
        for e in run["history"][1:]:
            bg = e.get("by_group") or {}
            for name, g in bg.items():
                if g.get("n", 0) and g.get("kg_per_cost") is not None:
                    key = (name, min(g["n"], 16) if g["n"] >= 8 else g["n"])
                    pos[key][0] += g["kg_per_cost"] > 0
                    pos[key][1] += 1
                    med[name].append(g["kg_per_cost"])
    out = ["# Share of steps with a positive knowledge gradient, by the number of candidates (written by `kg_sign_by_candidates.py`)", "",
           "The logged value is the largest over a group's candidates. The last column is what pure noise,",
           "symmetric around 0, would give for that many candidates.", "",
           "| group | candidates at the step | steps | best knowledge gradient positive | pure noise: 1 - 2^-n |", "|---|---|---|---|---|"]
    order = ["calphad", "powder", "energy", "scan", "thermal", "density", "mech"]
    for name in order:
        for (g, n), (k, tot) in sorted(pos.items()):
            if g == name and tot >= 20:
                out.append(f"| {name} | {n}{' (8 to 16)' if n == 16 and name in ('thermal', 'scan', 'energy') else ''} | {tot} | "
                           f"{k} ({100 * k / tot:.1f}%) | {100 * (1 - 2.0 ** -n):.1f}% |")
    out.append("")
    OUT.write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
