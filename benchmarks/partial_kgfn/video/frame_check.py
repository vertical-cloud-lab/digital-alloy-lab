"""Check every text drawn in the video for overlaps and for running off the frame.

    python -m benchmarks.partial_kgfn.video.frame_check            # all scenes, a frame every 0.2 s
    python -m benchmarks.partial_kgfn.video.frame_check s4 --step 0.1

Draws each scene with ``render.py`` at a frame every ``--step`` seconds, records the box of every
text matplotlib actually draws (visible, not empty, at least 30% opaque, outside the white dips at
scene changes), and checks each box against the 1920x1080 frame and against every other box.
Boxes are matplotlib's line boxes, which include the font's full ascent and descent, so two lines
stacked at body spacing can touch by a few pixels while their letters stay apart. A pair that
overlaps by at most 8 px vertically, between two lines stacked one above the other, is listed as
"line boxes touch"; anything else is an overlap to fix. Two texts on the same line with less than
20 px between them are listed as "too close", also to fix. Writes ``frame_check.md`` with the
results and the record of the visual check below (frames from the finished MP4s, looked at by eye).
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.text as mtext  # noqa: E402

from benchmarks.partial_kgfn.video import render as R  # noqa: E402

TOUCH_PX = 8
GAP_PX = 20      # least space between two texts side by side on one line
# what was looked at by eye, from the finished files (update when the video changes)
VISUAL = """\
## Visual check, from the finished files

Frames were cut from the finished `pkgfn_campaigns.mp4` with ffmpeg: one every 4 s from 1 s
(96 frames), one 0.6 s either side of each of the 7 scene changes, and the last frame, 111 in all,
looked at as 3x3 contact sheets and, where anything looked close, at full size. After each fix
below, the frames of the scenes it touched were cut again from the new file and looked at. The
short version was checked the same way: one frame every 4 s from 1 s, one 0.3 s either side of each
of its 2 joins, and two in its closing fade (34 frames).

- No text overlaps another text, a curve or a box, and no text is cut off at the frame's edges.
- Problems found and fixed (December 29):
  - Scene 5: the gray line under the 99% ("97–99% with a full search (rough estimate)") ran into
    the regret panel's 10⁻³ tick label and was on screen for only about a second. It now reads
    "Roughly 97–99% with a full search", ends well left of the panel, and comes in 1.2 s after the
    99% (about 7 s on screen). The composition grid now fades out before the 48-run summary fades
    in, instead of crossfading in place.
  - Scene 4: the card's outline stayed about 0.35 s after its text had faded, an empty box that
    showed in the short just after its second join. The box now fades with its text.
  - Scene 5: the label "best starting powder, re-tuned" ended 1 px from its value "≤ 0.4". The
    automated check above missed it (it counted only overlaps of more than 2 px), so it now also
    flags two texts side by side with less than 20 px between them. The label now reads "best
    starting powder, tuned".
  - The short's second join: the notes and card of the first part of scene 4 (issue 343's runs,
    the melt-pool counts) were still fading out for about 0.7 s after the dip, though the short
    leaves those lines out. In the main video they now fade as the line before ends, and the short's
    piece starts 0.1 s later in the main video, after they are gone.
