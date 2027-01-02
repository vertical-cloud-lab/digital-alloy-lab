"""Cut the short version (about 1:50) from the finished video, at narration-line boundaries.

    python -m benchmarks.partial_kgfn.video.short_cut          # cut it
    python -m benchmarks.partial_kgfn.video.short_cut check    # transcribe it and compare with the script

Takes whole narration lines from ``build/pkgfn_campaigns.mp4`` (times from ``timeline.json``),
holds a piece's first and last frames for the pauses a cut needs, joins the pieces with a 0.4 s dip
through white like the main video's scene changes (the sound is cut in silence), and writes ``build/pkgfn_campaigns_short.mp4`` and
``subtitles_short.srt`` (the main subtitles' cues inside each piece, re-timed). Nothing is
re-rendered or re-voiced, so every frame and word in the short is one the main video's checks
covered.
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
FPS = 30
XF = 0.4      # the dip through white between pieces (s): the first piece fades out over half, the next fades in over half
# (first line, last line, head, tail, lead, hold): head and tail are the seconds of the main video
# kept before the first line and after the last; lines within a scene are 0.25 s apart, so under
# 0.25 s keeps the neighboring lines' words and captions out. Lead and hold are the seconds the
# piece's first and last frames are held, so each voice starts after the dip and pauses at a cut.
PIECES = [("s0_question", "s0_synthetic", 0.2, 0.24, 0.3, 0.5),   # the question; the functions are synthetic
          ("s4_methods", "s4_343", 0.2, 0.24, 0.2, 0.3),          # pKGFN against EIFN with a new powder each pass,
                                                                   # and against issue 343's own EIFN runs (the audit:
                                                                   # quote both EIFN arms where the 1.5x is quoted)
          ("s4_reuse", "s4_takeaway", 0.1, 0.4, 0.2, 0.9)]        # EIFN that reuses powder (head 0.1: after the
                                                                   # first part's lines have faded in the main video);
                                                                   # it ends on the takeaway, and the description
                                                                   # carries the data and code links


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def parse_srt(path: Path) -> list[tuple[float, float, str]]:
    def ts(x: str) -> float:
        h, m, r = x.strip().split(":")
        s, ms = r.split(",")
        return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
    out = []
    for blk in path.read_text(encoding="utf-8").strip().split("\n\n"):
        lines = blk.split("\n")
        a, b = lines[1].split("-->")
        out.append((ts(a), ts(b), "\n".join(lines[2:])))
    return out


def pieces() -> tuple[list[tuple[float, float, float, float]], list[float], list[float], float, list[str]]:
    """The pieces' (start, end, lead, hold) in the main video, where each piece starts in the short,
    where its main-video time ``start`` lands in the short, the short's length, and its line ids."""
    tl = json.loads((HERE / "timeline.json").read_text())
    order = [ln for sc in tl["scenes"] for ln in sc["lines"]]
    idx = {ln["id"]: i for i, ln in enumerate(order)}
    segs, starts, offs, ids = [], [], [], []
    length = 0.0
    for k, (first, last, head, tail, lead, hold) in enumerate(PIECES):
        # cut on whole frames (inward), so each piece's picture and sound have exactly the same length
        a = math.ceil(max(order[idx[first]]["start"] - head, 0.0) * FPS - 1e-6) / FPS
        b = math.floor(min(order[idx[last]]["end"] + tail, tl["duration"]) * FPS + 1e-6) / FPS
        assert all(abs(v * FPS - round(v * FPS)) < 1e-6 for v in (lead, hold)), "holds must be whole frames"
        prev_end = order[idx[first] - 1]["end"] if idx[first] > 0 else 0.0
        next_start = order[idx[last] + 1]["start"] if idx[last] + 1 < len(order) else tl["duration"]
        assert prev_end < a and b < next_start, f"piece {k} takes in a word of a neighboring line"
        assert tail + hold > XF / 2 + 0.02, "a piece must end with more silence than its fade"
        assert k == 0 or lead + head >= XF / 2 + 0.02, "a voice would start inside the fade"
        start = length
        segs.append((a, b, lead, hold))
        starts.append(start)
        offs.append(start + lead)
        length = start + lead + b - a + hold
        ids += [ln["id"] for ln in order[idx[first]:idx[last] + 1]]
    return segs, starts, offs, length, ids


