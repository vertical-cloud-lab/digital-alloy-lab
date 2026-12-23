"""End-to-end check of the finished cut (issue 524), run after compose.py and captions.py.

    /tmp/venv312/bin/python verify_cut.py      # out/cut_check.json; exits 1 if a check fails

`narrate.py check` hears each passage on its own. This hears the finished MP4 once, start to end, as a viewer does,
and checks what the cut and the captions could still get wrong:

1. the file: 1920 x 1080 at 30 fps, with sound, 5 to 8 minutes long;
2. its loudness: -16 LUFS integrated (within 0.5 LU), true peak at or below -1 dBFS;
3. every number a scene speaks is heard inside that scene's time in the cut, so each passage sits in its scene,
   whole;
4. every number a caption shows is heard while that caption is up (0.5 s of slack each side), and most of the
   caption's words are heard then too, so the captions are in sync with the voice;
5. every scene shows its own picture: frames at 10, 50 and 90 % of each scene match that scene's slide (outside the
   animation's box, for the clip scenes) far better than any other slide, and inside the box the animation is at the
   right moment of the source file (frames at 20, 50 and 80 % of each clip against the source at that time).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenes as S  # noqa: E402
from compose import ANIM, CLIP_BOX, SCR, measure  # noqa: E402
from narrate import heard_values, spoken, words_to_values  # noqa: E402

OUT = HERE / "out"
MP4 = SCR / "cuded-status.mp4"
SLACK = 0.5
STOP = {"a", "an", "the", "and", "or", "of", "to", "in", "on", "at", "is", "it", "its", "for", "with", "by", "s"}


def toks(t: str) -> list[str]:
    return [w for w in re.findall(r"[a-z]+", t.lower().replace("-", " ")) if w not in STOP]


def srt(path: Path):
    cues = []
    for block in path.read_text().strip().split("\n\n"):
        lines = block.split("\n")
        a, b = [x.strip() for x in lines[1].split("-->")]
        sec = [sum(float(p) * m for p, m in zip(re.split("[:,]", x), (3600, 60, 1, 0.001))) for x in (a, b)]
        cues.append((sec[0], sec[1], " ".join(lines[2:])))
    return cues


def hear(path: Path):
    from faster_whisper import WhisperModel
    wav = SCR / "cut_16k.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-ac", "1", "-ar", "16000", str(wav)], check=True)
    import soundfile as sf
    x, _ = sf.read(wav, dtype="float32")
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(x, language="en", word_timestamps=True, beam_size=5)
    # Keep each word as Whisper gives it, leading space and all: with word timestamps it splits "6.7" into "6" and
    # ".7", and "$36,000" into "$36" and ",000", and only the raw tokens join back into the number.
    return [(w.start, w.end, w.word) for s in segs for w in s.words]


def gray(path: Path, t: float, size, crop=None):
    """One frame of a video at t seconds, gray, as floats; crop is (x, y, w, h) in the source's pixels."""
    import numpy as np
    vf = (f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}," if crop else "") + f"scale={size[0]}:{size[1]}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "gray", "pipe:"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(size[1], size[0]).astype(float)


