"""Time each subtitle cue to the word that starts it, from Whisper's word times on the narration.

``tts.py`` splits each narration line into cues and times them by their share of the line's
characters. That drifts where the voice says more than the subtitles show ("E-I-F-N" for EIFN,
"one thousand and fifty-one dollars" for $1,051): a cue could appear a second before its words.
This keeps the cues' text and the lines' start and end, and moves each boundary inside a line to
the start of the cue's first word, as faster-whisper (``small.en``, int8, word times) hears it in
``build/narration.wav``. Where Whisper wrote that word differently, the boundary goes just after
the last word of the cue before, and where it wrote both differently, the boundary keeps its
character-share time. Rewrites ``subtitles.srt`` and prints every boundary it moved.

Run from the repo root after ``tts.py``:

    python -m benchmarks.partial_kgfn.video.subtitle_align
"""

from __future__ import annotations

import difflib
import json
from pathlib import Path

import numpy as np
import soundfile as sf

from .transcript_check import words
from .tts import chunks, fmt_srt, wrap2

HERE = Path(__file__).resolve().parent
PAD = 0.1  # audio either side of a line that Whisper hears (s)


def main() -> None:
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly

    tl = json.loads((HERE / "timeline.json").read_text())
    wav, sr = sf.read(HERE / "build/narration.wav")
    assert sr == 24000
    model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
    cues, moved, kept = [], [], 0
    for sc in tl["scenes"]:
        for ln in sc["lines"]:
            parts = chunks(ln["sub"])
            n = sum(len(p) for p in parts)
            # character-share times, as tts.py writes them
            bounds, t0 = [ln["start"]], ln["start"]
            for p in parts:
                t0 += (ln["end"] - ln["start"]) * len(p) / n
                bounds.append(t0)
            bounds[-1] = ln["end"]
            if len(parts) > 1:
                a = max(ln["start"] - PAD, 0.0)
                seg = wav[int(a * sr):int((ln["end"] + PAD) * sr)]
                seg16 = resample_poly(seg, 2, 3).astype(np.float32)
                segs, _ = model.transcribe(seg16, beam_size=5, word_timestamps=True, language="en")
                heard = [(w.start + a, w.end + a, x) for s in segs for w in s.words for x in words(w.word)]
                # the script's tokens, each with the cue it belongs to
                script, cue_of = [], []
                for k, p in enumerate(parts):
                    for wd in p.split():
                        for x in words(wd):
                            script.append(x)
                            cue_of.append(k)
                sm = difflib.SequenceMatcher(None, script, [x for _, _, x in heard], autojunk=False)
                where = {}  # script token -> heard token, where Whisper heard it as written
                for op, i1, i2, j1, j2 in sm.get_opcodes():
                    if op == "equal":
                        where.update({i1 + d: j1 + d for d in range(i2 - i1)})
                for k in range(1, len(parts)):
                    first = cue_of.index(k)
                    if first in where or first - 1 in where:
                        # the cue's first word as heard, or else just after the last word before it
                        t = heard[where[first]][0] if first in where else heard[where[first - 1]][1] + 0.05
                        # stay inside the line, and keep every cue at least 0.5 s long
                        t = min(max(t, bounds[k - 1] + 0.5), ln["end"] - 0.5)
                        moved.append((ln["id"], k + 1, bounds[k], t, parts[k]))
                        bounds[k] = round(t, 3)
                    else:
                        kept += 1
            for k, p in enumerate(parts):
                cues.append((bounds[k], bounds[k + 1], wrap2(p)))
    srt = [f"{i}\n{fmt_srt(a0)} --> {fmt_srt(a1)}\n{txt}\n" for i, (a0, a1, txt) in enumerate(cues, 1)]
    (HERE / "subtitles.srt").write_text("\n".join(srt))
    for lid, k, old, new, p in moved:
        print(f"{lid:<14} cue {k}: {old:7.2f} -> {new:7.2f} s ({new - old:+.2f})  {p[:44]}")
    d = np.abs([new - old for _, _, old, new, _ in moved])
    print(f"{len(cues)} cues; {len(moved)} boundaries timed to their first word (median shift {np.median(d):.2f} s, "
          f"largest {d.max():.2f} s); {kept} kept at their character-share time")


if __name__ == "__main__":
    main()
