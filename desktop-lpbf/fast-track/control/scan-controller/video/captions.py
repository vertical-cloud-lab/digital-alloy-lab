"""Captions for the scan controller video (issue 551): one SRT cue per sentence or clause of the script, timed from
the narration itself. timing.py's Whisper word timestamps (out/words.json) are matched to the script's words
(difflib, after both are put in spoken form, so Whisper's "309" meets the voice's "three hundred nine"); a cue starts
at its first word's time, snapped to the start of speech after a pause where there is one nearby. Cues show the
written text ("FT-1", "ftctl", "1,070 nm"), not the voice's spellings. Adapted from desktop-lpbf/media/back-reflection (and 35k-options before it).

    /tmp/venv312/bin/python captions.py      # captions.en.srt, after compose.py (it reads out/timeline.json)

The run's YouTube token is upload-only, and captions.insert needs the channel's full token, so the file goes up from
a session that has it, or by hand in YouTube Studio (Subtitles, Upload file, With timing).
"""
from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenes as S  # noqa: E402
from look import LEAD  # noqa: E402
from narrate import spoken  # noqa: E402

OUT = HERE / "out"
MAXLINE, MAXCUE = 42, 84            # two lines of at most 42 characters


UNIT = (r"(?:watts?|W|millimeters?|mm|degrees?|percent|microns?|kelvin|K|nanometers?|nm|°|volts?|V|millivolts?|mV|"
        r"ohms?|Ω|ohm-centimeters|megahertz|MHz|kilohertz|kHz|hertz|Hz|microseconds?|µs|milliseconds?|ms|"
        r"nanoseconds?|ns|decibels?|dB|meters?|m|amps?|A|dollars|layers?|bits?|positions)")


def glued(p: str) -> set[int]:
    """Indices of spaces a cue or line must not break at: inside a range ("309 to 357") or between a number and its
    unit ("400 watts")."""
    keep = set()
    for m in re.finditer(r"\d[\d,.]*(\s+)(?:to|and|or)(\s+)\d", p):
        keep |= {m.start(1), m.start(2)}
    for m in re.finditer(r"\d[\d,.]*(\s+)" + UNIT + r"\b", p):
        keep.add(m.start(1))
    return keep


def split_once(p: str) -> list[str]:
    """Split a too-long clause in two, nearest its middle: at punctuation if there is any in its middle 60 %, else
    before a conjunction, else at a space; never inside a number range or between a number and its unit."""
    mid, lo, hi = len(p) / 2, 0.2 * len(p), 0.8 * len(p)
    keep = glued(p)
    punct = [m.end() for m in re.finditer(r"[,;:—]\s", p)]
    conj = [m.start() + 1 for m in re.finditer(
        r"\s(?:and|but|so|or|which|because|while|then|only|unless|until|when|with|from|into|onto)\s", p)
        if m.start() not in keep]
    spaces = [m.start() + 1 for m in re.finditer(r"\s", p) if m.start() not in keep]
    for cands in ([c for c in punct if lo <= c <= hi], [c for c in conj if lo <= c <= hi], spaces):
        if cands:
            c = min(cands, key=lambda c: abs(c - mid))
            return [p[:c].strip(), p[c:].strip()]
    return [p]


def wrap(cue: str) -> str | None:
    """Two balanced lines of at most MAXLINE characters, or None if the cue doesn't fit."""
    if len(cue) <= MAXLINE:
        return cue
    keep = glued(cue)
    ok = [m.start() for m in re.finditer(r" ", cue)
          if m.start() <= MAXLINE and len(cue) - m.start() - 1 <= MAXLINE and m.start() not in keep]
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


def onsets(wav: str, quiet_db: float = -40.0, min_gap: float = 0.15) -> list[float]:
    """Times (s into the passage) where speech starts after at least min_gap of silence, from 10 ms RMS frames."""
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
    return re.findall(r"[a-z0-9']+", spoken(t).lower().replace("-", " "))


