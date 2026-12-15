"""Write the YouTube description for the $35,000 video (issue 445) from the cut's timeline.

    python3 describe.py      # description.md (the text that goes up), after compose.py

Links are pinned to the commit that is checked out (it must already be on GitHub), so they keep working after the
branch is merged or deleted. YouTube refuses angle brackets in a description and caps it at 5,000 characters; both
are checked here.
"""
from __future__ import annotations

import json
import pathlib
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
REPO = "https://github.com/vertical-cloud-lab/digital-alloy-lab"
TITLE = "Desktop LPBF on a $35,000 equipment budget: designs, options and open questions"


def stamp(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def main():
    tl = json.loads((HERE / "out" / "timeline.json").read_text())
    sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    on_remote = subprocess.run(["git", "branch", "-r", "--contains", sha], capture_output=True, text=True).stdout
    assert on_remote.strip(), f"{sha} is not on GitHub yet: push first"

    def link(path):
        return f"{REPO}/blob/{sha[:12]}/{path}"

    lines = [
        "Our lab at BYU is designing a small laser powder-bed fusion (LPBF) machine to print aluminum alloy test "
        "pieces. This video goes through three designs that fit, or nearly fit, a $35,000 equipment budget, the "
        "laser options, and the calls that are still open. The $35,000 counts purchases only: parts, materials, "
        "outside work, tax and shipping. BYU student and shop time is not counted. Prices over $1,000 are rounded to the "
        "nearest $500, and the ones marked as estimates are ours. The renders are of CAD models; none of this has "
        "been built yet.",
        "",
        "We'd like your answers to seven questions. Please reply in a comment that starts with the question's "
        "number, for example \"Q3: ...\".",
        "",
    ]
    for t, n, q in tl["questions"]:
        lines.append(f"{n} ({stamp(t)}): {q}")
    lines += ["", "Chapters"]
    for t, c in tl["chapters"]:
        lines.append(f"{stamp(t)} {c}")
    lines += [
        "",
        "Sources, in our public repository:",
        f"Designs B, K and C, their bills and their odds: {link('desktop-lpbf/pareto/byu-built/README.md')}",
        f"Details (laser options, make or buy, what pushes each design over): "
        f"{link('desktop-lpbf/pareto/byu-built/details.md')}",
        f"Laser options and their sources: {link('desktop-lpbf/pareto/process/README.md')}",
        f"High-temperature filaments on the Bambu H2D, with the CalculiX runs: "
        f"{link('desktop-lpbf/fast-track/printed/high-temp/README.md')}",
        f"Script, scene list and the code that made this video: {link('desktop-lpbf/media/35k-options/README.md')}",
        "",
        "Narration: Kokoro TTS (voice af_heart). Charts: matplotlib. Simulations: CalculiX.",
    ]
    text = "\n".join(lines)
    assert "<" not in text and ">" not in text, "YouTube refuses angle brackets"
    assert len(text) < 4800, len(text)          # room for the "Requested in" line yt_service.py appends
    (HERE / "description.md").write_text(text + "\n")
    print(text)
    print(f"\n{len(text)} characters; links pinned to {sha[:12]}")


if __name__ == "__main__":
    main()
