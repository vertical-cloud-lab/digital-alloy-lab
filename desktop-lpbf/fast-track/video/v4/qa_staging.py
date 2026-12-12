"""Video v4 (#363): nothing staged floats, and everything put in ends where it belongs.

For each chapter, from the same scene the render draws (anim4.build):

- every staging group sits on a table top, a table's lower shelf or the floor (its base height);
- every piece of a group is held up: it reaches the group's base, or touches a piece that is held up;
- at the chapter's end, every piece the chapter put in is at its place (offset 0) or hidden.

    python qa_staging.py [N ...]      # -> out/qa/staging.json, out/qa/staging.md
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim4 as A  # noqa: E402

OUTD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "qa")


def staged(B, nm):
    """Is the piece on a staging place at some time in the chapter (from the start, or once unpacked)?"""
    tr = B.coils[nm].track if nm in B.coils else B.items[nm].track
    if tr is None:
        return False
    so = B.stage_off[nm]
    return bool(np.allclose(tr.off0, so) or any(np.allclose(sg[2][-1], so) for sg in tr.segs))


def check(n):
    B = A.build(n)
    bases = {"floor": A.FLOOR_Z, "lower shelf": A.SHELF_TOP, "table top": A.FLOOR_Z + A.TABLE_H}
    groups = {}
    for nm, k in B.group_of.items():
        groups.setdefault(k, []).append(nm)
    on = {b: 0 for b in bases}
    n_staged = 0
    off_base, not_held = [], []
    for k, ns in groups.items():
        bx = {}
        for nm in ns:
            it = B.items[nm]
            if not staged(B, nm):
                continue                              # in place from an earlier chapter, not on a staging table
            if nm in B.coils:                         # a cable or hose waits as its coil
                it = B.coils[nm]
                lo, hi = it.lo, it.hi
            else:
                lo, hi = it.world_box(deg=getattr(it, "lie", 0.0))
            bx[nm] = (lo + B.stage_off[nm], hi + B.stage_off[nm])
        if not bx:
            continue
        ns = list(bx)
        n_staged += 1
        z0 = min(b[0][2] for b in bx.values())
        where = [b for b, z in bases.items() if abs(z0 - z) < 20.0]
        if where:
            on[where[0]] += 1
        else:
            off_base.append(dict(group=k, z0=round(float(z0))))
        if k.startswith("bag:"):
            continue                                  # a bag's pieces lie in it
        held = {m for m in ns if bx[m][0][2] - z0 < 40.0}
        grow = True
        while grow:
            grow = False
            for m in ns:
                if m not in held and any(A._touch(bx[m], bx[o]) for o in held):
                    held.add(m)
                    grow = True
        not_held += [dict(group=k, piece=m, above_base_mm=round(float(bx[m][0][2] - z0))) for m in ns if m not in held]
    misplaced = []
    for nm, it in B.items.items():
        if it.track is None or it.unit is None or nm not in getattr(B, "placed", {}):
            continue
        vis, off, _ = it.track.state(B.T - 1e-3)
        if vis and np.linalg.norm(off) > 1.0:
            misplaced.append(dict(piece=nm, off_mm=[round(float(v)) for v in off]))
    return dict(chapter=n, title=B.ch["title"], groups=n_staged, on=on, off_base=off_base, not_held=not_held,
                misplaced_at_end=misplaced)


def main(ns):
    res = [check(n) for n in ns]
    os.makedirs(OUTD, exist_ok=True)
    ok = all(not r["off_base"] and not r["not_held"] and not r["misplaced_at_end"] for r in res)
    json.dump(dict(ok=ok, chapters=res), open(os.path.join(OUTD, "staging.json"), "w"), indent=1)
    L = ["# Staging check", "",
         f"**{'PASS' if ok else 'FAIL'}.** Every staged group sits on a table top, a lower shelf or the floor; every "
         "piece is held up by its group; every piece put in ends at its place (`qa_staging.py`, from the scene the "
         "render draws).", "",
         "| Chapter | Groups staged | On table tops | On lower shelves | On the floor | Off any base | Not held up | "
         "Not at its place at the end |", "|---|---|---|---|---|---|---|---|"]
    for r in res:
        L.append(f"| {r['chapter']}. {r['title']} | {r['groups']} | {r['on']['table top']} | {r['on']['lower shelf']} "
                 f"| {r['on']['floor']} | {len(r['off_base'])} | {len(r['not_held'])} | {len(r['misplaced_at_end'])} |")
    for r in res:
        for kind in ("off_base", "not_held", "misplaced_at_end"):
            for x in r[kind]:
                L.append(f"- ch{r['chapter']} {kind.replace('_', ' ')}: {json.dumps(x)}")
    open(os.path.join(OUTD, "staging.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main([int(a) for a in sys.argv[1:]] or [c["n"] for c in A.CHAPTERS if c["stage"]]))
