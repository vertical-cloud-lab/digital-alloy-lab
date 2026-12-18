import json, os, sys, collections, datetime
W = os.path.expanduser(sys.argv[1]) if len(sys.argv) > 1 else "."
os.chdir(W)
tasks = open("tasks.txt").read().splitlines()
st = collections.Counter(); running = []; failed = []; done = collections.Counter(); doneall = []
for f in sorted(os.listdir("claims")):
    p = os.path.join("claims", f)
    try:
        lines = [json.loads(l) for l in open(p).read().splitlines() if l.strip()]
    except Exception:
        st["bad"] += 1; continue
    if not lines:
        st["empty"] += 1; continue
    last = lines[-1]
    if last.get("deferred") or "defer" in json.dumps(lines[0]):
        st["deferred"] += 1; continue
    if any(l.get("stale") for l in lines):
        st["stale"] += 1; continue
    if any(l.get("preempted") for l in lines):
        st["preempted"] += 1; continue
    grp = os.path.dirname(last.get("out", ""))
    if "rc" in last:
        if last["rc"] == 0:
            st["done"] += 1; done[grp] += 1; doneall.append((last.get("end_utc",""), last["out"], round(last.get("wall_s",0))))
        else:
            st["failed"] += 1; failed.append((f, last["out"], last["rc"], round(last.get("wall_s",0))))
    else:
        st["running"] += 1; running.append((f, last["out"], last.get("start_utc","")[11:19], last.get("job"), last.get("gpu")))
claimed = set(int(f.split("-")[-1]) if f[0].isdigit() is False else int(f) for f in os.listdir("claims") if f.replace("fastfail-","").isdigit())
print("tasks", len(tasks), "claims", dict(st))
print("unclaimed", len([i for i in range(len(tasks)) if i not in claimed]))
print("RUNNING:"); [print(" ", *r) for r in running]
print("FAILED:"); [print(" ", *r) for r in failed]
print("DONE by group:"); [print(" ", g, n) for g, n in sorted(done.items())]
print("last done:"); [print(" ", *r) for r in sorted(doneall)[-6:]]
