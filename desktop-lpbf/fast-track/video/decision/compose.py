"""Compose the decision video: slides (slides.py) held for as long as their narration (narrate.py) takes, animation
clips (anim/) played step by step with each step's sentence, one H.264 + AAC MP4 at 1920 x 1080, 30 fps.

    /tmp/venv/bin/python compose.py plan            # out/timeline.json, out/chapters.txt, out/storyboard.md
    /tmp/venv/bin/python compose.py slides          # /tmp/dv/slides/<id>[-bN].png for every slide and beat
    /tmp/venv/bin/python compose.py video [--draft] # /tmp/dv/out/decision[-draft].mp4 (+ narration.wav)

Timing: a slide lasts LEAD + its passages (GAP between them) + TAIL. A slide with beats shows beat k from the start of
passage k. An animation clip plays at its own speed; each step's passage starts with the step, and if the passage
outlasts the step the clip holds on the step's last frame until the sentence ends (so nothing is spoken over the next
part going in). Where a passage has not been synthesized yet, its length is estimated from its word count (drafts).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import narrate as N
import slides as S
import theme as T

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SCR = Path(os.environ.get("DV_SCRATCH", "/tmp/dv"))
ANIM = SCR / "anim"                       # <clip>.mp4 from anim/, with anim/out/<clip>.json beside the code
LEAD, GAP, TAIL = 0.45, 0.32, 0.65        # s: before the first passage, between passages, after the last
XFADE = 8                                 # frames of cross-fade from one slide to the next
WPS = 2.55                                # words per second, for a passage that has no audio yet
STEP_LEAD, STEP_TAIL = 0.15, 0.35         # s: a step's sentence starts this long after the step; and ends before the next
CAPTION_GAP = 1.0                         # s: a step's caption leaves when the next step is further off than this


def pdur(text: str) -> tuple[float, bool]:
    d = N.duration(text)
    return (d, True) if d is not None else (max(1.2, len(N.spoken(text).split()) / WPS), False)


def clip_info(name: str) -> dict | None:
    j = HERE / "anim" / "out" / f"{name}.json"
    mp4 = ANIM / f"{name}.mp4"
    done = ANIM / f"{name}.DONE"                # anim.py writes it after the last frame: no half-written clip
    if not (j.exists() and mp4.exists() and done.exists()) or done.stat().st_mtime < mp4.stat().st_mtime - 5:
        return None
    info = json.loads(j.read_text())
    info["mp4"] = str(mp4)
    return info


def plan() -> dict:
    """The whole video's timeline: every slide's start and length, where each passage is spoken, each clip's schedule."""
    import story
    t = 0.0
    segs = []
    for s in story.slides():
        ps = story.passages(s)
        seg = {"id": s["id"], "chapter": s["chapter"], "title": s["title"], "kind": s["kind"], "start": t,
               "passages": [], "beats": [], "estimated": False}
        if s["kind"] == "clip":
            info = clip_info(s["spec"]["clip"])
            seg["clip"] = s["spec"]["clip"]
            seg["clip_ready"] = info is not None
            steps = (info or {}).get("steps", [])
            if steps and steps[0].get("t_start", 0.0) > story.LEAD_IN:      # the lead-in: no caption, its own passage
                steps = [{"id": "@start", "label": "", "t_start": 0.0}] + steps
            clip_len = (info or {}).get("frames", 0) / T.FPS if info else float(s["spec"].get("placeholder_s", 12.0))
            sched = []                                  # (wall_t0, clip_t0, clip_t1, hold_s, label)
            wall = LEAD
            by_step = {p.get("step"): p for p in ps if p.get("step") is not None}
            intro = [p for p in ps if p.get("step") is None]
            hold0 = 0.0
            for p in intro:                             # spoken over the clip's first frame, before anything moves
                d, real = pdur(p["text"])
                seg["estimated"] |= not real
                seg["passages"].append({"text": p["text"], "at": wall, "dur": d})
                wall += d + GAP
                hold0 = wall - LEAD
            if hold0:
                sched.append({"wall": LEAD, "c0": 0.0, "c1": 0.0, "hold": hold0, "label": s["spec"].get("sub", "")})
            bounds = [st["t_start"] for st in steps] + [clip_len]
            if not steps:
                bounds = [0.0, clip_len]
            c_prev = 0.0
            for k in range(len(bounds) - 1):
                st = steps[k] if steps else {"id": "all", "label": s["spec"].get("sub", "")}
                c0, c1 = (c_prev if k else 0.0), bounds[k + 1]
                p = by_step.get(st.get("id")) or by_step.get(k)
                play = c1 - c0
                hold = 0.0
                if p:
                    d, real = pdur(p["text"])
                    seg["estimated"] |= not real
                    at = wall + (st.get("t_start", c0) - c0 if steps else 0.0) + STEP_LEAD
                    seg["passages"].append({"text": p["text"], "at": at, "dur": d})
                    hold = max(0.0, (at + d + STEP_TAIL) - (wall + play))
                label = s["spec"].get("captions", {}).get(st.get("id"), st.get("label", ""))
                entry = {"wall": wall, "c0": c0, "c1": c1, "hold": hold, "label": label,
                         "section": bool(st.get("section"))}
                t_end = st.get("t_end")
                if entry["label"] and t_end is not None and t_end > c0 and c1 - t_end > CAPTION_GAP:
                    # the step is over well before the next one starts (a camera move, or the clip's closing
                    # shots): its caption goes with it, and the hold stays at the end
                    sched.append(dict(entry, c1=t_end, hold=0.0))
                    entry = dict(entry, wall=wall + (t_end - c0), c0=t_end, label="", section=False)
                sched.append(entry)
                wall += play + hold
                c_prev = c1
            seg["schedule"] = sched
            seg["dur"] = wall + TAIL
        else:
            w = LEAD
            for k, p in enumerate(ps):
                d, real = pdur(p["text"])
                seg["estimated"] |= not real
                seg["passages"].append({"text": p["text"], "at": w, "dur": d})
                if k < len(s.get("beats", [])) + 1:
                    seg["beats"].append(w if k else 0.0)
                w += d + GAP
            seg["dur"] = (max(float(s.get("min_s", 3.0)), w - GAP + float(s.get("tail", TAIL))) if ps
                          else float(s.get("min_s", 3.0)))     # "tail": a slide's own hold after its last word
        seg["dur"] = round(seg["dur"] * T.FPS) / T.FPS
        t += seg["dur"]
        segs.append(seg)
    total = t
    chapters = []
    for seg in segs:
        if not chapters or chapters[-1]["key"] != seg["chapter"]:
            chapters.append({"key": seg["chapter"], "title": dict(story.CHAPTERS)[seg["chapter"]], "start": seg["start"]})
    return {"total": total, "fps": T.FPS, "segments": segs, "chapters": chapters,
            "estimated": [s["id"] for s in segs if s["estimated"]]}