- After the second claims review, scenes 4 to 6 were rendered again (scenes 0 to 3 and 7 are the
  same files) and their frames, and every frame of the new short, were cut and looked at: the new
  texts (scene 4's 1.54× and "borderline", scene 5's "All 48 runs" block and "scored at 24", scene
  6's "(LPBF network)") fit, touch nothing, and the short's new ending fades out on the takeaway.
"""


DRAWN: list[tuple] = []
_orig_draw = mtext.Text.draw


def _draw(self, renderer):
    _orig_draw(self, renderer)
    s = self.get_text()
    a = self.get_alpha()
    a = 1.0 if a is None else a
    if not self.get_visible() or not s.strip() or a < 0.3:
        return
    bb = self.get_window_extent(renderer)
    DRAWN.append((s.replace("\n", " / ").replace("$", ""), id(self), bb.x0, bb.y0, bb.x1, bb.y1))


def check_scene(sid: str, cues: R.Cues, data: dict, step: float) -> dict:
    sc = R.SCENES[sid](cues, data)
    T = sc.q.T
    pairs, offs, n = defaultdict(list), defaultdict(list), 0
    for k in range(int(T / step) + 1):
        t = min(k * step, T - 1 / R.FPS)
        DRAWN.clear()
        sc.draw(t)
        sc.cv.fig.canvas.draw()
        if sc.cv.fade.get_alpha() > 0.5:
            continue
        n += 1
        for s, _, x0, y0, x1, y1 in DRAWN:
            if x0 < -1 or y0 < -1 or x1 > R.W + 1 or y1 > R.H + 1:
                offs[s].append(t)
        for i in range(len(DRAWN)):
            for j in range(i + 1, len(DRAWN)):
                p, q = DRAWN[i], DRAWN[j]
                if p[1] == q[1]:
                    continue
                w = min(p[4], q[4]) - max(p[2], q[2])
                h = min(p[5], q[5]) - max(p[3], q[3])
                if w > 2 and h > 2:
                    stacked = abs((p[3] + p[5]) - (q[3] + q[5])) / 2 > 20
                    kind = "line boxes touch" if (h <= TOUCH_PX and stacked) else "overlap"
                    pairs[(*sorted((p[0], q[0])), kind)].append((t, h))
                elif h > 0.5 * min(p[5] - p[3], q[5] - q[3]) and -w < GAP_PX:
                    pairs[(*sorted((p[0], q[0])), "too close")].append((t, -w))
    R.plt.close(sc.cv.fig)
    return {"T": T, "frames": n, "pairs": pairs, "offs": offs}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("scenes", nargs="*", default=list(R.SCENES))
    ap.add_argument("--step", type=float, default=0.2)
    a = ap.parse_args()
    mtext.Text.draw = _draw
    data = json.loads((R.HERE / "data" / "video_data.json").read_text())
    tl = json.loads((R.HERE / "timeline.json").read_text())
    by_id = {s["id"]: s for s in tl["scenes"]}
    rows, detail, bad = [], [], 0
    for sid in a.scenes:
        r = check_scene(sid, R.Cues(by_id[sid]), data, a.step)
        n_touch = sum(k[2] == "line boxes touch" for k in r["pairs"])
        n_over = sum(k[2] != "line boxes touch" for k in r["pairs"])
        bad += n_over + len(r["offs"])
        rows.append(f"| {sid} | {r['T']:.1f} | {r['frames']} | {len(r['offs'])} | {n_over} | {n_touch} |")
        for (p, q, kind), v in sorted(r["pairs"].items(), key=lambda kv: kv[1][0][0]):
            detail.append(f"| {sid} | {v[0][0]:.1f}–{v[-1][0]:.1f} | {kind} | {max(h for _, h in v):.0f} | "
                          f"{p.replace('|', '/')} | {q.replace('|', '/')} |" if kind != "too close" else
                          f"| {sid} | {v[0][0]:.1f}–{v[-1][0]:.1f} | {kind} | {min(g for _, g in v):.0f} | "
                          f"{p.replace('|', '/')} | {q.replace('|', '/')} |")
        for s, ts in r["offs"].items():
            detail.append(f"| {sid} | {ts[0]:.1f}–{ts[-1]:.1f} | off the frame | | {s} | |")
        print(f"{sid}: {r['frames']} frames, {len(r['offs'])} off the frame, {n_over} overlaps, "
              f"{n_touch} touching line boxes", flush=True)
    out = ["# Frame check", "",
           "Written by [`frame_check.py`](frame_check.py). Every text the renderer draws, in a frame every "
           f"{a.step} s of every scene (outside the white dips at scene changes), checked against the "
           "1920x1080 frame and against every other text drawn in the same frame. Line boxes include "
           "the font's full ascent and descent, so lines stacked at body spacing can touch by a few "
           f"pixels with their letters apart: those (at most {TOUCH_PX} px, one line above the other) are "
           "listed as \"line boxes touch\" and were looked at on stills. Two texts side by side on one line "
           f"with less than {GAP_PX} px between them count as \"too close\", and as a problem.", "",
           f"**{bad} overlap(s) or text(s) off the frame.**", "",
           "| scene | length (s) | frames checked | texts off the frame | overlaps or too close | line boxes touch |",
           "|---|---|---|---|---|---|", *rows, ""]
    if detail:
        out += ["Every pair flagged, with the time range in the scene (s) and the largest vertical overlap (px; "
                "for \"too close\", the smallest gap between them):", "",
                "| scene | time in scene (s) | kind | px | text | text |", "|---|---|---|---|---|---|", *detail, ""]
    out += [VISUAL]
    (R.HERE / "frame_check.md").write_text("\n".join(out))
    print(f"{bad} overlap(s) or off-frame text(s); wrote frame_check.md")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
