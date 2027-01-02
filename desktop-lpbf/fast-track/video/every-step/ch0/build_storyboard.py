#!/usr/bin/env python3
"""The opening of the every-step video (#476), v2: what FT-1 is now, what changed since v1, how to review.

    python ch0/build_storyboard.py        # storyboard.json and assets/ (budget chart, power crop, PR table)

Run it again after the other chapters are final (it counts the beats that rest on each open PR) and once more after
they are rendered (/tmp/es/out/chN.json gives each chapter's start time in the full video), then re-render chapter 0.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ES = HERE.parent
sys.path.insert(0, str(ES))
import es  # noqa: E402

ROOT = ES.parents[3]
FT = "desktop-lpbf/fast-track"
IMG = f"{FT}/img"
REL = f"{FT}/video/every-step/ch0/assets"
OUT = Path("/tmp/es/out")
ASSETS = HERE / "assets"

CHAPTERS = [
    (1, "Ordering, receiving and incoming tests", "the now list under the cap, by vendor and route; BYU's ordering lag; arrivals; each incoming test inside its return window"),
    (2, "Making parts", "BYU's shop, Xometry and the flat parts, printed parts, the two boards and the enclosure"),
    (3, "Assembly, step by step", "S1 to FT-1: every fastener, seal and fitting, with tools and torque"),
    (4, "Wiring and gas", "the cabinet, the scan controller and piston boards, interlocks, sensors, the gas panel and purge path"),
    (5, "Installation in CB 154", "the bench and its opening, anchoring, the 208 V circuit, the chiller, the cylinder"),
    (6, "Testing and commissioning", "check by check, with pass marks; the Jan 12 bench gate; the first-build ladder"),
    (7, "Operation", "the first build, normal runs, bars in both orientations, swapping build modules"),
    (8, "Maintenance and failure recovery", "scheduled service; the likely faults and how each is fixed"),
]


def chapter_starts():
    """Start of each chapter in the full video, if the chapters are rendered."""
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


def money(x):
    return f"${x:,.0f}"


def budget_chart():
    """The $35,000 cap: merged plan against PR 562's, now and later (budget-35k/out/summary.json on each)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    base = json.loads((ROOT / FT / "budget-35k/out/summary.json").read_text())
    p562 = json.loads(es.pr_file(562, f"{FT}/budget-35k/out/summary.json").read_text())
    rows = [("Merged plan (fast-track branch, Dec 17)", base["now_total"], base.get("later_hardware", 0.0)),
            ("With the three build modules (PR 562, open)", p562["now_total"], p562["later_hardware"])]
    fig, ax = plt.subplots(figsize=(13, 8.8), dpi=100)
    fig.patch.set_facecolor(es.BG)
    ax.set_facecolor(es.BG)
    y = [1.0, 0.0]
    for yy, (lab, now, later) in zip(y, rows):
        ax.barh(yy, now, height=0.42, color=es.TAGC["source"])
        ax.barh(yy, later, left=now, height=0.42, color="#30363d")
        ax.text(now / 2, yy, f"now {money(now)}", ha="center", va="center", fontsize=24, color="#0d1117",
                fontweight="bold")
        ax.text(now + later / 2, yy, f"later {money(later)}", ha="center", va="center", fontsize=22, color=es.FG)
        ax.text(0, yy + 0.33, lab, ha="left", va="center", fontsize=24, color=es.FG)
    cap = p562["cap"]
    ax.axvline(cap, color=es.TAGC["gap"], lw=3)
    ax.text(cap + 600, 1.62, "the $35,000 cap\n(hardware, labor excluded)", color=es.TAGC["gap"], fontsize=22,
            va="top")
    ax.set_ylim(-0.5, 1.75)
    ax.set_xlim(0, 64000)
    ax.set_yticks([])
    ax.set_xticks([0, 10000, 20000, 30000, 40000, 50000, 60000])
    ax.set_xticklabels([f"${v // 1000}k" for v in [0, 10000, 20000, 30000, 40000, 50000, 60000]], fontsize=20,
                       color=es.DIM)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(es.DIM)
    ax.set_title("FT-1's hardware: bought now, and what waits", fontsize=26,
                 color=es.FG, loc="left", pad=18)
    fig.tight_layout()
    ASSETS.mkdir(exist_ok=True)
    fig.savefig(ASSETS / "budget.png", facecolor=es.BG)
    plt.close(fig)
    return base, p562


