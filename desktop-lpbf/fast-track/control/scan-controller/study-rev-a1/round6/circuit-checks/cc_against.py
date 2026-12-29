#!/usr/bin/env python3
"""What differs between this folder's results for one design and another folder's, leaf by leaf: round 6 against round 4.

    python3 cc_against.py [<name> [<other out folder> [<other name>]]]
                          defaults: round6  ../../round4/circuit-checks/out  round4

Compares out/<kind>_<name>.json with <other out folder>/<kind>_<other name>.json for setup, boards, gate, permit,
analog, supply, faults, e9 and levels, and the rev A control files (<kind>_revA.json, setup_round2.json) where both
folders have them. Run times (run_time_s, runtime_s, wall_s) are counted and not listed. The two names are read as
one word, so "round6" in a path or a key is no difference from "round4". For the fault list the verdicts that differ
are also listed by fault: class, worst case and hazards on each side.
Prints one line per file and its differing leaves (the first 30), and writes out/against_<other name>_<name>.json
with all of them. Runs no simulation; a file that is missing on either side is named, not skipped silently.
New in round 6 (round 4 has no such script): cc_table.py puts a design beside rev A, this puts it beside round 4.
"""
import json
import pathlib
import re
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
KINDS = ["setup", "boards", "gate", "permit", "analog", "supply", "faults", "e9", "levels"]
CONTROLS = ["setup_revA.json", "setup_round2.json", "gate_revA.json", "permit_revA.json", "analog_revA.json",
            "supply_revA.json", "faults_revA.json", "levels_revA.json"]
RUN_TIMES = {"run_time_s", "runtime_s", "wall_s"}


def main(name="round6", other_dir=None, other="round4"):
    other_dir = pathlib.Path(other_dir).resolve() if other_dir else HERE.parents[1] / "round4" / "circuit-checks" / "out"
    spaced = lambda n: re.sub(r"(\D)(\d)", r"\1 \2", n, count=1)       # noqa: E731  round6 -> round 6
    under = lambda n: re.sub(r"(\D)(\d)", r"\1_\2", n, count=1)        # noqa: E731  round6 -> round_6
    words = [w for n in (name, other) for w in (n, spaced(n), under(n))]

    def norm(x):
        """A string with either design's name replaced by one word."""
        if isinstance(x, str):
            for w in words:
                x = x.replace(w, "<design>")
        return x

    def walk(a, b, path, diff, times):
        if isinstance(a, dict) and isinstance(b, dict):
            ka, kb = {norm(k): k for k in a}, {norm(k): k for k in b}
            for k in sorted(set(ka) | set(kb), key=str):
                p = f"{path}/{k}"
                if k not in ka:
                    diff.append(dict(path=p, here="<no such key>", there=b[kb[k]]))
                elif k not in kb:
                    diff.append(dict(path=p, here=a[ka[k]], there="<no such key>"))
                elif k in RUN_TIMES:
                    times.append(p)
                else:
                    walk(a[ka[k]], b[kb[k]], p, diff, times)
        elif isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                diff.append(dict(path=path + " (length of the list)", here=len(a), there=len(b)))
                return
            for i, (x, y) in enumerate(zip(a, b)):
                walk(x, y, f"{path}[{i}]", diff, times)
        elif norm(a) != norm(b):
            diff.append(dict(path=path, here=a, there=b))

    result = dict(about=__doc__.split("\n\n")[2].replace("\n", " "), name=name, other=other,
                  other_folder=str(other_dir)[len(str(HERE.parents[2])) + 1:] if str(other_dir).startswith(str(HERE.parents[2]) + "/")
                  else "a folder outside the repository: " + other_dir.name, files={})
    pairs = [(f"{k}_{name}.json", f"{k}_{other}.json") for k in KINDS] + [(c, c) for c in CONTROLS]
    total = 0
    for fa, fb in pairs:
        pa, pb = OUT / fa, other_dir / fb
        if not pa.exists() or not pb.exists():
            why = ("not here: out/" + fa) if not pa.exists() else ("not there: " + fb)
            if fa in CONTROLS and not pa.exists() and not pb.exists():
                continue
            result["files"][fa] = dict(compared=False, why=why)
            print(f"{fa:24s} NOT COMPARED ({why})")
            continue
        diff, times = [], []
        walk(json.loads(pa.read_text()), json.loads(pb.read_text()), "", diff, times)
        total += len(diff)
        result["files"][fa] = dict(compared=True, against=fb, leaves_that_differ=len(diff), run_times_not_compared=len(times),
                                   differences=diff)
        print(f"{fa:24s} against {fb}: {len(diff)} leaves differ ({len(times)} run times not compared)")
        for d in diff[:30]:
            print(f"      {d['path']}\n         here:  {str(d['here'])[:230]}\n         there: {str(d['there'])[:230]}")
        if len(diff) > 30:
            print(f"      ... and {len(diff) - 30} more (all in out/against_{other}_{name}.json)")
    # the fault list by fault
    pa, pb = OUT / f"faults_{name}.json", other_dir / f"faults_{other}.json"
    if pa.exists() and pb.exists():
        key = lambda r: (r.get("cls"), r.get("worst"), "".join(sorted(r.get("props") or "")))     # noqa: E731
        A = {r["id"]: r for r in json.loads(pa.read_text())["rows"]}
        B = {r["id"]: r for r in json.loads(pb.read_text())["rows"]}
        rows = [dict(id=k, pins=A[k].get("pins"), nets=A[k].get("nets"), here=key(A[k]), there=key(B[k]),
                     label_here=A[k].get("label"), label_there=B[k].get("label"))
                for k in sorted(set(A) & set(B)) if key(A[k]) != key(B[k])]
        result["fault_verdicts"] = dict(faults_here=len(A), faults_there=len(B), verdicts_that_differ=rows,
                                        only_here=sorted(set(A) - set(B)), only_there=sorted(set(B) - set(A)))
        print(f"fault list: {len(A)} faults here, {len(B)} there; {len(rows)} verdicts differ; {len(set(A) - set(B))} only "
              f"here, {len(set(B) - set(A))} only there")
        for r in rows:
            print(f"      {r['id']} {r['nets']}: here {r['here']}, there {r['there']}")
        for k in sorted(set(A) - set(B)):
            print(f"      only here:  {k} {A[k].get('nets')}: {key(A[k])}")
        for k in sorted(set(B) - set(A)):
            print(f"      only there: {k} {B[k].get('nets')}: {key(B[k])}")
    result["leaves_that_differ_in_all"] = total
    (OUT / f"against_{other}_{name}.json").write_text(json.dumps(result, indent=1, default=str) + "\n")
    print(f"{total} leaves differ in all; written to out/against_{other}_{name}.json")


if __name__ == "__main__":
    main(*sys.argv[1:4])
