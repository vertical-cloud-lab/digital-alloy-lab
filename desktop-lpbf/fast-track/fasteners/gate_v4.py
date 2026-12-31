"""v4's render gate on the patched procedure.yaml, with v4's own model units (issue 485).

render4.py runs check_procedure.gate() before it draws a frame. The gate checks procedure.yaml against the model units
the procedure was made from: v4's model, signature 9b14865ba323 (procedure.yaml's meta.model). The branch's CAD has moved
on since, so this runs the branch's own procedure4.check on v4's units instead of the branch's. It checks two
procedures: V4_REF's (before the schedule) and the patched one.

    python gate_v4.py            # writes out/render-gate.json; exit 1 if the patched procedure has a hard failure
    python gate_v4.py --write-v4 # also v4's out/check.json, out/check.md and out/gate.json, as procedure4.py and
                                 # check_procedure.py write them, for the patched procedure (then run procedure_md.py)
    python gate_v4.py --plan     # also anim4.py's plan of chapters 1-8 for both procedures -> out/video-plan.json

v4's units must be in $FT_VIDEO/cache (default /tmp/ft-video4-v4). They are built from 014ee172, the commit whose CAD
has v4's signature (later commits' CAD, 132be95b's among them, hashes differently), which needs cadquery (about 2 min
a stage). The check also needs python-fcl, and --plan needs pyvista:

    git worktree add --detach /tmp/v4wt 014ee172
    cd /tmp/v4wt/desktop-lpbf/fast-track/video/v4
    FT_VIDEO=/tmp/ft-video4-v4 python -c "import procedure4 as P, units4 as U; [U.load(s) for s in P.STAGES]"
"""
import json
import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("FT_VIDEO", "/tmp/ft-video4-v4")
HERE = Path(__file__).resolve().parent
V4 = HERE.parent / "video" / "v4"
REPO = HERE.parents[2]
sys.path.insert(0, str(V4))
sys.path.insert(0, str(HERE))

import yaml  # noqa: E402

import apply_procedure as A  # noqa: E402
import procedure4 as P  # noqa: E402
import units4 as U  # noqa: E402

HARD = ("order", "twice", "never", "line_ends", "access")
SOFT = ("refit", "floats", "access")


def write_v4(ok, f):
    """v4's check outputs for the patched procedure: out/check.json and out/check.md in procedure4.write()'s form (its
    fastener counts against parts.csv come from the model alone, so they are kept), then the render gate's verdict on
    top of check.md and out/gate.json (check_procedure.report())."""
    import check_procedure as G
    out = V4 / "out"
    bom = json.load(open(out / "check.json"))["bom"]
    (out / "check.json").write_text(json.dumps(dict(ok=ok, findings=f, bom=bom), indent=1))
    md = ["# Procedure check: %s" % ("PASS" if ok else "FAIL"), ""]
    for k, v in f.items():
        md += ["## %s: %d" % (k, len(v)), ""] + ["- %s" % x for x in v[:80]] + \
              (["- ... %d more" % (len(v) - 80)] if len(v) > 80 else []) + [""]
    md += ["## Fastener counts against parts.csv", "", "| Row | Item | parts.csv | Model | Match |", "|---|---|---|---|---|"]
    md += ["| %s | %s | %s | %s | %s |" % (b["row"], b["item"], b["parts_csv"], b["model"], b["match"]) for b in bom]
    (out / "check.md").write_text("\n".join(md) + "\n")
    known = set(json.load(open(out / "access_known.json")))
    hard = {k: [x for x in f.get(k, []) if not (k == "access" and x in known)] for k in HARD}
    G.report(not any(hard.values()), hard)


def video_plan(base, patched):
    """How long the video gets: anim4.py's plan (every chapter, a shot held at least SHOT_MIN) for each procedure."""
    import anim4
    res = {}
    for name, doc in (("before", base), ("patched", patched)):
        anim4.procedure = lambda doc=doc: doc["steps"]
        res[name] = {n: dict(title=v["title"], length_s=v["length_s"], shots=v["shots"], events=v["events"])
                     for n, v in anim4.plan([1, 2, 3, 4, 5, 6, 7, 8]).items()}
        res[name + "_min"] = round(sum(v["length_s"] for v in res[name].values()) / 60, 2)
    (HERE / "out" / "video-plan.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print("video: %.2f -> %.2f min" % (res["before_min"], res["patched_min"]))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    patched = yaml.safe_load(open(V4 / "procedure.yaml"))
    sig = patched["meta"]["model"]
    U.model_sig = lambda: sig                      # v4's model, not the branch's later CAD
    missing = [s for s in P.STAGES if not (U.CACHE / f"units4-{s}-{sig}.pkl").exists()]
    if missing:
        sys.exit("v4's units (model %s) are not in %s for %s: build them first (see the docstring)"
                 % (sig, U.CACHE, ", ".join(missing)))
    units = {s: U.load(s) for s in P.STAGES}
    known = set(json.load(open(V4 / "out" / "access_known.json")))
    # access_known.json cites the patched procedure's step ids; V4_REF's procedure has v4's (S1 and S2 renumbered since)
    v4_id = {s["id"]: s["v4_id"] for s in patched["steps"] if s.get("v4_id")}
    known_v4 = {"%s %s" % (v4_id.get(x.split(" ", 1)[0], x.split(" ", 1)[0]), x.split(" ", 1)[1]) for x in known}
    base = yaml.safe_load(subprocess.run(
        ["git", "-C", str(REPO), "show", A.V4_REF + ":desktop-lpbf/fast-track/video/v4/procedure.yaml"],
        capture_output=True, text=True, check=True).stdout)
    out, F = dict(model=sig, units={s: len(u) for s, u in units.items()}, accepted_access=len(known)), {}
    for name, doc, ref in (("before", base, A.V4_REF), ("patched", patched, "this branch")):
        ok, f = P.check(doc["steps"], units)
        f.pop("_blocks", None)
        f.pop("_refit", None)
        if name == "patched" and "--write-v4" in argv:
            write_v4(ok, f)
        acc = known_v4 if name == "before" else known
        hard = {k: [x for x in f.get(k, []) if not (k == "access" and x in acc)] for k in HARD}
        F[name] = {k: set(map(str, v)) for k, v in f.items() if isinstance(v, list)}
        out[name] = dict(procedure=ref, steps=len(doc["steps"]), gate="FAIL" if any(hard.values()) else "PASS",
                         hard={k: len(v) for k, v in hard.items()}, soft={k: len(f.get(k, [])) for k in SOFT},
                         hard_items={k: v for k, v in hard.items() if v})
        print(name, out[name]["steps"], "steps:", out[name]["gate"], out[name]["hard"], out[name]["soft"])
    if "--plan" in argv:
        video_plan(base, patched)
    out["floats_gone"] = sorted(F["before"].get("floats", set()) - F["patched"].get("floats", set()))
    out["floats_new"] = sorted(F["patched"].get("floats", set()) - F["before"].get("floats", set()))
    out["floats_left"] = sorted(F["patched"].get("floats", set()))
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "render-gate.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    return out["patched"]["gate"] == "PASS"


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
