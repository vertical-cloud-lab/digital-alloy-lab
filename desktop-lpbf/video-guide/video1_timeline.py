#!/usr/bin/env python3
"""Recovers the step timeline of byu-vcl issue 444's video 1 (YouTube QySOu-Z70ek, text-free; UOckkXVEs0Q, labeled).

Video 1 is DAL PR 266's build renderer (desktop-lpbf/cad/render_build.py at 7a92220) driven by byu-vcl PR 448's
lpbf-videos/video1_build.py (7266e47), which switches every caption off and re-paces the animation for 30 fps. This
script copies video1_build.py, has its caption stub log each caption with the frame it starts on instead, and runs every
chapter in video1_build.py's own --count mode, which steps through the shots without drawing or cutting anything.
Each chapter's frame count must equal the video's (CHAPTER_FRAMES), or the script stops.

Setup (about 5 min): a Python 3.12 venv with cadquery==2.8.0 cadquery-ocp==7.9.3.1.1 pyvista==0.49.2 numpy pillow scipy
trimesh shapely manifold3d matplotlib networkx rtree (cadquery 2.8 has no wheels for 3.14), plus xvfb-run, then:

    git -C <dal checkout> archive 7a922200248bf3738292032c9b099b9b22bee821 desktop-lpbf | tar -x -C /tmp/v1src
    curl -fsSL https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/7266e47f86599f465cf1ac2e6fe4cb2af2b462e6/lpbf-videos/video1_build.py \\
        -o /tmp/video1_build.py
    python desktop-lpbf/video-guide/video1_timeline.py --script /tmp/video1_build.py --src /tmp/v1src --python /tmp/venv/bin/python

Each chapter takes 2 to 8 minutes on a 4-core runner (three run at a time). Writes video1-captions.json and
video1-steps.csv beside this file.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS = 30
CHAPTERS = ("intro", "kit", "chamber", "parts", "module", "process", "tray")
# frames per chapter clip in the rendered video (byu-vcl's stage-2 scene records, n_frames), and the joined video's
# chapter starts: each chapter after the first overlaps the one before by a 0.4 s (12 frame) cross-fade
CHAPTER_FRAMES = dict(intro=120, kit=308, chamber=661, parts=202, module=611, process=1165, tray=645)
CROSSFADE = 12

STUB = "RB.Stage.caption = _nothing\n"
LOGGER = '''CAPLOG = []
def _log_caption(stage, text, sub=""):
    n = ENC.n if ENC is not None else -1
    if not CAPLOG or (CAPLOG[-1][1], CAPLOG[-1][2]) != (text, sub or ""):
        CAPLOG.append((n, text, sub or ""))
RB.Stage.caption = _log_caption
import atexit
def _dump():
    out = os.environ.get("CAPLOG_OUT")
    if out:
        open(out, "w").write(json.dumps(dict(n=(ENC.n if ENC is not None else None), caps=CAPLOG)))
atexit.register(_dump)
'''


def ts(frame):
    s = frame / FPS
    return f"{int(s // 60)}:{s % 60:04.1f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--script", required=True, help="byu-vcl lpbf-videos/video1_build.py at 7266e47")
    ap.add_argument("--src", required=True, help="a folder holding DAL's desktop-lpbf/ at 7a92220")
    ap.add_argument("--python", default="python3", help="the venv's python, with cadquery and pyvista")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--logs", help="a folder of <chapter>.json caption logs from an earlier run: skip the counting")
    args = ap.parse_args()

    work = Path(tempfile.mkdtemp(prefix="v1timeline-"))
    src = Path(args.script).read_text()
    assert src.count(STUB) == 1, "video1_build.py is not the version this script patches (7266e47)"
    (work / "video1_build.py").write_text(src.replace(STUB, LOGGER))
    env = dict(os.environ, LPBF_SRC=str(Path(args.src).resolve()), LPBF_OUT=str(work / "out"))

    def count(chapter):
        out = work / f"{chapter}.json"
        subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1920x1080x24", args.python, "video1_build.py", chapter, "--count"],
                       cwd=work, env=dict(env, CAPLOG_OUT=str(out)), check=True, stdout=subprocess.DEVNULL)
        return chapter, json.loads(out.read_text())

    if args.logs:
        logs = {c: json.loads((Path(args.logs) / f"{c}.json").read_text()) for c in CHAPTERS}
    else:
        with ThreadPoolExecutor(args.jobs) as pool:
            logs = dict(pool.map(count, CHAPTERS))

    start, rows, chapters = 0, [], {}
    for c in CHAPTERS:
        n = logs[c]["n"]
        if n != CHAPTER_FRAMES[c]:
            raise SystemExit(f"{c}: {n} frames, but the video's chapter has {CHAPTER_FRAMES[c]}")
        chapters[c] = dict(start_frame=start, frames=n)
        rows += [dict(chapter=c, frame=start + max(f, 0), chapter_frame=max(f, 0), title=t, step=s) for f, t, s in logs[c]["caps"]]
        start += n - CROSSFADE
    total = start + CROSSFADE
    for i, r in enumerate(rows):
        r["end_frame"] = rows[i + 1]["frame"] if i + 1 < len(rows) else total

    about = ("Every step caption of byu-vcl issue 444's video 1 (machining and assembly of the desktop LPBF; YouTube "
             "QySOu-Z70ek, text-free, and UOckkXVEs0Q, the same frames labeled), with the frame it starts on in the joined "
             "30 fps video. The video draws no captions; these are the ones DAL PR 266's build renderer (7a92220) would "
             "have drawn. Recovered by running byu-vcl PR 448's video1_build.py (7266e47) in its --count mode with "
             "Stage.caption logged (video1_timeline.py). Each chapter's frame count matches the video's: chapter starts "
             "below, 0.4 s cross-fades.")
    steps = [dict(start=ts(r["frame"]), end=ts(r["end_frame"]),
                  **{k: r[k] for k in ("frame", "end_frame", "chapter", "chapter_frame", "title", "step")}) for r in rows]
    (HERE / "video1-captions.json").write_text(
        json.dumps(dict(about=about, fps=FPS, frames=total, chapters=chapters, steps=steps), indent=1, ensure_ascii=False) + "\n")
    with open(HERE / "video1-steps.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["start", "end", "seconds", "chapter", "heading", "step"])
        for r in rows:
            w.writerow([ts(r["frame"]), ts(r["end_frame"]), f"{(r['end_frame'] - r['frame']) / FPS:.1f}", r["chapter"],
                        r["title"], r["step"]])
    print(f"{len(rows)} steps over {total} frames ({ts(total)})")


if __name__ == "__main__":
    main()
