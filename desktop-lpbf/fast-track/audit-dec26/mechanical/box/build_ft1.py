"""Build the current FT-1 model from PR 294's ft_model.py (read-only import) and save each part as BREP + a table.
Usage: build_ft1.py <cad dir> <out dir> [state] [lid_open]"""
import sys, json, pathlib, time, os
cad = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
state = sys.argv[3] if len(sys.argv) > 3 else "FT-1"
lid_open = len(sys.argv) > 4 and sys.argv[4] == "open"
os.chdir(out)                      # any stray relative writes land in the scratch dir
sys.path.insert(0, str(cad))
sys.dont_write_bytecode = True
import ft_model as M
t0 = time.time()
parts = M.build(state, lid_open=lid_open)
print(f"{state}: {len(parts)} parts in {time.time() - t0:.1f} s")
from OCP.BRepTools import BRepTools
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
rows = []
tag = state.lower().replace("-", "") + ("_open" if lid_open else "")
(out / tag).mkdir(exist_ok=True)
for i, p in enumerate(parts):
    shp = p.shape.wrapped
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(shp, b, False, False)
    if b.IsVoid():
        continue
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(shp, g)
    f = out / tag / f"{i:03d}.brep"
    BRepTools.Write_s(shp, str(f))
    rows.append(dict(i=i, name=p.name, pid=p.pid, sub=p.sub, group=p.group, bb=[round(v, 2) for v in b.Get()], vol=round(g.Mass(), 1)))
json.dump(rows, open(out / f"{tag}_parts.json", "w"), indent=0)
json.dump({k: v for k, v in M.levels(state).items() if isinstance(v, (int, float))}, open(out / f"{tag}_levels.json", "w"), indent=1)
print("saved", len(rows))
