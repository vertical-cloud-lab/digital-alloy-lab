"""Narration for the $35,000 video (issue 445): one passage a scene from scenes.py, spoken by Kokoro-82M through
kokoro-onnx (voice af_heart, a stock voice, not a clone of anyone), each passage leveled to the same RMS and peak.

    /tmp/venv312/bin/python narrate.py tts      # $V35_SCRATCH/narr/<id>.wav (default /tmp/35k), cached by text
    /tmp/venv312/bin/python narrate.py check    # out/narration_check.json: each passage transcribed back (whisper)

Model files (Apache-2.0): https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0, saved to
/tmp/kokoro/kokoro-v1.0.onnx and /tmp/kokoro/voices-v1.0.bin.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenes as S  # noqa: E402

OUT = HERE / "out"
SCR = Path(os.environ.get("V35_SCRATCH", "/tmp/35k")) / "narr"
VOICE, SPEED, SR = "af_heart", 1.0, 24000
KOKORO = ("/tmp/kokoro/kokoro-v1.0.onnx", "/tmp/kokoro/voices-v1.0.bin")
PEAK, RMS_TARGET = 0.89, 0.075

# How names are said: whole tokens only, longest first
SAY = {
    "BYU": "B Y U", "IPG": "I P G", "LPBF": "L P B F", "E8": "E eight", "T3": "T three", "H2D": "H two D",
    "C N C": "C N C", "2020": "twenty twenty", "recoater": "ree-coater",
}


def spoken(t: str) -> str:
    for k in sorted(SAY, key=len, reverse=True):
        t = re.sub(r"(?<![\w-])" + re.escape(k) + r"(?![\w-])", SAY[k], t)
    return re.sub(r"\s+", " ", t).strip()


def key(text: str) -> str:
    return hashlib.sha1(f"{VOICE}|{SPEED}|{spoken(text)}".encode()).hexdigest()[:12]


def level(x: np.ndarray) -> np.ndarray:
    x = x - float(np.mean(x))
    rms = float(np.sqrt(np.mean(x ** 2))) or 1.0
    g = min(RMS_TARGET / rms, PEAK / (float(np.max(np.abs(x))) or 1.0))
    return (x * g).astype(np.float32)


def tts():
    import soundfile as sf
    from kokoro_onnx import Kokoro
    SCR.mkdir(parents=True, exist_ok=True)
    k = None
    meta = {}
    for s in S.SCENES:
        path = SCR / f"{s['id']}_{key(s['narration'])}.wav"
        if not path.exists():
            k = k or Kokoro(*KOKORO)
            audio, sr = k.create(spoken(s["narration"]), voice=VOICE, speed=SPEED, lang="en-us")
            assert sr == SR, sr
            sf.write(path, level(np.asarray(audio, dtype=np.float32)), SR)
            print("  spoke", s["id"], flush=True)
        dur = sf.info(path).duration
        meta[s["id"]] = dict(wav=str(path), seconds=round(dur, 3), words=len(s["narration"].split()))
    OUT.mkdir(exist_ok=True)
    (OUT / "narration.json").write_text(json.dumps(dict(voice=VOICE, speed=SPEED, passages=meta), indent=1))
    tot = sum(m["seconds"] for m in meta.values())
    words = sum(m["words"] for m in meta.values())
    print(f"{len(meta)} passages, {tot / 60:.2f} min of speech, {words / (tot / 60):.0f} words a minute")


def check():
    """Transcribe each passage back with faster-whisper (base.en, int8) and score the word match."""
    import difflib
    from math import gcd

    import soundfile as sf

    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    meta = json.loads((OUT / "narration.json").read_text())["passages"]
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    rows = {}

    def words(t):
        return re.findall(r"[a-z0-9']+", t.lower())
    for s in S.SCENES:
        x, sr = sf.read(meta[s["id"]]["wav"], dtype="float32")
        x = resample_poly(x, 16000 // gcd(16000, sr), sr // gcd(16000, sr)).astype("float32")  # PyAV-free
        segs, _ = model.transcribe(x, language="en")
        heard = " ".join(x.text for x in segs)
        r = difflib.SequenceMatcher(None, words(spoken(s["narration"])), words(heard)).ratio()
        rows[s["id"]] = dict(ratio=round(r, 3), heard=heard.strip())
        print(f"  {s['id']:10} {r:.3f}", flush=True)
    (OUT / "narration_check.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    {"tts": tts, "check": check}[sys.argv[1] if len(sys.argv) > 1 else "tts"]()
