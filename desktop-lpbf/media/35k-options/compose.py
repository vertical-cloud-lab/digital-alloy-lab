"""Cut the $35,000 video (issue 445) from the slides and the narration, and write its chapters and question list.

    /tmp/venv312/bin/python compose.py       # /tmp/35k/35k-options.mp4, out/timeline.json, chapters.txt

Each scene holds its slide for a short lead-in, its narration and a short tail; question cards hold longer so a
viewer can pause. The track is loudness-normalized to -16 LUFS (YouTube turns louder uploads down). The video
itself stays out of git (it is in /tmp/35k); everything that makes it is here.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenes as SC  # noqa: E402

SCR = pathlib.Path("/tmp/35k")
SLIDES = SCR / "slides"
MP4 = SCR / "35k-options.mp4"
SR = 24000
LEAD, TAIL, QHOLD = 0.5, 0.6, 2.0
FADE = 0.25                                  # a short dip to white between scenes


def loudnorm(src, dst, target=-16.0, tp=-1.5):
    """Two-pass EBU R128 normalization with ffmpeg (measure, then apply in linear mode)."""
    f = f"loudnorm=I={target}:TP={tp}:LRA=11"
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af", f + ":print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", out).group(0))
    f2 = (f + f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", f2, "-ar", "48000", str(dst)], check=True)
    return dst


def stamp(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def main():
    meta = json.loads((HERE / "out" / "narration.json").read_text())["passages"]
    audio, timeline, t = [], [], 0.0
    for s in SC.SCENES:
        x, sr = sf.read(meta[s["id"]]["wav"], dtype="float32")
        assert sr == SR, sr
        if x.ndim > 1:
            x = x.mean(axis=1)
        hold = TAIL + (QHOLD if s["visual"] == "qcard" else 0.0)
        seg = np.concatenate([np.zeros(int(LEAD * SR), np.float32), x, np.zeros(int(hold * SR), np.float32)])
        dur = len(seg) / SR
        timeline.append(dict(id=s["id"], chapter=s["chapter"], title=s["title"], q=s.get("q"), start=round(t, 3),
                             seconds=round(dur, 3), slide=str(SLIDES / f"{s['id']}.png")))
        audio.append(seg)
        t += dur
    y = np.concatenate(audio)
    raw = SCR / "track_raw.wav"
    sf.write(raw, y, SR)
    wav = loudnorm(raw, SCR / "track.wav")
    # the picture: each slide for its scene's length, with a short fade in and out
    parts = []
    for i, r in enumerate(timeline):
        d = r["seconds"]
        h = hashlib.sha1(pathlib.Path(r["slide"]).read_bytes() + f"{d:.3f}".encode()).hexdigest()[:10]
        seg = SCR / "seg" / f"{i:02d}_{r['id']}_{h}.mp4"
        seg.parent.mkdir(parents=True, exist_ok=True)
        parts.append(seg)
        if seg.exists():
            continue
        vf = (f"fade=t=in:st=0:d={FADE}:color=white,fade=t=out:st={d - FADE:.3f}:d={FADE}:color=white,"
              "format=yuv420p")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", f"{d:.3f}",
                        "-i", r["slide"], "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-tune", "stillimage",
                        "-crf", "18", "-r", "30", str(seg)], check=True)
    lst = SCR / "seg" / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(wav),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", str(MP4)], check=True)
    total = t
    chapters, seen = [], set()
    for r in timeline:
        if r["chapter"] not in seen:
            seen.add(r["chapter"])
            chapters.append((r["start"], r["chapter"]))
    qs = [(r["start"], r["title"], r["q"]) for r in timeline if r["q"]]
    (HERE / "chapters.txt").write_text("".join(f"{stamp(a)} {b}\n" for a, b in chapters))
    (HERE / "out" / "timeline.json").write_text(json.dumps(dict(seconds=round(total, 2), scenes=timeline,
                                                                 chapters=chapters, questions=qs), indent=1))
    print(f"{MP4}: {total / 60:.2f} min, {len(timeline)} scenes")
    for a, b in chapters:
        print(stamp(a), b)
    for a, n, q in qs:
        print(stamp(a), n, q)


if __name__ == "__main__":
    main()
