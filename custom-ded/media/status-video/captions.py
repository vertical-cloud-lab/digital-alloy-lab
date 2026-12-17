"""Captions for the copper DED status video (issue 524): one SRT cue per sentence or clause of the script, timed
from the narration itself, as in the desktop LPBF's $35,000 video (captions.py on PR 294's branch).

faster-whisper (base.en) gives each passage's word timestamps; the script's words are matched to the heard words
(difflib), and a cue starts at its first word's time, snapped to the pause before it where there is one. Cues show
the written text, not the voice's spellings ("DED", not "D E D"), and numbers as numerals ("$73,500", not
"seventy-three and a half thousand dollars"): SHOW maps each spoken number phrase to its caption form, and `check`
confirms both forms carry the same values (narrate.words_to_values against narrate.heard_values), so a caption can't
show a number the voice didn't say. A mapped phrase is never split across two cues.

    /tmp/venv312/bin/python captions.py      # captions.en.srt; needs the narration (narrate.py tts) and the cut
                                             # (compose.py, for out/timeline.json)

The YouTube token a plain run holds is upload-only (youtube.upload, youtube.readonly), and captions.insert needs
youtube.force-ssl, so the file goes up from a session with the channel's full token, or by hand in YouTube Studio
(Subtitles, Upload file, With timing).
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
from narrate import heard_values, spoken, words_to_values  # noqa: E402

OUT = HERE / "out"
MAXLINE, MAXCUE = 42, 84            # two lines of at most 42 characters
MINCUE = 0.8                        # s; a shorter cue is merged into the next one in its scene
NB = "⁠"                       # joins a protected phrase's words while cues are cut

# spoken number phrase -> caption form (longest match first)
SHOW = {
    "PR two ninety-four's": "PR 294's",
    "six point seven working weeks": "6.7 working weeks",
    "twenty-one to twenty-two weeks": "21–22 weeks",
    "fifteen with two": "15 with two",
    "Thirty-four of its seventy-five": "34 of its 75",
    "fifty-two of its eighty-two": "52 of its 82",
    "one-kilowatt laser": "1 kW laser",
    "two-oh-eight volt, forty amp": "208 V, 40 A",
    "one-kilowatt fiber laser at ten eighty nanometers": "1 kW fiber laser at 1,080 nm",
    "point three eight cubic meters": "0.38 m³",
    "Class one": "Class 1",
    "three-hundred by three-hundred millimeter": "300 × 300 mm",
    "four hundred degrees Celsius": "400 °C",
    "two liters a minute": "2 liters a minute",
    "thirteen percent": "13 %",
    "half-kilogram lots": "0.5 kg lots",
    "a hundred liters a minute": "100 liters a minute",
    "twenty-five to forty minutes": "25–40 minutes",
    "a hundred parts per million": "100 ppm",
    "twelve-millimeter standoff": "12 mm standoff",
    "two millimeters below": "2 mm below",
    "sixty by ten by forty millimeter": "60 × 10 × 40 mm",
    "eighty-two machine parts": "82 machine parts",
    "two point one meters tall": "2.1 m tall",
    "two-meter target": "2 m target",
    "one thousand nine hundred ninety-two millimeters": "1,992 mm",
    "sixty-seven millimeters": "67 mm",
    "two-hundred-millimeter bend": "200 mm bend",
    "seventy-three and a half thousand dollars": "$73,500",
    "seventy-five and a half thousand all-in": "$75,500 all-in",
    "six to eight thousand dollars": "$6,000–8,000",
    "point four to point seven kilowatts": "0.4–0.7 kW",
    "one point one to one point six": "1.1–1.6 kW",
    "one kilowatt covers": "1 kW covers",
    "one and a half kilowatts": "1.5 kW",
    "two kilowatts cold": "2 kW cold",
    "half a kilowatt of blue": "0.5 kW of blue",
    "seventy to a hundred eighteen meters": "70–118 m",
    "eight hundred and ten to nine hundred and seventy watts": "810–970 W",
    "three to six degree head tilt": "3–6° head tilt",
    "three to six degree tilt": "3–6° tilt",
    "ninety-seven to ninety-nine point nine percent": "97–99.9 %",
    "forty hours a week": "40 hours a week",
    "five hundred forty compositions": "540 compositions",
    "LPBF's thirty-three": "LPBF's 33",
    "fifty-three dollars of consumables each against seven hundred sixty-nine": "$53 of consumables each against $769",
    "about fifteen DED pads": "about 15 DED pads",
    "three to five percent": "3–5 %",
    "six and a half thousand dollars": "$6,500",
    "thirty-six thousand dollars and eleven and a half weeks": "$36,000 and 11.5 weeks",
    "forty and a half thousand": "$40,500",
    "eight-hundred-watt infrared laser": "800 W infrared laser",
    "sixty-eight thousand dollars and twenty-one point three weeks": "$68,000 and 21.3 weeks",
    "two hundred sixty-six compositions": "266 compositions",
    "a hundred eighty-three": "183",
    "fifteen-week top": "15-week top",
    "point four or less": "0.4 or less",
    "forty amp": "40 A",
    "PR four seventy-one": "PR 471",
}


def check_show():
    """Every SHOW phrase is spoken somewhere, and its caption form carries the same values."""
    text = " ".join(s["narration"] for s in S.SCENES)
    for k, v in SHOW.items():
        assert k in text, f"SHOW phrase not in the narration: {k!r}"
        a, b = words_to_values(spoken(k)), heard_values(v.replace("–", " to ").replace("×", " by "))
        assert a == b, (k, v, a, b)


def protect(t: str) -> str:
    for k in sorted(SHOW, key=len, reverse=True):
        t = t.replace(k, k.replace(" ", NB))
    return t


def shown(cue: str) -> str:
    t = cue.replace(NB, " ")
    for k in sorted(SHOW, key=len, reverse=True):
        t = t.replace(k, SHOW[k])
    # keep a number with its unit, and a dimension group, on one line (no-break spaces)
    t = re.sub(r"(?<=\d) (?=(?:×|kW|W|V|A|mm|m³|m|nm|kg|°C|%|ppm)(?![\w]))", "\u00a0", t)
    return re.sub(r"(?<=×) (?=\d)", "\u00a0", t)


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
    """Two balanced lines of at most MAXLINE characters (as shown), or None if the cue doesn't fit."""
    if len(cue) <= MAXLINE:
        return cue
    ok = [m.start() for m in re.finditer(r" ", cue) if m.start() <= MAXLINE and len(cue) - m.start() - 1 <= MAXLINE]
    if not ok:
        return None
    i = min(ok, key=lambda i: abs(i - len(cue) / 2))
    return cue[:i] + "\n" + cue[i + 1:]


