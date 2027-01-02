"""Re-voice parts' openings in a finished cut, without rendering the rest again (plain Python: NumPy, Piper, ffmpeg).

    python revoice.py --old-rev 95775afb OLD_DIR NAME part [part ...]
    # e.g. python revoice.py --old-rev 95775afb /tmp/rel cross-field-six-parts-full-cut e2_vane i3_plate

A part's opening is its title card, assembly shot and labeled exploded still, with their two narration lines.
``compose.add_head`` composes it again from the current narration, META and renders, and it is spliced into
``OLD_DIR/NAME.mp4`` in place of the old opening. Everything else keeps the old cut's frames, burned-in captions and
voice, shifted in time by the change in the opening's length: the other parts, the tests, the evidence and the
credits. The old cut's frames are decoded and encoded once more (one more generation, at CRF 20). Writes
``$DAL637_OUT/video/NAME.mp4`` and ``NAME.srt``, and the chapters if ``OLD_DIR`` has ``NAME.chapters.txt``. For the
full cut it also writes ``$DAL637_OUT/compose/full/narration.wav``, the voice track that ``bundle.py`` packs.

The old opening is found from the old cut's captions and the narration at ``--old-rev`` (read with git). It starts
one frame and 0.25 s before the old assembly line's first caption, and ends 0.25 s before the first caption of the
part's first test line (``compose.Cut.say`` starts each line's voice 0.25 s after its frame). The new voice is
scaled to the old opening's speech loudness, since another Piper version may normalize differently.
"""
import argparse
import os
import subprocess
import sys
import types
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import compose as C  # noqa: E402
import narration as N  # noqa: E402

FPS, SR, W, H = C.FPS, C.SR, C.W, C.H
VFPS = 24                               # the encoded cuts run at 24 fps (compose: fps=24), each frame twice
FRAME_BYTES = W * H * 3 // 2            # 4:2:0


def old_narration(rev):
    src = subprocess.run(["git", "-C", HERE, "show", f"{rev}:assemblies/cross-field/scripts/narration.py"],
                         check=True, capture_output=True, text=True).stdout
    mod = types.ModuleType("old_narration")
    exec(compile(src, f"narration.py@{rev}", "exec"), mod.__dict__)
    return mod


def read_srt(path):
    caps = []
    for block in open(path).read().strip().split("\n\n"):
        lines = block.strip().split("\n")
        a, b = lines[1].split(" --> ")
        caps.append((secs(a), secs(b), " ".join(lines[2:])))
    return caps


def secs(ts):
    h, m, s = ts.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def find_line(caps, text, after=0):
    """Index of the first caption of ``text`` (its compose.caption_chunks, in order) at or after ``after``."""
    chunks = C.caption_chunks(text)
    for i in range(after, len(caps) - len(chunks) + 1):
        if all(caps[i + k][2] == c for k, c in enumerate(chunks)):
            return i
    raise SystemExit(f"line not found in the old captions: {text[:60]!r}")


def first_test_line(nar, key):
    import json
    tl = json.load(open(os.path.join(C.OUT, key, "tests", "timeline.json")))
    s = tl["stations"][0]
    return nar.PARTS[key]["tests"].get(s["row_id"], f"Test {s['seq']}: {s['test']}.")


def old_head(caps, oldN, key, after=0):
    """(first caption index, start frame, end caption index, end frame) of the part's old opening, at 12 fps."""
    i = find_line(caps, oldN.PARTS[key]["assembly"], after)
    find_line(caps, oldN.PARTS[key]["exploded"], i)        # sanity: the exploded line follows
    j = find_line(caps, first_test_line(oldN, key), i)
    f0 = round((caps[i][0] - 0.25 - 1 / FPS) * FPS)
    f1 = round((caps[j][0] - 0.25) * FPS)
    return i, f0, j, f1


def mix(audio_list, n):
    out = np.zeros(n, dtype=np.int32)
    for s, pth in audio_list:
        a = C.read_wav(pth)
        k = int(round(s * SR))
        out[k:k + len(a)] += a[:max(0, n - k)]
    return out


def speech_rms(x, win=441):
    """RMS over the 20 ms windows louder than -40 dBFS (speech, not the pauses)."""
    x = x.astype(np.float64)
    m = len(x) // win
    r = np.sqrt((x[:m * win].reshape(m, win) ** 2).mean(axis=1))
    r = r[r > 32768 * 10 ** (-40 / 20)]
    return float(np.sqrt((r ** 2).mean())) if len(r) else 0.0