def time_cues(cues: list[str], heard_words: list) -> list[tuple[float, float]]:
    """Each cue's [start, end] within its passage. Heard words are split into spoken tokens (each token gets an even
    share of its word's time span) and matched to the script's tokens."""
    script, first, last = [], [], []
    for c in cues:
        t = toks(c)
        first.append(len(script))
        script += t
        last.append(len(script) - 1)
    heard, times = [], []
    for w, a, b in heard_words:
        tk = toks(w) or ["_"]
        for k, x in enumerate(tk):
            heard.append(x)
            times.append((a + (b - a) * k / len(tk), a + (b - a) * (k + 1) / len(tk)))
    sm = difflib.SequenceMatcher(None, script, heard, autojunk=False)
    pairs = [(i + k, j + k) for i, j, n in sm.get_matching_blocks() for k in range(n)]
    pairs = [(-1, None)] + pairs + [(len(script), None)]

    def at(i: int, edge: int) -> float:
        for (i0, j0), (i1, j1) in zip(pairs, pairs[1:]):
            if i0 <= i <= i1:
                if i == i0 and j0 is not None:
                    return times[j0][edge]
                if i == i1 and j1 is not None:
                    return times[j1][edge]
                n, k = i1 - i0 - 1, i - i0 - 1
                lo = j0 + 1 if j0 is not None else 0
                hi = j1 - 1 if j1 is not None else len(times) - 1
                if hi >= lo:
                    t0, t1 = times[lo][0], times[hi][1]
                    return t0 + (t1 - t0) * (k + edge) / n
                t0 = times[j0][1] if j0 is not None else times[0][0]
                t1 = times[j1][0] if j1 is not None else times[-1][1]
                d = min((t1 - t0) / n, 0.4)
                return t1 - (n - k - edge) * d
        return times[-1][1]
    starts = [at(i, 0) for i in first]
    ends = [at(i, 1) for i in last]
    return [(a, max(b, a + 0.3)) for a, b in zip(starts, ends)]


def main():
    meta = json.loads((OUT / "narration.json").read_text())["passages"]
    words = json.loads((OUT / "words.json").read_text())
    tl = {s["id"]: s for s in json.loads((OUT / "timeline.json").read_text())["scenes"]}
    cues = []
    for s in S.SCENES:
        assert words[s["id"]]["wav"] == meta[s["id"]]["wav"], f"{s['id']}: words.json is stale, run timing.py"
        parts = chunks(re.sub(r"\s+", " ", s["narration"]).strip())
        t0 = tl[s["id"]]["start"] + LEAD
        t_end = tl[s["id"]]["start"] + tl[s["id"]]["seconds"]
        spans = time_cues(parts, words[s["id"]]["words"])
        ons = onsets(meta[s["id"]]["wav"])
        snapped = []
        for a, b in spans:
            near = [o for o in ons if a - 0.6 <= o <= a + 0.4]
            if near:
                a = min(near, key=lambda o: abs(o - a)) - 0.05
            snapped.append((max(a, 0.0), b))
        spans = snapped
        for i, (c, (a, b)) in enumerate(zip(parts, spans)):
            nxt = spans[i + 1][0] if i + 1 < len(spans) else (t_end - t0)
            b = max(b + 0.4, a + 1.0)
            if nxt - b < 1.0:
                b = nxt - 0.05
            b = min(b, nxt - 0.05)
            cues.append((t0 + a, t0 + b, wrap(c)))
        print(f"  {s['id']:10} {len(parts):2d} cues", flush=True)
    for (a0, b0, _), (a1, _, _) in zip(cues, cues[1:]):
        assert b0 <= a1 + 1e-6 and a0 < b0, (a0, b0, a1)
    srt = "\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n" for i, (a, b, t) in enumerate(cues, 1))
    (HERE / "captions.en.srt").write_text(srt)
    cps = [len(t.replace("\n", " ")) / (b - a) for a, b, t in cues]
    longest = max(max(len(x) for x in t.split("\n")) for _, _, t in cues)
    print(f"{len(cues)} cues; longest line {longest} characters; reading speed median "
          f"{sorted(cps)[len(cps) // 2]:.1f}, max {max(cps):.1f} characters a second")


if __name__ == "__main__":
    main()
