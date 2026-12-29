"""Which made parts change when the box's numbers change? (FT-1 audit, consistency, C-01)

The made parts are drawn by `fab/parts.py` from `cad/ft_model.py`, which takes two numbers from the Saginaw box:
the door's inner face above the inside floor (`ef_saginaw.LID_IN`, 226.52 mm, measured on Saginaw's STEP) and the
wall thickness (`P["box_t"]`, 1.905 mm). The Wiegmann that is coming publishes neither. This script builds every
piece twice, once as committed and once with one of those numbers changed, and lists the pieces whose finished
solid, stock or hole table differ. It answers: which made parts must wait for the box to be measured, and by how
much does each move per millimeter?

It runs the branch's own `fab/parts.py` (so it shows what that script would draw), with my own comparison on top.
One scenario per process, because `parts.py` reads the levels at import:

    python box_sensitivity.py <fast-track dir of a checkout> one <d_lid_mm> <box_t_mm> <out.json>
    python box_sensitivity.py <fast-track dir of a checkout> all <out.json>      # runs the scenarios below

Needs cadquery and shapely. Nothing is written into the checkout.
"""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys

SCENARIOS = [
    ("as committed (Saginaw)", 0.0, None),
    ("door's inner face 1.0 mm lower", -1.0, None),
    ("door's inner face 5.0 mm lower", -5.0, None),
    ("door's inner face 5.0 mm higher", +5.0, None),
    ("wall 16 gauge (1.52 mm) in place of 1.905", 0.0, 1.52),
]


def one(ft: pathlib.Path, d_lid: float, box_t: float | None) -> dict:
    sys.path.insert(0, str(ft / "cad"))
    sys.path.insert(0, str(ft / "fab"))
    import ft_model as M  # noqa: E402
    import ef_saginaw as EFS  # noqa: E402

    EFS.LID_IN = EFS.LID_IN + d_lid
    if box_t is not None:
        M.P["box_t"] = box_t
    import parts as PT  # noqa: E402  (reads M.levels() at import)

    out = {"levels": {k: round(v, 3) for k, v in PT.L_BOX.items() if isinstance(v, float)}, "pieces": {}}
    for pc in PT.build_all():
        bb = pc.solid.BoundingBox() if pc.solid is not None else None
        rec = dict(
            name=pc.name, mk=pc.mk, route=pc.route, state=pc.state, stock=pc.stock,
            size=[round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)] if bb else None,
            vol_cm3=round(pc.solid.Volume() / 1000.0, 3) if pc.solid is not None else None,
            n_holes=pc.n_holes(),
            hole_notes=[str(h.get("note", "")) if isinstance(h, dict) else str(h) for h in pc.holes],
            unresolved=[n for n in pc.notes if "NOT RESOLVED" in n],
        )
        key = pc.pid
        k = 2
        while key in out["pieces"]:                 # the same id built for two states (box and cube)
            key = "%s#%d" % (pc.pid, k)
            k += 1
        out["pieces"][key] = rec
    return out


def compare(base: dict, other: dict) -> list[dict]:
    rows = []
    for pid, b in base["pieces"].items():
        o = other["pieces"].get(pid)
        if o is None:
            rows.append(dict(piece=pid, name=b["name"], change="not built"))
            continue
        diff = {}
        if b["size"] != o["size"]:
            diff["size_mm"] = [b["size"], o["size"]]
        if b["vol_cm3"] is not None and abs(b["vol_cm3"] - o["vol_cm3"]) > 0.002:
            diff["vol_cm3"] = [b["vol_cm3"], o["vol_cm3"]]
        if b["stock"] != o["stock"]:
            diff["stock"] = [b["stock"], o["stock"]]
        if b["n_holes"] != o["n_holes"]:
            diff["n_holes"] = [b["n_holes"], o["n_holes"]]
        if b["hole_notes"] != o["hole_notes"]:
            diff["hole_notes"] = True
        if b["unresolved"] != o["unresolved"]:
            diff["unresolved"] = [len(b["unresolved"]), len(o["unresolved"])]
        if diff:
            rows.append(dict(piece=pid, name=b["name"], mk=b["mk"], state=b["state"], route=b["route"], **diff))
    return rows


def main() -> None:
    ft = pathlib.Path(sys.argv[1]).resolve()
    mode = sys.argv[2]
    if mode == "one":
        d_lid, box_t, dst = float(sys.argv[3]), sys.argv[4], sys.argv[5]
        res = one(ft, d_lid, None if box_t == "none" else float(box_t))
        pathlib.Path(dst).write_text(json.dumps(res, indent=1))
        return
    dst = pathlib.Path(sys.argv[3])
    tmp = pathlib.Path(os.environ.get("TMPDIR", "/tmp")) / "box_sensitivity"
    tmp.mkdir(exist_ok=True)
    runs = []
    for i, (label, d_lid, box_t) in enumerate(SCENARIOS):
        f = tmp / ("s%d.json" % i)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        subprocess.run([sys.executable, __file__, str(ft), "one", str(d_lid), "none" if box_t is None else str(box_t),
                        str(f)], check=True, env=env, cwd=str(tmp), stdout=subprocess.DEVNULL)
        runs.append((label, d_lid, box_t, json.loads(f.read_text())))
    base = runs[0][3]
    report = dict(
        checkout=str(ft), n_pieces=len(base["pieces"]), levels_as_committed=base["levels"],
        unresolved_as_committed={p: r["unresolved"] for p, r in base["pieces"].items() if r["unresolved"]},
        scenarios=[dict(label=label, d_lid_mm=d_lid, box_t_mm=box_t, levels=r["levels"], changed=compare(base, r))
                   for label, d_lid, box_t, r in runs[1:]],
    )
    dst.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
    for sc in report["scenarios"]:
        print("==", sc["label"], ": %d of %d pieces change" % (len(sc["changed"]), report["n_pieces"]))
        for row in sc["changed"]:
            print("  ", row["piece"], "|", row["name"][:60], "|", {k: v for k, v in row.items()
                                                                    if k not in ("piece", "name", "mk", "state", "route")})


if __name__ == "__main__":
    main()
