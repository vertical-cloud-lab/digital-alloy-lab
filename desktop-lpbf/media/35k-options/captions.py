"""Captions for the video (issue 445): one SRT cue per sentence or clause of the script, timed from the narration
itself. faster-whisper (base.en) gives each passage's word timestamps; the script's words are matched to the heard
words (difflib), and a cue starts at its first word's time, taken from the heard words where the two differ
(whisper writes "35,000" where the script says "thirty-five thousand"). Cues show the written text, not the voice's
spellings: the voice says "P P S", the caption says "PPS".

    /tmp/venv312/bin/python captions.py      # captions.en.srt; needs the narration in /tmp/35k/narr (narrate.py tts)

The YouTube token a plain run holds is upload-only (youtube.upload, youtube.readonly), and captions.insert needs more,
so the file goes up from a session with the channel's full token, or by hand in YouTube Studio (Subtitles, Upload
file, With timing).
"""
from __future__ import annotations

import json
import re
import sys
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenes as S  # noqa: E402
from compose import LEAD  # noqa: E402  (the silence before each passage)
from narrate import spoken  # noqa: E402

OUT = HERE / "out"
MAXLINE, MAXCUE = 42, 84            # two lines of at most 42 characters


def written(t: str) -> str:
    """Letters spelled out for the voice, joined again: "P P S U" -> "PPSU"."""
    t = re.sub(r"\b(?:[A-Z] ){1,5}[A-Z]\b", lambda m: m.group(0).replace(" ", ""), t)
    return re.sub(r"\s+", " ", t).strip()


def split_once(p: str) -> list[str]:
    """Split a too-long clause in two, nearest its middle: at punctuation if there is any in its middle 60 %, else
    before a conjunction ("and a half" excepted), else at a space."""
    mid, lo, hi = len(p) / 2, 0.2 * len(p), 0.8 * len(p)
    punct = [m.end() for m in re.finditer(r"[,;:—]\s", p)]
    conj = [m.start() + 1 for m in re.finditer(
        r"\s(?:and(?! a half| a quarter)|but|so|or|which|because|while|then|only if|unless|until|when)\s", p)]
    spaces = [m.start() + 1 for m in re.finditer(r"\s", p)]
    for cands in ([c for c in punct if lo <= c <= hi], [c for c in conj if lo <= c <= hi], spaces):
        if cands:
            c = min(cands, key=lambda c: abs(c - mid))
            return [p[:c].strip(), p[c:].strip()]
    return [p]


def wrap(cue: str) -> str | None:
    """Two balanced lines of at most MAXLINE characters, or None if the cue doesn't fit."""
    if len(cue) <= MAXLINE:
        return cue
    ok = [m.start() for m in re.finditer(r" ", cue) if m.start() <= MAXLINE and len(cue) - m.start() - 1 <= MAXLINE]
    if not ok:
        return None
    i = min(ok, key=lambda i: abs(i - len(cue) / 2))
    return cue[:i] + "\n" + cue[i + 1:]


def chunks(text: str) -> list[str]:
    out = []
    for sent in re.split(r"(?<=[.?!])\s+", text):
        parts = [sent]
        while any(len(p) > MAXCUE or wrap(p) is None for p in parts):
            parts = [q for p in parts for q in (split_once(p) if len(p) > MAXCUE or wrap(p) is None else [p])]
        out += [p for p in parts if p]
    return out


def stamp(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def words_of(model, wav: str):
    import soundfile as sf
    from scipy.signal import resample_poly
    x, sr = sf.read(wav, dtype="float32")
    x = resample_poly(x, 16000 // gcd(16000, sr), sr // gcd(16000, sr)).astype("float32")
    segs, _ = model.transcribe(x, language="en", word_timestamps=True)
    return [(w.start, w.end, w.word.strip()) for s in segs for w in s.words]


def onsets(wav: str, quiet_db: float = -40.0, min_gap: float = 0.15) -> list[float]:
    """Times (s into the passage) where speech starts after at least min_gap of silence, from 10 ms RMS frames.
    Whisper's word times for numbers can be a few tenths late; a cue that starts after a pause starts here."""
    import numpy as np
    import soundfile as sf
    x, sr = sf.read(wav, dtype="float32")
    hop = int(0.01 * sr)
    n = len(x) // hop
    rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1))
    quiet = 20 * np.log10(rms / rms.max() + 1e-9) < quiet_db
    out, run = [], 0
    for i, q in enumerate(quiet):
        if q:
            run += 1
        else:
            if run * 0.01 >= min_gap:
                out.append(i * 0.01)
            run = 0
    return out


