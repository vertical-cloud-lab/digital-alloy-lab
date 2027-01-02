"""Overflow bin and brush cartridge: exact overlaps in states that move several motion groups at once.

analysis/interference.py sweeps one motion group at a time. The bin's clamp is worked with other things moved: a crank is turned
with the chamber door anywhere between shut and open, the left crank is turned with the right one already released, the bin slides
out with both shafts turned, and the build module passes the bin's grip block with the Z arm released. This script poses those
combinations and intersects (exact OpenCascade boolean on the B-rep) every pair in which one part is the bin's, the brush
cartridge's or was changed for them, and at least one of the two has moved in that state. A pair that interference.py lists in
JOINTS (a lobe on its shaft, a crank welded to its shaft's end) is a designed contact: it is counted, not reported.

Run:  /tmp/venv/bin/python desktop-lpbf/analysis/mech/bin_states.py [M50|S25|L75]
      (LPBF_BRUSH=1 draws the brush cartridge, LPBF_MONITORING=1 the monitoring hardware, as everywhere)
Writes analysis/out/mech/bin_states-<module>[-brush][-monitoring].md and .json; exits 1 if any other pair overlaps. About two minutes.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "cad"))
sys.path.insert(0, str(HERE.parent))
import lpbf_low as M  # noqa: E402
from interference import VOL_TOL, is_joint  # noqa: E402

OUT = HERE.parent / "out" / "mech"
KEYS = ("Overflow", "Brush", "brush", "Cross-flow outlet plenum", "Blade holder", "HSS recoater blade", "Blade-cartridge grip fin",
        "Bin-sensor", "Bin-shaft")


def bbox(shape):
    b = shape.BoundingBox()
    return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


def boxes_meet(a, b):
    return all(a[2 * i] < b[2 * i + 1] and b[2 * i] < a[2 * i + 1] for i in range(3))


def states():
    rel = dict(M.BIN_RELEASED, gdoor=515.0)                       # both shafts turned, the guard door open
    st = {"as drawn (bin clamped, doors shut)": {}, "bin released": dict(rel)}
    for s in (1.5, 3.0, 13.0, 33.0, 63.0, 103.0, 153.0, 203.0, 263.0):
        st[f"bin {s:.1f} mm along its way out"] = dict(rel, bin=s)
    for s in (60.0, 106.0, 160.0, 206.0):
        st[f"recoater at {s:.0f} mm"] = {"recoater": s}
    lm = M.MOTION["module"]["hi"]
    for f in (0.04, 0.08, 0.12, 0.2, 0.3, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.8, 0.9, 1.0):
        st[f"module {f * lm:.0f} mm along its way out"] = {"zstage": M.MP.ZSTAGE_RELEASE, "module": f * lm, "gdoor": 515.0}
    for d in (30.0, 45.0, 60.0, 95.0):
        st[f"chamber door at {d:.0f} deg, bin clamped"] = {"door": d}
    st["reservoir out"] = {"cartridge": -125.0}
    for a in range(-165, 0, 15):
        st[f"right crank at {a} deg"] = {"bincrank": float(a)}
        st[f"left crank at {-a} deg, right crank released"] = {"bincrankl": float(-a), "bincrank": -180.0}
        for d in (30.0, 60.0, 95.0):
            st[f"right crank at {a} deg, door at {d:.0f} deg"] = {"bincrank": float(a), "door": d}
            st[f"left crank at {-a} deg, right crank released, door at {d:.0f} deg"] = {"bincrankl": float(-a), "bincrank": -180.0, "door": d}
    st["both cranks released, lobes not yet down"] = {"bincrankl": 180.0, "bincrank": -180.0}
    for d in (50.0, 60.0, 70.0, 75.0, 80.0, 85.0, 90.0, 95.0):
        st[f"bin released, door at {d:.0f} deg"] = dict(rel, door=d)
        st[f"bin clamped, door at {d:.0f} deg"] = {"door": d}
    return st


def main():
    t0 = time.time()
    module = sys.argv[1] if len(sys.argv) > 1 else "M50"
    parts = M.build(module=module)
    key = [any(k in p.name for k in KEYS) for p in parts]
    base = [bbox(s) for s in M.posed(parts, {})]
    designed, bad, n_pairs = {}, [], 0
    st = states()
    for label, pose in st.items():
        shapes = M.posed(parts, pose)
        moved = [M.part_location(p, pose) is not None for p in parts]
        boxes = [bbox(s) if m else base[i] for i, (s, m) in enumerate(zip(shapes, moved))]
        first = label.startswith("as drawn")
        for i, p in enumerate(parts):
            if "context" in p.tags:
                continue
            for j in range(i + 1, len(parts)):
                q = parts[j]
                if "context" in q.tags or not (key[i] or key[j]):
                    continue
                if not first and not (moved[i] or moved[j]):
                    continue                                   # neither has moved: the first state covers the pair
                if not first and moved[i] and moved[j] and p.group == q.group:
                    continue                                   # both move together
                if not boxes_meet(boxes[i], boxes[j]):
                    continue
                n_pairs += 1
                try:
                    v = shapes[i].intersect(shapes[j]).Volume()
                except Exception:                              # a failed boolean is reported, not passed
                    v = float("nan")
                if v == v and v <= VOL_TOL:
                    continue
                why = is_joint(p.name, q.name)
                if why and v == v:
                    d = designed.setdefault((p.name, q.name), {"a": p.name, "b": q.name, "why": why, "states": 0, "max_mm3": 0.0})
                    d["states"] += 1
                    d["max_mm3"] = max(d["max_mm3"], round(v, 1))
                else:
                    bad.append({"state": label, "a": p.name, "b": q.name, "mm3": None if v != v else round(v, 1)})
    tag = module + ("-brush" if M.BRUSH_ON else "") + ("-monitoring" if os.environ.get("LPBF_MONITORING") else "")
    res = {"module": module, "brush": bool(M.BRUSH_ON), "monitoring": bool(os.environ.get("LPBF_MONITORING")), "n_parts": len(parts),
           "n_states": len(st), "states": list(st), "pairs_intersected": n_pairs, "vol_tol_mm3": VOL_TOL,
           "designed_contacts": list(designed.values()), "overlaps": bad, "runtime_s": round(time.time() - t0, 1)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"bin_states-{tag}.json").write_text(json.dumps(res, indent=1) + "\n")
    md = [f"# Overflow bin and brush cartridge: overlaps in combined states ({tag})", "",
          "Generated by `analysis/mech/bin_states.py`. `analysis/interference.py` sweeps one motion group at a time; here several are "
          "moved at once (each crank at eleven angles of its half turn with the chamber door shut and at 30, 60 and 95 degrees, the left "
          "crank with the right one released, the bin clamped and released with the door at eight angles, the module along its way "
          "out with the Z arm released).", "",
          f"- {len(parts)} parts, {len(st)} states, {n_pairs} pairs intersected exactly (OpenCascade), tolerance {VOL_TOL} mm³.",
          f"- **Overlaps that are not designed contacts: {len(bad)}.**",
          f"- Designed contacts met (listed in `interference.py`'s `JOINTS`): {len(designed)} pairs.", ""]
    if bad:
        md += ["| State | Part | Part | Shared volume (mm³) |", "|---|---|---|---|"]
        md += [f"| {b['state']} | {b['a']} | {b['b']} | {b['mm3'] if b['mm3'] is not None else 'boolean failed'} |" for b in bad]
        md.append("")
    md += ["| Designed contact | Why | States it shows in | Largest shared volume (mm³) |", "|---|---|---|---|"]
    md += [f"| {d['a'][:60]} / {d['b'][:60]} | {d['why']} | {d['states']} | {d['max_mm3']} |" for d in designed.values()]
    md += ["", "States: " + "; ".join(st) + ".", ""]
    (OUT / f"bin_states-{tag}.md").write_text("\n".join(md))
    print(f"{tag}: {len(parts)} parts, {len(st)} states, {n_pairs} pairs, designed contacts {len(designed)}, other overlaps {len(bad)}, "
          f"{time.time() - t0:.0f} s")
    for b in bad:
        print("  ", b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
