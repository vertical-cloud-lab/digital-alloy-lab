"""Build the scan controller video (issue 551) end to end, in order.

    /tmp/venv312/bin/python build.py --draft    # placeholders for missing pictures; description links to the branch
    /tmp/venv312/bin/python build.py            # the final cut: every asset must exist; description pinned to HEAD

Steps: scenes.py (script.md, with the numbers read from the results by results.py) -> renders.py (KiCad 3D renders
of the routed board) -> narrate.py tts -> timing.py -> slides.py -> clips.py -> compose.py -> captions.py ->
describe.py. Each step caches what it can (renders by the board's hash, narration by text, segments by content), so
a rebuild after a change redoes only what changed. Scratch files go to $SCV_SCRATCH (default /tmp/scv).
The final cut (no --draft) stops before anything is drawn if a result is still missing (TODO in the script).
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = sys.executable


def run(*args):
    print("==", " ".join(args), flush=True)
    env = dict(os.environ, OMP_NUM_THREADS=os.environ.get("OMP_NUM_THREADS", "2"))
    subprocess.run(["nice", "-n", "10", PY, *args], cwd=HERE, check=True, env=env)


def main():
    draft = "--draft" in sys.argv
    d = ["--draft"] if draft else []
    run("scenes.py")
    if not draft:
        sys.path.insert(0, str(HERE))
        import scenes
        left = scenes.todo_count()
        if left:
            raise SystemExit(f"{left} result(s) still TODO in the script (see script.md); not making a final cut")
    run("renders.py")
    run("narrate.py", "tts")
    run("timing.py")
    run("slides.py", *d)
    run("clips.py")
    run("compose.py", *d)
    run("captions.py")
    run("describe.py", *d)


if __name__ == "__main__":
    main()
