"""Re-cut the released videos around new test sequences, keeping everything else exactly as released.

Two splices so far, each from the release before it:

1. 18 December, ``OLD_REF = "356a47e2"``: thread 3's final test matrix (``a92010e``, PR 590) changed the test order of
   P1, P2 and P3, so their test sequences were new.
2. 18 December, ``OLD_REF = "65be096d"`` (this file's settings): thread 3's head, ``0270678`` (matrix ``155a475``),
   dropped P3-T09, P3's engine tests, which belong to the engine program as P1's do. Only P3's test sequence is new.

Each time, the closing credits that name the matrix are new too. Everything else (the intro, each part's title,
assembly shot, exploded still, footage and evidence, and the other parts' test sequences) is cut from the previous
release's videos, whose frames are not kept in git, at boundaries found from their own captions:

- a part starts one frame (its title card) before its assembly narration, which starts 0.25 s after the frame;
- its test sequence starts 0.25 s before the first test line, and ends 0.25 s before the footage narration (or the
  evidence narration, for P3, which has no footage);
- the credits start one frame before the closing narration.

Every boundary is checked to fall on a 12 fps frame and between captions, never inside one.

    python compose.py segment tests:p3_fuelnozzle  # ... and credits (the first splice also made p1_injector, p2_tank)
    python splice.py part p3_fuelnozzle            # new P3-fuelnozzle.mp4 and .srt in $DAL571_OUT/video
    python splice.py full                          # new six-parts-full-cut.mp4, .srt and .chapters.txt

$DAL571_OLD holds the previous release's videos and captions; OLD_REF is the commit whose narration and test order
they used, and NEW_KEYS the parts whose test sequences are replaced.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import compose as C  # noqa: E402

OLD = os.environ.get("DAL571_OLD", "/tmp/dal571/rel_old")
OLD_REF = "65be096d"     # narration.py and test_order.csv as released on 2026-12-18 at 21:02 UTC (a92010e)
NEW_KEYS = ["p3_fuelnozzle"]
SEG = os.path.join(C.OUT, "segments")
VID = os.path.join(C.OUT, "video")
FPS = C.FPS


def old_narration():
    src = subprocess.run(["git", "show", f"{OLD_REF}:assemblies/scripts/narration.py"], check=True,
                         capture_output=True, text=True, cwd=HERE).stdout
    ns = {}
    exec(compile(src, "narration@" + OLD_REF, "exec"), ns)
    return ns


def old_first_test(key):
    """The row the released test sequence opened with: the first row of test_order.csv as released."""
    src = subprocess.run(["git", "show", f"{OLD_REF}:assemblies/test_order.csv"], check=True, capture_output=True,
                         text=True, cwd=HERE).stdout
    pid = C.META[key]["id"]
    rows = [ln.split(",") for ln in src.splitlines()[1:] if ln.startswith(pid + ",")]
    return sorted(rows, key=lambda r: int(r[1]))[0][2]


def parse_ts(t):
    h, m, rest = t.split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def read_srt(path):
    caps = []
    for block in open(path).read().strip().split("\n\n"):
        lines = block.strip().split("\n")
        a, b = (parse_ts(x.strip()) for x in lines[1].split("-->"))
        caps.append((a, b, "\n".join(lines[2:])))
    return caps


def start_of(caps, text, after=0.0):
    """Start time of the first caption chunk of a narration line, searching from ``after``."""
    first = C.caption_chunks(text)[0]
    for a, b, t in caps:
        if a >= after - 1e-6 and t == first:
            return a
    raise SystemExit(f"caption not found after {after:.3f} s: {first!r}")


def snap(t):
    n = round(t * FPS)
    if abs(n / FPS - t) > 0.003:
        raise SystemExit(f"boundary {t:.4f} s is not on a {FPS} fps frame")
    return n / FPS


def boundaries(caps, key, nar, after=0.0):
    """(part start, tests start, tests end) of one part in a released cut."""
    t_part = snap(start_of(caps, nar["PARTS"][key]["assembly"], after) - 0.25 - 1 / FPS)
    t_tests = snap(start_of(caps, nar["PARTS"][key]["tests"][old_first_test(key)], t_part) - 0.25)
    rest = C.FOOTAGE[key]["say"] if key in C.FOOTAGE else nar["PARTS"][key]["evidence"]
    t_rest = snap(start_of(caps, rest, t_tests) - 0.25)
    return t_part, t_tests, t_rest


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                          "stream=nb_read_packets,r_frame_rate", "-of", "json", path], check=True,
                         capture_output=True, text=True).stdout
    st = json.loads(out)["streams"][0]
    num, den = (int(x) for x in st["r_frame_rate"].split("/"))
    return int(st["nb_read_packets"]), num / den


def build(pieces, out_mp4, crf=20):
    """pieces: (path, t0, t1 or None, captions); writes the concatenated video and its .srt, returns the new start
    time of each piece."""
    files = []
    for p in pieces:
        if p[0] not in files:
            files.append(p[0])
    fl, starts, t = [], [], 0.0
    for k, (path, a, b, caps) in enumerate(pieces):
        n, rate = probe(path)
        fa = int(round(a * rate))
        fb = n if b is None else int(round(b * rate))
        i = files.index(path)
        fl.append(f"[{i}:v]trim=start_frame={fa}:end_frame={fb},setpts=PTS-STARTPTS[v{k}];"
                  f"[{i}:a]atrim=start={fa / rate:.6f}:end={fb / rate:.6f},asetpts=PTS-STARTPTS,"
                  f"apad,atrim=end={(fb - fa) / rate:.6f}[a{k}];")
        starts.append(t)
        t += (fb - fa) / rate
    fl.append("".join(f"[v{k}][a{k}]" for k in range(len(pieces))) + f"concat=n={len(pieces)}:v=1:a=1[v][a]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for f in files:
        cmd += ["-i", f]
    cmd += ["-filter_complex", "".join(fl), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium",
            "-crf", str(crf), "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "128k", "-ar", "22050",
            "-ac", "1", "-movflags", "+faststart", out_mp4]
    subprocess.run(cmd, check=True)
    caps_out = []
    for (path, a, b, caps), s0 in zip(pieces, starts):
        end = float("inf") if b is None else b
        for ca, cb, txt in caps:
            if ca >= a - 1e-6 and ca < end:
                if cb > end + 0.002:
                    raise SystemExit(f"caption crosses the cut at {end:.3f} s: {txt!r}")
                caps_out.append((ca - a + s0, cb - a + s0, txt))
    with open(os.path.splitext(out_mp4)[0] + ".srt", "w") as fh:
        for k, (ca, cb, txt) in enumerate(caps_out, 1):
            fh.write(f"{k}\n{C.ts(ca)} --> {C.ts(cb)}\n{txt}\n\n")
    return starts, t


def segment(name):
    path = os.path.join(SEG, f"{name}.mp4")
    return path, read_srt(os.path.splitext(path)[0] + ".srt")


def cmd_part(key):
    pid = C.META[key]["id"]
    nar = old_narration()
    src = os.path.join(OLD, f"{pid}.mp4")
    caps = read_srt(os.path.join(OLD, f"{pid}.srt"))
    t_part, t_tests, t_rest = boundaries(caps, key, nar)
    seg, seg_caps = segment(f"{pid}-tests")
    os.makedirs(VID, exist_ok=True)
    out = os.path.join(VID, f"{pid}.mp4")
    starts, total = build([(src, 0.0, t_tests, caps), (seg, 0.0, None, seg_caps), (src, t_rest, None, caps)], out)
    print(f"{pid}: kept 0-{t_tests:.3f} s and {t_rest:.3f} s-end of the release; new tests {starts[2] - starts[1]:.3f} s "
          f"(was {t_rest - t_tests:.3f} s); total {total:.3f} s")


def cmd_full():
    nar = old_narration()
    src = os.path.join(OLD, "six-parts-full-cut.mp4")
    caps = read_srt(os.path.join(OLD, "six-parts-full-cut.srt"))
    marks, t = {}, 0.0
    for key in C.ORDER:
        marks[key] = boundaries(caps, key, nar, t)
        t = marks[key][2]
    t_credits = snap(start_of(caps, nar["OUTRO"], t) - 0.25 - 1 / FPS)
    pieces, cur = [], 0.0
    for key in NEW_KEYS:
        t_part, t_tests, t_rest = marks[key]
        seg, seg_caps = segment(f"{C.META[key]['id']}-tests")
        pieces.append((src, cur, t_tests, caps))
        pieces.append((seg, 0.0, None, seg_caps))
        cur = t_rest
    pieces.append((src, cur, t_credits, caps))
    cp, ccaps = segment("credits")
    pieces.append((cp, 0.0, None, ccaps))
    os.makedirs(VID, exist_ok=True)
    out = os.path.join(VID, "six-parts-full-cut.mp4")
    starts, total = build(pieces, out)

    def new_time(t_old):
        for (path, a, b, _), s0 in zip(pieces, starts):
            if path == src and a - 1e-6 <= t_old < (b if b is not None else float("inf")):
                return s0 + t_old - a
        raise SystemExit(f"{t_old} is not in a kept piece")

    with open(os.path.join(VID, "six-parts-full-cut.chapters.txt"), "w") as fh:
        fh.write("0:00 Introduction\n")
        for key in C.ORDER:
            s = new_time(marks[key][0])
            m = C.META[key]
            fh.write(f"{int(s) // 60}:{int(s) % 60:02d} {m['id']}: {m['name']}\n")
    old_total = probe(src)[0] / probe(src)[1]
    print(f"full cut: {total:.3f} s (was {old_total:.3f} s)")
    print(open(os.path.join(VID, "six-parts-full-cut.chapters.txt")).read())


if __name__ == "__main__":
    if sys.argv[1] == "part":
        cmd_part(sys.argv[2])
    elif sys.argv[1] == "full":
        cmd_full()
    elif sys.argv[1] == "check":
        # print the boundaries found in the released cuts
        nar = old_narration()
        for key in NEW_KEYS:
            print(key, boundaries(read_srt(os.path.join(OLD, f"{C.META[key]['id']}.srt")), key, nar))
        caps = read_srt(os.path.join(OLD, "six-parts-full-cut.srt"))
        t = 0.0
        for key in C.ORDER:
            b = boundaries(caps, key, nar, t)
            print("full", key, b)
            t = b[2]
        print("full credits", snap(start_of(caps, nar["OUTRO"], t) - 0.25 - 1 / FPS))
