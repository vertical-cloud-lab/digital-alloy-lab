"""Narration audio, timeline and subtitles for the video, from ``narration.json``.

Each line is spoken with Kokoro-82M (``kokoro-onnx``, local, CPU), using the line's ``say`` text
(TTS-friendly spellings) or else its ``sub`` text. Lines are joined with short silences
(``gap_line``, plus any ``pause_after``) and scenes with ``gap_scene``. Writes:

- ``build/narration.wav``: the whole narration, 24 kHz mono
- ``timeline.json``: every scene's and line's start and end (s), which the renderer uses as cues
- ``subtitles.srt``: the ``sub`` text, split into cues of at most two lines of 42 characters

Run from the repo root:

    python -m benchmarks.partial_kgfn.video.tts --model /tmp/tts/kokoro-v1.0.onnx --voices /tmp/tts/voices-v1.0.bin
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
SR = 24000
LEAD = 0.5       # silence at the start of each scene, before its first line (s)
MAX_CHARS = 42   # per subtitle line


def synth(kokoro, text: str, voice: str, speed: float, cache: Path) -> np.ndarray:
    key = hashlib.sha256(f"{voice}|{speed}|{text}".encode()).hexdigest()[:16]
    f = cache / f"{key}.wav"
    if f.exists():
        return sf.read(f)[0].astype(np.float32)
    s, sr = kokoro.create(text, voice=voice, speed=speed, lang="en-us")
    assert sr == SR
    s = np.asarray(s, dtype=np.float32)
    # trim leading and trailing near-silence so the gaps are what the timeline says
    nz = np.flatnonzero(np.abs(s) > 0.01)
    if len(nz):
        s = s[max(nz[0] - int(0.03 * SR), 0): nz[-1] + int(0.08 * SR)]
    sf.write(f, s, SR)
    return s


# Where a subtitle may break. A break after punctuation is good. A break after a short function
# word, between a number and what it counts, inside a list of numbers or inside one of the
# script's terms is bad: it leaves "1.6 / times" or "MC pending / points" on two lines.
FUNCTION_WORDS = {"a", "an", "the", "of", "to", "in", "on", "by", "with", "for", "from", "at", "as", "its",
                  "their", "and", "or", "than", "into", "is", "are", "per", "how", "each", "every"}
TERMS = ["MC pending points", "fantasy models", "single tracks", "median model", "aligned draws",
         "function network", "function networks", "knowledge gradient", "Gaussian process", "geometric mean",
         "process window", "yield strength", "tensile bars", "density cubes", "test problem", "pull requests",
         "SAAS prior", "SAAS draws", "laser powder bed fusion", "best point", "best points",
         "partial evaluations", "random start", "starting powders", "screened compositions",
         "new composition", "phase calculation", "full pass", "whole pass", "whole passes", "complete passes",
         "full budget", "log regret", "95 percent", "60 percent", "99 percent", "four-node test problem",
         "four-node problem", "best possible", "best guess", "standard fit", "half the compute"]
NUMBER = re.compile(r"^\(?\$?\d[\d,.]*[:;,.)]?$|^(one|two|three|four|five|six|seven|eight|nine|ten|twelve)[,.]?$",
                    re.I)


def break_kind(words: list[str], i: int) -> str:
    """'good', 'ok' or 'bad', for a break between words[i - 1] and words[i]."""
    prev, nxt = words[i - 1], words[i]
    if NUMBER.match(prev) and NUMBER.match(nxt):
        return "bad"  # inside a list of numbers ("2, / 4 and 8")
    if re.search(r"[.!?:;,]$", prev):
        return "good"
    if prev.lower() in FUNCTION_WORDS or NUMBER.match(prev):
        return "bad"
    for term in TERMS:
        tw = term.split()
        for k in range(1, len(tw)):  # the break would fall after the term's k-th word
            if i - k >= 0 and i - k + len(tw) <= len(words) and \
                    [w.strip(".,;:!?").lower() for w in words[i - k:i - k + len(tw)]] == [x.lower() for x in tw]:
                return "bad"
    return "ok"


def wrap(text: str) -> tuple[str, str]:
    """Wrap a cue into at most two lines of MAX_CHARS: balanced, preferring a break after
    punctuation and avoiding the bad breaks above. Returns the text and its break's kind."""
    if len(text) <= MAX_CHARS:
        return text, "none"
    words = text.split()
    best, best_cost = None, 1e9
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        if max(len(a), len(b)) > MAX_CHARS:
            continue
        kind = break_kind(words, i)
        cost = max(len(a), len(b)) + {"good": -12, "ok": 0, "bad": 12}[kind]
        if cost < best_cost:
            best, best_cost = (f"{a}\n{b}", kind), cost
    return best or (None, "none")  # None: the words don't fit two lines


