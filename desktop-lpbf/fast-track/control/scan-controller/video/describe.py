"""Write the YouTube title and description for the scan controller video (issue 551) from the cut's timeline.
Adapted from desktop-lpbf/media/back-reflection/describe.py.

    python3 describe.py            # description.md (the text that goes up), after compose.py; the title is TITLE below
    python3 describe.py --draft    # the same, with links to the branch instead of a pushed commit

Links are pinned to the commit that is checked out (it must already be on GitHub), so they keep working after the
branch is merged or deleted. YouTube refuses angle brackets in a description and caps it at 5,000 characters; both
are checked here, with room left for the "Requested in" line youtube/yt_service.py appends.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = "https://github.com/vertical-cloud-lab/digital-alloy-lab"
TITLE = "FT-1's scan controller board: layout, simulations and enclosure (desktop LPBF)"
SC = "desktop-lpbf/fast-track/control/scan-controller"
BRANCH = "claude/scan-controller-pcb-20261217"


def stamp(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def main():
    tl = json.loads((HERE / "out" / "timeline.json").read_text())
    if "--draft" in sys.argv:
        ref = BRANCH
    else:
        sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        on_remote = subprocess.run(["git", "branch", "-r", "--contains", sha], capture_output=True, text=True).stdout
        assert on_remote.strip(), f"{sha} is not on GitHub yet: push first"
        ref = sha[:12]

    def link(path):
        return f"{REPO}/blob/{ref}/{path}"

    lines = [
        "Our lab at BYU is building FT-1, a small laser powder-bed fusion (LPBF) printer for aluminum alloy test "
        "pieces. This video walks through the custom board that will drive its scan head: a Raspberry Pi Pico 2 that "
        "streams XY2-100 positions to a SCANLAB hurrySCAN 25 over isolated RS-422, gates the laser through "
        "optocouplers, two hardware watchdogs and a logic-only gate permit, and sets its power with an isolated "
        "0-10 V output. It replaces an "
        "RTC4 scan card and the Windows PC that card needs. The video covers the layout part by part, the "
        "simulations (ngspice, on-board signal integrity, interference from the cabinet's other equipment, and "
        "heat), the enclosure, and what the board costs.",
        "",
        "Nothing here has been built or measured yet. Every number is simulated, from a model, or an estimate, "
        "and the slides say which; a few are data-sheet values or quotes. The board pictures are KiCad renders "
        "and the enclosure pictures are CAD.",
        "",
        "Chapters",
    ]
    for t, c in tl["chapters"]:
        lines.append(f"{stamp(t)} {c}")
    lines += [
        "",
        "Sources, in our public repository:",
        f"The board, its simulations and the enclosure (README): {link(SC + '/README.md')}",
        f"The circuit, block by block: {link(SC + '/design/spec.md')}",
        f"Script, scene list and the code that made this video: {link(SC + '/video/README.md')}",
        f"Questions and discussion: {REPO}/issues/551",
        "",
        "Narration: Kokoro TTS (voice af_heart). Slides: matplotlib. Board renders: KiCad. Enclosure: CadQuery.",
    ]
    text = "\n".join(lines)
    assert "<" not in text and ">" not in text, "YouTube refuses angle brackets"
    assert len(text) < 4800, len(text)
    assert len(TITLE) <= 100, len(TITLE)
    (HERE / "description.md").write_text(text + "\n")
    print(TITLE)
    print(text)
    print(f"\n{len(text)} characters; links pinned to {ref}")


if __name__ == "__main__":
    main()
