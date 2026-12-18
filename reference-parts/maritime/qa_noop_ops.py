"""Find modeling steps that silently did nothing.

Runs each part's build.py (as a module, so finish() writes nothing) with CadQuery's cut and union wrapped, and prints
every cut that left the volume unchanged (a cut that missed the part, so a hole or bore is missing) and every union
that added no volume (a feature buried inside another). A few are expected: redundant channels or links buried in
larger features, and the 36 t hook's shank, kept as a second overlapping solid because OCC's fuse of the two fails.
Anything else is worth a look at the render. Added in the fifth attempt on issue 574 (18 December 2026).

Usage: python qa_noop_ops.py [slug ...]      (default: every part folder with a build.py)
"""
import json
import os
import runpy
import subprocess
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP = {"_lib", "context", "edison"}


def run_one(part_dir):
    import cadquery as cq

    log = []

    def site():
        for fr in reversed(traceback.extract_stack()[:-2]):
            if fr.filename.endswith("build.py"):
                return f"{Path(fr.filename).parent.name}/build.py:{fr.lineno}: {(fr.line or '').strip()[:160]}"
        return None

    def vol(x):
        try:
            return (x.findSolid() if isinstance(x, cq.Workplane) else x).Volume()
        except Exception:
            return None

    def wrap(kind, orig):
        def f(self, *a, **k):
            v0 = vol(self)
            r = orig(self, *a, **k)
            v1 = vol(r)
            if v0 and v1 is not None and abs(v0 - v1) <= 1e-7 * v0:
                s = site()
                if s and [kind, s] not in [e[:2] for e in log]:
                    log.append([kind, s])
            return r
        return f

    cq.Workplane.cut = wrap("cut changed nothing", cq.Workplane.cut)
    cq.Shape.cut = wrap("cut changed nothing", cq.Shape.cut)
    cq.Workplane.union = wrap("union added nothing", cq.Workplane.union)
    cq.Shape.fuse = wrap("union added nothing", cq.Shape.fuse)
    runpy.run_path(str(Path(part_dir) / "build.py"), run_name="qa")
    print("QA-JSON " + json.dumps(log))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--one":
        run_one(sys.argv[2])
        sys.exit(0)
    slugs = sys.argv[1:] or sorted(p.parent.name for p in HERE.glob("*/build.py") if p.parent.name not in SKIP)
    env = dict(os.environ, OMP_NUM_THREADS="1", MPLBACKEND="Agg")
    flagged = 0
    for s in slugs:
        try:
            r = subprocess.run([sys.executable, __file__, "--one", str(HERE / s)], capture_output=True, text=True,
                               timeout=900, env=env)
        except subprocess.TimeoutExpired:
            print(f"{s}: timed out")
            continue
        line = [x for x in r.stdout.splitlines() if x.startswith("QA-JSON ")]
        if r.returncode or not line:
            print(f"{s}: build failed (rc {r.returncode}): {r.stderr.strip().splitlines()[-1:] }")
            continue
        for kind, where in json.loads(line[-1][8:]):
            flagged += 1
            print(f"{kind}: {where}")
    print(f"{len(slugs)} parts checked, {flagged} steps flagged")