def mmss(t: float) -> str:
    t = int(t)                                           # YouTube chapters: whole seconds, rounded down
    return f"{t // 60}:{t % 60:02d}"


def cmd_plan():
    import story
    tl = plan()
    OUT.mkdir(exist_ok=True)
    (OUT / "timeline.json").write_text(json.dumps(tl, indent=1))
    (OUT / "chapters.txt").write_text("".join(f"{mmss(c['start'])} {c['title']}\n" for c in tl["chapters"]))
    lines = ["# Storyboard\n", f"Generated by `compose.py plan` from `story.py`. {len(tl['segments'])} slides, "
             f"{mmss(tl['total'])} in all" + (" (some lengths estimated from word counts)" if tl["estimated"] else "")
             + ".\n", "| Start | Slide | Kind | Title (the slide's message) | Narration |", "|---|---|---|---|---|"]
    by_id = {s["id"]: s for s in story.slides()}
    last = None
    for seg in tl["segments"]:
        if seg["chapter"] != last:
            last = seg["chapter"]
            lines.append(f"| **{mmss(seg['start'])}** | | | **{dict(story.CHAPTERS)[last]}** | |")
        s = by_id[seg["id"]]
        title = s["title"] or s.get("spec", {}).get("big", "")
        narr = " / ".join(p["text"] for p in seg["passages"])
        lines.append(f"| {mmss(seg['start'])} | `{seg['id']}` | {seg['kind']} | {title} | {narr} |")
    (OUT / "storyboard.md").write_text("\n".join(lines) + "\n")
    words = sum(len(p["text"].split()) for s in tl["segments"] for p in s["passages"])
    print(f"{len(tl['segments'])} slides, {words} words, {tl['total']:.1f} s ({mmss(tl['total'])}); "
          f"{len(tl['estimated'])} slides with estimated passage lengths")
    for c in tl["chapters"]:
        print(f"  {mmss(c['start'])} {c['title']}")
    return tl