def wrap2(text: str) -> str:
    out = wrap(text)[0]
    assert out is not None, text
    return out


def chunks(text: str) -> list[str]:
    """Split a line's subtitle text into cues that fit two lines of MAX_CHARS: the fewest cues,
    then breaks after punctuation (and no bad breaks, between cues or inside one), then cues of
    even length (no one-word cue left on its own)."""
    limit = 2 * MAX_CHARS - 4
    if len(text) <= limit:
        return [text]
    words = text.split()
    n = len(words)
    best = [(0.0, -1)] + [(float("inf"), -1)] * n  # best[j]: cost of words[:j], and where its last cue starts
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            cue = " ".join(words[i:j])
            if len(cue) > limit:
                break
            wrapped, kind = wrap(cue)
            if wrapped is None:
                continue
            brk = 0.0 if j == n else {"good": 0.0, "ok": 0.6, "bad": 1.2}[break_kind(words, j)]
            brk += 0.8 if kind == "bad" else 0.0  # and a cue whose two lines break badly
            cost = best[i][0] + 1.0 + brk + ((limit - len(cue)) / limit) ** 2
            if cost < best[j][0]:
                best[j] = (cost, i)
    out, j = [], n
    while j > 0:
        i = best[j][1]
        out.append(" ".join(words[i:j]))
        j = i
    return out[::-1]


def fmt_srt(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="/tmp/tts/kokoro-v1.0.onnx")
    ap.add_argument("--voices", default="/tmp/tts/voices-v1.0.bin")
    ap.add_argument("--script", default=str(HERE / "narration.json"))
    a = ap.parse_args()
    from kokoro_onnx import Kokoro

    spec = json.loads(Path(a.script).read_text())
    kokoro = Kokoro(a.model, a.voices)
    cache = BUILD / "tts_cache"
    cache.mkdir(parents=True, exist_ok=True)
    audio, t = [], 0.0
    timeline = {"voice": spec["voice"], "speed": spec["speed"], "scenes": []}

    def silence(sec: float):
        nonlocal t
        audio.append(np.zeros(int(round(sec * SR)), dtype=np.float32))
        t += round(sec * SR) / SR

    for si, sc in enumerate(spec["scenes"]):
        start = t
        silence(LEAD + sc.get("pre", 0.0))
        lines = []
        for li, ln in enumerate(sc["lines"]):
            s = synth(kokoro, ln.get("say", ln["sub"]), spec["voice"], spec["speed"], cache).copy()
            fi, fo = int(0.005 * SR), int(0.02 * SR)  # short fades, so no line starts or ends on a click
            s[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
            s[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
            l0 = t
            audio.append(s)
            t += len(s) / SR
            lines.append({"id": ln["id"], "start": round(l0, 3), "end": round(t, 3), "sub": ln["sub"],
                          "say": ln.get("say", ln["sub"])})
            gap = spec["gap_line"] if li < len(sc["lines"]) - 1 else 0.0
            silence(gap + ln.get("pause_after", 0.0))
        silence(sc.get("post", 0.0) + spec["gap_scene"])
        timeline["scenes"].append({"id": sc["id"], "chapter": sc["chapter"], "start": round(start, 3),
                                   "end": round(t, 3), "lines": lines})
        print(f"{sc['id']}: {start:6.2f}-{t:6.2f} s ({t - start:5.2f} s, {len(lines)} lines)", flush=True)
    wav = np.concatenate(audio)
    BUILD.mkdir(exist_ok=True)
    sf.write(BUILD / "narration.wav", wav, SR)
    timeline["duration"] = round(len(wav) / SR, 3)
    (HERE / "timeline.json").write_text(json.dumps(timeline, indent=1))
    # subtitles: each line's text over its spoken time, split into cues by characters
    cues = []
    for sc in timeline["scenes"]:
        for ln in sc["lines"]:
            parts = chunks(ln["sub"])
            n = sum(len(p) for p in parts)
            t0 = ln["start"]
            for p in parts:
                t1 = t0 + (ln["end"] - ln["start"]) * len(p) / n
                cues.append((t0, t1, wrap2(p)))
                t0 = t1
    srt = [f"{i}\n{fmt_srt(a0)} --> {fmt_srt(a1)}\n{txt}\n" for i, (a0, a1, txt) in enumerate(cues, 1)]
    (HERE / "subtitles.srt").write_text("\n".join(srt))
    print(f"total {timeline['duration']:.1f} s; {len(cues)} subtitle cues")


if __name__ == "__main__":
    main()
