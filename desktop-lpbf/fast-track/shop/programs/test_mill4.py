#!/usr/bin/env python3
"""Negative tests for mill4.py's check (issue 486): break a good rotary program on purpose and make sure the check
sees it. Run with /tmp/venv/bin/python desktop-lpbf/fast-track/shop/programs/test_mill4.py (needs parts.py's
/tmp/ft-fab). Each case prints what the check reported; the script exits 1 if any case goes unseen."""
from __future__ import annotations

import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mill4 as M4  # noqa: E402
import rotary as R  # noqa: E402


def check(pid, text, prog, model_fn, boxes):
    out = []
    for label, lo, hi, h in boxes:
        g, start, target, fx = model_fn(lo, hi, h)
        res, _, _ = M4.simulate(text, prog.tools_by_h(), g, start, target, R.mount_fn(0.0), fixture=fx)
        out.append(res)
    return dict(gouge_deep=sum(r["gouge_deep_cm3"] for r in out), left_thick=sum(r["left_thick_cm3"] for r in out),
                rapids=sum(len(r["rapid_hits"]) for r in out), holder=sum(len(r["holder_hits"]) for r in out),
                arbor=sum(len(r["saw_arbor_hits"]) for r in out), fixture=max(r["fixture_cut_cm3"] for r in out))


def main():
    fails = 0
    prog, holes = R.collar_program("MK-10c", "O31031")
    text = prog.text()
    mfn = lambda lo, hi, h: R.collar_model("MK-10c", holes, lo, hi, h)
    boxes = R.collar_boxes("MK-10c", holes)
    base = check("MK-10c", text, prog, mfn, boxes)
    print("good program        ", base)
    # 1: the M4s indexed to 60 deg instead of 21.57: holes in the wrong place, into a jaw
    bad = text.replace("A21.57", "A60.")
    r1 = check("MK-10c", bad, prog, mfn, boxes)
    print("wrong index (A60)   ", r1)
    fails += not (r1["gouge_deep"] > 0 and r1["left_thick"] > 0 and r1["fixture"] > 0)
    # 2: the spot drill's R plane inside the metal: its rapid goes down into the collar
    bad = re.sub(r"G00 Z70\.\n(G81 X-11\. Y0\. Z66\.35) R70\.", r"G00 Z60.\n\1 R60.", text, count=1)
    r2 = check("MK-10c", bad, prog, mfn, boxes)
    print("R plane in the metal", r2)
    fails += not (r2["rapids"] > 0)
    # 3: the saw 15 mm deeper into the tube: its arbor collar meets the tube and the blade cuts the mandrel
    prog, holes = R.tube_program("MK-10a")
    text = prog.text()
    yc = R.saw_y("MK-10a")
    bad = text.replace("Y%s" % M4.fnum(yc), "Y%s" % M4.fnum(yc - 15.0))
    mfn = lambda lo, hi, h: R.tube_model("MK-10a", holes, lo, hi, h)
    boxes = R.tube_boxes("MK-10a", holes)[:1]
    r3 = check("MK-10a", bad, prog, mfn, boxes)
    print("saw 15 mm too deep  ", r3)
    fails += not (r3["arbor"] > 0 and r3["fixture"] > 0)
    print("FAIL" if fails else "all three broken programs were caught")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
