"""Run many gcfd.py cases side by side within the runner's cores and memory, then post each (issue 389).

  from batch import run_cases
  run_cases([(name, spec, res), ...], workers=4)   # -> {name: metrics}

Each case is written to /tmp/gcfd/<name>, meshed and solved in its own container (1 core unless NP is given in the
tuple's 4th item), and its metrics are saved as JSON to out/cases/<name>.json in this folder. A case whose JSON
exists is not run again.
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import os
import pathlib
import subprocess
import sys
import time
import traceback

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gcfd  # noqa: E402
import gpost  # noqa: E402

SCR = pathlib.Path(os.environ.get("GCFD_SCR", "/tmp/gcfd"))
OUT = HERE / "out" / "cases"


def run_one(name, spec, res, np_=1, mem="2500m", spatter=False, mapfrom=None, force=False):
    OUT.mkdir(parents=True, exist_ok=True)
    js = OUT / f"{name}.json"
    if js.exists() and not force:
        return json.loads(js.read_text())
    case = SCR / name
    if case.exists():
        subprocess.run(["rm", "-rf", str(case)], check=False)
    t0 = time.time()
    meta = gcfd.write_case(spec, str(case), res)
    env = dict(os.environ, NP=str(np_), MEM=mem)
    if mapfrom:
        env["MAPFROM"] = str(mapfrom)
    subprocess.run(["bash", str(HERE / "grun.sh"), str(case)], env=env, check=False,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t1 = time.time()
    try:
        m = gpost.metrics(case, spatter=spatter)
    except Exception as e:      # a case that failed to solve
        m = dict(case=str(case), error=f"{type(e).__name__}: {e}", trace=traceback.format_exc()[-1500:])
    m["name"] = name
    m["clock_solve_s"] = round(t1 - t0, 1)
    m["clock_post_s"] = round(time.time() - t1, 1)
    m["cells"] = meta["ncells"]
    js.write_text(json.dumps(m, indent=1))
    return m


def run_cases(items, workers=4):
    res = {}
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {}
        for it in items:
            name, spec, r = it[0], it[1], it[2]
            kw = it[3] if len(it) > 3 else {}
            futs[ex.submit(run_one, name, spec, r, **kw)] = name
        for f in cf.as_completed(futs):
            n = futs[f]
            try:
                res[n] = f.result()
            except Exception as e:
                res[n] = dict(name=n, error=str(e))
            m = res[n]
            if "error" in m:
                print(f"{n}: ERROR {m['error'][:200]}", flush=True)
            else:
                sh, sp = m["sheet"]["z3"], m["shear"]["plate"]
                print(f"{n}: {m['cells']} cells, {m['clock_solve_s']:.0f}+{m['clock_post_s']:.0f} s; 3 mm mean "
                      f"{sh['mean']:.2f} m/s, >=2.5 {sh['share_ge_2p5']:.3f}; tau max {sp['max']:.3f} mean "
                      f"{sp['mean']:.3f} Pa, >0.118 {sp['frac_above_hi']:.3f}; fume {m['fume']['caught']:.2f}; "
                      f"p_tot {m['pressure']['inlet_total_Pa']:.0f} Pa", flush=True)
    return res