def pictures(tl, fails):
    """Check 5: each scene shows its own slide, and each clip the right moment of the animation."""
    import numpy as np
    from PIL import Image
    size = (480, 270)                                     # a quarter of 1080p is plenty to tell slides apart
    slides = {r["id"]: np.asarray(Image.open(r["slide"]).convert("L").resize(size, Image.BILINEAR), float)
              for r in tl}
    x, y, w, h = CLIP_BOX
    box = np.ones(size[::-1], bool)
    box[y // 4 - 1:(y + h) // 4 + 1, x // 4 - 1:(x + w) // 4 + 1] = False
    rows = {}
    for r in tl:
        mask = box if r.get("clip") else np.ones(size[::-1], bool)
        own, other = [], []
        for frac in (0.1, 0.5, 0.9):
            f = gray(MP4, r["start"] + r["seconds"] * frac, size)
            d = {k: float(np.abs(f - v)[mask].mean()) for k, v in slides.items()}
            own.append(d[r["id"]])
            other.append(min(v for k, v in d.items() if k != r["id"]))
        row = dict(slide_diff=round(max(own), 2), nearest_other=round(min(other), 2))
        if max(own) > 4 or min(other) - max(own) < 4:
            fails.append(f"scene {r['id']}: its frames don't clearly show its slide ({row})")
        if r.get("clip"):
            a, b = r["clip"]
            csize = (w // 4, h // 4)
            diffs, shifted = [], []
            for frac in (0.2, 0.5, 0.8):
                dt = (b - a) * frac
                f = gray(MP4, r["start"] + dt, csize, crop=CLIP_BOX)
                diffs.append(float(np.abs(f - gray(ANIM, a + dt, csize)).mean()))
                shifted.append(float(np.abs(f - gray(ANIM, a + dt + 3.0, csize)).mean()))
            row.update(clip_diff=round(max(diffs), 2), clip_diff_3s_later=round(min(shifted), 2))
            if max(diffs) > 8:
                fails.append(f"scene {r['id']}: the animation in its box isn't {a}-{b} s of the source ({row})")
        rows[r["id"]] = row
    return rows


def heard_in(words, a, b):
    """The heard text of the words that overlap [a, b]."""
    return "".join(w for s, e, w in words if e > a and s < b).strip()


def main():
    fails = []
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json",
                                       str(MP4)], capture_output=True, text=True, check=True).stdout)
    v = next(s for s in probe["streams"] if s["codec_type"] == "video")
    has_audio = any(s["codec_type"] == "audio" for s in probe["streams"])
    dur = float(probe["format"]["duration"])
    filecheck = dict(width=v["width"], height=v["height"], fps=v["r_frame_rate"], audio=has_audio,
                     seconds=round(dur, 2), bytes=int(probe["format"]["size"]))
    if (v["width"], v["height"], v["r_frame_rate"]) != (1920, 1080, "30/1") or not has_audio:
        fails.append(f"file: {filecheck}")
    if not 300 <= dur <= 480:
        fails.append(f"length {dur:.1f} s is outside 5 to 8 minutes")

    lufs, tp = measure(MP4)
    if abs(lufs + 16) > 0.5 or tp > -1.0:
        fails.append(f"loudness {lufs} LUFS, true peak {tp} dBFS")

    tl_rows = json.loads((OUT / "timeline.json").read_text())["scenes"]
    pics = pictures(tl_rows, fails)
    words = hear(MP4)
    tl = {s["id"]: s for s in tl_rows}
    scenes = {}
    for s in S.SCENES:
        r = tl[s["id"]]
        a, b = r["start"], r["start"] + r["seconds"]
        want = Counter(words_to_values(spoken(s["narration"])))
        got = Counter(heard_values(heard_in(words, a, b)))
        missing = sorted((want - got).elements())
        scenes[s["id"]] = dict(start=a, end=round(b, 3), numbers=sum(want.values()), missing=missing)
        if missing:
            fails.append(f"scene {s['id']}: {missing} not heard between {a:.1f} and {b:.1f} s")

    cues = srt(HERE / "captions.en.srt")
    rows, low = [], []
    for i, (a, b, text) in enumerate(cues, 1):
        heard = heard_in(words, a - SLACK, b + SLACK)
        shown_vals = Counter(heard_values(text))
        missing = sorted((shown_vals - Counter(heard_values(heard))).elements())
        mine, theirs = toks(text), set(toks(heard))
        joined = "".join(toks(heard))                   # Whisper may write a compound as one word ("meltpool")
        cover = sum(w in theirs or w in joined for w in mine) / len(mine) if mine else 1.0
        rows.append(dict(cue=i, start=round(a, 3), end=round(b, 3), text=text, numbers_missing=missing,
                         words_heard=round(cover, 2)))
        if missing:
            fails.append(f"caption {i} ({a:.1f} s) shows {missing}, not heard while it is up")
        if cover < 0.5:
            low.append(i)
    if low:
        fails.append(f"captions {low}: fewer than half their words heard while up")

    covers = sorted(r["words_heard"] for r in rows)
    res = dict(file=filecheck, loudness=dict(lufs=lufs, true_peak_dbfs=tp), pictures=pics,
               scenes=scenes, captions=dict(cues=len(cues), words_heard_median=covers[len(covers) // 2],
                                            words_heard_min=covers[0], rows=rows),
               words_heard_total=len(words), fails=fails, ok=not fails)
    (OUT / "cut_check.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    n_num = sum(r["numbers"] for r in scenes.values())
    n_miss = sum(len(r["missing"]) for r in scenes.values())
    n_cap = sum(len(r["numbers_missing"]) == 0 and bool(heard_values(r["text"])) for r in rows)
    n_capnum = sum(bool(heard_values(r["text"])) for r in rows)
    print(f"file {filecheck['width']}x{filecheck['height']} {filecheck['fps']} fps, {dur / 60:.2f} min, "
          f"{filecheck['bytes'] / 1e6:.1f} MB; loudness {lufs} LUFS, true peak {tp} dBFS")
    print(f"scene numbers heard in place: {n_num - n_miss}/{n_num}; captions with numbers heard while up: "
          f"{n_cap}/{n_capnum}; caption words heard while up: median {res['captions']['words_heard_median']}, "
          f"min {res['captions']['words_heard_min']}")
    worst = max(v["slide_diff"] for v in pics.values())
    gap = min(v["nearest_other"] - v["slide_diff"] for v in pics.values())
    clips = [v["clip_diff"] for v in pics.values() if "clip_diff" in v]
    print(f"pictures: every scene's frames match its slide (worst mean difference {worst:.1f} of 255, the nearest "
          f"other slide at least {gap:.1f} further); clips match the source at their times (worst {max(clips):.1f})")
    for f in fails:
        print("FAIL", f)
    print("ok" if not fails else f"{len(fails)} failures")
    sys.exit(0 if not fails else 1)


if __name__ == "__main__":
    main()
