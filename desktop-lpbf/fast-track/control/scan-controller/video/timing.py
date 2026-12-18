"""Word timings for the scan controller video (issue 551): faster-whisper (base.en, int8) hears each Kokoro passage
back with word timestamps. captions.py times its cues from them. Adapted from desktop-lpbf/media/back-reflection.

    /tmp/venv312/bin/python timing.py        # out/words.json: {scene id: {wav, words: [[word, start s, end s], ...]}}

Times are from the start of the passage's own audio (compose.py adds the lead-in before it).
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

OUT = HERE / "out"


def main():
    import soundfile as sf
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    meta = json.loads((OUT / "narration.json").read_text())["passages"]
    old = json.loads((OUT / "words.json").read_text()) if (OUT / "words.json").exists() else {}
    model = None
    rows = {}
    for s in S.SCENES:
        m = meta[s["id"]]
        if s["id"] in old and old[s["id"]].get("wav") == m["wav"]:
            rows[s["id"]] = old[s["id"]]
            continue
        model = model or WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=2)
        x, sr = sf.read(m["wav"], dtype="float32")
        x = resample_poly(x, 16000 // gcd(16000, sr), sr // gcd(16000, sr)).astype("float32")
        segs, _ = model.transcribe(x, language="en", word_timestamps=True)
        words = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for seg in segs for w in seg.words]
        rows[s["id"]] = dict(wav=m["wav"], words=words)
        print(f"  {s['id']:10} {len(words)} words", flush=True)
    (OUT / "words.json").write_text(json.dumps(rows, indent=0))


def t_word(sid: str, pattern: str, k: int = 0, default: float | None = None) -> float:
    """Start time (s, from the passage's start) of the k-th heard word matching the regex pattern."""
    rows = json.loads((OUT / "words.json").read_text())[sid]["words"]
    hits = [st for w, st, en in rows if re.fullmatch(pattern, re.sub(r"[^\w'-]", "", w.lower()))]
    if len(hits) > k:
        return hits[k]
    if default is not None:
        return default
    raise KeyError(f"{sid}: no word {pattern!r} (#{k}) in {[w for w, *_ in rows]}")


if __name__ == "__main__":
    main()
