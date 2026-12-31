"""Build FT-1 with the Thorlabs piston on the Ø40 bed at one plate height and cache every part as BREP (for fit_check.py).

Run:  python _build_cache.py <pz> [piston]   ->  /tmp/ft-fit-cache/<piston>-d40-pz<pz>/
"""
import json
import pathlib
import sys
import time

CAD = pathlib.Path(__file__).resolve().parents[2] / "cad"
sys.path.insert(0, str(CAD))
import ft_model as M  # noqa: E402

pz = float(sys.argv[1])
piston = sys.argv[2] if len(sys.argv) > 2 else "thorlabs"
out = pathlib.Path("/tmp/ft-fit-cache") / f"{piston}-d40-pz{pz:+.1f}"
out.mkdir(parents=True, exist_ok=True)
t0 = time.time()
parts = M.build("FT-1", pz=pz, piston=piston, bed="d40")
idx = []
for i, p in enumerate(parts):
    f = out / f"{i:04d}.brep"
    p.shape.exportBrep(str(f))
    idx.append(dict(i=i, name=p.name, pid=p.pid, sub=p.sub, group=p.group, file=f.name))
(out / "index.json").write_text(json.dumps(idx, indent=1))
print(f"{out}: {len(parts)} parts in {time.time() - t0:.0f} s")