def new_head(key):
    cut = C.Cut(f"revoice-{key}")
    C.add_head(cut, key)
    n_samp = int(round(cut.n / FPS * SR))
    srt = os.path.join(C.WORK, f"revoice-{key}", "head.srt")
    with open(srt, "w") as fh:
        for k, (s, e, c) in enumerate(cut.caps, 1):
            fh.write(f"{k}\n{C.ts(s)} --> {C.ts(e)}\n{c}\n\n")
    return dict(cut=cut, frames=cut.n, audio=mix(cut.audio, n_samp), caps=cut.caps, srt=srt)


def video_format(mp4):
    """The old cut's pixel format and color tags, kept as they are: compose's encode from JPEG frames gives
    full-range 4:2:0 (yuvj420p, BT.601), and converting it to limited range would shift every level."""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=pix_fmt,color_range,color_space", "-of", "default=nw=1", mp4],
                         check=True, capture_output=True, text=True).stdout
    f = dict(ln.split("=", 1) for ln in out.split())
    if f["pix_fmt"] not in ("yuv420p", "yuvj420p"):
        raise SystemExit(f"unexpected pixel format {f['pix_fmt']}")
    return f


def head_frames(h, fmt):
    """The new opening at 24 fps with its captions burned in, as raw frames in the old cut's pixel format."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(h["cut"].dir, "%05d.jpg"),
                          "-vf", f"fps={VFPS},subtitles={h['srt']}:force_style='{C.SUB_STYLE}'",
                          "-f", "rawvideo", "-pix_fmt", fmt["pix_fmt"], "-"], stdout=subprocess.PIPE)
    n = 0
    while True:
        b = p.stdout.read(FRAME_BYTES)
        if len(b) < FRAME_BYTES:
            break
        n += 1
        yield b
    p.wait()
    if n != 2 * h["frames"]:
        raise SystemExit(f"opening has {n} frames at 24 fps, expected {2 * h['frames']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--old-rev", required=True, help="commit whose narration made the old cut")
    ap.add_argument("--crf", type=int, default=20)
    ap.add_argument("old_dir")
    ap.add_argument("name")
    ap.add_argument("parts", nargs="+")
    a = ap.parse_args()
    oldN = old_narration(a.old_rev)
    old_mp4 = os.path.join(a.old_dir, a.name + ".mp4")
    caps = read_srt(os.path.join(a.old_dir, a.name + ".srt"))
    order = [k for k in C.ORDER if k in a.parts]

    # the old openings, in cut order, and the new ones
    heads, after = [], 0
    for key in order:
        i, f0, j, f1 = old_head(caps, oldN, key, after)
        h = new_head(key)
        h.update(key=key, i=i, j=j, f0=f0, f1=f1)
        heads.append(h)
        after = j
        print(f"{key}: old opening frames {f0}-{f1} ({(f1 - f0) / FPS:.2f} s), new {h['frames']} frames "
              f"({h['frames'] / FPS:.2f} s)")

    # voice: old track with the openings swapped, the new voice matched to the old opening's loudness
    old = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", old_mp4, "-vn", "-ac", "1", "-ar", str(SR),
                                        "-f", "s16le", "-"], check=True, capture_output=True).stdout, dtype=np.int16)
    parts, pos = [], 0
    for h in heads:
        s0, s1 = int(round(h["f0"] / FPS * SR)), int(round(h["f1"] / FPS * SR))
        g = speech_rms(old[s0:s1]) / max(speech_rms(h["audio"]), 1e-9)
        print(f"{h['key']}: new voice scaled by {20 * np.log10(g):+.1f} dB to the old opening's loudness")
        parts += [old[pos:s0].astype(np.int32), np.round(h["audio"] * g).astype(np.int32)]
        pos = s1
    parts += [old[pos:].astype(np.int32), np.zeros(SR, dtype=np.int32)]   # 1 s of padding, as compose's encode
    audio = np.clip(np.concatenate(parts), -32767, 32767).astype(np.int16)
    wav = os.path.join(C.WORK, f"revoice-{a.name}.wav")
    with wave.open(wav, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(audio.tobytes())

    # captions: old ones outside the openings, shifted; the new openings' own
    new_caps, shift, k = [], 0.0, 0
    for h in heads:
        new_caps += [(s + shift, e + shift, t) for s, e, t in caps[k:h["i"]]]
        t0 = h["f0"] / FPS + shift
        new_caps += [(s + t0, e + t0, t) for s, e, t in h["caps"]]
        shift += (h["frames"] - (h["f1"] - h["f0"])) / FPS
        k = h["j"]
    new_caps += [(s + shift, e + shift, t) for s, e, t in caps[k:]]
    os.makedirs(os.path.join(C.OUT, "video"), exist_ok=True)
    out_mp4 = os.path.join(C.OUT, "video", a.name + ".mp4")
    with open(os.path.splitext(out_mp4)[0] + ".srt", "w") as fh:
        for n, (s, e, t) in enumerate(new_caps, 1):
            fh.write(f"{n}\n{C.ts(s)} --> {C.ts(e)}\n{t}\n\n")

    # chapters: each marker is one frame and 0.25 s before the first caption of the line said on it
    chap = os.path.join(a.old_dir, a.name + ".chapters.txt")
    if os.path.exists(chap):
        rows = [ln.split(" ", 1) for ln in open(chap).read().strip().split("\n")]
        out = [rows[0][1]]
        lines = []
        for mm, title in rows[1:]:
            key = next((kk for kk in C.ORDER if title.startswith(C.META[kk]["id"] + ":")), None)
            line = oldN.PARTS[key]["assembly"] if key else oldN.OUTRO
            t = round((caps[find_line(caps, line)][0] - 0.25 - 1 / FPS) * FPS) / FPS     # on the frame grid
            if int(t) // 60 != int(mm.split(":")[0]) or int(t) % 60 != int(mm.split(":")[1]):
                raise SystemExit(f"chapter {title!r}: old file says {mm}, captions say {t:.2f} s")
            t += sum((h["frames"] - (h["f1"] - h["f0"])) / FPS for h in heads if h["f0"] < round(t * FPS))
            lines.append(f"{int(t) // 60}:{int(t) % 60:02d} {title}")
        with open(os.path.splitext(out_mp4)[0] + ".chapters.txt", "w") as fh:
            fh.write("0:00 " + out[0] + "\n" + "\n".join(lines) + "\n")

    # video: one pass over the old frames, the openings swapped, in the old cut's pixel format and color tags
    fmt = video_format(old_mp4)
    tags = [x for k, o in (("color_range", "-color_range"), ("color_space", "-colorspace"))
            if fmt.get(k, "unknown") != "unknown" for x in (o, fmt[k])]
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", old_mp4, "-f", "rawvideo", "-pix_fmt", fmt["pix_fmt"], "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", fmt["pix_fmt"],
                            "-s", f"{W}x{H}", "-r", str(VFPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset",
                            "medium", "-crf", str(a.crf), "-pix_fmt", fmt["pix_fmt"], *tags, "-c:a", "aac", "-b:a",
                            "128k", "-shortest", "-movflags", "+faststart", out_mp4], stdin=subprocess.PIPE)
    n_in = n_out = 0

    def copy_until(v):
        nonlocal n_in, n_out
        while v is None or n_in < v:
            b = dec.stdout.read(FRAME_BYTES)
            if len(b) < FRAME_BYTES:
                if v is not None:
                    raise SystemExit(f"old cut ended at frame {n_in}, expected {v}")
                return
            n_in += 1
            enc.stdin.write(b)
            n_out += 1

    for h in heads:
        copy_until(2 * h["f0"])
        for _ in range(2 * (h["f1"] - h["f0"])):           # the old opening, dropped
            dec.stdout.read(FRAME_BYTES)
            n_in += 1
        for b in head_frames(h, fmt):
            enc.stdin.write(b)
            n_out += 1
    copy_until(None)
    enc.stdin.close()
    enc.wait()
    dec.wait()
    if a.name == "cross-field-six-parts-full-cut":
        os.makedirs(os.path.join(C.WORK, "full"), exist_ok=True)
        os.replace(wav, os.path.join(C.WORK, "full", "narration.wav"))
    print(f"video {out_mp4}: {n_in} old frames read, {n_out} written ({n_out / VFPS:.1f} s)")


if __name__ == "__main__":
    main()
