#!/usr/bin/env python3
"""The every-step video's shared renderer (issue 476). The storyboard format is in SPEC.md.

    python es.py check N            schema, paths, tags, US spelling, estimated length
    python es.py preview N [--n 8 | --beats 3.0001,3.0002]   PNG frames to /tmp/es/preview/chN/
    python es.py tts N              narration, one WAV per sentence, cached under /tmp/es/tts/ (heavy)
    python es.py render N           /tmp/es/out/chN.mp4, chN.srt, chN.json (heavy)
    python es.py stitch [N ...]     the chapters joined: /tmp/es/out/every-step.mp4, .srt, chapters.txt

Chapter 0 is the opening (every-step/ch0/). N may be several numbers. --root points at another checkout.
Narration: Kokoro-82M through kokoro-onnx, voice af_heart (the open local voice of the lab's other narrated
videos), one passage per sentence so the captions carry each sentence's own time; each chapter's track at -16 LUFS.
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REL = Path("desktop-lpbf/fast-track/video/every-step")
SCR = Path(os.environ.get("ES_SCRATCH", "/tmp/es"))
W, H, FPS = 1920, 1080, 30
SR = 24000                                  # Kokoro's rate; 800 samples a frame
SPF = SR // FPS
VOICE, SPEED = "af_heart", 1.04
KOKORO = ("/tmp/kokoro/kokoro-v1.0.onnx", "/tmp/kokoro/voices-v1.0.bin")
LEAD, TAIL, GAP_S = 0.35, 0.5, 0.22          # silence before, after, and between sentences (s)
MIN_BEAT = 3.0
WPS = 2.55                                   # words a second, for the length estimate before TTS

# colors (dark theme)
BG, PANEL, FG, DIM, ACCENT = "#0d1117", "#161b22", "#e6edf3", "#8b949e", "#338ced"
TAGC = {"source": "#3fb950", "model": "#58a6ff", "estimate": "#d29922", "gap": "#f85149"}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# geometry
AREA = (40, 120, 1340, 1000)                 # picture area with the panel
AREA_FULL = (40, 120, 1880, 1000)
PANEL_BOX = (1370, 120, 1880, 1000)
GAP_H = 70

# v2 (2026-12-18): the open PRs a beat may rest on, pinned to the head each was read at. A beat lists them in
# "prs": [562, ...]; the header shows "rests on open PR 562" and STORYBOARD.md and the README list them per chapter.
BASE = "169c14bc54b16bf8a68ba0354a8177acb565578c"   # claude/desktop-lpbf-fast-track when v2 was made
OPEN_PRS = {
    562: "85ab45593b01e49cfca1073aeed597a49a20014c",   # build modules: three on one screw drive (issue 544)
    556: "efac29e0a56b640f63913bda971e4225a9bccd3d",   # Pico 2 XY2-100 controller and firmware (issue 549)
    563: "de42c3331aec4f1245d5fd4a81f11abbb9602533",   # returns and incoming tests (issue 559)
    561: "7df1093a9fc6f3fedfa64e22e8e22985e07fcee2",   # assumptions audit (issue 560)
    500: "7fdcf9881a8c4482a58f9a540adb1f2ee3598c1a",   # installation, power and safety engineering (issue 494)
    504: "cf54bf05765d5670db9948930b188a79326305cd",   # shop programs (issue 486)
    505: "59cf1d818c46e60a6d2bc84b7661aea6e2da07f5",   # written procedures (issue 491)
    506: "2837a3a2a2e2a0886018b9b0d57ee0cea6ab1b58",   # wiring and gas details (issue 488)
    508: "c7437d4a536a64043f2d695d98b40e60d0c97c1a",   # commissioning pass marks (issue 489)
    510: "bda5bdc4b10640a3dc3d488ec1bd880942f4d211",   # ftctl features (issue 490)
    511: "cc3a03406c68f8654306ef9f269b7173b412da30",   # the Ø40 hopper's capacity (issue 492)
    517: "43957418d81cbd2e12f5c650e372b933dd3da540",   # gas monitoring, HEPA, build powder, ordering (issue 495)
    498: "fe653ccdd6fdb9359b59fafdd3d146b412fee3df",   # fastener schedule and torques (issue 485)
    545: "9b9109f4c76e5c0718feaa613eeb10fad3b7920c",   # break plan with Jacob (issue 455)
    539: "b5143e9eae0562de5967acca1f2c2a03358afff9",   # spreading in 3D at real particle size (issue 502)
}


# v2.1 (2026-12-22): PR 294's branch after the Dec 18 purchases and the Dec 19 rubber-duck review
# (shop/rubber-duck-dec18.md, budget-35k/bought.csv, shop/out/jan4.csv, cooling/layouts.py, shop/duck/). v2's builders
# still read this checkout (at BASE plus v2's commits); a v2.1 beat that uses the newer design reads it with
# base_file(rel), pinned here, and is marked "v21": "changed" or "new" (a blue badge in its header).
BASE21 = "ef2f43399d483d3cd64bb3f3659ee6dcf85f4593"   # claude/desktop-lpbf-fast-track when v2.1 was made


def at_commit(sha: str, rel: str) -> Path:
    """A file as it is at commit `sha`, as a local path (git show into the scratch folder, fetching if needed)."""
    out = SCR / "prsrc" / sha[:12] / rel
    if not out.exists():
        root = HERE.parents[3]
        r = subprocess.run(["git", "-C", str(root), "show", f"{sha}:{rel}"], capture_output=True)
        if r.returncode != 0:
            subprocess.run(["git", "-C", str(root), "fetch", "-q", "origin", sha], capture_output=True)
            r = subprocess.run(["git", "-C", str(root), "show", f"{sha}:{rel}"], capture_output=True)
        if r.returncode != 0:
            raise FileNotFoundError(f"{sha[:8]} has no {rel}")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(r.stdout)
    return out


def base_file(rel: str) -> Path:
    """A file as it is on claude/desktop-lpbf-fast-track at BASE21 (v2.1's pin), e.g.
    base_file("desktop-lpbf/fast-track/budget-35k/bought.csv")."""
    return at_commit(BASE21, rel)


def pr_file(pr: int, rel: str) -> Path:
    """A file as it is on open PR `pr` (at its pinned head), as a local path: /tmp/pr/<pr>/<rel> if that worktree is
    at the pinned commit, otherwise `git show <sha>:<rel>` into the scratch folder (fetching the commit if needed)."""
    sha = OPEN_PRS[pr]
    wt = Path(f"/tmp/pr/{pr}")
    if (wt / rel).exists():
        head = subprocess.run(["git", "-C", str(wt), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        if head == sha:
            return wt / rel
    out = SCR / "prsrc" / sha[:12] / rel
    if not out.exists():
        root = HERE.parents[3]
        r = subprocess.run(["git", "-C", str(root), "show", f"{sha}:{rel}"], capture_output=True)
        if r.returncode != 0:
            subprocess.run(["git", "-C", str(root), "fetch", "-q", "origin", sha], capture_output=True)
            r = subprocess.run(["git", "-C", str(root), "show", f"{sha}:{rel}"], capture_output=True)
        if r.returncode != 0:
            raise FileNotFoundError(f"PR {pr} at {sha[:8]} has no {rel}")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(r.stdout)
    return out


# x264 settings shared by every segment, so they join with -c copy
X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-profile:v", "high",
        "-level", "4.1", "-g", "300", "-keyint_min", "30", "-sc_threshold", "0", "-r", str(FPS),
        "-video_track_timescale", "15360", "-threads", "3"]


# ----------------------------------------------------------------------------------------------- slots
@contextlib.contextmanager
def heavy_slot(label: str = "", slots: int = 2, pool: str = "slots"):
    """At most `slots` heavy jobs at once across every agent and worktree on this runner (flock on /tmp). The
    narration workers use a pool of their own (`pool="slots-tts"`), so they never starve the renders."""
    d = SCR / pool
    d.mkdir(parents=True, exist_ok=True)
    t0, said = time.time(), False
    while True:
        for i in range(slots):
            f = open(d / f"slot{i}.lock", "a+")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                f.close()
                continue
            f.seek(0)
            f.truncate()
            f.write(f"{os.getpid()} {label} since {time.strftime('%H:%M:%S', time.gmtime())}\n")
            f.flush()
            if said:
                print(f"[slot] got slot {i} for {label} after {time.time() - t0:.0f} s", file=sys.stderr)
            try:
                yield i
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)
                f.close()
            return
        if not said:
            busy = [p.read_text().strip() for p in sorted(d.glob("slot*.lock"))]
            print(f"[slot] waiting for a heavy slot for {label}; busy: {busy}", file=sys.stderr)
            said = True
        time.sleep(4)


# ----------------------------------------------------------------------------------------------- paths
def root_of(args) -> Path:
    if getattr(args, "root", None):
        return Path(args.root).resolve()
    return HERE.parents[3]


def chapter_dir(root: Path, n: int) -> Path:
    return root / REL / f"ch{n}"


def load_story(root: Path, n: int) -> dict:
    p = chapter_dir(root, n) / "storyboard.json"
    return json.loads(p.read_text())


def resolve(root: Path, p: str) -> Path:
    q = Path(p)
    return q if q.is_absolute() else root / q


# ----------------------------------------------------------------------------------------------- speech
SAY = {
    "recoater": "re-coater", "recoaters": "re-coaters", "recoat": "re-coat",
    "FT-1T3": "F T one T three", "FT-1V": "F T one V", "FT-0": "F T zero", "FT-1": "F T one",
    "S1": "S one", "S2": "S two", "T3": "T three", "LPBF": "L P B F", "DED": "D E D",
    "CB 154": "C B one fifty-four", "BYU": "B Y U", "IPG": "I P G", "LSO": "L S O", "EHS": "E H S",
    "PR": "P R", "CNC": "C N C", "CAM": "cam", "CAD": "cad", "G-code": "G code", "PCard": "P card",
    "PO": "purchase order", "POs": "purchase orders", "RTC4": "R T C four", "RTC5": "R T C five", "RTC": "R T C",
    "ftctl": "F T control", "STA": "S T A", "AlSi10Mg": "A L S I ten M G", "316L": "three sixteen L",
    "6061": "sixty sixty-one", "O2": "oxygen", "O₂": "oxygen", "ppm": "parts per million",
    "CFD": "C F D", "DEM": "D E M", "FEA": "F E A", "HEPA": "hepa", "PPE": "P P E", "SOP": "S O P",
    "SOPs": "S O Ps", "PLA": "P L A", "PETG": "P E T G", "ABS": "A B S", "ASA": "A S A", "PTFE": "P T F E",
    "NPT": "N P T", "KF": "K F", "KF-25": "K F twenty-five", "KF-16": "K F sixteen", "CGA": "C G A",
    "SHCS": "socket head cap screws", "BHCS": "button head cap screws", "FHCS": "flat head cap screws",
    "OSH Cut": "Osh Cut", "SendCutSend": "Send Cut Send", "eBay": "e-Bay", "Xometry": "Zometry",
    "McMaster": "McMaster", "McMaster-Carr": "McMaster Carr", "Digi-Key": "Digi Key", "USB": "U S B",
    "PC": "P C", "PLC": "P L C", "DC": "D C", "AC": "A C", "GFCI": "G F C I", "UPS": "U P S", "LED": "L E D",
    "ESD": "E S D", "NC": "N C", "NO": "N O", "TC": "T C", "PID": "P I D", "SSR": "S S R", "DIN": "din",
    "VFD": "V F D", "UV": "U V", "IR": "I R", "QA": "Q A", "DAL": "D A L", "M²": "M squared",
    "EDM": "E D M", "Haas": "Haas", "DM-1": "D M one", "VF-4": "V F four", "ST-25Y": "S T twenty-five Y",
    "H2D": "H two D", "MK4S": "M K four S", "MK3S": "M K three S", "XL": "X L", "CO2": "C O two",
    "Pico 2": "Pico two", "RP2350": "R P twenty-three fifty", "XY2-100": "X Y two one hundred", "JLCPCB": "J L C P C B",
    "JLC": "J L C", "PCB": "P C B", "PCBs": "P C Bs", "KiCad": "key cad", "TEYU": "Teyu", "CW-6000DN": "C W six thousand D N",
    "CW-5200": "C W fifty-two hundred", "E8": "E eight", "ASTM": "A S T M", "ME Orders": "M E Orders", "EB": "E B",
    "ELLB": "E L L B", "FKM": "F K M", "PL c": "performance level C", "PL d": "performance level D", "CAEDM": "C A E D M",
    "SHT45": "S H T forty-five", "GPIO": "G P I O", "PIO": "P I O", "SSI": "S S I", "EMC": "E M C", "E-stop": "E stop",
    "PSC": "P S C", "hurrySCAN": "hurry scan", "SCANLAB": "Scan lab", "PicoScope": "Pico scope", "MCC": "M C C",
    "OCO": "O C O", "BK10": "B K ten", "Ø25": "diameter 25", "Ø40": "diameter 40", "IH": "industrial hygienist",
    "NFPA": "N F P A", "EDM": "E D M", "DXF": "D X F", "STEP": "step", "STL": "S T L", "DFM": "D F M", "RMA": "R M A",
    "NCNR": "non-cancellable, non-returnable", "LTL": "L T L", "UHMW": "U H M W", "TIG": "tig", "MIG": "mig",
    "vs": "versus", "e.g.": "for example", "i.e.": "that is", "approx.": "about", "etc.": "and so on",
}
UNITS = {  # spoken only right after a number
    "N·m": "newton meters", "N m": "newton meters", "Nm": "newton meters", "in-lb": "inch pounds",
    "in·lb": "inch pounds", "ft-lb": "foot pounds", "mm/s": "millimeters per second", "m/s": "meters per second",
    "L/min": "liters per minute", "SLPM": "standard liters per minute", "cm³/h": "cubic centimeters per hour",
    "kW": "kilowatts", "mW": "milliwatts", "W": "watts", "kV": "kilovolts", "V": "volts", "mA": "milliamps",
    "A": "amps", "kHz": "kilohertz", "Hz": "hertz", "µm": "microns", "um": "microns", "mm": "millimeters",
    "cm": "centimeters", "m": "meters", "km": "kilometers", "kg": "kilograms", "g": "grams", "lb": "pounds",
    "lbs": "pounds", "psi": "P S I", "psig": "P S I gauge", "bar": "bar", "mbar": "millibar", "kPa": "kilopascals",
    "MPa": "megapascals", "Pa": "pascals", "s": "seconds", "ms": "milliseconds", "µs": "microseconds",
    "us": "microseconds", "min": "minutes", "h": "hours", "hr": "hours", "wk": "weeks", "d": "days",
    "in.": "inches", "in": "inches", "ft": "feet", "K": "kelvin", "L": "liters", "mL": "milliliters",
    "GB": "gigabytes", "TB": "terabytes", "rpm": "R P M", "AWG": "gauge", "Ω": "ohms", "MΩ": "megohms",
}


FRAC = {"1/2": "half", "1/4": "quarter", "3/4": "three-quarter", "1/8": "eighth", "3/8": "three-eighths",
        "5/8": "five-eighths", "7/8": "seven-eighths", "1/16": "sixteenth", "3/16": "three-sixteenths",
        "5/16": "five-sixteenths", "7/16": "seven-sixteenths", "9/16": "nine-sixteenths", "1/3": "one third",
        "2/3": "two thirds", "1/10": "one tenth"}
ALLOYS = {"316L": "three sixteen L", "304L": "three oh four L", "6061-T651": "sixty sixty-one T six fifty-one", "6061-T6": "sixty sixty-one T six", "7075-T6": "seventy "
          "seventy-five T six", "7075": "seventy seventy-five", "5052-H32": "fifty fifty-two H thirty-two",
          "5052": "fifty fifty-two", "6061": "sixty sixty-one", "17-4 PH": "seventeen four P H", "YLR-400-SM-EOS": "Y L R four hundred",
          "YLR-400": "Y L R four hundred", "YLR-300": "Y L R three hundred", "YLR-500": "Y L R five hundred",
          "YLR-200": "Y L R two hundred", "YLR": "Y L R"}
# words after a quantity that keep the unit plural ("10 mm thick", "20 mm apart", "5 mm of travel")
AFTER_QTY = {"thick", "long", "wide", "tall", "deep", "high", "apart", "of", "in", "at", "to", "for", "and", "or",
             "per", "each", "a", "an", "the", "from", "over", "under", "on", "with", "by", "before", "after", "away",
             "into", "below", "above", "later", "total", "max", "maximum", "minimum", "off", "out", "up", "down",
             "less", "more", "behind", "ahead", "around", "across", "past", "is", "are", "was", "were", "it", "then",
             "than", "that", "which", "but", "so", "as", "if", "when", "while", "until", "inside", "outside",
             "between", "through", "beyond", "back", "forward", "left", "right", "clear", "short", "low", "lower",
             "higher", "longer", "shorter", "deeper", "wider", "thicker", "old", "ago", "earlier", "sooner", "faster",
             "slower", "or", "nor", "every", "this", "these", "those", "its", "their", "plus", "minus", "times",
             "x", "end", "per"}


def spoken(t: str) -> str:
    """The text as Kokoro should say it."""
    t = t.replace("–", " to ").replace("—", ", ").replace("≥", "at least ").replace("≤", "at most ")
    t = t.replace("≈", "about ").replace("~", "about ").replace("±", " plus or minus ")
    t = t.replace("°C", " degrees Celsius").replace("°F", " degrees Fahrenheit").replace("°", " degrees")
    t = t.replace("%", " percent").replace("&", " and ").replace("→", " to ").replace("·", " ")
    t = re.sub(r"Ø\s?(\d)", r"\1 millimeter diameter ", t) if False else t.replace("Ø", "diameter ")
    t = re.sub(r"(\d)\s*×\s*(\d)", r"\1 by \2", t).replace("×", " times ")
    t = re.sub(r"(?<=\d)\s*x\s*(?=\d)", " by ", t)
    t = t.replace("<", " under ").replace(">", " over ").replace("+", " plus ")
    NUM = r"(\d{1,3}(?:,\d{3})+|\d+)((?:\.\d+)?)"
    t = re.sub(r"\$" + NUM + r"\s*k\b", lambda m: f"{m.group(1)}{m.group(2)} thousand dollars", t)
    t = re.sub(r"\$" + NUM, lambda m: f"{m.group(1)}{m.group(2)} dollars", t)
    # inch thread sizes and fractions: 1/4-20 -> quarter twenty; 3/8 in. -> three-eighths inch
    t = re.sub(r"\b(\d+/\d+)-(\d+)\b", lambda m: f"{FRAC.get(m.group(1), m.group(1))} {m.group(2)}", t)
    t = re.sub(r"\b(\d+/\d+)(?=\s?(?:in\.|in\b|inch|\"))", lambda m: FRAC.get(m.group(1), m.group(1)), t)
    t = re.sub(r"\b(\d+/\d+)\b", lambda m: FRAC.get(m.group(1), m.group(1)), t)
    t = re.sub(r"\b(" + "|".join(sorted(FRAC.values(), key=len, reverse=True)) + r")\s?(?:in\.|in\b|inch(?:es)?)",
               r"\1 inch", t)
    for k, v in ALLOYS.items():
        t = re.sub(r"(?<![\w-])" + re.escape(k) + r"(?![\w])", v, t)
    for k in sorted(UNITS, key=len, reverse=True):
        # a unit before a noun is singular ("a 4 mm hex key" -> "4 millimeter hex key")
        def _u(m, k=k):
            nxt = m.group(1) or ""
            word = UNITS[k]
            if nxt and nxt.lower() not in AFTER_QTY and word.endswith("s") and " " not in word.strip():
                word = word[:-1]
            return " " + word + (" " + nxt if nxt else "")
        t = re.sub(r"(?<=\d)\s?" + re.escape(k) + r"(?![\w/·-])(?:\s([A-Za-z]+))?", _u, t)
    for k in sorted(SAY, key=len, reverse=True):
        t = re.sub(r"(?<![\w-])" + re.escape(k) + r"(?![\w-])", SAY[k], t)
    t = re.sub(r"\bM(\d+)\b", r"M \1", t)                       # M5 -> M 5
    t = re.sub(r"(?<=\d)-(?=\d)", " to ", t)                      # 100-1000 -> 100 to 1000
    t = re.sub(r"(?<=\w)/(?=\w)", " slash ", t)
    t = t.replace("(", ", ").replace(")", ", ").replace("[", "").replace("]", "").replace('"', "")
    t = re.sub(r"\s+,", ",", t)
    t = re.sub(r",\s*,", ",", t)
    return re.sub(r"\s+", " ", t).strip(" ,")


def sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", (text or "").strip())
    if not text:
        return []
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", text)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if out and len(p) < 12:              # a stray fragment joins the one before
            out[-1] = out[-1] + " " + p
        else:
            out.append(p)
    return out


def tts_key(s: str) -> str:
    return hashlib.sha1(f"{VOICE}|{SPEED}|{spoken(s)}".encode()).hexdigest()[:16]


def tts_path(s: str) -> Path:
    return SCR / "tts" / f"{tts_key(s)}.wav"


_K: list = []


def _kokoro():
    if not _K:
        import onnxruntime as ort
        from kokoro_onnx import Kokoro
        so = ort.SessionOptions()
        so.intra_op_num_threads = int(os.environ.get("ES_TTS_THREADS", "3"))
        so.log_severity_level = 3
        sess = ort.InferenceSession(KOKORO[0], so, providers=["CPUExecutionProvider"])
        _K.append(Kokoro.from_session(sess, KOKORO[1]))
    return _K[0]


def _level(y):
    import numpy as np
    y = y.astype(np.float32)
    y = y - float(y.mean())
    rms = float(np.sqrt((y ** 2).mean())) or 1e-9
    g = min(0.075 / rms, 0.89 / (float(np.abs(y).max()) or 1e-9))
    return y * g


def _trim(y, thr=0.004, pad=0.06):
    import numpy as np
    idx = np.flatnonzero(np.abs(y) > thr)
    if idx.size == 0:
        return y
    a = max(0, idx[0] - int(pad * SR))
    b = min(len(y), idx[-1] + int(pad * SR))
    return y[a:b]


def synth(s: str):
    import numpy as np
    import soundfile as sf
    p = tts_path(s)
    if p.exists():
        y, _ = sf.read(p, dtype="float32")
        return y
    y, sr = _kokoro().create(spoken(s), voice=VOICE, speed=SPEED, lang="en-us")
    assert sr == SR, sr
    y = _level(_trim(np.asarray(y, dtype=np.float32)))
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp.wav")
    sf.write(tmp, y, SR, subtype="PCM_16")
    tmp.replace(p)
    return y


def sent_dur(s: str) -> float | None:
    import soundfile as sf
    p = tts_path(s)
    if not p.exists():
        return None
    i = sf.info(p)
    return i.frames / i.samplerate


# ----------------------------------------------------------------------------------------------- timing
def beat_plan(root: Path, b: dict, need_audio: bool) -> dict:
    """Sentence offsets and the beat's length in frames."""
    ss = sentences(b.get("say", ""))
    t, cues = LEAD, []
    for s in ss:
        d = sent_dur(s)
        if d is None:
            if need_audio:
                raise SystemExit(f"no narration for beat {b['id']}: run `es.py tts` first")
            d = len(s.split()) / WPS
        cues.append((t, d, s))
        t += d + GAP_S
    speech_end = (t - GAP_S + TAIL) if ss else 0.0
    d = max(speech_end, float(b.get("min_s", 0) or 0), MIN_BEAT)
    v = b.get("visual", {})
    if v.get("type") == "clip":
        cl = (float(v.get("t1", 0)) - float(v.get("t0", 0))) / float(v.get("speed", 1.0) or 1.0)
        d = max(d, cl + 0.3)
    n = int(math.ceil(d * FPS))
    return {"cues": cues, "frames": n, "dur": n / FPS}


# ----------------------------------------------------------------------------------------------- drawing
_FC: dict = {}


def font(size: int, bold=False):
    from PIL import ImageFont
    k = (size, bold)
    if k not in _FC:
        _FC[k] = ImageFont.truetype(FONTB if bold else FONT, size)
    return _FC[k]


def text_w(d, s, f):
    return d.textlength(s, font=f)


def wrap(d, s: str, f, max_w: float) -> list[str]:
    words, lines, cur = str(s).split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if text_w(d, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines or [""]


def fit(d, s: str, max_w: float, size: int, min_size: int, max_lines: int, bold=False):
    """(font, lines) with the largest size at which s wraps into max_lines; ellipsis at the smallest."""
    for sz in range(size, min_size - 1, -2):
        f = font(sz, bold)
        ls = wrap(d, s, f, max_w)
        if len(ls) <= max_lines:
            return f, ls
    f = font(min_size, bold)
    ls = wrap(d, s, f, max_w)[:max_lines]
    while ls and text_w(d, ls[-1] + "…", f) > max_w and len(ls[-1]) > 1:
        ls[-1] = ls[-1][:-1]
    ls[-1] = ls[-1].rstrip() + "…"
    return f, ls


def tag_word(tag: str) -> str:
    return {"source": "source", "model": "model", "estimate": "estimate", "gap": "gap"}.get(tag or "", "")


def draw_header(d, story: dict, b: dict):
    ch = story.get("chapter")
    label = f"{ch}  {story.get('title', '')}" if ch else story.get("title", "")
    if b.get("section"):
        label += "   ·   " + b["section"]
    prs = [int(x) for x in (b.get("prs") or [])]
    badge = ("rests on open PR " + ", ".join(str(x) for x in prs)) if prs else ""
    fb = font(24, True)
    bw = text_w(d, badge, fb) if badge else 0
    if badge:
        d.rounded_rectangle((1880 - bw - 24, 10, 1880, 46), radius=8, outline=TAGC["estimate"], width=2)
        d.text((1880 - bw - 12, 14), badge, font=fb, fill=TAGC["estimate"])
    # v2.1: a beat changed or added since v2 (OJ2m_4qL7kQ) says so, left of the open-PR badge
    v21 = {"changed": "changed in v2.1", "new": "new in v2.1"}.get(str(b.get("v21") or ""), "")
    if v21:
        x1 = 1880 - (bw + 36 if badge else 0)
        vw = text_w(d, v21, fb)
        d.rounded_rectangle((x1 - vw - 24, 10, x1, 46), radius=8, outline=ACCENT, width=2)
        d.text((x1 - vw - 12, 14), v21, font=fb, fill=ACCENT)
        bw += vw + 36 if badge else vw
    fl, ll = fit(d, label, 1840 - (bw + 60 if (badge or v21) else 0), 26, 20, 1)
    d.text((40, 16), ll[0], font=fl, fill=DIM)
    f, ls = fit(d, b.get("heading", ""), 1840, 46, 30, 1, bold=True)
    d.text((40, 52), ls[0], font=f, fill=FG)
    d.line((40, 110, 1880, 110), fill="#30363d", width=2)


def draw_panel(d, facts: list[dict]):
    x0, y0, x1, y1 = PANEL_BOX
    d.rounded_rectangle(PANEL_BOX, radius=14, fill=PANEL)
    rows = facts[:6]
    if not rows:
        return
    slot = (y1 - y0 - 20) / max(len(rows), 4)
    y = y0 + 16
    for r in rows:
        k, v, tg = str(r.get("k", "")), str(r.get("v", "")), r.get("tag", "")
        d.text((x0 + 22, y), k, font=font(24), fill=DIM)
        if tg:
            tw = tag_word(tg)
            ft = font(22, True)
            d.text((x1 - 22 - text_w(d, tw, ft), y + 1), tw, font=ft, fill=TAGC.get(tg, DIM))
        nl = 3 if slot >= 140 else 2
        f, ls = fit(d, v, x1 - x0 - 44, 34, 24, nl)
        yy = y + 32
        for ln in ls:
            d.text((x0 + 22, yy), ln, font=f, fill=FG)
            yy += f.size + 6
        y += slot


def draw_gap(d, text: str, area):
    x0, _, x1, y1 = area
    box = (x0, y1 - GAP_H, x1, y1)
    d.rectangle(box, fill="#3d1414", outline=TAGC["gap"], width=3)
    lab = "GAP"
    fl = font(30, True)
    d.text((x0 + 18, y1 - GAP_H + 17), lab, font=fl, fill=TAGC["gap"])
    f, ls = fit(d, text, x1 - x0 - 120, 30, 22, 1)
    d.text((x0 + 100, y1 - GAP_H + 17 + (30 - f.size) // 2), ls[0], font=f, fill=FG)


def draw_title(d, v: dict, story: dict):
    ch = story.get("chapter")
    if ch:
        f = font(54, True)
        s = f"Chapter {ch}"
        d.text(((W - text_w(d, s, f)) / 2, 300), s, font=f, fill=ACCENT)
    f, ls = fit(d, v.get("text", ""), 1700, 84, 48, 2, bold=True)
    y = 400
    for ln in ls:
        d.text(((W - text_w(d, ln, f)) / 2, y), ln, font=f, fill=FG)
        y += f.size + 16
    if v.get("sub"):
        f2, ls2 = fit(d, v["sub"], 1600, 40, 28, 3)
        y += 30
        for ln in ls2:
            d.text(((W - text_w(d, ln, f2)) / 2, y), ln, font=f2, fill=DIM)
            y += f2.size + 10


def draw_list(d, v: dict, area):
    x0, y0, x1, y1 = area
    y = y0 + 10
    if v.get("title"):
        f, ls = fit(d, v["title"], x1 - x0, 38, 28, 1, bold=True)
        d.text((x0, y), ls[0], font=f, fill=FG)
        y += f.size + 24
    rows = v.get("rows", [])[:9]
    if not rows:
        return
    avail = (y1 - 10) - y
    slot = min(avail / len(rows), 120)
    tagw = 150 if any(r.get("tag") for r in rows) else 0
    valw = 0
    fv = font(32)
    for r in rows:
        if r.get("value"):
            valw = max(valw, min(text_w(d, str(r["value"]), fv), (x1 - x0) * 0.42))
    for i, r in enumerate(rows):
        if i % 2 == 0:
            d.rectangle((x0 - 10, y - 6, x1 + 10 if x1 < 1800 else x1, y + slot - 10), fill="#11161d")
        tw = x1 - x0 - valw - tagw - 30
        f, ls = fit(d, str(r.get("text", "")), tw, 34, 22, 2 if slot >= 84 else 1)
        yy = y + max(0, (slot - 16 - len(ls) * (f.size + 6)) / 2)
        for ln in ls:
            d.text((x0 + 8, yy), ln, font=f, fill=FG)
            yy += f.size + 6
        if r.get("value"):
            fvv, lv = fit(d, str(r["value"]), valw, 32, 22, 1)
            d.text((x1 - tagw - 10 - text_w(d, lv[0], fvv), y + (slot - 16 - fvv.size) / 2), lv[0], font=fvv,
                   fill=FG)
        if r.get("tag"):
            ft = font(22, True)
            tw_ = tag_word(r["tag"])
            d.text((x1 - text_w(d, tw_, ft), y + (slot - 16 - 22) / 2 + 2), tw_, font=ft,
                   fill=TAGC.get(r["tag"], DIM))
        y += slot


def draw_table(d, v: dict, area):
    x0, y0, x1, y1 = area
    y = y0 + 10
    if v.get("title"):
        f, ls = fit(d, v["title"], x1 - x0, 38, 28, 1, bold=True)
        d.text((x0, y), ls[0], font=f, fill=FG)
        y += f.size + 22
    cols = [str(c) for c in v.get("cols", [])]
    rows = [[str(c) for c in r] for r in v.get("rows", [])[:10]]
    tags = list(v.get("tags") or [])
    if not cols and rows:
        cols = [""] * len(rows[0])
    ncol = len(cols)
    tagw = 140 if any(tags) else 0
    tot = x1 - x0 - tagw
    # column widths from content length (header counts a little)
    lens = []
    for j in range(ncol):
        m = max([len(cols[j]) * 0.7] + [len(r[j]) if j < len(r) else 0 for r in rows] + [4])
        lens.append(min(m, 60))
    s = sum(lens)
    widths = [tot * l_ / s for l_ in lens]
    fh = font(26, True)
    xx = x0
    for j, c in enumerate(cols):
        _, ls = fit(d, c, widths[j] - 16, 26, 18, 1, bold=True)
        d.text((xx + 6, y), ls[0], font=fh, fill=DIM)
        xx += widths[j]
    y += 44
    d.line((x0, y - 8, x1, y - 8), fill="#30363d", width=2)
    if not rows:
        return
    slot = min(((y1 - 10) - y) / len(rows), 96)
    nl = 2 if slot >= 76 else 1
    for i, r in enumerate(rows):
        if i % 2 == 0:
            d.rectangle((x0 - 6, y - 4, x1 + 6, y + slot - 8), fill="#11161d")
        xx = x0
        for j in range(ncol):
            cell = r[j] if j < len(r) else ""
            f, ls = fit(d, cell, widths[j] - 16, 30, 18, nl)
            yy = y + max(0, (slot - 12 - len(ls) * (f.size + 4)) / 2)
            for ln in ls:
                d.text((xx + 6, yy), ln, font=f, fill=FG)
                yy += f.size + 4
            xx += widths[j]
        if i < len(tags) and tags[i]:
            ft = font(22, True)
            tw_ = tag_word(tags[i])
            d.text((x1 - text_w(d, tw_, ft), y + (slot - 12 - 22) / 2), tw_, font=ft, fill=TAGC.get(tags[i], DIM))
        y += slot


def paste_fit(img, src, area, caption: str = ""):
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = area
    ch = 44 if caption else 0
    aw, ah = x1 - x0, y1 - y0 - ch
    sw, sh = src.size
    k = min(aw / sw, ah / sh)
    nw, nh = max(1, int(sw * k)), max(1, int(sh * k))
    if (nw, nh) != (sw, sh):
        src = src.resize((nw, nh), Image.LANCZOS)
    px, py = x0 + (aw - nw) // 2, y0 + (ah - nh) // 2
    if src.mode == "RGBA":
        img.paste(src, (px, py), src)
    else:
        img.paste(src.convert("RGB"), (px, py))
    if caption:
        d = ImageDraw.Draw(img)
        f, ls = fit(d, caption, aw, 28, 20, 1)
        d.text((x0 + (aw - text_w(d, ls[0], f)) / 2, y1 - ch + 8), ls[0], font=f, fill=DIM)
    return (px, py, nw, nh)


CROPS = {"v4": (0, 0, 960, 720)}          # v4's 720p chapters: the 3D view, without v4's own side panel


def clip_crop(root: Path, v: dict):
    c = v.get("crop")
    if not c:
        return None
    if isinstance(c, str):
        c = CROPS[c]
    return tuple(int(x) for x in c)


def clip_geom(root: Path, v: dict, area):
    """Where a clip goes: (x, y, w, h), even sizes, fitted into the picture area."""
    x0, y0, x1, y1 = area
    ch = 44 if v.get("caption") else 0
    aw, ah = x1 - x0, y1 - y0 - ch
    c = clip_crop(root, v)
    sw, sh = (c[2], c[3]) if c else probe_size(resolve(root, v["path"]))
    k = min(aw / sw, ah / sh)
    nw, nh = int(sw * k) // 2 * 2, int(sh * k) // 2 * 2
    return (x0 + (aw - nw) // 2, y0 + (ah - nh) // 2, nw, nh)


_PS: dict = {}


def probe_size(p: Path):
    if p not in _PS:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=width,height", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
        w_, h_ = out.stdout.strip().split("\n")[0].split(",")[:2]
        _PS[p] = (int(w_), int(h_))
    return _PS[p]


def compose(root: Path, story: dict, b: dict, clip_frame: Path | None = None):
    """The beat's still (for a clip: its background, and the clip's place)."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    v = b.get("visual") or {}
    t = v.get("type", "title")
    if t == "title":
        draw_title(d, v, story)
        if b.get("gap"):
            draw_gap(d, b["gap"], AREA_FULL)
        return img, None
    draw_header(d, story, b)
    full = bool(v.get("full")) or not b.get("facts")
    area = AREA_FULL if full else AREA
    if not full:
        draw_panel(d, b.get("facts", []))
    gap_area = area
    if b.get("gap"):
        area = (area[0], area[1], area[2], area[3] - GAP_H - 12)
    place = None
    if t == "image":
        src = Image.open(resolve(root, v["path"]))
        src.load()
        paste_fit(img, src, area, v.get("caption", ""))
    elif t == "list":
        draw_list(d, v, area)
    elif t == "table":
        draw_table(d, v, area)
    elif t == "clip":
        place = clip_geom(root, v, area)
        x, y, w_, h_ = place
        d.rectangle((x, y, x + w_ - 1, y + h_ - 1), fill="#000000")
        if clip_frame is not None and clip_frame.exists():
            fr = Image.open(clip_frame).convert("RGB")
            c = clip_crop(root, v)
            if c:
                fr = fr.crop((c[0], c[1], c[0] + c[2], c[1] + c[3]))
            fr = fr.resize((w_, h_), Image.LANCZOS)
            img.paste(fr, (x, y))
        if v.get("caption"):
            f, ls = fit(d, v["caption"], area[2] - area[0], 28, 20, 1)
            d.text((area[0] + (area[2] - area[0] - text_w(d, ls[0], f)) / 2, area[3] - 36), ls[0], font=f,
                   fill=DIM)
    if b.get("gap"):
        draw_gap(d, b["gap"], gap_area)
    return img, place


# ----------------------------------------------------------------------------------------------- check
UK = r"\b(colour\w*|aluminium|fibre\w*|centre\w*|grey\w*|modelling|modelled|licence|organis\w+|optimis\w+|" \
     r"analys(e|ed|ing)|behaviour\w*|labelled|labelling|travelled|metre\w*|litre\w*|neighbour\w*|favour\w*)\b"


def check(root: Path, n: int, quiet=False) -> dict:
    story = load_story(root, n)
    probs, warns = [], []
    ids = set()
    tot_est = 0.0
    words = 0
    for i, b in enumerate(story.get("beats", [])):
        bid = b.get("id", f"#{i}")
        if not re.fullmatch(rf"{n}\.\d{{3,5}}", str(bid)):
            warns.append(f"{bid}: id is not '{n}.NNNN'")
        if bid in ids:
            probs.append(f"{bid}: duplicate id")
        ids.add(bid)
        v = b.get("visual") or {}
        t = v.get("type")
        if t not in {"title", "image", "list", "table", "clip"}:
            probs.append(f"{bid}: visual type {t!r}")
        if t in {"image", "clip"}:
            p = resolve(root, v.get("path", ""))
            if not p.exists():
                probs.append(f"{bid}: missing {v.get('path')}")
        if t == "clip" and not (float(v.get("t1", 0)) > float(v.get("t0", 0))):
            probs.append(f"{bid}: clip needs t1 > t0")
        if t == "list" and len(v.get("rows", [])) > 9:
            probs.append(f"{bid}: list has {len(v['rows'])} rows (max 9)")
        if t == "table" and len(v.get("rows", [])) > 10:
            probs.append(f"{bid}: table has {len(v['rows'])} rows (max 10)")
        if t != "title" and not b.get("heading"):
            warns.append(f"{bid}: no heading")
        if len(b.get("heading", "")) > 60:
            warns.append(f"{bid}: heading over 60 characters")
        if b.get("v21") and b["v21"] not in {"changed", "new"}:
            probs.append(f"{bid}: v21 is {b['v21']!r} (changed or new)")
        for pr in b.get("prs") or []:
            if int(pr) not in OPEN_PRS:
                probs.append(f"{bid}: prs lists {pr}, which isn't in es.OPEN_PRS")
        facts = b.get("facts", []) or []
        if len(facts) > 6:
            probs.append(f"{bid}: {len(facts)} facts (max 6)")
        for f in facts:
            if f.get("tag") and f["tag"] not in TAGC:
                probs.append(f"{bid}: tag {f['tag']!r}")
            if re.search(r"\d", str(f.get("v", ""))) and not f.get("tag"):
                warns.append(f"{bid}: '{f.get('k')}: {f.get('v')}' has a number but no tag")
        for r in (v.get("rows") or []) if t == "list" else []:
            if r.get("tag") and r["tag"] not in TAGC:
                probs.append(f"{bid}: row tag {r['tag']!r}")
        say = b.get("say", "") or ""
        if re.search(r"https?://|www\.", say):
            probs.append(f"{bid}: URL in narration")
        alltext = json.dumps(b, ensure_ascii=False)
        for m in re.finditer(UK, alltext, flags=re.I):
            w_ = m.group(0)
            if w_.lower() in {"color", "colors"}:
                continue
            warns.append(f"{bid}: UK spelling? '{w_}'")
        words += len(say.split())
        tot_est += beat_plan(root, b, need_audio=False)["dur"]
    res = {"chapter": n, "beats": len(story.get("beats", [])), "words": words,
           "est_minutes": round(tot_est / 60, 1), "problems": probs, "warnings": warns}
    if not quiet:
        print(f"ch{n}: {res['beats']} beats, {words} words of narration, about {res['est_minutes']} min")
        for p in probs:
            print("  PROBLEM", p)
        for w_ in warns[:60]:
            print("  warn", w_)
        if len(warns) > 60:
            print(f"  ... {len(warns) - 60} more warnings")
    return res


# ----------------------------------------------------------------------------------------------- preview
def preview(root: Path, n: int, k: int, beats: list[str] | None):
    story = load_story(root, n)
    bs = story["beats"]
    if beats:
        sel = [b for b in bs if b["id"] in set(beats)]
    else:
        idx = sorted({round(i * (len(bs) - 1) / max(k - 1, 1)) for i in range(min(k, len(bs)))})
        sel = [bs[i] for i in idx]
    out = SCR / "preview" / f"ch{n}"
    out.mkdir(parents=True, exist_ok=True)
    for b in sel:
        cf = None
        v = b.get("visual") or {}
        if v.get("type") == "clip":
            cf = out / f"{b['id']}-clip.png"
            t = float(v.get("t0", 0)) + min(1.0, (float(v.get("t1", 1)) - float(v.get("t0", 0))) / 2)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(resolve(root, v["path"])),
                            "-frames:v", "1", str(cf)], check=False)
        img, _ = compose(root, story, b, cf)
        p = out / f"{b['id']}.png"
        img.save(p)
        print(p)


# ----------------------------------------------------------------------------------------------- tts
def tts(root: Path, n: int):
    story = load_story(root, n)
    todo = []
    for b in story["beats"]:
        for s in sentences(b.get("say", "")):
            if not tts_path(s).exists() and s not in todo:
                todo.append(s)
    print(f"ch{n}: {len(todo)} sentences to synthesize")
    if not todo:
        return
    with heavy_slot(f"ch{n} tts"):
        t0 = time.time()
        for i, s in enumerate(todo):
            synth(s)
            if i % 25 == 0:
                print(f"  {i + 1}/{len(todo)}  {time.time() - t0:.0f} s", flush=True)
    print(f"ch{n}: narration done in {time.time() - t0:.0f} s")


# ----------------------------------------------------------------------------------------------- render
def seg_hash(root: Path, story: dict, b: dict, frames: int) -> str:
    v = dict(b.get("visual") or {})
    extra = ""
    if v.get("type") in {"image", "clip"}:
        p = resolve(root, v["path"])
        st = p.stat()
        extra = f"{st.st_size}-{int(st.st_mtime)}"
    blob = json.dumps({"v": v, "h": b.get("heading"), "s": b.get("section"), "f": b.get("facts"), "g": b.get("gap"),
                       "p": b.get("prs"), "t": story.get("title"), "c": story.get("chapter"), "n": frames, "x": extra, "r": 4,
                       **({"u": b["v21"]} if b.get("v21") else {})},
                      sort_keys=True, ensure_ascii=False)
    return hashlib.sha1(blob.encode()).hexdigest()[:12]


def encode_segment(root: Path, story: dict, b: dict, frames: int, out: Path):
    tmpd = SCR / "tmp"
    tmpd.mkdir(parents=True, exist_ok=True)
    v = b.get("visual") or {}
    img, place = compose(root, story, b)
    bgp = tmpd / f"bg-{os.getpid()}-{b['id']}.png"
    img.save(bgp)
    part = out.with_suffix(".part.mp4")
    if v.get("type") == "clip":
        x, y, w_, h_ = place
        t0, t1 = float(v.get("t0", 0)), float(v.get("t1", 0))
        sp = float(v.get("speed", 1.0) or 1.0)
        c = clip_crop(root, v)
        cr = f"crop={c[2]}:{c[3]}:{c[0]}:{c[1]}," if c else ""
        fc = (f"[0:v]format=yuv420p,loop=loop=-1:size=1:start=0[bg];"
              f"[1:v]setpts=(PTS-STARTPTS)/{sp},fps={FPS},{cr}scale={w_}:{h_}:flags=bicubic,setsar=1,format=yuv420p,"
              f"tpad=stop_mode=clone:stop_duration={frames / FPS + 2:.2f}[c];"
              f"[bg][c]overlay={x}:{y}:eof_action=repeat:format=yuv420[o]")
        cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(bgp),
               "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", str(resolve(root, v["path"])),
               "-filter_complex", fc, "-map", "[o]", "-frames:v", str(frames), "-an", *X264, str(part)]
    else:
        cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(bgp),
               "-vf", "format=yuv420p,loop=loop=-1:size=1:start=0", "-frames:v", str(frames), "-an", *X264, str(part)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    bgp.unlink(missing_ok=True)
    if r.returncode != 0:
        raise SystemExit(f"segment {b['id']} failed: {r.stderr[-800:]}")
    part.replace(out)


def limit(y, ceiling=0.93, win_ms=8.0):
    """A plain peak limiter: gain from the windowed peak, smoothed, never above 1 (no clipping after the loudness
    step)."""
    import numpy as np
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    w = max(3, int(SR * win_ms / 1000))
    env = maximum_filter1d(np.abs(y), size=2 * w + 1)
    g = np.minimum(1.0, ceiling / np.maximum(env, 1e-9))
    g = uniform_filter1d(maximum_filter1d(-g, size=w) * -1.0, size=w)      # min over a window, then smoothed
    return np.clip(y * g, -0.99, 0.99).astype(np.float32)


def fmt_ts(t: float, srt=True) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}" if srt else f"{h}:{m:02d}:{s:02d}"


def caption_cues(start: float, dur: float, text: str, maxc=42):
    """A sentence as one or more cues of at most two lines of maxc characters, timed by length."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        if len(cur) + 1 + len(w_) <= maxc or not cur:
            cur = (cur + " " + w_).strip()
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    groups = [lines[i:i + 2] for i in range(0, len(lines), 2)]
    tot = sum(len(" ".join(g)) for g in groups) or 1
    t = start
    out = []
    for g in groups:
        d = dur * len(" ".join(g)) / tot
        out.append((t, t + d, "\n".join(g)))
        t += d
    return out


def render(root: Path, n: int, encode_only=False):
    import numpy as np
    import soundfile as sf
    story = load_story(root, n)
    segd = SCR / "seg" / f"ch{n}"
    segd.mkdir(parents=True, exist_ok=True)
    outd = SCR / "out"
    outd.mkdir(parents=True, exist_ok=True)
    plans = [beat_plan(root, b, need_audio=True) for b in story["beats"]]
    # audio track
    total = sum(p["frames"] for p in plans)
    track = np.zeros(total * SPF, dtype=np.float32)
    srt, beats_out = [], []
    f0 = 0
    for b, p in zip(story["beats"], plans):
        t_b = f0 / FPS
        for (off, d, s) in p["cues"]:
            y = synth(s) if tts_path(s).exists() else None
            if y is None:
                raise SystemExit(f"missing narration for {b['id']}")
            a = int(round((t_b + off) * SR))
            m = min(len(y), len(track) - a)
            track[a:a + m] += y[:m]
            srt.extend(caption_cues(t_b + off, d, s))
        beats_out.append({"id": b["id"], "heading": b.get("heading", ""), "section": b.get("section", ""),
                          "start": round(t_b, 3), "dur": round(p["dur"], 3), "frames": p["frames"],
                          "visual": (b.get("visual") or {}).get("type"), "gap": b.get("gap", "")})
        f0 += p["frames"]
    try:
        import pyloudnorm as pyln
        meter = pyln.Meter(SR)
        if np.any(track):
            lufs = meter.integrated_loudness(track)
            if np.isfinite(lufs):
                track = pyln.normalize.loudness(track, lufs, -16.0)
        track = limit(track)
    except Exception as e:                       # noqa: BLE001
        print("loudness step skipped:", e)
    wav = outd / f"ch{n}.wav"
    sf.write(wav, track, SR, subtype="PCM_16")
    # segments
    lst = []
    with heavy_slot(f"ch{n} render"):
        t0 = time.time()
        for i, (b, p) in enumerate(zip(story["beats"], plans)):
            h = seg_hash(root, story, b, p["frames"])
            sp = segd / f"{b['id']}-{h}.mp4"
            if not sp.exists():
                encode_segment(root, story, b, p["frames"], sp)
            lst.append(sp)
            if i % 20 == 0:
                print(f"  ch{n} segment {i + 1}/{len(plans)}  {time.time() - t0:.0f} s", flush=True)
        lp = outd / f"ch{n}.list.txt"
        lp.write_text("".join(f"file '{s}'\n" for s in lst))
        mp4 = outd / f"ch{n}.mp4"
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lp), "-i", str(wav),
               "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
               "-movflags", "+faststart", str(mp4)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(r.stderr[-1500:])
    (outd / f"ch{n}.srt").write_text(
        "".join(f"{i + 1}\n{fmt_ts(a)} --> {fmt_ts(b_)}\n{t}\n\n" for i, (a, b_, t) in enumerate(srt)))
    meta = {"chapter": n, "title": story.get("title"), "frames": total, "seconds": round(total / FPS, 3),
            "beats": beats_out, "segments": [str(s) for s in lst]}
    (outd / f"ch{n}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    print(f"ch{n}: {mp4} {total / FPS / 60:.1f} min, {len(srt)} captions, {time.time() - t0:.0f} s to encode")


# ----------------------------------------------------------------------------------------------- stitch
def stitch(root: Path, chs: list[int], name="every-step"):
    import numpy as np
    import soundfile as sf
    outd = SCR / "out"
    segs, tracks, srt, chapters = [], [], [], []
    t = 0.0
    for n in chs:
        meta = json.loads((outd / f"ch{n}.json").read_text())
        segs += meta["segments"]
        y, _ = sf.read(outd / f"ch{n}.wav", dtype="float32")
        assert len(y) == meta["frames"] * SPF, (n, len(y), meta["frames"])
        tracks.append(y)
        title = meta["title"] if n == 0 else f"{n}. {meta['title']}"
        chapters.append((t, title, n))
        for blk in (outd / f"ch{n}.srt").read_text().strip().split("\n\n"):
            ls = blk.split("\n")
            if len(ls) < 3:
                continue
            a, b_ = ls[1].split(" --> ")
            srt.append((t + parse_ts(a), t + parse_ts(b_), "\n".join(ls[2:])))
        t += meta["seconds"]
    wav = outd / f"{name}.wav"
    sf.write(wav, np.concatenate(tracks), SR, subtype="PCM_16")
    lp = outd / f"{name}.list.txt"
    lp.write_text("".join(f"file '{s}'\n" for s in segs))
    mp4 = outd / f"{name}.mp4"
    with heavy_slot("stitch"):
        r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lp), "-i", str(wav),
                            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar",
                            "48000", "-movflags", "+faststart", str(mp4)], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(r.stderr[-1500:])
    (outd / f"{name}.srt").write_text(
        "".join(f"{i + 1}\n{fmt_ts(a)} --> {fmt_ts(b_)}\n{tx}\n\n" for i, (a, b_, tx) in enumerate(srt)))
    lines = []
    for (tt, title, n) in chapters:
        s = int(tt)
        stamp = f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if t >= 3600 else f"{s // 60}:{s % 60:02d}"
        lines.append(f"{stamp} {title}")
    (outd / f"{name}-chapters.txt").write_text("\n".join(lines) + "\n")
    (outd / f"{name}-offsets.json").write_text(json.dumps({str(n): tt for (tt, _, n) in chapters}))
    print(f"{mp4}: {t / 60:.1f} min; chapters:\n" + "\n".join(lines))


def parse_ts(s: str) -> float:
    h, m, rest = s.strip().split(":")
    sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


# ----------------------------------------------------------------------------------------------- md, gaps, contact
def md(root: Path, n: int, offset: float | None = None):
    """chN/STORYBOARD.md: every beat as a reviewer reads it on GitHub, with its time in the video once rendered."""
    story = load_story(root, n)
    meta_p = SCR / "out" / f"ch{n}.json"
    starts = {}
    if meta_p.exists():
        m = json.loads(meta_p.read_text())
        starts = {b["id"]: b["start"] for b in m["beats"]}
    offs_p = SCR / "out" / "every-step-offsets.json"
    off = offset if offset is not None else (json.loads(offs_p.read_text()).get(str(n), 0.0) if offs_p.exists() else 0.0)
    out = [f"# Chapter {n}: {story.get('title', '')}", "",
           "Generated by `es.py md` from `storyboard.json`. Each row is one beat: what is on screen, what is said, and "
           "the panel. Labels: source, model, estimate, gap. Times are in the full video once it is rendered.", "",
           "| Time | Beat | On screen | Narration | Panel |", "|---|---|---|---|---|"]
    for b in story["beats"]:
        v = b.get("visual") or {}
        t = v.get("type", "")
        what = {"title": f"title: {v.get('text', '')}", "image": f"image `{Path(v.get('path', '')).name}`",
                "list": f"list: {v.get('title', '')} ({len(v.get('rows', []))} rows)",
                "table": f"table: {v.get('title', '')} ({len(v.get('rows', []))} rows)",
                "clip": f"clip `{Path(v.get('path', '')).name}` {v.get('t0', 0)}-{v.get('t1', 0)} s"}.get(t, t)
        if b.get("gap"):
            what += f"<br>**GAP:** {b['gap']}"
        facts = "<br>".join(f"{f.get('k', '')}: {f.get('v', '')}" + (f" *({f['tag']})*" if f.get("tag") else "")
                            for f in b.get("facts", []) or [])
        ts = ""
        if b["id"] in starts:
            ss = int(starts[b["id"]] + off)
            ts = f"{ss // 3600}:{ss % 3600 // 60:02d}:{ss % 60:02d}"
        head = f"**{b.get('heading', '')}**" + (f"<br>{b['section']}" if b.get("section") else "")
        if b.get("prs"):
            head += "<br>*rests on open PR " + ", ".join(str(x) for x in b["prs"]) + "*"
        cell = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
        out.append(f"| {ts} | {b['id']} {cell(head)} | {cell(what)} | {cell(b.get('say', ''))} | {cell(facts)} |")
    p = chapter_dir(root, n) / "STORYBOARD.md"
    p.write_text("\n".join(out) + "\n")
    print(p)


def gaps(root: Path, chs: list[int]):
    for n in chs:
        try:
            story = load_story(root, n)
        except FileNotFoundError:
            continue
        for b in story["beats"]:
            if b.get("gap"):
                print(f"ch{n} {b['id']}  {b['gap']}")


def contact(root: Path, n: int, per=16):
    """chN/contact-K.jpg: 4 x 4 beats a sheet, every beat in order (for the storyboard-only case)."""
    from PIL import Image
    story = load_story(root, n)
    bs = story["beats"]
    tmpd = SCR / "tmp"
    tmpd.mkdir(parents=True, exist_ok=True)
    sheets = []
    for k in range(0, len(bs), per):
        sheet = Image.new("RGB", (1920, 1080), BG)
        for i, b in enumerate(bs[k:k + per]):
            cf = None
            v = b.get("visual") or {}
            if v.get("type") == "clip":
                cf = tmpd / f"cs-{n}-{b['id']}.png"
                t = float(v.get("t0", 0)) + min(1.0, (float(v.get("t1", 1)) - float(v.get("t0", 0))) / 2)
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i",
                                str(resolve(root, v["path"])), "-frames:v", "1", str(cf)], check=False)
            img, _ = compose(root, story, b, cf)
            sheet.paste(img.resize((480, 270), Image.LANCZOS), ((i % 4) * 480, (i // 4) * 270))
        p = chapter_dir(root, n) / f"contact-{k // per + 1:02d}.jpg"
        sheet.save(p, quality=80)
        sheets.append(p)
    print(f"ch{n}: {len(sheets)} contact sheets")


# ----------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "preview", "tts", "render", "stitch", "md", "gaps", "contact"])
    ap.add_argument("chapters", nargs="*", type=int)
    ap.add_argument("--root")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--beats")
    ap.add_argument("--name", default="every-step")
    a = ap.parse_args()
    root = root_of(a)
    if a.cmd == "stitch":
        stitch(root, a.chapters or list(range(0, 10)), a.name)
        return
    if a.cmd == "gaps":
        gaps(root, a.chapters or list(range(0, 10)))
        return
    bad = 0
    for n in a.chapters:
        if a.cmd == "check":
            bad += len(check(root, n)["problems"])
        elif a.cmd == "preview":
            preview(root, n, a.n, a.beats.split(",") if a.beats else None)
        elif a.cmd == "tts":
            tts(root, n)
        elif a.cmd == "render":
            render(root, n)
        elif a.cmd == "md":
            md(root, n)
        elif a.cmd == "contact":
            contact(root, n)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