def power_crop():
    """Circuit A (the laser, 208 V) and circuit C (the chiller) from PR 500's power single-line."""
    from PIL import Image, ImageDraw
    src = Image.open(es.pr_file(500, f"{FT}/control/diagrams/power-single-line.png")).convert("RGB")
    w, h = src.size
    k = w / 2000.0                                # the drawing's own coordinates are at 2000 px wide
    a = src.crop((int(110 * k), int(50 * k), int(665 * k), int(170 * k)))       # circuit A and the laser
    c = src.crop((int(110 * k), int(515 * k), int(805 * k), int(605 * k)))      # circuit C and the chiller
    pad = 30
    out = Image.new("RGB", (max(a.width, c.width), a.height + c.height + pad), "white")
    out.paste(a, (0, 0))
    out.paste(c, (0, a.height + pad))
    d = ImageDraw.Draw(out)
    d.line((0, a.height + pad // 2, out.width, a.height + pad // 2), fill="#999999", width=2)
    out.save(ASSETS / "power-a-c.png")


def pr_table():
    """For each chapter, the open PRs its beats rest on, with how many beats each."""
    rows, tags = [], []
    for n, name, _ in CHAPTERS:
        p = ES / f"ch{n}" / "storyboard.json"
        if not p.exists():
            continue
        story = json.loads(p.read_text())
        cnt = {}
        for b in story.get("beats", []):
            for pr in b.get("prs") or []:
                cnt[int(pr)] = cnt.get(int(pr), 0) + 1
        nb = len(story.get("beats", []))
        txt = ", ".join(f"{pr} ({c})" for pr, c in sorted(cnt.items(), key=lambda x: -x[1])) or "none"
        rows.append([f"{n}  {name}", txt, f"{sum(1 for b in story['beats'] if b.get('prs'))} of {nb}"])
        tags.append("source")
    return rows, tags


def build():
    st = chapter_starts()
    base, p562 = budget_chart()
    power_crop()
    prs_rows, prs_tags = pr_table()
    beats = []

    def add(heading, say, visual, section="", facts=None, gap="", min_s=0, prs=None):
        b = {"id": f"0.{len(beats) + 1:04d}", "section": section, "heading": heading, "say": say, "visual": visual,
             "facts": facts or [], "gap": gap, "min_s": min_s}
        if prs:
            b["prs"] = prs
        beats.append(b)

    add("FT-1, every step, version 2",
        "This is FT-1, the fast track's desktop laser powder bed fusion machine, shown one step at a time, as the "
        "design stands on December 18. Every order, every made part, every screw, cable, check and service task "
        "appears in the order a person would do it.",
        {"type": "title", "text": "FT-1, every step · v2",
         "sub": "The design as it stands on Dec 18, 2026 · from the first order to running smoothly · a review cut"})
    add("What FT-1 is",
        "FT-1 melts aluminum alloy powder with a used fiber laser, one thin layer at a time, in a sealed box filled "
        "with argon. It is built from bought parts and parts made at BYU, on an aluminum extrusion frame. One "
        "BYU-built screw drive carries three swappable build modules: a shallow 40 millimeter plate for first "
        "tracks and coupons, a tall 40 millimeter well for three upright tensile bars, and the T3 block for flat "
        "bars.",
        {"type": "image", "path": f"{IMG}/cad-ft-1.png", "caption": "FT-1 in the CAD model (cad/ft_model.py)"},
        "What FT-1 is",
        [{"k": "Build modules", "v": "shallow Ø40, tall Ø40, T3", "tag": "source"},
         {"k": "Material", "v": "AlSi10Mg first"},
         {"k": "Atmosphere", "v": "argon, sealed Class 1 box"},
         {"k": "Goal", "v": "coupons, then E8 bars both ways"},
         {"k": "Hardware cap", "v": "$35,000, labor excluded", "tag": "source"}], prs=[562])
    add("It is built in four states",
        "The build passes through four states. S one puts the laser and optics on the frame and checks them with "
        "the guide laser. S two closes the box around the beam, so the laser can run at full power into the dump. "
        "FT zero lays the first single tracks. FT-1 adds the piston drive and the recoater, and makes the first "
        "coupons.",
        {"type": "image", "path": f"{IMG}/cad-progression.png", "full": True,
         "caption": "S1 → S2 → FT-0 → FT-1 (cad/ft_progression.py; drawn before the build modules)"},
        "What FT-1 is", min_s=12)
    add("What changed since the first cut",
        "The first cut of this video was made on December 16. Since then the design has changed in six ways, and "
        "every chapter was rebuilt for them.",
        {"type": "table", "title": "Six changes since v1 (claude/desktop-lpbf-fast-track at 4582bad)",
         "cols": ["Change", "Where it is", "Merged?"],
         "rows": [["$35,000 hardware cap: what is bought now and what waits", "budget-35k/, PRs 547, 557; 562",
                   "yes; 562 open"],
                  ["Scan controller board in place of the RTC4's Windows PC", "control/scan-controller/, PR 555; 556",
                   "yes; 556 open"],
                  ["BYU-built screw piston, three build modules", "build-modules/, PR 562", "open"],
                  ["Gas: cross-flow nozzle and collector, once-through argon", "README §3.4, analysis/argon/, PR 509",
                   "yes"],
                  ["Laser on a new 208 V circuit; a chiller, not building water", "PRs 500, 506; cooling/",
                   "500, 506 open"],
                  ["Returns and incoming tests; the assumptions audit", "PRs 563, 561", "open"]],
         "tags": ["source"] * 6, "full": True}, "What changed", min_s=14)
    add("The $35,000 hardware cap",
        f"Sterling has 35 thousand dollars for hardware now, labor excluded. The merged plan buys the first working "
        f"FT-1 for about {round(base['now_total'] / 500) * 500:,.0f} dollars. With the three build modules it comes "
        f"to about {round(p562['now_total'] / 500) * 500:,.0f}. About {round(p562['later_hardware'] / 500) * 500:,.0f} "
        f"dollars more waits for a later budget: the monitoring, the chilled-water loop, new Zaber stages, a "
        f"glovebox, and the safety items nobody has asked for yet.",
        {"type": "image", "path": f"{REL}/budget.png"}, "What changed",
        [{"k": "Now, merged", "v": money(base["now_total"]), "tag": "source"},
         {"k": "Now, with PR 562", "v": money(p562["now_total"]), "tag": "source"},
         {"k": "Headroom, PR 562", "v": money(p562["headroom"]), "tag": "source"},
         {"k": "Later, PR 562", "v": money(p562["later_hardware"]), "tag": "source"},
         {"k": "Chapter", "v": "1, ordering"}], prs=[562])
    add("No Windows PC: a scan controller board",
        "The scan head is now driven by the lab's own board: a Pico 2 that speaks the head's XY2-100 protocol, "
        "assembled by J L C P C B, in a die-cast box. The Raspberry Pi drives it. The RTC4 card stays on the list as "
        "returnable insurance, and a bench gate on January 12 decides between them.",
        {"type": "image", "path": f"{FT}/control/scan-controller/kicad/renders/hero-iso.png",
         "caption": "The scan controller board, rev A (control/scan-controller/kicad)"},
        "What changed",
        [{"k": "Board", "v": "5 assembled by JLCPCB", "tag": "source"},
         {"k": "Firmware", "v": "C with PIO frames (PR 556)", "tag": "source"},
         {"k": "Fallback", "v": "RTC4 card, 30-day returns", "tag": "source"},
         {"k": "Decide", "v": "Jan 12 bench gate", "tag": "source"},
         {"k": "Chapters", "v": "2, 4, 6, 8"}], prs=[556])
    add("A screw piston and three build modules",
        "The bought piston stage is gone. A screw drive built at BYU, with 120 millimeters of stroke, carries one of "
        "three heated build modules at a time. They swap by hand, and the controller reads each one's identity "
        "resistor before anything moves. The bench needs a cut-out for the drive.",
        {"type": "image", "path": f"{REL}/iso-below.png",
         "caption": "The tall Ø40 module and the BYU drive, from below (PR 562, build-modules/cad)"},
        "What changed",
        [{"k": "Stroke", "v": "120 mm", "tag": "source"},
         {"k": "Modules", "v": "shallow Ø40, tall Ø40, T3", "tag": "source"},
         {"k": "Bench opening", "v": "141 × 117 mm", "tag": "model"},
         {"k": "Swap check", "v": "ID resistor, MODULE_MISMATCH", "tag": "source"},
         {"k": "Chapters", "v": "2, 3, 5, 7"}], prs=[562])
    add("Gas: once through, across the bed",
        "Argon comes straight from the cylinder, across the bed through a slot nozzle, and out through a collector. "
        "The design was checked with computational fluid dynamics. A recirculation loop, which would save gas, "
        "waits for a later budget.",
        {"type": "image", "path": f"{FT}/analysis/out/cfd/ft1t3_speed_3mm.png", "full": True,
         "caption": "Gas speed 3 mm over the T3 bed, as drawn and with the fixes (analysis/out/cfd, OpenFOAM)"},
        "What changed", min_s=10)
    add("A 208 volt circuit, and a chiller",
        "Facilities walked the room on December 17 and is adding a 208 volt, 20 amp two-pole circuit for the laser. "
        "The laser is cooled by a stand-alone chiller on its own 120 volt circuit, in place of a loop on the "
        "building's chilled water, which waits.",
        {"type": "image", "path": f"{REL}/power-a-c.png",
         "caption": "Circuits A and C from the power single-line (PR 500, control/diagrams)"},
        "What changed",
        [{"k": "Laser circuit", "v": "208 V, 20 A 2-pole", "tag": "source"},
         {"k": "Chiller", "v": "TEYU CW-6000DN", "tag": "source"},
         {"k": "Chiller circuit", "v": "120 V 20 A, requested", "tag": "source"},
         {"k": "Chapters", "v": "4, 5"}], prs=[500])
    add("Returns, incoming tests, and an audit",
        "Two studies changed what happens when parts arrive and what reviewers should doubt. One reads every "
        "critical seller's return terms and schedules a test of each part inside its return window. The other "
        "audits every load-bearing number in the design and ranks the risks.",
        {"type": "list", "title": "Where they show up",
         "rows": [{"text": "Return windows and incoming tests: chapter 1", "value": "PR 563"},
                  {"text": "The RTC4 card's test in a borrowed PC: chapters 1 and 6", "value": "PR 563"},
                  {"text": "Top risks, at the step each one bites", "value": "PR 561"},
                  {"text": "Cheap day-0 and day-1 measurements: chapter 6", "value": "PR 561"}], "full": True},
        "What changed", min_s=9, prs=[563, 561])
    add("Some steps rest on work not merged yet",
        "Some of what you will see rests on pull requests that are still open. Those steps carry an amber marker at "
        "the top right that names the pull request. If that work changes before it merges, those steps change "
        "with it.",
        {"type": "table", "title": "Beats that rest on open PRs, by chapter (count of beats per PR)",
         "cols": ["Chapter", "Open PRs (beats)", "Beats marked"], "rows": prs_rows, "tags": prs_tags,
         "full": True}, "How to review", min_s=12)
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
        [{"k": "Example", "v": "a second argon cylinder", "tag": "gap"},
         {"k": "Who answers", "v": "the College's industrial hygienist"}],
        gap="Open with EHS: a cylinder for FT-1 in the booth, where the rule allows two", prs=[562, 561])
    add("Nothing here has been built yet",
        "Nothing in this video has been bought or built yet. Arrival dates are mock, made parts are shown from their "
        "programs, drawings and models, and the motion comes from the assembly model. The narration is a "
        "synthetic voice.",
        {"type": "list", "title": "Read it as a plan",
         "rows": [{"text": "Orders and arrivals: mock dates, BYU's ordering lag applied", "tag": "estimate"},
                  {"text": "Machining: the posted programs, not yet proven on a machine", "tag": "model"},
                  {"text": "Assembly: the CAD model's build order", "tag": "model"},
                  {"text": "Checks and limits: from the design files and manuals", "tag": "source"},
                  {"text": "Narration: Kokoro-82M, voice af_heart"}], "full": True},
        "How to review", min_s=8)
    import v21  # v2.1 (2026-12-22): the Dec 18 orders and the Dec 19 review; run after the other chapters
    beats = v21.apply(beats, ES, CHAPTERS)
    story = {"chapter": 0, "title": "How to review this video", "beats": beats}
    (HERE / "storyboard.json").write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(beats)} beats" + (" with chapter times" if st else ""))


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    import shutil
    shutil.copy(es.pr_file(562, f"{FT}/build-modules/cad/out/iso-below.png"), ASSETS / "iso-below.png")
    build()
