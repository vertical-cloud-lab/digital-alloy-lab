"""Build FT-1 from the branch's ft_model.py and save each part as BREP + a table (after audit 2's build_ft1.py)."""
import sys, json, pathlib, time, os
cad = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
state = sys.argv[3] if len(sys.argv) > 3 else "FT-1"
os.chdir(out)
sys.path.insert(0, str(cad))
sys.dont_write_bytecode = True
import ft_model as M
t0 = time.time()
parts = M.build(state)
print(f"{state}: {len(parts)} parts in {time.time() - t0:.1f} s", flush=True)
from OCP.BRepTools import BRepTools
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
rows = []
(out / "parts").mkdir(exist_ok=True)
for i, p in enumerate(parts):
    shp = p.shape.wrapped
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(shp, b, False, False)
    if b.IsVoid():
        continue
    BRepTools.Write_s(shp, str(out / "parts" / f"{i:03d}.brep"))
    rows.append(dict(i=i, name=p.name, pid=p.pid, sub=p.sub, group=p.group, color=list(p.color) if hasattr(p.color, '__iter__') else p.color,
                     bb=[round(v, 2) for v in b.Get()]))
json.dump(rows, open(out / "parts.json", "w"), indent=0)
lv = {k: v for k, v in M.levels(state).items() if isinstance(v, (int, float))}
json.dump(lv, open(out / "levels.json", "w"), indent=1)
json.dump({k: (list(v) if isinstance(v, tuple) else v) for k, v in M.P.items() if isinstance(v, (int, float, tuple, str))}, open(out / "P.json", "w"), indent=1, default=str)
print("saved", len(rows), "in", round(time.time() - t0, 1), "s")
