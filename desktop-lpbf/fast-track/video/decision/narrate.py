"""Narration for the decision video: one passage per slide (or per animation step), spoken by Kokoro-82M through
kokoro-onnx (voice af_heart, the open local voice DAL's progression videos use, not a clone of anyone; speed 1.04),
each passage leveled, the mixed track normalized to -16 LUFS, and heard back with faster-whisper.

    /tmp/venv/bin/python narrate.py tts       # /tmp/dv/narr/<hash>.wav for every passage of story.py (cached by text)
    /tmp/venv/bin/python narrate.py check     # out/narration_check.json: every passage transcribed back, word-match ratio

A passage is cached under a hash of its spoken text, voice and speed, so changing one number re-synthesizes one passage.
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
OUT = HERE / "out"
SCR = Path(os.environ.get("DV_SCRATCH", "/tmp/dv")) / "narr"
VOICE, SPEED, SR = "af_heart", 1.04, 24000
KOKORO = ("/tmp/kokoro/kokoro-v1.0.onnx", "/tmp/kokoro/voices-v1.0.bin")
PEAK = 0.89                       # each passage's peak after leveling
RMS_TARGET = 0.075                # ... and its RMS, whichever is reached first

# How names and symbols are said. Longest keys first; whole tokens only.
SAY = {
    "recoater": "re-coater", "FT-1T3": "F T one T three", "FT-1V": "F T one V", "FT-0": "F T zero", "FT-1": "F T one",
    "S1": "S one", "S2": "S two", "T3": "T three",
    "PR 266": "P R two sixty-six", "PR 294": "P R two ninety-four", "PR 364": "P R three sixty-four",
    "LSO": "L S O", "EHS": "E H S", "CB 154": "C B one fifty-four", "BYU": "B Y U", "IPG": "I P G",
    "YLR-400-SM-EOS": "Y L R four hundred", "YLR-300-AC": "Y L R three hundred A C",
    "YLR-500-AC": "Y L R five hundred A C", "YLR-200-SM-EOS": "Y L R two hundred",
    "PRC": "P R C", "CNC": "C N C", "JLCCNC": "J L C C N C", "OSH Cut": "Osh Cut", "SendCutSend": "Send Cut Send",
    "eBay": "e-Bay", "RTC4": "R T C four", "hurrySCAN": "hurry scan", "AlSi10Mg": "A L S I ten M G",
    "316L": "three sixteen L", "O2": "oxygen", "ppm": "parts per million", "CFD": "C F D", "DEM": "D E M",
    "FEA": "F E A", "PO": "purchase order", "POs": "purchase orders", "PCard": "P card", "HEPA": "hepa",
    "M²": "M squared", "EDM": "E D M", "MX120": "M X one twenty", "Mastrex": "Mastrex", "Xometry": "Zometry",
    "NEMA 5-20": "nema five twenty", "mm/s": "millimeters per second", "m/s": "meters per second",
    "L/min": "liters per minute", "cm³/h": "cubic centimeters per hour", "W": "watts", "kW": "kilowatts",
    "V": "volts", "A": "amps", "Hz": "hertz", "µm": "microns", "mm": "millimeters", "h": "hours",
    "wk": "weeks", "vs": "versus", "Ø40": "forty millimeter", "Ø25": "twenty-five millimeter",
    "DAL": "D A L", "QA": "Q A", "UL": "U L", "IFC": "I F C", "DHA": "D H A", "NFPA": "N F P A",
    "SM": "single mode", "OEM": "O E M", "2-pole": "two-pole", "1PA-3,5": "one P A three and five",
    # v3 (PR 414): the tools the simulation chapter names
    "CalculiX": "Calculix", "OpenFOAM": "Open Foam", "OpenFOAM's": "Open Foam's", "LAMMPS": "lamps",
    "SST": "S S T", "k-omega": "K omega", "Eagar–Tsai": "Eager Tsai", "3D": "three-D", "CAD": "cad",
}
UNIT_AFTER_NUMBER = {"W", "V", "A", "h", "mm", "µm", "Hz", "kW", "wk"}


def spoken(t: str) -> str:
    """The text as Kokoro should say it: names spelled out, units after numbers as words, symbols as words."""
    t = t.replace("–", " to ").replace("—", ", ").replace("≥", "at least ").replace("≤", "at most ")
    t = t.replace("≈", "about ").replace("×", " by ").replace("°C", " degrees Celsius").replace("%", " percent")
    t = t.replace("<", "under ").replace(">", "over ").replace("+", " plus ").replace("&", " and ")
    NUM = r"(\d{1,3}(?:,\d{3})+|\d+)((?:\.\d+)?)"           # 61,000 or 2,285.82; a trailing comma is punctuation
    t = re.sub(r"\$" + NUM + r"\s*k\b", lambda m: f"{m.group(1)}{m.group(2)} thousand dollars", t)
    t = re.sub(r"\$" + NUM, lambda m: f"{m.group(1)}{m.group(2)} dollars", t)
    t = re.sub(r"(\d)\s*/\s*(\d)", r"\1 slash \2", t) if False else t
    for k in sorted(SAY, key=len, reverse=True):
        if k in UNIT_AFTER_NUMBER:                       # a unit: only right after a number
            t = re.sub(r"(?<=\d)\s?" + re.escape(k) + r"(?![\w-])", " " + SAY[k], t)
        else:
            t = re.sub(r"(?<![\w-])" + re.escape(k) + r"(?![\w-])", SAY[k], t)
    t = re.sub(r"(\d+)-(\d+)", r"\1 to \2", t)           # 100-1000 -> 100 to 1000
    # "configuration A": a lone capital A in a sentence is read as the article; "eh" is phonemized as the letter's name
    t = re.sub(r"(?<=onfiguration )A(?![\w'-])|(?<=onfigurations )A(?![\w'-])", "eh", t)
    # v3: the letter A as a configuration's name elsewhere ("A is the plan as written", "A's range", "A, FT-1 ...")
    t = re.sub(r"(?<![\w'-])A(?='s\b|,|\s(?:is|waits|works|has|with|in)\b)", "eh", t)
    return re.sub(r"\s+", " ", t).strip()


def key(text: str) -> str:
    return hashlib.sha1(f"{VOICE}|{SPEED}|{spoken(text)}".encode()).hexdigest()[:16]


def wav_path(text: str) -> Path:
    return SCR / f"{key(text)}.wav"


def level(y: np.ndarray) -> np.ndarray:
    y = y.astype(np.float32)
    y = y - float(y.mean())
    rms = float(np.sqrt((y ** 2).mean())) or 1e-9
    g = min(RMS_TARGET / rms, PEAK / (float(np.abs(y).max()) or 1e-9))
    return y * g


def trim(y: np.ndarray, thr=0.004, pad=0.06) -> np.ndarray:
    """Cut the silence Kokoro leaves at both ends (keeping a short pad)."""
    idx = np.flatnonzero(np.abs(y) > thr)
    if idx.size == 0:
        return y
    a = max(0, idx[0] - int(pad * SR))
    b = min(len(y), idx[-1] + int(pad * SR))
    return y[a:b]


_K = []


def synth(text: str) -> tuple[np.ndarray, float]:
    """(samples, seconds) for a passage, from the cache or from Kokoro."""
    import soundfile as sf
    p = wav_path(text)
    if p.exists():
        y, sr = sf.read(p, dtype="float32")
        return y, len(y) / sr
    if not _K:
        from kokoro_onnx import Kokoro
        _K.append(Kokoro(*KOKORO))
    y, sr = _K[0].create(spoken(text), voice=VOICE, speed=SPEED, lang="en-us")
    assert sr == SR, sr
    y = level(trim(np.asarray(y, dtype=np.float32)))
    SCR.mkdir(parents=True, exist_ok=True)
    sf.write(p, y, SR, subtype="PCM_16")
    return y, len(y) / SR


def duration(text: str) -> float | None:
    import soundfile as sf
    p = wav_path(text)
    if not p.exists():
        return None
    info = sf.info(p)
    return info.frames / info.samplerate


def all_passages():
    import story
    out = []
    for s in story.slides():
        for i, p in enumerate(story.passages(s)):
            out.append((s["id"], i, p["text"]))
    return out


def cmd_tts():
    import time
    t0 = time.time()
    total = 0.0
    ps = all_passages()
    for n, (sid, i, text) in enumerate(ps):
        fresh = not wav_path(text).exists()
        _, sec = synth(text)
        total += sec
        if fresh:
            print(f"[{n + 1}/{len(ps)}] {sid}#{i}: {sec:.1f} s", flush=True)
    words = sum(len(t.split()) for _, _, t in ps)
    print(f"{len(ps)} passages, {words} words, {total:.1f} s of speech ({total / 60:.2f} min), "
          f"{time.time() - t0:.0f} s to make")


def cmd_check():
    """Hear every passage back (faster-whisper base.en, int8, CPU) and compare words with difflib."""
    import difflib
    from faster_whisper import WhisperModel
    model = WhisperModel("base.en", device="cpu", compute_type="int8")

    def norm(s):
        return re.sub(r"[^a-z0-9 ]+", " ", s.lower()).split()

    import soundfile as sf
    from scipy.signal import resample_poly

    def audio16k(path):           # decoded here: this faster-whisper's own decoder doesn't match the installed PyAV
        y, sr = sf.read(str(path), dtype="float32")
        if y.ndim > 1:
            y = y.mean(axis=1)
        return resample_poly(y, 16000, sr).astype(np.float32) if sr != 16000 else y

    rows = []
    for sid, i, text in all_passages():
        segs, _ = model.transcribe(audio16k(wav_path(text)), beam_size=1)
        heard = " ".join(s.text.strip() for s in segs)
        a, b = norm(spoken(text)), norm(heard)
        ratio = difflib.SequenceMatcher(a=a, b=b).ratio()
        miss = [" ".join(a[i1:i2]) + " -> " + " ".join(b[j1:j2])
                for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b).get_opcodes() if tag != "equal"]
        rows.append({"slide": sid, "passage": i, "ratio": round(ratio, 3), "said": spoken(text), "heard": heard,
                     "differences": miss})
        print(f"{sid}#{i}: {ratio:.3f}" + ("" if ratio > 0.9 else "   <-- " + "; ".join(miss[:6])), flush=True)
    OUT.mkdir(exist_ok=True)
    (OUT / "narration_check.json").write_text(json.dumps(rows, indent=1))
    rs = [r["ratio"] for r in rows]
    print(f"{len(rows)} passages: lowest {min(rs):.3f}, median {sorted(rs)[len(rs) // 2]:.3f}")


if __name__ == "__main__":
    {"tts": cmd_tts, "check": cmd_check}[sys.argv[1]]()
