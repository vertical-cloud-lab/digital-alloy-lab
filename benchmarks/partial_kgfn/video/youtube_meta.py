"""Titles and descriptions for the YouTube uploads, with chapters from the timeline.

    python -m benchmarks.partial_kgfn.video.youtube_meta            # writes youtube.md
    python -m benchmarks.partial_kgfn.video.youtube_meta main       # prints the main video's description
    python -m benchmarks.partial_kgfn.video.youtube_meta short URL  # the short's, linking the main video
    python -m benchmarks.partial_kgfn.video.youtube_meta MAIN_URL SHORT_URL  # youtube.md, after the uploads

Chapter times are the scenes' starts in ``timeline.json`` (and, for the short, the pieces' starts
from ``short_cut.pieces``), rounded down to the second. YouTube wants the first at 0:00, at least
three, each at least 10 s long, and no angle brackets anywhere in a description.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from . import short_cut

HERE = Path(__file__).resolve().parent
REPO = "https://github.com/vertical-cloud-lab/digital-alloy-lab"
DOI = "https://doi.org/10.5281/zenodo.25142878"
# the audit; its commit also holds scene 2's MAP runs with BoTorch's current priors
AUDIT = f"{REPO}/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md"


def scripts_link() -> str:
    """The video folder at the commit checked out now (commit everything before uploading), so the
    link keeps working after the branch is merged or deleted."""
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True,
                         check=True).stdout.strip()
    return f"{REPO}/tree/{sha}/benchmarks/partial_kgfn/video"

TITLE_MAIN = "Which experiment next? Bayesian optimization on the lab's LPBF network (updated December 2026)"
TITLE_SHORT = "Which experiment next? pKGFN against EIFN, short version (updated December 2026)"
# the first versions (December 2026), which these replace; they stay up as they were
OLD_MAIN = "https://www.youtube.com/watch?v=Jq9rzjOhwKQ"
OLD_SHORT = "https://www.youtube.com/watch?v=Nnsntk9Onf4"
WHY = ("because an audit of the write-ups and new runs in which EIFN reuses powder changed some results: "
       "on this test network, where powder barely matters, much of pKGFN's lead over EIFN came from not "
       "remaking powder, and a single best-fit (MAP) model with BoTorch's current priors ends with 2.5 times "
       "the regret of the full SAAS fit, not 4.9 times.")

# scene -> chapter title; scene 7 (9 s, under YouTube's 10 s minimum) joins scene 6's chapter
CHAPTERS = {"s0": "Which experiment next?", "s1": "1. The problem", "s2": "2. Carrying the uncertainty",
            "s3": "3. Batches", "s4": "4. pKGFN against EIFN", "s5": "5. Where the money goes",
            "s6": "6. What to use now, and the data"}
SHORT_CHAPTERS = ["The question", "pKGFN against EIFN", "EIFN that reuses powder"]


def mmss(t: float) -> str:
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def chapters_main() -> list[tuple[float, str]]:
    tl = json.loads((HERE / "timeline.json").read_text())
    return [(0.0 if sc["id"] == "s0" else sc["start"], CHAPTERS[sc["id"]]) for sc in tl["scenes"] if sc["id"] in CHAPTERS]


def chapters_short() -> list[tuple[float, str]]:
    _, starts, _, _, _ = short_cut.pieces()
    # pieces: the question, pKGFN against EIFN, EIFN that reuses powder, the data (7 s, joins the one before)
    return list(zip(starts[:3], SHORT_CHAPTERS))


def check(desc: str, ch: list[tuple[float, str]], total: float) -> None:
    assert "<" not in desc and ">" not in desc, "YouTube rejects angle brackets in a description"
    assert len(desc.encode()) < 4800, "YouTube's limit is 5000 bytes, and the helper appends a link"
    assert ch[0][0] == 0 and len(ch) >= 3, "chapters start at 0:00, at least three"
    ends = [t for t, _ in ch[1:]] + [total]
    assert all(e - t >= 10 for (t, _), e in zip(ch, ends)), "each chapter at least 10 s"


def main_description() -> str:
    tl = json.loads((HERE / "timeline.json").read_text())
    ch = chapters_main()
    desc = "\n".join([
        f"This updated version replaces {OLD_MAIN}, {WHY}",
        "",
        "Which experiment should the lab run next, when the steps cost anywhere from $1 to $300? A narrated "
        "tour of two Bayesian optimization benchmark campaigns on the lab's laser powder bed fusion (LPBF) "
        "network: an alloy composition screened with CALPHAD, then powder, single tracks, pads, thermal "
        "monitoring, density and tensile tests.",
        "",
        "Every result in this video comes from synthetic test functions, most of them shaped like the lab's network, "
        "not from lab data.",
        "",
        "Issue 343: carrying SAAS Gaussian-process uncertainty through the network (aligned MCMC draws against "
        "the median model), and choosing batches while experiments run (MC pending points against fantasy models).",
        "Issue 464: partial evaluations (pKGFN, the partial knowledge gradient) against whole passes (EIFN) over "
        "the full budget, on 48 seeds, including an EIFN that reuses the starting powders instead of making a "
        "new one each pass (pull request 468).",
        "",
        "Chapters",
        *[f"{mmss(t)} {name}" for t, name in ch],
        "",
        f"Data (Zenodo, concept DOI): {DOI}",
        f"Issue 343, pull request 381: {REPO}/pull/381",
        f"Issue 464, pull request 468: {REPO}/pull/468",
        f"Audit of both, with the MAP runs of scene 2 (commit 645d0ad): {AUDIT}",
        f"Scripts, storyboard, narration, subtitles (.srt) and checks: {scripts_link()}",
        "",
        "Every curve and count was drawn from the saved runs, and every number was checked against the committed "
        "tables. Narration: Kokoro TTS.",
    ])
    check(desc, ch, tl["duration"])
    return desc


def short_description(main_url: str) -> str:
    _, _, _, length, _ = short_cut.pieces()
    ch = chapters_short()
    desc = "\n".join([
        f"This updated version replaces {OLD_SHORT}, {WHY}",
        "",
        "A short cut of \"Which experiment next?\" on the lab's laser powder bed fusion (LPBF) network: how "
        "pKGFN (the partial knowledge gradient for function networks, which buys one step at a time) compared "
        "with EIFN (expected improvement for function networks, which buys whole passes) over the full budget "
        "on 48 seeds, how much of the lead is left when EIFN reuses its starting powders, and how sure that "
        "result is. Regret is how far the true value of a method's best guess falls short of the best possible; "
        "lower is better. On these functions powder barely matters, so reusing it looks free; that may not hold "
        "for real alloys.",
        "",
        "Every frame and word is taken from the full video; nothing was re-drawn or re-voiced, so the scene "
        "number (4) is the full video's. The full video also covers what each step costs, carrying the model's "
        "uncertainty through the network, batches, where the money goes, and the comparisons that did not hold up.",
        "",
        "Every result comes from synthetic functions shaped like the lab's network, not from lab data.",
        "",
        "Chapters",
        *[f"{mmss(t)} {name}" for t, name in ch],
        "",
        f"Full video (updated December 2026): {main_url}",
        f"Data (Zenodo, concept DOI): {DOI}",
        f"Pull requests: {REPO}/pull/381 and {REPO}/pull/468",
    ])
    check(desc, ch, length)
    return desc


def main() -> None:
    assert len(TITLE_MAIN) <= 100 and len(TITLE_SHORT) <= 100, "YouTube titles are at most 100 characters"
    if sys.argv[1:2] == ["main"]:
        print(main_description())
    elif sys.argv[1:2] == ["short"]:
        print(short_description(sys.argv[2]))
    else:
        main_url, short_url = (sys.argv[1:3] + [None, None])[:2]
        out = ["# YouTube uploads", "",
               "Written by [`youtube_meta.py`](youtube_meta.py) from the timeline; both go up **unlisted**",
               "(Sterling's request for this video) with `youtube/yt_service.py`, which appends the link to",
               "the comment that asked for them.", "",
               "## Main video", "", f"Title: {TITLE_MAIN}", ""]
        out += [f"Uploaded: {main_url}", ""] if main_url else []
        out += ["```", main_description(), "```", "", "## Short version", "", f"Title: {TITLE_SHORT}", ""]
        out += [f"Uploaded: {short_url}", ""] if short_url else []
        out += ["```", short_description(main_url or "(the main video's link)"), "```", ""]
        (HERE / "youtube.md").write_text("\n".join(out))
        print("youtube.md written;", len(TITLE_MAIN), len(TITLE_SHORT), "characters in the titles")


if __name__ == "__main__":
    main()
