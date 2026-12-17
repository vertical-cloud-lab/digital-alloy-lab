"""Size the solids of the model parts collect.py did not size one by one (extrusions, plates, tubes
drawn under other names), from the BREP files collect.py left in /tmp/bom/brep.

Appends rows with build "*" to out/model-solids.csv: one row a solid, with its oriented bounding box
(l0 >= l1 >= l2, mm). Run after collect.py, in the same session (the BREP files live in /tmp).
"""
from __future__ import annotations

import csv
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import collect  # noqa: E402

OUT = HERE / "out"


def size(args):
    name, pid = args
    import cadquery as cq
    f = collect.BREP / (collect._key(name) + ".brep")
    if not f.exists():
        return []
    try:
        shp = cq.Shape.importBrep(str(f))
        sols = shp.Solids()
    except Exception:  # noqa: BLE001
        return []
    rows = []
    for j, s in enumerate(sols[:400]):
        try:
            e = collect._obb(s)
            c = s.Center()
            rows.append(dict(build="*", name=name, pid=pid, j=j, l0=round(e[0], 2), l1=round(e[1], 2), l2=round(e[2], 2),
                             volume_mm3=round(s.Volume(), 2), cx=round(c.x, 2), cy=round(c.y, 2), cz=round(c.z, 2)))
        except Exception:  # noqa: BLE001
            pass
    return rows


def main():
    sol = list(csv.DictReader(open(OUT / "model-solids.csv")))
    have = {s["name"] for s in sol}
    parts = {}
    for r in csv.DictReader(open(OUT / "model-parts.csv")):
        if r["name"] not in have and r["pid"]:
            parts[r["name"]] = r["pid"]
    with Pool(4) as pool:
        res = pool.map(size, sorted(parts.items()), chunksize=8)
    new = [r for rows in res for r in rows]
    with open(OUT / "model-solids.csv", "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sol[0]))
        w.writerows(new)
    print(f"sized {len(new)} solids of {len(parts)} more parts")


if __name__ == "__main__":
    main()
