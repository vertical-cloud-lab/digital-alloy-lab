"""End-to-end check of the finished cut (issue 524), run after compose.py and captions.py.

    /tmp/venv312/bin/python verify_cut.py      # out/cut_check.json; exits 1 if a check fails

`narrate.py check` hears each passage on its own. This hears the finished MP4 once, start to end, as a viewer does,
and checks what the cut and the captions could still get wrong:

1. the file: 1920 x 1080 at 30 fps, with sound, 5 to 8 minutes long;
2. its loudness: -16 LUFS integrated (within 0.5 LU), true peak at or below -1 dBFS;
3. every number a scene speaks is heard inside that scene's time in the cut, so each passage sits in its scene,
   whole;
4. every number a caption shows is heard while that caption is up (0.5 s of slack each side), and most of the
   caption's words are heard then too, so the captions are in sync with the voice.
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
from compose import SCR, measure  # noqa: E402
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

    words = hear(MP4)
    tl = {s["id"]: s for s in json.loads((OUT / "timeline.json").read_text())["scenes"]}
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
        cover = sum(w in theirs for w in mine) / len(mine) if mine else 1.0
        rows.append(dict(cue=i, start=round(a, 3), end=round(b, 3), text=text, numbers_missing=missing,
                         words_heard=round(cover, 2)))
        if missing:
            fails.append(f"caption {i} ({a:.1f} s) shows {missing}, not heard while it is up")
        if cover < 0.5:
            low.append(i)
    if low:
        fails.append(f"captions {low}: fewer than half their words heard while up")

    covers = sorted(r["words_heard"] for r in rows)
    res = dict(file=filecheck, loudness=dict(lufs=lufs, true_peak_dbfs=tp),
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
    for f in fails:
        print("FAIL", f)
    print("ok" if not fails else f"{len(fails)} failures")
    sys.exit(0 if not fails else 1)


if __name__ == "__main__":
    main()
