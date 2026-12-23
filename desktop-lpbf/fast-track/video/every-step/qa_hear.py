#!/usr/bin/env python3
"""Hear the narration back (#476): a sample of each chapter's sentences transcribed with faster-whisper (base.en,
int8, CPU) and compared word by word with what was meant, to find names and units Kokoro says badly.

    python qa_hear.py [--per 25] [--root <checkout>]    -> out/narration_check.json (worst first)
    python qa_hear.py --v21 --per 400 --chapters 0,1,7,8  -> out/v2.1/narration_check.json: only the sentences of
                                                            beats marked "v21" (changed or new in v2.1)
"""
import argparse
import difflib
import json
import random
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import es  # noqa: E402


def words(t):
    return re.findall(r"[a-z0-9]+", t.lower())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per", type=int, default=25)
    ap.add_argument("--root")
    ap.add_argument("--v21", action="store_true", help="only beats marked changed or new in v2.1")
    ap.add_argument("--chapters", default="0,1,2,3,4,5,6,7,8")
    a = ap.parse_args()
    root = Path(a.root) if a.root else HERE.parents[3]
    from faster_whisper import WhisperModel
    import soundfile as sf
    from scipy.signal import resample_poly
    model = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=int(__import__("os").environ.get("QA_THREADS", "2")))
    random.seed(476)
    rows = []
    for n in [int(x) for x in a.chapters.split(",")]:
        try:
            story = es.load_story(root, n)
        except FileNotFoundError:
            continue
        ss = [s for b in story["beats"] if b.get("v21") or not a.v21
              for s in es.sentences(b.get("say", "")) if es.tts_path(s).exists()]
        ss = list(dict.fromkeys(ss))
        for s in random.sample(ss, min(a.per, len(ss))):
            y, sr = sf.read(es.tts_path(s), dtype="float32")
            y16 = resample_poly(y, 2, 3).astype(np.float32)          # 24 kHz -> 16 kHz
            segs, _ = model.transcribe(y16, language="en", beam_size=1, vad_filter=False)
            heard = " ".join(x.text for x in segs).strip()
            ratio = difflib.SequenceMatcher(None, words(es.spoken(s)), words(heard)).ratio()
            rows.append({"chapter": n, "ratio": round(ratio, 3), "meant": s, "spoken_as": es.spoken(s),
                         "heard": heard})
    rows.sort(key=lambda r: r["ratio"])
    out = HERE / "out" / ("v2.1" if a.v21 else "")
    out.mkdir(parents=True, exist_ok=True)
    r_ = [r["ratio"] for r in rows]
    summ = {"sentences": len(rows), "median_ratio": float(np.median(r_)) if r_ else None,
            "lowest_ratio": min(r_) if r_ else None, "rows": rows}
    (out / "narration_check.json").write_text(json.dumps(summ, indent=1, ensure_ascii=False))
    print(f"{len(rows)} sentences heard back; median word match {summ['median_ratio']}, lowest {summ['lowest_ratio']}")
    for r in rows[:15]:
        print(f"  ch{r['chapter']} {r['ratio']}: {r['meant'][:90]}\n      heard: {r['heard'][:90]}")


if __name__ == "__main__":
    main()
