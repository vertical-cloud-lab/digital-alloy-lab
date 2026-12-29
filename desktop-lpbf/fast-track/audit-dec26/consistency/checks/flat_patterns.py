"""Do the committed flat patterns and the committed piece table match what the drawing source draws? (C-34)

`fab/parts.py` writes two things a buyer uses: the flat patterns of the sheet pieces (`fab/out/dxf/*.dxf`, the cut
files a sheet cutter is sent) and the piece table (`fab/out/pieces.json`, from which stock rows and hours are made).
Both are committed. This script builds the pieces from a head's own source, without writing into the checkout, and
compares:

- each committed DXF (outline polyline and circles, read by a small parser of my own) with the outline and holes the
  source gives the same piece;
- each committed `pieces.json` record's stock and bounding box with the built piece.

    python flat_patterns.py <fast-track dir of a checkout, source> <fast-track dir holding the committed out/> <out.json>

The two directories may be the same checkout or different heads (for example the scratch merge as source and
PR 294's committed files). Needs cadquery and shapely. Run with the checkouts read-only in mind: nothing is written
into them.
"""
from __future__ import annotations

import json
import pathlib
import sys


def read_dxf(path: pathlib.Path) -> dict:
    """Outline vertices of every LWPOLYLINE and (x, y, d) of every CIRCLE in the ENTITIES section."""
    lines = path.read_text(errors="replace").splitlines()
    pairs = [(lines[i].strip(), lines[i + 1].strip()) for i in range(0, len(lines) - 1, 2)]
    ents, cur, on = [], None, False
    for code, val in pairs:
        if code == "2" and val == "ENTITIES":
            on = True
            continue
        if not on:
            continue
        if code == "0":
            if cur:
                ents.append(cur)
            if val == "ENDSEC":
                break
            cur = {"type": val, "x": [], "y": [], "r": None}
        elif cur is not None:
            if code == "10":
                cur["x"].append(float(val))
            elif code == "20":
                cur["y"].append(float(val))
            elif code == "40":
                cur["r"] = float(val)
    polys = [list(zip(e["x"], e["y"])) for e in ents if e["type"] == "LWPOLYLINE"]
    circles = sorted((round(e["x"][0], 3), round(e["y"][0], 3), round(2 * e["r"], 3)) for e in ents
                     if e["type"] == "CIRCLE" and e["x"])
    others = sorted({e["type"] for e in ents} - {"LWPOLYLINE", "CIRCLE"})
    return dict(polys=polys, circles=circles, others=others)


def bbox(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return [round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3)]


def main():
    src = pathlib.Path(sys.argv[1]).resolve()
    com = pathlib.Path(sys.argv[2]).resolve()
    out_path = pathlib.Path(sys.argv[3])
    sys.path.insert(0, str(src / "cad"))
    sys.path.insert(0, str(src / "fab"))
    import parts as PT  # noqa: E402

    built = {}
    for pc in PT.build_all():
        built.setdefault(pc.pid, pc)

    flat = []
    for dxf in sorted((com / "fab" / "out" / "dxf").glob("*.dxf")):
        pid = dxf.stem
        d = read_dxf(dxf)
        pc = built.get(pid)
        row = dict(piece=pid, committed_outline_mm=bbox(d["polys"][0]) if d["polys"] else None,
                   committed_outline_points=len(d["polys"][0]) if d["polys"] else 0, committed_holes=len(d["circles"]),
                   committed_other_entities=d["others"])
        if pc is None or not getattr(pc, "sheet", None) or not pc.sheet.get("outline"):
            row["verdict"] = "the source draws no flat pattern for this piece"
        else:
            o = [tuple(q) for q in pc.sheet["outline"]]
            holes = sorted((round(x, 3), round(y, 3), round(dd, 3)) for x, y, dd in pc.sheet.get("holes", []))
            row["source_outline_mm"] = bbox(o)
            row["source_outline_points"] = len(o)
            row["source_holes"] = len(holes)
            same_outline = len(o) == len(d["polys"][0]) and all(
                abs(a[0] - b[0]) < 0.01 and abs(a[1] - b[1]) < 0.01 for a, b in zip(o, d["polys"][0]))
            same_holes = len(holes) == len(d["circles"]) and all(
                max(abs(a[i] - b[i]) for i in range(3)) < 0.01 for a, b in zip(holes, d["circles"]))
            row["verdict"] = "same" if same_outline and same_holes else "differs"
            if not same_outline:
                row["outline"] = "differs"
            if not same_holes:
                row["holes"] = "differ"
        flat.append(row)
    missing = sorted(pid for pid, pc in built.items() if getattr(pc, "sheet", None) and pc.sheet.get("outline")
                     and not (com / "fab" / "out" / "dxf" / (pid + ".dxf")).exists())

    table = []
    pj = com / "fab" / "out" / "pieces.json"
    if pj.exists():
        spec = json.loads(pj.read_text())
        seen = set()
        for rec in spec["pieces"]:
            pid = rec.get("pid") or rec.get("id")
            if pid in seen:
                continue
            seen.add(pid)
            pc = built.get(pid)
            if pc is None:
                table.append(dict(piece=pid, verdict="in the committed table, not built by the source"))
                continue
            diff = {}
            if rec.get("stock") != pc.stock:
                diff["stock"] = [rec.get("stock"), pc.stock]
            bb = pc.solid.BoundingBox() if pc.solid is not None else None
            cb = rec.get("bbox")
            if bb is not None and cb and len(cb) == 6:
                # the table's bbox is xmin, xmax, ymin, ymax, zmin, zmax
                a = sorted([round(cb[1] - cb[0], 2), round(cb[3] - cb[2], 2), round(cb[5] - cb[4], 2)])
                b = sorted([round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)])
                if any(abs(x - y) > 0.05 for x, y in zip(a, b)):
                    diff["size_mm"] = [a, b]
            if pc.solid is not None and rec.get("volume_cm3") is not None:
                v = pc.solid.Volume() / 1000.0
                if abs(v - rec["volume_cm3"]) > max(0.02, 0.005 * v):
                    diff["volume_cm3"] = [rec["volume_cm3"], round(v, 2)]
            if diff:
                table.append(dict(piece=pid, verdict="differs", **diff))
        for pid in sorted(set(built) - seen):
            table.append(dict(piece=pid, verdict="built by the source, not in the committed table"))
        made = spec.get("made")
    else:
        made = None

    res = dict(source=str(src).replace("/tmp/ft/", "PR ").replace("/desktop-lpbf/fast-track", ""),
               committed=str(com).replace("/tmp/ft/", "PR ").replace("/desktop-lpbf/fast-track", ""),
               pieces_built=len(built), flat_patterns=flat, flat_patterns_the_source_draws_with_no_committed_file=missing,
               committed_piece_table_made=made, piece_table_rows_that_differ=table)
    out_path.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print("flat patterns:", {r["piece"]: r["verdict"] for r in flat})
    print("no committed file:", missing)
    print("piece table rows that differ:", len(table), [(r["piece"], r["verdict"]) for r in table][:20])


if __name__ == "__main__":
    main()
