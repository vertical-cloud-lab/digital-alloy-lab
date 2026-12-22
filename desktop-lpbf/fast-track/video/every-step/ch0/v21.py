#!/usr/bin/env python3
"""Chapter 0, v2.1 (issue 476): how to review v2.1, laid over v2's beats.

build_storyboard.py still builds v2's beats; build() calls apply() before writing storyboard.json. Run it after every
other chapter is final: the new "blue marker" table counts each chapter's v2.1 beats from its storyboard.json.
Sources, on PR 294's branch at es.BASE21 (ef2f433): budget-35k/bought.csv (twelve orders bought on Dec 18, four
pending), budget-35k/README.md row 15 (no RTC4 or PC bought), shop/rubber-duck-dec18.md (sections 1, 5, 8 and 10: the
middle case, loop R and the chiller pick, the laser's C13 cord, $787 of headroom).
"""
from __future__ import annotations

import json
from pathlib import Path


def F(k, v, tag=None):
    d = {"k": k, "v": v}
    if tag:
        d["tag"] = tag
    return d


CHANGES = [  # (what changed, chapters)
    ("Twelve orders bought Dec 18, four pending; the cap at $787 under", "1"),
    ("Timeline from the review's middle case: first tracks Jan 28, coupons Feb 8", "1, 2, 5, 6, 7"),
    ("Beam dump: the Kentek ABD-2CNP, with a −12 mm lens before it", "1, 3, 4, 5, 6"),
    ("A 1.5° head tilt planned: its mount isn't drawn yet", "1, 2, 3, 6"),
    ("No RTC4 bought: a fallback; the board's Jan 12 gate and its pass mark", "1, 2, 3, 4, 6, 7, 8"),
    ("Port plate S in place of MK-07; five Xometry pieces for $820", "1, 2, 3"),
    ("Chiller: the CW-6000DN ruled out; loop R and the review's pick", "1, 4, 5, 6, 7, 8"),
    ("The laser's C13 cord: 15 A at most", "1, 4, 5"),
    ("New gaps: the window, the door's latch, MK-05's countersinks, the used head and lens", "1, 2, 3"),
]


def v21_table(es_dir: Path, chapters) -> tuple[list, list]:
    rows, tags = [], []
    for n, name, _ in chapters:
        p = es_dir / f"ch{n}" / "storyboard.json"
        if not p.exists():
            continue
        beats = json.loads(p.read_text()).get("beats", [])
        ch = sum(1 for b in beats if b.get("v21") == "changed")
        new = sum(1 for b in beats if b.get("v21") == "new")
        rows.append([f"{n}  {name}", str(ch), str(new), f"{ch + new} of {len(beats)}"])
        tags.append("source")
    return rows, tags


