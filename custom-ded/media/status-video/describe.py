"""Write the YouTube description for the copper DED status video (issue 524) from the cut's timeline.

    python3 describe.py      # description.md (the text that goes up), after compose.py and a push

Links are pinned to commits on GitHub, so they keep working after branches are merged or deleted: the study's own
files to the commit the video was built from (scenes.STUDY, `main` after PR 471 was merged), and this folder to
the commit checked out here (it must already be on GitHub). YouTube refuses angle brackets in a description and caps
it at 5,000 characters; both are checked, with room for the "Requested in" line yt_service.py appends.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenes as S  # noqa: E402

REPO = "https://github.com/vertical-cloud-lab/digital-alloy-lab"
TITLE = "Copper DED or aluminum LPBF first? The study's answer, for the PIs (preliminary cut)"


def stamp(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def main():
    tl = json.loads((HERE / "out" / "timeline.json").read_text())
    sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    on_remote = subprocess.run(["git", "branch", "-r", "--contains", sha], capture_output=True, text=True).stdout
    assert on_remote.strip(), f"{sha} is not on GitHub yet: push first"

    def study(path):
        return f"{REPO}/blob/{S.STUDY[:12]}/{path}"

    def here(path):
        return f"{REPO}/blob/{sha[:12]}/{path}"

    lines = [
        "Our lab at BYU asked whether to build a custom copper directed energy deposition (DED) machine instead of "
        "the custom aluminum laser powder-bed fusion (LPBF) machine it has been designing. This is the study's "
        "answer for the PIs: build both, the aluminum LPBF first and the copper DED second, and start the DED's "
        "slow steps now. It covers the leading DED design (CuDED-1), its cost, what 1 kW of IR prints, safety, why "
        "the DED is the better discovery machine, the fast track, and what would move the DED to first.",
        "",
        "This is a preliminary cut. It reflects the study as merged in PR 471 (issue 469), a one-day design study: "
        "nothing has been bought, built or quoted by a person, and BYU's Laser Safety Officer, EHS and Facilities "
        "have not reviewed it. Design work that started after PR 471 (CAD reconstructions, subsystem Pareto "
        "studies) is not in it. Prices over $1,000 are rounded to the nearest $500; the ones marked as estimates "
        "are ours. The machine shown is a CAD model and its run is an illustrative animation, not a simulation.",
        "",
        "We'd like your answers to seven questions. Please reply in a comment that starts with the question's "
        "number, for example \"Q3: ...\".",
        "",
    ]
    for t, n, q in tl["questions"]:
        lines.append(f"{n} ({stamp(t)}): {q.replace(chr(0xa0), ' ')}")
    lines += ["", "Chapters"]
    for t, c in tl["chapters"]:
        lines.append(f"{stamp(t)} {c}")
    lines += [
        "",
        "Sources, in our public repository (the study as merged, PR 471):",
        f"The answer, the design and every number's source: {study('custom-ded/README.md')}",
        f"Open decisions: {study('custom-ded/decisions.md')}",
        f"LPBF against DED, and the campaign twin: {study('custom-ded/compare/README.md')}",
        f"Melt-pool model: {study('custom-ded/sim/meltpool/README.md')}",
        f"Fast track and Pareto study: {study('custom-ded/fast-track/README.md')}",
        f"Safety: {study('custom-ded/safety/README.md')}",
        f"The animation: {study('custom-ded/media/README.md')}",
        f"Drafted next steps: {study('custom-ded/pings/README.md')}",
        f"Script, number check and the code that made this video: {here('custom-ded/media/status-video/README.md')}",
        "",
        "Narration: Kokoro TTS (voice af_heart). Charts: matplotlib. CAD: CadQuery. Animation: PyVista.",
    ]
    text = "\n".join(lines)
    assert "<" not in text and ">" not in text, "YouTube refuses angle brackets"
    assert len(text) < 4800, len(text)          # room for the "Requested in" line yt_service.py appends
    (HERE / "description.md").write_text(text + "\n")
    (HERE / "title.txt").write_text(TITLE + "\n")
    print(text)
    print(f"\n{len(text)} characters; study links pinned to {S.STUDY[:12]}, this folder to {sha[:12]}")


if __name__ == "__main__":
    main()
