"""Run in the baseline worktree (PR 294's head): save the monitoring parts ft_model drew before issue 353 as BREP."""
import json, pathlib, sys
sys.path[:0] = ["."]
import ft_model as M
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
idx = {}
for s, kw in (("FT-0", {}), ("FT-1", {}), ("FT-1V", {})):
    for i, p in enumerate(M.build(s, **kw)):
        if p.sub != "monitoring":
            continue
        fn = f"{s}_{i:03d}.brep"
        p.shape.exportBrep(str(out / fn))
        idx.setdefault(s, []).append(dict(name=p.name, file=fn, color=p.color, opacity=p.opacity))
json.dump(idx, open(out / "index.json", "w"), indent=1)
print({k: len(v) for k, v in idx.items()})
