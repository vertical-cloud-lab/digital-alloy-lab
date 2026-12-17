"""Build the scan controller video (issue 551) end to end, in order.

    /tmp/venv312/bin/python build.py --draft    # placeholders for missing pictures; description links to the branch
    /tmp/venv312/bin/python build.py            # the final cut: every asset must exist; description pinned to HEAD

Steps: scenes.py (script.md) -> narrate.py tts -> timing.py -> slides.py -> clips.py -> compose.py -> captions.py
-> describe.py. Each step caches what it can (narration by text, segments by content), so a rebuild after a change
redoes only what changed. Scratch files go to $SCV_SCRATCH (default /tmp/scv).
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
    run("narrate.py", "tts")
    run("timing.py")
    run("slides.py", *d)
    run("clips.py")
    run("compose.py", *d)
    run("captions.py")
    run("describe.py", *d)


if __name__ == "__main__":
    main()
