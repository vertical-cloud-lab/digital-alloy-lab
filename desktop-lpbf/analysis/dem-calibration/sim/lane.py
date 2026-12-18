#!/usr/bin/env python3
"""GPU lane worker (issue 501): claims tasks from a shared, append-only task list and runs them one at a time on one GPU.

tasks.txt: one task per line, "<cfg.json> <outdir>" (paths relative to the work folder). A task is claimed by creating
claims/<line number> with O_CREAT|O_EXCL (atomic on the shared file system), so any number of lanes on any number of
nodes can share one list, and new lines can be appended while the lanes run. Each claim file records host, GPU, start,
end, exit code and wall time. A lane exits after --idle-exit seconds with nothing left to claim.
Preemption (standby QOS): on SIGTERM the lane stops its run, records it as preempted and appends the task to
tasks.txt again, so another lane redoes it; a lane killed without warning leaves a claim with no end, which
requeue_stale.py finds.
Usage: python lane.py --gpu 0 [--tasks tasks.txt] [--claims claims] [--idle-exit 1200] [--timeout 20000]
"""
import argparse, json, os, signal, socket, subprocess, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("--gpu", type=int, required=True)
ap.add_argument("--tasks", default="tasks.txt")
ap.add_argument("--claims", default="claims")
ap.add_argument("--idle-exit", type=float, default=1200)
ap.add_argument("--timeout", type=float, default=20000)
ap.add_argument("--py", default=sys.executable)
ap.add_argument("--driver", default="code/dem_multi.py")
a = ap.parse_args()
os.makedirs(a.claims, exist_ok=True)
host = socket.gethostname()
job = os.environ.get("SLURM_JOB_ID", "")
env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(a.gpu))
idle_since = time.time()
state = {"child": None, "term": False}


def on_term(signum, frame):
    state["term"] = True
    ch = state["child"]
    if ch is not None and ch.poll() is None:
        ch.terminate()


signal.signal(signal.SIGTERM, on_term)
while not state["term"]:
    lines = [l.split() for l in open(a.tasks).read().splitlines() if l.strip() and not l.startswith("#")]
    got = None
    for i, parts in enumerate(lines):
        cl = os.path.join(a.claims, f"{i:05d}")
        if os.path.exists(cl):
            continue
        try:
            fd = os.open(cl, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        except FileExistsError:
            continue
        got = (i, parts, fd)
        break
    if got is None:
        if time.time() - idle_since > a.idle_exit:
            print(f"[{time.strftime('%H:%M:%S')}] lane {a.gpu}: idle, exiting", flush=True)
            break
        time.sleep(30)
        continue
    i, (cfg, out), fd = got
    rec = {"task": i, "cfg": cfg, "out": out, "host": host, "job": job, "gpu": a.gpu,
           "start_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    os.write(fd, (json.dumps(rec) + "\n").encode())
    t0 = time.time()
    os.makedirs(os.path.dirname(out.rstrip("/")) or ".", exist_ok=True)
    with open(out.rstrip("/") + ".stdout", "ab") as so:
        ch = state["child"] = subprocess.Popen([a.py, a.driver, cfg, out], stdout=so, stderr=subprocess.STDOUT, env=env)
        try:
            rc = ch.wait(timeout=a.timeout)
        except subprocess.TimeoutExpired:
            ch.kill()
            ch.wait()
            rc = -999
        state["child"] = None
    rec.update({"end_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rc": rc, "wall_s": round(time.time() - t0, 1)})
    if state["term"] and rc != 0:
        rec["preempted"] = True
        with open(a.tasks, "a") as tf:
            tf.write(f"{cfg} {out}\n")
    os.write(fd, (json.dumps(rec) + "\n").encode())
    os.close(fd)
    if state["term"]:
        print(f"[{time.strftime('%H:%M:%S')}] lane {a.gpu}: SIGTERM, task {i} re-queued", flush=True)
        break
    print(f"[{time.strftime('%H:%M:%S')}] lane {a.gpu}: task {i} rc {rc} {rec['wall_s']} s {out}", flush=True)
    idle_since = time.time()
    # brake: a task that fails within 120 s is released for a retry, and two such failures in a row stop this lane,
    # so a broken driver or node cannot burn through the queue
    if rc != 0 and rec["wall_s"] < 120:
        fast_fail = globals().get("fast_fail", 0) + 1
        globals()["fast_fail"] = fast_fail
        try:
            os.rename(os.path.join(a.claims, f"{i:05d}"), os.path.join(a.claims, f"fastfail-{i:05d}-{job}-g{a.gpu}"))
        except OSError:
            pass
        if fast_fail >= 2:
            print(f"lane {a.gpu}: two fast failures in a row, stopping", flush=True)
            break
    else:
        globals()["fast_fail"] = 0
