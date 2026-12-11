"""Run the doser line's DEM cases one after another on the 4-vCPU runner, at most two heavy jobs at a time (issue
#347's rule), counting jobs started elsewhere until their result file appears. Each job may wait for a file (a line
case's result) before it starts. Logs go to /tmp/doserline/logs/<name>.log.

    /tmp/venv/bin/python queue.py plan.json        # plan: {"slots": 2, "external": [[name, done_file], ...],
                                                   #        "jobs": [[name, command, needs_file or null], ...]}
Paths in the plan are relative to this directory.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LOGS = "/tmp/doserline/logs"


def main(plan_path):
    plan = json.load(open(plan_path))
    slots = plan.get("slots", 2)
    external = [(n, os.path.join(HERE, f)) for n, f in plan.get("external", [])]
    todo = [(n, c, os.path.join(HERE, f) if f else None) for n, c, f in plan["jobs"]]
    running = {}
    os.makedirs(LOGS, exist_ok=True)
    env = dict(os.environ, OMP_NUM_THREADS="1")
    while todo or running:
        for n, p in list(running.items()):
            if p.poll() is not None:
                print(time.strftime("%H:%M:%S"), "done", n, "exit", p.returncode, flush=True)
                del running[n]
        ext_busy = sum(1 for n, f in external if not os.path.exists(f))
        free = slots - ext_busy - len(running)
        for job in list(todo):
            if free <= 0:
                break
            n, c, need = job
            if need and not os.path.exists(need):
                continue
            log = open(os.path.join(LOGS, f"{n}.log"), "w")
            running[n] = subprocess.Popen(c, shell=True, cwd=HERE, stdout=log, stderr=subprocess.STDOUT, env=env)
            print(time.strftime("%H:%M:%S"), "start", n, flush=True)
            todo.remove(job)
            free -= 1
        time.sleep(20)
    print(time.strftime("%H:%M:%S"), "queue empty", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
