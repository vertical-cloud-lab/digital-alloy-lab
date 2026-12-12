#!/usr/bin/env python3
"""Video v4 (#363): the YouTube title and description, with the chapters from out/compose.json.

  python describe4.py            # -> out/youtube.json (title, description)
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, "out")
REPO = "https://github.com/vertical-cloud-lab/digital-alloy-lab"
TREE = f"{REPO}/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track"

TITLE = "Desktop LPBF fast track, v4: the whole assembly, step by step (S1 to FT-1V)"


def sources():
    """The makers' manuals and pages the procedure's steps cite (procedure.yaml's source), most-cited first."""
    import collections
    import re
    import yaml
    doc = yaml.safe_load(open(os.path.join(HERE, "procedure.yaml")))
    c = collections.Counter()
    n_est = 0
    for st in doc["steps"]:
        src = str(st.get("source") or "").strip()
        if not src:
            continue
        if src.startswith("estimate") or src.startswith("our part"):
            n_est += src.startswith("estimate")
            continue
        src = re.sub(r"\s*\((?:1-1/4 turns|hand-tight|positions)[^)]*\)", "", src)
        src = src.replace(" and the E4 row of parts.csv", "").replace(" (not public): estimate", " (not public)")
        src = re.sub(r" and the head's drawing.*$", "", src)
        c[src] += 1
    return [k for k, _ in c.most_common()], n_est, len(doc["steps"])


def main():
    comp = json.load(open(os.path.join(OUTD, "compose.json")))
    srcs, n_est, n_steps = sources()
    src_line = "; ".join(srcs)
    ch = "\n".join(f"{c['at']} {c['title']}" for c in comp["youtube_chapters"])
    mins = comp["total_s"] / 60
    desc = f"""The whole assembly of BYU's desktop laser powder bed fusion fast track, from the boxes to the first coupons in the vacuum cube, step by step, in the order a person at the bench would do it ({mins:.0f} min). Supersedes version 3: https://youtu.be/FVzxie8CCY8

Chapters
{ch}

What's on screen
- The boxes arrive on their mock delivery days, drawn see-through. Each is opened, the packing comes out, and every part is set on the staging tables before it is installed.
- OSH Cut's flat parts are picked up in Spanish Fork (about 15 minutes from campus) on their ship day, with no transit time: 2, 3 or 4 business days at Priority Rush, Expedited or Standard. The video collects them on Wed Dec 16 (Priority Rush, about $2,500, not in the mock orders' $49,500-68,000).
- The frame is built from bare extrusion, then squared (both diagonals) and leveled (both rails, shims) before the feet are screwed down.
- Every screw, T-nut, washer and nut goes in with its tool: the first of each kind in full, the rest faster, none skipped. Where the parts list gives a count, the model's count matches it.
- Each subassembly (the brace pivots, the cabinet's back panel, the head plate, the window stack, the cassette, the gas panel, the cylinder stand, the piston module, the hopper, the T3 bed, the cube) is built on the assembly table from an exploded view, one part at a time, then carried to the machine.
- Every part is named on screen: what it is, who makes it, why it's there and what holds it up. Parts the model doesn't show held up are flagged as open items.
- Close-ups of the lasing, to scale, from the real scan programs: FT-0's single tracks, FT-1's and FT-1V's coupons, FT-1T3's bars. Before each layer, the dose: on the 40 mm bed as PR 418 (#413) runs it (a parked 0.11 s pulse, the brake, 0.24 s for the heap to choke the 1.5 mm slit, then the stroke with the vibrator off; about 0.09 g, nearly two layers' worth), and the T3's moving pulse.

How it's made
The order is generated from a dependency graph of the merged CAD model (support and contact, tool reach, cables after both ends) and checked before rendering: the render won't start if any part is placed before its prerequisites, its support, or a part that would block the tool. Edison Scientific reviewed the order; its fixes and the ones still open are listed in the repository.
- Procedure: {TREE}/video/v4/PROCEDURE.md
- Video pipeline, checks and QA: {TREE}/video/v4
- CAD model: {TREE}/cad
- Mock orders and schedule: {TREE}/orders/out/schedule.md
- Scan programs and melt-pool model: {TREE}/process
- Dose sequence: {REPO}/pull/418

Sources for the steps (each step's own source is in PROCEDURE.md): {src_line}. {n_est} of the {n_steps:,} steps have no maker's instruction and are marked "estimate", with positions from the CAD model.

Estimates, labeled on screen: the laser spot (optics model, 76 µm), the melt pools (calibrated model), the dose (DEM), the build times, and the mock schedule's dates and costs (rounded to $500). Fasteners are drawn from the model's own geometry, not vendor CAD.

Narration: Kokoro-82M (voice af_heart).
"""
    json.dump(dict(title=TITLE, description=desc), open(os.path.join(OUTD, "youtube.json"), "w"), indent=1)
    print(TITLE)
    print(desc)
    print(len(desc), "characters")


if __name__ == "__main__":
    main()
