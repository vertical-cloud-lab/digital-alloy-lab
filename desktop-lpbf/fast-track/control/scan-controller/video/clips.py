"""Clips for the scan controller video (issue 551): a scene whose visual is `clip:<name>` plays a frame sequence
(an orbit of the board, the enclosure's assembly, its place in the cabinet), stretched to the scene's length.

For each such scene, the first asset glob in scenes.py that matches two or more PNG frames (sorted by name) becomes
$SCV_SCRATCH/clips/<id>.mp4, 1920 x 1080 at 30 fps. The frames are spread over the scene's narration (lead-in,
passage and tail from out/narration.json) at no fewer than 12 frames a second; a short sequence holds its last
frame. A scene with a single image, or none, has no clip, and compose.py shows its slide (slides.py) instead.

    /tmp/venv312/bin/python clips.py
"""
from __future__ import annotations

import glob
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import look as L  # noqa: E402
import scenes as S  # noqa: E402

CLIPS = L.SCR / "clips"


def frames(scene) -> list[str]:
    for pat in scene.get("assets", []):
        hits = sorted(h for h in glob.glob(str(L.SC / pat)) if h.lower().endswith(".png"))
        if len(hits) >= 2:
            return hits
    return []


def main():
    meta = json.loads((HERE / "out" / "narration.json").read_text())["passages"]
    CLIPS.mkdir(parents=True, exist_ok=True)
    for s in S.SCENES:
        if not s["visual"].startswith("clip:"):
            continue
        fr = frames(s)
        out = CLIPS / f"{s['id']}.mp4"
        if not fr:
            out.unlink(missing_ok=True)
            print(f"  {s['id']}: no frame sequence yet, the slide stands in", flush=True)
            continue
        dur = L.LEAD + meta[s["id"]]["seconds"] + L.TAIL
        rate = max(12.0, len(fr) / dur)
        lst = CLIPS / f"{s['id']}_frames.txt"
        lst.write_text("".join(f"file '{f}'\nduration {1 / rate:.5f}\n" for f in fr) + f"file '{fr[-1]}'\n")
        subprocess.run(["nice", "-n", "10", "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:"
                        "white,fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                        str(out)], check=True)
        print(f"  {s['id']}: {len(fr)} frames at {rate:.1f}/s -> {out.name}", flush=True)


if __name__ == "__main__":
    main()
