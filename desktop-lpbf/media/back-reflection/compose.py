"""Cut the back-reflection video (issue 451) from the slides, the clips and the narration; write its chapters.

    /tmp/venv312/bin/python compose.py [--draft]   # $BRV_SCRATCH/back-reflection.mp4, out/timeline.json, chapters.txt

Each scene runs for a short lead-in, its narration and a short tail (anims.LEAD and anims.TAIL, so the animations,
which are cued to the words, line up). A static scene holds its slide (slides.py); an animated one plays its clip
(anims.py, render3d.py), held on its last frame if it is short and cut if it is long. Scenes dip to white for a
moment between them. The track is loudness-normalized to -16 LUFS (YouTube turns louder uploads down). The video
stays out of git; everything that makes it is here.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenes as SC  # noqa: E402
from anims import LEAD, TAIL  # noqa: E402
from look import SCR  # noqa: E402

SLIDES, CLIPS = SCR / "slides", SCR / "clips"
MP4 = SCR / "back-reflection.mp4"
SR = 24000
FADE = 0.2


DRAFT = "--draft" in sys.argv                # stand in a plain card for any picture not rendered yet

# Text burned onto the 3D clips, which render3d.py draws without a headline or a source tag: (headline, tag).
OVERLAY = {
    "catseye": ("The lens sends a mirror's light straight back",
                "Simulated · the study's ray tracer in the FT-1 CAD · README §1.2"),
    "stray": (None, "Simulated · 400 W · green: reflected light · README §10.5"),
}


def overlay(sid: str) -> Path | None:
    """A transparent 1920 x 1080 PNG with the scene's headline and tag on white plates, or None."""
    if sid not in OVERLAY:
        return None
    import matplotlib.pyplot as plt
    import look as L
    title, tag = OVERLAY[sid]
    fig = plt.figure(figsize=(L.W_IN, L.H_IN), dpi=L.DPI)
    fig.patch.set_alpha(0.0)
    plate = dict(boxstyle="round,pad=0.35,rounding_size=0.3", fc="white", ec="none", alpha=0.88)
    if title:
        fig.text(0.042, 0.915, title, fontsize=L.H1, weight="semibold", color=L.INK, va="center", ha="left",
                 bbox=plate)
    if tag:
        fig.text(0.042, 0.045, tag, fontsize=L.SMALL, color=L.INK2, va="center", ha="left", bbox=plate)
    L.check_fonts(fig)
    out = SCR / "overlay" / f"{sid}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=L.DPI, transparent=True)
    plt.close(fig)
    return out


def placeholder(s) -> Path:
    import look as L
    p = SCR / "placeholder" / f"{s['id']}.png"
    fig = L.new(s["title"], "Draft: this scene's picture is still rendering")
    fig.text(0.5, 0.5, s["visual"], fontsize=L.BODY, color=L.INK2, ha="center", va="center")
    return L.save(fig, p)


def source(s) -> Path:
    v = s["visual"]
    if v.startswith("anim:"):
        p = CLIPS / f"{s['id']}.mp4"
    elif v.startswith("clip:"):
        p = CLIPS / f"{v.split(':', 1)[1]}.mp4"
    else:
        p = SLIDES / f"{s['id']}.png"
    if DRAFT and not playable(p):
        return placeholder(s)
    return p


def playable(p: Path) -> bool:
    """The file exists and, for a clip, ffprobe can read its length (a clip still being written can't be read)."""
    if not p.exists():
        return False
    if p.suffix != ".mp4":
        return True
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip() not in ("", "N/A")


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


def segment(i, r):
    """One scene's picture as an H.264 segment of exactly its length, cached by its source's bytes and length."""
    d, src = r["seconds"], Path(r["source"])
    ov = overlay(r["id"])
    h = hashlib.sha1(src.read_bytes() + (ov.read_bytes() if ov else b"") + f"{d:.3f}".encode()).hexdigest()[:10]
    seg = SCR / "seg" / f"{i:02d}_{r['id']}_{h}.mp4"
    seg.parent.mkdir(parents=True, exist_ok=True)
    if seg.exists():
        return seg
    fade = f"fade=t=in:st=0:d={FADE}:color=white,fade=t=out:st={d - FADE:.3f}:d={FADE}:color=white"
    if src.suffix == ".png":
        cmd = ["-loop", "1", "-framerate", "30", "-t", f"{d:.3f}", "-i", str(src),
               "-vf", f"scale=1920:1080,{fade},format=yuv420p", "-tune", "stillimage"]
    else:
        vf = (f"scale=1920:1080,fps=30,tpad=stop_mode=clone:stop_duration={d + 1:.3f},"
              f"trim=duration={d:.3f},setpts=PTS-STARTPTS")
        if ov:
            cmd = ["-i", str(src), "-i", str(ov), "-filter_complex",
                   f"[0:v]{vf}[v];[v][1:v]overlay=0:0:format=auto,{fade},format=yuv420p", "-an"]
        else:
            cmd = ["-i", str(src), "-vf", f"{vf},{fade},format=yuv420p", "-an"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *cmd, "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-r", "30", "-t", f"{d:.3f}", str(seg)], check=True)
    return seg


def main():
    meta = json.loads((HERE / "out" / "narration.json").read_text())["passages"]
    audio, timeline, t = [], [], 0.0
    missing = [str(source(s)) for s in SC.SCENES if not source(s).exists()]
    assert not missing, f"missing pictures: {missing}"
    for s in SC.SCENES:
        x, sr = sf.read(meta[s["id"]]["wav"], dtype="float32")
        assert sr == SR, sr
        if x.ndim > 1:
            x = x.mean(axis=1)
        seg = np.concatenate([np.zeros(int(round(LEAD * SR)), np.float32), x,
                              np.zeros(int(round(TAIL * SR)), np.float32)])
        n = int(round(len(seg) / SR * 30))                 # whole frames, so picture and sound stay in step
        seg = np.pad(seg, (0, max(0, int(round(n / 30 * SR)) - len(seg))))[: int(round(n / 30 * SR))]
        dur = n / 30
        timeline.append(dict(id=s["id"], chapter=s["chapter"], title=s["title"], start=round(t, 3),
                             seconds=round(dur, 3), source=str(source(s))))
        audio.append(seg)
        t += dur
    raw = SCR / "track_raw.wav"
    sf.write(raw, np.concatenate(audio), SR)
    wav = loudnorm(raw, SCR / "track.wav")
    parts = [segment(i, r) for i, r in enumerate(timeline)]
    lst = SCR / "seg" / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(wav),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", str(MP4)], check=True)
    chapters, seen = [], set()
    for r in timeline:
        if r["chapter"] not in seen:
            seen.add(r["chapter"])
            chapters.append((r["start"], r["chapter"]))
    (HERE / "chapters.txt").write_text("".join(f"{stamp(a)} {b}\n" for a, b in chapters))
    (HERE / "out" / "timeline.json").write_text(json.dumps(dict(seconds=round(t, 2), lead=LEAD, tail=TAIL,
                                                                 scenes=timeline, chapters=chapters), indent=1))
    print(f"{MP4}: {t / 60:.2f} min, {len(timeline)} scenes, {MP4.stat().st_size / 1e6:.1f} MB")
    for a, b in chapters:
        print(stamp(a), b)


if __name__ == "__main__":
    main()
