"""Quick local check of thread 5's twin with thread 3's property checks for P6. Not thread 5's rerun.

Runs thread 5's engine, unchanged, at byu-vcl 4cd5c94. For each campaign, the part's property needs are either the
reported ones ("base": tensile, fatigue and thermal conductivity for P6) or thread 3's G3 checks ("t3": tensile only,
P6-M02). Everything else is as in thread 5's benchmark: the 1,826-day horizon, the same seeds, and thread 1 and
thread 3 read at 8d87766 and a92010e (the twin's own copies in out/parts6/sources/). Each campaign runs in a fresh
process.

Setup (byu-vcl is public; nothing is written to it):

    git clone --filter=blob:none --no-checkout https://github.com/vertical-cloud-lab/byu-vcl.git /tmp/byu-vcl-ro
    mkdir -p /tmp/twin-check/vertical-lab/out/parts6/sources
    git -C /tmp/byu-vcl-ro archive --format=tar 4cd5c94 vertical-lab/twin > /tmp/twin.tar
    tar -xf /tmp/twin.tar -C /tmp/twin-check
    for f in part_volumes.csv test_matrix.csv sources.json; do
      git -C /tmp/byu-vcl-ro show 4cd5c94:vertical-lab/out/parts6/sources/$f > /tmp/twin-check/vertical-lab/out/parts6/sources/$f
    done
    pip install numpy scipy

Run (from the repository root):

    python market/synthesis/twin_check/check.py P6-horn t3 conventional 0 23 market/synthesis/twin_check/runs/conventional_t3.jsonl

Arguments: part, variant (base or t3), arms (comma-separated), first seed, last seed, output JSONL (appended to).
TWIN_DIR overrides the location of the extracted vertical-lab folder.
"""
import json
import os
import sys
import time
from multiprocessing import Pool

TWIN = os.environ.get("TWIN_DIR", "/tmp/twin-check/vertical-lab")
DAYS = 1826


def run_one(args):
    part, arm, seed, variant = args
    os.environ["OMP_NUM_THREADS"] = "1"
    sys.path.insert(0, TWIN)
    from twin.parts6 import engine as E, policies as P, sources as S, network as N
    used = S.apply()
    if variant == "t3" and part == "P6-horn":
        N.PARTS[part].needs = ("tensile",)          # thread 3's G3 for the horn: tensile against F3318 (P6-M02)
    t0 = time.process_time()
    r = E.Run(part, arm, seed, DAYS)
    out = r.run(P.ARMS[arm](r, seed))
    return dict(part=part, arm=arm, seed=seed, variant=variant, needs=list(N.PARTS[part].needs),
                gates_d=out["gates_d"], counts={g: out["gates_counts"].get(g) for g in ("D2", "G3", "G5")},
                final=out.get("counts"), decisions=out.get("decisions"), sources=used,
                cpu_s=round(time.process_time() - t0, 2))


if __name__ == "__main__":
    part, variant, arms, s0, s1, path = sys.argv[1], sys.argv[2], sys.argv[3].split(","), int(sys.argv[4]), \
        int(sys.argv[5]), sys.argv[6]
    jobs = [(part, a, s, variant) for a in arms for s in range(s0, s1 + 1)]
    with Pool(4, maxtasksperchild=1) as pool, open(path, "a") as f:
        for res in pool.imap_unordered(run_one, jobs):
            f.write(json.dumps(res) + "\n")
            f.flush()
            print(res["arm"], res["seed"], res["gates_d"].get("G5"), res["cpu_s"], flush=True)
