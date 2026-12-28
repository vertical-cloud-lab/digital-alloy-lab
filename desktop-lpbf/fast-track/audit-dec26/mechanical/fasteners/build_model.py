"""Build the current ft_model (499a3a4) in memory and save each part as BREP under /tmp/helperB/out/model-<state>/.
Read-only on the worktree (run with PYTHONDONTWRITEBYTECODE=1)."""
import sys, json, time, pathlib
sys.dont_write_bytecode = True
CAD = "/tmp/audit/desktop-lpbf/fast-track/cad"
sys.path.insert(0, CAD)
import ft_model as M
state = sys.argv[1] if len(sys.argv) > 1 else "FT-1"
kw = {}
for a in sys.argv[2:]:
    k, v = a.split("=")
    kw[k] = v
out = pathlib.Path(f"/tmp/helperB/out/model-{state}{'-' + '-'.join(kw.values()) if kw else ''}")
out.mkdir(parents=True, exist_ok=True)
t0 = time.time()
parts = M.build(state, **kw)
print(state, len(parts), "parts", round(time.time() - t0, 1), "s", flush=True)
idx = []
for i, p in enumerate(parts):
    bb = p.shape.BoundingBox()
    f = out / f"{i:03d}.brep"
    p.shape.exportBrep(str(f))
    idx.append(dict(i=i, name=p.name, pid=p.pid, group=getattr(p, "group", ""), bbox=[round(v, 3) for v in (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)], file=str(f)))
json.dump(idx, open(out / "index.json", "w"), indent=0)
print("saved", round(time.time() - t0, 1), "s")
