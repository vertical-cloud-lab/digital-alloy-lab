"""ft_checks.py's interference and beam checks with the simplified pieces swapped in (issue 391).

What changes in the assembled machine. Eleven of the 12 simplified pieces leave BYU with the geometry they were drawn
with: the holes, slits and notches taken off the vendor's job come back by hand at BYU (simplified.json, "byu"), and
an eased tolerance moves no nominal surface. The one shape that changes is the Ø40 substrate disc, MK-05-S: Ø39.60
instead of Ø39.80 in the Ø40.00 bore. So the checks run with every MK-05 part in ft_model cut down to Ø39.60 about
its own axis (holes kept), for the states that carry the Ø40 bed.

    python desktop-lpbf/pareto/outsourced-parts/checks_swap.py <lane>     # lane: ft0 | ft1 | d40, one per process
    python desktop-lpbf/pareto/outsourced-parts/checks_swap.py merge      # -> out/checks/checks_swap.json and .md

Each lane is ft_checks.py's own state run (interference with OpenCascade's exact booleans, the scanned-beam cone, the
gas and vacuum lines, the fiber route), the same calls as fast-track/cad/out/checks.json's run r3; the sweeps, door,
camera and gas tables (ft_checks.py's tail) are not re-run: none of them involves the substrate's rim.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parents[1] / "fast-track" / "cad"
OUTC = HERE / "out" / "checks"
D_NEW = 39.60
LANES = {"ft0": ("FT-0", "FT-0"), "ft1": ("FT-1", "FT-1"), "d40": ("FT-1", "FT-1 (bed d40)")}


def install(M, log):
    import cadquery as cq
    orig = M.build

    def build(*a, **k):
        parts = orig(*a, **k)
        for p in parts:
            if getattr(p, "pid", None) == "MK-05":
                bb = p.shape.BoundingBox()
                cx, cy = (bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2
                d_old = max(bb.xmax - bb.xmin, bb.ymax - bb.ymin)
                cut = cq.Solid.makeCylinder(D_NEW / 2, bb.zmax - bb.zmin + 2.0, cq.Vector(cx, cy, bb.zmin - 1.0))
                v0 = p.shape.Volume()
                p.shape = p.shape.intersect(cut)
                log.append(dict(state=a[0] if a else k.get("state"), bed=k.get("bed"), name=p.name,
                                d_old=round(d_old, 3), d_new=D_NEW, vol_old=round(v0, 1),
                                vol_new=round(p.shape.Volume(), 1)))
        return parts
    M.build = build


def lane(name):
    st, key = LANES[name]
    sys.path.insert(0, str(CAD))
    os.chdir(CAD)
    import ft_model as M
    import ft_checks as C
    log = []
    install(M, log)
    OUTC.mkdir(parents=True, exist_ok=True)
    C.OUT = OUTC
    C.PARTIAL = f"checks-{name}.json"
    os.environ["FT_CHECKS_KEYS"] = key
    sys.argv = [sys.argv[0], st]
    t0 = time.time()
    C.main()
    p = OUTC / C.PARTIAL
    res = json.loads(p.read_text())
    seen = {}
    for e in log:
        seen.setdefault((e["state"], e["bed"], e["name"]), e)
    res["swap_log"] = list(seen.values())
    res["lane"], res["key"], res["wall_s"] = name, key, round(time.time() - t0)
    p.write_text(json.dumps(res, indent=1, default=str))
    print(f"{name}: {key} done in {time.time() - t0:.0f} s; MK-05 parts swapped: {len(seen)}")


def merge():
    base = json.loads((CAD / "out" / "checks.json").read_text())
    out = dict(note=__doc__.split("\n\n")[1].replace("\n", " "), d_new_mm=D_NEW, lanes={})
    md = ["# ft_checks with the simplified pieces swapped in (issue 391)", "",
          out["note"], "",
          "| state | parts | MK-05 parts swapped | clashes | designed contacts | beam hits | nearest to the beam "
          "| as drawn (r3): clashes, beam hits |", "|---|---|---|---|---|---|---|---|"]
    for name, (st, key) in LANES.items():
        p = OUTC / f"checks-{name}.json"
        if not p.exists():
            md.append(f"| {key} | not run | | | | | | |")
            continue
        r = json.loads(p.read_text())
        s = r["states"][key]
        b = base["states"].get(key, {})
        near = "; ".join(f"{n.get('part', n.get('name', '?'))[:40]} {n.get('clearance_mm', n.get('d_mm', '?'))}"
                         for n in (s.get("beam_nearest") or [])[:2]) if s.get("beam_nearest") else ""
        out["lanes"][name] = dict(key=key, n_parts=s["n_parts"], clashes=s["clashes"], n_contacts=len(s["contacts"]),
                                  beam_hits=s["beam_hits"], beam_nearest=s.get("beam_nearest"),
                                  swapped=r.get("swap_log"), runtime_s=r.get("runtime_s"),
                                  as_drawn=dict(clashes=len(b.get("clashes", [])), beam_hits=len(b.get("beam_hits", [])),
                                                n_contacts=len(b.get("contacts", []))))
        md.append(f"| {key} | {s['n_parts']} | {len(r.get('swap_log') or [])} | {len(s['clashes'])} | "
                  f"{len(s['contacts'])} | {len(s['beam_hits'])} | {near} | {len(b.get('clashes', []))}, "
                  f"{len(b.get('beam_hits', []))} |")
    (OUTC / "checks_swap.json").write_text(json.dumps(out, indent=1, default=str))
    (OUTC / "checks_swap.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg in LANES:
        lane(arg)
    elif arg == "merge":
        merge()
    else:
        sys.exit(__doc__)
