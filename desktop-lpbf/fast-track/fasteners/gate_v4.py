"""v4's render gate on the patched procedure.yaml, with v4's own model units (issue 485).

render4.py runs check_procedure.gate() before it draws a frame. The gate checks procedure.yaml against the model units
the procedure was made from: v4's model, signature 9b14865ba323 (procedure.yaml's meta.model). The branch's CAD has moved
on since, so this runs the branch's own procedure4.check on v4's units instead of the branch's. It checks two
procedures: V4_REF's (before the schedule) and the patched one.

    python gate_v4.py            # writes out/render-gate.json; exit 1 if the patched procedure has a hard failure

v4's units must be in $FT_VIDEO/cache (default /tmp/ft-video4-v4). They are built from v4's own commit, which needs
cadquery (about 2 min a stage):

    git worktree add --detach /tmp/v4wt 132be95b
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


def main():
    patched = yaml.safe_load(open(V4 / "procedure.yaml"))
    sig = patched["meta"]["model"]
    U.model_sig = lambda: sig                      # v4's model, not the branch's later CAD
    missing = [s for s in P.STAGES if not (U.CACHE / f"units4-{s}-{sig}.pkl").exists()]
    if missing:
        sys.exit("v4's units (model %s) are not in %s for %s: build them first (see the docstring)"
                 % (sig, U.CACHE, ", ".join(missing)))
    units = {s: U.load(s) for s in P.STAGES}
    known = set(json.load(open(V4 / "out" / "access_known.json")))
    base = yaml.safe_load(subprocess.run(
        ["git", "-C", str(REPO), "show", A.V4_REF + ":desktop-lpbf/fast-track/video/v4/procedure.yaml"],
        capture_output=True, text=True, check=True).stdout)
    out, F = dict(model=sig, units={s: len(u) for s, u in units.items()}, accepted_access=len(known)), {}
    for name, doc, ref in (("before", base, A.V4_REF), ("patched", patched, "this branch")):
        ok, f = P.check(doc["steps"], units)
        f.pop("_blocks", None)
        f.pop("_refit", None)
        hard = {k: [x for x in f.get(k, []) if not (k == "access" and x in known)] for k in HARD}
        F[name] = {k: set(map(str, v)) for k, v in f.items() if isinstance(v, list)}
        out[name] = dict(procedure=ref, steps=len(doc["steps"]), gate="FAIL" if any(hard.values()) else "PASS",
                         hard={k: len(v) for k, v in hard.items()}, soft={k: len(f.get(k, [])) for k in SOFT},
                         hard_items={k: v for k, v in hard.items() if v})
        print(name, out[name]["steps"], "steps:", out[name]["gate"], out[name]["hard"], out[name]["soft"])
    out["floats_gone"] = sorted(F["before"].get("floats", set()) - F["patched"].get("floats", set()))
    out["floats_new"] = sorted(F["patched"].get("floats", set()) - F["before"].get("floats", set()))
    out["floats_left"] = sorted(F["patched"].get("floats", set()))
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "render-gate.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    return out["patched"]["gate"] == "PASS"


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