def too_long(p: str) -> bool:
    s = shown(p)
    return len(s) > MAXCUE or wrap(s) is None


def chunks(text: str) -> list[str]:
    out = []
    for sent in re.split(r"(?<=[.?!])\s+", protect(text)):
        parts = [sent]
        while any(too_long(p) for p in parts):
            parts = [q for p in parts for q in (split_once(p) if too_long(p) else [p])]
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
        t = toks(spoken(c.replace(NB, " ")))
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
    check_show()
    meta = json.loads((OUT / "narration.json").read_text())["passages"]
    tl = {s["id"]: s for s in json.loads((OUT / "timeline.json").read_text())["scenes"]}
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    cues = []
    for s in S.SCENES:
        parts = chunks(s["narration"])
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
        mine = []
        for i, (c, (a, b)) in enumerate(zip(parts, spans)):
            nxt = spans[i + 1][0] if i + 1 < len(spans) else (t_end - t0)
            b = max(b + 0.4, a + 1.0)                          # linger a little,
            if nxt - b < 1.0:                                  # bridge a short gap to the next cue,
                b = nxt - 0.05
            b = min(b, nxt - 0.05)                             # and never run into it
            if mine and mine[-1][1] - mine[-1][0] < MINCUE and wrap(shown(mine[-1][2] + " " + c)):
                pa, _, pc = mine.pop()                         # a cue too short to read joins the next one
                mine.append((pa, t0 + b, pc + " " + c))
            else:
                mine.append((t0 + a, t0 + b, c))
        cues += [(a, b, wrap(shown(c))) for a, b, c in mine]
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
    if sys.argv[1:] == ["check"]:
        check_show()
        print(f"{len(SHOW)} caption forms match their spoken values")
    else:
        main()
