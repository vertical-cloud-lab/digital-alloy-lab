"""The decision video's YouTube title and description (PR 294), and its sources list, built from the same files as
the video.

    /tmp/venv/bin/python describe.py sources <commit>                  # out/sources.md, video files linked at <commit>
    /tmp/venv/bin/python describe.py <commit> [<sources-commit>]       # out/description.txt and out/title.txt

Run the first, commit out/sources.md, then the second with that commit as <sources-commit>, so that every link in the
description, the one to out/sources.md included, resolves at a fixed commit.

Chapters come from out/chapters.txt (compose.py plan), the six configurations from configs.py, the sources from
methods.py and from every slide's on-screen reference line (story.py). Links to the analysis, sourcing and design
files point at methods.COMMIT, the fast-track branch when version 3 began (those files are unchanged since); links to
the video's own files point at `commit` (default: the checkout's HEAD), so they keep working after the branch is
merged. YouTube rejects '<' and '>' in a description and stops at 5,000 characters, so both are checked here. The
upload helper (youtube/yt_service.py on main) appends the link to the comment that asked for it.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import configs as CF
import methods as MT
from facts import date_s, usd_range

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
FT_DIR = HERE.parent.parent                       # desktop-lpbf/fast-track
REPO_DIR = FT_DIR.parent.parent
REPO = "https://github.com/vertical-cloud-lab/digital-alloy-lab"

TITLE = "Desktop LPBF fast track: which machine, laser and parts route? (decision video v3.1, PR 294)"
V2 = "https://youtu.be/kzvd8kmrozY"
V3 = "https://youtu.be/JgtzrobaLdU"
VERSION_NOTE = [
    f"Version 3.1 (2026-12-12). Supersedes version 2: {V2}",
    f"It corrects version 3 ({V3}): the 200 W backup's plate reads 230 V; the braced frame stiffens all 16 "
    "brace ends.",
    "Every chart shows its tool and setup, how to read it and its source; values resting on an assumption are "
    "tagged as estimates. The plan is now D: FT-1 with IPG's air-cooled 300 W YLR-300-AC on "
    "120 V.",
]


# Sources left out of the description for its 5,000 characters; out/sources.md links them, with every slide's refs
DESC_SKIP = {"README.md", "parts.csv", "day0/cb154-facility.md", "fab/out/hours.json", "quotes/README.md"}


def head_commit():
    return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=HERE, capture_output=True,
                          text=True).stdout.strip()


def link(path: str, sha: str) -> str:
    """A link to a repo path at `sha` (the video's own files) or at methods.COMMIT (everything else)."""
    p = path if path.startswith(("desktop-lpbf/", "youtube/")) else "desktop-lpbf/fast-track/" + path
    at = sha if p.startswith("desktop-lpbf/fast-track/video/") else MT.COMMIT
    kind = "tree" if p.endswith("/") else "blob"
    return f"{REPO}/{kind}/{at}/{p.rstrip('/')}"


def config_lines():
    out = []
    for c in CF.build():
        name = c["label"].split(": ", 1)[1] + ", " + c["sub"].replace(" · ", ", ")
        total = usd_range(*c["total"]) if c["total"] is not None else usd_range(*c["rest"]) + " plus the laser"
        if not c.get("fc"):
            fc = "no date until the laser is quoted"
        elif c.get("fc_new"):
            fc = (f"{date_s(c['fc'][0])} to {date_s(c['fc'][1])} with the used unit, {date_s(c['fc_new'][0])} to "
                  f"{date_s(c['fc_new'][1])} with a new one (estimates)")
        else:
            fc = f"{date_s(c['fc'][0])} to {date_s(c['fc'][1])}" + (" (estimate)" if c.get("fc_est") else "")
        out.append(f"{c['id']}  {name}: {total}; {fc}")
    return out


# ---- every on-screen reference line, resolved to files
_TOKEN = re.compile(r"[\w./-]+\.(?:py|md|csv|json)\b|[\w-]+(?:/[\w.-]+)+/")


def resolve(token: str):
    """A file or folder named on screen, as a repo path (relative to the fast track where it can be), or None."""
    token = token.rstrip(".,;")
    for base, rel in ((FT_DIR, ""), (FT_DIR / "analysis", "analysis/"), (FT_DIR / "analysis" / "fea", "analysis/fea/"),
                      (FT_DIR / "analysis" / "configurations", "analysis/configurations/"),
                      (FT_DIR / "video" / "decision", "video/decision/"), (REPO_DIR, None)):
        if (base / token).exists():
            if rel is None:
                return token
            return rel + token
    return None


def screen_refs():
    import story
    rows = []
    for s in story.slides():
        refs = [s["spec"].get("ref")] + [b.get("ref") for b in s.get("beats", []) if isinstance(b, dict)]
        for r in dict.fromkeys(x for x in refs if x):
            files = []
            for tok in _TOKEN.findall(r):
                p = None
                if files:      # a name after a path ("....csv (README.md §1)", "....md · thermal/README.md") is read
                    d = Path(files[-1]).parent      # beside that path first: the nearest one up it, then as usual
                    while p is None and str(d) not in ("", "."):
                        p = resolve(str(d / tok))
                        d = d.parent
                p = p or resolve(tok)
                if p is None:
                    raise SystemExit(f"slide {s['id']}: the reference names {tok!r}, which is not in the checkout")
                files.append(p)
            rows.append((s["id"], s["title"] or s["spec"].get("big", ""), r, files))
    return rows


def write_sources_md(sha: str):
    lines = [
        "# Decision video v3.1: every on-screen source, with links",
        "",
        f"Built by `describe.py`. Analysis, sourcing and design files are linked at `{MT.COMMIT}` (the fast-track "
        f"branch when version 3 began); the video's own files at `{sha}`. The YouTube description carries the short "
        "list; this file has every slide's reference line.",
        "",
        "| Slide | Reference line on screen | Files |",
        "|---|---|---|",
    ]
    for sid, title, r, files in screen_refs():
        fl = ("<br>".join(f"[`{p}`]({link(p, sha)})" for p in dict.fromkeys(files))
              or "a listing, data sheet or rule; see the reference")
        lines.append(f"| `{sid}` | {r.replace('|', '/')} | {fl} |")
    lines += ["", "## Papers and data sheets", ""]
    for name, where in MT.PAPERS:
        lines.append(f"- {name}: {where}")
    lines.append("- IPG YLR-300-AC data sheet: as summarized in "
                 f"[`sourcing/2026-12-11-120v-lasers.md`]({link('sourcing/2026-12-11-120v-lasers.md', sha)}) "
                 "section 3")
    (OUT / "sources.md").write_text("\n".join(lines) + "\n")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args and args[0] == "sources":
        sha = (args[1] if len(args) > 1 else head_commit())[:7]
        write_sources_md(sha)
        print(f"out/sources.md: links at {MT.COMMIT} and {sha}")
        return
    sha = (args[0] if args else head_commit())[:7]
    src_sha = (args[1] if len(args) > 1 else sha)[:7]
    chapters = (OUT / "chapters.txt").read_text().strip().splitlines()
    src = [f"{name}: {link(path, sha)}" for name, path in MT.SOURCES if path not in DESC_SKIP]
    lines = [
        "Which machine, laser and parts route for the desktop laser powder bed fusion (LPBF) fast track (PR 294)? "
        "Cost, schedule, performance and risk for six configurations, the simulations behind them, and the plan. "
        "Every number is read from the repository's files.",
        "",
        *VERSION_NOTE,
        "",
        "Chapters",
        *chapters,
        "",
        "The six configurations: machine, laser, parts route; parts and shop time, nearest $500; first coupons if "
        "ordered Mon Dec 14, 2026.",
        *config_lines(),
        "",
        "The plan: D. Build FT-0 and grow it into FT-1 on 120 V with IPG's air-cooled 300 W laser (no chiller, a "
        "20 A circuit of its own), flat parts cut at rush, two people in the shop. Otherwise B if circuit 1PA-3,5 is "
        "free and the used 400 W still for sale; C if the used 400 W is gone but 1PA-3,5 is free; F if oxygen must stay "
        "under 100 ppm; A with two people and no outside budget.",
        "",
        "Coming next: the Pareto study (issues 386 to 394), not merged when this was made, so not in this video.",
        "",
        "Sources (analysis and sourcing files at " + MT.COMMIT + ", the video's at " + sha + "):",
        *src,
        f"Every slide's reference, linked: {link('video/decision/out/sources.md', src_sha)}",
        "",
        "Papers and data sheets:",
        *[f"{name}: {where}" for name, where in MT.PAPERS],
        "IPG YLR-300-AC data sheet, as summarized in the 120 V lasers report, section 3",
        "",
        "Narration: Kokoro-82M (voice af_heart), open text-to-speech, not a recording of a person.",
    ]
    text = "\n".join(lines)
    for ch in "<>":
        text = text.replace(ch, "")
    if len(text) > 4850 and "--force-print" not in sys.argv:   # the upload helper appends about 130 characters
        raise SystemExit(f"description is {len(text)} characters; YouTube allows 5,000")
    (OUT / "description.txt").write_text(text + "\n")
    (OUT / "title.txt").write_text(TITLE + "\n")
    print(f"out/description.txt: {len(text)} characters; title {len(TITLE)} characters; links at {MT.COMMIT}, "
          f"{sha} and (out/sources.md) {src_sha}")


if __name__ == "__main__":
    main()
