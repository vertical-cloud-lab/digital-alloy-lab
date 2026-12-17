"""Cut the copper DED status video (issue 524) from the slides, the text-free animation and the narration, and write
its chapters and question list. Adapted from the desktop LPBF's $35,000 video (compose.py on PR 294's branch), with
clips of `custom-ded/media/cuded1-assembly-run.mp4` as scene backgrounds.

    /tmp/venv312/bin/python compose.py       # $CUV_SCRATCH/cuded-status.mp4 (default /tmp/cuv), out/timeline.json,
                                             # chapters.txt

Each scene holds its picture for a short lead-in, its narration and a short tail; question cards hold longer so a
viewer can pause. An animation scene lasts as long as its clip (played at its own speed, scaled into the picture
area under the title) or its narration, whichever is longer; if the narration runs past the clip, the clip's last
frame holds. Scene lengths are whole frames at 30 fps, and each scene's sound is cut to the same length, so picture
and sound can't drift apart. The sound track is loudness-normalized to -16 LUFS in two passes (EBU R128, ffmpeg's
loudnorm, linear mode). The video stays out of git (it is in /tmp/cuv); everything that makes it is here.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import scenes as SC  # noqa: E402
from slides import CLIP_BOX  # noqa: E402

SCR = pathlib.Path(os.environ.get("CUV_SCRATCH", "/tmp/cuv"))
SLIDES = SCR / "slides"
MP4 = SCR / "cuded-status.mp4"
ANIM = ROOT / "custom-ded" / "media" / "cuded1-assembly-run.mp4"
SR, FPS = 24000, 30
LEAD, TAIL, QHOLD = 0.4, 0.5, 1.0            # s of silence before and after each passage; extra hold on a question card
FADE = 0.25                                  # a short dip to white between scenes


def frames(t):
    return int(round(t * FPS))


def loudnorm(src, dst, target=-16.0, tp=-1.5):
    """Two-pass EBU R128 normalization with ffmpeg (measure, then apply in linear mode)."""
    f = f"loudnorm=I={target}:TP={tp}:LRA=11"
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af", f + ":print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", out).group(0))
    f2 = (f + f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", f2, "-ar", "48000", str(dst)], check=True)
    return m


def measure(path):
    """Integrated loudness and true peak of a finished file (ebur128)."""
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = out[out.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))
    return i, tp


def stamp(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def segment(i, r):
    """Encode one scene's picture: a still, or the still with its animation clip laid over the picture area."""
    n = r["frames"]
    d = n / FPS
    slide = pathlib.Path(r["slide"])
    sig = slide.read_bytes() + f"{n}|{r.get('clip')}".encode()
    h = hashlib.sha1(sig).hexdigest()[:10]
    seg = SCR / "seg" / f"{i:02d}_{r['id']}_{h}.mp4"
    seg.parent.mkdir(parents=True, exist_ok=True)
    if seg.exists():
        return seg
    fade = (f"fade=t=in:st=0:d={FADE}:color=white,fade=t=out:st={d - FADE:.3f}:d={FADE}:color=white,"
            "format=yuv420p")
    if r.get("clip"):
        a, b = r["clip"]
        x, y, w, hh = CLIP_BOX
        hold = max(0.0, d - (b - a))
        fc = (f"[1:v]trim=start={a}:end={b},setpts=PTS-STARTPTS,scale={w}:{hh}:flags=lanczos,"
              f"tpad=stop_mode=clone:stop_duration={hold + 0.1:.3f}[c];"
              f"[0:v][c]overlay={x}:{y}:shortest=0,trim=end_frame={n},{fade}[v]")
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{d + 0.2:.3f}",
               "-i", str(slide), "-i", str(ANIM), "-filter_complex", fc, "-map", "[v]", "-frames:v", str(n),
               "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(FPS), str(seg)]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}",
               "-i", str(slide), "-vf", fade, "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium",
               "-tune", "stillimage", "-crf", "18", "-r", str(FPS), str(seg)]
    subprocess.run(cmd, check=True)
    return seg


def main():
    meta = json.loads((HERE / "out" / "narration.json").read_text())["passages"]
    audio, timeline, t = [], [], 0.0
    for s in SC.SCENES:
        x, sr = sf.read(meta[s["id"]]["wav"], dtype="float32")
        assert sr == SR, sr
        if x.ndim > 1:
            x = x.mean(axis=1)
        speech = len(x) / SR
        want = LEAD + speech + TAIL + (QHOLD if s["visual"] == "qcard" else 0.0)
        if s["visual"] == "clip":
            want = max(want, s["clip"][1] - s["clip"][0])
        n = frames(want)
        samples = n * SR // FPS
        seg = np.zeros(samples, np.float32)
        lead = int(LEAD * SR)
        seg[lead:lead + len(x)] = x[: samples - lead]
        timeline.append(dict(id=s["id"], chapter=s["chapter"], title=s["title"], q=s.get("q"),
                             start=round(t, 3), seconds=round(n / FPS, 3), frames=n, speech=round(speech, 3),
                             slide=str(SLIDES / f"{s['id']}.png"), clip=s.get("clip")))
        audio.append(seg)
        t += n / FPS
    y = np.concatenate(audio)
    raw = SCR / "track_raw.wav"
    sf.write(raw, y, SR)
    m = loudnorm(raw, SCR / "track.wav")
    parts = [segment(i, r) for i, r in enumerate(timeline)]
    lst = SCR / "seg" / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i",
                    str(SCR / "track.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a",
                    "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(MP4)], check=True)
    total = t
    chapters, seen = [], set()
    for r in timeline:
        if r["chapter"] not in seen:
            seen.add(r["chapter"])
            chapters.append((r["start"], r["chapter"]))
    qs = [(r["start"], r["title"], r["q"]) for r in timeline if r["q"]]
    li, ltp = measure(MP4)
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream="
                                       "codec_type,duration,width,height,r_frame_rate", "-of", "json", str(MP4)],
                                      capture_output=True, text=True).stdout)
    (HERE / "chapters.txt").write_text("".join(f"{stamp(a)} {b}\n" for a, b in chapters))
    (HERE / "out" / "timeline.json").write_text(json.dumps(dict(
        seconds=round(total, 2), scenes=timeline, chapters=chapters, questions=qs,
        loudness=dict(target_lufs=-16.0, input_lufs=float(m["input_i"]), output_lufs=li, true_peak_dbfs=ltp),
        file=dict(bytes=int(probe["format"]["size"]), duration=float(probe["format"]["duration"]),
                  streams=probe["streams"])), indent=1))
    print(f"{MP4}: {total / 60:.2f} min ({stamp(total)}), {len(timeline)} scenes, "
          f"{int(probe['format']['size']) / 1e6:.1f} MB; loudness {li:.1f} LUFS, true peak {ltp:.1f} dBFS")
    for a, b in chapters:
        print(stamp(a), b)
    for a, n, q in qs:
        print(stamp(a), n, q)


if __name__ == "__main__":
    main()