def slide_pngs(tl: dict) -> dict:
    """Render every slide (and beat) once, with the progress bar at the slide's start. {id: [paths]}"""
    import story
    S.TEXT_LOG.clear()
    out = {}
    d = SCR / "slides"
    d.mkdir(parents=True, exist_ok=True)
    ticks = [c["start"] / tl["total"] for c in tl["chapters"][1:]]
    seg_by = {s["id"]: s for s in tl["segments"]}
    for s in story.slides():
        seg = seg_by[s["id"]]
        prog = seg["start"] / tl["total"]
        paths = []
        variants = [None] + list(s.get("beats", []))
        if s["kind"] == "clip":
            variants = [{"sub": sc["label"] + ("  ·  section view" if sc.get("section") else "")} if sc["label"] else None
                        for sc in seg["schedule"]] or [None]
        for k, b in enumerate(variants):
            p = d / f"{s['id']}-b{k}.png"
            S.save(S.render(s, progress=prog, ticks=ticks, beat=b), p)
            paths.append(str(p))
        out[s["id"]] = paths
    (OUT / "text_sizes.json").write_text(json.dumps(
        {"floor_body_px": T.MIN_BODY_PX, "floor_title_px": T.MIN_TITLE_PX,
         "smallest_body_px": min(r["px"] for r in S.TEXT_LOG if r["role"] == "body"),
         "smallest_title_px": min(r["px"] for r in S.TEXT_LOG if r["role"] == "title"),
         "smallest_body_pt": min(r["pt"] for r in S.TEXT_LOG if r["role"] == "body"),
         "smallest_title_pt": min(r["pt"] for r in S.TEXT_LOG if r["role"] == "title"),
         "strings": len(S.TEXT_LOG)}, indent=1))
    return out


def cmd_slides():
    tl = cmd_plan()
    out = slide_pngs(tl)
    print(sum(len(v) for v in out.values()), "slide images in", SCR / "slides")


class ClipReader:
    """Frames of a clip, in order, decoded by ffmpeg to RGB."""

    def __init__(self, path, w=T.PIC_W, h=T.PIC_H):
        self.w, self.h = w, h
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24",
                                   "-vf", f"scale={w}:{h}", "-"], stdout=subprocess.PIPE)
        self.i = -1
        self.cur = None

    def frame(self, i: int) -> np.ndarray:
        while self.i < i:
            buf = self.p.stdout.read(self.w * self.h * 3)
            if len(buf) < self.w * self.h * 3:
                break                                        # past the end: keep the last frame
            self.cur = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
            self.i += 1
        return self.cur

    def close(self):
        self.p.stdout.close()
        self.p.kill()


def audio_track(tl: dict) -> np.ndarray:
    n = int(round(tl["total"] * N.SR)) + N.SR
    y = np.zeros(n, np.float32)
    for seg in tl["segments"]:
        for p in seg["passages"]:
            if N.duration(p["text"]) is None:
                continue
            a, _ = N.synth(p["text"])
            i = int(round((seg["start"] + p["at"]) * N.SR))
            y[i:i + len(a)] += a[: max(0, n - i)]
    try:
        import pyloudnorm as pyln
        meter = pyln.Meter(N.SR)
        loud = meter.integrated_loudness(y.astype(np.float64))
        if np.isfinite(loud):
            y = pyln.normalize.loudness(y.astype(np.float64), loud, -16.0).astype(np.float32)
    except Exception as e:                                   # no meter: the passages are already leveled
        print("loudness normalization skipped:", e)
    return y


OUT_SR = 48000                            # the MP4's audio rate
CEIL = 0.84                               # the track's sample-peak ceiling at 48 kHz, about -1.5 dBFS


