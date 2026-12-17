#!/usr/bin/env python3
"""The opening of the every-step video (#476): what FT-1 is, its four states, how to review, the labels, the chapters.

Once the chapters are rendered (/tmp/es/out/chN.json), the chapter list on screen gives each chapter's start time in
the full video; run this again and re-render chapter 0 after the others.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMG = "desktop-lpbf/fast-track/img"
OUT = Path("/tmp/es/out")

CHAPTERS = [
    (1, "Ordering", "every line of the bill of materials, by vendor; arrivals; receiving and inspection"),
    (2, "Making parts", "each machined piece on its machine, from the real G-code; printed and flat parts"),
    (3, "Assembly, step by step", "S1 to FT-1: every fastener, seal and fitting, with tools and torque"),
    (4, "Wiring and gas", "the cabinet, every cable, the interlocks, the sensors, the gas panel and purge path"),
    (5, "Installation in CB 154", "bench, anchors, fiber mast, building chilled water, circuits"),
    (6, "Testing and commissioning", "check by check, with pass and fail criteria"),
    (7, "Operation", "one full build, from powder loading to part removal"),
    (8, "Maintenance and failure recovery", "scheduled service; the likely faults and how each is fixed"),
]


def chapter_starts():
    """Start of each chapter in the full video, if the chapters are rendered (chapter 0's own length estimated)."""
    try:
        lens = {n: json.loads((OUT / f"ch{n}.json").read_text())["seconds"] for n in range(0, 9)}
    except FileNotFoundError:
        return {}
    t, out = 0.0, {}
    for n in range(0, 9):
        out[n] = t
        t += lens[n]
    return out


def stamp(s):
    s = int(s)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}"


def build():
    st = chapter_starts()
    beats = []

    def add(heading, say, visual, section="", facts=None, gap="", min_s=0):
        beats.append({"id": f"0.{len(beats) + 1:04d}", "section": section, "heading": heading, "say": say,
                      "visual": visual, "facts": facts or [], "gap": gap, "min_s": min_s})

    add("FT-1, every step",
        "This is FT-1, the fast track's desktop laser powder bed fusion machine, shown one step at a time. Every "
        "order, every made part, every screw, cable, check and service task appears in the order a person or a robot "
        "would do it.",
        {"type": "title", "text": "FT-1, every step",
         "sub": "From the first order to routine maintenance · a review cut for the build team"})
    add("What FT-1 is",
        "FT-1 melts aluminum alloy powder with a fiber laser, one thin layer at a time, on a 40 millimeter plate in "
        "a sealed box filled with argon. It is built from bought parts and parts made at BYU, on an aluminum "
        "extrusion frame.",
        {"type": "image", "path": f"{IMG}/cad-ft-1.png", "caption": "FT-1 in the CAD model (cad/ft_model.py)"},
        "What FT-1 is",
        [{"k": "Build plate", "v": "Ø40 mm", "tag": "source"}, {"k": "Material", "v": "AlSi10Mg first"},
         {"k": "Atmosphere", "v": "argon, sealed Class 1 box"}, {"k": "Goal", "v": "first multi-layer coupons"}])
    add("It is built in four states",
        "The build passes through four states. S one puts the laser and optics on the frame and checks them with "
        "the guide laser. S two closes the box around the beam, so the laser can run at full power into the dump. "
        "FT zero lays the first single tracks. FT-1 adds the piston and the recoater, and makes the first coupons.",
        {"type": "image", "path": f"{IMG}/cad-progression.png", "full": True,
         "caption": "S1 → S2 → FT-0 → FT-1, then FT-1V (out of scope here); cad/ft_progression.py"},
        "What FT-1 is", min_s=12)
    add("Leave a comment at the time you mean",
        "Work through the video one chapter at a time. When a step is missing, wrong, or out of order, pause and "
        "leave a YouTube comment with the time stamp. That feedback is what this video is for.",
        {"type": "list", "title": "Eight chapters" + (" (start times)" if st else ""),
         "rows": [{"text": f"{n}  {name}", "value": stamp(st[n]) if st else ""} for n, name, _ in CHAPTERS]},
        "How to review",
        [{"k": "One beat", "v": "one step"}, {"k": "The panel", "v": "parts, tools, settings, checks, time"},
         {"k": "Feedback", "v": "timestamped YouTube comments"}], min_s=10)
    add("Every number says where it comes from",
        "Every number on screen carries a label. Source means it was read from a file, a datasheet, a quote or a "
        "manual. Model means a script or model in the repository computed it. Estimate means a judgment, an "
        "allowance or a mock value. Gap means nobody knows yet.",
        {"type": "table", "title": "The four labels", "cols": ["Label", "Meaning"],
         "rows": [["source", "read from a file, datasheet, quote or manual"],
                  ["model", "computed by a script or model in the repository"],
                  ["estimate", "a judgment, an allowance, or a mock value"],
                  ["gap", "not known, or not designed yet"]],
         "tags": ["source", "model", "estimate", "gap"], "full": True}, "How to review", min_s=9)
    add("Gaps are shown, not skipped",
        "Where the design is not finished, or an answer is still open with someone, the step still appears, with a "
        "red gap banner. Those are the places a review helps most.",
        {"type": "image", "path": f"{IMG}/cad-section-ft-1.png", "caption": "FT-1 in section (cad/ft_model.py)"},
        "How to review",
        [{"k": "Example", "v": "the laser's own circuit", "tag": "gap"}, {"k": "Who answers", "v": "Physical Facilities"}],
        gap="Open with Facilities: the laser's own 208/240 V, 15 A two-pole circuit")
    add("Nothing here has been built yet",
        "Nothing in this video has been bought or built yet. Arrival dates are mock, made parts are shown from their "
        "programs and drawings, and the motion comes from the assembly model. The narration is a synthetic voice.",
        {"type": "list", "title": "Read it as a plan",
         "rows": [{"text": "Orders and arrivals: mock dates", "tag": "estimate"},
                  {"text": "Machining: the posted G-code, not yet proven on a machine", "tag": "model"},
                  {"text": "Assembly: the CAD model's build order", "tag": "model"},
                  {"text": "Checks and limits: from the design files and manuals", "tag": "source"},
                  {"text": "Narration: Kokoro-82M, voice af_heart"}], "full": True},
        "How to review", min_s=8)
    story = {"chapter": 0, "title": "How to review this video", "beats": beats}
    (HERE / "storyboard.json").write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(beats)} beats" + (" with chapter times" if st else ""))


if __name__ == "__main__":
    build()
