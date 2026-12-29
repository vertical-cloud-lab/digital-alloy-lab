"""Transcribe the finished video's narration and compare it, word by word, with the script.

    python -m benchmarks.partial_kgfn.video.transcript_check transcribe build/pkgfn_campaigns.mp4
    python -m benchmarks.partial_kgfn.video.transcript_check compare

``transcribe`` decodes the video's audio track with ffmpeg and runs faster-whisper (``small.en``,
CPU, int8, beam 5) on each narration line separately, cut from the video's audio at the line's
times in ``timeline.json`` (the subtitle times) with 0.15 s either side. Line by line, Whisper
cannot skip or repeat a sentence the way it can over five minutes at once, and a line whose words
fall outside its subtitle times shows up as missing words. Writes ``transcript_whisper.json``.

``compare`` aligns each line's transcript with its subtitle text (difflib over normalized words:
lowercase, no punctuation, numbers as digits, ``%`` as "percent", ``=`` as "equals", the voice's spellings of
CALPHAD and SAAS as the terms) and writes ``transcript_check.md``, with every difference and a
note where the difference is Whisper's rather than the narration's.
"""

from __future__ import annotations

import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TX = HERE / "transcript_whisper.json"
PAD = 0.15
SR = 16000

WORDNUM = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
           "seven": "7", "eight": "8", "nine": "9", "ten": "10", "eleven": "11", "twelve": "12",
           "sixteen": "16", "twenty": "20"}
# the same word, spelled the way the voice says it or the way Whisper writes it
SAME = {"calfad": "calphad", "cal": "calphad", "sas": "saas", "sass": "saas", "bowtorchs": "botorchs",
        "bowtorch": "botorch"}
# differences that are Whisper's, not the narration's (each was checked against the line's audio)
KNOWN = {
    "aligned": "Whisper writes the merged d-d of “aligned draws” as “align” or “a line”",
    "screened": "the -ed of “screened” merges into the next word",
    "2.5": "the voice says “two and a half”, as the script's spoken text has it",
    "1": "the voice says “one dollar” for $1, as the script's spoken text has it",
    "spans": "“spans zero”: the s runs into the z of “zero”, written as “spanned”",
    "pending": "Whisper wrote “MC pending points” as “MC PendingPoints”, one word",
    "points": "“best points so far”: the plural s runs into the s of “so”",
}
# the same for one line only, where the word is too common to explain everywhere
KNOWN_LINE = {
    ("s4_reuse", "a"): "the voice says the short “a” of “for a new powder” (it is in the line's phonemes, "
                       "and Whisper medium.en hears it at 1.52–1.60 s into the line); small.en leaves it out",
}
# the same for a word Whisper heard that the subtitle text leaves out (an insertion)
KNOWN_HEARD = {
    "dollar": "the voice says “one dollar” for $1, as the script's spoken text has it, and Whisper wrote the word out",
}


def words(s: str) -> list[str]:
    s = s.lower().replace("’", "").replace("'", "")  # its and it's sound the same
    s = s.replace("%", " percent").replace("=", " equals ").replace("–", " ").replace("—", " ").replace("-", " ")
    s = re.sub(r"(?<=\d),(?=\d{3})", "", s)          # 6,044 -> 6044
    s = s.replace("$", "")
    s = re.sub(r"[^\w\s.]", " ", s)                   # keep decimal points for now
    s = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", s)         # drop periods that are not decimal points
    return [SAME.get(WORDNUM.get(w, w), WORDNUM.get(w, w)) for w in s.split()]


def transcribe(mp4: Path) -> None:
    import numpy as np
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(mp4), "-vn", "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], check=True, capture_output=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
    tl = json.loads((HERE / "timeline.json").read_text())
    out = {"model": "faster-whisper small.en (int8, beam 5), one narration line at a time", "source": mp4.name,
           "pad_s": PAD, "lines": []}
    for sc in tl["scenes"]:
        for ln in sc["lines"]:
            a, b = int(max(ln["start"] - PAD, 0) * SR), int((ln["end"] + PAD) * SR)
            segs, _ = model.transcribe(audio[a:b], beam_size=5, vad_filter=False, condition_on_previous_text=False)
            text = " ".join(s.text.strip() for s in segs)
            out["lines"].append({"id": ln["id"], "start": ln["start"], "end": ln["end"], "text": text})
            print(f"{ln['id']:>14}: {text}", flush=True)
    TX.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(out['lines'])} lines -> {TX.name}")


def compare() -> int:
    tl = json.loads((HERE / "timeline.json").read_text())
    tx = {ln["id"]: ln for ln in json.loads(TX.read_text())["lines"]}
    src = json.loads(TX.read_text())
    rows, n_words, n_err, unexplained = [], 0, 0, 0
    for sc in tl["scenes"]:
        for ln in sc["lines"]:
            s_w, h_w = words(ln["sub"]), words(tx[ln["id"]]["text"])
            sm = difflib.SequenceMatcher(None, s_w, h_w, autojunk=False)
            diffs, notes = [], []
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == "equal":
                    continue
                n_err += max(i2 - i1, j2 - j1)
                a, b = " ".join(s_w[i1:i2]) or "∅", " ".join(h_w[j1:j2]) or "∅"
                diffs.append(f"{a} → {b}")
                note = next((v for (lid, k), v in KNOWN_LINE.items() if lid == ln["id"] and k in s_w[i1:i2]), None)
                if note is None:
                    note = next((v for k, v in KNOWN.items() if k in s_w[i1:i2]), None)
                if note is None and i1 == i2:
                    note = next((v for k, v in KNOWN_HEARD.items() if k in h_w[j1:j2]), None)
                if note is None:
                    unexplained += 1
                    note = "**to check**"
                notes.append(note)
            n_words += len(s_w)
            rows.append((ln["id"], f"{ln['start']:.1f}–{ln['end']:.1f}", ln["sub"], tx[ln["id"]]["text"],
                         "; ".join(diffs) or "none", "; ".join(dict.fromkeys(notes))))
    acc = 1 - n_err / n_words
    with_diff = sum(r[4] != "none" for r in rows)
    out = ["# Transcript check", "",
           f"The finished video's audio (`{src['source']}`), transcribed by {src['model']}, cut at each line's",
           f"subtitle times with {src['pad_s']} s either side, against the line's subtitle text. Written by",
           "[`transcript_check.py`](transcript_check.py); the raw transcript is",
           "[`transcript_whisper.json`](transcript_whisper.json). Both sides are normalized before the",
           "comparison: lowercase, no punctuation, numbers as digits, `%` as “percent”, `=` as “equals”, and the voice's",
           "spellings of CALPHAD (“cal-fad”) and SAAS (“sass”) as the terms.", "",
           f"**{n_words - n_err} of {n_words} script words heard as written ({acc:.1%}). {with_diff} of {len(rows)} lines "
           f"differ at all; {unexplained} difference(s) not explained in the note column.**", "",
           "| line | time (s) | script (subtitles) | heard | differences (script → heard) | note |",
           "|---|---|---|---|---|---|"]
    for r in rows:
        out.append("| " + " | ".join(c.replace("|", "\\|") for c in r) + " |")
    (HERE / "transcript_check.md").write_text("\n".join(out) + "\n")
    print(f"{n_words - n_err} of {n_words} words ({acc:.1%}); {with_diff} lines differ; {unexplained} unexplained")
    for r in rows:
        if r[4] != "none":
            print(f"  {r[0]}: {r[4]}  [{r[5]}]")
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["transcribe"]:
        transcribe(Path(sys.argv[2]))
    else:
        sys.exit(compare())