def master(y: np.ndarray) -> np.ndarray:
    """The mixed track at 48 kHz with a look-ahead peak limiter: the gain comes down just before each peak over the
    ceiling and recovers after it. (Scaling the whole track down to fit its tallest peak left it near -22 LUFS,
    6 dB quieter than meant; limiting at 24 kHz left inter-sample peaks over full scale.)"""
    from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
    from scipy.signal import resample_poly
    assert OUT_SR % N.SR == 0
    y = resample_poly(y.astype(np.float64), OUT_SR // N.SR, 1)
    n = max(3, int(0.005 * OUT_SR) | 1)                                     # 5 ms of look-ahead
    env = maximum_filter1d(np.abs(y), size=2 * n + 1, mode="nearest")       # the tallest sample within +/- n
    g = np.minimum(1.0, CEIL / np.maximum(env, 1e-9))
    g = minimum_filter1d(g, size=max(3, int(0.08 * OUT_SR) | 1), mode="nearest")    # hold the reduction 80 ms
    g = uniform_filter1d(g, size=n, mode="nearest")                         # no steps in the gain
    out = (y * g).astype(np.float32)
    assert float(np.abs(out).max()) <= CEIL * 1.001, float(np.abs(out).max())
    return out


def cmd_video(draft=False):
    import soundfile as sf
    tl = cmd_plan()
    pngs = slide_pngs(tl)
    out_dir = SCR / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    wav = out_dir / "narration.wav"
    sf.write(wav, master(audio_track(tl)), OUT_SR, subtype="PCM_16")
    name = "decision-draft.mp4" if draft else "decision.mp4"
    size = "960x540" if draft else f"{T.W}x{T.H}"
    enc = ["-preset", "ultrafast", "-crf", "26"] if draft else ["-preset", "medium", "-crf", "18"]
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{T.W}x{T.H}", "-r", str(T.FPS),
           "-i", "-", "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", *enc, "-s", size,
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-movflags", "+faststart", "-shortest", str(out_dir / name)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    prev = None
    nframes = 0
    seg_frames = {}
    for seg in tl["segments"]:
        n = int(round(seg["dur"] * T.FPS))
        seg_frames[seg["id"]] = nframes
        imgs = [np.asarray(Image.open(p).convert("RGB")) for p in pngs[seg["id"]]]
        reader = None
        if seg["kind"] == "clip" and seg.get("clip_ready"):
            reader = ClipReader(clip_info(seg["clip"])["mp4"])
        last_key, cur = None, None
        cur_k, prev_k, change_f = None, None, 0
        for f in range(n):
            t = f / T.FPS
            if seg["kind"] == "clip":
                k, cf = 0, 0
                for j, sc in enumerate(seg["schedule"]):
                    if t >= sc["wall"] - 1e-9:
                        k = j
                        cf = int(round(min(sc["c0"] + (t - sc["wall"]), sc["c1"]) * T.FPS))
                key = (k, cf)
                if key != last_key:
                    cur = imgs[min(k, len(imgs) - 1)].copy()
                    if reader is not None:
                        fr = reader.frame(cf)
                        if fr is not None:
                            cur[T.BAND:T.BAND + T.PIC_H - 6] = fr[: T.PIC_H - 6]     # keep the progress bar's 6 rows
                    last_key = key
            else:
                k = 0
                for j, b in enumerate(seg["beats"]):
                    if t >= b - 1e-9:
                        k = j
                k = min(k, len(imgs) - 1)
                if k != cur_k:
                    prev_k, change_f, cur_k = cur_k, f, k
                cur = imgs[k]
                if prev_k is not None and f - change_f < XFADE:                      # cross-fade between beats
                    a = (f - change_f + 1) / (XFADE + 1)
                    cur = (imgs[prev_k] * (1 - a) + imgs[k] * a).astype(np.uint8)
            out = cur
            if prev is not None and f < XFADE:                                   # cross-fade from the last slide
                a = (f + 1) / (XFADE + 1)
                out = (prev * (1 - a) + cur * a).astype(np.uint8)
            proc.stdin.write(out.tobytes())
            nframes += 1
        prev = imgs[min(cur_k, len(imgs) - 1)] if (seg["kind"] != "clip" and cur_k is not None) else cur
        if reader is not None:
            reader.close()
    proc.stdin.close()
    proc.wait()
    info = {"file": name, "frames": nframes, "seconds": nframes / T.FPS, "fps": T.FPS, "size": size,
            "segment_first_frame": seg_frames,
            "chapter_first_frame": {c["key"]: int(round(c["start"] * T.FPS)) for c in tl["chapters"]},
            "estimated_passages": tl["estimated"],
            "clips_missing": [s["clip"] for s in tl["segments"] if s["kind"] == "clip" and not s.get("clip_ready")]}
    (OUT / ("compose-draft.json" if draft else "compose.json")).write_text(json.dumps(info, indent=1))
    print(f"wrote {out_dir / name}: {nframes} frames, {nframes / T.FPS:.1f} s; clips missing: {info['clips_missing']}")


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "plan":
        cmd_plan()
    elif c == "slides":
        cmd_slides()
    elif c == "video":
        cmd_video(draft="--draft" in sys.argv)