def check() -> int:
    """Transcribe the short (faster-whisper small.en, word times) and compare it with the script of
    its lines, and measure the sound in each dip between pieces. Writes transcript_check_short.md."""
    import difflib
    import numpy as np
    from faster_whisper import WhisperModel
    from .transcript_check import KNOWN, KNOWN_HEARD, KNOWN_LINE, words
    sr = 16000
    out = BUILD / "pkgfn_campaigns_short.mp4"
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(out), "-vn", "-ac", "1", "-ar", str(sr),
                          "-f", "f32le", "-"], check=True, capture_output=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
    segs, starts, offs, length, ids = pieces()
    # one piece at a time (in one pass over the whole short, Whisper dropped the last words before a join)
    heard = []
    for (a, b, lead, hold), st in zip(segs, starts):
        n = lead + b - a + hold
        segs_w, _ = model.transcribe(audio[int(st * sr):int((st + n) * sr)], beam_size=5, vad_filter=False,
                                     word_timestamps=True, condition_on_previous_text=False)
        heard += [(st + w.start, st + w.end, w.word) for sg in segs_w for w in sg.words]   # tokens keep their spaces
    text = "".join(w for _, _, w in heard).strip()
    sub = {ln["id"]: ln["sub"] for sc in json.loads((HERE / "narration.json").read_text())["scenes"]
           for ln in sc["lines"]}
    line = {ln["id"]: ln for sc in json.loads((HERE / "timeline.json").read_text())["scenes"] for ln in sc["lines"]}
    s_w, h_w = [w for i in ids for w in words(sub[i])], words(text)
    s_id = [i for i in ids for _ in words(sub[i])]      # the line each script word comes from
    sm = difflib.SequenceMatcher(None, s_w, h_w, autojunk=False)
    diffs, n_err, unexplained = [], 0, 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        n_err += max(i2 - i1, j2 - j1)
        note = next((v for (lid, k), v in KNOWN_LINE.items()
                     if any(lid == s_id[i] and k == s_w[i] for i in range(i1, i2))), None)
        if note is None:
            note = next((v for k, v in KNOWN.items() if k in s_w[i1:i2]), None)
        if note is None and i1 == i2:
            note = next((v for k, v in KNOWN_HEARD.items() if k in h_w[j1:j2]), None)
        unexplained += note is None
        diffs.append((" ".join(s_w[i1:i2]) or "∅", " ".join(h_w[j1:j2]) or "∅", note or "**to check**"))

    def level(t0: float, t1: float) -> str:
        x = audio[int(t0 * sr):int(t1 * sr)].astype(np.float64)
        return f"{20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12):.0f} / {20 * np.log10(np.max(np.abs(x)) + 1e-12):.0f}"

    rows = ["# Transcript check of the short version", "",
            f"`{out.name}` ({length:.1f} s), transcribed one piece at a time by faster-whisper small.en (int8,",
            "beam 5, word times), against the subtitle text of the lines it keeps, normalized as in",
            "[`transcript_check.md`](transcript_check.md). Written by [`short_cut.py`](short_cut.py) `check`.", "",
            f"**{len(s_w) - n_err} of {len(s_w)} script words heard as written ({1 - n_err / len(s_w):.1%}); "
            f"{unexplained} difference(s) not explained in the note column.**", "",
            "The sound at each join. The dip is the 0.4 s the picture takes to pass through white; the",
            "sound there should be silence (the voice sits near −17 dBFS RMS). Line times come from",
            "`timeline.json`, moved to the short; Whisper's word times are rougher, and it tends to start",
            "the first word after a silence early.", "",
            "| join | dip in the short (s) | sound in the dip, RMS / peak (dBFS) | line before ends | next line starts | Whisper: last word before, first word after |",
            "|---|---|---|---|---|---|"]
    first_ids = [p[0] for p in PIECES]
    last_ids = [p[1] for p in PIECES]
    for k in range(1, len(segs)):
        d0, d1 = starts[k] - XF / 2, starts[k] + XF / 2
        end_prev = offs[k - 1] + line[last_ids[k - 1]]["end"] - segs[k - 1][0]
        start_next = offs[k] + line[first_ids[k]]["start"] - segs[k][0]
        before = max((h for h in heard if h[1] <= (d0 + d1) / 2), key=lambda h: h[1])
        after = min((h for h in heard if h[1] > (d0 + d1) / 2), key=lambda h: h[0])
        rows.append(f"| {k} | {d0:.2f}–{d1:.2f} | {level(d0, d1)} | {end_prev:.2f} | {start_next:.2f} | "
                    f"“{before[2].strip()}” ends {before[1]:.2f}; “{after[2].strip()}” starts {after[0]:.2f} |")
    # Sync: each piece's sound and picture against the main video at the same moment. The sound
    # offset is found by cross-correlating 1 s of audio; the picture, by comparing the frame with
    # the main video's frames up to 3 frames either side.
    main = BUILD / "pkgfn_campaigns.mp4"
    rawm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(main), "-vn", "-ac", "1", "-ar", str(sr),
                           "-f", "f32le", "-"], check=True, capture_output=True).stdout
    am = np.frombuffer(rawm, dtype=np.float32).astype(np.float64)

    def lag_ms(ts: float, tm: float, w: float = 1.0, search: float = 0.3) -> float:
        x = audio[int(ts * sr):int((ts + w) * sr)].astype(np.float64)

        def corr(d: int) -> float:
            y = am[int(tm * sr) + d:int(tm * sr) + d + len(x)]
            return float(np.dot(x, y) / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-12))
        return 1000 * max(range(-int(search * sr), int(search * sr) + 1, sr // 1000), key=corr) / sr

    def frame(path: Path, t: float) -> np.ndarray:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.4f}", "-i", str(path), "-frames:v", "1",
                              "-vf", "scale=480:270", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                             check=True, capture_output=True).stdout
        return np.frombuffer(raw, np.uint8).astype(np.float64)

    rows += ["", "Sound and picture against the main video at the same moment, 1 s into each piece's",
             "voice and 1 s before its end:", "",
             "| piece | short (s) | main (s) | sound offset (ms) | picture: best-matching main frame | mean difference there (of 255) |",
             "|---|---|---|---|---|---|"]
    n_off = 0
    for k, ((a, b, lead, hold), off) in enumerate(zip(segs, offs)):
        for ts in (off + 1.0, off + (b - a) - 1.0):
            tm = a + ts - off
            lag = lag_ms(ts, tm)
            fs = frame(out, ts)
            dif = {j: float(np.mean(np.abs(fs - frame(main, tm + j / 30)))) for j in range(-3, 4)}
            j = min(dif, key=lambda q: (round(dif[q], 1), abs(q)))
            n_off += abs(lag) > 25 or abs(j) > 1
            rows.append(f"| {k + 1} | {ts:.2f} | {tm:.2f} | {lag:+.0f} | {'same frame' if j == 0 else f'{j:+d} frames'} | "
                        f"{dif[j]:.1f} |")
    rows += ["", f"**{n_off} of {2 * len(segs)} checks out of step** (more than 25 ms of sound, or more than one",
             "frame of picture: a cut lands on the frame nearest its time, so one frame either way is expected).",
             "", "| script → heard | note |", "|---|---|"]
    rows += [f"| {a} → {b} | {note} |" for a, b, note in diffs] or ["| none | |"]
    rows += ["", "Heard:", "", "> " + text]
    (HERE / "transcript_check_short.md").write_text("\n".join(rows) + "\n")
    print(f"{len(s_w) - n_err} of {len(s_w)} words; {unexplained} unexplained")
    for a, b, note in diffs:
        print(f"  {a} -> {b}  [{note}]")
    print("\n".join(r for r in rows if r[:4] in ("| 1 ", "| 2 ", "| 3 ", "| 4 ") or "out of step" in r))
    return 0


