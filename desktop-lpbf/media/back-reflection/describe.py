"""Write the YouTube title and description for the back-reflection video (issue 451) from the cut's timeline.

    python3 describe.py      # description.md (the text that goes up), after compose.py; the title is TITLE below

Links are pinned to the commit that is checked out (it must already be on GitHub), so they keep working after the
branch is merged or deleted. YouTube refuses angle brackets in a description and caps it at 5,000 characters; both
are checked here, with room left for the "Requested in" line youtube/yt_service.py appends.
"""
from __future__ import annotations

import json
import pathlib
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
REPO = "https://github.com/vertical-cloud-lab/digital-alloy-lab"
TITLE = "Back reflection on a desktop LPBF printer: where the laser light comes back, and how we keep it out"
STUDY = "desktop-lpbf/analysis/optics/back-reflection"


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
        "Our lab at BYU is building FT-1, a small laser powder-bed fusion (LPBF) printer for aluminum alloy test "
        "pieces, with a 400 W fiber laser. At 1,070 nm aluminum is a mirror, and the scan head's f-theta lens can "
        "send a mirror's reflection straight back into the laser's fiber. This video is for the students building "
        "FT-1: why back reflection matters, where it comes from, which setup mistakes make it dangerous, and what "
        "the design and our procedures do about it.",
        "",
        "Every number in it comes from two ray-tracing studies of FT-1's beam path (issue 451). Our own numbers "
        "are simulated, or estimates where the video says so, and none has been measured yet; a few are published "
        "values the studies cite, such as reflectances and damage limits. The renders are of the CAD model and "
        "the study's tracer, not photographs. Where the two place a part differently (the collimator), the "
        "renders follow the tracer.",
        "",
        "Chapters",
    ]
    for t, c in tl["chapters"]:
        lines.append(f"{stamp(t)} {c}")
    lines += [
        "",
        "Sources, in our public repository:",
        f"The study, with every number in this video (README sections 1-10): {link(STUDY + '/README.md')}",
        f"The tracer and the scripts behind the numbers: {link(STUDY + '/sim/README.md')}",
        f"Script, scene list and the code that made this video: "
        f"{link('desktop-lpbf/media/back-reflection/README.md')}",
        f"Questions and discussion: {REPO}/issues/451",
        "",
        "Narration: Kokoro TTS (voice af_heart). Charts and animations: matplotlib. 3D renders: PyVista, from the "
        "FT-1 CAD and the study's tracer.",
    ]
    text = "\n".join(lines)
    assert "<" not in text and ">" not in text, "YouTube refuses angle brackets"
    assert len(text) < 4800, len(text)
    assert len(TITLE) <= 100, len(TITLE)
    (HERE / "description.md").write_text(text + "\n")
    print(TITLE)
    print(text)
    print(f"\n{len(text)} characters; links pinned to {sha[:12]}")


if __name__ == "__main__":
    main()
