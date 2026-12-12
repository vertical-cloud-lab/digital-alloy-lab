"""Checks on the finished MP4 itself (PR 294): what the file is, how loud it is, black stretches, and the whole
narration track heard back end to end.

    /tmp/venv/bin/python final_checks.py [/tmp/dv/out/decision.mp4]      # out/final_checks.json

- ffprobe: container, streams, length.
- ffmpeg ebur128: integrated loudness (the mix aims at -16 LUFS) and the true peak (the limiter's ceiling is about
  -1.5 dBFS at the samples, so the true peak should stay under 0).
- ffmpeg blackdetect: any stretch of 0.3 s or more that is black.
- faster-whisper (base.en) on the file's whole audio track, compared word by word with every passage of story.py in
  order. narrate.py's own check hears each passage alone; this one also catches a passage that is cut off, missing,
  out of order or spoken over another one in the mix.
"""
from __future__ import annotations

import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"


def probe(mp4: str) -> dict:
    j = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size,bit_rate:stream=codec_type,codec_name,profile,width,height,r_frame_rate,pix_fmt,"
         "sample_rate,channels", "-of", "json", mp4], capture_output=True, text=True, check=True).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = next(s for s in j["streams"] if s["codec_type"] == "audio")
    return {"seconds": round(float(j["format"]["duration"]), 2), "bytes": int(j["format"]["size"]),
            "video": f"{v['codec_name']} {v.get('profile', '')}, {v['width']} x {v['height']}, {v['r_frame_rate']} fps, "
                     f"{v['pix_fmt']}",
            "audio": f"{a['codec_name']} {a.get('profile', '')}, {a['sample_rate']} Hz, {a['channels']} channel"}


def loudness(mp4: str) -> dict:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-map", "0:a", "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = err[err.rfind("Summary:"):]
    f = lambda pat: float(re.search(pat, tail).group(1))
    return {"integrated_lufs": f(r"I:\s+(-?[\d.]+) LUFS"), "range_lu": f(r"LRA:\s+(-?[\d.]+) LU"),
            "true_peak_dbfs": f(r"Peak:\s+(-?[\d.]+) dBFS")}


def black(mp4: str) -> list:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-map", "0:v", "-vf",
                          "blackdetect=d=0.3:pix_th=0.10", "-an", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return [{"start": float(a), "end": float(b)} for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)]


def heard_back(mp4: str) -> dict:
    import numpy as np
    import soundfile as sf
    from faster_whisper import WhisperModel
    import narrate as N
    wav = "/tmp/dv/final16k.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-map", "0:a", "-ac", "1", "-ar", "16000", wav], check=True)
    y, sr = sf.read(wav, dtype="float32")
    segs = list(WhisperModel("base.en", device="cpu", compute_type="int8").transcribe(y, beam_size=1, vad_filter=True)[0])
    heard = " ".join(s.text.strip() for s in segs)
    norm = lambda s: re.sub(r"[^a-z0-9 ]+", " ", s.lower()).split()
    a = norm(" ".join(N.spoken(t) for _, _, t in N.all_passages()))
    b = norm(heard)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    ops = [(" ".join(a[i1:i2]), " ".join(b[j1:j2])) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal"]
    return {"words_meant": len(a), "words_heard": len(b), "match": round(sm.ratio(), 4), "differences": len(ops),
            "differences_of_4_words_or_more": [{"meant": s, "heard": h} for s, h in ops
                                               if len(s.split()) >= 4 or len(h.split()) >= 4],
            "last_speech_ends_s": round(segs[-1].end, 1), "track_s": round(len(y) / sr, 1)}


def main():
    mp4 = sys.argv[1] if len(sys.argv) > 1 else "/tmp/dv/out/decision.mp4"
    out = {"file": Path(mp4).name, **probe(mp4), "loudness": loudness(mp4), "black_stretches": black(mp4),
           "heard_back": heard_back(mp4)}
    OUT.mkdir(exist_ok=True)
    (OUT / "final_checks.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
