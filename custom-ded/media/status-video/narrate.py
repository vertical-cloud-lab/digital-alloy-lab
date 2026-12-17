"""Narration for the copper DED status video (issue 524): one passage a scene from scenes.py, spoken by Kokoro-82M
through kokoro-onnx (voice af_heart, a stock voice, not a clone of anyone), each passage leveled to the same RMS and
peak. The desktop LPBF's $35,000 video (desktop-lpbf/media/35k-options/narrate.py on PR 294's branch) is the model.

    /tmp/venv312/bin/python narrate.py tts      # $CUV_SCRATCH/narr/<id>_<hash>.wav (default /tmp/cuv), cached by text
    /tmp/venv312/bin/python narrate.py check    # out/narration_check.json: each passage transcribed back (whisper)

The check is a round trip: faster-whisper (base.en) transcribes each passage, and two scores come back. `ratio` is
the word match between what the voice was given and what whisper heard, after both are put in one form (numbers as
values, so "$73,500" and "seventy-three and a half thousand dollars" agree). `numbers` lists every number value in
the passage and whether whisper heard it; a number the voice says wrongly or swallows shows up there.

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
SCR = Path(os.environ.get("CUV_SCRATCH", "/tmp/cuv")) / "narr"
VOICE, SPEED, SR = "af_heart", 1.09, 24000
KOKORO = ("/tmp/kokoro/kokoro-v1.0.onnx", "/tmp/kokoro/voices-v1.0.bin")
PEAK, RMS_TARGET = 0.89, 0.075

# How names are said: whole tokens only, longest first. Checked by ear through whisper: "DED" alone is read as
# "dead", "NAB" as "and a", and "BYU's" as "by use", so the narration avoids or spells them.
SAY = {
    "CuDED-1": "C U D E D one", "DED's": "D E D's", "DED": "D E D", "LPBF's": "L P B F's", "LPBF": "L P B F",
    "EHS": "E H S", "PR": "P R", "ONR": "O N R", "CAD": "cad", "CAD's": "cad's",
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


def tts(only=None):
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


# ---- numbers as values, for the round trip ------------------------------------------------------------------------
UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine".split())}
UNITS["oh"] = 0
TEENS = {w: 10 + i for i, w in enumerate("ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen "
                                          "nineteen".split())}
TENS = {w: 10 * (i + 2) for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
NUMWORD = set(UNITS) | set(TEENS) | set(TENS) | {"hundred", "thousand", "half", "point", "a", "and"}


def _small(ws):
    """A run under 1,000 like 'a hundred fifty-three' or 'seventy': value, or None. 'a' counts as one only before
    'hundred' or 'thousand' ('a hundred'); elsewhere it is the article ('a nineteen-inch rack')."""
    v, cur = 0, 0
    for k, w in enumerate(ws):
        nxt = ws[k + 1] if k + 1 < len(ws) else None
        if w == "and":
            continue
        if w == "a":
            if nxt in ("hundred", "thousand"):
                cur = cur or 1
            continue
        elif w in UNITS:
            cur += UNITS[w]
        elif w in TEENS:
            cur += TEENS[w]
        elif w in TENS:
            cur += TENS[w]
        elif w == "hundred":
            cur = (cur or 1) * 100
        else:
            return None
    return v + cur


def _run_values(run):
    """Values in one run of number words."""
    vals = []
    while run and run[-1] in ("a", "and"):
        run.pop()
    if not run or run == ["half"]:
        if run == ["half"]:
            vals.append(0.5)
        return vals
    # decimals: "<int> point d d" or "point d d"
    if "point" in run:
        k = run.index("point")
        whole = _small(run[:k]) if run[:k] else 0
        digits = "".join(str(UNITS[w]) for w in run[k + 1:] if w in UNITS)
        if whole is not None and digits:
            vals.append(float(f"{whole}.{digits}"))
        return vals
    # "X and a half thousand" / "X and a half"
    scale = 1000 if run[-1] == "thousand" else 1
    core = run[:-1] if scale == 1000 else run
    half = 0.0
    if core[-3:] == ["and", "a", "half"]:
        half, core = 0.5, core[:-3]
    if "thousand" in core:
        k = core.index("thousand")
        hi, lo = _small(core[:k]), _small(core[k + 1:]) if core[k + 1:] else 0
        if hi is not None and lo is not None:
            vals.append(hi * 1000 + lo)
        return vals
    # "four sixty-nine", "ten eighty", "two oh eight": a units or teens word, then tens or 'oh'
    if len(core) >= 2 and (core[0] in UNITS or core[0] in TEENS) and (core[1] in TENS or core[1] == "oh") \
            and "hundred" not in core:
        head = UNITS.get(core[0], TEENS.get(core[0]))
        tail = _small([w for w in core[1:] if w != "oh"]) or 0
        vals.append(float(f"{head}{tail:02d}"))
        return vals
    v = _small([w for w in core if w != "and"])
    if v is not None:
        vals.append((v + half) * scale)
    return vals


def words_to_values(text: str) -> list[float]:
    """Every number in spoken English, as values: 'seventy-three and a half thousand' -> 73500, 'six point seven' ->
    6.7, 'two-oh-eight' -> 208, 'four sixty-nine' -> 469 (the way issue and model numbers are said)."""
    toks = re.findall(r"[a-z]+|\d[\d,]*(?:\.\d+)?|[.;:?!]|,(?!\d)", text.lower().replace("-", " "))
    vals, i = [], 0
    to_after = set()                                   # indexes in vals that follow the word "to"
    while i < len(toks):
        t = toks[i]
        if re.match(r"\d", t):
            vals.append(float(t.replace(",", "")))
            i += 1
            continue
        if t == "to" and vals:
            to_after.add(len(vals))
        if t not in NUMWORD or t in ("a", "and", "point") and not (i + 1 < len(toks) and toks[i + 1] in
                                                                   set(UNITS) | set(TEENS) | set(TENS) | {"hundred", "half"}):
            i += 1
            continue
        j = i
        while j < len(toks) and toks[j] in NUMWORD:
            j += 1
        run = toks[i:j]
        i = j
        # "sixty-eight thousand and twenty-one point three": two numbers; split at an "and" after "thousand"
        # unless "a half" follows ("seventy-three and a half thousand" stays whole)
        subruns, cur = [], []
        for k, w in enumerate(run):
            if w == "and" and cur and cur[-1] == "thousand" and run[k + 1:k + 3] != ["a", "half"]:
                subruns.append(cur)
                cur = []
            else:
                cur.append(w)
        subruns.append(cur)
        for sub in subruns:
            vals += _run_values(sub)
    for k in sorted(to_after):                         # "six to eight thousand" -> 6000, 8000
        if 0 < k < len(vals) and vals[k] >= 1000 and vals[k] % 1000 == 0 and vals[k - 1] < 100 \
                and vals[k - 1] * 1000 < vals[k]:
            vals[k - 1] *= 1000
    return vals


def heard_values(text: str) -> list[float]:
    t = re.sub(r"\bClass I\b", "Class 1", text)
    t = re.sub(r"(?<![\d.])\.(\d)", r"0.\1", t)          # Whisper sometimes writes "point four" as ".4"
    t = re.sub(r"(\d+)(?:,000)? and a half thousand", lambda m: str(int(m.group(1)) * 1000 + 500), t)
    t = re.sub(r"(\d+) and a half\b", lambda m: m.group(1) + ".5", t)
    t = re.sub(r"(?<=\d),(?=\d{3})", "", t)
    t = re.sub(r"(\d+(?:\.\d+)?)\s*(?:k\b|thousand)", lambda m: str(float(m.group(1)) * 1000), t)
    return words_to_values(t)


def canon(text: str) -> list[str]:
    """Words for the match score, with every number replaced by its value, spelled letters joined ("D E D" ->
    "ded") and letters split from digits ("CUDED1" -> "cuded 1")."""
    t = re.sub(r"\bClass I\b", "Class 1", text).lower().replace("-", " ").replace("$", " ")
    t = re.sub(r"\b(?:[a-z] )+[a-z]\b", lambda m: m.group(0).replace(" ", ""), t)
    t = re.sub(r"([a-z])(\d)", r"\1 \2", t)
    out = []
    for piece in re.split(r"([a-z]+|\d[\d,]*(?:\.\d+)?)", t):
        if re.fullmatch(r"[a-z]+|\d[\d,]*(?:\.\d+)?", piece or ""):
            out.append(piece)
    # collapse number runs into values
    res, run = [], []
    for w in out + ["."]:
        if w in NUMWORD or re.match(r"\d", w):
            run.append(w)
        else:
            if run:
                vals = heard_values(" ".join(run))
                res += [f"{v:g}" for v in vals] if vals else [x for x in run if x not in ("a", "and")]
                run = []
            if w != ".":
                res.append(w)
    return res


def check():
    """Transcribe each passage back with faster-whisper (base.en, int8): word-match ratio and number round trip."""
    import difflib
    from collections import Counter
    from math import gcd

    import soundfile as sf
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    meta = json.loads((OUT / "narration.json").read_text())["passages"]
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    rows = {}
    for s in S.SCENES:
        x, sr = sf.read(meta[s["id"]]["wav"], dtype="float32")
        x = resample_poly(x, 16000 // gcd(16000, sr), sr // gcd(16000, sr)).astype("float32")  # PyAV-free
        segs, _ = model.transcribe(x, language="en", beam_size=5)
        heard = " ".join(seg.text for seg in segs).strip()
        said = spoken(s["narration"])
        r = difflib.SequenceMatcher(None, canon(said), canon(heard)).ratio()
        want, got = Counter(words_to_values(said)), Counter(heard_values(heard))
        missing = sorted((want - got).elements())
        rows[s["id"]] = dict(ratio=round(r, 3), numbers=sorted(want.elements()), numbers_missing=missing,
                             heard=heard)
        print(f"  {s['id']:9} {r:.3f}  numbers {sum(want.values()) - len(missing)}/{sum(want.values())}"
              + (f"  MISSING {missing}" if missing else ""), flush=True)
    (OUT / "narration_check.json").write_text(json.dumps(rows, indent=1))
    n = sum(len(v["numbers"]) for v in rows.values())
    miss = sum(len(v["numbers_missing"]) for v in rows.values())
    print(f"mean ratio {np.mean([v['ratio'] for v in rows.values()]):.3f}; numbers heard {n - miss}/{n}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "tts"
    {"tts": tts, "check": check}[cmd]()
