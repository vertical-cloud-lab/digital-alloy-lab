"""Cut the short version (about 90 s) from the finished video, at narration-line boundaries.

    python -m benchmarks.partial_kgfn.video.short_cut

Takes whole narration lines from ``build/pkgfn_campaigns.mp4`` (times from ``timeline.json``),
holds a piece's first and last frames for the pauses a cut needs, joins the pieces with a 0.4 s dip
through white like the main video's scene changes (the sound is cut in silence), and writes ``build/pkgfn_campaigns_short.mp4`` and
``subtitles_short.srt`` (the main subtitles' cues inside each piece, re-timed). Nothing is
re-rendered or re-voiced, so every frame and word in the short is one the main video's checks
covered.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
XF = 0.4      # the dip through white between pieces (s)
# (first line, last line, head, tail, lead, hold): head and tail are the seconds of the main video
# kept before the first line and after the last; lines within a scene are 0.25 s apart, so under
# 0.25 s keeps the neighboring lines' words and captions out. Lead and hold are the seconds the
# piece's first and last frames are held, so each voice starts after the dip and pauses at a cut.
PIECES = [("s0_question", "s0_synthetic", 0.2, 0.24, 0.3, 0.5),   # the question; the functions are synthetic
          ("s1_calphad", "s1_full", 0.2, 0.24, 0.2, 0.3),         # the steps and their costs; a full pass
          ("s4_methods", "s4_60", 0.2, 0.5, 0.2, 0.0),            # pKGFN against EIFN on 48 seeds, and what did not hold
          ("s7_end", "s7_end", 0.2, 0.9, 0.2, 0.0)]               # where the data and code are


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


def main() -> None:
    tl = json.loads((HERE / "timeline.json").read_text())
    order = [ln for sc in tl["scenes"] for ln in sc["lines"]]
    line = {ln["id"]: ln for ln in order}
    idx = {ln["id"]: i for i, ln in enumerate(order)}
    total = tl["duration"]
    segs = []   # (start, end, frame held before, frame held after) in the main video
    for k, (first, last, head, tail, lead, hold) in enumerate(PIECES):
        a = max(line[first]["start"] - head, 0.0)
        b = min(line[last]["end"] + tail, total)
        prev_end = order[idx[first] - 1]["end"] if idx[first] > 0 else 0.0
        next_start = order[idx[last] + 1]["start"] if idx[last] + 1 < len(order) else total
        assert prev_end < a and b < next_start, f"piece {k} takes in a word of a neighboring line"
        assert tail + hold > XF + 0.02, "a piece must end with more silence than the dip"
        assert k == 0 or lead + head >= XF, "a voice would start before the dip ends"
        segs.append((a, b, lead, hold))
    src = BUILD / "pkgfn_campaigns.mp4"
    out = BUILD / "pkgfn_campaigns_short.mp4"
    # The pictures dip through white; the sound is cut, not crossfaded: every piece but the last
    # drops its final XF seconds, which are silence, so no word is faded and the sound stays in step.
    f, offs = [], []
    for k, (a, b, lead, hold) in enumerate(segs):
        n = lead + b - a + hold
        pad = [f"start_mode=clone:start_duration={lead:.3f}"] if lead > 0 else []
        pad += [f"stop_mode=clone:stop_duration={hold:.3f}"] if hold > 0 else []
        f.append(f"[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS"
                 + (",tpad=" + ":".join(pad) if pad else "") + f"[v{k}]")
        keep = n - XF if k < len(segs) - 1 else n
        f.append(f"[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,"
                 + (f"adelay=delays={round(lead * 1000)}:all=1," if lead > 0 else "")
                 + f"apad=whole_dur={keep:.3f},atrim=end={keep:.3f}[a{k}]")
    # offs: where each piece's frame at main-video time a lands in the short (after its lead)
    vprev = "v0"
    length = segs[0][2] + segs[0][1] - segs[0][0] + segs[0][3]
    offs.append(segs[0][2])
    for k in range(1, len(segs)):
        off = length - XF
        offs.append(off + segs[k][2])
        f.append(f"[{vprev}][v{k}]xfade=transition=fadewhite:duration={XF}:offset={off:.3f}[vx{k}]")
        vprev = f"vx{k}"
        length = off + segs[k][2] + segs[k][1] - segs[k][0] + segs[k][3]
    f.append("".join(f"[a{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[aout]")
    aprev = "aout"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-filter_complex", ";".join(f),
                    "-map", f"[{vprev}]", "-map", f"[{aprev}]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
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
    for (a, b, lead, hold), off in zip(segs, offs):
        print(f"  main {a:7.2f}-{b:7.2f} s (held {lead:.1f} s before, {hold:.1f} s after)  ->  short {off:6.2f}-{off + b - a:6.2f} s")


if __name__ == "__main__":
    main()
