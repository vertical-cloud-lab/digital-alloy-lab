"""Do the committed vendor files match what the drawing source builds today? (FT-1 audit, consistency)

The Jan 4 list buys 28 made pieces cut outside (SendCutSend, OSH Cut), and the machining order went out as STEP
files. Those files are committed under `fab/out/xometry/step/` (with a newer set in `step/current/`) and
`fab/out/dxf/`; the source they were exported from is `fab/parts.py`. This script imports every committed STEP,
takes its volume and its three sorted bounding-box sizes, and compares them with the same piece built now by
`fab/parts.py` on a given head (the per-piece record written by `box_sensitivity.py ... one '{}' <json>`).

    python committed_geometry.py <dir with the committed fab/out tree> <built.json> [<built2.json> ...] <out.json>

A piece "differs" when a sorted size is off by more than 0.05 mm or the volume by more than 0.5 %. A STEP with a
suffix (`-unslit`, `-bent`, `-pr364`) is another state of the piece and is reported apart. Needs cadquery.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

import cadquery as cq


def measure(path: pathlib.Path) -> dict:
    shp = cq.importers.importStep(str(path)).val()
    bb = shp.BoundingBox()
    return dict(size=sorted(round(v, 2) for v in (bb.xlen, bb.ylen, bb.zlen)), vol_cm3=round(shp.Volume() / 1000.0, 3))


def same(a: dict, b: dict) -> bool:
    if any(abs(x - y) > 0.05 for x, y in zip(a["size"], sorted(b["size"]))):
        return False
    return abs(a["vol_cm3"] - b["vol_cm3"]) <= 0.005 * max(a["vol_cm3"], b["vol_cm3"], 1e-9)


def main() -> None:
    root = pathlib.Path(sys.argv[1])
    builts = [(pathlib.Path(p).stem, json.loads(pathlib.Path(p).read_text())["pieces"]) for p in sys.argv[2:-1]]
    out = pathlib.Path(sys.argv[-1])
    rows = []
    for f in sorted(root.rglob("*.step")):
        stem = f.stem
        m = re.fullmatch(r"(MK-\d+[a-z]?)(-.+)?", stem)
        pid, suffix = (m.group(1), m.group(2) or "") if m else (stem, "")
        rec = dict(file=str(f.relative_to(root)).split("fab/out/")[-1], piece=pid, variant=suffix, **measure(f))
        for name, pieces in builts:
            b = pieces.get(pid)
            if b is None or b["size"] is None:
                rec[name] = "not built by this head"
            else:
                rec[name] = "same" if same(rec, b) else dict(differs=True, built_size=sorted(b["size"]),
                                                              built_vol_cm3=b["vol_cm3"])
        rows.append(rec)
    out.write_text(json.dumps(rows, indent=1) + "\n")
    for name, _ in builts:
        diff = [r for r in rows if isinstance(r[name], dict) and not r["variant"]]
        print("== against %s: %d files, %d differ (suffix variants apart)" % (name, len(rows), len(diff)))
        for r in diff:
            print("  ", r["file"], "committed", r["size"], r["vol_cm3"], "| built", r[name]["built_size"],
                  r[name]["built_vol_cm3"])
    for r in rows:
        if r["variant"]:
            print("   variant", r["file"], r["size"], r["vol_cm3"], {n: (r[n] if isinstance(r[n], str) else "differs")
                                                                     for n, _ in builts})


if __name__ == "__main__":
    main()
