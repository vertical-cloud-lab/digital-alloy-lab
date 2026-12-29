"""Which made parts change when the box's numbers change? (FT-1 audit, consistency, C-01)

The made parts are drawn by `fab/parts.py` from `cad/ft_model.py`, which takes two numbers from the Saginaw box:
the door's inner face above the inside floor (`ef_saginaw.LID_IN`, 226.52 mm, measured on Saginaw's STEP) and the
wall thickness (`P["box_t"]`, 1.905 mm). The Wiegmann that is coming publishes neither. This script builds every
piece twice, once as committed and once with one of those numbers changed, and lists the pieces whose finished
solid, stock or hole table differ. It answers: which made parts must wait for the box to be measured, and by how
much does each move per millimeter?

Two more numbers come from how the Saginaw mounts: the support rails sit under its back's mounting holes, 10.50 in.
apart (`P["rail_dy"]`), and its back lies flat on the rails. The Wiegmann stands on outside feet whose holes are
9.50 in. apart (catalog) and whose thickness is not published. The last two scenarios move the rails to the feet
and lower the rails' top by a foot's thickness, and also list the frame's cut-to-length rows (`bought_frame()`).

It runs the branch's own `fab/parts.py` (so it shows what that script would draw), with my own comparison on top.
One scenario per process, because `parts.py` reads the levels at import:

    python box_sensitivity.py <fast-track dir of a checkout> one '<json scenario>' <out.json>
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
    ("as committed (Saginaw)", {}),
    ("door's inner face 1.0 mm lower", {"d_lid": -1.0}),
    ("door's inner face 5.0 mm lower", {"d_lid": -5.0}),
    ("door's inner face 5.0 mm higher", {"d_lid": 5.0}),
    ("wall 16 gauge (1.52 mm) in place of 1.905", {"box_t": 1.52}),
    ("support rails under the Wiegmann's feet, 9.50 in. apart in place of 10.50", {"rail_dy_in": 4.75}),
    ("rails' top 3.0 mm lower (a foot of that thickness under the box)", {"foot_t": 3.0}),
]


def one(ft: pathlib.Path, sc: dict) -> dict:
    sys.path.insert(0, str(ft / "cad"))
    sys.path.insert(0, str(ft / "fab"))
    import ft_model as M  # noqa: E402
    import ef_saginaw as EFS  # noqa: E402

    EFS.LID_IN = EFS.LID_IN + sc.get("d_lid", 0.0)
    if "box_t" in sc:
        M.P["box_t"] = sc["box_t"]
    if "rail_dy_in" in sc:
        M.P["rail_dy"] = sc["rail_dy_in"] * 25.4
    import parts as PT  # noqa: E402  (reads M.levels() and frame() at import)
    if "foot_t" in sc:
        PT.FR["z_rail_top"] -= sc["foot_t"]

    out = {"levels": {k: round(v, 3) for k, v in PT.L_BOX.items() if isinstance(v, float)}, "pieces": {},
           "frame": [[str(r[0])[:70], r[1], r[2]] for r in PT.bought_frame() if isinstance(r[2], (int, float))]}
    for pc in PT.build_all():
        bb = pc.solid.BoundingBox() if pc.solid is not None else None
        rec = dict(
            name=pc.name, mk=pc.mk, route=pc.route, state=pc.state, stock=pc.stock,
            size=[round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)] if bb else None,
            vol_cm3=round(pc.solid.Volume() / 1000.0, 3) if pc.solid is not None else None,
            n_holes=pc.n_holes(),
            hole_xyz=sorted([round(float(v), 2) for h in pc.holes if isinstance(h, dict)
                             for p3 in h.get("pts", []) for v in p3]),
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
        if b["hole_xyz"] != o["hole_xyz"]:
            diff["holes_moved"] = True
        if b["unresolved"] != o["unresolved"]:
            diff["unresolved"] = [len(b["unresolved"]), len(o["unresolved"])]
        if diff:
            rows.append(dict(piece=pid, name=b["name"], mk=b["mk"], state=b["state"], route=b["route"], **diff))
    return rows


def main() -> None:
    ft = pathlib.Path(sys.argv[1]).resolve()
    mode = sys.argv[2]
    if mode == "one":
        res = one(ft, json.loads(sys.argv[3]))
        pathlib.Path(sys.argv[4]).write_text(json.dumps(res, indent=1))
        return
    dst = pathlib.Path(sys.argv[3])
    tmp = pathlib.Path(os.environ.get("TMPDIR", "/tmp")) / "box_sensitivity"
    tmp.mkdir(exist_ok=True)
    runs = []
    for i, (label, sc) in enumerate(SCENARIOS):
        f = tmp / ("s%d.json" % i)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        if f.exists():
            f.unlink()
        r = subprocess.run([sys.executable, __file__, str(ft), "one", json.dumps(sc), str(f)], env=env, cwd=str(tmp),
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        if r.returncode:                              # the drawing script's own check refused the scenario
            tb = [ln.strip() for ln in r.stderr.strip().splitlines()]
            where = [ln for ln in tb if ln.startswith("File ") and "parts.py" in ln]
            err = dict(error=tb[-1], where=where[-1].replace(str(ft), "fast-track") if where else "",
                       line=tb[tb.index(where[-1]) + 1] if where else "")
            runs.append((label, sc, err))
        else:
            runs.append((label, sc, json.loads(f.read_text())))
    base = runs[0][2]

    def frame_diff(o):
        return [dict(row=a[0], qty=a[1], mm=[a[2], b[2]]) for a, b in zip(base["frame"], o["frame"]) if a[2] != b[2]]

    report = dict(
        checkout="desktop-lpbf/fast-track of the head given on the command line", n_pieces=len(base["pieces"]),
        levels_as_committed=base["levels"], frame_as_committed=base["frame"],
        unresolved_as_committed={p: r["unresolved"] for p, r in base["pieces"].items() if r["unresolved"]},
        scenarios=[dict(label=label, change=sc, levels=r["levels"], pieces_changed=compare(base, r),
                        frame_rows_changed=frame_diff(r)) if "error" not in r else
                   dict(label=label, change=sc, refused_by_the_drawing_script=r) for label, sc, r in runs[1:]],
    )
    dst.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
    for sc in report["scenarios"]:
        if "refused_by_the_drawing_script" in sc:
            print("==", sc["label"], ": REFUSED by fab/parts.py:", sc["refused_by_the_drawing_script"])
            continue
        print("==", sc["label"], ": %d of %d pieces change; frame rows changed: %d"
              % (len(sc["pieces_changed"]), report["n_pieces"], len(sc["frame_rows_changed"])))
        for row in sc["pieces_changed"]:
            print("  ", row["piece"], "|", row["name"][:60], "|", {k: v for k, v in row.items()
                                                                    if k not in ("piece", "name", "mk", "state", "route")})
        for row in sc["frame_rows_changed"]:
            print("   FRAME", row)


if __name__ == "__main__":
    main()
