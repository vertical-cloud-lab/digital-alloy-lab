#!/usr/bin/env python3
"""Video v4 (#363): put the rendered parts together, add the narration, and write the chapters list.

Each chapter is its render (in one or more parts, `anim4.py render N t_from t_to`), then, for the stages that lase,
its close-up (closeup4.py). Chapters 0 and 9 are cards (cards4.py). The narration (narration4.py) is mixed per
chapter to the chapter's own length, so a late part can't shift the others.

  python assemble4.py check            # which parts exist, their lengths against the plan
  python assemble4.py chapter 2        # one finished chapter, narrated, plus its 720p copy in out/chapters/
  NO_720P=1 python assemble4.py chapter 2; python assemble4.py small720 2    # the same, the 720p copy later
  python assemble4.py build            # $FT_VIDEO/v4.mp4, out/chapters.txt, out/compose.json
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, "out")
V = os.environ.get("FT_VIDEO", "/tmp/ft-video4")
CH = os.path.join(V, "ch")
FPS = 30

PARTS = {
    0: ["ch0.mp4"],
    1: ["ch1-00000.mp4"],
    2: ["ch2-00000.mp4", "ch2-00215.mp4"],
    3: ["ch3-00000.mp4", "ch3-00230.mp4"],
    4: ["ch4-00000.mp4", "ch4-00175.mp4"],
    5: ["ch5-00000.mp4", "ch5-00260.mp4", "ch5-00520.mp4", "cu-ft0.mp4"],
    6: ["ch6-00000.mp4", "ch6-00220.mp4", "cu-ft1.mp4"],
    7: ["ch7-00000.mp4", "cu-t3.mp4"],
    8: ["ch8-00000.mp4", "ch8-00290.mp4", "ch8-00430.mp4", "ch8-00570.mp4", "ch8-00715.mp4", "ch8-00860.mp4",
        "cu-ft1v.mp4"],
    9: ["ch9.mp4"],
}
TITLES = {
    0: "Day 0: the orders go out",
    1: "S1: the boxes arrive and are unpacked",
    2: "S1: the frame, from bare extrusion",
    3: "S1: the laser, the cabinet and the optics",
    4: "S2: the box closed around the beam",
    5: "FT-0: the cassette, the gas and the first tracks",
    6: "FT-1: the piston, the recoater and the first coupons",
    7: "FT-1T3: the three-bar plate",
    8: "FT-1V: the same cassette in a vacuum cube",
    9: "Milestones, and what the fast track cost",
}
CLOSEUP = {5: ("cu-ft0.mp4", "FT-0 close-up: the first single tracks"),
           6: ("cu-ft1.mp4", "FT-1 close-up: the dose, the spread and the coupons"),
           7: ("cu-t3.mp4", "FT-1T3 close-up: the T3 dose and three bars"),
           8: ("cu-ft1v.mp4", "FT-1V close-up: the coupons in the cube")}


def frames_of(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                          "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()
    try:
        return int(out)
    except ValueError:
        return None


def check():
    tl = json.load(open(os.path.join(OUTD, "timeline.json")))
    ok = True
    for n, ps in PARTS.items():
        row = []
        tot = 0
        for p in ps:
            fp = os.path.join(CH, p)
            if not os.path.exists(fp):
                row.append(f"{p}: missing")
                ok = False
                continue
            f = frames_of(fp)
            row.append(f"{p}: {f} frames" if f is not None else f"{p}: unreadable")
            if f is None:
                ok = False
            else:
                tot += f
        plan = tl.get(str(n), {}).get("length_s")
        print(f"ch{n}: {tot / FPS:.1f} s" + (f" (plan {plan} s + close-up)" if plan else ""), "; ".join(row))
    return ok


def chapter(n):
    """One finished chapter: its parts joined, its narration mixed to its length and muxed in, and a 720p copy in
    out/chapters/ for the repository (the full-size file is $FT_VIDEO/av/ch{n}_av.mp4)."""
    ps = PARTS[n]
    missing = [p for p in ps if not os.path.exists(os.path.join(CH, p)) or frames_of(os.path.join(CH, p)) is None]
    if missing:
        print(f"ch{n}: not ready: {missing}")
        return 1
    tl = json.load(open(os.path.join(OUTD, "timeline.json")))
    plan = tl.get(str(n), {}).get("length_s")
    anim = [p for p in ps if p.startswith(f"ch{n}-")]
    if plan and anim:
        got = sum(frames_of(os.path.join(CH, p)) for p in anim)
        if abs(got - plan * FPS) > 3:
            print(f"ch{n}: the parts have {got} frames, the plan {plan * FPS:.0f}: a part is short or overlaps")
            return 1
    os.makedirs(os.path.join(V, "av"), exist_ok=True)
    lst = os.path.join(V, "av", f"ch{n}.txt")
    with open(lst, "w") as f:
        for p in ps:
            f.write(f"file '{os.path.join(CH, p)}'\n")
    vid = os.path.join(V, "av", f"ch{n}_v.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid],
                   check=True)
    L = frames_of(vid) / FPS
    subprocess.run([sys.executable, os.path.join(HERE, "narration4.py"), "mix", f"{n}={L:.3f}"], check=True)
    wav = os.path.join(V, "narr", f"ch{n}.wav")
    av = os.path.join(V, "av", f"ch{n}_av.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", vid]
    cmd += ["-i", wav] if os.path.exists(wav) else ["-f", "lavfi", "-t", f"{L:.3f}", "-i", "anullsrc=r=48000:cl=mono"]
    cmd += ["-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
            "-t", f"{L:.3f}", av]
    subprocess.run(cmd, check=True)
    if os.environ.get("NO_720P"):                      # the 720p copy later (small720 N), so the join isn't held up
        print(f"ch{n}: {L:.1f} s -> {av}")
        return 0
    return small720(n)


def small720(n):
    """The chapter's 720p copy for the repository, from its narrated full-size file."""
    av = os.path.join(V, "av", f"ch{n}_av.mp4")
    L = frames_of(av) / FPS
    small = os.path.join(OUTD, "chapters", f"ch{n}-720p.mp4")
    os.makedirs(os.path.dirname(small), exist_ok=True)
    subprocess.run(["nice", "-n", "8", "ffmpeg", "-y", "-v", "error", "-i", av, "-vf", "scale=1280:720:flags=lanczos",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "25", "-pix_fmt", "yuv420p", "-threads", "1",
                    "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", small], check=True)
    print(f"ch{n}: {L:.1f} s, {os.path.getsize(small) / 1e6:.1f} MB at 720p -> {small}")
    return 0


