"""Narration for the scan controller video (issue 551): one passage a scene from scenes.py, spoken by Kokoro-82M
through kokoro-onnx (voice af_heart, a stock voice, as in the lab's other narrated videos), each passage leveled to
the same RMS and peak. Adapted from desktop-lpbf/media/back-reflection/narrate.py. Numbers are written as digits in
scenes.py and spoken as words here (US style: "170" is "one hundred seventy", "3.5" is "three point five"); part
names are spelled out for the voice ("SP3485" is "S P thirty-four eighty-five").

    /tmp/venv312/bin/python narrate.py tts      # $SCV_SCRATCH/narr/<id>_<hash>.wav (default /tmp/scv), cached by text
    /tmp/venv312/bin/python narrate.py check    # out/narration_check.json: each passage transcribed back (whisper)
    /tmp/venv312/bin/python narrate.py say "text"   # print the spoken form of a text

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
SCR = Path(os.environ.get("SCV_SCRATCH", "/tmp/scv")) / "narr"
VOICE, SPEED, SR = "af_heart", 1.05, 24000
KOKORO = ("/tmp/kokoro/kokoro-v1.0.onnx", "/tmp/kokoro/voices-v1.0.bin")
PEAK, RMS_TARGET = 0.89, 0.075

# How names are said: whole tokens only, longest first (applied before the numbers)
SAY = {
    "FT-1's": "F T one's", "FT-1": "F T one", "XY2-100": "X Y two one hundred", "RS-422": "R S four twenty-two",
    "DB-25": "D B twenty-five", "SP3485": "S P thirty-four eighty-five", "RTC4": "R T C four",
    "hurrySCAN 25": "hurry scan twenty-five", "hurrySCAN": "hurry scan", "SCANLAB's": "scan lab's",
    "SCANLAB": "scan lab", "Pico 2": "Pico two", "Pi 5": "Pi five", "USB": "U S B", "DAC": "dack",
    "op-amp": "op amp", "MOSFET": "moss fet", "LEDs": "L E Ds", "LED": "L E D", "LED's": "L E D's", "PIO": "P I O",
    "DMA": "D M A", "AND gate": "and-gate", "JLC's": "J L C's", "JLC": "J L C", "KiCad": "key cad",
    "ngspice": "N G spice", "2D": "two D", "3D": "three D", "DIN-rail": "din rail", "IPG's": "I P G's",
    "BYU's": "B Y U's", "load-dump-style": "load dump style", "ohm-centimeters": "ohm centimeters",
    "power-up": "power up", "issue 549": "issue five forty-nine", "issue 551": "issue five fifty-one",
    "16-bit": "sixteen bit", "3.3 volt": "three point three volt", "3.3 volts": "three point three volts",
    "0 to 10 volt": "zero to ten volt", "Schottky": "shot-key", "XY": "X Y",
    "P1": "P one", "P2": "P two", "P3": "P three", "P3?": "P three?", "1590D": "fifteen ninety D",
    "AND gates": "and-gates", "final AND": "final and", "RESET": "reset", "PLA": "P L A", "UPS": "U P S",
    "CAD": "cad", "issue 550": "issue five fifty",
}
ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
        "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def int_words(n: int) -> str:
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")
    if n < 1000:
        return ONES[n // 100] + " hundred" + (" " + int_words(n % 100) if n % 100 else "")
    if n < 1_000_000:
        return int_words(n // 1000) + " thousand" + (" " + int_words(n % 1000) if n % 1000 else "")
    raise ValueError(n)


def num_words(tok: str) -> str:
    tok = tok.replace(",", "")
    if "." in tok:
        a, b = tok.split(".")
        return int_words(int(a or 0)) + " point " + " ".join(ONES[int(c)] for c in b)
    return int_words(int(tok))


def money(m) -> str:
    """"$40.70" is "forty dollars and seventy cents", "$389" is "three hundred eighty-nine dollars"."""
    d, c = int(m.group(1).replace(",", "")), m.group(2)
    s = int_words(d) + (" dollar" if d == 1 else " dollars")
    return s + (f" and {int_words(int(c))} cents" if c and int(c) else "")


def spoken(t: str) -> str:
    for k in sorted(SAY, key=len, reverse=True):
        t = re.sub(r"(?<![\w-])" + re.escape(k) + r"(?![\w-])", SAY[k], t)
    t = t.replace("°", " degrees").replace("µs", " microseconds").replace("%", " percent")
    t = re.sub(r"\$(\d[\d,]*)(?:\.(\d{2}))?", money, t)
    t = re.sub(r"(?<![\w.])\d{1,3}(?:,\d{3})+(?:\.\d+)?|(?<![\w.])\d+(?:\.\d+)?", lambda m: num_words(m.group(0)), t)
    return re.sub(r"\s+", " ", t).strip()


def key(text: str) -> str:
    return hashlib.sha1(f"{VOICE}|{SPEED}|{spoken(text)}".encode()).hexdigest()[:12]


def level(x: np.ndarray) -> np.ndarray:
    x = x - float(np.mean(x))
    rms = float(np.sqrt(np.mean(x ** 2))) or 1.0
    g = min(RMS_TARGET / rms, PEAK / (float(np.max(np.abs(x))) or 1.0))
    return (x * g).astype(np.float32)


def wav_path(s) -> Path:
    return SCR / f"{s['id']}_{key(s['narration'])}.wav"


def tts():
    import soundfile as sf
    from kokoro_onnx import Kokoro
    SCR.mkdir(parents=True, exist_ok=True)
    k = None
    meta = {}
    for s in S.SCENES:
        path = wav_path(s)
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
    model = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=2)
    rows = {}

    def words(t):
        return re.findall(r"[a-z0-9']+", t.lower())
    for s in S.SCENES:
        x, sr = sf.read(meta[s["id"]]["wav"], dtype="float32")
        x = resample_poly(x, 16000 // gcd(16000, sr), sr // gcd(16000, sr)).astype("float32")
        segs, _ = model.transcribe(x, language="en")
        heard = " ".join(x.text for x in segs)
        r = difflib.SequenceMatcher(None, words(spoken(s["narration"])), words(heard)).ratio()
        rows[s["id"]] = dict(ratio=round(r, 3), heard=heard.strip())
        print(f"  {s['id']:10} {r:.3f}", flush=True)
    (OUT / "narration_check.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "tts"
    if cmd == "say":
        print(spoken(" ".join(sys.argv[2:])))
    else:
        {"tts": tts, "check": check}[cmd]()