def main() -> None:
    segs, starts, offs, length, _ = pieces()
    src = BUILD / "pkgfn_campaigns.mp4"
    out = BUILD / "pkgfn_campaigns_short.mp4"
    # Each piece fades in from white and out to white over half the dip (the last one fades out over
    # the whole dip), and the pieces are joined end to end, so a join is a symmetric dip through white.
    # (xfade's fadewhite is lopsided: the outgoing piece turns white in a fifth of the transition.)
    # The sound is cut in the silences either side, never faded.
    f = []
    for k, (a, b, lead, hold) in enumerate(segs):
        n = lead + b - a + hold
        pad = [f"start_mode=clone:start_duration={lead:.3f}"] if lead > 0 else []
        pad += [f"stop_mode=clone:stop_duration={hold:.3f}"] if hold > 0 else []
        fo = XF if k == len(segs) - 1 else XF / 2
        f.append(f"[0:v]trim=start={a - 0.5 / FPS:.4f}:end={b - 0.5 / FPS:.4f},setpts=PTS-STARTPTS"
                 + (",tpad=" + ":".join(pad) if pad else "")
                 + f",fade=t=in:st=0:d={XF / 2:.3f}:color=white,fade=t=out:st={n - fo:.3f}:d={fo:.3f}:color=white[v{k}]")
        # asetpts=N/SR/TB after adelay: adelay leaves time stamps that atrim's end misreads, which
        # cut each delayed piece 0.157 s short and pulled the next voice into the dip
        f.append(f"[0:a]atrim=start={a:.6f}:end={b:.6f},asetpts=PTS-STARTPTS,"
                 + (f"adelay=delays={round(lead * 1000)}:all=1," if lead > 0 else "")
                 + f"asetpts=N/SR/TB,apad=whole_dur={n:.3f},atrim=end={n:.3f}[a{k}]")
    f.append("".join(f"[v{k}][a{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[vout][aout]")
    vprev = "vout"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-filter_complex", ";".join(f),
                    "-map", f"[{vprev}]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", str(out.with_suffix(".nosubs.mp4"))], check=True)
    # subtitles: the main cues inside each piece, shifted to the piece's place in the short
    cues = []
    for (a, b, _, _), off in zip(segs, offs):
        for c0, c1, txt in parse_srt(HERE / "subtitles.srt"):
            if c0 >= a - 1e-3 and c1 <= b + 1e-3:
                cues.append((c0 - a + off, c1 - a + off, txt))
    srt = HERE / "subtitles_short.srt"
    srt.write_text("\n".join(f"{i}\n{srt_time(x)} --> {srt_time(y)}\n{t}\n" for i, (x, y, t) in enumerate(cues, 1)))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(out.with_suffix(".nosubs.mp4")), "-i", str(srt),
                    "-map", "0:v", "-map", "0:a", "-map", "1:s", "-c", "copy", "-c:s", "mov_text",
                    "-metadata:s:s:0", "language=eng", "-movflags", "+faststart", str(out)], check=True)
    out.with_suffix(".nosubs.mp4").unlink()
    print(f"{len(segs)} pieces, {length:.1f} s, {len(cues)} cues -> {out.name}")
    for (a, b, lead, hold), st in zip(segs, starts):
        print(f"  main {a:7.2f}-{b:7.2f} s (held {lead:.1f} s before, {hold:.1f} s after)"
              f"  ->  short {st:6.2f}-{st + lead + b - a + hold:6.2f} s")


if __name__ == "__main__":
    import sys
    sys.exit(check()) if sys.argv[1:2] == ["check"] else main()