def build():
    os.makedirs(os.path.join(V, "av"), exist_ok=True)
    lens, comp, chapters = {}, [], []
    t = 0.0
    for n, ps in PARTS.items():
        lst = os.path.join(V, "av", f"ch{n}.txt")
        with open(lst, "w") as f:
            for p in ps:
                f.write(f"file '{os.path.join(CH, p)}'\n")
        vid = os.path.join(V, "av", f"ch{n}_v.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid],
                       check=True)
        nf = frames_of(vid)
        lens[n] = nf / FPS
        comp.append(dict(chapter=n, title=TITLES[n], frames=nf, parts=ps,
                         part_frames=[frames_of(os.path.join(CH, p)) for p in ps]))
    # the narration, per chapter, to its exact length
    subprocess.run([sys.executable, os.path.join(HERE, "narration4.py"), "mix"] +
                   [f"{n}={L:.3f}" for n, L in lens.items()], check=True)
    for n in PARTS:
        vid = os.path.join(V, "av", f"ch{n}_v.mp4")
        wav = os.path.join(V, "narr", f"ch{n}.wav")
        av = os.path.join(V, "av", f"ch{n}_av.mp4")
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", vid]
        if os.path.exists(wav):
            cmd += ["-i", wav]
        else:
            cmd += ["-f", "lavfi", "-t", f"{lens[n]:.3f}", "-i", "anullsrc=r=48000:cl=mono"]
        cmd += ["-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
                "-t", f"{lens[n]:.3f}", av]
        subprocess.run(cmd, check=True)
    lst = os.path.join(V, "av", "all.txt")
    with open(lst, "w") as f:
        for n in PARTS:
            f.write(f"file '{os.path.join(V, 'av', f'ch{n}_av.mp4')}'\n")
    final = os.path.join(V, "v4.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", final], check=True)
    # the chapters list (YouTube: the first at 0:00, each at least 10 s)
    for c in comp:
        n = c["chapter"]
        chapters.append((t, f"{n}. {TITLES[n]}"))
        if n in CLOSEUP:
            cu, title = CLOSEUP[n]
            k = c["parts"].index(cu)
            t_cu = t + sum(c["part_frames"][:k]) / FPS
            chapters.append((t_cu, title))
        t += c["frames"] / FPS

    def stamp(s):
        s = int(s)
        h, m, sec = s // 3600, (s % 3600) // 60, s % 60
        return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"
    txt = "\n".join(f"{stamp(s)} {title}" for s, title in chapters)
    open(os.path.join(OUTD, "chapters.txt"), "w").write(txt + "\n")
    json.dump(dict(fps=FPS, total_s=round(t, 2), chapters=comp,
                   youtube_chapters=[dict(at=stamp(s), start_s=round(s, 2), title=ti) for s, ti in chapters]),
              open(os.path.join(OUTD, "compose.json"), "w"), indent=1)
    print(txt)
    print(f"total {t / 60:.1f} min -> {final}")


if __name__ == "__main__":
    if sys.argv[1] == "chapter":                    # python assemble4.py chapter 1 [2 ...]
        sys.exit(max(chapter(int(a)) for a in sys.argv[2:]))
    if sys.argv[1] == "small720":                   # python assemble4.py small720 1 [2 ...]: 720p copies only
        sys.exit(max(small720(int(a)) for a in sys.argv[2:]))
    {"check": check, "build": build}[sys.argv[1]]()