def toks(t: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", t.lower().replace("-", " "))


def time_cues(cues: list[str], words: list[tuple]) -> list[tuple[float, float]]:
    """Each cue's [start, end] within its passage, from the heard words matched to the script's words."""
    import difflib
    script, first, last = [], [], []
    for c in cues:
        t = toks(spoken(c))
        first.append(len(script))
        script += t
        last.append(len(script) - 1)
    heard = [" ".join(toks(w[2])) for w in words]
    sm = difflib.SequenceMatcher(None, script, heard, autojunk=False)
    pairs = [(i + k, j + k) for i, j, n in sm.get_matching_blocks() for k in range(n)]
    pairs = [(-1, None)] + pairs + [(len(script), None)]

    def at(i: int, edge: int) -> float:
        """Script word i's start (edge 0) or end (edge 1). A matched word has its own time. Unmatched script words
        between two matched ones share the span of the unmatched heard words between them ("two hundred" takes
        "200"'s time); if no heard word is there, they sit just before the next matched word, about 0.4 s each, so
        the pause after a sentence stays with the cue before it."""
        for (i0, j0), (i1, j1) in zip(pairs, pairs[1:]):
            if i0 <= i <= i1:
                if i == i0 and j0 is not None:
                    return words[j0][edge]
                if i == i1 and j1 is not None:
                    return words[j1][edge]
                n, k = i1 - i0 - 1, i - i0 - 1
                lo = j0 + 1 if j0 is not None else 0
                hi = j1 - 1 if j1 is not None else len(words) - 1
                if hi >= lo:
                    t0, t1 = words[lo][0], words[hi][1]
                    return t0 + (t1 - t0) * (k + edge) / n
                t0 = words[j0][1] if j0 is not None else words[0][0]
                t1 = words[j1][0] if j1 is not None else words[-1][1]
                d = min((t1 - t0) / n, 0.4)
                return t1 - (n - k - edge) * d
        return words[-1][1]
    starts = [at(i, 0) for i in first]
    ends = [at(i, 1) for i in last]
    return [(a, max(b, a + 0.3)) for a, b in zip(starts, ends)]


def main():
    from faster_whisper import WhisperModel
    meta = json.loads((OUT / "narration.json").read_text())["passages"]
    tl = {s["id"]: s for s in json.loads((OUT / "timeline.json").read_text())["scenes"]}
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    cues = []
    for s in S.SCENES:
        text = written(s["narration"])
        parts = chunks(text)
        words = words_of(model, meta[s["id"]]["wav"])
        t0 = tl[s["id"]]["start"] + LEAD
        t_end = tl[s["id"]]["start"] + tl[s["id"]]["seconds"]
        spans = time_cues(parts, words)
        ons = onsets(meta[s["id"]]["wav"])
        snapped = []
        for a, b in spans:
            near = [o for o in ons if a - 0.6 <= o <= a + 0.4]
            if near:
                a = min(near, key=lambda o: abs(o - a)) - 0.05
            snapped.append((a, b))
        spans = snapped
        for i, (c, (a, b)) in enumerate(zip(parts, spans)):
            nxt = spans[i + 1][0] if i + 1 < len(spans) else (t_end - t0)
            b = max(b + 0.4, a + 1.0)                          # linger a little,
            if nxt - b < 1.0:                                  # bridge a short gap to the next cue,
                b = nxt - 0.05
            b = min(b, nxt - 0.05)                             # and never run into it
            cues.append((t0 + a, t0 + b, wrap(c)))
        print(f"  {s['id']:10} {len(parts):2d} cues, {len(words):3d} words heard", flush=True)
    for (a0, b0, _), (a1, _, _) in zip(cues, cues[1:]):
        assert b0 <= a1 + 1e-6 and a0 < b0, (a0, b0, a1)
    srt = "\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n" for i, (a, b, t) in enumerate(cues, 1))
    (HERE / "captions.en.srt").write_text(srt)
    cps = [len(t.replace("\n", " ")) / (b - a) for a, b, t in cues]
    longest = max(max(len(x) for x in t.split("\n")) for _, _, t in cues)
    print(f"{len(cues)} cues; longest line {longest} characters; reading speed median {sorted(cps)[len(cps) // 2]:.1f}, "
          f"max {max(cps):.1f} characters a second")


if __name__ == "__main__":
    main()