def apply(beats: list[dict], es_dir: Path, chapters) -> list[dict]:
    by = {b["heading"]: b for b in beats}

    def get(h):
        assert h in by, h
        return by[h]

    b = get("FT-1, every step, version 2")
    b["heading"] = "FT-1, every step, version 2.1"
    b["say"] = ("This is FT-1, the fast track's desktop laser powder bed fusion machine, shown one step at a time. "
                "This is version 2.1: the design as it stood on December 18, brought up to date with the orders "
                "placed that day and the review of December 19. Every order, every made part, every screw, cable, "
                "check and service task appears in the order a person would do it.")
    b["visual"] = {"type": "title", "text": "FT-1, every step · v2.1",
                   "sub": "The Dec 18 design, with the Dec 18 orders and the Dec 19 review · from the first order to "
                          "running smoothly · a review cut"}
    b["v21"] = "changed"

    b = get("The $35,000 hardware cap")
    b["say"] = ("Sterling has 35 thousand dollars for hardware now, labor excluded. Twelve orders were bought on "
                "December 18, and with them the plan comes to about 34,000 dollars, 787 dollars under the cap. The "
                "review's own changes use most of that, and its preferred chiller would put the plan about 400 "
                "dollars over. About 26,000 dollars more waits for a later budget: the monitoring, the chilled-water "
                "loop, new Zaber stages, a glovebox, and the safety items nobody has asked for yet.")
    b["facts"] = [F("Bought Dec 18", "12 orders, $8,820", "source"), F("Now total, Dec 19", "$34,213", "model"),
                  F("Headroom", "$787", "model"), F("With the CW-6000", "about $400 over", "estimate"),
                  F("Later, PR 562", "$26,069", "source"), F("Chapter", "1, ordering")]
    b["v21"] = "changed"

    b = get("No Windows PC: a scan controller board")
    b["say"] = ("The scan head is now driven by the lab's own board: a Pico 2 that speaks the head's XY2-100 "
                "protocol, assembled by J L C P C B, in a die-cast box. The Raspberry Pi drives it. Five boards were "
                "bought on December 18. No R T C four card was bought: it is the fallback, bought only if the board "
                "misses its bench gate on January 12.")
    b["facts"] = [F("Board", "5 bought Dec 18, JLCPCB", "source"), F("Firmware", "C with PIO frames (PR 556)", "source"),
                  F("Fallback", "an RTC4 and a PC, not bought", "source"), F("Decide", "Jan 12 bench gate", "source"),
                  F("Chapters", "2, 4, 6, 8")]
    b["v21"] = "changed"

    b = get("A 208 volt circuit, and a chiller")
    b["say"] = ("Facilities walked the room on December 17 and is adding a 208 volt, 20 amp two-pole circuit for the "
                "laser. The laser takes a C thirteen cord rated 15 amps, so the breaker is 15 amps, or the "
                "electrician says 20 is fine. It is cooled by a stand-alone chiller on its own 120 volt circuit, in "
                "place of a loop on the building's chilled water. Which chiller is still open.")
    b["facts"] = [F("Laser circuit", "208 V, 20 A 2-pole", "source"), F("Laser cord", "C13, 15 A", "source"),
                  F("Chiller", "Boss CW-6000 or CW-5200, not bought", "gap"),
                  F("Chiller circuit", "120 V, 10.2 A or less", "source"), F("Chapters", "4, 5")]
    b["v21"] = "changed"

    b = get("Returns, incoming tests, and an audit")
    rows = b["visual"]["rows"]
    assert rows[1]["text"].startswith("The RTC4 card's test"), rows[1]
    rows[1] = {"text": "The head on the board by Jan 15, with no RTC4: chapters 1 and 6", "value": "review"}
    b["v21"] = "changed"

    b = get("Nothing here has been built yet")
    b["heading"] = "Twelve orders bought; nothing built yet"
    b["say"] = ("Nothing in this video has been built yet. Twelve orders were bought on December 18, and their dates "
                "are the vendors' estimates; every other arrival is planned. Made parts are shown from their "
                "programs, drawings and models, and the motion comes from the assembly model. The narration is a "
                "synthetic voice.")
    b["visual"]["rows"][0] = {"text": "Orders: 12 bought Dec 18 (vendors' dates); the rest planned, with BYU's lag",
                              "tag": "estimate"}
    b["v21"] = "changed"

    out = []
    for b in beats:
        out.append(b)
        if b["heading"] == "What changed since the first cut":
            out.append({"section": b["section"], "heading": "What changed in v2.1",
                        "say": "Version 2.1 adds what happened after the morning of December 18: twelve orders "
                               "bought that day, and the review of December 19 on pull request 294. The assembly "
                               "order holds up. These nine things changed, and every beat they touch carries a blue "
                               "marker.",
                        "visual": {"type": "table", "title": "v2.1: the Dec 18 orders and the Dec 19 review (PR 294 at ef2f433)",
                                   "cols": ["What changed", "Chapters"], "rows": [list(r) for r in CHANGES],
                                   "tags": ["source"] * len(CHANGES), "full": True},
                        "facts": [], "gap": "", "min_s": 14, "v21": "new"})
        if b["heading"] == "Some steps rest on work not merged yet":
            rows, tags = v21_table(es_dir, chapters)
            out.append({"section": b["section"], "heading": "Blue marks what v2.1 changed",
                        "say": "Steps that version 2.1 changed or added carry a blue marker at the top right, next to "
                               "any amber one. To review only what changed, skip to those.",
                        "visual": {"type": "table", "title": "Beats marked changed or new in v2.1, by chapter",
                                   "cols": ["Chapter", "Changed", "New", "Marked"], "rows": rows, "tags": tags,
                                   "full": True},
                        "facts": [], "gap": "", "min_s": 10, "v21": "new"})
    for i, b in enumerate(out):
        b["id"] = f"0.{i + 1:04d}"
    return out
